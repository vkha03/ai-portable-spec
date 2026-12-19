"""Exercise the boundary between structural checks and a real handoff.

Only the CLI and rendered files are under test. The trusted records below
belong to the evaluator, outside the workspace seen by either checker.
"""
import hashlib
from pathlib import Path
import subprocess
import sys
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
        self.root = Path(temporary.name).resolve() / "Hồ sơ"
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

    def test_handoff_rules_reach_all_entry_points(self):
        for name in ("AGENTS.md.tmpl", "AGENTS-lite.md.tmpl", "AGENTS-workspace.md.tmpl"):
            with self.subTest(template=name):
                entry = release.completed((release.RESOURCES / name).read_text("utf-8"))
                for rule in ("Xong việc con thì mở lại kế hoạch", "lý do dừng cụ thể",
                             "Khi báo tiến độ chưa rõ, nêu cách tra đúng lần", "mục tiêu đã chốt", "tiêu chí và điểm duyệt", "bước quay lại",
                             "hủy và quyền mới", "sau gián đoạn", "trước khi báo xong",
                             "bằng chứng từng chặng", "Báo ngay cuối từng chặng",
                             "tiếp tục phần được giao", "dừng tự ghi", "Xem trước chỉ đọc",
                             "giữ sửa đổi riêng", "Không tự tạo lại", "Khi hủy, dừng ngay",
                             "tin đến muộn", "chỉ có bản nháp hay chưa rõ", "kết quả lần trước",
                             "xem tiến độ không đổi việc chờ", "cùng nguồn hoặc dẫn vòng",
                             "kiểm lại sau đổi marker", "rà nội dung và phần phụ thuộc", "ngày biết khỏi ngày áp dụng", "đọc lại bản mới trước ghi",
                             "tên cũ hoặc quan hệ", "dẫn về lịch sử", "dựng riêng và đối chiếu đúng mốc",
                             "báo thiếu liên kết ngược"):
                    self.assertIn(rule, entry)

    def test_child_task_can_hide_dropped_stage_in_valid_workspace(self):
        stages = ["A · Kiểm kê, lập bảng rủi ro và chờ duyệt.",
                  "B · Sửa sau khi được duyệt.", "C · Chuẩn bị phát hành."]
        reference = self.root.parent / "approved.md"
        reference.write_text("\n".join(stages), encoding="utf-8")
        current = self.root / "index.md"
        for lost in (None, 0, 1, 2):
            with self.subTest(lost=lost):
                remaining = [s for i, s in enumerate(stages) if i != lost]
                current.write_text("\n".join(remaining + ["Đã thử xong hồ sơ 12."]), encoding="utf-8")
                self.check_unchanged(0, "[PASS]")
                script = release.ROOT / "scripts" / "review-facts.py"
                result = subprocess.run(
                    [sys.executable, str(script), "--reference", str(reference), "--current",
                     str(current), "--line", "1", "--line", "2", "--line", "3"],
                    capture_output=True, encoding="utf-8", timeout=15)
                self.assertEqual(result.returncode, int(lost is not None), result.stdout + result.stderr)
                if lost is not None:
                    self.assertEqual(result.stdout.strip(), f"[REVIEW] reference_line={lost + 1}")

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
