#!/usr/bin/env python3
"""Read-only ai-portable-spec v3.0 workspace checks. Python 3.10+ stdlib."""

from __future__ import annotations

import os
import re
import stat
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

HEADER = re.compile(
    r"<!-- ai-portable-spec: (v2(?:\.1)?|v3\.0) \| tier: (lite|standard|full)"
    r"(?: \| profiles: ([a-z,]+))? -->"
)
PROFILES = {"software", "learning", "knowledge", "archive", "case"}
TIERS = ("unknown", "lite", "standard", "full")
SIGNALS = {
    "low": 1, "multi-flow": 2, "shared": 2,
    "sensitive": 3, "money": 3, "complex-access": 3, "critical-recovery": 3,
    "production": 3, "critical-integration": 3, "volume": 0, "unknown": 0,
}
LITE_SECTION = re.compile(r"^ {0,3}##\s+(?:RFC|Đang thảo luận / Chưa triển khai \(RFC\))\s*$")
OPEN = {"EXPLORING", "READY_TO_BUILD"}
STATUSES = OPEN | {"REJECTED", "IMPLEMENTED", "SUPERSEDED"}
STATUS_PREFIX = re.compile(r"^\s*(?:[-*]\s*)?(?:\*\*|__)?status(?:\*\*|__)?\s*:", re.I | re.ASCII)
STATUS_VALUE = re.compile(r"\s*(?:\*\*|__)?\s*`?([a-zA-Z0-9_]+)`?\s*(?:\*\*|__)?\s*")

# Each checker is distributed alone. Keep literal prompts in sync with resources via ReleaseTest.
TEMPLATE_FILES = {"AGENTS.md", "STATE.md", "CLAUDE.md", "docs/spec.md", "docs/README.md"}
TEMPLATE_FIELDS = {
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
}

IGNORED_DIRS = {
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
}

SECRET_RULES = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----", re.ASCII),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b", re.ASCII),
    re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b", re.ASCII),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b", re.ASCII),
    re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b", re.ASCII),
    re.compile(r"\b(?:sk-proj-|sk_live_|rk_live_)[A-Za-z0-9_-]{20,}\b", re.ASCII),
    re.compile(r"\bsk-[A-Za-z0-9]{32,}\b", re.ASCII),
    re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b", re.ASCII),
    re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b", re.ASCII),
    re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b", re.ASCII),
]

CONN_STRING_REGEX = re.compile(
    r"(?:postgres(?:ql)?|mongodb(?:\+srv)?|mysql|redis|amqp)://[^:\s'\"`<>]+:([^@\s'\"`]+)@",
    re.IGNORECASE,
)

PLACEHOLDER_PASSWORD_REGEX = re.compile(
    r"^(?:<[^>]+>|\$\{[^}]+\}|YOUR_[A-Z0-9_]+|REPLACE_[A-Z0-9_]+|CHANGE_?ME|PASSWORD|PASS|SECRET|EXAMPLE|DUMMY|PLACEHOLDER|XXX+|\*+|\.{3,})$",
    re.IGNORECASE,
)


def has_secret(text: str) -> bool:
    if any(rule.search(text) for rule in SECRET_RULES):
        return True
    return any(
        not PLACEHOLDER_PASSWORD_REGEX.fullmatch(match[1])
        for match in CONN_STRING_REGEX.finditer(text)
    )


def unsafe_name(name: str) -> bool:
    # Mirror Node's bounded decoding. Do not print controls or suspicious paths.
    for _ in range(4):
        if has_secret(name) or any(unicodedata.category(c) in {"Zl", "Zp"} or
                                   unicodedata.category(c).startswith("C") for c in name):
            return True
        if not re.search(r"%[a-f0-9]{2}", name, re.I):
            return False
        try:
            name = unquote(name, errors="strict")
        except UnicodeError:
            return True
    return True


