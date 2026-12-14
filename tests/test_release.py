"""Smoke-test installer resources as a downstream project would use them."""
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "resources"


class ReleaseTest(unittest.TestCase):
    def test_distribution(self):
        instructions = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = instructions.split("---\n")[1]
        self.assertIn("name: ai-portable-repo\n", frontmatter)
        version = re.search(r'^  version: "(\d+\.\d+\.\d+)"$', frontmatter, re.M)[1]
        self.assertTrue(version.startswith("2.1."))
        for f in ["README.md", "CHANGELOG.md"]:
            self.assertIn(version, (ROOT / f).read_text(encoding="utf-8"))
        for doc in [ROOT / "SKILL.md", ROOT / "README.md", *ROOT.glob("references/*.md")]:
            for rel in re.findall(r"\]\(([^)\n]+)\)", doc.read_text(encoding="utf-8")):
                if not rel.startswith(("https:", "#")):
                    self.assertTrue((doc.parent / rel.split("#")[0]).is_file(), (doc.name, rel))

    def invoke(self, repo, *extra, expected=0):
        for runtime, file in [(sys.executable, "check-docs.py"), ("node", "check-docs.mjs")]:
            result = subprocess.run([runtime, str(ROOT / "scripts" / file), "--root", str(repo), *extra],
                                    capture_output=True, encoding="utf-8", timeout=15)
            self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
            yield result.stdout + result.stderr

    def render(self, root, tier):
        def put(path, source):
            out = root / path
            out.parent.mkdir(exist_ok=True, parents=True)
            out.write_text(source, encoding="utf-8")

        def template(name):
            return (RESOURCES / name).read_text(encoding="utf-8")

        lite = tier == "lite"
        body = template("AGENTS-lite.md.tmpl" if lite else "AGENTS.md.tmpl")
        put("AGENTS.md", body.replace("<standard|full>", tier))
        put("STATE.md", template("STATE.md.tmpl"))
        put("CLAUDE.md", template("CLAUDE.md.tmpl"))
        if lite:
            put("docs/spec.md", template("spec-lite.md.tmpl"))
        else:
            put("docs/README.md", template("docs-readme.md.tmpl"))
            put("docs/rfc/_template.md", template("rfc-template.md"))
            put("CHANGELOG.md", "# Local fixture")
            put(".env.example", "# None")
            if tier == "full":
                put("docs/adr/0001-local.md", "# Keep fixtures local")

    def test_templates_with_both_runtimes(self):
        for tier in ("lite", "standard", "full"):
            with self.subTest(tier=tier), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                self.render(root, tier)
                for output in self.invoke(root):
                    self.assertNotIn("[WARN]", output)
                for output in self.invoke(root, "--open-rfcs"):
                    self.assertEqual(output, "")
                if tier != "lite":
                    (root / "docs/rfc/work.md").write_bytes((RESOURCES / "rfc-template.md").read_bytes())
                    for output in self.invoke(root, "--open-rfcs"):
                        self.assertEqual(output.strip(), "docs/rfc/work.md:2 EXPLORING")

    def test_directory_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            self.render(root, "lite")
            outside = Path(tmp) / "outside"
            outside.mkdir()
            (outside / "sample.md").write_text("[bad](missing)", encoding="utf-8")
            link = root / "external"
            if os.name == "nt":
                subprocess.run(["node", "-e",
                                "require('node:fs').symlinkSync(process.argv[1],process.argv[2],'junction')",
                                str(outside), str(link)], check=True)
            else:
                link.symlink_to(outside, target_is_directory=True)
            try:
                for output in self.invoke(root):
                    self.assertNotIn("sample.md", output)
                (root / "README.md").write_text("[external](external/sample.md)", encoding="utf-8")
                for output in self.invoke(root, expected=1):
                    self.assertIn("BROKEN_LINK README.md:1", output)
                    self.assertNotIn("sample.md", output)
            finally:
                if os.name == "nt":
                    link.rmdir()
                else:
                    link.unlink()


if __name__ == "__main__":
    unittest.main()
