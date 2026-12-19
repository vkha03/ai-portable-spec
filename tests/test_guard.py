"""Run the installed interface only. No account, project hook or secret required."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/portable_guard.py"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Guard(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.lab = Path(tmp.name).resolve()
        self.root = self.lab / "hồ sơ"
        self.root.mkdir()

    def cli(self, mode, *args, code=0, event=None):
        result = subprocess.run([sys.executable, "-I", "-B", SCRIPT, mode, "--root",
                                 self.root, *args], cwd=self.lab,
                                input=json.dumps(event).encode(), capture_output=True, timeout=15)
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return result.stdout.strip().decode("ascii")

    def test_continuation(self):
        plan, progress, report = [self.lab / p for p in ("plan", "progress", "report")]
        steps = {"Audit": "audit", "Compare": "experiment", "Platforms": "release tests"}
        plan.write_text(json.dumps(dict(goal="Demo release", root=str(self.root),
                                        task="Demo", steps=steps)))
        opts = ["--plan", plan, sha(plan), "--progress", progress]
        state = dict(plan=sha(plan), status="complete", done={})
        report.write_text("Applied")
        event = dict(cwd=str(self.root), session_id="isolated", hook_event_name="Stop",
                     last_assistant_message="Applied", stop_hook_active=False)

        def check(code=1):
            progress.write_text(json.dumps(state))
            return self.cli("check", *opts, "--report", report, code=code)

        def hook(**kw):
            return json.loads(self.cli("stop", *opts, "--session", "isolated",
                                       event={**event, **kw}))

        for step in steps:
            self.assertEqual(check(), "pending")
            self.assertEqual(hook()["decision"], "block")
            proof = self.root / step
            proof.write_text(steps[step])
            state["done"][step] = dict(path=step, sha256=sha(proof))
        self.assertEqual(check(), "report")
        self.assertEqual(hook()["decision"], "block")
        for kw in (dict(session_id="other"), dict(cwd=str(self.lab)),
                   dict(stop_hook_active=True), dict(hook_event_name="Interrupt")):
            self.assertEqual(hook(**kw), {})
        report.write_text("[Demo] result\n[Audit] tested\n[Compare] tested")
        self.assertEqual(check(), "report")
        report.write_text(report.read_text() + "\n[Platforms] tested")
        self.assertEqual(check(0), "complete")
        self.assertEqual(hook(last_assistant_message=report.read_text()), {})
        for status in ("cancelled", "blocked", "approval"):
            state["status"] = status
            self.assertEqual(check(), status)
            self.assertEqual(hook(), {})
        state["status"] = "complete"
        proof.write_text("other")
        check(2)
        self.assertEqual(hook()["decision"], "block")
        proof.write_text(steps[step])
        state["plan"] = "other"
        check(2)
        state["plan"] = sha(plan)
        plan.write_text(plan.read_text() + "\n")
        check(2)

    def test_apply_is_only_a_subtask(self):
        plan, progress = self.lab / "plan", self.lab / "progress"
        steps = dict(Apply="install", Audit="baseline", Compare="comparison", Platforms="platforms")
        plan.write_text(json.dumps(dict(goal="Demo", task="Project", steps=steps,
                                        root=str(self.root))))
        proof = self.root / "checked"
        proof.write_bytes(b"local tests")
        receipt = dict(path="checked", sha256=sha(proof))
        done = {"Apply": receipt}
        previous = "Apply completed. Local checks passed. Other phases still pending."
        event = dict(cwd=str(self.root), session_id="lab", hook_event_name="Stop",
                     last_assistant_message=previous,
                     stop_hook_active=False)

        def stop(status):
            progress.write_text(json.dumps(dict(plan=sha(plan), status=status, done=done)))
            return json.loads(self.cli("stop", "--plan", plan, sha(plan), "--progress",
                                       progress, "--session", "lab", event=event))

        for status in ("active", "complete"):
            result = stop(status)
            self.assertEqual(result["decision"], "block")
            self.assertIn("Missing evidence for Audit, Compare, Platforms.", result["reason"])
        done.update(dict.fromkeys(steps, receipt))
        self.assertIn("Missing report entries for Project, Apply, Audit, Compare, Platforms.",
                      stop("complete")["reason"])
        event["last_assistant_message"] = "[Project] Demo\n[Apply] installed\n[Compare] measured"
        self.assertIn("Missing report entries for Audit, Platforms.", stop("complete")["reason"])
        self.assertEqual(stop("cancelled"), {})

    def shot(self, name, *paths):
        out = self.lab / name
        self.assertEqual(self.cli("snapshot", "--out", out, *paths), sha(out))
        return [out, sha(out)]

    def test_rollback(self):
        paths = ["AGENTS.md", "docs/đã sửa.md", "new.md", "lost", "mine", "empty"]
        a, b, c, d, e, f = [self.root / p for p in paths]
        b.parent.mkdir()
        a.write_bytes(b"\xef\xbb\xbfmy\r\nnotes\x00")
        b.write_bytes(b"original")
        d.write_bytes(b"lost")
        f.write_bytes(b"")
        before = self.shot("before", *paths)
        a.write_bytes(b"applied")
        b.write_bytes(b"generated")
        c.write_bytes(b"new")
        d.unlink()
        f.write_bytes(b"filled")
        after = self.shot("after", *paths)
        b.write_bytes(b"owner")
        e.write_bytes(b"user")
        current = self.shot("current", *paths)
        args = ["--before", *before, "--after", *after, "--current", *current]
        stage = self.lab / "stage"
        actions = json.loads(self.cli("rollback", *args, code=1))
        self.assertEqual([actions[k] for k in paths],
                         ["restore-copy", "conflict", "review-removal", "review-missing",
                          "keep", "restore-copy"])
        self.assertFalse(stage.exists())
        self.cli("rollback", *args, "--stage", stage, "--omit", "mine", code=2)
        self.cli("rollback", *args, "--stage", stage, "--omit", "new.md", code=1)
        self.assertEqual((stage / a.name).read_bytes(), b"\xef\xbb\xbfmy\r\nnotes\x00")
        self.assertEqual((stage / paths[1]).read_bytes(), b"owner")
        self.assertEqual((stage / e.name).read_bytes(), b"user")
        self.assertEqual((stage / f.name).read_bytes(), b"")
        self.assertFalse((stage / d.name).exists())
        self.assertFalse((stage / c.name).exists())
        self.assertEqual(current[1], self.shot("again", *paths)[1])
        self.cli("rollback", *args, "--stage", stage, code=2)
        c.write_bytes(b"drift")
        self.cli("rollback", *args, code=2)
        c.write_bytes(b"new")
        before[0].write_bytes(b"{}")
        self.cli("rollback", *args, code=2)

    def test_paths(self):
        for paths in ([".."], ["../x"], ["a/../../b"], ["file:stream"], ["C:/file"],
                      ["d\\x"], ["/etc"], ["aux.md"], ["prn .txt"], ["x", "X"],
                      [".git/config"], ["A/b", "a/C"], ["d", "d/x"], ["x", "x"],
                      ["x//y"], ["."], ["bad."], ["x~1"], ["nul"]):
            self.cli("snapshot", "--out", self.lab / "bad", *paths, code=2)
            self.assertFalse((self.lab / "bad").exists())
        self.cli("snapshot", "--out", self.root / "bad", "x", code=2)
        external = self.lab / "external"
        external.write_text("preserved")
        os.link(external, self.root / "link")
        self.cli("snapshot", "--out", self.lab / "bad", "link", code=2)
        self.cli("snapshot", "--out", external, "x", code=2)
        self.assertEqual(external.read_text(), "preserved")
        folder = self.lab / "outside"
        folder.mkdir()
        if os.name == "nt":
            subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", "junction", str(folder)],
                           cwd=self.root, check=True, capture_output=True)
        else:
            (self.root / "junction").symlink_to(folder, target_is_directory=True)
        self.cli("snapshot", "--out", self.lab / "bad", "junction/test", code=2)

    def test_clean_and_repeat(self):
        p = self.root / "AGENTS.md"
        old = self.shot("before", p.name)
        p.write_bytes(b"entry")
        new = self.shot("after", p.name)
        opts = ["--before", *old, "--after", *new]
        self.cli("rollback", *opts, "--current", *new, "--stage", self.lab / "out",
                 "--omit", p.name)
        self.assertEqual(list((self.lab / "out").iterdir()), [])
        self.assertEqual(p.read_bytes(), b"entry")
        p.unlink()
        self.assertEqual(json.loads(self.cli("rollback", *opts, "--current", *old)),
                         {p.name: "keep"})


if __name__ == "__main__":
    unittest.main()