def source_label(name: str) -> str:
    return "[redacted]" if unsafe_name(name) else name


def is_link(info) -> bool:
    # Python 3.10 has no Path.is_junction(). Skip all Windows reparse points.
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def parse_list(value, choices):
    items = value.split(",")
    if len(set(items)) != len(items) or not all(item in choices for item in items):
        return None
    return items


def parse_header(line: str):
    marker = HEADER.fullmatch(line)
    if not marker:
        return None
    version, tier, names = marker.groups()
    if version != "v3.0":
        return (version, tier, "software") if names is None else None
    profiles = parse_list(names or "", PROFILES)
    return (version, tier, profiles[0]) if profiles else None


def assess(root: Path, signals: list[str]) -> int:
    # Read the declaration only. No inventory, payload inspection or inference.
    path = root / "AGENTS.md"
    info = path.lstat()
    if is_link(info) or not stat.S_ISREG(info.st_mode):
        raise OSError
    line = bytearray()
    with path.open("rb", buffering=0) as stream:
        # Every valid header, including a UTF-8 BOM, fits in 256 bytes.
        while len(line) < 256 and (byte := stream.read(1)) not in (b"", b"\r", b"\n"):
            line.extend(byte)
    marker = parse_header(line.decode("utf-8-sig"))
    if not marker:
        print("[FAIL] SPEC_HEADER AGENTS.md:1", file=sys.stderr)
        return 1
    declared = marker[1]
    level = max(SIGNALS[s] for s in signals)
    if level > TIERS.index(declared):
        action = "UPGRADE"
    elif not level or "unknown" in signals:
        action = "REVIEW"
    else:
        action = "KEEP"
    print(f"[ASSESS] declared={declared} required={TIERS[level]} action={action} verified=no")
    return int(action != "KEEP")


def is_rfc(name: str) -> bool:
    return "/docs/rfc/" in "/" + name.lower() and name.rsplit("/", 1)[-1].lower() not in {
        "readme.md", "_template.md"
    }


def walk(root: Path):
    # Inspect each component before descending, including required tier artifacts.
    pending = [root]
    while pending:
        directory = pending.pop()
        for path in directory.iterdir():
            info = path.lstat()
            if is_link(info):
                continue
            if stat.S_ISDIR(info.st_mode):
                archive = path.parent.name.lower() == "docs" and path.name.lower() == "archive"
                if path.name in IGNORED_DIRS or archive:
                    continue
                pending.append(path)
            elif stat.S_ISREG(info.st_mode) and (
                path.name.lower().endswith(".md") or path.name == ".env.example"
            ):
                yield path.relative_to(root).as_posix()


# Mask code and comments without shifting line numbers. A placeholder inside a
# link label preserves [`code`](path). Retain backticks on Status values only.
FENCE = re.compile(r"^\s*(?:>\s*)*(`{3,}|~{3,})")
INLINE = re.compile(r"(?<!\\)(?<!`)(`+)(?!`)(.*?)(?<!`)\1(?!`)", re.S)


def prose(lines: list[str], *, prompts=False) -> list[str]:
    blocks = []
    closing = None
    comment = False
    html_end = None
    for line in lines:
        if closing:
            if closing.fullmatch(line):
                closing = None
            blocks.append("")
            continue
        if not comment and (tag := re.match(r" {0,3}<(pre|code)(?=[\s>])", line, re.I)):
            if not html_end:
                html_end = re.compile(r"</" + tag[1] + r"\s*>", re.I)
        if html_end:
            if html_end.search(line):
                html_end = None
            blocks.append("")
            continue
        if not comment and (opening := FENCE.match(line)):
            run = opening[1]
            closing = re.compile(rf"\s*(?:>\s*)*{run[0]}{{{len(run)},}}\s*")
            blocks.append("")
            continue
        visible = ""
        while line:
            if comment:
                _, end, line = line.partition("-->")
                comment = not end
            else:
                part, start, line = line.partition("<!--")
                visible += part
                comment = bool(start)
        blocks.append(visible)
    if not blocks:
        return []

    def mask(match):
        if prompts and match[0] == "`<lệnh verify>`":
            return match[2]
        if match[1] == "`" and match[2].upper() in STATUSES:
            return match[0]
        return "x" + "\n" * match[0].count("\n")

    return INLINE.sub(mask, "\n".join(blocks)).split("\n")


