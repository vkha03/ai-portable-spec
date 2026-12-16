# ai-portable-spec · 3.1.0

**AI-Portable Workspace** giúp bàn giao công việc giữa người và AI. Giữ tên gọi `ai-portable-repo` để tiếp tục dùng lệnh cũ.
Apply tổ chức tài liệu hiện có thành một bộ tài liệu chính cho người và AI. Giữ nguồn gốc và đường tra cứu cũ. Workspace đích có thể có hoặc không có Git.
Apply là quy trình agent thực hiện theo [SKILL.md](SKILL.md). Các lệnh kiểm tra chỉ đọc.

## Dùng trong Codex

| Muốn làm gì | Yêu cầu mẫu |
| --- | --- |
| Kiểm toán | `$ai-portable-repo Audit kho này. Chỉ đọc, báo điểm thiếu và căn cứ.` |
| Xem trước | `$ai-portable-repo Plan nâng workspace v2.1 hoặc v3.0 lên quy trình 3.1. Giữ mọi thay đổi cục bộ.` |
| Thực hiện | `$ai-portable-repo Apply v3.1 cho workspace này. Tận dụng nguồn gốc và thử bàn giao.` |
| Hồ sơ chỉ đọc | `$ai-portable-repo Audit phần danh mục được cấp. Không mở hồ sơ riêng hay ghi vào kho.` |

Chọn **một** profile chính theo việc cần tiếp tục. Các profile sau bổ sung quy tắc theo phạm vi. Ví dụ cho một khóa học có thư viện tra cứu dùng chung.

```markdown
<!-- ai-portable-spec: v3.0 | tier: standard | profiles: learning,knowledge -->
```

| Công việc | Nguồn ưu tiên |
| --- | --- |
| `software` | Mã, đặc tả, test và quy trình vận hành. |
| `learning` | Học liệu và bằng chứng tiến độ theo từng người. |
| `knowledge` | Văn bản được duyệt, hiệu lực và vị trí trích dẫn. |
| `archive` | Danh mục, bản gốc và mốc đối soát tin cậy. |
| `case` | Nguồn, sự kiện, mâu thuẫn và phần chưa xác minh. |

[Blueprint](references/rebuild-blueprint.md) chỉ cách chọn mức, tích hợp nguồn và nâng cấp. [Hướng dẫn kiểm chứng](references/blind-rebuild-audit.md) phân biệt thử bàn giao với phục hồi dữ liệu. Xem [lịch sử](CHANGELOG.md).

## Tiếp tục công việc sau Apply

Từ bản 3.1, mặc định AI được tìm và đọc toàn workspace được giao. Giới hạn của người dùng, quy định còn hiệu lực và quyền hệ thống vẫn áp dụng. Ví dụ, bộ kiểm hồ sơ chỉ xét sáu tệp vẫn có thể đạt khi thiếu quy định của trường. Nếu không có lệnh hạn chế đọc, AI tự tra cả thông báo của trường ngoài sáu tệp đó. Quyền đọc, xuất, sửa và gửi được xét riêng.

- **Khi Apply**, đối soát cả nguồn ít dùng, bản đã thay thế và việc dở. Chỉ sửa hoặc hợp nhất khi có thể lấy lại đúng bản ngay trước thay đổi. Giữ bản ký, vùng chỉ đọc và nội dung đang sửa. Chạy lại với cùng đầu vào không ghi lại tệp.
- **Khi làm việc**, AI dùng cả chat liên quan nếu còn và kiểm tra nguồn có hiệu lực, kể cả tệp mới chưa được liên kết. Khi có quyền, AI lưu quyết định, lý do, tiến độ và việc tiếp theo tại nguồn chuyên môn. Không cần gọi lại skill cho mỗi việc. Không có tiến trình tự lưu khi phiên đã mất.
- **Khi đổi AI**, bắt đầu từ điểm vào quen thuộc. Nếu client không tự nạp hướng dẫn, chỉ cho nó mở AGENTS và nguồn liên quan. Thử tiếp tục một việc thật trong phạm vi an toàn. Kết quả chỉ có giá trị cho việc, quyền và phiên bản đã thử.
- **Khi mất dữ liệu**, đối chiếu với mốc đích độc lập. Phân biệt dựng lại hành vi, lấy lại tài sản gốc và mở được dữ liệu bằng bản dựng. Cần bản sao và đường lấy lại quyền còn dùng được sau sự cố.

## Đối chiếu dòng quan trọng

