#!/usr/bin/env node
/** Read-only ai-portable-spec v2.1 docs gate. Node 20+, no dependencies. */
import fs from "node:fs";
import path from "node:path";

const HEADER = /^<!-- ai-portable-spec: (v2(?:\.1)?) \| tier: (lite|standard|full) -->$/;
const LITE_SECTION = /^ {0,3}##\s+(?:RFC|Đang thảo luận \/ Chưa triển khai \(RFC\))\s*$/;
const STATUSES = new Set(["EXPLORING", "READY_TO_BUILD", "IMPLEMENTED", "REJECTED", "SUPERSEDED"]);
const STATUS_LABEL = /^\s*(?:[-*]\s*)?(?:\*\*|__)?status(?:\*\*|__)?\s*:\s*/i;
const STATUS_VALUE = /^(?:\*\*|__)?\s*`?([A-Za-z0-9_]+)`?\s*(?:\*\*|__)?\s*$/;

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
  ".idea",
  ".vscode",
]);

const SECRET_RULES = [
  /-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----/,
  /\bAKIA[0-9A-Z]{16}\b/,
  /\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b/,
  /\bgithub_pat_[A-Za-z0-9_]{22,}\b/,
  /\bsk-ant-[A-Za-z0-9_-]{20,}\b/,
  /\b(?:sk-proj-|sk_live_|rk_live_)[A-Za-z0-9_-]{20,}\b/,
  /\bsk-[A-Za-z0-9]{32,}\b/,
  /\bAIza[0-9A-Za-z_-]{35}\b/,
  /\bxox[baprs]-[0-9A-Za-z-]{10,}\b/,
  /\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b/,
];

const CONN_STRING_REGEX =
  /(?:postgres(?:ql)?|mongodb(?:\+srv)?|mysql|redis|amqp):\/\/[^:\s'"`<>]+:([^@\s'"`]+)@/gi;

const PLACEHOLDER_PASSWORD_REGEX =
  /^(?:<[^>]+>|\$\{[^}]+\}|YOUR_[A-Z0-9_]+|REPLACE_[A-Z0-9_]+|CHANGE_?ME|PASSWORD|PASS|SECRET|EXAMPLE|DUMMY|PLACEHOLDER|XXX+|\*+|\.{3,})$/i;

function hasSecret(value) {
  if (SECRET_RULES.some(pattern => pattern.test(value))) return true;
  for (const match of value.matchAll(CONN_STRING_REGEX)) {
    if (!PLACEHOLDER_PASSWORD_REGEX.test(match[1])) return true;
  }
  return false;
}

function unsafeName(name) {
  for (let i = 0; i < 4; i++) {
    if (hasSecret(name) || /[\p{C}\p{Zl}\p{Zp}]/u.test(name)) return true;
    if (!/%[0-9a-f]{2}/i.test(name)) return false;
    try {
      name = decodeURIComponent(name.replace(/%(?![0-9a-f]{2})/gi, "%25"));
    } catch {
      return true;
    }
  }
  return true;
}

function location(file, line) {
  return (unsafeName(file) ? "[redacted]" : file) + ":" + line;
}

let errors = 0, warnings = 0, docs = 0, rfcs = 0;

function fail(code, file, line = 1) {
  errors++;
  console.error("[FAIL]", code, location(file, line));
}

function warn(code, file, line = 1) {
  warnings++;
  console.log("[WARN]", code, location(file, line));
}

function parseArgs(args) {
  let root, open = false;
  for (let i = 0; i < args.length; i++) {
    const arg = args[i];
    if (arg === "-h" || arg === "--help") return { help: true };
    if (arg === "--open-rfcs" && !open) open = true;
    else if (arg === "--root" && !root && args[i+1] && !args[i+1].startsWith("-")) root = args[++i];
    else return null;
  }
  return { root: path.resolve(root || "."), open };
}

// Derive required-file presence from this walk, never from a direct read
// through a possibly linked parent. Dirent excludes symlinks and junctions.
function* walk(root, dir = "") {
  let entries;
  try {
    entries = fs.readdirSync(path.join(root, dir), { withFileTypes: true });
  } catch {
    fail("IO_ERROR", dir || ".");
    return;
  }
  for (const entry of entries) {
    const file = dir ? dir + "/" + entry.name : entry.name;
    if (entry.isDirectory()) {
      if (IGNORED_DIRS.has(entry.name) || /(?:^|\/)docs\/archive$/i.test(file)) continue;
      yield* walk(root, file);
    } else if (entry.isFile() && (/\.md$/i.test(file) || entry.name === ".env.example")) {
      yield file;
    }
  }
}

