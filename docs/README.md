# ai-portable-spec · Bản đồ tài liệu

Để tiếp tục phát triển skill, đọc [AGENTS](../AGENTS.md) trước để xác định quyền, rồi mở phần được phép của [STATE](../STATE.md).
Để dùng skill cho kho khác, bắt đầu từ [hướng dẫn sử dụng](../README.md) và [SKILL](../SKILL.md).

## As-Built

- [Quy trình ngừng sử dụng và phục hồi](../references/rollback.md)
- [Guard và cách kiểm chứng tiến độ](../references/guard.md)

| Việc cần làm | Nguồn cần mở |
| --- | --- |
| Phân biệt Audit, Plan, Apply và quyền ghi | [Quy trình của agent](../SKILL.md) |
| Chọn profile, mức bảo vệ và cách nâng cấp | [Blueprint](../references/rebuild-blueprint.md) và [bộ mẫu](../resources/) |
| Đổi hoặc kiểm tra hợp đồng CLI | [Check-docs](../README.md#check-docs), [đối chiếu dòng](../README.md#đối-chiếu-dòng-quan-trọng), [rà soát Git](../README.md#rà-soát-khi-mã-thay-đổi) và [hành vi biên](./as-built.md#hợp-đồng-và-biên-tin-cậy) |
| Kiểm tra mức cần thiết sau thay đổi | [Tín hiệu và kết quả CLI](../README.md#đánh-giá-lại-mức-yêu-cầu) và [quy tắc xử lý](../references/rebuild-blueprint.md#đánh-giá-lại) |
| Tiếp tục khi mất chat hoặc kiểm tra bản đang cài | [Mốc phát hành 3.2.0](./as-built.md#mốc-phát-hành-320), [cách tiếp nối](./as-built.md#tiếp-nối-công-việc-từ-bản-31) và [cài đặt](../README.md#cài-và-nâng-cấp) |
| Truy nguyên quyết định nâng cấp 3.0 | [RFC đã triển khai](./rfc/non-software-workspaces.md), [kiểm định 3.0.0](./release-validation.md) và [kế hoạch ban đầu](./workspace-v3.md) |
| Hiểu thành phần và chiều phụ thuộc | [Kiến trúc kho skill](./as-built.md#thành-phần) |
| Đối chiếu yêu cầu với kiểm thử | [Ca nghiệm thu](./as-built.md#nghiệm-thu) và [mức bằng chứng](../references/blind-rebuild-audit.md) |
| Dựng lại môi trường và kiểm tra gói | [Vận hành và phục hồi](./as-built.md#vận-hành-và-phục-hồi), [cấu hình](../.env.example), [CI](../.github/workflows/verify.yml) và [lịch sử phiên bản](../CHANGELOG.md) |

Khi sửa quy trình, người duy trì đối chiếu [SKILL](../SKILL.md) với [mẫu](../resources/) và [ca thử bản phân phối](../tests/test_release.py). Sửa CLI thì đối chiếu hợp đồng trong README, [As-Built](./as-built.md#nghiệm-thu) và test tương ứng. Ghi kết quả tại nguồn của việc đó. Bản đồ chỉ dẫn đường, không giới hạn nơi tra cứu.

## RFC của kho skill

Tìm chủ đề trong thư mục `docs/rfc/`, kể cả bản nháp chưa commit. Dùng [mẫu của kho](./rfc/_template.md)
cho chủ đề mới. Đặt duy nhất một dòng `Status` trong năm dòng đầu. Quy tắc ghi nằm trong [AGENTS](../AGENTS.md#lưu-thảo-luận).
Mẫu phát hành cho dự án khác nằm ở [resources](../resources/rfc-template.md).

| Trạng thái | Khi sử dụng |
| --- | --- |
| `EXPLORING` | Đang xem xét, phân biệt đề xuất, giả định và điều đã chốt. |
| `READY_TO_BUILD` | Người dùng xác nhận phạm vi, tiêu chí và cách xử lý các điểm chặn. |
| `REJECTED` | Giữ lý do bác bỏ. |
| `SUPERSEDED` | Gắn liên kết Markdown tương đối tới RFC thay thế. |
| `IMPLEMENTED` | Đã triển khai và kiểm chứng. Dẫn đến As-Built cùng bằng chứng, thêm ADR khi cần. |

RFC mở chỉ mô tả phương án đang xem xét hoặc chờ triển khai. Khi phục hồi, đối chiếu hành vi với mốc đã chọn.