Công cụ tùy chọn [review-facts.py](scripts/review-facts.py) dùng Python 3.10+ và thư viện chuẩn. Khi đã có hai tệp văn bản UTF-8 được phép đọc toàn bộ, chọn **số dòng vật lý của bản tham chiếu** đã kiểm. Giữ bản tham chiếu độc lập với bản sửa. Có thể đối chiếu thủ công nếu không có Python.

```powershell
python -I -B scripts/review-facts.py --reference approved.md --current working.md --line 8 --line 11
```

- **0 · MATCH** khi mỗi dòng chọn có đúng một bản khớp. Có thể đổi vị trí và khoảng trắng. Bảng đơn giản dạng `| mã | nội dung |` dùng ô đầu tiên làm khóa duy nhất trong tệp, so cả hàng. Tránh bảng có ký tự phân cột trong nội dung.
- **1 · REVIEW** nếu thiếu, đổi, trùng dòng hoặc trùng mã. Mở lại đúng nguồn và xét cả thay đổi hợp lệ. Công cụ chỉ in số dòng tham chiếu cần rà.
- **2 · BLOCKED** nếu đầu vào không dùng được hoặc bản tham chiếu không rõ. Chỉ định mỗi đường dẫn đúng một lần. Chọn hai tệp cục bộ ổn định, khác nhau và không qua liên kết, kể cả ở thư mục cha. Dùng đối chiếu riêng nếu không được xuất số dòng hoặc không được đọc cả hai tệp.

