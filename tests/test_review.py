"""Small real Git repos, never the developer's working tree."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "review-changes.py"


class ReviewTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        (self.root / "src").mkdir()
        (self.root / "docs").mkdir()
        self.put("STATE.md")
        self.put("docs/rules.md")
        self.put("src/example.js")
        self.git("add", ".")
        self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args])

    def commit(self):
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")

    def put(self, path, body="initial"):
        (self.root / path).write_text(body, encoding="utf-8")

    def run_review(self, *args, status=0):
        result = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.root), *args],
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, status, result.stderr)
        return result.stdout + result.stderr

    def test_scopes_and_base(self):
        args = ("--scope", "src=docs/rules.md")
        self.assertNotIn("WARN", self.run_review(*args))
        self.put("src/example.js", "different")
        self.assertIn("DOC_REVIEW", self.run_review(*args))
        self.git("add", "src")
        self.assertIn("DOC_REVIEW", self.run_review(*args))
        self.commit()
        self.assertIn("DOC_REVIEW", self.run_review(*args))
        self.assertNotIn("WARN", self.run_review(*args, "--base", "HEAD"))
        self.put("docs/rules.md", "changed")
        self.assertIn("DOC_TOUCHED", self.run_review(*args))
        self.assertIn("DOC_MISSING", self.run_review("--scope", "src=docs/other.md"))

    def test_no_git_and_archived_note(self):
        self.run_review("--root", str(self.root / "src"), status=2)
        with tempfile.TemporaryDirectory() as no_repo:
            self.run_review("--root", no_repo, status=2)
        self.run_review("--scope", "src=docs/archive/report.md", status=2)

    def test_untracked_and_bad_args(self):
        self.put("src/private-example.js")
        self.put("docs/README.md")
        out = self.run_review()
        self.assertIn("DOC_REVIEW", out)
        self.assertNotIn("private-example", out)
        self.assertNotIn("private-example", self.run_review("--base", "private-example", status=2))
        self.run_review("--scope", "src=../outside.md", status=2)
        self.run_review("--scope", "src=docs/rfc/draft.md", status=2)


if __name__ == "__main__":
    unittest.main()
