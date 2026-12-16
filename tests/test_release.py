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


# Synthetic downstream workspace. Keep the intentional examples in the RFC templates.
VALUES = {
    "<Tên dự án>": "Bưu kiện",
    "<mục tiêu, người dùng, stack và phiên bản>": "Tính phí cho nhân viên, Python 3.10",
    "<phạm vi, quyền, quy tắc bắt buộc, tệp sinh và vùng đóng băng>": "Chỉ xử lý dữ liệu giả tại máy",
    "<lệnh verify>": "python -B verify.py",
    "<tín hiệu cần rà, kiểm tra biên và cách phục hồi>": "Rà khi đổi phí, kiểm hai phía ngưỡng và bản sao",
    "<Ngày, giai đoạn và kết quả thực tế tại điểm dừng.>": "14/12/2026 · Đã soạn cách tính phí",
    "<Việc đang làm, thay đổi ngoài Git, giới hạn hoặc điểm chặn nếu có.>": "Đang rà bản sao",
    "<Lần đối chiếu thành công, phạm vi, mức đã khai báo và mức cần theo bằng chứng. Giữ mốc trước nếu chưa xong.>": "Chưa có mốc đã kiểm",
    "<Chưa chạy | PASS | FAIL | Bị chặn>": "Chưa chạy",
    "<thời điểm và phạm vi đã kiểm tra>": "chưa kiểm chứng phí",
    "<Phần chưa xác minh và nguyên nhân nếu có.>": "Chưa có bản dựng",
    "<Ngày, quyết định gần nhất và liên kết tới tài liệu gốc nếu có.>": "Chưa có quyết định mới",
    "<Việc ưu tiên và kết quả cần quan sát.>": "Đối chiếu phí tại ngưỡng",
    "<Mô tả hành vi đã kiểm chứng. Đánh dấu [CẦN XÁC NHẬN] cho chi tiết còn thiếu.>": "Đặc tả chờ dựng thử",
    "<Ai sử dụng, vấn đề cần giải quyết, luồng chính và giới hạn.>": "Nhân viên tính phí nội bộ",
    "<Đầu vào, đầu ra, quy tắc, giá trị mặc định, lỗi, tình huống biên và ví dụ giả lập.>": "Miễn từ 100, còn lại thu 5",
    "<Điểm vào, thành phần, thứ tự gọi, định dạng dữ liệu và hợp đồng cần giữ.>": "fee(total) nhận số nguyên",
    "<Quyền truy cập, giới hạn an toàn, cấu hình ngoài Git và chỗ quản lý bí mật nếu có.>": "Chỉ dùng cục bộ",
    "<Runtime, phiên bản, điều kiện cài đặt, lệnh cài và cách khôi phục tài sản cần thiết.>": "Python 3.10, lấy bản lưu",
    "<Cách cấu hình, chạy, kiểm chứng và xử lý lỗi thường gặp.>": "Chạy python -B verify.py",
    "<Kịch bản thành công, thất bại và kết quả quan sát được với dữ liệu giả.>": "99 thu 5, 100 miễn phí",
    "<Đặc tả nghiệp vụ>": "[Quy tắc](./fees.md)",
    "<Đặc tả giao diện nếu có>": "Không có giao diện",
    "<Quy tắc an toàn và nghiệm thu>": "[Kiểm tra](./fees.md)",
    "<Kiến trúc và ADR liên quan>": "[Thiết kế](./fees.md)",
    "<Đặc tả dữ liệu và giao tiếp>": "[Hợp đồng](./fees.md)",
    "<Hướng dẫn vận hành>": "[Cách chạy](./fees.md)",
    "<Tên workspace>": "Tủ sách",
    "<việc cần tiếp tục>": "Đối chiếu mục lục công khai",
    "<ai được đọc và ghi ở đâu, giới hạn cả tên tệp, bản gốc và ghi chú riêng>": "Chỉ đọc mục lục đã duyệt",
    "<điểm tra cứu hiện có>": "Mục lục",
    "<cách tìm phiên bản, vị trí trích và xử lý mâu thuẫn>": "Đối chiếu mã bản tại đầu mục lục",
    "<quy tắc và ngoại lệ theo từng miền, dấu hiệu cần đánh giá lại>": "Rà khi đổi quyền",
    "<mốc đối soát hoặc điểm tiếp tục, cách kiểm tra và kết quả mong đợi>": "Tìm bản 1, nếu thiếu báo quản lý",
}


def completed(text):
    text = text.split("## Baseline Known Debt")[0]
    for slot, value in VALUES.items():
        text = text.replace(slot, value)
    return text


