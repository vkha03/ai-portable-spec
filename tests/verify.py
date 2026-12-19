"""Run each standalone check-docs CLI against the same disposable repositories."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
CANARY = "DO_NOT_ECHO_4826"
TOKEN = "ghp_" + "X" * 36
STANDARD = {
    "docs/README.md": "# Index\n",
    "docs/rfc/_template.md": "# Template\n",
    "CHANGELOG.md": "# Changes\n",
    ".env.example": "# No environment variables\n",
}


def header(tier="lite", version="2.1"):
    return f"<!-- ai-portable-spec: v{version} | tier: {tier} -->\n"


class CheckDocs(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "repo with spaces"
        self.write("AGENTS.md", header())
        self.write("STATE.md", "# State\n")
        self.write("docs/spec.md", "# Project\n## RFC\n")
        # Copy each single file in isolation, as in a downstream repo.
        self.commands = {}
        for runtime, name in ((sys.executable, "check-docs.py"), ("node", "check-docs.mjs")):
            directory = self.base / name
            directory.mkdir()
            script = shutil.copyfile(SCRIPTS / name, directory / name)
            self.commands[name] = [runtime, str(script)]

    def write(self, path, data):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))

    def check(self, exit_code=0, *expected, args=(), default_root=False, absent=(), listing=None):
        for name, command in self.commands.items():
            with self.subTest(checker=name, args=args):
                cli = [] if default_root else ["--root", str(self.root)]
                result = subprocess.run(
                    [*command, *cli, *args], cwd=self.root if default_root else self.base,
                    capture_output=True, encoding="utf-8", timeout=15,
                )
                output = result.stdout + result.stderr
                for value in (CANARY, TOKEN, str(self.base), self.base.as_posix(),
                              "Traceback", "Error:", *absent):
                    self.assertNotIn(value, output)
                self.assertEqual(result.returncode, exit_code, output)
                if listing is not None:
                    self.assertEqual(result.stderr, "")
                    self.assertCountEqual(result.stdout.splitlines(), listing)
                elif "--open-rfcs" not in args and exit_code in (0, 1):
                    self.assertIn("[PASS]" if exit_code == 0 else "[FAIL]", output)
                for value in expected:
                    self.assertIn(value, output)

    def test_minimal_lite_and_cli(self):
        self.check(default_root=True)
        self.check(listing=[], args=("--open-rfcs",))
        self.check(2, args=("--root",), default_root=True)
        self.check(2, args=(f"--{CANARY}",))
        self.check(1, args=("--root", CANARY), default_root=True)

    def test_renamed_checker(self):
        for runtime, path in self.commands.values():
            original = Path(path)
            renamed = original.with_name("project-check" + original.suffix)
            shutil.copyfile(original, renamed)
            proc = subprocess.run([runtime, str(renamed), "--help"], capture_output=True,
                                  encoding="utf-8", timeout=15)
            self.assertEqual(proc.returncode, 0)
            self.assertIn(renamed.name, proc.stdout)
            self.assertNotIn(str(self.base), proc.stdout)

    def test_root_files(self):
        for path in ("AGENTS.md", "STATE.md", "docs/spec.md"):
            with self.subTest(path=path):
                file = self.root / path
                original = file.read_bytes()
                file.unlink()
                self.check(1, "MISSING_FILE", path)
                self.write(path, " \t\r\n")
                self.check(1, "EMPTY_FILE", path)
                self.write(path, original)

    def test_exact_header_and_limits(self):
        for bad in ("# Instructions\n", header(version="1"), header("unknown"), "\n" + header()):
            self.write("AGENTS.md", bad)
            self.check(1, "SPEC_HEADER")
        files = {
            "AGENTS.md": "\ufeff" + header().replace("\n", "\r\n") + "a\r\n" * 149,
            "STATE.md": "s\n" * 60,
            "packages/site/AGENTS.md": "p\n" * 80,
        }
        for path, contents in files.items():
            self.write(path, contents)
        self.check()
        for path, contents in files.items():
            self.write(path, contents + "extra\n")
            self.check(1, "LINE_LIMIT", path)
            self.write(path, contents)

    def test_standard_and_full(self):
        (self.root / "docs/spec.md").unlink()
        self.write("AGENTS.md", header("standard"))
        for path, contents in STANDARD.items():
            self.write(path, contents)
        self.check()
        for path, contents in STANDARD.items():
            with self.subTest(path=path):
                (self.root / path).unlink()
                self.check(1, "MISSING_FILE", path)
                self.write(path, " \n")
                self.check(1, path)
                self.write(path, contents)
        self.write("AGENTS.md", header("full"))
        self.check(1, "TIER_STRUCTURE")
        self.write("docs/adr/first.md", "  \n")
        self.check(1, "TIER_STRUCTURE")
        self.write("docs/adr/first.md", "# Decision\n")
        self.check()

    def test_v2_compatibility_still_checks_content(self):
        self.write("AGENTS.md", header("full", "2"))
        (self.root / "docs/spec.md").unlink()
        self.check(0, "[WARN]", "LEGACY_V2")
        self.write("docs/rfc/old.md", f"Status: {CANARY}\n[link](gone)\n{TOKEN}")
        self.check(1, "LEGACY_V2", "RFC_STATUS", "BROKEN_LINK", "SECRET")

    def test_lite_topics(self):
        self.write("docs/spec.md", "~~~\n## RFC\n~~~\n")
        self.check(1, "TIER_STRUCTURE")
        section = "## Đang thảo luận / Chưa triển khai (RFC)\n"
        section += f"### {CANARY}\nStatus: EXPLORING\n### Closed\nStatus: REJECTED\n"
        self.write("docs/spec.md", section + "## Other\n### Unrelated\n")
        self.check()
        self.check(args=("--open-rfcs",), listing=["docs/spec.md:3 EXPLORING"])
        self.write("docs/spec.md", section + "### Late\n\n\n\n\nStatus: EXPLORING\n")
        self.check(1, "RFC_STATUS")
        self.check(1, "RFC_STATUS", args=("--open-rfcs",))

    def test_rfc_status_required_in_first_five_lines(self):
        cases = ("", f"Status: {CANARY}", "> Status: EXPLORING",
                 "<!--\nStatus: EXPLORING\n-->", "~~~\nStatus: EXPLORING\n~~~",
                 "Status: EXPLORING\nStatus: REJECTED", "Status: EXPLORING\n" + "\n" * 5 + "Status: REJECTED", "\n" * 5 + "Status: EXPLORING")
        for i, body in enumerate(cases):
            self.write(f"docs/rfc/sub/{i}.md", body)
        paths = [f"docs/rfc/sub/{i}.md:" for i in range(len(cases))]
        self.check(1, "RFC_STATUS", *paths)
        self.check(1, "RFC_STATUS", *paths, args=("--open-rfcs",))

    def test_open_and_closed_rfcs(self):
        self.write("docs/rfc/README.md", "# Index")
        self.write("docs/rfc/_template.md", "Status: EXPLORING")
        self.write("docs/rfc/sub/a.md", f"# {CANARY}\n\n\n\n- **Status**: **EXPLORING**\n")
        self.write("pkg/docs/rfc/b.md", "Status: READY_TO_BUILD\n[CẦN XÁC NHẬN]\n")
        self.write("docs/rfc/c.md", "Status: IMPLEMENTED")
        self.write("docs/rfc/d.md", "Status: SUPERSEDED")
        self.write("docs/rfc/e.md", "Status: REJECTED")
        self.check(0, "[WARN]", "RFC_IMPLEMENTED", "RFC_REPLACEMENT", "RFC_OPEN_QUESTION")
        self.write("docs/rfc/d.md", "Status: SUPERSEDED\n[Next](sub/a.md)")
        self.check(absent=("RFC_REPLACEMENT",))
        self.write("plugins/broken.md", b"\xff")
        self.write("STATE.md", "[bad](missing)")
        self.check(args=("--open-rfcs",), listing=[
            "docs/rfc/sub/a.md:5 EXPLORING", "pkg/docs/rfc/b.md:1 READY_TO_BUILD",
        ])

    def test_links(self):
        self.write("docs/a (b).md", "# Target")
        self.write("docs/x(y(z)).md", "# Nested")
        self.write("pkg/guide.md", """
