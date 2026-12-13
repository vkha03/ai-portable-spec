#!/usr/bin/env node
/**
 * check-docs.mjs — OS-agnostic documentation gate for ai-portable-spec: v2.
 * Zero external dependencies. Runs identically on Windows, macOS, Linux, and CI.
 *
 * Checks:
 *   1. Line limits: AGENTS.md <= 150, sub-project AGENTS.md <= 80, STATE.md <= 60
 *   2. Zero broken relative Markdown links across active docs (including docs/rfc/)
 *   3. Zero obvious secrets/credentials across active docs & .env.example
 *   4. Valid RFC Status: within first 5 lines of docs/rfc/*.md (+ non-blocking warning for IMPLEMENTED)
 */

import fs from "node:fs";
import path from "node:path";

const MAX_ROOT_AGENTS_LINES = 150;
const MAX_SUB_AGENTS_LINES = 80;
const MAX_STATE_LINES = 60;

const VALID_RFC_STATUS_LIST = [
  "EXPLORING",
  "READY_TO_BUILD",
  "IMPLEMENTED",
  "REJECTED",
  "SUPERSEDED",
];
const VALID_RFC_STATUSES = new Set(VALID_RFC_STATUS_LIST);

const IGNORED_DIRS = new Set([
  ".git",
  "node_modules",
  "dist",
  "build",
  "out",
  ".next",
  ".nuxt",
  ".svelte-kit",
  ".turbo",
  "coverage",
  "venv",
  ".venv",
  "__pycache__",
  ".pytest_cache",
  "target",
  "vendor",
  ".agents",
  ".idea",
  ".vscode",
]);

const SECRET_RULES = [
  { name: "Private key block", regex: /-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----/ },
  { name: "AWS Access Key ID", regex: /\bAKIA[0-9A-Z]{16}\b/ },
  { name: "GitHub classic token", regex: /\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b/ },
  { name: "GitHub fine-grained token", regex: /\bgithub_pat_[A-Za-z0-9_]{22,}\b/ },
  { name: "Anthropic API key", regex: /\bsk-ant-[A-Za-z0-9_-]{20,}\b/ },
  { name: "OpenAI/Stripe live key", regex: /\b(?:sk-proj-|sk_live_|rk_live_)[A-Za-z0-9_-]{20,}\b/ },
  { name: "Generic sk- secret key", regex: /\bsk-[A-Za-z0-9]{32,}\b/ },
  { name: "Google API key", regex: /\bAIza[0-9A-Za-z_-]{35}\b/ },
  { name: "Slack token", regex: /\bxox[baprs]-[0-9A-Za-z-]{10,}\b/ },
  { name: "Hardcoded JWT token", regex: /\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b/ },
];

const CONN_STRING_REGEX =
  /(?:postgres(?:ql)?|mongodb(?:\+srv)?|mysql|redis|amqp):\/\/[^:\s'"`<>]+:([^@\s'"`]+)@/gi;

const PLACEHOLDER_PASSWORD_REGEX =
  /^(?:<[^>]+>|\$\{[^}]+\}|YOUR_[A-Z0-9_]+|REPLACE_[A-Z0-9_]+|CHANGE_?ME|PASSWORD|PASS|SECRET|EXAMPLE|DUMMY|PLACEHOLDER|XXX+|\*+|\.{3,})$/i;

function parseArgs(argv) {
  let rootDir = process.cwd();
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--help" || arg === "-h") {
      console.log("Usage: node scripts/check-docs.mjs [--root <repo-path>]");
      process.exit(0);
    }
    if (arg === "--root") {
      if (!argv[i + 1]) {
        console.error("[FAIL] Missing value for --root");
        process.exit(1);
      }
      rootDir = path.resolve(argv[i + 1]);
      i += 1;
    } else {
      console.error(`[FAIL] Unknown argument: ${arg}`);
      process.exit(1);
    }
  }
  return rootDir;
}

function toPosixRel(rootDir, absPath) {
  return path.relative(rootDir, absPath).split(path.sep).join("/");
}

function readNormalizedLines(filePath) {
  const raw = fs.readFileSync(filePath, "utf8");
  if (raw.length === 0) return [];
  const normalized = raw.replace(/\r\n/g, "\n").replace(/\r/g, "\n");
  const withoutTrailing = normalized.endsWith("\n") ? normalized.slice(0, -1) : normalized;
  return withoutTrailing.split("\n");
}

function walkFiles(dir, predicate, results = []) {
  if (!fs.existsSync(dir)) return results;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const fullPath = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      if (!IGNORED_DIRS.has(entry.name)) {
        walkFiles(fullPath, predicate, results);
      }
    } else if (entry.isFile() && predicate(fullPath, entry.name)) {
      results.push(fullPath);
    }
  }
  return results;
}

