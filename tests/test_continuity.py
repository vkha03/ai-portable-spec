"""Exercise the boundary between structural checks and a real handoff.

Only the CLI and rendered files are under test. The trusted records below
belong to the evaluator, outside the workspace seen by either checker.
"""
import hashlib
from pathlib import Path
import tempfile
import unittest

import test_release as release


def snapshot(root):
    return {p.relative_to(root): (hashlib.sha256(p.read_bytes()).digest(), p.stat().st_mtime_ns)
            for p in root.rglob("*") if p.is_file()}


class ContinuityTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "Hồ sơ"
        self.root.mkdir()
        template = (release.RESOURCES / "AGENTS-workspace.md.tmpl").read_text(encoding="utf-8")
        entry = (release.completed(template).replace("<tier>", "standard")
                 .replace("<profiles>", "knowledge,archive").replace("<source>", "index.md"))
        (self.root / "AGENTS.md").write_text(entry, encoding="utf-8")

    def check_unchanged(self, expected, diagnostic, *args):
        before = snapshot(self.root)
        results = release.ReleaseTest().invoke(self.root, *args, expected=expected)
        for output in results:
            self.assertIn(diagnostic, output)
            self.assertEqual(before, snapshot(self.root))

    def test_signed_versions_and_legacy_entry_survive_checks(self):
        paths = ["2025/rule.txt", "2026/rule.txt"]
        for year, rel in enumerate(paths, 2025):
            record = self.root / rel
            record.parent.mkdir()
            record.write_bytes(f"Signed {year} • K7\r\n".encode("utf-8"))
        (self.root / "start.md").write_bytes(b"Local draft\r\n[Map](index.md)\r\n")
        (self.root / "index.md").write_bytes(b"[Old](2025/rule.txt)\n[New](2026/rule.txt)\n")
        self.check_unchanged(0, "[PASS]")
        self.check_unchanged(0, "action=KEEP verified=no", "--assess", "shared")
        # The matching basename in the newer directory cannot stand in for the old file.
        (self.root / paths[0]).unlink()
        self.check_unchanged(1, "BROKEN_LINK index.md:1")

    def test_unindexed_and_replaced_source_can_leave_green_structure(self):
        (self.root / "index.md").write_bytes(b"[Rule](rule.txt)\n")
        old = self.root / "rule.txt"
        old.write_bytes(b"K7=P")
        self.check_unchanged(0, "[PASS]")
        initial = snapshot(self.root)
        extra = self.root / "71.txt"
        extra.write_bytes(b"K7=Q")
        self.check_unchanged(0, "[PASS]")
        current = snapshot(self.root)
        self.assertEqual(current.keys() - initial.keys(), {Path("71.txt")})
        self.assertTrue(initial.items() <= current.items())
        old.write_bytes(b"K7=Z")
        self.check_unchanged(0, "[PASS]")
        self.assertNotEqual(initial[Path("rule.txt")][0], snapshot(self.root)[Path("rule.txt")][0])

    def test_rollback_of_both_catalog_and_files_needs_an_independent_target(self):
        catalog = self.root / "index.md"
        data = self.root / "bundle.txt"

        def restore(payload):
            data.write_bytes(payload)
            digest = hashlib.sha256(payload).hexdigest()
            catalog.write_text(f"[Bundle](bundle.txt) {digest}\n", encoding="utf-8")
            self.check_unchanged(0, "[PASS]")
            self.assertIn(hashlib.sha256(data.read_bytes()).hexdigest(), catalog.read_text("utf-8"))

        restore(b"row1\nrow2\n")
        target = snapshot(self.root)[Path("bundle.txt")][0]
        restore(b"row1\n")
        self.assertNotEqual(target, snapshot(self.root)[Path("bundle.txt")][0])


if __name__ == "__main__":
    unittest.main()
