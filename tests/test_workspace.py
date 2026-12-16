"""Exercise the public workspace contract with isolated copies of each CLI."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
CANARY = "DO_NOT_ECHO_WORKSPACE_3527"


def header(profiles, tier="lite"):
    return f"<!-- ai-portable-spec: v3.0 | tier: {tier} | profiles: {profiles} -->\n"


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "workspace without git"
        self.root.mkdir()
        self.commands = []
        for runtime, name in ((sys.executable, "check-docs.py"), ("node", "check-docs.mjs")):
            folder = self.base / name
            folder.mkdir()
            script = shutil.copyfile(SCRIPTS / name, folder / name)
            self.commands.append([runtime, str(script)])

    def put(self, path, body):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(body.encode("utf-8") if isinstance(body, str) else body)

    def check(self, code, *args, contains=(), line=None):
        for command in self.commands:
            with self.subTest(checker=Path(command[1]).name, args=args):
                result = subprocess.run(
                    [*command, "--root", str(self.root), *args], cwd=self.base,
                    capture_output=True, encoding="utf-8", timeout=15,
                )
                output = result.stdout + result.stderr
                for value in (CANARY, str(self.base), self.base.as_posix(), "Traceback", "Error:"):
                    self.assertNotIn(value, output)
                self.assertEqual(result.returncode, code, output)
                for token in contains:
                    self.assertIn(token, output)
                if line is not None:
                    self.assertEqual(result.stdout.splitlines(), [line])
                    self.assertEqual(result.stderr, "")

    def assess(self, signals, declared, required, action):
        line = f"[ASSESS] declared={declared} required={required} action={action} verified=no"
        self.check(0 if action == "KEEP" else 1, "--assess", signals, line=line)

    def test_software_upgrade_preserves_lite_rules_and_never_rewrites_sources(self):
        self.put("AGENTS.md", "<!-- ai-portable-spec: v2.1 | tier: lite -->\n")
        self.put("STATE.md", "# Current work\n")
        self.put("docs/spec.md", "# Fees\nMoney examples only.\n## RFC\n")
        self.check(0, contains=("[PASS]",))
        self.assess("low,volume", "lite", "lite", "KEEP")
        self.put("AGENTS.md", header("software,knowledge"))
        self.check(0, contains=("[PASS]",))

        def snapshot():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

        before = snapshot()
        self.assess("multi-flow", "lite", "standard", "UPGRADE")
        self.assess("money,unknown,shared", "lite", "full", "UPGRADE")
        self.assertEqual(before, snapshot())
        self.put("docs/spec.md", "# Fees\n")
        self.check(1, contains=("TIER_STRUCTURE",))
        self.put("AGENTS.md", header("software,learning", "full"))
        self.check(1, contains=("docs/adr", "docs/README.md", ".env.example", "CHANGELOG.md"))

    def test_learning_reuses_course_and_keeps_document_checks(self):
        self.put("AGENTS.md", header("learning,knowledge,software", "standard") +
                 "[Course](<course notes.md#lesson>)\n")
        self.put("course notes.md", "# Lesson\n")
        self.check(0, contains=("[PASS]",))
        self.assess("shared", "standard", "standard", "KEEP")
        self.put("course notes.md", f"# Lesson\n[Review]({CANARY})\n")
        self.check(1, contains=("BROKEN_LINK",))

    def test_case_archive_has_no_software_prerequisites(self):
        self.put("AGENTS.md", header("case,archive", "full") + "[Index](public/index.txt)\n")
        self.put("public/index.txt", "Synthetic records\n")
        self.check(0, contains=("[PASS]",))
        self.assess("low", "full", "lite", "KEEP")
        self.assess("sensitive,complex-access,critical-recovery", "full", "full", "KEEP")

    def test_source_must_be_a_distinct_local_file_in_prose(self):
        self.put("data/list.txt", "Synthetic\n")
        prefix = header("archive")
        self.put("AGENTS.md", prefix + "[self](./AGENTS.md) [dir](data/) [web](https://example.org)\n"
                 "<!-- [masked](data/list.txt) -->\n~~~\n[example](data/list.txt)\n~~~\n")
        self.check(1, contains=("WORKSPACE_SOURCE",))
        (self.base / "external.txt").write_text(CANARY, encoding="utf-8")
        self.put("AGENTS.md", prefix + "[escape](%2e%2e/external.txt)\n")
        self.check(1, contains=("BROKEN_LINK", "WORKSPACE_SOURCE"))

    def test_source_cannot_be_empty_or_only_an_example(self):
        self.put("catalog.csv", "")
        self.put("AGENTS.md", header("archive") + "[Inventory](catalog.csv)\n")
        self.check(1, contains=("WORKSPACE_SOURCE",))
        self.put("catalog.csv", "key,version\nA,1\n")
        self.put("AGENTS.md", header("archive") +
                 "    [Indented](catalog.csv)\n" +
                 "`[Example](catalog.csv)`\n")
        self.check(1, contains=("WORKSPACE_SOURCE",))
        self.put("AGENTS.md", header("archive") + "- [Inventory](catalog.csv)\n")
        self.check(0, contains=("[PASS]",))

    def test_workspace_needs_a_usable_link(self):
        self.put("guide.md", "# Rules\n")
        for link in ("[x](guide.md", "[x](<guide.md", "[x](guide.md junk)", "[x](<guide.md>junk)",
                     "[x](guide.md#part(a)", "[missing]: guide.md", "[x](guide.md `example`)"):
            with self.subTest(link=link):
                self.put("AGENTS.md", header("case") + link)
                self.check(1, contains=("WORKSPACE_SOURCE",))
        for link in ("[x](guide.md) in prose.", "[x](<guide.md> 'Guide') · more", "[x](guide.md#part(a))",
                     "[x][Ref]\n\n[ref]: guide.md", "[x][]\n\n[x]: <guide.md>", "[x]\n\n[x]: guide.md"):
            self.put("AGENTS.md", header("archive") + link)
            self.check(0, contains=("[PASS]",))
        self.put("guide.md", "\ufeff \t\n")
        self.check(1, contains=("WORKSPACE_SOURCE",))
        self.put("01.md", "  \n")
        self.put("AGENTS.md", header("archive") + "[a](01.md) [b](guide.md)")
        self.check(1, contains=("WORKSPACE_SOURCE",))
        self.put("AGENTS.md", header("archive") + "[a](other.md) [b](guide.md)")
        self.put("other.md", "# Public")
        self.check(0, contains=("[PASS]",))

    def test_invisible_characters_alone_cannot_supply_a_source_or_state(self):
        self.put("AGENTS.md", header("knowledge") + "[Data](data.md)\n")
        for invisible in ("\ufeff\ufeff\n", "\u0085", "\u00ad", " \u200b\u2060\t\x1f"):
            with self.subTest(invisible=repr(invisible)):
                self.put("data.md", invisible)
                self.put("STATE.md", invisible)
                self.check(1, contains=("WORKSPACE_SOURCE", "EMPTY_FILE STATE.md"))
        self.put("data.md", "\u200bTie\u0302\u0301ng Vie\u0323\u0302t\n")
        self.put("STATE.md", "0\n")
        self.check(0)

    def test_angle_links_and_references(self):
        self.put("data(x).md", "OK")
        for link in (r"[A](<data\(x\).md>)", r"[A](data\(x\).md)",
                     "[A][ref]\n" + r"[ref]: <data\(x\).md>", "[A](<data%28x%29.md>)"):
            with self.subTest(link=link):
                self.put("AGENTS.md", header("knowledge") + link)
                self.check(0)
        for malformed in ("[A](<data(x).md)", "[ref]: <data(x).md", "[A](<<data(x).md>)"):
            with self.subTest(malformed=malformed):
                self.put("notes.md", malformed)
                self.check(1, contains=("BROKEN_LINK notes.md:1",))
        self.put("notes.md", "[A](<#part>) [web](<https://example.org/>)\n~~~\n[A](<bad.md)\n~~~\n")
        self.check(0)

    def test_indented_status_does_not_open_or_duplicate_an_rfc(self):
        self.put("AGENTS.md", header("knowledge") + "[Data](data.md)\n")
        self.put("data.md", "OK")
        topics = (("docs/rfc/a.md", "# Topic\n", 2), ("docs/spec.md", "## RFC\n### Topic\n", 3))
        for name, heading, number in topics:
            for prefix in ("    ", "\t", "  \t"):
                with self.subTest(name=name, prefix=prefix):
                    example = "\n" + prefix + "Status: EXPLORING\n"
                    self.put(name, heading + example)
                    self.check(1, "--open-rfcs", contains=("RFC_STATUS",))
                    self.check(1, contains=("RFC_STATUS",))
                    self.put(name, heading + "Status: READY_TO_BUILD\n" + example)
                    self.check(0, "--open-rfcs", line=f"{name}:{number} READY_TO_BUILD")
                    self.check(0)
            self.put(name, heading + "Status: REJECTED\n")

    def test_html_examples_cannot_supply_a_status_or_workspace_source(self):
        self.put("data.md", "Ready")
        for open_tag, close_tag in (("<PRE class='sample'>", "</pre>"), ("  <code>", "</CODE>")):
            with self.subTest(tag=open_tag):
                body = f"{open_tag}\nStatus: EXPLORING\n[Example](data.md)\n{close_tag}\n"
                self.put("AGENTS.md", header("knowledge") + body)
                self.put("docs/rfc/a.md", body)
                self.check(1, contains=("RFC_STATUS", "WORKSPACE_SOURCE"))
                self.check(1, "--open-rfcs", contains=("RFC_STATUS",))
                self.put("AGENTS.md", header("knowledge") + body + "[Actual](data.md)\n")
                self.put("docs/rfc/a.md", body + "Status: READY_TO_BUILD\n")
                self.check(0, "--open-rfcs", line="docs/rfc/a.md:5 READY_TO_BUILD")
                self.check(0)

    def test_workspace_prompts_are_not_content(self):
        self.put("guide.md", "# Rules\n")
        base = header("knowledge") + "[Guide](guide.md)\n"
        self.put("AGENTS.md", base + "# <Tên workspace>\n")
        self.check(1, contains=("TEMPLATE_FIELD AGENTS.md:3",))
        self.put("AGENTS.md", base + "`<Tên workspace>` <b>List<T></b>\n<!-- <Tên dự án> -->\n"
                 "~~~\n<Tên workspace>\n~~~\n    <Tên workspace>\n")
        self.check(0, contains=("[PASS]",))

    def test_linked_directory_is_not_a_workspace_source(self):
        outside = self.base / "outside"
        outside.mkdir()
        (outside / "ref.txt").write_text(CANARY, encoding="utf-8")
        link = self.root / "linked"
        if os.name == "nt":
            subprocess.run(["node", "-e",
                            "require('node:fs').symlinkSync(process.argv[1],process.argv[2],'junction')",
                            str(outside), str(link)], check=True)
            self.addCleanup(link.rmdir)
        else:
            link.symlink_to(outside, target_is_directory=True)
            self.addCleanup(link.unlink)
        self.put("AGENTS.md", header("knowledge") + "[Reference](linked/ref.txt)\n")
        self.check(1, contains=("WORKSPACE_SOURCE", "BROKEN_LINK"))

    def test_profiles_reject_duplicates_bad_delimiters_and_unknown_values(self):
        for value in ("learning,learning", "case, archive", CANARY):
            with self.subTest(profiles=value):
                self.put("AGENTS.md", header(value))
                self.check(1, contains=("SPEC_HEADER",))
        self.check(1, "--assess", "low", contains=("SPEC_HEADER",))

    def test_assessment_is_separate_from_content_and_requires_evidence(self):
        self.check(1, "--assess", "low")
        self.put("AGENTS.md", "<!-- ai-portable-spec: v2 | tier: standard -->\n")
        self.put("docs/rfc/invalid.md", b"\xff")
        self.assess("volume", "standard", "unknown", "REVIEW")
        self.assess("unknown,low", "standard", "lite", "REVIEW")
        self.assess("sensitive", "standard", "full", "UPGRADE")
        self.assess("complex-access", "standard", "full", "UPGRADE")
        self.assess("critical-recovery", "standard", "full", "UPGRADE")

    def test_assessment_only_reads_marker_and_never_downgrades(self):
        self.put("AGENTS.md", b"\xef\xbb\xbf" + header("software", "full").encode() + b"\xff")
        self.assess("shared", "full", "standard", "KEEP")
        self.check(1, contains=("IO_ERROR",))
        self.put("AGENTS.md", header("software"))
        for signal in ("production", "critical-integration"):
            self.assess(signal, "lite", "full", "UPGRADE")

    def test_migration_keeps_old_rules_until_marker_change(self):
        self.put("AGENTS.md", "<!-- ai-portable-spec: v2.1 | tier: standard -->\n")
        self.put("STATE.md", "Review pending")
        self.put("docs/README.md", "[Original](../rules.md)")
        self.put("rules.md", "Original")
        self.put("CHANGELOG.md", "Existing changes")
        self.put("docs/rfc/_template.md", "# Template")
        self.put("docs/rfc/request.md", "Status: EXPLORING")
        self.check(1, contains=("MISSING_FILE .env.example",))
        self.put(".env.example", "# None")
        self.check(0, contains=("[PASS]",))
        self.put("AGENTS.md", header("software", "standard"))
        self.check(0, contains=("[PASS]",))
        self.check(0, "--open-rfcs", line="docs/rfc/request.md:1 EXPLORING")
        self.put("AGENTS.md", header("software", "full"))
        self.check(1, contains=("TIER_STRUCTURE",))
        self.put("docs/adr/01.md", "# Keep offline mode to avoid disclosing inputs")
        self.check(0, contains=("[PASS]",))

    def test_bad_assessment_args_do_not_echo_values(self):
        for args in [(), (CANARY,), ("low,low",), ("low, shared",), ("low,",),
                     ("low", "--open-rfcs"), ("low", "--assess", "shared")]:
            self.check(2, "--assess", *args, contains=("USAGE",))