LINK = re.compile(r"(?<!\\)\[(?:\\.|[^\[\]\\]|\[[^\]]*\])*\]\(")
REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*")


# A workspace source must be usable in the entry text. General link checks
# keep the old, more permissive extraction for documents and v2.x.
REF_USE = re.compile(r"(?<!\\)\[([^\[\]]+)\](?:\[([^\[\]]*)\])?(?![\[(:])")
TITLE = re.compile(r"""(?:\s+(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\([^()]*\)))?\s*""")
INDENT = re.compile(r"^(?:    | {0,3}\t)")


def used_refs(lines):
    return {(m[2] or m[1]).lower() for line in lines if not INDENT.match(line)
            for m in REF_USE.finditer(line)}


def destination(text: str, strict=False, reference=False) -> str | None:
    text = text.lstrip()
    if text.startswith("<"):
        target, end, tail = text[1:].partition(">")
        if not end or "<" in target:
            return None  # Malformed delimiter, distinct from an empty or anchor-only link.
        return target if not strict or valid_tail(tail, reference) else ""
    depth = 0
    escaped = False
    for index, char in enumerate(text):
        if escaped:
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "(":
            depth += 1
        elif char == ")" and depth:
            depth -= 1
        elif char == ")" or char.isspace():
            if strict and (depth or not valid_tail(text[index:], reference)):
                return ""
            return text[:index]
    return "" if strict and (depth or not reference) else text


def valid_tail(tail, reference):
    match = TITLE.match(tail)
    return match.end() == len(tail) if reference else tail.startswith(")", match.end())


def local_links(lines: list[str], *, sources=False):
    used = used_refs(lines) if sources else set()
    for number, line in enumerate(lines, 1):
        if sources and INDENT.match(line):
            continue
        for match in (*REFERENCE.finditer(line), *LINK.finditer(line)):
            reference = match.re is REFERENCE
            if sources and reference and match[0].strip()[1:-2].lower() not in used:
                continue
            target = destination(line[match.end():], sources, reference)
            if target is None:
                yield number, ""
                continue
            if re.match(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)", target):
                continue
            path = re.split(r"[?#]", target, maxsplit=1)[0]
            if path:
                try:
                    yield number, unquote(re.sub(r"\\([()\\ ])", r"\1", path), errors="strict")
                except UnicodeError:
                    yield number, ""


def target_stat(root: Path, name: str, target: str) -> os.stat_result | None:
    target = target.replace("\\", "/")
    if not target or target.startswith("//") or ":" in target or "\0" in target:
        return None
    current = root if target.startswith("/") else (root / name).parent
    try:
        info = current.lstat()
        for part in target.split("/"):
            if part in {"", "."}:
                continue
            if not stat.S_ISDIR(info.st_mode):
                return None
            if part == "..":
                if current == root:
                    return None
                current = current.parent
            else:
                current = current / part
            info = current.lstat()
            if is_link(info) or not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
                return None
        return info
    except (OSError, ValueError):
        return None


