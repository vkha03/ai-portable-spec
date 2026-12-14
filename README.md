# ai-portable-spec · 2.1.0

Skill `ai-portable-repo` giúp chuyển giao dự án giữa các phiên AI và chuẩn bị tài liệu phục hồi. Kết quả phụ thuộc tài liệu có sẵn, quyền truy cập và cách từng công cụ nạp hướng dẫn. Kho dự án giữ các quy tắc hằng ngày sau khi chuẩn hóa. Bản skill cài trên máy và chuẩn của từng dự án có vòng đời riêng.

## Dùng trong Codex

| Muốn làm gì | Yêu cầu mẫu |
| --- | --- |
| Kiểm toán | `$ai-portable-repo Audit repo này, chỉ đọc. Nêu điểm thiếu và bằng chứng.` |
| Xem trước | `$ai-portable-repo Plan nâng repo lên v2.1, chưa thay đổi tệp.` |
| Thực hiện | `$ai-portable-repo Apply v2.1 cho repo này. Bảo toàn công việc đang có và chạy kiểm chứng cục bộ.` |

Chọn Apply khi muốn sửa kho. [SKILL.md](SKILL.md) hướng dẫn các thao tác và điểm dừng. [Blueprint](references/rebuild-blueprint.md) mô tả tier, cấu trúc, nâng cấp và các miền cần kiểm tra. [Hướng dẫn phục hồi](references/blind-rebuild-audit.md) phân biệt tài liệu, kiểm tra thực thi, thử dựng độc lập và thử phục hồi dữ liệu. Xem [lịch sử phiên bản](CHANGELOG.md).

## Cài và nâng cấp

Cài một bản duy nhất vào thư mục kỹ năng mà agent nhận diện, với tên thư mục `ai-portable-repo`. Với Codex có thể đặt bản sao của kho này dưới `~/.agents/skills/ai-portable-repo`. Nếu đã có bản cũ, kiểm tra thay đổi cục bộ, sao lưu và hợp nhất từ bản đã kiểm chứng. Giữ nguyên cấu hình và các tệp riêng. Tránh cài trùng ở `~/.codex/skills`.

Khi cài từ GitHub, kiểm tra phiên bản đã công bố trước khi chạy. Lệnh sau lấy nhánh mặc định vào thư mục chưa tồn tại.

```sh
git clone https://github.com/vkha03/ai-portable-spec.git ~/.agents/skills/ai-portable-repo
```

Với PowerShell dùng `git clone https://github.com/vkha03/ai-portable-spec.git "$env:USERPROFILE\.agents\skills\ai-portable-repo"`. Kiểm tra `metadata.version` trong SKILL.md và thử gọi skill ở lượt kế tiếp. Nếu ứng dụng giữ danh sách cũ, mở phiên mới. Cài skill không tự sửa các dự án đã chuẩn hóa. Muốn áp dụng thay đổi cho dự án cũ, chạy Audit rồi Apply trên chính dự án đó.

## Check-docs

Hai checker chạy độc lập. Chỉ cần một trong hai runtime cho dự án đích. Ví dụ sau chạy từ thư mục của skill, thay `PATH` bằng root của **dự án cần kiểm tra**.

```sh
node scripts/check-docs.mjs --root PATH
python scripts/check-docs.py --root PATH
node scripts/check-docs.mjs --root PATH --open-rfcs
python scripts/check-docs.py --root PATH --open-rfcs
```

- Node 20+ hoặc Python 3.10+, chỉ dùng thư viện có sẵn. Không có `--root` thì dùng thư mục làm việc. `--open-rfcs` chỉ in vị trí và trạng thái EXPLORING hoặc READY_TO_BUILD. Lỗi trạng thái vẫn trả mã khác 0. Không dùng chế độ liệt kê thay kiểm tra đầy đủ.
- Mã thoát 0 khi đạt hoặc chỉ có cảnh báo, 1 cho vi phạm hoặc lỗi đọc, 2 cho đối số sai. Đầu ra nêu mã quy tắc và vị trí an toàn. Không đưa đích liên kết, dòng dữ liệu hay giá trị trạng thái sai vào lỗi.
- Dòng đầu AGENTS.md dùng `<!-- ai-portable-spec: v2.1 | tier: lite -->`, thay tier theo dự án. V2 được kiểm tra tương thích với cảnh báo LEGACY_V2. V1 hoặc marker sai cần rà soát trước khi nâng cấp.
- Kiểm tra tệp bắt buộc không rỗng và giới hạn dòng. Lite cần `docs/spec.md` và mục `## RFC`. Standard/Full cần `docs/README.md`, `docs/rfc/_template.md`, `CHANGELOG.md`, `.env.example`. Full cần thêm ADR trong `docs/adr/`. Cấu trúc là điều kiện tối thiểu. Đánh giá độ đầy đủ, quyền truy cập và nghiệp vụ cần đối chiếu riêng.
- Quét các tệp Markdown đang dùng, gồm .agents, plugin và gói con, cùng các tệp .env.example để phát hiện một số mẫu bí mật. Bỏ qua liên kết tượng trưng, thư mục build, thư viện, Git và docs/archive. Rà lại phạm vi trước khi tích hợp. Không dựa vào bộ mẫu này để xác nhận sạch mọi bí mật hay dữ liệu cá nhân.
- Kiểm tra đường dẫn Markdown nội tuyến, ảnh và định nghĩa tham chiếu cục bộ. Không kiểm tra website, tiêu đề đích hay mọi biến thể CommonMark. Ví dụ trong khối mã bị bỏ qua khi kiểm link và trạng thái, vẫn được quét mẫu bí mật.
- Khai báo duy nhất một dòng Status trong năm dòng đầu của RFC hoặc chủ đề Lite, theo mẫu. Cảnh báo riêng cho IMPLEMENTED còn mở trong kho, SUPERSEDED thiếu liên kết thay thế và READY_TO_BUILD còn nhãn chờ xác nhận.

## Rà soát khi mã thay đổi

Tiện ích tùy chọn [review-changes.py](scripts/review-changes.py) cần Git và Python 3.10+. Chạy từ skill, không cần cài vào dự án.

```sh
python scripts/review-changes.py --root PATH
python scripts/review-changes.py --root PATH --base HEAD --scope src/orders=docs/orders.md --scope src/auth=docs/security.md
```

Mặc định so với commit cuối của STATE.md, nếu chưa có thì dùng HEAD. Tính cả thay đổi trong index, working tree và tệp mới chưa bị Git bỏ qua. Dùng `--base` khi biết mốc tốt hơn. `--scope` ánh xạ tệp hoặc thư mục tới một tài liệu As-Built. Mỗi ánh xạ được đánh số từ 1 theo thứ tự nhập. DOC_REVIEW đề nghị rà soát, DOC_MISSING báo thiếu tệp đích, DOC_TOUCHED nhắc xác minh dù cả hai bên đã đổi. Chỉ in số lượng và thứ tự ánh xạ. Đây là cảnh báo theo đường dẫn, có thể thừa hoặc thiếu. Mã 2 báo không thể kiểm tra. Cần kiểm thử thực thi để phát hiện thay đổi hành vi.

## Kiểm thử chính skill

Tại root của bản phân phối, chạy `python tests/run.py` với Git, Python 3.10+ và Node 20+. Bộ kiểm thử dựng kho tạm, kiểm cả hai runtime, mẫu tài liệu, cảnh báo Git và quy tắc an toàn. [CI](.github/workflows/verify.yml) chạy cùng lệnh. Kho skill không phải một dự án đã áp dụng mẫu nên không dùng `check-docs` với root mặc định ở đây.
