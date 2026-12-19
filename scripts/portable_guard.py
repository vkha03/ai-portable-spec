"""Optional checks for an external plan and a reversible, offline file selection.

Never execute workspace content, install hooks, edit a source file or remove a file.
Run on private, quiescent directories. See references/guard.md for trust boundaries.
"""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata

LIMIT = 8 * 1024 * 1024
MAX_JSON = 16 * 1024 * 1024
NAME = r"[A-Za-z][A-Za-z0-9_-]{0,47}"


def require(valid):
    if not valid:
        raise ValueError("invalid or unsafe input")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs))
    return result


def decode(data):
    require(len(data) <= MAX_JSON)
    obj = json.loads(data.decode("utf-8"), object_pairs_hook=unique)
    require(type(obj) is dict)
    return obj


def safe_info(p, directory):
    info = p.lstat()
    require(not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
    require(stat.S_ISDIR(info.st_mode) if directory else
            stat.S_ISREG(info.st_mode) and info.st_nlink == 1)
    return info


def absolute(path):
    p = Path(path)
    require(isinstance(path, (str, Path)) and str(path).strip() and ".." not in p.parts)
    require(not p.drive.startswith("\\\\") and (not p.drive or p.is_absolute()))
    p = p.absolute()
    if os.name == "nt":
        require(all(not x.endswith((" ", ".")) and ":" not in x and "~" not in x
                    for x in p.parts[1:]))
    return p


def directory(p):
    p = absolute(p)
    for part in (*reversed(p.parents), p):
        safe_info(part, True)
    require(p.resolve(strict=True) == p)
    return p


def read(p, limit=MAX_JSON):
    p = absolute(p)
    directory(p.parent)
    before = safe_info(p, False)
    require(before.st_size <= limit)
    with p.open("rb") as f:
        info = os.fstat(f.fileno())
        require(os.path.samestat(before, info))
        data = f.read(limit + 1)
    after = safe_info(p, False)
    require(os.path.samestat(before, after) and before.st_mtime_ns == after.st_mtime_ns
            and len(data) == before.st_size == after.st_size)
    return data


def names(items):
    require(type(items) is list and 0 < len(items) <= 1024)
    seen = {}
    for name in items:
        require(type(name) is str and 0 < len(name) <= 512
                and unicodedata.normalize("NFC", name) == name)
        parts = name.split("/")
        for i, part in enumerate(parts):
            require(part and not part.endswith((".", " ")) and part.lower() != ".git"
                    and not re.search(r'[\\:*?"<>|~\x00-\x1f\x7f]', part)
                    and not re.fullmatch(r"(?i:con|prn|aux|nul|conin\$|conout\$|(?:com|lpt)[0-9¹²³])",
                                         part.split(".")[0].rstrip()))
            prefix = "/".join(parts[:i + 1])
            key = prefix.casefold()
            folder = i < len(parts) - 1
            require(key not in seen or (folder and seen[key] == (prefix, True)))
            seen[key] = (prefix, folder)
    return items


def selected(root, name):
    p = root
    for part in name.split("/"):
        directory(p)
        matches = [x.name for x in p.iterdir()
                   if unicodedata.normalize("NFC", x.name).casefold() == part.casefold()]
        p = p / part
        if not matches:
            try:
                p.lstat()
            except FileNotFoundError:
                return None
            raise ValueError("alias")
        require(matches == [part])
    return read(p, LIMIT)


def external(root, path):
    p = absolute(path)
    require(root != p and root not in p.parents)
    directory(p.parent)
    return p


def pin(root, path, expected):
    data = read(external(root, path))
    require(digest(data) == expected)
    return decode(data)


def write_new(p, data):
    directory(p.parent)
    with open(p, "xb", opener=lambda path, flags: os.open(path, flags, 0o600)) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    require(read(p) == data)


def capture(root, paths, limit=LIMIT):
    result = {}
    size = 0
    for path in names(paths):
        data = selected(root, path)
        if data is not None:
            size += len(data)
            require(size <= limit)
        result[path] = None if data is None else base64.b64encode(data).decode("ascii")
    return result


def snapshot(root, a):
    out = external(root, a.out)
    files = capture(root, a.paths)
    raw = json.dumps({"format": 1, "root": str(root), "files": files},
                     ensure_ascii=False, sort_keys=True).encode()
    require(len(raw) <= MAX_JSON and capture(root, a.paths) == files)
    write_new(out, raw)
    print(digest(raw))


def load_snap(root, pair):
    obj = pin(root, *pair)
    require(set(obj) == {"format", "root", "files"} and obj["root"] == str(root)
            and type(obj["format"]) is int and obj["format"] == 1)
    files = obj["files"]
    require(type(files) is dict)
    names(list(files))
    size = 0
    for value in files.values():
        if value is not None:
            require(type(value) is str)
            raw = base64.b64decode(value, validate=True)
            require(base64.b64encode(raw).decode() == value)
            size += len(raw)
    require(size <= LIMIT)
    return files


def rollback(root, a):
    before, after, current = [load_snap(root, pair) for pair in (a.before, a.after, a.current)]
    paths = sorted(before)
    require(before.keys() == after.keys() == current.keys() and current == capture(root, paths))
    approved = set(names(a.omit)) if a.omit else set()
    require(not approved or (a.stage and approved <= before.keys()))
    target, changes = {}, {}
    for p in paths:
        old, applied, now = before[p], after[p], current[p]
        if now == old or old == applied:
            action = "keep"
        elif now != applied:
            action = "conflict"
        elif old is None:
            action = "review-removal"
        elif now is None:
            action = "review-missing"
        else:
            action = "restore-copy"
        if p in approved:
            require(action == "review-removal")
            action = "omit-copy"
        changes[p] = action
        target[p] = old if action in ("restore-copy", "omit-copy") else now
    print(json.dumps(changes, sort_keys=True))
    review = any(v.startswith("review") or v == "conflict" for v in changes.values())
    if a.stage:
        stage = external(root, a.stage)
        stage.mkdir(mode=0o700)
        for name, value in target.items():
            if value is not None:
                p = stage / name
                parent = stage
                for part in Path(name).parts[:-1]:
                    parent = parent / part
                    if not parent.exists():
                        parent.mkdir(mode=0o700)
                    directory(parent)
                write_new(p, base64.b64decode(value))
        # The staged subset combines two independently bounded snapshots.
        require(capture(stage, paths, 2 * LIMIT) == target and capture(root, paths) == current)
        print("STAGED selection only")
    return int(review)


def label(x):
    require(type(x) is str and re.fullmatch(NAME, x))
    return x


def check(root, a, message, missing=None):
    plan = pin(root, *a.plan)
    require(set(plan) == {"task", "goal", "steps", "root"} and plan["root"] == str(root))
    task = label(plan["task"])
    steps = plan["steps"]
    require(type(steps) is dict and 0 < len(steps) <= 128)
    for value in [plan["goal"], *steps.values()]:
        require(type(value) is str and value.strip() and len(value) <= 2048)
    for key in steps:
        require(label(key) != task)
    progress = decode(read(external(root, a.progress)))
    require(set(progress) == {"plan", "status", "done"} and progress["plan"] == a.plan[1])
    done = progress["done"]
    require(type(done) is dict and done.keys() <= steps.keys())
    status = progress["status"]
    require(status in ("active", "blocked", "cancelled", "approval", "complete"))
    if status in ("blocked", "cancelled", "approval"):
        return status
    for proof in done.values():
        require(type(proof) is dict and set(proof) == {"path", "sha256"})
        path = names([proof["path"]])[0]
        data = selected(root, path)
        require(data and data.strip() and digest(data) == proof["sha256"])
    if missing is not None:
        missing.extend(key for key in steps if key not in done)
    if status != "complete" or done.keys() != steps.keys():
        return "pending"
    lines = message.splitlines()
    for key in [task, *steps]:
        if not any(re.match(r"^\[" + re.escape(key) + r"\]\s+\S", line) for line in lines):
            if missing is None:
                return "report"
            missing.append(key)
    return "report" if missing else "complete"


def hook(root, a):
    event = decode(sys.stdin.buffer.read(MAX_JSON + 1))
    require(a.session.strip())
    if (event.get("hook_event_name") != "Stop" or event.get("session_id") != a.session
            or event.get("stop_hook_active") is not False or event.get("cwd") != str(root)):
        print("{}")
        return 0
    try:
        missing = []
        result = check(root, a, event.get("last_assistant_message") or "", missing)
    except (OSError, ValueError, TypeError, RecursionError, AttributeError, RuntimeError):
        result = "invalid"
    if result in ("pending", "report", "invalid"):
        detail = "Guard: " + result + ". "
        if missing:
            detail += ("Missing evidence for " if result == "pending" else "Missing report entries for ")
            detail += ", ".join(missing) + ". "
        print(json.dumps({"decision": "block", "reason": detail +
              "Review the latest user request, permissions, pinned plan and evidence. "
              "Do not resume cancelled, paused or unauthorized work. If still assigned, "
              "continue remaining steps or report the concrete blocker. Check the final "
              "report covers the task and each step. Never invent proof or approvals."}))
    else:
        print("{}")
    return 0


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("snapshot", "rollback", "check", "stop"):
        sub = commands.add_parser(name)
        sub.add_argument("--root", required=True)
        if name == "snapshot":
            sub.add_argument("--out", required=True)
            sub.add_argument("paths", nargs="+")
        elif name == "rollback":
            for option in ("before", "after", "current"):
                sub.add_argument("--" + option, nargs=2, required=True, metavar=("FILE", "SHA256"))
            sub.add_argument("--stage")
            sub.add_argument("--omit", action="append")
        else:
            sub.add_argument("--plan", nargs=2, required=True, metavar=("FILE", "SHA256"))
            sub.add_argument("--progress", required=True)
            if name == "check":
                sub.add_argument("--report", required=True)
            else:
                sub.add_argument("--session", required=True)
    a = parser.parse_args()
    root = directory(a.root)
    require(root.parent != root)
    if a.command == "snapshot":
        snapshot(root, a)
        return 0
    if a.command == "rollback":
        return rollback(root, a)
    if a.command == "stop":
        return hook(root, a)
    result = check(root, a, read(a.report).decode("utf-8"))
    print(result)
    return int(result != "complete")


if __name__ == "__main__":
    try:
        sys.exit(run())
    except (OSError, ValueError, TypeError, RecursionError, RuntimeError, OverflowError):
        print("Invalid, unsafe or changed input. Discard any partial stage.", file=sys.stderr)
        sys.exit(2)
