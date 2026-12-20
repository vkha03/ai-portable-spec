"""Build a release archive from explicit inputs. Never touch the active installation."""
import hashlib
from pathlib import Path
import subprocess
import re
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = """
SKILL.md README.md CHANGELOG.md
references/blind-rebuild-audit.md references/rebuild-blueprint.md references/rollback.md references/guard.md
resources/AGENTS-lite.md.tmpl resources/AGENTS-workspace.md.tmpl resources/AGENTS.md.tmpl
resources/CLAUDE.md.tmpl resources/STATE.md.tmpl resources/docs-readme.md.tmpl
resources/rfc-template.md resources/spec-lite.md.tmpl
scripts/check-docs.mjs scripts/check-docs.py scripts/review-changes.py scripts/review-facts.py scripts/portable_guard.py
""".split()


def build(out, source=ROOT):
    version, = re.findall(r'^  version: "(\d+\.\d+\.\d+)"$',
                          (source / "SKILL.md").read_text("utf8").split("---\n")[1], re.M)
    out.mkdir()
    archive = out / f"ai-portable-repo-v{version}.zip"
    with zipfile.ZipFile(archive, "x") as bundle:
        for name in FILES:
            path = source / name
            if path.resolve() != path or path.is_symlink() or not path.is_file():
                raise ValueError(name)
            # All allowlisted inputs are UTF-8 text. Canonicalize Git autocrlf.
            data = path.read_bytes().replace(b"\r\n", b"\n")
            if name in ("README.md", "CHANGELOG.md"):
                # Development links need the full checkout. Keep the bundle offline.
                data = data.split("## Kiểm thử chính skill".encode())[0]
                data = re.sub(rb"\[([^\]\n]+)\]\(docs/[^)]+\)", rb"\1", data)

            info = zipfile.ZipInfo("ai-portable-repo/" + name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            bundle.writestr(info, data)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (out / "SHA256SUMS").write_bytes(f"{digest}  {archive.name}\n".encode("ascii"))
    return archive


class Candidate(unittest.TestCase):
    def test_checkout_and_upgrade(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            checkout = root / "Nguồn thử"
            for name in FILES:
                path = checkout / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text((ROOT / name).read_text("utf8"), encoding="utf8", newline="\r\n")
            (checkout / "private.txt").write_bytes(b"excluded")
            first = build(root / "preview")
            self.assertEqual(first.read_bytes(), build(root / "crlf", checkout).read_bytes())
            self.assertEqual(first.name, "ai-portable-repo-v3.2.1.zip")
            digest = hashlib.sha256(first.read_bytes()).hexdigest()
            self.assertEqual((first.parent / "SHA256SUMS").read_bytes(),
                             f"{digest}  {first.name}\n".encode("ascii"))
            skills = root / "Cài thử" / "skills"
            active = skills / "ai-portable-repo"
            active.mkdir(parents=True)
            old = {"SKILL.md": b"old version\n", "custom.md": b"local customization\r\n"}
            for name, data in old.items():
                (active / name).write_bytes(data)
            with zipfile.ZipFile(first) as bundle:
                bundle.extractall(root / "staging")
            backup = active.rename(root / "previous")
            (root / "staging" / active.name).rename(active)
            self.assertEqual(list(skills.rglob("SKILL.md")), [active / "SKILL.md"])
            self.assertFalse((active / "private.txt").exists())
            active.rename(root / "retired")
            self.assertFalse(list(skills.rglob("SKILL.md")))
            backup.rename(active)
            self.assertEqual({p.name: p.read_bytes() for p in active.iterdir()}, old)

    def test_product_boundary(self):
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(build(Path(tmp).resolve() / "rc")) as bundle:
                for member in bundle.namelist():
                    root, folder, *parts = member.split("/")
                    self.assertEqual(root, "ai-portable-repo")
                    self.assertIn(folder, {"resources", "references", "scripts"} if parts
                                  else {"SKILL.md", "README.md", "CHANGELOG.md"})
                    if folder == "resources":
                        for marker in ("docs/plan-", "ci/",
                                       "docs/research/", "ai-portable-spec · Phát triển skill"):
                            self.assertNotIn(marker, bundle.read(member).decode("utf8"))

    def test_clean_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            first, second = (build(root / part) for part in ("a", "b"))
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with zipfile.ZipFile(first) as z:
                self.assertEqual(z.namelist(), ["ai-portable-repo/" + n for n in FILES])
                z.extractall(root / "install")
            installed = root / "install/ai-portable-repo"
            self.assertIn('version: "3.2.1"', (installed / "SKILL.md").read_text("utf8"))
            readme = (installed / "README.md").read_text("utf8")
            self.assertIn(f"/releases/download/v3.2.1/{first.name}", readme)
            self.assertIn("/releases/download/v3.2.1/SHA256SUMS", readme)
            self.assertIn("## 3.2.1", (installed / "CHANGELOG.md").read_text("utf8").splitlines())
            for doc in installed.rglob("*.md"):
                for link in re.findall(r"\]\(([^)\n]+)\)", doc.read_text("utf8")):
                    if not link.startswith(("https:", "#")):
                        target = (doc.parent / link.split("#")[0]).resolve()
                        self.assertTrue(target.is_relative_to(installed) and target.is_file(),
                                        (doc.name, link))
            for name in FILES:
                if name not in ("README.md", "CHANGELOG.md"):
                    self.assertEqual((installed / name).read_bytes(),
                                     (ROOT / name).read_bytes().replace(b"\r\n", b"\n"))
            for exe, script in [(sys.executable, "check-docs.py"), ("node", "check-docs.mjs")]:
                result = subprocess.run([exe, str(installed / "scripts" / script), "--root", str(ROOT)],
                                        cwd=root, capture_output=True, timeout=60)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    print(build(Path(sys.argv[1])))