function stripFencedCodeKeepLines(lines) {
  const out = [];
  let inFence = false;
  let fenceChar = "";
  let fenceLen = 0;

  for (const line of lines) {
    const openMatch = line.match(/^\s*(`{3,}|~{3,})/);
    if (!inFence && openMatch) {
      inFence = true;
      fenceChar = openMatch[1][0];
      fenceLen = openMatch[1].length;
      out.push("");
      continue;
    }
    if (inFence) {
      const closeRegex = new RegExp(`^\\s*${fenceChar}{${fenceLen},}\\s*$`);
      if (closeRegex.test(line)) {
        inFence = false;
        fenceChar = "";
        fenceLen = 0;
      }
      out.push("");
      continue;
    }
    out.push(line);
  }
  return out;
}

function stripInlineCode(line) {
  return line.replace(/`[^`]*`/g, "");
}

function extractLinkTarget(rawInsideParens) {
  const trimmed = rawInsideParens.trim();
  if (!trimmed) return "";
  if (trimmed.startsWith("<")) {
    const closeIdx = trimmed.indexOf(">");
    if (closeIdx > 1) return trimmed.slice(1, closeIdx).trim();
  }
  const spaceIdx = trimmed.search(/\s/);
  return spaceIdx === -1 ? trimmed : trimmed.slice(0, spaceIdx);
}

function isExternalOrAnchor(target) {
  return (
    !target ||
    target.startsWith("#") ||
    /^(?:https?:|mailto:|tel:|data:|javascript:|file:|conversation:|sidecar:)/i.test(target)
  );
}

function checkLinksInFile(rootDir, filePath, lines, errors) {
  const relFile = toPosixRel(rootDir, filePath);
  const codeStripped = stripFencedCodeKeepLines(lines);
  const linkRegex = /!?\[[^\]]*\]\(([^)]+)\)/g;

  for (let i = 0; i < codeStripped.length; i += 1) {
    const cleanLine = stripInlineCode(codeStripped[i]);
    let match;
    linkRegex.lastIndex = 0;
    while ((match = linkRegex.exec(cleanLine)) !== null) {
      const rawTarget = extractLinkTarget(match[1]);
      if (isExternalOrAnchor(rawTarget)) continue;

      const withoutFragment = rawTarget.split("#")[0].split("?")[0];
      if (!withoutFragment) continue;

      let decodedPath = withoutFragment;
      try {
        decodedPath = decodeURIComponent(withoutFragment);
      } catch {
        // Keep raw path if URI decoding fails
      }

      const resolved = decodedPath.startsWith("/")
        ? path.resolve(rootDir, decodedPath.slice(1))
        : path.resolve(path.dirname(filePath), decodedPath);

      if (!fs.existsSync(resolved)) {
        errors.push(`Broken relative link in ${relFile}:${i + 1} -> ${rawTarget}`);
      }
    }
  }
}

function checkSecretsInFile(rootDir, filePath, lines, errors) {
  const relFile = toPosixRel(rootDir, filePath);
  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];
    for (const rule of SECRET_RULES) {
      if (rule.regex.test(line)) {
        errors.push(`Potential secret (${rule.name}) in ${relFile}:${i + 1}`);
      }
    }
    CONN_STRING_REGEX.lastIndex = 0;
    let connMatch;
    while ((connMatch = CONN_STRING_REGEX.exec(line)) !== null) {
      const password = connMatch[1];
      if (!PLACEHOLDER_PASSWORD_REGEX.test(password)) {
        errors.push(`Potential secret (Connection string credential) in ${relFile}:${i + 1}`);
      }
    }
  }
}

function checkRfcFiles(rootDir, errors, warnings) {
  const rfcDir = path.join(rootDir, "docs", "rfc");
  if (!fs.existsSync(rfcDir) || !fs.statSync(rfcDir).isDirectory()) return 0;

  const rfcFiles = walkFiles(rfcDir, (_full, name) => {
    const lower = name.toLowerCase();
    return lower.endsWith(".md") && lower !== "_template.md" && lower !== "readme.md";
  });

  const statusLineRegex =
    /^\s*(?:[-*>]\s*)?(?:\*\*|__)?status(?:\*\*|__)?\s*:\s*(?:\*\*|__)?\s*`?([A-Za-z0-9_]+)`?\s*(?:\*\*|__)?\s*$/i;

  for (const filePath of rfcFiles) {
    const relFile = toPosixRel(rootDir, filePath);
    const lines = readNormalizedLines(filePath);
    const headLines = lines.slice(0, 5);
    const matches = [];

    for (const line of headLines) {
      const m = line.match(statusLineRegex);
      if (m) matches.push(m[1].toUpperCase());
    }

    if (matches.length === 0) {
      errors.push(
        `Missing valid 'Status:' in first 5 lines of ${relFile} (expected: ${VALID_RFC_STATUS_LIST.join("|")})`
      );
      continue;
    }
    if (matches.length > 1) {
      errors.push(`Multiple 'Status:' declarations in first 5 lines of ${relFile}`);
      continue;
    }

    const status = matches[0];
    if (!VALID_RFC_STATUSES.has(status)) {
      errors.push(
        `Invalid RFC status '${status}' in ${relFile} (expected: ${VALID_RFC_STATUS_LIST.join("|")})`
      );
      continue;
    }

    if (status === "IMPLEMENTED") {
      warnings.push(
        `RFC marked IMPLEMENTED still active in ${relFile} -- verify promotion to As-Built and archive/clean up`
      );
    }
  }

  return rfcFiles.length;
}

