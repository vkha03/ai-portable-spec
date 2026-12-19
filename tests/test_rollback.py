"""Exercise rollback against private fixtures without modifying a checkout."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


GUARD = Path(__file__).resolve().parents[1] / "scripts" / "portable_guard.py"


class Rollback(unittest.TestCase):
    def test_stage_combines_two_valid_snapshots(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = Path(tmp).resolve()
            root = lab / "workspace"
            root.mkdir()
            stage = lab / "stage"

            def snapshot(name):
                out = lab / name
                sha = subprocess.check_output(
                    [sys.executable, "-I", GUARD, "snapshot", "--root", root,
                     "--out", out, "a", "b"], timeout=30).decode().strip()
                return out, sha

            large = b"x" * (5 * 1024 * 1024)
            (root / "a").write_bytes(large)
            (root / "b").write_bytes(b"")
            before = snapshot("before")
            (root / "a").write_bytes(b"short")
            after = snapshot("after")
            (root / "b").write_bytes(large)
            current = snapshot("current")
            subprocess.run([sys.executable, "-I", GUARD, "rollback", "--root", root,
                            "--before", *before, "--after", *after, "--current", *current,
                            "--stage", stage], check=True, capture_output=True, timeout=30)
            for name in ("a", "b"):
                self.assertEqual((stage / name).read_bytes(), large)
            self.assertEqual((root / "a").read_bytes(), b"short")
            self.assertEqual((root / "b").read_bytes(), large)

    def test_owner_changes_and_mixed_snapshots(self):
        with tempfile.TemporaryDirectory() as tmp:
            lab = Path(tmp).resolve()
            root = lab / "workspace"
            root.mkdir()

            def run(command, *args, code=0):
                result = subprocess.run(
                    [sys.executable, "-I", GUARD, command, "--root", root, *args],
                    capture_output=True, timeout=30)
                self.assertEqual(result.returncode, code, result.stderr)
                return result.stdout.strip().decode("utf8")

            def files(folder):
                return {p.name: p.read_bytes() for p in folder.iterdir()}

            paths = ["created", "deleted", "reverted", "unrelated", "restored"]

            def snapshot(label, selection=paths):
                out = lab / label
                return out, run("snapshot", "--out", out, *selection)

            (root / "private").write_bytes(b"unselected")
            for name in paths[1:]:
                (root / name).write_bytes(b"original")
            before = snapshot("before")
            for name in paths:
                if name != "unrelated":
                    (root / name).write_bytes(b"skill")
            after = snapshot("after")
            (root / "created").write_bytes(b"skill + owner")
            (root / "deleted").unlink()
            (root / "reverted").write_bytes(b"original")
            (root / "unrelated").write_bytes(b"owner")
            current = snapshot("current")
            original = files(root)
            stage = lab / "stage"
            opts = ["--before", *before, "--after", *after, "--current"]
            run("rollback", *opts, *snapshot("partial", paths[:-1]), "--stage", stage, code=2)
            run("rollback", *opts, *current, "--stage", stage, "--omit", "created", code=2)
            self.assertFalse(stage.exists())
            preview = json.loads(run("rollback", *opts, *current, code=1))
            self.assertEqual(preview, {"created": "conflict", "deleted": "conflict",
                                       "unrelated": "keep", "reverted": "keep",
                                       "restored": "restore-copy"})
            run("rollback", *opts, *current, "--stage", stage, code=1)
            self.assertEqual(files(stage), {"created": b"skill + owner", "unrelated": b"owner",
                                            "reverted": b"original", "restored": b"original"})
            self.assertEqual(files(root), original)
