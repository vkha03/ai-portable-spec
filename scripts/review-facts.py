"""Compare selected lines in a trusted reference with one explicitly named document.

No workspace discovery, network calls, command execution or path/content output.
This is a drift indicator. The caller must verify authority, meaning and scope.
"""
import argparse
from collections import Counter
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata


HTML_CODE = re.compile(r"<(pre|code)(?=\s|>|$)|</(pre|code)\s*>", re.I)


def has_content(text):
    return any(not ch.isspace() and unicodedata.category(ch) not in ("Cc", "Cf") for ch in text)


def line_number(value):
    if not re.fullmatch(r"[0-9]+", value):
        raise ValueError
    return int(value)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError("arguments")


def read_local(path):
    # Reject indirect paths before reading the first byte. Require stable local copies.
    if ".." in path.parts or path.drive.startswith("\\\\") or (
        os.name == "nt" and ((path.drive and not path.root) or ":" in str(path)[len(path.drive):])
    ):
        raise ValueError
    absolute = path.absolute()
    for part in (*reversed(absolute.parents), absolute):
        info = part.lstat()
        if stat.S_ISLNK(info.st_mode) or (
            getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ValueError
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError
    with absolute.open("r", encoding="utf-8-sig") as stream:
        if not os.path.samestat(info, os.fstat(stream.fileno())):
            raise ValueError
        # Text mode translates CRLF and CR. Unicode separators stay within a physical line.
        lines = stream.read().split("\n")
        end = os.fstat(stream.fileno())
        if (info.st_size, info.st_mtime_ns) != (end.st_size, end.st_mtime_ns):
            raise ValueError
    if not any(map(has_content, lines)) or any("\x00" in line for line in lines):
        raise ValueError
    return info, lines


def facts(lines):
    """Use physical line numbers. Skip fenced examples, quotes and indented code."""
    fence = None
    in_comment = False
    html = []
    quoted = False
    for number, line in enumerate(lines, 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence + r"\s*", line):
                fence = None
            continue
        # Exclude entire comment lines rather than joining fragments into a new fact.
        if in_comment:
            if "-->" in line:
                in_comment = False
                if "<!--" in line.split("-->", 1)[1]:
                    raise ValueError
            continue
        if html or (not line.startswith("    ") and HTML_CODE.match(line.lstrip(" "))):
            for tag in HTML_CODE.finditer(line):
                if tag[1]:
                    html.append(tag[1].lower())
                elif not html or html.pop() != tag[2].lower():
                    raise ValueError
            quoted = False
            continue
        marker = re.match(r" {0,3}([\x60]{3,}|~{3,})", line)
        if marker:
            quoted = False
            run = marker[1]
            fence = re.escape(run[0]) + "{%d,}" % len(run)
            continue
        if not line.strip():
            quoted = False
            continue
        if re.match(r" {4}| {0,3}\t", line):
            continue
        if line.lstrip().startswith(">"):
            quoted = bool(line.lstrip()[1:].strip())
            continue
        # An unmarked continuation may still belong to the quoted paragraph.
        if quoted:
            if not re.match(r" {0,3}(?:#{1,6}(?:\s|$)|[-+*]\s|1[.)]\s|<!--)", line):
                continue
            quoted = False
        if not has_content(line):
            continue
        if "<!--" in line:
            if line.count("<!--") != 1:
                raise ValueError
            in_comment = "-->" not in line.split("<!--", 1)[1]
            continue
        value = " ".join(line.split())
        key = None
        if value.startswith("|") and value.endswith("|"):
            cells = tuple(c.strip() for c in value[1:-1].split("|"))
            if not cells[0] or all(re.fullmatch(r":?-+:?", c) for c in cells):
                continue
            key = cells[0].casefold()
            value = cells
        yield number, (key, value)
    if fence or in_comment or html:
        raise ValueError


def compare(reference, current, numbers):
    if min(numbers) < 1 or len(numbers) != len(set(numbers)):
        raise ValueError
    original, source = read_local(reference)
    actual, target = read_local(current)
    if os.path.samestat(original, actual):
        raise ValueError
    baseline = dict(facts(source))
    wanted = []
    for n in numbers:
        if n not in baseline:
            raise ValueError
        wanted.append(baseline[n])

    def count(items):
        return Counter((k is not None, k if k is not None else v) for k, v in items)

    ref_counts = count(baseline.values())
    candidates = list(dict(facts(target)).values())
    current_counts = count(candidates)
    observed = set(candidates)
    changed = []
    for n, (key, value) in zip(numbers, wanted):
        identity = (key is not None, key if key is not None else value)
        if ref_counts[identity] != 1:
            raise ValueError
        if current_counts[identity] != 1 or (key, value) not in observed:
            changed.append(n)
    return changed


def main():
    parser = Parser(prog="review-facts.py", description=__doc__, allow_abbrev=False)
    parser.add_argument("--reference", type=Path, action="append", required=True)
    parser.add_argument("--current", type=Path, action="append", required=True)
    parser.add_argument("--line", type=line_number, action="append", required=True,
                        help="1-based reference line, repeat for additional facts")
    try:
        args = parser.parse_args()
        if len(args.reference) != 1 or len(args.current) != 1:
            raise ValueError
        changes = compare(args.reference[0], args.current[0], args.line)
    except (OSError, ValueError, RuntimeError, OverflowError):
        print("[BLOCKED] Invalid arguments, unavailable input or ambiguous reference.")
        return 2
    for number in changes:
        print(f"[REVIEW] reference_line={number}")
    if changes:
        return 1
    print(f"[MATCH] selected={len(args.line)} verified=no")
    return 0


if __name__ == "__main__":
    sys.exit(main())
