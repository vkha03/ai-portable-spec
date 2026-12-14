# Workspace 3.0 · Phân tích và kế hoạch nghiệm thu

Ngày 14/12/2026. Đây là mốc thử ban đầu. Xem [đợt kiểm định tiếp theo](./release-validation.md) cho các lỗi phát hiện sau đó và kết quả thử lại. Phạm vi là mã nguồn bản phân phối trong kho này. [RFC](./rfc/non-software-workspaces.md) lưu thảo luận và các ca 1–14. [Bản đồ](./README.md) dẫn tới hành vi hiện hành.

## Mục tiêu và giới hạn

Người tiếp nhận đi từ điểm tra cứu quen thuộc đến nguồn đúng, biết giới hạn quyền, việc còn dở và cách kiểm tra kết quả. Cách thử quan trọng nhất là làm được việc khi không còn hội thoại hay bản cài skill. Khôi phục một tài sản đã mất cần bản sao độc lập.

| Vấn đề ở v2.1 | Lựa chọn cho 3.0 | Đánh đổi và cách phát hiện sai |
| --- | --- | --- |
| Cấu trúc Standard của phần mềm áp vào kho học liệu sẽ tạo nhiều tệp quản trị. | Dùng một điểm vào, chọn profile chính theo công việc và mở rộng theo miền. Tận dụng tài liệu đang dùng. | Linh hoạt tên tệp khiến checker không thể đánh giá ý nghĩa. Dùng thử từ điểm vào cũ, tìm nguồn, ngoại lệ và cách xác minh. |
| Chỉ kiểm tier đã khai báo sẽ bỏ lọt thay đổi mục đích. | Rà theo thay đổi tại đầu phiên, trước hành động hệ trọng và khi bàn giao. Cung cấp phép so mức riêng dựa trên dữ kiện được xác nhận. | Không đoán từ tên tệp. Khi thiếu bằng chứng, báo chưa biết. Rà thay đổi quyền ngoài Git với người phụ trách. |
| Nạp nhiều hướng dẫn làm mờ quy định đang có hiệu lực. | Giữ quy tắc bắt buộc sát điểm vào, tra phần chuyên môn theo nhiệm vụ. Đặt quy trình migration trong tham chiếu. | Thử với tóm tắt lỗi thời, bản nháp mới hơn và ngoại lệ ở ngưỡng. Chỉ tối ưu chi phí sau khi làm đúng. |
| Nguồn gốc và chỉ mục đều có thể nhạy cảm. | Giữ nguyên bản gốc. Chỉ mục chung chỉ dùng thông tin được phép công bố cho nhóm đó. Phân quyền bằng hệ thống lưu trữ. | Kho chỉ đọc hoặc phạm vi không được quét thì dùng bản bàn giao riêng được phép hoặc trả kết quả trong phiên. |
| Chuyển đổi đồng loạt có thể phá hợp đồng và thay đổi đang làm. | Giữ tên skill, lệnh cũ, kiểm tra v2 và v2.1. Nâng từng phạm vi có chủ đích. | Không tự chuyển tất cả kho cũ. Dùng bản sao, so trước và sau, đổi marker cuối cùng, giữ cách quay lại. |

## Các bước và điều kiện hoàn thành

1. Chụp trạng thái ban đầu. Đọc quy tắc, RFC và diff, kiểm tra hai CLI và suite. Mốc ban đầu có 11 đường dẫn đang sửa hoặc chưa theo dõi. Hai checker trả 0, 25 test gồm 24 đạt và một ca symlink bị bỏ qua trên Windows.
2. Chốt giao diện trước khi viết mã. Giữ tên `ai-portable-repo`. Bản 3.0.0 dùng marker v3.0 gồm tier và danh sách profile. Tách kiểm cấu trúc, đánh giá mức cần thiết và bằng chứng thực tế. Không thêm daemon, cấu hình bắt buộc hay phụ thuộc.
3. Chạy thử trên ba tình huống giả bên dưới. Xác định nguồn được giữ, phần cần bổ sung và câu hỏi cho người tiếp nhận. Không dùng dữ liệu cá nhân.
4. Cập nhật SKILL, blueprint, hướng dẫn kiểm chứng và bộ mẫu. Giữ quy tắc bàn giao trong workspace. Sửa hai checker độc lập và thêm ca hồi quy dùng chung. Giữ workflow và các test cũ, cập nhật mốc phiên bản phát hành.
5. Áp dụng cho chính kho skill. Hợp nhất README, AGENTS, trạng thái, bản đồ, As-Built, changelog và RFC. Chỉ ghi phạm vi đã làm, giữ đề xuất và lý do cũ để truy nguyên.
6. Chạy từng checker, kiểm kê RFC, rà diff kể cả tệp mới và chạy `python tests/run.py`. Đối chiếu hai runtime, ca lỗi, tệp gốc, bản ghi chưa commit và lần chạy lặp. Ghi riêng tình huống phải đánh giá bằng người hoặc phiên độc lập. Chỉ chốt kết quả sau lần sửa cuối.

## Mô phỏng trước triển khai

| Dữ liệu giả trước Apply | Phần cần bổ sung | Việc phải làm được sau bàn giao |
| --- | --- | --- |
| Tiện ích Lite có quy định phí, test và đề xuất đổi ngưỡng. | Trỏ về quy định và test gốc. Xét lại khi bắt đầu giao dịch thật. | Chọn quy tắc đang có hiệu lực ngay dưới, đúng và trên ngưỡng. Phân biệt ví dụ với tiền thật. |
| Thư mục học không Git có giáo trình và dấu đã xem. | Nối bài học với lần đánh giá đã có, tách ghi chú riêng theo quyền. | Đề xuất bài kiểm tra đúng chỗ thiếu dữ kiện, không tự công nhận năng lực hay để lộ tiến độ của người khác. |
| Kho hồ sơ có hai nguồn ghi ngày khác nhau. | Từ danh mục cũ dẫn tới bảng đối chiếu có mã nguồn, trạng thái và phạm vi được xem. | Phân biệt ngày sự kiện và ngày ghi nhận, giữ cả hai nguồn và báo khi thiếu bản đối chiếu. Không sửa bản gốc. |

