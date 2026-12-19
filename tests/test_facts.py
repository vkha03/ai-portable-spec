"""Validate selected-line comparisons on synthetic sources and counterexamples."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "review-facts.py"
PRIVATE = "local-only-canary"
TABLE = "| R1 | Report | Unknown |\n| S1 | Source | Not checked |\n| H1 | Handoff | Limited |\n"
TEXT = "Independent result 85%. Exclude assisted attempts.\n"
POS = "| module | 0 | 0 | 14 |\nLost reply means unknown. Stop and reconcile.\n"


class FactReviewTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        # The OS can provide TMPDIR through a symlink, notably /var on macOS.
        root = Path(temporary.name).resolve(strict=True) / PRIVATE
        root.mkdir()
        self.ref = root / "Mốc tin cậy.md"
        self.target = root / "Current file.md"

    def invoke(self, expected, *lines, reference=None, current=None, extra=()):
        args = [sys.executable, "-I", "-B", str(SCRIPT),
                "--reference", str(reference or self.ref), "--current", str(current or self.target)]
        for n in lines:
            args.extend(("--line", str(n)))
        args.extend(extra)
        p = subprocess.run(args, capture_output=True, encoding="utf-8", timeout=10)
        self.assertNotIn(PRIVATE, p.stdout + p.stderr)
        self.assertNotIn("Traceback", p.stderr)
        self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
        return p.stdout

    def test_controls_and_eleven_changes(self):
        r, s, h = TABLE.splitlines(keepends=True)
        changes = [(TABLE, candidate) for candidate in (
            s+h, r+h, r+s, h, TABLE+s, TABLE.replace("R1", "T1").replace("S1", "R1").replace("T1", "S1"),
            TABLE.replace("Source", "Signed"))]
        changes.extend([(TEXT, TEXT.replace("85", "95")), (TEXT, TEXT.replace("Exclude", "Include")),
                        (POS, POS.replace("0 | 0 | 14", "14 | 14 | 0")),
                        (POS, POS.replace("unknown. Stop", "failed. Retry"))])
        for source, variant in changes:
            with self.subTest(variant=variant):
                self.ref.write_bytes(source.encode())
                self.target.write_bytes(variant.encode())
                stamp = self.target.stat().st_mtime_ns
                report = self.invoke(1, *range(1, len(source.splitlines()) + 1))
                self.assertIn("reference_line=", report)
                self.assertEqual(self.target.stat().st_mtime_ns, stamp)
                self.assertEqual(self.target.read_bytes(), variant.encode())
        self.ref.write_bytes(TABLE.encode())
        self.target.write_bytes((PRIVATE + "\n" + h+s+r.replace("|", " | ")).replace(
            "\n", "\r\n").encode("utf-8-sig"))
        self.assertIn("verified=no", self.invoke(0, 1, 2, 3))

    def test_no_answer_from_example_or_duplicate(self):
        self.ref.write_bytes(TEXT.encode())
        for variant in ("~~~txt\n"+TEXT+"~~~\n", "> "+TEXT, "    "+TEXT, TEXT*2, PRIVATE):
            self.target.write_bytes(variant.encode())
            self.invoke(1, 1)
        self.ref.write_bytes((TABLE+TABLE).encode())
        self.invoke(2, 1)

    def test_blocked_or_invalid_never_reports_match(self):
        self.ref.write_bytes(TEXT.encode())
        self.invoke(2, 1)
        self.target.write_bytes(TEXT.encode())
        for args in [(0,), (2,), (1, 1), (PRIVATE,), ()]:
            self.invoke(2, *args)
        self.invoke(2, 1, current=self.ref)
        for data in (b"\xff", b"\0", b"~~~\n", b""):
            self.target.write_bytes(data)
            self.invoke(2, 1)
        self.invoke(2, 1, reference=self.ref.parent)

    def test_lazy_quotes_and_html_code_are_not_evidence(self):
        self.ref.write_bytes(TEXT.encode())
        for example in ("> Example\ncontinued\n"+TEXT, "  > Example\n"+TEXT,
                        "<PRE class='example'>\n"+TEXT+"</pre>\n",
                        "<code>\n"+TEXT+"</code>\n",
                        "<pre><code>\n~~~\n"+TEXT+"</code></pre>\n"):
            with self.subTest(example=example):
                self.target.write_bytes(example.encode())
                self.invoke(1, 1)
                self.invoke(2, example.splitlines().index(TEXT.strip())+1,
                            reference=self.target, current=self.ref)
                self.target.write_bytes((example+"\n"+TEXT).encode())
                self.invoke(0, 1)
        for prefix in ("> Example\n## Live\n", "> Example\n~~~\na\n~~~\n", "<pre>sample</pre>\n"):
            self.target.write_bytes((prefix+TEXT).encode())
            self.invoke(0, 1)
        for prefix in ("<pre>\n", "<pre><code>\n</pre>\n"):
            self.target.write_bytes((prefix+TEXT).encode())
            self.invoke(2, 1)

    def test_decimal_lines_and_invisible_input(self):
        self.ref.write_bytes(TEXT.encode())
        self.target.write_bytes(TEXT.encode())
        for n in ("0_1", "+1", "1 ", "１", "٠١"):
            self.invoke(2, n)
        self.invoke(0, "01")
        hidden = " \t\u0085\u00ad\u200b\ufeff\x1b\n"
        self.target.write_bytes(hidden.encode())
        self.invoke(2, 1)
        self.ref.write_bytes((hidden+TEXT).encode())
        self.target.write_bytes((hidden+TEXT).encode())
        self.invoke(2, 1)
        self.invoke(0, 2)

    def test_added_contradiction_still_needs_an_authority_check(self):
        self.ref.write_bytes(TEXT.encode())
        self.target.write_bytes((TEXT + "Later exception: include assisted attempts.\n").encode())
        self.assertEqual(self.invoke(0, 1).strip(), "[MATCH] selected=1 verified=no")

    def test_physical_lines_and_table_keys_are_distinct(self):
        self.ref.write_bytes(("r1\nNote\u2028continued\n" + TABLE).encode())
        self.target.write_bytes(("r1\n" + TABLE).encode())
        self.assertIn("selected=2", self.invoke(0, 1, 3))
        self.assertIn("reference_line=2", self.invoke(1, 2))
        self.invoke(2, 1, current=self.target.parent / ".." / PRIVATE / self.target.name)
        if os.name == "nt":
            self.invoke(2, 1, current=Path(self.target.drive + self.target.name))
            self.invoke(2, 1, current=Path(str(self.target) + "::$DATA"))

    def test_duplicate_path_flags_never_choose_the_last_one(self):
        self.ref.write_bytes(TEXT.encode())
        self.target.write_bytes(b"Other policy\n")
        for flag, body in (("--reference", b"Other policy\n"), ("--current", TEXT.encode())):
            replacement = self.ref.parent / "replacement.md"
            replacement.write_bytes(body)
            self.assertIn("[BLOCKED]", self.invoke(2, 1, extra=(flag, str(replacement))))

    def test_comments_and_mixed_indentation_are_not_evidence(self):
        self.ref.write_bytes(TEXT.encode())
        for variant in ("   \t" + TEXT, " \t" + TEXT, "<!--\n" + TEXT + "-->\n"):
            self.target.write_bytes(variant.encode())
            self.invoke(1, 1)
        self.target.write_bytes(("<!-- note -->\n" + TEXT).encode())
        self.invoke(0, 1)
        self.target.write_bytes(("<!--\n" + TEXT).encode())
        self.invoke(2, 1)

    @unittest.skipUnless(os.name == "nt", "Windows junction")
    def test_windows_junction(self):
        self.ref.write_bytes(TEXT.encode())
        self.target.write_bytes(TEXT.encode())
        alias = self.ref.parent.parent / "alias"
        subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", "alias", PRIVATE],
                       cwd=alias.parent, check=True, capture_output=True)
        self.invoke(2, 1, reference=alias / self.ref.name)
        self.invoke(2, 1, current=alias / self.target.name)

    def test_rejects_file_and_parent_symlinks(self):
        self.ref.write_bytes(TEXT.encode())
        self.target.write_bytes(TEXT.encode())
        file_link = self.ref.parent / "copy"
        dir_link = self.ref.parent.parent / "alias"
        try:
            file_link.symlink_to(self.target)
            dir_link.symlink_to(self.ref.parent, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks unavailable")
        self.invoke(2, 1, current=file_link)
        self.invoke(2, 1, reference=dir_link / self.ref.name)

    def test_rejects_multiple_links(self):
        self.ref.write_bytes(TEXT.encode())
        try:
            os.link(self.ref, self.target)
        except OSError:
            self.skipTest("Hard links unavailable")
        self.invoke(2, 1)


if __name__ == "__main__":
    unittest.main()
