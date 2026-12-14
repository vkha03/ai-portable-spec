# Lịch sử thay đổi

## Chưa phát hành · kiểm định ứng viên 3.0.0

- Siết kiểm tra điểm vào v3.0 trên cả hai runtime. Báo ô mẫu còn nguyên, liên kết nguồn chưa đóng, tham chiếu chưa dùng và nguồn Markdown chỉ có khoảng trắng trong phạm vi quét.
- Tách quyền đọc và xuất qua công cụ ngay cả với nguồn chung. Nhắc cả dữ liệu production và tích hợp rủi ro cao trong mẫu bàn giao.
- Xem [kết quả kiểm định](docs/release-validation.md) để phân biệt bằng chứng cục bộ với phạm vi chưa thử.

## 3.0.0 · 2026-12-14

- Mở rộng `ai-portable-repo` cho học tập, tra cứu, lưu trữ và hồ sơ. Tích hợp vào tài liệu đang dùng, giữ nguồn gốc, phạm vi và quyền.
- Thêm marker v3.0, profile kết hợp, mẫu ngoài phần mềm và hướng dẫn nâng v2.1 theo từng workspace. Giữ nguyên cách gọi và kiểm tra v2, v2.1.
- Hai checker hỗ trợ `--assess` để so sánh rủi ro do người dùng hoặc agent xác nhận với mức khai báo. Không tự quét dữ liệu để đoán rủi ro.
- Thêm kiểm thử hai runtime trên kho không Git, nguồn không hợp lệ, thay đổi rủi ro và nâng cấp gián đoạn. Giữ quy trình kiểm chứng hiện có.

### Bước chuẩn bị trước khi lên 3.0

- Áp dụng chuẩn v2.1 mức Standard cho chính kho skill. Thêm kiểm thử tài liệu gốc bằng cả hai checker và kiểm tra cầu nối CLAUDE trong `python tests/run.py`.

## 2.1.0 · 2026-12-14

- Phân biệt Audit, Plan và Apply. Giữ baseline, quy tắc và nội dung chưa commit khi nâng cấp.
- Dùng marker dự án v2.1, chọn mức theo rủi ro và giữ chế độ tương thích có cảnh báo cho v2.
- Thêm mẫu Lite, lọc RFC mở, tách quyết định đã xác nhận khỏi đề xuất, chỉ ghi thông tin mới có ích cho dự án.
- Kiểm tra cấu trúc, liên kết, trạng thái và tệp con bằng Node hoặc Python. Che dữ liệu trong chẩn đoán, mở rộng phạm vi tới các gói con, bỏ qua vùng docs/archive.
- Bổ sung rà soát thay đổi theo Git, kiểm thử chung và CI đa hệ điều hành.
- Tách bằng chứng kiểm tra tài liệu, hành vi, dựng lại và phục hồi. Bảo toàn công cụ và đích liên kết trong gói phục hồi.

## v2 · 2026-12-13

- Bản đầu với khung ngữ cảnh hai tầng, Auto-RFC, bộ mẫu và hai checker độc lập.
