#!/usr/bin/env node
/** Read-only ai-portable-spec v3.0 workspace checks. Node 20+, no dependencies. */
import fs from "node:fs";
import path from "node:path";

const HEADER = /^<!-- ai-portable-spec: (v2(?:\.1)?|v3\.0) \| tier: (lite|standard|full)(?: \| profiles: ([a-z,]+))? -->$/;
const PROFILES = new Set(["software", "learning", "knowledge", "archive", "case"]);
const TIERS = ["unknown", "lite", "standard", "full"];
const SIGNALS = new Map([
  ["low", 1], ["multi-flow", 2], ["shared", 2],
  ["sensitive", 3], ["money", 3], ["complex-access", 3], ["critical-recovery", 3],
  ["production", 3], ["critical-integration", 3], ["volume", 0], ["unknown", 0],
]);
const LITE_SECTION = /^ {0,3}##\s+(?:RFC|Đang thảo luận \/ Chưa triển khai \(RFC\))\s*$/;
const STATUSES = new Set(["EXPLORING", "READY_TO_BUILD", "IMPLEMENTED", "REJECTED", "SUPERSEDED"]);
const STATUS_LABEL = /^\s*(?:[-*]\s*)?(?:\*\*|__)?status(?:\*\*|__)?\s*:\s*/i;
const STATUS_VALUE = /^(?:\*\*|__)?\s*`?([A-Za-z0-9_]+)`?\s*(?:\*\*|__)?\s*$/;

// Each checker is distributed alone. ReleaseTest compares the literal prompts with resources.
const TEMPLATE_FILES = new Set(["AGENTS.md", "STATE.md", "CLAUDE.md", "docs/spec.md", "docs/README.md"]);
const TEMPLATE_FIELDS = new Set([
  "<Tên workspace>",
  "<việc cần tiếp tục>",
  "<ai được đọc và ghi ở đâu, giới hạn cả tên tệp, bản gốc và ghi chú riêng>",
  "<điểm tra cứu hiện có>",
  "<cách tìm phiên bản, vị trí trích và xử lý mâu thuẫn>",
  "<quy tắc và ngoại lệ theo từng miền, dấu hiệu cần đánh giá lại>",
  "<mốc đối soát hoặc điểm tiếp tục, cách kiểm tra và kết quả mong đợi>",
  "<Tên dự án>",
  "<mục tiêu, người dùng, stack và phiên bản>",
  "<phạm vi, quyền, quy tắc bắt buộc, tệp sinh và vùng đóng băng>",
  "<lệnh verify>",
  "<tín hiệu cần rà, kiểm tra biên và cách phục hồi>",
  "<Ngày, giai đoạn và kết quả thực tế tại điểm dừng.>",
  "<Việc đang làm, thay đổi ngoài Git, giới hạn hoặc điểm chặn nếu có.>",
  "<Lần đối chiếu thành công, phạm vi, mức đã khai báo và mức cần theo bằng chứng. Giữ mốc trước nếu chưa xong.>",
  "<Chưa chạy | PASS | FAIL | Bị chặn>",
  "<thời điểm và phạm vi đã kiểm tra>",
  "<Phần chưa xác minh và nguyên nhân nếu có.>",
  "<Ngày, quyết định gần nhất và liên kết tới tài liệu gốc nếu có.>",
  "<Việc ưu tiên và kết quả cần quan sát.>",
  "<Chỉ giữ mục này nếu có bằng chứng lỗi tồn tại từ trước. Ghi lệnh tái hiện, ảnh hưởng và hướng xử lý.>",
  "<Mô tả hành vi đã kiểm chứng. Đánh dấu [CẦN XÁC NHẬN] cho chi tiết còn thiếu.>",
  "<Ai sử dụng, vấn đề cần giải quyết, luồng chính và giới hạn.>",
  "<Đầu vào, đầu ra, quy tắc, giá trị mặc định, lỗi, tình huống biên và ví dụ giả lập.>",
  "<Điểm vào, thành phần, thứ tự gọi, định dạng dữ liệu và hợp đồng cần giữ.>",
  "<Quyền truy cập, giới hạn an toàn, cấu hình ngoài Git và chỗ quản lý bí mật nếu có.>",
  "<Runtime, phiên bản, điều kiện cài đặt, lệnh cài và cách khôi phục tài sản cần thiết.>",
  "<Cách cấu hình, chạy, kiểm chứng và xử lý lỗi thường gặp.>",
  "<Kịch bản thành công, thất bại và kết quả quan sát được với dữ liệu giả.>",
  "<Tên chủ đề>",
  "<điểm mới, phạm vi, rủi ro và cách kiểm chứng>",
  "<quyết định và căn cứ hoặc “Chưa chốt”>",
  "<lý do nếu có>",
  "<điểm cần chốt nếu có>",
  "<Đặc tả nghiệp vụ>",
  "<Đặc tả giao diện nếu có>",
  "<Quy tắc an toàn và nghiệm thu>",
  "<Kiến trúc và ADR liên quan>",
  "<Đặc tả dữ liệu và giao tiếp>",
  "<Hướng dẫn vận hành>",
  "<YYYY-MM-DD>",
  "<Nhu cầu, ràng buộc hiện tại, mục tiêu và phần nằm ngoài phạm vi.>",
  "<Luồng hoặc phương án đề xuất, giả định, lý do và đánh đổi.>",
  "<Chưa chốt hoặc ghi quyết định, ngày xác nhận và căn cứ.>",
  "<Phương án đã bác bỏ và lý do nếu có.>",
  "<Trường hợp biên, bảo mật, tương thích, dữ liệu hoặc điều kiện vận hành liên quan.>",
  "<Điểm cần xác nhận trước khi triển khai, nếu còn.>",
  "<Điều kiện đầu vào, thao tác, kết quả quan sát được và cách kiểm chứng.>",
  "<Khi đóng, ghi lý do bác bỏ, liên kết tới RFC thay thế hoặc liên kết tới As-Built và bằng chứng kiểm chứng.>",
]);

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

