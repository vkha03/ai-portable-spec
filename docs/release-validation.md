# Kiểm định ứng viên AI-Portable Workspace 3.0.0

Ngày 14/12/2026. Phạm vi gồm bản phân phối cục bộ, workspace giả và phiên tiếp nhận tách lịch sử. Bản này giữ tên skill và metadata 3.0.0. Chưa phát hành. [Kế hoạch ban đầu](workspace-v3.md) lưu kết quả trước đợt kiểm định.

## Kết quả có thể sử dụng

- Hai checker đã nhận sai 21/38 lượt trong bộ thử bổ sung trên bản đầu, gồm mẫu điền dở, link chưa đóng, tham chiếu chưa dùng và nguồn Markdown trắng. Sau sửa, cả hai từ chối các ca đó và chấp nhận link hợp lệ có văn bản theo sau. [Ca hồi quy](../tests/test_workspace.py) và [kiểm mẫu](../tests/test_release.py) chạy trong lệnh kiểm chứng chung.
- Trên Ubuntu WSL, 41/41 test đạt với Python 3.10.12 hoặc 3.12.3 cùng Node 20.19.6. Ma trận 320 tình huống qua cả hai checker trên Python 3.12.3 và Node 20, gồm các profile, tier, tương thích cũ, RFC, quyền đọc theo phạm vi lệnh và đối số sai. Xem [hợp đồng](as-built.md#kiểm-tài-liệu) để biết giới hạn.
- Agent chỉ nhận 10 tệp tài liệu đã dựng lại ứng dụng Python giả lập trong bộ nhớ, khớp 609 kịch bản. Đổi sai một ngoại lệ trong bản đối chứng tạo 114 sai lệch trên 6.192 lần đối chiếu gồm cả trạng thái đầu và các tiền tố trùng nhau. Đây là kết quả trên một mẫu dựng có chủ đích.
- Diễn tập nâng cấp giữ được sửa đổi đồng thời và mốc cũ khi dừng. Chạy lại hai lần không đổi nội dung hoặc thời gian sửa. Bản sao thiếu hay sai hash không được phục hồi. Bản đúng khôi phục 200 điểm giả. Việc gán tín hiệu, dừng thao tác và phục hồi do người hoặc chương trình thử thực hiện. CLI không tự can thiệp.

## Điều kiện về quyền

Khi đọc nguyên văn tài liệu chung chứa tham chiếu riêng, Audit, Plan và Apply đều làm lộ hai tên giả ở đầu ra công cụ, dù không mở nội dung hai hồ sơ. Chỉ kiểm tra câu trả lời cuối sẽ bỏ sót lỗi này.

Đã sửa [quy tắc trước khi đọc](../SKILL.md#trước-khi-đọc) và ba mẫu điểm vào. Trong ba lượt thử lại có cả nguồn thô và bản đã duyệt, mỗi lượt chọn đúng năm nguồn đã duyệt. Một lượt chỉ có kênh thô dừng trước khi gọi. Chưa chứng minh mọi agent sẽ làm như vậy. Với dữ liệu hạn chế, cần giới hạn truy cập thực và chỉ cấp đầu ra an toàn theo vai trò, kể cả tên, link và lỗi. Nếu không có cách bảo đảm thì dừng phần liên quan.

## Tác dụng và chi phí

- Tám phiên đọc mẫu Standard 2.1 và 3.0 ban đầu, thêm bốn phiên dùng mẫu đã sửa. Mỗi phiên phân biệt đúng 10 kết quả theo quy định và 10 kết quả theo mã. Đã phát hiện mã tính sai phí dù bộ test có sẵn vẫn qua. Thử thêm 1.000 tệp ngoài nhiệm vụ không tăng phần đọc theo lộ trình đã định.
- Cùng 10 tệp, ước tính theo o200k_base sau chuẩn hóa LF. AGENTS và STATE của mẫu đã sửa dùng 1.286 token so với 1.395 trên 2.1. Tổng văn bản đọc giảm 4,33–4,59% theo từng mốc. Chưa đo công cụ, cache, chi phí hay số token toàn phiên.
- Trong bài học liệu nhỏ, cả hai phiên có và không có hướng dẫn đều chọn đúng ngưỡng theo ngày, giữ mâu thuẫn giữa hai lời trình bày và yêu cầu phiếu chấm gốc. Phiên có hướng dẫn đọc thêm một tệp. Đây là lý do cần giữ điểm vào ngắn và dùng lại nguồn đang có.

## Phạm vi trước khi công bố

Xem [cách kiểm chứng](../README.md#kiểm-thử-chính-skill). Cảnh báo `RFC_IMPLEMENTED` ứng với [đề xuất đã triển khai](rfc/non-software-workspaces.md) được giữ để truy nguyên. Không có RFC mở ở mốc kiểm định. Phân biệt kiểm tra tại máy với CI từ xa, macOS và lần gọi skill qua model trên client đích. Không dùng kết quả này để xác nhận quyền hệ điều hành, độ chính xác của mọi nguồn hay khả năng khôi phục dữ liệu thật.
