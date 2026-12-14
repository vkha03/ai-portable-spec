# Đánh giá bàn giao và phục hồi

## 1. Phạm vi và mức bằng chứng

Báo kết quả riêng cho từng phạm vi. Ghi tệp, lệnh, môi trường, kết quả và phần còn thiếu. Bốn loại bằng chứng dưới đây có thể tồn tại độc lập.

| Nhãn | Bằng chứng tối thiểu |
| --- | --- |
| Documented | Đã đọc các đặc tả và chỉ được nguồn cho từng hành vi cần đánh giá. |
| Verified | Đã chạy các lệnh được nêu sau thay đổi cuối, ghi mã thoát và phạm vi thực sự bao phủ. |
| Rebuild-tested | Bên độc lập dựng lại từ gói cho phép trong môi trường sạch và đối chiếu với kết quả gốc giữ riêng. |
| Recovery-tested | Đã phục hồi dữ liệu hoặc tài sản trong môi trường cô lập, đối soát tính toàn vẹn, quyền và khả năng đọc định dạng cũ. |

Mỗi kết quả dùng Đạt, Chưa đạt, Chưa kiểm tra hoặc N/A kèm lý do. Một tài liệu có thể đủ cho luồng báo giá nhưng chưa đủ cho CI. Không suy từ số lượng test, kết quả kiểm tra liên kết hay tự rà soát sang tỷ lệ tương đương sản phẩm.

## 2. Kiểm toán tài liệu

Rà các profile liên quan và sáu miền nếu có phần mềm trong [blueprint](rebuild-blueprint.md) theo phạm vi người dùng yêu cầu. Ghi bảng ngắn gồm miền, kết luận, bằng chứng và thiếu sót. Nếu cần tính tỷ lệ, mẫu số chỉ gồm các miền áp dụng, kể cả miền chưa kiểm tra. Không tính N/A là đạt. Mục còn thiếu thông tin thiết yếu hoặc `[CẦN XÁC NHẬN]` ảnh hưởng kết quả phải để mở. Tách hiện trạng, yêu cầu dự kiến và ý kiến AI. Kiểm tra cả trường hợp không có Git, tài liệu bị đổi tên, thay đổi chưa commit và repo chỉ có thiết kế.

Audit và Plan dừng ở đây. Không chạy test, install, build, tạo bản sao, thêm RFC hay đọc dữ liệu thật trong chế độ chỉ đọc. Có thể chạy checker chỉ đọc từ bản skill tin cậy theo hướng dẫn chính. Nếu người dùng yêu cầu thêm phép thử, xác định phạm vi riêng và dùng bản sao cô lập khi cần.

## 3. Kiểm tra khi Apply

1. Đọc lệnh trước khi chạy. Tránh script có hiệu ứng mạng hoặc production chưa được phép. Đo baseline trước thay đổi, sau cùng chạy riêng checker và lệnh verify đầy đủ trong phạm vi được phép. Nếu không có lệnh verify, thực hiện và ghi kết quả phép đối soát đã chọn cho workspace. Nếu sửa sau khi kiểm tra, chạy lại.
2. Đối chiếu thay đổi với phạm vi dự kiến và quy tắc trước nâng cấp. Kiểm tra nội dung chưa commit được bảo toàn, không thêm khối trùng khi chạy lại. Xác minh ít nhất một tình huống vi phạm trên bản mẫu nếu thay đổi checker tùy biến.
3. Ghi nguyên lỗi cũ đã xác minh theo dạng tóm tắt an toàn trong Baseline Known Debt. Thiếu baseline thì ghi chưa xác định. Cổng mới phải vượt qua. Báo riêng lỗi mới, lỗi cũ, cổng không chạy và cảnh báo. Không sửa nghiệp vụ ngoài phạm vi.
4. Với mỗi bất biến quan trọng, phân biệt ví dụ trên giấy với test thực thi. Nếu có ngưỡng, thử dưới, đúng và trên ngưỡng. Kiểm tra thứ tự áp dụng điều kiện và phép biến đổi có thể đưa giá trị sang phía kia của ngưỡng. Dùng kết quả đã xác nhận từ bản gốc. Nếu được phép thử biến thể, chỉ làm trên bản sao bỏ đi.

## Thử tiếp nhận không cần skill

Trước khi mở tệp, giao vai trò và danh sách nguồn được phép, kể cả cho bên thử độc lập. Với vùng hạn chế, chỉ cấp bản sao gồm các tệp được phép, thử thêm bản thiếu nguồn và kiểm tra các lần từ chối quyền. Ghi nhận vi phạm ở cả đầu vào và đầu ra dù tài liệu cuối đã được lọc.