function parseList(value, choices) {
  const items = value.split(",");
  if (new Set(items).size !== items.length || items.some(item => !choices.has(item))) return null;
  return items;
}

function parseHeader(line) {
  const marker = line?.match(HEADER);
  if (!marker) return null;
  const [, version, tier, names] = marker;
  if (version !== "v3.0") return names ? null : { version, tier, primary: "software" };
  const profiles = parseList(names || "", PROFILES);
  return profiles && { version, tier, primary: profiles[0] };
}

function assess({ root, signals }) {
  // Read the declaration only. Never traverse the workspace in this mode.
  const entry = path.join(root, "AGENTS.md");
  if (!fs.lstatSync(root).isDirectory() || !fs.lstatSync(entry).isFile()) {
    fail("IO_ERROR", ".");
    return 1;
  }
  // Every valid header, including a UTF-8 BOM, fits in 256 bytes.
  const line = Buffer.alloc(256);
  const fd = fs.openSync(entry, "r");
  let size = 0;
  try {
    while (size < line.length && fs.readSync(fd, line, size, 1, null)) {
      if (line[size] === 10 || line[size] === 13) break;
      size++;
    }
  } finally {
    fs.closeSync(fd);
  }
  const marker = parseHeader(new TextDecoder("utf-8", { fatal: true }).decode(line.subarray(0, size)));
  if (!marker) {
    fail("SPEC_HEADER", "AGENTS.md");
    return 1;
  }
  const level = Math.max(...signals.map(s => SIGNALS.get(s)));
  let action = "KEEP";
  if (level > TIERS.indexOf(marker.tier)) action = "UPGRADE";
  else if (!level || signals.includes("unknown")) action = "REVIEW";
  console.log("[ASSESS] declared=" + marker.tier, "required=" + TIERS[level], "action=" + action, "verified=no");
  return action === "KEEP" ? 0 : 1;
}

