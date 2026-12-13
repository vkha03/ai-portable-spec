#!/usr/bin/env python3
"""
check-docs.py — OS-agnostic documentation gate for ai-portable-spec: v2.
Python 3 standard library only. Runs identically on Windows, macOS, Linux, and CI.

Checks:
  1. Line limits: AGENTS.md <= 150, sub-project AGENTS.md <= 80, STATE.md <= 60
  2. Zero broken relative Markdown links across active docs (including docs/rfc/)
  3. Zero obvious secrets/credentials across active docs & .env.example
  4. Valid RFC Status: within first 5 lines of docs/rfc/*.md (+ non-blocking warning for IMPLEMENTED)
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

MAX_ROOT_AGENTS_LINES = 150
MAX_SUB_AGENTS_LINES = 80
MAX_STATE_LINES = 60

VALID_RFC_STATUS_ORDER = (
    "EXPLORING",
    "READY_TO_BUILD",
    "IMPLEMENTED",
    "REJECTED",
    "SUPERSEDED",
)
VALID_RFC_STATUSES = set(VALID_RFC_STATUS_ORDER)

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
    ".agents",
    ".idea",
    ".vscode",
}

SECRET_RULES = [
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub classic token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36,}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("OpenAI/Stripe live key", re.compile(r"\b(?:sk-proj-|sk_live_|rk_live_)[A-Za-z0-9_-]{20,}\b")),
    ("Generic sk- secret key", re.compile(r"\bsk-[A-Za-z0-9]{32,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("Hardcoded JWT token", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
]

CONN_STRING_REGEX = re.compile(
    r"(?:postgres(?:ql)?|mongodb(?:\+srv)?|mysql|redis|amqp)://[^:\s'\"`<>]+:([^@\s'\"`]+)@",
    re.IGNORECASE,
)

PLACEHOLDER_PASSWORD_REGEX = re.compile(
    r"^(?:<[^>]+>|\$\{[^}]+\}|YOUR_[A-Z0-9_]+|REPLACE_[A-Z0-9_]+|CHANGE_?ME|PASSWORD|PASS|SECRET|EXAMPLE|DUMMY|PLACEHOLDER|XXX+|\*+|\.{3,})$",
    re.IGNORECASE,
)

LINK_REGEX = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
INLINE_CODE_REGEX = re.compile(r"`[^`]*`")
EXTERNAL_SCHEME_REGEX = re.compile(
    r"^(?:https?:|mailto:|tel:|data:|javascript:|file:|conversation:|sidecar:)",
    re.IGNORECASE,
)
RFC_STATUS_REGEX = re.compile(
    r"^\s*(?:[-*>]\s*)?(?:\*\*|__)?status(?:\*\*|__)?\s*:\s*(?:\*\*|__)?\s*`?([A-Za-z0-9_]+)`?\s*(?:\*\*|__)?\s*$",
    re.IGNORECASE,
)


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="replace")


def to_posix_rel(root_dir: Path, file_path: Path) -> str:
    return file_path.resolve().relative_to(root_dir.resolve()).as_posix()


def read_normalized_lines(file_path: Path) -> list[str]:
    raw = file_path.read_text(encoding="utf-8")
    if not raw:
        return []
    normalized = raw.replace("\r\n", "\n").replace("\r", "\n")
    if normalized.endswith("\n"):
        normalized = normalized[:-1]
    return normalized.split("\n")


def walk_files(base_dir: Path, predicate) -> list[Path]:
    results: list[Path] = []
    if not base_dir.is_dir():
        return results
    for current_root, dirs, files in os.walk(base_dir):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
        root_path = Path(current_root)
        for name in files:
            full_path = root_path / name
            if predicate(full_path, name):
                results.append(full_path)
    return results


def strip_fenced_code_keep_lines(lines: list[str]) -> list[str]:
    out: list[str] = []
    in_fence = False
    fence_char = ""
    fence_len = 0

    for line in lines:
        open_match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if not in_fence and open_match:
            in_fence = True
            fence_char = open_match.group(1)[0]
            fence_len = len(open_match.group(1))
            out.append("")
            continue
        if in_fence:
            if re.match(rf"^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$", line):
                in_fence = False
                fence_char = ""
                fence_len = 0
            out.append("")
            continue
        out.append(line)
    return out


def extract_link_target(raw_inside_parens: str) -> str:
    trimmed = raw_inside_parens.strip()
    if not trimmed:
        return ""
    if trimmed.startswith("<"):
        close_idx = trimmed.find(">")
        if close_idx > 1:
            return trimmed[1:close_idx].strip()
    parts = trimmed.split()
    return parts[0] if parts else ""


def is_external_or_anchor(target: str) -> bool:
    return not target or target.startswith("#") or bool(EXTERNAL_SCHEME_REGEX.match(target))


def check_links_in_file(root_dir: Path, file_path: Path, lines: list[str], errors: list[str]) -> None:
    rel_file = to_posix_rel(root_dir, file_path)
    stripped = strip_fenced_code_keep_lines(lines)

    for idx, line in enumerate(stripped, start=1):
        clean_line = INLINE_CODE_REGEX.sub("", line)
        for match in LINK_REGEX.finditer(clean_line):
            raw_target = extract_link_target(match.group(1))
            if is_external_or_anchor(raw_target):
                continue

            without_fragment = raw_target.split("#", 1)[0].split("?", 1)[0]
            if not without_fragment:
                continue

            decoded_path = unquote(without_fragment)
            if decoded_path.startswith("/"):
                resolved = (root_dir / decoded_path.lstrip("/")).resolve()
            else:
                resolved = (file_path.parent / decoded_path).resolve()

            if not resolved.exists():
                errors.append(f"Broken relative link in {rel_file}:{idx} -> {raw_target}")


def check_secrets_in_file(root_dir: Path, file_path: Path, lines: list[str], errors: list[str]) -> None:
    rel_file = to_posix_rel(root_dir, file_path)
    for idx, line in enumerate(lines, start=1):
        for rule_name, pattern in SECRET_RULES:
            if pattern.search(line):
                errors.append(f"Potential secret ({rule_name}) in {rel_file}:{idx}")
        for conn_match in CONN_STRING_REGEX.finditer(line):
            password = conn_match.group(1)
            if not PLACEHOLDER_PASSWORD_REGEX.match(password):
                errors.append(f"Potential secret (Connection string credential) in {rel_file}:{idx}")


def check_rfc_files(root_dir: Path, errors: list[str], warnings: list[str]) -> int:
    rfc_dir = root_dir / "docs" / "rfc"
    if not rfc_dir.is_dir():
        return 0

    rfc_files = walk_files(
        rfc_dir,
        lambda _p, name: name.lower().endswith(".md") and name.lower() not in {"_template.md", "readme.md"},
    )

    for file_path in sorted(rfc_files):
        rel_file = to_posix_rel(root_dir, file_path)
        lines = read_normalized_lines(file_path)
        head_lines = lines[:5]
        matches: list[str] = []

        for line in head_lines:
            m = RFC_STATUS_REGEX.match(line)
            if m:
                matches.append(m.group(1).upper())

        if not matches:
            allowed = "|".join(VALID_RFC_STATUS_ORDER)
            errors.append(f"Missing valid 'Status:' in first 5 lines of {rel_file} (expected: {allowed})")
            continue
        if len(matches) > 1:
            errors.append(f"Multiple 'Status:' declarations in first 5 lines of {rel_file}")
            continue

        status = matches[0]
        if status not in VALID_RFC_STATUSES:
            allowed = "|".join(VALID_RFC_STATUS_ORDER)
            errors.append(f"Invalid RFC status '{status}' in {rel_file} (expected: {allowed})")
            continue

        if status == "IMPLEMENTED":
            warnings.append(
                f"RFC marked IMPLEMENTED still active in {rel_file} -- verify promotion to As-Built and archive/clean up"
            )

    return len(rfc_files)


def main() -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(description="OS-agnostic documentation gate for ai-portable-spec: v2")
    parser.add_argument("--root", default=os.getcwd(), help="Repository root directory (default: current directory)")
    args = parser.parse_args()

    root_dir = Path(args.root).resolve()
    errors: list[str] = []
    warnings: list[str] = []

    if not root_dir.is_dir():
        print(f"[FAIL] Root directory does not exist: {root_dir}", file=sys.stderr)
        return 1

    # 1. Check required root files and line limits
    root_agents = root_dir / "AGENTS.md"
    root_state = root_dir / "STATE.md"

    if not root_agents.is_file():
        errors.append("Missing required root file: AGENTS.md")
    else:
        count = len(read_normalized_lines(root_agents))
        if count > MAX_ROOT_AGENTS_LINES:
            errors.append(f"AGENTS.md exceeds line limit: {count} > {MAX_ROOT_AGENTS_LINES}")

    if not root_state.is_file():
        errors.append("Missing required root file: STATE.md")
    else:
        count = len(read_normalized_lines(root_state))
        if count > MAX_STATE_LINES:
            errors.append(f"STATE.md exceeds line limit: {count} > {MAX_STATE_LINES}")

    # Sub-project AGENTS.md (Monorepo)
    all_agents_files = walk_files(root_dir, lambda _p, name: name == "AGENTS.md")
    for file_path in sorted(all_agents_files):
        if file_path.resolve() == root_agents.resolve():
            continue
        count = len(read_normalized_lines(file_path))
        if count > MAX_SUB_AGENTS_LINES:
            errors.append(
                f"Sub-project {to_posix_rel(root_dir, file_path)} exceeds line limit: {count} > {MAX_SUB_AGENTS_LINES}"
            )

    # 2. Gather active Markdown docs for link & secret checks
    active_md_set: set[Path] = set()
    for name in ("AGENTS.md", "STATE.md", "CLAUDE.md", "README.md", "CHANGELOG.md"):
        p = root_dir / name
        if p.is_file():
            active_md_set.add(p.resolve())
    for p in all_agents_files:
        active_md_set.add(p.resolve())
    for p in walk_files(root_dir / "docs", lambda _p, name: name.lower().endswith(".md")):
        active_md_set.add(p.resolve())

    active_md_files = sorted(active_md_set)
    for file_path in active_md_files:
        lines = read_normalized_lines(file_path)
        check_links_in_file(root_dir, file_path, lines, errors)
        check_secrets_in_file(root_dir, file_path, lines, errors)

    env_example = root_dir / ".env.example"
    if env_example.is_file():
        check_secrets_in_file(root_dir, env_example, read_normalized_lines(env_example), errors)

    # 3. Validate RFC status headers
    rfc_count = check_rfc_files(root_dir, errors, warnings)

    for warn in warnings:
        print(f"[WARN] {warn}")
    for err in errors:
        print(f"[FAIL] {err}", file=sys.stderr)

    if errors:
        print(
            f"[FAIL] check-docs failed ({len(errors)} error(s), {len(warnings)} warning(s), {len(active_md_files)} doc(s) scanned, {rfc_count} RFC(s) checked)",
            file=sys.stderr,
        )
        return 1

    print(
        f"[PASS] check-docs passed ({len(active_md_files)} doc(s) scanned, {rfc_count} RFC(s) checked, {len(warnings)} warning(s))"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