class ReleaseTest(unittest.TestCase):
    def test_distribution(self):
        instructions = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = instructions.split("---\n")[1]
        self.assertIn("name: ai-portable-repo\n", frontmatter)
        version = re.search(r'^  version: "(\d+\.\d+\.\d+)"$', frontmatter, re.M)[1]
        self.assertEqual(version, "3.1.1")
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
            return completed((RESOURCES / name).read_text(encoding="utf-8"))

        lite = tier == "lite"
        body = template("AGENTS-lite.md.tmpl" if lite else "AGENTS.md.tmpl")
        put("AGENTS.md", body.replace("<standard|full>", tier))
        put("STATE.md", template("STATE.md.tmpl"))
        put("CLAUDE.md", template("CLAUDE.md.tmpl"))
        if lite:
            put("docs/spec.md", template("spec-lite.md.tmpl"))
        else:
            put("docs/fees.md", "# Phí\nHàm Python cục bộ, chỉ nhập số giả. Từ 100 miễn phí, còn lại thu 5.")
            put("docs/README.md", template("docs-readme.md.tmpl"))
            put("docs/rfc/_template.md", template("rfc-template.md"))
            put("CHANGELOG.md", "# Local fixture")
            put(".env.example", "# None")
            if tier == "full":
                put("docs/adr/0001-local.md", "# Keep fixtures local")

    def test_entry_points_preserve_scope_before_following_links(self):
        for name in ("CLAUDE.md.tmpl", "docs-readme.md.tmpl"):
            entry = (RESOURCES / name).read_text(encoding="utf-8")
            with self.subTest(name=name):
                self.assertLess(entry.index("AGENTS.md"), entry.index("xác định quyền"))
                self.assertLess(entry.index("phần được phép"), entry.index("STATE.md"))
        for name in ("AGENTS.md.tmpl", "AGENTS-lite.md.tmpl", "AGENTS-workspace.md.tmpl"):
            entry = (RESOURCES / name).read_text(encoding="utf-8")
            with self.subTest(name=name):
                self.assertIn("Khi Apply, thử ca sai trên bản giả được phép", entry)
                self.assertIn("Audit và Plan cấm ghi và chạy thử", entry)
                if name != "AGENTS-workspace.md.tmpl":
                    self.assertIn("RFC được cấp, không quét cây", entry)
                    self.assertIn("Sửa As-Built thiếu, sai", entry)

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

    def test_non_software_template_uses_existing_sources(self):
        template = (RESOURCES / "AGENTS-workspace.md.tmpl").read_text(encoding="utf-8")
        for tier, profiles in (("lite", "knowledge"), ("standard", "learning,knowledge"),
                               ("full", "case,archive")):
            with self.subTest(profiles=profiles), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                index = root / "Danh muc.md"
                index.write_bytes("# Mục lục bản 1\n".encode("utf-8"))
                entry = (completed(template).replace("<tier>", tier).replace("<profiles>", profiles)
                         .replace("<source>", "Danh%20muc.md"))
                (root / "AGENTS.md").write_text(entry, encoding="utf-8")
                before = {p.name: p.read_bytes() for p in root.iterdir()}
                for output in self.invoke(root):
                    self.assertIn("[PASS]", output)
                    self.assertNotIn("[WARN]", output)
                self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})

    def test_unfilled_v3_templates_and_examples(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.render(root, "standard")
            for file in ("STATE.md", "docs/README.md", "CLAUDE.md", "AGENTS.md"):
                with (root / file).open("a", encoding="utf-8") as stream:
                    stream.write("\n# <Tên dự án>\n")
            (root / "docs/rfc/live.md").write_bytes((RESOURCES / "rfc-template.md").read_bytes())
            for output in self.invoke(root, expected=1):
                for file in ("STATE.md", "docs/README.md", "CLAUDE.md", "AGENTS.md", "docs/rfc/live.md"):
                    self.assertIn("TEMPLATE_FIELD " + file + ":", output)
                self.assertNotIn("_template.md", output)
            for output in self.invoke(root, "--open-rfcs"):
                self.assertEqual(output.strip(), "docs/rfc/live.md:2 EXPLORING")

    def test_all_active_prompts_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.render(root, "lite")
            prompts = set()
            for source in RESOURCES.iterdir():
                if source.name.endswith((".md.tmpl", "rfc-template.md")):
                    prompts.update(re.findall(r"<[^!<>\n]+>", source.read_text(encoding="utf-8")))
            prompts -= {"<mốc>", "<chủ-đề>", "<STATUS>", "<standard|full>", "<tier>", "<profiles>", "<source>"}
            lines = ["- " + p for p in sorted(prompts)] + ["- `<lệnh verify>`"]
            (root / "STATE.md").write_text("\n".join(lines), encoding="utf-8")
            for output in self.invoke(root, expected=1):
                self.assertEqual(output.count("TEMPLATE_FIELD STATE.md:"), len(lines), output)
            for version in ("v2", "v2.1"):
                (root / "AGENTS.md").write_text(
                    f"<!-- ai-portable-spec: {version} | tier: lite -->\n", encoding="utf-8")
                for output in self.invoke(root):
                    self.assertNotIn("TEMPLATE_FIELD", output)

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