Dùng số dòng dương viết bằng chữ số ASCII. Công cụ bỏ dòng trắng, đoạn trích dẫn kể cả dòng nối, mã thụt lề, khối mã có hàng rào, chú thích HTML đơn giản và khối `pre` hoặc `code` mở ở đầu dòng. Chừa dòng trắng giữa trích dẫn và dữ kiện thực. Kiểm tra thủ công khi có thẻ giữa dòng hoặc cú pháp lồng nhau. Nó so văn bản theo dòng, không đọc hiểu Markdown hay xác minh quyết định. Một ngoại lệ mới, một ghi chú mâu thuẫn hoặc phiên bản cũ vẫn có thể chứa nguyên câu đã chọn. Cần [kiểm nghiệp vụ](references/blind-rebuild-audit.md#đối-chiếu-dữ-kiện) riêng trước khi kết luận.

## Cài và nâng cấp

Phiên bản skill 3.1.0 giữ **marker workspace `v3.0`**. Marker cho biết định dạng tài liệu. Để cập nhật workspace đã dùng v3.0, so hướng dẫn với quy trình mới và kiểm thử công việc cần tiếp nối ngay cả khi marker đã đúng. Không thay marker bằng `v3.1`.

Cài một bản duy nhất vào thư mục kỹ năng mà agent nhận diện, với tên thư mục `ai-portable-repo`. Với Codex có thể đặt bản sao của kho này dưới `~/.agents/skills/ai-portable-repo`. Nếu đã có bản cũ, kiểm tra thay đổi cục bộ, sao lưu và hợp nhất từ bản đã kiểm chứng. Giữ nguyên cấu hình và các tệp riêng. Tránh cài trùng ở `~/.codex/skills`.

Chọn bản đã công bố trên [trang phát hành](https://github.com/vkha03/ai-portable-spec/releases). Tải tệp ZIP của skill cùng `SHA256SUMS`. Đối chiếu SHA-256 rồi giải nén thư mục `ai-portable-repo` vào thư mục skill còn trống. Chỉ cài khi phiên bản cần dùng đã có trên trang phát hành.

Nếu cài bằng Git, đặt biến `TAG` thành tên tag đã xác minh trên trang phát hành. Trên shell POSIX dùng `git clone --branch "$TAG" https://github.com/vkha03/ai-portable-spec.git ~/.agents/skills/ai-portable-repo`. Trên PowerShell, sau khi đặt biến `$Tag`, dùng `git clone --branch "$Tag" https://github.com/vkha03/ai-portable-spec.git "$env:USERPROFILE\.agents\skills\ai-portable-repo"`. Kiểm tra `metadata.version` trong SKILL.md và thử gọi skill ở lượt kế tiếp. Nếu ứng dụng giữ danh sách cũ, mở phiên mới. Cài skill không tự sửa workspace cũ. Để nâng cấp, dùng Audit rồi Apply tại từng workspace.

## Check-docs

Chỉ chạy trên cây được phép duyệt và xuất chẩn đoán, kể cả tên tệp. Với nguồn chung có lẫn tham chiếu riêng, dùng bản đã duyệt hoặc lọc theo trường được phép trước khi đưa vào công cụ. Chế độ đầy đủ và liệt kê đều đi qua cây thư mục. Nếu bị hạn chế, kiểm gói bàn giao được phép hoặc đối chiếu thủ công. Hai checker chạy độc lập. Chỉ cần một trong hai runtime cho dự án đích. Ví dụ sau chạy từ thư mục của skill, thay `PATH` bằng root của **workspace cần kiểm tra**.

```sh
node scripts/check-docs.mjs --root PATH
python scripts/check-docs.py --root PATH
node scripts/check-docs.mjs --root PATH --open-rfcs
python scripts/check-docs.py --root PATH --open-rfcs
```

- Node 20+ hoặc Python 3.10+, chỉ dùng thư viện có sẵn. Không có `--root` thì dùng thư mục làm việc. `--open-rfcs` chỉ in vị trí và trạng thái EXPLORING hoặc READY_TO_BUILD. Lỗi trạng thái vẫn trả mã khác 0. Không dùng chế độ liệt kê thay kiểm tra đầy đủ.
- Mã thoát 0 khi đạt hoặc chỉ có cảnh báo, 1 cho vi phạm hoặc lỗi đọc, 2 cho đối số sai. Đầu ra nêu mã quy tắc và vị trí an toàn. Không đưa đích liên kết, dòng dữ liệu hay giá trị trạng thái sai vào lỗi.
- V3.0 yêu cầu dòng đầu AGENTS.md đúng mẫu trên. Dùng `lite`, `standard` hoặc `full`. Danh sách profile có thứ tự, không trùng, không khoảng trắng. Phiên bản v2.1 giữ marker cũ như `<!-- ai-portable-spec: v2.1 | tier: lite -->`. V2 cảnh báo LEGACY_V2, v1 và định dạng chưa biết cần rà thủ công.
- V2.1 và v3.0 có profile chính `software` yêu cầu STATE.md. Lite cần `docs/spec.md` với mục `## RFC`. Standard và Full cần `docs/README.md`, `docs/rfc/_template.md`, `CHANGELOG.md`, `.env.example`. Full cần thêm ADR trong `docs/adr/`.
- Với profile chính khác, AGENTS.md cần liên kết Markdown cục bộ tới tệp nguồn hoặc danh mục có dung lượng lớn hơn 0 byte, khác chính nó. Đặt link ở dòng riêng hoặc trong danh sách, tránh dòng thụt như khối mã. Không ép tạo bộ tệp phần mềm. Tuân thủ quy tắc chung về link, giới hạn dòng, bí mật và các đường dẫn RFC nếu có. Dùng liên kết đầy đủ trên một dòng, chẳng hạn `[Mục lục](docs/README.md)`. Định nghĩa tham chiếu phải được sử dụng. Tệp Markdown trong phạm vi quét chỉ chứa khoảng trắng, ký tự điều khiển hoặc định dạng không đủ làm nguồn. Vẫn cần kiểm tra nội dung và hiệu lực.
- Ở v3.0, `TEMPLATE_FIELD` báo ô gợi ý của mẫu còn nguyên trong tài liệu bàn giao. Điền dữ kiện đã kiểm chứng, nêu điều chưa rõ hoặc bỏ phần không áp dụng. Xem [phạm vi và ngoại lệ](docs/as-built.md#kiểm-tài-liệu).
- Quét các tệp Markdown đang dùng, gồm .agents, plugin và gói con, cùng các tệp .env.example để phát hiện một số mẫu bí mật. Bỏ qua liên kết tượng trưng, thư mục build, thư viện, Git và docs/archive. Rà lại phạm vi trước khi tích hợp. Không dựa vào bộ mẫu này để xác nhận sạch mọi bí mật hay dữ liệu cá nhân.
- Kiểm tra đường dẫn Markdown nội tuyến, ảnh và định nghĩa tham chiếu cục bộ. Không kiểm tra website, tiêu đề đích hay mọi biến thể CommonMark. Kiểm link và trạng thái bỏ qua khối mã có hàng rào và khối HTML `pre` hoặc `code` đơn giản. Mọi dòng vẫn được quét mẫu bí mật.
- Khai báo duy nhất một dòng Status trong năm dòng đầu của RFC hoặc chủ đề Lite, theo mẫu. Dòng thụt như mã không được tính là khai báo. Cảnh báo riêng cho IMPLEMENTED còn trong thư mục RFC đang theo dõi, SUPERSEDED thiếu liên kết thay thế và READY_TO_BUILD còn nhãn chờ xác nhận.

## Đánh giá lại mức yêu cầu

Dùng `--assess` độc lập khi đã xác định các điều kiện thực tế. Chế độ này chỉ cần marker của AGENTS gốc, không quét nội dung workspace, không dùng cùng `--open-rfcs`. Một đối số gồm các tín hiệu viết thường cách nhau bằng dấu phẩy, không có khoảng trắng hoặc lặp.

| Tín hiệu | Điều kiện và mức tối thiểu |
| --- | --- |
| `low` | Một luồng đơn giản, ít rủi ro, đã kiểm tra phạm vi. Lite. |
| `multi-flow`, `shared` | Nhiều luồng hoặc nhiều bên phối hợp. Standard. |
| `sensitive`, `money`, `complex-access`, `critical-recovery`, `production`, `critical-integration` | Dữ liệu nhạy cảm, tiền thật, quyền phức tạp, phục hồi trọng yếu, dữ liệu production hoặc tích hợp rủi ro cao. Full. |
| `volume` | Tăng số tệp. Xem lại cách tìm nguồn, không tự nâng tier. |
| `unknown` | Còn điều kiện chưa xác định. |

```sh
python scripts/check-docs.py --root PATH --assess multi-flow,money
node scripts/check-docs.mjs --root PATH --assess unknown
```

Ví dụ trên kho Lite, lệnh đầu trả mã 1 và dòng sau.

```text
[ASSESS] declared=lite required=full action=UPGRADE verified=no
```

Lấy mức cao nhất đã biết. Nếu cao hơn khai báo thì `UPGRADE` dù còn điều chưa rõ. Nếu còn `unknown` hoặc chỉ có `volume` thì `REVIEW`. Nếu chưa có mức nào thì `required=unknown`. Còn lại `KEEP`, kể cả khi mức khai báo cao hơn cần thiết. Không tự hạ cấp. `KEEP` trả 0, `REVIEW` và `UPGRADE` trả 1, lỗi đọc hoặc marker trả 1, đối số sai trả 2.

`verified=no` nhắc rằng CLI chỉ so điều kiện do người hoặc agent cung cấp. Không suy ra đã phân quyền đúng, đủ căn cứ hay phục hồi được. Không có tiến trình nền. Xem [cách xử lý](references/rebuild-blueprint.md#đánh-giá-lại) trước khi đổi tier.

## Rà soát khi mã thay đổi

Tiện ích tùy chọn [review-changes.py](scripts/review-changes.py) cần Git và Python 3.10+. Chạy từ skill, không cần cài vào dự án.

```sh
python scripts/review-changes.py --root PATH
python scripts/review-changes.py --root PATH --base HEAD --scope src/orders=docs/orders.md --scope src/auth=docs/security.md
```

Mặc định so với commit cuối của STATE.md, nếu chưa có thì dùng HEAD. Tính cả thay đổi trong index, working tree và tệp mới chưa bị Git bỏ qua. Dùng `--base` khi biết mốc tốt hơn. `--scope` ánh xạ tệp hoặc thư mục tới một tài liệu As-Built. Mỗi ánh xạ được đánh số từ 1 theo thứ tự nhập. DOC_REVIEW đề nghị rà soát, DOC_MISSING báo thiếu tệp đích, DOC_TOUCHED nhắc xác minh dù cả hai bên đã đổi. Chỉ in số lượng và thứ tự ánh xạ. Đây là cảnh báo theo đường dẫn, có thể thừa hoặc thiếu. Mã 2 báo không thể kiểm tra. Cần kiểm thử thực thi để phát hiện thay đổi hành vi.

## Kiểm thử chính skill

Tại thư mục gốc của bản phân phối, chạy `python tests/run.py` với Git, Python 3.10+ và Node 20+. Bộ kiểm thử dựng kho tạm để kiểm cả hai runtime, mẫu tài liệu, cảnh báo Git và quy tắc an toàn. Lệnh này cũng chạy hai checker trên tài liệu của chính kho skill và kiểm tra cầu nối CLAUDE. [CI](.github/workflows/verify.yml) chạy cùng lệnh.

Xem [cách kiểm chứng](references/blind-rebuild-audit.md), [kiểm định 3.0.0](docs/release-validation.md) và [kế hoạch ban đầu](docs/workspace-v3.md). Kho này dùng v3.0 mức Standard với profile chính software. Để tiếp tục phát triển skill, đọc [AGENTS.md](AGENTS.md), [STATE.md](STATE.md) và [bản đồ tài liệu](docs/README.md). Để chỉ kiểm tra tài liệu của kho này, chạy `python scripts/check-docs.py --root .` hoặc `node scripts/check-docs.mjs --root .` từ root. Khi áp dụng cho dự án khác, chỉ rõ thư mục dự án đó bằng `--root`.
