"""Check the skill repository itself in addition to the downstream fixtures."""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class HandoffTest(unittest.TestCase):
    def test_repository_docs(self):
        for runtime, name in ((sys.executable, "check-docs.py"), ("node", "check-docs.mjs")):
            with self.subTest(checker=name):
                result = subprocess.run(
                    [runtime, str(ROOT / "scripts" / name), "--root", str(ROOT)],
                    capture_output=True, encoding="utf-8", timeout=15,
                )
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_claude_entrypoint(self):
        bridge = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        for target in ("AGENTS.md", "STATE.md"):
            self.assertIn(target, bridge)