function parseArgs(args) {
  let root, signals, open = false;
  for (let i = 0; i < args.length; i++) {
    const arg = args[i];
    if (arg === "-h" || arg === "--help") return { help: true };
    if (arg === "--open-rfcs" && !open && !signals) open = true;
    else if (arg === "--assess" && !open && !signals) {
      signals = parseList(args[++i] || "", SIGNALS);
      if (!signals) return null;
    } else if (arg === "--root" && !root && args[i+1] && !args[i+1].startsWith("-")) root = args[++i];
    else return null;
  }
  return { root: path.resolve(root || "."), open, signals };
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
function markdown(lines, prompts = false) {
  let fence, htmlEnd, comment = false;
  const blocks = lines.map(raw => {
    const marker = raw.match(/^\s*(?:>\s*)*(`{3,}|~{3,})(.*)$/);
    if (fence) {
      if (marker && marker[1].startsWith(fence) && !marker[2].trim()) fence = null;
      return "";
    }
    const tag = !comment && !htmlEnd && raw.match(/^ {0,3}<(pre|code)(?=[\s>])/i);
    if (tag) htmlEnd = new RegExp("</" + tag[1] + "\\s*>", "i");
    if (htmlEnd) {
      if (htmlEnd.test(raw)) htmlEnd = null;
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
    prompts && span === "`<lệnh verify>`" ? content :
    ticks === "`" && STATUSES.has(content.toUpperCase()) ? span : "x" + span.replace(/[^\n]/g, "")
  ).split("\n");
}

// General link checks keep v2.x extraction. Only workspace sources need
// a closed link or a reference used in the entry text.
const INDENT = /^(?:    | {0,3}\t)/;
function usedRefs(rows) {
  const used = new Set();
  for (const row of rows) {
    if (INDENT.test(row)) continue;
    for (const m of row.matchAll(/(?<!\\)\[([^\[\]]+)\](?:\[([^\[\]]*)\])?(?![\[(:])/g)) {
      used.add((m[2] || m[1]).toLowerCase());
    }
  }
  return used;
}

function validTail(tail, reference) {
  const prefix = /^(?:\s+(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\([^()]*\)))?\s*/.exec(tail)[0];
  return reference ? prefix.length === tail.length : tail[prefix.length] === ")";
}

function destination(value, strict, reference) {
  if (value.startsWith("<")) {
    const end = value.indexOf(">");
    if (end < 0 || value.slice(1, end).includes("<")) return null;
    if (strict && !validTail(value.slice(end + 1), reference)) return "";
    return value.slice(1, end);
  }
  let depth = 0, i = 0;
  for (; i < value.length; i++) {
    if (value[i] === "\\" && i + 1 < value.length) i++;
    else if (/\s/.test(value[i])) break;
    else if (value[i] === "(") depth++;
    else if (value[i] === ")") {
      if (!depth) break;
      depth--;
    }
  }
  if (strict && (depth || !validTail(value.slice(i), reference))) return "";
  return value.slice(0, i);
}

function* localLinks(line, used) {
  if (used && INDENT.test(line)) return;
  const targets = /(?<!\\)\[(?:[^\[\]\\]|\\.|\[[^\]]*\])*\]\(\s*|^ {0,3}\[[^\]]+\]:\s*/g;
  for (const match of line.matchAll(targets)) {
    const reference = match[0].trimEnd().endsWith(":");
    if (used && reference && !used.has(match[0].trim().slice(1, -2).toLowerCase())) continue;
    const raw = destination(line.slice(match.index + match[0].length), !!used, reference);
    if (raw === null) {
      yield "";
      continue;
    }
    const target = raw.split(/[?#]/, 1)[0];
    if (!target || /^(?:[a-z][a-z\d+.-]*:|\/\/)/i.test(target)) continue;
    try {
      const unescaped = target.replace(/\\([()\\ ])/g, "$1");
      yield decodeURIComponent(unescaped.replace(/%(?![0-9a-f]{2})/gi, "%25"));
    } catch {
      yield "";
    }
  }
}

function targetStat(root, file, target) {
  const local = target.replaceAll("\\", "/");
  if (!local || /[:\0]/.test(local) || local.startsWith("//")) return null;
  let current = local.startsWith("/") ? root : path.dirname(path.join(root, file));
  try {
    let info = fs.lstatSync(current, { bigint: true });
    for (const part of local.split("/")) {
      if (part === "." || !part) continue;
      if (!info.isDirectory()) return null;
      if (part === "..") {
        if (current === root) return null;
        current = path.dirname(current);
      } else {
        current = path.join(current, part);
      }
      info = fs.lstatSync(current, { bigint: true });
      if (!info.isDirectory() && !info.isFile()) return null;
    }
    return info;
  } catch {
    return null;
  }
}

function checkRfc(file, rows, start, end, open) {
  rfcs++;
  let status, line;
  for (let i = start; i < end; i++) {
    if (INDENT.test(rows[i])) continue;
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

function checkStructure(files, marker, liteHeading, hasSource) {
  function requireFile(file) {
    if (!files.has(file)) fail("MISSING_FILE", file);
    else if (!files.get(file)) fail("EMPTY_FILE", file);
  }
  requireFile("AGENTS.md");
  if (marker && marker.primary !== "software") {
    if (files.has("STATE.md")) requireFile("STATE.md");
    if (!hasSource) fail("WORKSPACE_SOURCE", "AGENTS.md");
    return;
  }
  requireFile("STATE.md");
  if (!files.get("AGENTS.md")) return;
  if (!marker) return fail("SPEC_HEADER", "AGENTS.md");
  if (marker.version === "v2") return warn("LEGACY_V2", "AGENTS.md");
  if (marker.tier === "lite") {
    requireFile("docs/spec.md");
    if (files.get("docs/spec.md") && !liteHeading) fail("TIER_STRUCTURE", "docs/spec.md");
    return;
  }
  for (const file of ["docs/README.md", "docs/rfc/_template.md", "CHANGELOG.md", ".env.example"]) {
    requireFile(file);
  }
  if (marker.tier === "full" && ![...files].some(([file, nonempty]) => nonempty && /^docs\/adr\/[^/]+\.md$/i.test(file))) {
    fail("TIER_STRUCTURE", "docs/adr");
  }
}

function check({ root, open }) {
  if (!fs.lstatSync(root).isDirectory()) return fail("IO_ERROR", ".");
  const files = new Map();
  let marker, liteHeading;
  const sources = new Set(), blank = new Set();
  const identity = info => String(info.dev) + ":" + info.ino;
  // Resolve the marker before files sorting before A.
  const paths = [...walk(root)].sort();
  const entryIndex = paths.indexOf("AGENTS.md");
  if (entryIndex > 0) paths.unshift(...paths.splice(entryIndex, 1));
  for (const file of paths) {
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
    const nonempty = lines.some(line => /[^\p{White_Space}\p{Cc}\p{Cf}]/u.test(line));
    if ((rfc || file.endsWith("/AGENTS.md")) && !nonempty) fail("EMPTY_FILE", file);
    if (!open) {
      files.set(file, nonempty);
      if (file === "AGENTS.md") marker = parseHeader(lines[0]);
      const limit = file === "STATE.md" ? 60 : name === "AGENTS.md" ? (file === name ? 150 : 80) : Infinity;
      if (lines.length > limit) fail("LINE_LIMIT", file, limit + 1);
      lines.forEach((line, i) => {
        if (hasSecret(line)) fail("SECRET", file, i + 1);
      });
      if (name === ".env.example") continue;
      if (!nonempty && marker && marker.primary !== "software") {
        blank.add(identity(fs.lstatSync(path.join(root, file), { bigint: true })));
      }
      docs++;
    }
    if (!open && marker?.version === "v3.0" && (TEMPLATE_FILES.has(file) || rfc)) {
      markdown(lines, true).forEach((row, i) => {
        if (!INDENT.test(row) && (row.match(/<[^<>\n]+>/g) || []).some(p => TEMPLATE_FIELDS.has(p))) {
          fail("TEMPLATE_FIELD", file, i + 1);
        }
      });
    }
    const rows = markdown(lines);
    if (!open) rows.forEach((prose, i) => {
      for (const target of localLinks(prose)) {
        if (!targetStat(root, file, target)) fail("BROKEN_LINK", file, i + 1);
      }
    });
    if (!open && file === "AGENTS.md" && marker && marker.primary !== "software") {
      const entry = identity(fs.lstatSync(path.join(root, file), { bigint: true }));
      const used = usedRefs(rows);
      for (const row of rows) {
        for (const target of localLinks(row, used)) {
          const info = targetStat(root, file, target);
          if (info?.isFile() && info.size > 0n && identity(info) !== entry) sources.add(identity(info));
        }
      }
    }
    if (rfc) checkRfc(file, rows, 0, rows.length, open);
    if (spec) {
      const found = checkLite(file, rows, open);
      if (file === "docs/spec.md") liteHeading = found;
    }
  }
  if (!open) checkStructure(files, marker, liteHeading, [...sources].some(id => !blank.has(id)));
}

function main() {
  const options = parseArgs(process.argv.slice(2));
  if (!options || options.help) {
    const file = path.basename(process.argv[1]);
    const program = !unsafeName(file) && /^[a-zA-Z0-9_.-]+$/.test(file) ? file : "<checker>";
    const usage = `Usage: node ${program} [--root PATH] [--open-rfcs | --assess SIGNALS]`;
    if (!options) console.error("[FAIL] USAGE", usage);
    else {
      console.log(usage);
      console.log("SIGNALS (comma-separated): " + [...SIGNALS.keys()].join(","));
    }
    return options ? 0 : 2;
  }
  if (options.signals) return assess(options);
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
