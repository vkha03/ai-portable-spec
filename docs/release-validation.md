# Kiểm định ứng viên AI-Portable Workspace 3.0.0

Ngày 14/12/2026. Phạm vi gồm bản phân phối cục bộ, workspace giả và phiên tiếp nhận tách lịch sử. Ứng viên RC.2 giữ tên skill và metadata 3.0.0. [Kế hoạch ban đầu](workspace-v3.md) lưu kết quả trước đợt kiểm định.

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
- Cùng 10 tệp, ước tính theo o200k_base sau chuẩn hóa LF. AGENTS và STATE của mẫu đã sửa dùng 1.286 token so với 1.395 trên 2.1. Tổng văn bản đọc giảm 4,33–4,59% theo từng mốc. Phép đếm văn bản này chưa tính đầu ra công cụ hoặc cache.
- Trong bài học liệu nhỏ, cả hai phiên có và không có hướng dẫn đều chọn đúng ngưỡng theo ngày, giữ mâu thuẫn giữa hai lời trình bày và yêu cầu phiếu chấm gốc. Phiên có hướng dẫn đọc thêm một tệp. Đây là lý do cần giữ điểm vào ngắn và dùng lại nguồn đang có.

## Kết quả bổ sung trên RC.2

- [GitHub Actions](https://github.com/vkha03/ai-portable-spec/actions/runs/49319796439) chạy đủ 41/41 test trên từng máy Windows, Ubuntu và macOS. Không có ca bỏ qua. GitHub cảnh báo một số action dùng Node 20 đã được chuyển sang chạy với Node 24. Bản chốt chỉ sửa tài liệu so với RC.2. Đối chiếu riêng [các lần chạy trên main](https://github.com/vkha03/ai-portable-spec/actions/workflows/verify.yml?query=branch%3Amain) khi phát hành.
- Thử qua app-server của Codex Desktop Windows trong danh tính gói ứng dụng, phiên tạm chỉ đọc và chọn skill tường minh. Ba lượt đầu thiếu dấu vết đọc hoặc lỗi lệnh. Sau khi điều chỉnh cách đọc, năm phiên mới tự tra nguồn và trả đúng 8/8 trường mỗi phiên. Hai phiên cuối còn đối chiếu được nguyên câu tiếng Việt. Khi đầu ra PowerShell mất dấu, thử đọc bằng Python với `-X utf8` và đối chiếu nguyên văn. Chưa thử thao tác GUI hoặc tự chọn skill ngầm.
- Sáu phiên tiếp nhận theo ba cặp với cùng model và lộ trình đọc cố định đều khớp quy định và hành vi mã. Tổng token toàn lượt gồm cả đầu vào đã cache của ba phiên v2.1 là 145.014, của ba phiên dùng khung RC.2 là 144.053. Một cặp tăng và hai cặp giảm. Chưa đo chi phí thực hoặc tác động dài hạn.

## Giới hạn

Xem [cách kiểm chứng](../README.md#kiểm-thử-chính-skill). Cảnh báo `RFC_IMPLEMENTED` ứng với [đề xuất đã triển khai](rfc/non-software-workspaces.md) được giữ để truy nguyên. Không có RFC mở ở mốc kiểm định. Không dùng kết quả này để xác nhận quyền hệ điều hành, độ chính xác của mọi nguồn hay khả năng khôi phục dữ liệu thật.