function main() {
  const rootDir = parseArgs(process.argv.slice(2));
  const errors = [];
  const warnings = [];

  if (!fs.existsSync(rootDir) || !fs.statSync(rootDir).isDirectory()) {
    console.error(`[FAIL] Root directory does not exist: ${rootDir}`);
    process.exit(1);
  }

  // 1. Check required root files and line limits
  const rootAgents = path.join(rootDir, "AGENTS.md");
  const rootState = path.join(rootDir, "STATE.md");

  if (!fs.existsSync(rootAgents)) {
    errors.push("Missing required root file: AGENTS.md");
  } else {
    const count = readNormalizedLines(rootAgents).length;
    if (count > MAX_ROOT_AGENTS_LINES) {
      errors.push(`AGENTS.md exceeds line limit: ${count} > ${MAX_ROOT_AGENTS_LINES}`);
    }
  }

  if (!fs.existsSync(rootState)) {
    errors.push("Missing required root file: STATE.md");
  } else {
    const count = readNormalizedLines(rootState).length;
    if (count > MAX_STATE_LINES) {
      errors.push(`STATE.md exceeds line limit: ${count} > ${MAX_STATE_LINES}`);
    }
  }

  // Sub-project AGENTS.md (Monorepo)
  const allAgentsFiles = walkFiles(rootDir, (_full, name) => name === "AGENTS.md");
  for (const filePath of allAgentsFiles) {
    if (path.resolve(filePath) === path.resolve(rootAgents)) continue;
    const count = readNormalizedLines(filePath).length;
    if (count > MAX_SUB_AGENTS_LINES) {
      errors.push(
        `Sub-project ${toPosixRel(rootDir, filePath)} exceeds line limit: ${count} > ${MAX_SUB_AGENTS_LINES}`
      );
    }
  }

  // 2. Gather active Markdown docs for link & secret checks
  const activeMdSet = new Set();
  for (const name of ["AGENTS.md", "STATE.md", "CLAUDE.md", "README.md", "CHANGELOG.md"]) {
    const p = path.join(rootDir, name);
    if (fs.existsSync(p) && fs.statSync(p).isFile()) {
      activeMdSet.add(path.resolve(p));
    }
  }
  for (const p of allAgentsFiles) {
    activeMdSet.add(path.resolve(p));
  }
  for (const p of walkFiles(path.join(rootDir, "docs"), (_full, name) => name.toLowerCase().endsWith(".md"))) {
    activeMdSet.add(path.resolve(p));
  }

  const activeMdFiles = [...activeMdSet].sort();
  for (const filePath of activeMdFiles) {
    const lines = readNormalizedLines(filePath);
    checkLinksInFile(rootDir, filePath, lines, errors);
    checkSecretsInFile(rootDir, filePath, lines, errors);
  }

  // Also scan .env.example for obvious secrets
  const envExample = path.join(rootDir, ".env.example");
  if (fs.existsSync(envExample) && fs.statSync(envExample).isFile()) {
    checkSecretsInFile(rootDir, envExample, readNormalizedLines(envExample), errors);
  }

  // 3. Validate RFC status headers
  const rfcCount = checkRfcFiles(rootDir, errors, warnings);

  for (const warn of warnings) {
    console.log(`[WARN] ${warn}`);
  }
  for (const err of errors) {
    console.error(`[FAIL] ${err}`);
  }

  if (errors.length > 0) {
    console.error(
      `[FAIL] check-docs failed (${errors.length} error(s), ${warnings.length} warning(s), ${activeMdFiles.length} doc(s) scanned, ${rfcCount} RFC(s) checked)`
    );
    process.exit(1);
  }

  console.log(
    `[PASS] check-docs passed (${activeMdFiles.length} doc(s) scanned, ${rfcCount} RFC(s) checked, ${warnings.length} warning(s))`
  );
}

main();
