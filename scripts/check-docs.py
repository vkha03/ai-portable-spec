#!/usr/bin/env python3
"""Read-only ai-portable-spec v2.1 documentation checks. Python 3.10+ stdlib."""

from __future__ import annotations

import re
import stat
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

HEADER = re.compile(r"<!-- ai-portable-spec: (v2(?:\.1)?) \| tier: (lite|standard|full) -->")
LITE_SECTION = re.compile(r"^ {0,3}##\s+(?:RFC|Đang thảo luận / Chưa triển khai \(RFC\))\s*$")
OPEN = {"EXPLORING", "READY_TO_BUILD"}
STATUSES = OPEN | {"REJECTED", "IMPLEMENTED", "SUPERSEDED"}
STATUS_PREFIX = re.compile(r"^\s*(?:[-*]\s*)?(?:\*\*|__)?status(?:\*\*|__)?\s*:", re.I | re.ASCII)
STATUS_VALUE = re.compile(r"\s*(?:\*\*|__)?\s*`?([a-zA-Z0-9_]+)`?\s*(?:\*\*|__)?\s*")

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


def prose(lines: list[str]) -> list[str]:
    blocks = []
    closing = None
    comment = False
    for line in lines:
        if closing:
            if closing.fullmatch(line):
                closing = None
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
        if match[1] == "`" and match[2].upper() in STATUSES:
            return match[0]
        return "x" + "\n" * match[0].count("\n")

    return INLINE.sub(mask, "\n".join(blocks)).split("\n")


LINK = re.compile(r"(?<!\\)\[(?:\\.|[^\[\]\\]|\[[^\]]*\])*\]\(")
REFERENCE = re.compile(r"^ {0,3}\[[^\]]+\]:\s*")


def destination(text: str) -> str:
    text = text.lstrip()
    if text.startswith("<"):
        return text[1:].partition(">")[0]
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
            return text[:index]
    return text


def local_links(lines: list[str]):
    for number, line in enumerate(lines, 1):
        for match in (*REFERENCE.finditer(line), *LINK.finditer(line)):
            target = destination(line[match.end():])
            if re.match(r"^(?:[a-zA-Z][a-zA-Z0-9+.-]*:|//)", target):
                continue
            path = re.split(r"[?#]", target, maxsplit=1)[0]
            if path:
                try:
                    yield number, unquote(re.sub(r"\\([()\\ ])", r"\1", path), errors="strict")
                except UnicodeError:
                    yield number, ""


def exists_inside(root: Path, name: str, target: str) -> bool:
    target = target.replace("\\", "/")
    if not target or target.startswith("//") or ":" in target or "\0" in target:
        return False
    current = root if target.startswith("/") else (root / name).parent
    try:
        for part in target.split("/"):
            if part in {"", "."}:
                continue
            if not current.is_dir():
                return False
            if part == "..":
                if current == root:
                    return False
                current = current.parent
            else:
                current = current / part
                info = current.lstat()
                if is_link(info) or not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
                    return False
        return True
    except (OSError, ValueError):
        return False


class Check:
    def __init__(self, root: Path, listing: bool):
        self.root = root
        self.listing = listing
        self.errors = self.warnings = self.docs = self.rfcs = 0
        self.nonempty = set()
        self.version = None
        self.tier = None
        self.lite_heading = False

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
        if not raw.strip() and (rfc or name.endswith("/AGENTS.md")):
            self.report("EMPTY_FILE", name)
        if not self.listing:
            if raw.strip():
                self.nonempty.add(name)
            for number, line in enumerate(lines, 1):
                if has_secret(line):
                    self.report("SECRET", name, number)
            if name.rsplit("/", 1)[-1] == ".env.example":
                return
            self.docs += 1
            if name == "AGENTS.md":
                marker = HEADER.fullmatch(lines[0] if lines else "")
                if not marker:
                    self.report("SPEC_HEADER", name)
                else:
                    self.version, self.tier = marker.groups()
                    if self.version == "v2":
                        self.report("LEGACY_V2", name, warn=True)
            limit = {"AGENTS.md": 150, "STATE.md": 60}.get(name)
            if name.endswith("/AGENTS.md"):
                limit = 80
            if limit and len(lines) > limit:
                self.report("LINE_LIMIT", name, limit + 1)
        visible = prose(lines)
        if not self.listing:
            for number, target in local_links(visible):
                if not exists_inside(self.root, name, target):
                    self.report("BROKEN_LINK", name, number)
        if rfc:
            self.rfc(name, visible)
        if spec:
            self.lite(name, visible)

    def run(self) -> int:
        files = sorted(walk(self.root))
        for name in files:
            self.inspect(name)
        if not self.listing:
            required = ["AGENTS.md", "STATE.md"]
            if self.version == "v2.1":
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
    usage = f"Usage: python {program} [--root PATH] [--open-rfcs]"
    args = iter(sys.argv[1:])
    directory = None
    listing = False
    for arg in args:
        if arg in {"--help", "-h"}:
            print(usage)
            return 0
        if arg == "--open-rfcs" and not listing:
            listing = True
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
        return Check(root.resolve(strict=True), listing).run()
    except (OSError, ValueError, RuntimeError):
        print("[FAIL] IO_ERROR .:1", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