function readLines(root, file) {
  const bytes = fs.readFileSync(path.join(root, file));
  const text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
  return text ? text.replace(/\r\n?/g, "\n").replace(/\n$/, "").split("\n") : [];
}

// Preserve line offsets and code-only link labels. Keep backticks around
// literal status names, since they are allowed by the legacy declaration.
function markdown(lines) {
  let fence, comment = false;
  const blocks = lines.map(raw => {
    const marker = raw.match(/^\s*(?:>\s*)*(`{3,}|~{3,})(.*)$/);
    if (fence) {
      if (marker && marker[1].startsWith(fence) && !marker[2].trim()) fence = null;
      return "";
    }
    if (marker && !comment) {
      fence = marker[1];
      return "";
    }
    let visible = "", i = 0;
    while (i < raw.length) {
      if (comment) {
        const end = raw.indexOf("-->", i);
        if (end < 0) break;
        comment = false;
        i = end + 3;
      } else {
        const start = raw.indexOf("<!--", i);
        if (start < 0) return visible + raw.slice(i);
        visible += raw.slice(i, start);
        comment = true;
        i = start + 4;
      }
    }
    return visible;
  });
  const inline = /(?<![\\`])(`+)(?!`)(.*?)(?<!`)\1(?!`)/gs;
  return blocks.join("\n").replace(inline, (span, ticks, content) =>
    ticks === "`" && STATUSES.has(content.toUpperCase()) ? span : "x" + span.replace(/[^\n]/g, "")
  ).split("\n");
}

function destination(value) {
  if (value.startsWith("<")) {
    const end = value.indexOf(">");
    return end < 0 ? "" : value.slice(1, end);
  }
  let depth = 0, i = 0;
  for (; i < value.length; i++) {
    if (value[i] === "\\" && i + 1 < value.length) i++;
    else if (/\s/.test(value[i])) break;
    else if (value[i] === "(") depth++;
    else if (value[i] === ")" && depth-- === 0) break;
  }
  return value.slice(0, i).replace(/\\([()\\ ])/g, "$1");
}

function* localLinks(line) {
  const targets = /(?<!\\)\[(?:[^\[\]\\]|\\.|\[[^\]]*\])*\]\(\s*|^ {0,3}\[[^\]]+\]:\s*/g;
  for (const match of line.matchAll(targets)) {
    const target = destination(line.slice(match.index + match[0].length)).split(/[?#]/, 1)[0];
    if (!target || /^(?:[a-z][a-z\d+.-]*:|\/\/)/i.test(target)) continue;
    try {
      yield decodeURIComponent(target.replace(/%(?![0-9a-f]{2})/gi, "%25"));
    } catch {
      yield "";
    }
  }
}

function linkExists(root, file, target) {
  const local = target.replaceAll("\\", "/");
  if (!local || /[:\0]/.test(local) || local.startsWith("//")) return false;
  let current = local.startsWith("/") ? root : path.dirname(path.join(root, file));
  let directory = true;
  try {
    for (const part of local.split("/")) {
      if (part === "." || !part) continue;
      if (!directory) return false;
      if (part === "..") {
        if (current === root) return false;
        current = path.dirname(current);
      } else {
        current = path.join(current, part);
        const stat = fs.lstatSync(current);
        directory = stat.isDirectory();
        if (!directory && !stat.isFile()) return false;
      }
    }
    return true;
  } catch {
    return false;
  }
}

function checkRfc(file, rows, start, end, open) {
  rfcs++;
  let status, line;
  for (let i = start; i < end; i++) {
    const label = rows[i].match(STATUS_LABEL);
    if (!label) continue;
    const value = rows[i].slice(label[0].length).match(STATUS_VALUE)?.[1].toUpperCase();
    if (status || i >= start + 5 || !STATUSES.has(value)) return fail("RFC_STATUS", file, i + 1);
    status = value;
    line = i + 1;
  }
  if (!status) return fail("RFC_STATUS", file, start + 1);
  if (open) {
    if (status === "EXPLORING" || status === "READY_TO_BUILD") console.log(location(file, line), status);
    return;
  }
  if (status === "IMPLEMENTED") warn("RFC_IMPLEMENTED", file, line);
  const section = rows.slice(start, end);
  if (status === "SUPERSEDED" && !section.some(row =>
    [...localLinks(row)].some(target => /\.md$/i.test(target))
  )) warn("RFC_REPLACEMENT", file, line);
  if (status === "READY_TO_BUILD" && section.some(row => row.includes("[CẦN XÁC NHẬN]"))) {
    warn("RFC_OPEN_QUESTION", file, line);
  }
}

function checkLite(file, rows, open) {
  let inside = false, found = false, start;
  for (let i = 0; i <= rows.length; i++) {
    const line = rows[i] || "";
    const boundary = i === rows.length || /^ {0,3}#{1,2}(?:\s|$)/.test(line);
    const topic = /^ {0,3}###(?:\s|$)/.test(line);
    if (start !== undefined && (boundary || topic)) {
      checkRfc(file, rows, start, i, open);
      start = undefined;
    }
    if (boundary) {
      inside = LITE_SECTION.test(line);
      found ||= inside;
    }
    if (inside && topic) start = i;
  }
  return found;
}

function checkStructure(files, header, liteHeading) {
  function requireFile(file) {
    if (!files.has(file)) fail("MISSING_FILE", file);
    else if (!files.get(file)) fail("EMPTY_FILE", file);
  }
  requireFile("AGENTS.md");
  requireFile("STATE.md");
  if (!files.get("AGENTS.md")) return;
  const spec = header?.match(HEADER);
  if (!spec) return fail("SPEC_HEADER", "AGENTS.md");
  if (spec[1] === "v2") return warn("LEGACY_V2", "AGENTS.md");
  if (spec[2] === "lite") {
    requireFile("docs/spec.md");
    if (files.get("docs/spec.md") && !liteHeading) fail("TIER_STRUCTURE", "docs/spec.md");
    return;
  }
  for (const file of ["docs/README.md", "docs/rfc/_template.md", "CHANGELOG.md", ".env.example"]) {
    requireFile(file);
  }
  if (spec[2] === "full" && ![...files].some(([file, nonempty]) => nonempty && /^docs\/adr\/[^/]+\.md$/i.test(file))) {
    fail("TIER_STRUCTURE", "docs/adr");
  }
}

function check({ root, open }) {
  if (!fs.lstatSync(root).isDirectory()) return fail("IO_ERROR", ".");
  const files = new Map();
  let header, liteHeading;
  for (const file of [...walk(root)].sort()) {
    const name = path.posix.basename(file);
    const rfc = /(?:^|\/)docs\/rfc\//i.test(file) && /\.md$/i.test(file) && !/^(?:readme|_template)\.md$/i.test(name);
    const spec = /(?:^|\/)docs\/spec\.md$/i.test(file);
    if (open && !rfc && !spec) continue;
    if (unsafeName(file)) fail("SECRET", file);
    let lines;
    try {
      lines = readLines(root, file);
    } catch {
      fail("IO_ERROR", file);
      continue;
    }
    const nonempty = lines.some(line => line.trim());
    if ((rfc || file.endsWith("/AGENTS.md")) && !nonempty) fail("EMPTY_FILE", file);
    if (!open) {
      files.set(file, nonempty);
      if (file === "AGENTS.md") header = lines[0];
      const limit = file === "STATE.md" ? 60 : name === "AGENTS.md" ? (file === name ? 150 : 80) : Infinity;
      if (lines.length > limit) fail("LINE_LIMIT", file, limit + 1);
      lines.forEach((line, i) => {
        if (hasSecret(line)) fail("SECRET", file, i + 1);
      });
      if (name === ".env.example") continue;
      docs++;
    }
    const rows = markdown(lines);
    if (!open) rows.forEach((prose, i) => {
      for (const target of localLinks(prose)) {
        if (!linkExists(root, file, target)) fail("BROKEN_LINK", file, i + 1);
      }
    });
    if (rfc) checkRfc(file, rows, 0, rows.length, open);
    if (spec) {
      const found = checkLite(file, rows, open);
      if (file === "docs/spec.md") liteHeading = found;
    }
  }
  if (!open) checkStructure(files, header, liteHeading);
}

function main() {
  const options = parseArgs(process.argv.slice(2));
  if (!options || options.help) {
    const file = path.basename(process.argv[1]);
    const program = !unsafeName(file) && /^[a-zA-Z0-9_.-]+$/.test(file) ? file : "<checker>";
    const usage = `Usage: node ${program} [--root PATH] [--open-rfcs]`;
    if (!options) console.error("[FAIL] USAGE", usage);
    else console.log(usage);
    return options ? 0 : 2;
  }
  check(options);
  if (!options.open) {
    const report = errors ? console.error : console.log;
    report(errors ? "[FAIL]" : "[PASS]", "check-docs", docs, "docs,", rfcs, "RFCs,", errors, "errors,", warnings, "warnings");
  }
  return errors ? 1 : 0;
}

try {
  process.exitCode = main();
} catch {
  fail("IO_ERROR", ".");
  process.exitCode = 1;
}