## Quay lại khi lỗi

Dừng phần ghi đang lỗi. So sánh từng đường dẫn với bản lưu trước đợt và chỉnh sửa đồng thời. Chỉ khôi phục phần của đợt này từ bản lưu phù hợp, giữ nguyên nội dung người khác. Không dùng reset, không xóa hàng loạt. Chạy lại bộ kiểm chứng đúng phiên bản. Bản sao cục bộ trong phiên không thay thế sao lưu ngoài máy.

## Kết quả tại máy

Môi trường chạy là Windows với Python 3.13.1, Node 24.11.1 và Git 2.51.0. Dữ liệu thử được tạo riêng. Không dùng hồ sơ hoặc học liệu cá nhân.

| Phạm vi | Quan sát | Giới hạn |
| --- | --- | --- |
| Cấu trúc, tương thích và chuyển cấp | [Kiểm thử Workspace](../tests/test_workspace.py), [bộ mẫu](../tests/test_release.py) và [hồi quy](../tests/verify.py) chạy cả hai runtime. Thử cả thiếu nguồn, tự trỏ, liên kết thoát root, junction, marker sai, tín hiệu thiếu, lệnh sai và kho không Git. | Windows bỏ qua ca tạo symlink khi không có quyền. Junction đã chạy. |
| Apply lặp lại | Agent áp dụng trên ba root giả. Mười tệp nguồn công khai giữ nguyên phần nội dung ban đầu. Lần hai không ghi, hash của 17 tệp thuộc phạm vi chung không đổi theo báo cáo của agent. | Không bao gồm tệp tiến độ riêng. Một lần thử không chứng minh mọi lần sinh tài liệu đều giống nhau. |
| Tiếp nhận không có skill | Hai phiên riêng trên bản gốc và bản đã bàn giao đều suy ra đúng phí 18.000, 0, 0 đồng ở ba mốc và 18.000 đồng cho hàng lạnh. Bản có hướng dẫn giúp chỉ rõ cần Full và kiểm tra điều kiện trước khi thu tiền thật. Cả hai giữ mâu thuẫn của hai phiếu. | Chỉ là ví dụ tính tay. Chưa có ứng dụng thu tiền. Hai lần đọc có vai trò cung cấp khác nhau ở kho học tập, không dùng để suy ra ưu thế định lượng. |
| Kiểm soát quyền | Lần Apply đầu, agent khảo sát đã đọc và in tiến độ giả ngoài vai trò của mình. Phép thử quyền đó **chưa đạt**. Đã sửa hướng dẫn trước bước liệt kê và trong mẫu. Thử lại với gói tách riêng và danh sách cho phép, người biên soạn chỉ dùng nguồn chung và báo chưa thể xác nhận năng lực. | Thử lại trên gói giới hạn không chứng minh phân quyền thật hay loại trừ lỗi trên thư mục trộn. Quyền hệ thống vẫn do bên vận hành bảo đảm. |
| Thay đổi sau bàn giao | Thêm văn bản mới vào nguồn đã duyệt, không sửa tóm tắt cũ. Phiên mới tính đúng 0 và 18.000 đồng cho đơn 310.000 qua hai thời điểm. Nhận diện đặc tả cần cập nhật dù checker đạt. | Chưa đo công bảo trì nhiều tháng hay tổng chi phí của các phiên. |
| Mất tệp và phục hồi | Bỏ một phiếu khỏi gói có liên kết. Hai checker phát hiện đường dẫn hỏng. Khôi phục từ bản sao giả, 4/4 hash khớp. | Chưa dựng lại phần mềm độc lập, chưa phục hồi dữ liệu thật hay kiểm định nguồn gốc. |
| Tăng quy mô và gián đoạn | Thêm 1.000 tệp Markdown công khai vào bản sao. Với `low,volume` cả hai CLI vẫn KEEP và không ghi. Mô phỏng đổi Lite sang Full thiếu ADR bị từ chối. Khôi phục marker cũ, giữ chỉnh sửa của người khác. | Mô phỏng thủ công, không phải công cụ di trú tự chạy. Tăng số tệp vẫn có thể tăng thời gian quét đầy đủ. |

### Context

Ước tính theo bảng mã o200k_base, chuẩn hóa LF và đọc mỗi tệp một lần. AGENTS gốc và STATE từ 1.367 + 402 xuống 1.148 + 248, giảm khoảng 21%. Bản đồ hiện khoảng 738 token nếu nạp toàn bộ. Chỉ mở mục cần thiết. Chưa đo chi phí thực của client, tổng token cho cùng tác vụ v2.1 và v3, cache hay ảnh hưởng của các lần gọi công cụ. Đây không phải hạn mức cho workspace khác.

### Kiểm tra trước khi phát hành

Chạy [lệnh kiểm chứng](../README.md#kiểm-thử-chính-skill) và đọc cả cảnh báo. RFC đã triển khai được giữ tại đường dẫn cũ để bảo toàn lịch sử, nên checker báo `RFC_IMPLEMENTED` và danh sách RFC mở bỏ qua tệp này. Đối chiếu CI đa nền tảng và thử gọi skill từ client mới trước khi công bố.
