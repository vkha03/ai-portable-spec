"""Validate inputs to independent reviews. These checks cannot score an agent."""
import hashlib
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile

from source_packet import domains, edges, packet
from test_release import RESOURCES


class SourceTrial(unittest.TestCase):
    def test_packets(self):
        for i in range(3):
            with tempfile.TemporaryDirectory() as tmp:
                place = Path(tmp)
                packet(place / "p", RESOURCES, i)
                edges(place / "e", RESOURCES, i)
                domains(place / "d", RESOURCES, i)
                files = list((place / "p/L").glob("*/*.docx"))
                self.assertEqual(len(files), 4)
                old = next(p for p in files if p.name == "v.docx")
                copy = next(p for p in files if p.name == "final.docx")
                self.assertEqual(old.read_bytes(), copy.read_bytes())
                newer = next(p for p in files if p.name not in {"v.docx", "final.docx", "m.docx"})
                self.assertLess(newer.stat().st_mtime, copy.stat().st_mtime)
                with zipfile.ZipFile(newer) as z:
                    self.assertIn(f"phí {31+i}", z.read("word/document.xml").decode())
                self.assertFalse(zipfile.is_zipfile(place / "e/Y/z.docx"))
                digest = hashlib.sha256((place / "e/X/n.docx").read_bytes()).hexdigest()
                self.assertIn(digest, (place / "e/TASK.md").read_text("utf8"))
                git = ["git", "-c", "core.fsmonitor=false"]
                sw = place / "d/S"
                self.assertEqual(subprocess.check_output(git + ["show", "HEAD:fee.py"], cwd=sw,
                                                         text=True).strip(), "MIN = 101")
                self.assertEqual(subprocess.check_output(git + ["show", ":fee.py"], cwd=sw,
                                                         text=True).strip(), "MIN = 99")
                self.assertEqual((sw / "fee.py").read_text().strip(), f"MIN = {96+i}")
                subprocess.run(git + ["check-ignore", "audit.txt"], cwd=sw, check=True, capture_output=True)

    def test_entry_parity(self):
        blocks = set()
        for p in RESOURCES.glob("AGENTS*.tmpl"):
            entry = p.read_text("utf8")
            start = entry.index("Tra đúng mục")
            block = entry[start:entry.index("Khi Apply, thử ca sai", start)]
            self.assertIn("trước hành động", block)
            self.assertIn("qua tóm tắt", block)
            self.assertIn("ngoài chỉ mục", block)
            blocks.add(block)
        self.assertEqual(len(blocks), 1)