[angle](<../docs/a (b).md> "title")
[encoded](/docs/a%20%28b%29.md?x=1#part) [dir](../docs/)
[nested](../docs/x(y(z)).md "title") [here](#part)
[web](//example.invalid) [scheme](custom:thing)
[ref]: <../docs/a (b).md> "title"
`[code](missing)` <!-- [comment](missing) -->
```md
[example](missing)
```
""")
        for i, link in enumerate(("![alt]({})", "[ref]: <{}> 'title'", "[`code`]({})",
                                  "[a](gone({}))", "[a](<{} x> \"title\")")):
            self.write(f"pkg/{i}.md", "# Guide\n" + link.format(CANARY))
        self.check(1, "BROKEN_LINK", *(f"pkg/{i}.md:2" for i in range(5)), absent=("pkg/guide.md:",))

    def test_monorepo_scope_and_secret_redaction(self):
        for path in ("docs/archive/x.md", "apps/docs/archive/x.md", ".git/a.md",
                     "node_modules/a.md", "pkg/.next/a.md", "out/a.md", "pkg/.env"):
            self.write(path, TOKEN)
        self.write(".env.example", "DB=postgres://test:YOUR_PASSWORD@localhost/db\n[skip](gone)")
        self.check()
        self.write(".agents/role.md", f"~~~\nệ{TOKEN}ệ\n~~~")
        self.write("plugins/a.md", f"[example]({CANARY})")
        self.write("pkg/.env.example", f"DB=mysql://test:{CANARY}@localhost/db")
        self.check(1, "SECRET", ".agents/role.md:2", "plugins/a.md:1", "pkg/.env.example:1")

    def test_unsafe_names(self):
        for stem in (TOKEN, "%67" + TOKEN[1:], "%2567" + TOKEN[1:]):
            self.write(stem + ".md", "Text")
            self.check(1, "SECRET", "[redacted]", absent=(stem,))
            (self.root / (stem + ".md")).unlink()
        if os.name != "nt":
            self.write(f"unsafe\n{CANARY}.md", "[bad](missing)")
            self.check(1, "BROKEN_LINK", "[redacted]")

    def test_diagnostics_omit_payloads(self):
        encoded = "%67" + TOKEN[1:]
        self.write("docs/links.md", f"[a](absent?secret={TOKEN}) [b](gone/{encoded})")
        self.write("docs/rfc/fake.md", f"Status: {TOKEN}")
        self.check(1, "SECRET", "BROKEN_LINK", "RFC_STATUS", "docs/links.md:1",
                   absent=(TOKEN.upper(), encoded, "absent?", "gone/"))
        self.check(1, "RFC_STATUS", args=("--open-rfcs",), absent=(TOKEN.upper(), encoded))

    def test_nested_lite(self):
        self.write("apps/cli/docs/spec.md", "## RFC\n### Sample\nStatus: READY_TO_BUILD")
        self.check(args=("--open-rfcs",), listing=["apps/cli/docs/spec.md:3 READY_TO_BUILD"])
        self.write("apps/cli/AGENTS.md", "")
        self.check(1, "EMPTY_FILE", "apps/cli/AGENTS.md")

    def test_bad_encoding(self):
        self.write("docs/invalid.md", b"\xff\xfe")
        self.check(1, "docs/invalid.md")

    def test_outside_root(self):
        (self.base / "outside.md").write_text("Content", encoding="utf-8")
        self.write("guide.md", "[outside](../outside.md)\n[encoded](%2e%2e/outside.md)")
        self.check(1, "BROKEN_LINK", "guide.md:1", "guide.md:2")

    @unittest.skipUnless(os.name == "nt", "Windows junction")
    def test_windows_junction(self):
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "sample.md").write_text(TOKEN, encoding="utf-8")
        subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", "alias", r"..\outside"],
                       cwd=self.root, check=True, capture_output=True)
        self.check()
        self.write("guide.md", "[dir](alias/sample.md)")
        self.check(1, "BROKEN_LINK", "guide.md:1", absent=("SECRET",))

    def test_symlinks(self):
        outside = self.base / "external"
        outside.mkdir()
        target = outside / "sample.md"
        target.write_text(TOKEN, encoding="utf-8")
        try:
            (self.root / "external").symlink_to(outside, target_is_directory=True)
            (self.root / "external.md").symlink_to(target)
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"Symlinks unavailable ({type(error).__name__})")
        self.check()
        self.write("guide.md", "[file](external.md)\n[dir](external/sample.md)")
        self.check(1, "BROKEN_LINK", "guide.md:1", "guide.md:2", absent=("SECRET",))


if __name__ == "__main__":
    unittest.main()
