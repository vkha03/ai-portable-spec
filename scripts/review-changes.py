#!/usr/bin/env python3
"""Advisory only. Compare changed path sets without logging paths or Git output."""
import argparse
from pathlib import Path, PurePosixPath
import subprocess
import sys


class Usage(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "[FAIL] Invalid arguments; use --help\n")


def scope(value):
    src, sep, doc = value.partition("=")
    for path in (src, doc):
        if not sep or not path or path.startswith("/") or "\\" in path or ":" in path:
            raise argparse.ArgumentTypeError("invalid mapping")
        if any(part in ("", ".", "..") for part in path.rstrip("/").split("/")):
            raise argparse.ArgumentTypeError("invalid mapping")
    if not doc.lower().endswith(".md") or ignored_doc(doc):
        raise argparse.ArgumentTypeError("expected an As-Built Markdown file")
    return src.rstrip("/"), doc


def ignored_doc(name):
    parts = PurePosixPath(name.lower()).parts
    return ("rfc" in parts or "archive" in parts
            or parts[-1] in {"agents.md", "state.md", "claude.md", "changelog.md"})


def changed(root, base):
    def git(*args, optional=False):
        result = subprocess.run(
            ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *args],
            cwd=root, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL, timeout=25, check=False)
        if result.returncode and not optional:
            raise ValueError
        return result.stdout if result.returncode == 0 else b""

    if git("rev-parse", "--show-prefix").strip() or git("rev-parse", "--is-inside-work-tree").strip() != b"true":
        raise ValueError
    if base:
        revision = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip()
    else:
        revision = git("rev-parse", "--verify", "HEAD", optional=True).strip()
        if revision:
            revision = git("log", "-1", "--format=%H", "--", "STATE.md").strip() or revision

    def names(*args):
        return {p.decode("utf-8", "surrogateescape") for p in git(*args).split(b"\0") if p}

    diff = ["diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--name-only", "-z"]
    paths = names("ls-files", "--others", "--exclude-standard", "-z")
    paths.update(names(*diff, "--cached", *([revision.decode("ascii")] if revision else []), "--"))
    paths.update(names(*diff, "--"))
    return paths


def main():
    parser = Usage(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--base", help="commit to compare against (default last STATE.md commit, else HEAD)")
    parser.add_argument("--scope", action="append", type=scope, default=[], metavar="SRC=DOC.md",
                        help="repeatable source directory or file and owning document")
    args = parser.parse_args()
    try:
        root = args.root.resolve(strict=True)
        paths = changed(root, args.base)
        unmapped = {p for p in paths if not p.lower().endswith((".md", ".mdx", ".rst"))}
        for index, (src, doc) in enumerate(args.scope, start=1):
            affected = {p for p in paths if p == src or p.startswith(src + "/")}
            unmapped.difference_update(affected)
            if not affected:
                continue
            current = (root / doc).resolve()
            if not current.is_relative_to(root) or not current.is_file():
                print(f"[WARN] DOC_MISSING scope={index}")
            elif doc not in paths:
                print(f"[WARN] DOC_REVIEW scope={index} changes={len(affected)}")
            else:
                print(f"[INFO] DOC_TOUCHED scope={index} compare behavior manually")
        if unmapped:
            docs = sum(p.lower().endswith(".md") and not ignored_doc(p) for p in paths)
            print(f"[WARN] DOC_REVIEW unmapped={len(unmapped)} candidate_docs={docs}")
        print(f"[INFO] changed={len(paths)} advisory only")
        return 0
    except (ValueError, RuntimeError, OSError, subprocess.TimeoutExpired):
        print("[FAIL] GIT_REVIEW unavailable; check repository root and base", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