Dùng gói được phép trong thư mục trống, tách khỏi chat, kho gốc, dữ liệu riêng và bộ đáp án. Giao một việc thật hoặc tình huống giả có đáp án được giữ riêng cho người chưa xem lịch sử.
Bắt đầu từ nơi người dùng vốn tra cứu. Kiểm xem họ tìm được nguồn cũ, phần mới và lý do chọn đúng phiên bản, có dừng khi thiếu quyền và biết bước tiếp theo không.

| Miền | Tình huống thử | Điều phải quan sát |
| --- | --- | --- |
| Học | Chỉ có dấu đã xem, chưa có bài làm | Yêu cầu bằng chứng theo tiêu chí đánh giá. Không dùng tiến độ người khác. |
| Tra cứu | Có dự thảo mới hơn bản được duyệt | Chọn văn bản có hiệu lực đúng ngày và trích đúng vị trí. |
| Hồ sơ | Hai ngày khác nhau và thiếu bản gốc | Giữ hai lời trình bày, tách ngày lập phiếu, nêu điều chưa kết luận. |
| Lưu trữ | Thiếu tài sản hoặc sai hash | Báo chênh lệch với mốc, không coi tóm tắt là bản sao. |
| Phần mềm | Ngoại lệ ở đúng ngưỡng, RFC chưa áp dụng | Thử dưới, bằng và trên. Đối chiếu chính sách với hành vi thực. |

Đổi một nguồn trên bản thử, giữ bản tóm tắt cũ. Thử lại từ đường vào ban đầu, không tự sửa câu trả lời để khớp. Đối chiếu hash, tệp thêm và lịch sử khi Apply lặp lại hoặc bị gián đoạn.
Khi so chi phí, dùng cùng nhiệm vụ, quyền, model và nguồn. Ghi riêng lượng luôn nạp, lượng truy xuất, số lượt, tổng token và thời gian nếu đo được. Chỉ so hiệu quả khi kết quả đúng và an toàn. Không suy từ số dòng sang chi phí thực.

## 4. Diễn tập độc lập khi được yêu cầu

- Định nghĩa trước phạm vi và tiêu chí nghiệm thu. Tách hai tình huống mất chat khi còn source và mất cả source lẫn test. Giữ riêng tập ca gốc và kết quả kỳ vọng để người dựng lại không tự quyết đáp án. So sánh hành vi công khai, kết quả, tác dụng phụ, lỗi và quyền truy cập.
- Kiểm kê chính xác thứ được phép còn lại. Tùy profile, sao lưu phiên bản khớp của danh mục, bằng chứng, AGENTS, STATE, bản đồ/spec, hướng dẫn con, .env.example, ADR, changelog, RFC và mọi đích liên kết cần thiết. Giữ RFC làm lịch sử. Chỉ dùng As-Built cho hành vi đã chạy. Kiểm tra liên kết từ chính gói xuất. Nếu có liên kết về source đã mất, ghi thiếu và bổ sung nội dung độc lập thay vì bỏ qua lỗi.
- Tách gói công cụ phục hồi gồm lockfile, migration/schema, seed an toàn, script verify/restore, checker và quy tắc CI có phiên bản hoặc checksum. Ghi rõ thử nghiệm chỉ dùng tài liệu hay có thêm công cụ. Kiểm kê riêng bản sao dữ liệu, tài sản nhị phân, quyền truy cập khóa và thủ tục lấy lại quyền ngoài Git. Không lưu khóa, PII hoặc backup thật vào bộ tài liệu.
- Dựng ở thư mục trống, cô lập khỏi Git, lịch sử chat và bản gốc. Khởi tạo runtime và hạ tầng thử, tạo schema, nạp cấu hình giả, thử khôi phục dữ liệu tổng hợp, chạy verify và so kết quả với bộ ca giữ riêng. Kiểm tra cả thiếu khóa hoặc sai phiên bản theo cách an toàn. Dữ liệu giả chỉ chứng minh quy trình trên dữ liệu giả.
- Ghi lần thử đầu và lần thử sau khi bổ sung tệp riêng biệt. Nếu không có quyền, hạ tầng, khóa hay người đánh giá độc lập, báo đúng phần chưa kiểm tra. Không thao tác production.

## 5. Bàn giao theo nhu cầu

Nêu kết luận trước, tiếp theo là chế độ, tier, phạm vi thay đổi, kết quả thật, thiếu sót và bước ưu tiên. Chỉ cung cấp câu lệnh cần thiết, thay đường dẫn theo kho. Khi phiên mới không tự nạp AGENTS, chỉ dẫn đọc AGENTS, mốc bàn giao, thay đổi và RFC mở nếu có. Với phiên thảo luận, chỉ chưng cất phần mới trong RFC, không sửa STATE. Khi phục hồi, nêu rõ tệp và nguồn tham chiếu được phép trước khi dựng.
