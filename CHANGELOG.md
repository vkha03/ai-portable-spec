# Lịch sử thay đổi

## 3.2.1

- Xác minh nguồn trước review và trước hành động trên các miền. Giữ giới hạn qua bàn giao, cập nhật nguồn quản lý và kiểm lại nhận xét khi chọn nhầm. Thêm bộ thử tiếp nhận độc lập. Giữ marker, CLI và định dạng hiện có.

## 3.2.0 · 2026-12-19

- Phân biệt nguồn chung, dẫn vòng và mốc hiệu lực. Giữ việc chờ khi xem tiến độ. Tách tài liệu quản lý kho khỏi mẫu dùng khi Apply.

- Thêm CLI tùy chọn kiểm tiến độ và dựng bản phục hồi ngoài workspace.

- Bổ sung xem trước rollback, ngừng tự áp dụng hướng dẫn và phục hồi có đối chiếu theo từng workspace.

- Giữ kế hoạch nhiều chặng khi bàn giao, báo từng mốc và kiểm lại điều kiện hoàn thành sau việc con. Cập nhật cả mẫu phần mềm và workspace khác.

- Giữ marker `v3.0`. Gói cài đặt chỉ chứa 20 tệp sử dụng trực tiếp. Lấy mã nguồn theo tag để chạy bộ kiểm thử và dựng lại ZIP.

## 3.1.1 · 2026-12-16

- Viết lại README với lệnh dùng nhanh, cách cài và nâng cấp, ví dụ cho năm loại workspace và cách thử tiếp nhận khi mất chat.
- Làm rõ thứ tự kiểm quyền, cách tìm nguồn ngoài mục lục và cách đối chiếu bản cài với gói phát hành của kho skill.
- Bổ sung ví dụ đọc mã thoát và kiểm đường dẫn. Giữ nguyên CLI, mẫu cho workspace đích và marker `v3.0`.

## 3.1.0 · 2026-12-16

- Phân biệt quyền theo vai trò khi nâng cấp, giữ phần chưa được gỡ và bỏ mặc định cũ khi đủ căn cứ. Gộp hướng dẫn tại nguồn và rút gọn các mẫu.
- Thêm công cụ tùy chọn `scripts/review-facts.py` đối chiếu dòng quan trọng với mốc độc lập. Thử cả trường hợp cấu trúc vẫn đạt khi nội dung đổi.
- Đồng bộ kiểm tra Python và Node với nguồn Markdown chỉ có ký tự trắng, điều khiển hoặc định dạng. Báo liên kết thiếu dấu đóng ngoặc nhọn và đọc đúng tên tệp chứa dấu ngoặc đã thoát. Bỏ qua khai báo trạng thái trong mã thụt lề và khối ví dụ HTML đơn giản.
- Khi đối chiếu dòng, chặn tham số đường dẫn lặp và số dòng sai định dạng. Bỏ qua trích dẫn tiếp dòng, chú thích HTML đơn giản, khối pre/code và mã thụt lề bằng khoảng trắng kết hợp tab. Điểm vào yêu cầu xác định quyền trước khi mở STATE hoặc tìm RFC.
- Apply đối soát toàn bộ hệ tài liệu được giao, giữ đường tra cũ và bản ngay trước thay đổi. Phân biệt phạm vi checker với quyền tìm và đọc. Giữ giới hạn được chủ kho chốt, kể cả khi bắt nguồn từ mẫu cũ.
- Bổ sung cách dùng chat cùng nguồn chuyên môn, lưu việc dở, rà nguồn mới ngoài chỉ mục và xử lý thay đổi quyền trong ba mẫu AGENTS.
- Tách kết quả tra cứu, thực hiện, dựng hành vi, khôi phục đúng mốc và dùng lại dữ liệu. Bổ sung đối chứng khi tài liệu lỗi thời vẫn vượt kiểm tra cấu trúc.
- Giữ tên skill, marker, các chế độ và giao diện dòng lệnh. Bản cài và workspace cũ chỉ nhận thay đổi sau khi cập nhật và Apply theo quyền.

## 3.0.0 · 2026-12-14

- Mở rộng `ai-portable-repo` cho học tập, tra cứu, lưu trữ và hồ sơ. Tích hợp vào tài liệu đang dùng, giữ nguồn gốc, phạm vi và quyền.
- Thêm marker v3.0, profile kết hợp, mẫu ngoài phần mềm và hướng dẫn nâng v2.1 theo từng workspace. Giữ nguyên cách gọi và kiểm tra v2, v2.1.
- Hai checker hỗ trợ `--assess` để so sánh rủi ro do người dùng hoặc agent xác nhận với mức khai báo. Không tự quét dữ liệu để đoán rủi ro.
- Thêm kiểm thử hai runtime trên kho không Git, nguồn không hợp lệ, thay đổi rủi ro và nâng cấp gián đoạn. Giữ quy trình kiểm chứng hiện có.
- Siết kiểm tra điểm vào v3.0 trên cả hai runtime. Báo ô mẫu còn nguyên, liên kết nguồn chưa đóng, tham chiếu chưa dùng và nguồn Markdown chỉ có khoảng trắng trong phạm vi quét.
- Tách quyền đọc và xuất qua công cụ ngay cả với nguồn chung. Nhắc cả dữ liệu production và tích hợp rủi ro cao trong mẫu bàn giao.
- Xem [kết quả kiểm định](docs/release-validation.md) để phân biệt bằng chứng cục bộ với phạm vi chưa thử.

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