class Check:
    def __init__(self, root: Path, listing: bool):
        self.root = root
        self.listing = listing
        self.errors = self.warnings = self.docs = self.rfcs = 0
        self.nonempty = set()
        self.version = None
        self.tier = None
        self.primary = "software"
        self.lite_heading = False
        self.sources = set()
        self.blank = set()

    def report(self, code: str, name: str, line: int = 1, *, warn=False):
        label = source_label(name)
        if warn:
            if self.listing:
                return
            self.warnings += 1
            print(f"[WARN] {code} {label}:{line}")
        else:
            self.errors += 1
            print(f"[FAIL] {code} {label}:{line}", file=sys.stderr)

    def rfc(self, name: str, lines: list[str], start: int = 1):
        self.rfcs += 1
        declarations = []
        for index, line in enumerate(lines):
            if INDENT.match(line):
                continue
            if prefix := STATUS_PREFIX.match(line):
                value = STATUS_VALUE.fullmatch(line[prefix.end():])
                declarations.append((index, value[1].upper() if value else ""))
        if not declarations:
            self.report("RFC_STATUS", name, start)
            return
        index, status = declarations[-1]
        number = start + index
        if len(declarations) != 1 or index >= 5 or status not in STATUSES:
            self.report("RFC_STATUS", name, number)
        elif self.listing:
            if status in OPEN:
                label = source_label(name)
                print(f"{label}:{number} {status}")
        elif status == "IMPLEMENTED":
            self.report("RFC_IMPLEMENTED", name, number, warn=True)
        elif status == "SUPERSEDED" and not any(
            path.lower().endswith(".md") for _, path in local_links(lines)
        ):
            self.report("RFC_REPLACEMENT", name, number, warn=True)
        elif status == "READY_TO_BUILD" and any("[CẦN XÁC NHẬN]" in line for line in lines):
            self.report("RFC_OPEN_QUESTION", name, number, warn=True)

    def lite(self, name: str, lines: list[str]):
        active = False
        topic = None
        for index in range(len(lines) + 1):
            line = lines[index] if index < len(lines) else ""
            boundary = index == len(lines) or re.match(r"^ {0,3}#{1,2}(?:\s|$)", line)
            heading = re.match(r"^ {0,3}###(?:\s|$)", line)
            if topic is not None and (boundary or heading):
                self.rfc(name, lines[topic:index], topic + 1)
                topic = None
            if boundary:
                active = bool(LITE_SECTION.fullmatch(line))
                if name == "docs/spec.md" and active:
                    self.lite_heading = True
            if active and heading:
                topic = index

    def inspect(self, name: str):
        rfc = is_rfc(name) and name.lower().endswith(".md")
        spec = ("/" + name.lower()).endswith("/docs/spec.md")
        if self.listing and not (rfc or spec):
            return
        if unsafe_name(name):
            self.report("SECRET", name)
        try:
            raw = (self.root / name).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            self.report("IO_ERROR", name)
            return
        lines = raw.removesuffix("\n").split("\n") if raw else []
        nonempty = any(not c.isspace() and unicodedata.category(c) not in {"Cc", "Cf"} for c in raw)
        if not nonempty and (rfc or name.endswith("/AGENTS.md")):
            self.report("EMPTY_FILE", name)
        if not self.listing:
            if nonempty:
                self.nonempty.add(name)
            elif name.lower().endswith(".md") and self.primary != "software":
                info = (self.root / name).lstat()
                self.blank.add((info.st_dev, info.st_ino))
            for number, line in enumerate(lines, 1):
                if has_secret(line):
                    self.report("SECRET", name, number)
            if name.rsplit("/", 1)[-1] == ".env.example":
                return
            self.docs += 1
            if name == "AGENTS.md":
                marker = parse_header(lines[0] if lines else "")
                if not marker:
                    self.report("SPEC_HEADER", name)
                else:
                    self.version, self.tier, self.primary = marker
                    if self.version == "v2":
                        self.report("LEGACY_V2", name, warn=True)
            limit = {"AGENTS.md": 150, "STATE.md": 60}.get(name)
            if name.endswith("/AGENTS.md"):
                limit = 80
            if limit and len(lines) > limit:
                self.report("LINE_LIMIT", name, limit + 1)
        if self.version == "v3.0" and (name in TEMPLATE_FILES or rfc):
            for number, line in enumerate(prose(lines, prompts=True), 1):
                if not INDENT.match(line) and any(p in TEMPLATE_FIELDS for p in re.findall(r"<[^<>\n]+>", line)):
                    self.report("TEMPLATE_FIELD", name, number)
        visible = prose(lines)
        if not self.listing:
            for number, target in local_links(visible):
                if target_stat(self.root, name, target) is None:
                    self.report("BROKEN_LINK", name, number)
            if name == "AGENTS.md" and self.primary != "software":
                entry = (self.root / name).lstat()
                for _, target in local_links(visible, sources=True):
                    info = target_stat(self.root, name, target)
                    if info and info.st_size and stat.S_ISREG(info.st_mode) and not os.path.samestat(info, entry):
                        self.sources.add((info.st_dev, info.st_ino))
        if rfc:
            self.rfc(name, visible)
        if spec:
            self.lite(name, visible)

    def run(self) -> int:
        # Resolve the marker before any other file, including names sorting before A.
        files = sorted(walk(self.root), key=lambda name: (name != "AGENTS.md", name))
        for name in files:
            self.inspect(name)
        if not self.listing:
            if self.primary != "software" and not self.sources - self.blank:
                self.report("WORKSPACE_SOURCE", "AGENTS.md")
            required = ["AGENTS.md"]
            if self.primary == "software" or "STATE.md" in files:
                required.append("STATE.md")
            if self.primary == "software" and self.version in {"v2.1", "v3.0"}:
                if self.tier == "lite":
                    required.append("docs/spec.md")
                    if "docs/spec.md" in files and not self.lite_heading:
                        self.report("TIER_STRUCTURE", "docs/spec.md")
                else:
                    required.extend([
                        "docs/README.md", "docs/rfc/_template.md", "CHANGELOG.md", ".env.example"
                    ])
                    if self.tier == "full" and not any(
                        re.fullmatch(r"docs/adr/[^/]+\.md", name, re.I) for name in self.nonempty
                    ):
                        self.report("TIER_STRUCTURE", "docs/adr")
            for name in required:
                if name not in files:
                    self.report("MISSING_FILE", name)
                elif name not in self.nonempty:
                    self.report("EMPTY_FILE", name)
            result = "FAIL" if self.errors else "PASS"
            print(f"[{result}] check-docs {self.docs} docs, {self.rfcs} RFCs, "
                  f"{self.errors} errors, {self.warnings} warnings",
                  file=sys.stderr if self.errors else sys.stdout)
        return int(bool(self.errors))


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    file = Path(sys.argv[0]).name
    program = file if not unsafe_name(file) and re.fullmatch(r"[a-zA-Z0-9_.-]+", file) else "<checker>"
    usage = f"Usage: python {program} [--root PATH] [--open-rfcs | --assess SIGNALS]"
    args = iter(sys.argv[1:])
    directory = None
    listing = False
    signals = None
    for arg in args:
        if arg in {"--help", "-h"}:
            print(usage)
            print("SIGNALS (comma-separated): " + ",".join(SIGNALS))
            return 0
        if arg == "--open-rfcs" and not listing and signals is None:
            listing = True
            continue
        if arg == "--assess" and not listing and signals is None:
            signals = parse_list(next(args, ""), SIGNALS)
            if signals:
                continue
        if arg == "--root" and directory is None:
            directory = next(args, "")
            if directory and not directory.startswith("-"):
                continue
        print("[FAIL] USAGE", usage, file=sys.stderr)
        return 2
    try:
        root = Path(directory or ".").absolute()
        if is_link(root.lstat()) or not root.is_dir():
            raise OSError
        root = root.resolve(strict=True)
        if signals:
            return assess(root, signals)
        return Check(root, listing).run()
    except (OSError, ValueError, RuntimeError):
        print("[FAIL] IO_ERROR .:1", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
