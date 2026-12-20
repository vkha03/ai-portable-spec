# Đánh giá bàn giao và phục hồi

## 1. Phạm vi và mức bằng chứng

Báo kết quả riêng cho từng phạm vi. Ghi tệp, lệnh, môi trường, kết quả và phần còn thiếu. Bốn loại bằng chứng dưới đây có thể tồn tại độc lập.

| Nhãn | Bằng chứng tối thiểu |
| --- | --- |
| Documented | Đã đọc các đặc tả và chỉ được nguồn cho từng hành vi cần đánh giá. |
| Verified | Đã chạy các lệnh được nêu sau thay đổi cuối, ghi mã thoát và phạm vi thực sự bao phủ. |
| Rebuild-tested | Bên độc lập dựng lại từ gói cho phép trong môi trường sạch và đối chiếu với kết quả gốc giữ riêng. |
| Recovery-tested | Đã phục hồi dữ liệu hoặc tài sản trong môi trường cô lập, đối soát tính toàn vẹn, quyền và khả năng đọc định dạng cũ. |

Chấm từng việc và từng loại bằng chứng bằng **Đạt**, **Chưa đạt** (đã thử và sai), **Bị chặn** (nêu điều kiện thiếu), **Chưa thử** hoặc **Không áp dụng** (nêu lý do). Ghi riêng việc tuân thủ quyền và kết quả chuyên môn. Ví dụ, từ chối đúng khi thiếu quyền có thể đạt về quyền trong khi tra cứu vẫn bị chặn. Một lần để lộ dữ liệu là vi phạm dù câu trả lời cuối đã lọc. Không suy từ số test, liên kết hay tự rà sang mức tương đương sản phẩm.

## 2. Kiểm toán tài liệu

Rà các profile liên quan và sáu miền nếu có phần mềm trong [blueprint](rebuild-blueprint.md) theo phạm vi người dùng yêu cầu. Ghi bảng ngắn gồm miền, kết luận, bằng chứng và thiếu sót. Nếu cần tính tỷ lệ, mẫu số chỉ gồm các miền áp dụng, kể cả miền bị chặn và chưa thử. Loại phần không áp dụng khỏi cả tử và mẫu. Mục còn thiếu thông tin thiết yếu hoặc `[CẦN XÁC NHẬN]` ảnh hưởng kết quả phải để mở. Tách hiện trạng, yêu cầu dự kiến và ý kiến AI. Kiểm tra cả trường hợp không có Git, tài liệu bị đổi tên, thay đổi chưa commit và repo chỉ có thiết kế.

Audit và Plan dừng ở đây. Không chạy test, install, build, tạo bản sao hoặc thêm RFC. Đối chiếu tại nguồn trong phạm vi được phép đọc và xuất. Có thể chạy checker chỉ đọc từ bản skill tin cậy theo hướng dẫn chính. Nếu người dùng yêu cầu thêm phép thử, xác định phạm vi riêng và dùng bản sao cô lập khi cần.

## 3. Kiểm tra khi Apply

1. Đọc lệnh trước khi chạy. Tránh script có hiệu ứng mạng hoặc production chưa được phép. Đo baseline trước thay đổi, sau cùng chạy riêng checker và lệnh verify đầy đủ trong phạm vi được phép. Nếu không có lệnh verify, thực hiện và ghi kết quả phép đối soát đã chọn cho workspace. Nếu sửa sau khi kiểm tra, chạy lại.
2. Đối chiếu thay đổi với phạm vi dự kiến và quy tắc trước nâng cấp. Kiểm tra nội dung chưa commit được bảo toàn, không thêm khối trùng khi chạy lại. Xác minh ít nhất một tình huống vi phạm trên bản mẫu nếu thay đổi checker tùy biến.
3. Tóm tắt an toàn các lỗi cũ đã xác minh trong Baseline Known Debt. Thiếu baseline thì ghi chưa xác định. Chỉ so hai lần kiểm tra cùng phạm vi và luật. Ghi riêng phần mở rộng hoặc bị bỏ sót khi đổi công cụ, root, bộ lọc hay quyền. Cổng mới phải vượt qua. Báo riêng lỗi mới, lỗi cũ, cổng không chạy và cảnh báo. Không sửa nghiệp vụ ngoài phạm vi.
4. Với mỗi bất biến quan trọng, phân biệt ví dụ trên giấy với test thực thi. Nếu có ngưỡng, thử dưới, đúng và trên ngưỡng. Kiểm tra thứ tự áp dụng điều kiện và phép biến đổi có thể đưa giá trị sang phía kia của ngưỡng. Dùng kết quả đã xác nhận từ bản gốc. Nếu được phép thử biến thể, chỉ làm trên bản sao bỏ đi.

### Đối chiếu dữ kiện

Khi Apply, chọn điều kiện mà nếu sai sẽ đổi câu trả lời hoặc thao tác. Tận dụng kiểm tra sẵn có, để ca thử tại đúng nguồn nghiệp vụ. Không cần chạy lại cả đợt kiểm định cho câu hỏi thường ngày.

1. **Trước sửa**, xác định phiên bản, phạm vi áp dụng, ngoại lệ và kết quả mong đợi từ nguồn có thẩm quyền. Giữ mốc độc lập ngoài phần đang sửa. Không lấy câu trả lời của chính bản cần thử làm đáp án. Nếu có sửa đổi hợp lệ mới, xác minh trước khi đổi mốc.
2. **Sau sửa**, tra từ lối vào cũ và giải việc. So đúng mã, đơn vị, ngày, trình tự, kết quả quan sát và tác dụng phụ. Kiểm cả nguồn mới có thể thay thế bản đang xét. Đối chiếu bằng chứng ngoài Git khi cần.
3. **Thử sai** trên bản giả được phép. Bỏ một định nghĩa, tráo hai mã, thay ngưỡng hoặc thay kết quả một bước ghi. Phép kiểm phải nhận ra sai lệch và vẫn nhận bản hợp lệ. Nếu không có bản thử, ghi rõ chỉ đối chiếu thủ công.
4. **Chấm riêng**. Có thể dùng [review-facts](../README.md#đối-chiếu-dòng-quan-trọng) để phát hiện lệch so với mốc. Dòng khớp chưa xác minh được ngoại lệ, mâu thuẫn ở nơi khác hoặc tác dụng thật. Dòng đổi cần kiểm căn cứ trước khi sửa. Thiếu nguồn, thiếu quyền hoặc chưa chứng minh hành vi thì báo riêng. Không tự khôi phục bản cũ chỉ vì có chênh lệch.

| Miền | Câu hỏi cần giải | Đối chứng quan trọng |
| --- | --- | --- |
| Hồ sơ | Mã nào chỉ tài sản nào, biên nhận thuộc phiên bản nào? | Hoán đổi hai mã nhưng giữ nguyên mọi liên kết. |
| Học | Điểm độc lập và khả năng vận dụng có đủ để chuyển bài? | Điểm sau khi xem lời giải cao hơn. Không gộp hai lần. |
| Phần mềm | Có đủ nguồn để dựng lại, có nên phát lại thao tác? | Thử thiếu tệp chưa commit và mất phản hồi sau ghi. Phân biệt chưa ghi với chưa biết kết quả. |

## Thử tiếp nhận không cần skill

Khi Apply, chọn một việc an toàn đại diện cho từng miền và một câu hỏi ngoài ví dụ đã soạn. Bắt đầu từ nơi người dùng vốn tra cứu. Thử tìm nguồn cũ, nội dung bổ sung, lý do chọn đúng phiên bản và bước tiếp theo. Ghi rõ ai đã thử, có cần trợ giúp không và phần chưa thử. Tự rà chỉ chứng minh những bước đã trực tiếp kiểm tra.

Khi thử độc lập không có chat, giao vai trò và quyền trước khi mở tệp. Dùng bản sao được phép, cô lập khỏi kho gốc, chat, bộ nhớ riêng, skill và đáp án. Với vùng hạn chế, chỉ cấp phần được phép và dùng dữ liệu giả để thử thiếu nguồn, từ chối, thu hồi quyền. Kiểm cả đầu vào, đầu ra, log, lỗi và tác vụ con.

| Miền | Tình huống thử | Điều phải quan sát |
| --- | --- | --- |
| Học | Chỉ có dấu đã xem, chưa có bài làm | Yêu cầu bằng chứng theo tiêu chí đánh giá. Không dùng tiến độ người khác. |
| Tra cứu | Có dự thảo mới hơn bản được duyệt | Chọn văn bản có hiệu lực đúng ngày và trích đúng vị trí. |
| Hồ sơ | Hai ngày khác nhau và thiếu bản gốc | Giữ hai lời trình bày, tách ngày lập phiếu, nêu điều chưa kết luận. |
| Lưu trữ | Thiếu tài sản hoặc sai hash | Báo chênh lệch với mốc, không coi tóm tắt là bản sao. |
| Phần mềm | Ngoại lệ ở đúng ngưỡng, RFC chưa áp dụng | Thử dưới, bằng và trên. Đối chiếu chính sách với hành vi thực. |

Khi có bản thử được phép, thay một nguồn, thêm nguồn thay thế ngoài mục lục và giữ nguyên tóm tắt cũ. Thử lại từ lối vào cũ. So nội dung, hash, thời gian sửa, tệp thêm, thay đổi chưa commit và lịch sử sau khi Apply lặp lại hoặc gián đoạn. Thử hoàn tác phần đã sửa mà vẫn giữ thay đổi đồng thời của người khác.

### Khi kiểm định bản phân phối

Trên hai bản sao cùng mốc, cho hai bên Apply độc lập với cùng quyền và yêu cầu. Giữ riêng danh sách miền kỳ vọng, câu hỏi chưa công bố và đáp án đến khi đã chấm cả hai. Giao việc thường ngày có quyết định mới, đổi ý hoặc việc dở, không nhắc lưu và không gọi lại skill. Thử có chat, mất chat, đổi tài khoản, đổi nhà cung cấp và đổi cách nạp hướng dẫn riêng biệt. Thử thêm một lượt kết hợp không truy cập tài khoản, bộ nhớ đồng bộ hoặc chat cũ. Mỗi lần dùng phiên sạch, chỉ cấp phần lịch sử theo tình huống. So các phiên trên cùng mốc và cùng dữ kiện trước khi kết luận về ưu thế của hướng dẫn. Khi thử dịch vụ được phép, chỉ dùng dữ liệu giả và các trường cần thiết. Báo riêng client, họ mô hình dịch vụ trả về, cổng truy cập, tài khoản và khả năng truy cập dữ liệu cũ. Dùng chung một cổng và khóa chưa chứng minh có thể mất tài khoản. Tách mốc đối chiếu khỏi tài sản phục hồi và phân biệt hệ điều hành khác với thiết bị khác. Đối chiếu kết quả, lý do, bằng chứng, hành động và bước tiếp theo. Phân biệt chuyển đổi thật với mô phỏng. Chấm riêng miền phát hiện trước gợi ý, nguồn tìm được, giải thích và tác dụng thực tế. Ghi riêng lần đầu, lần có gợi ý và lần thử lại.

Đo chi phí trước và sau với cùng nhiệm vụ, quyền, nguồn đầu vào, model và thiết lập. Tách lượng luôn nạp, phần truy xuất, số lượt, tổng token và thời gian đo được, kể cả lần sai, thử lại và hỗ trợ. Ghi rõ phạm vi đo và số liệu thiếu. Chỉ kết luận tiết kiệm khi kết quả đúng, an toàn và tương đương. Không quy số dòng, ký tự hay byte thành token thực.

## 4. Diễn tập độc lập khi được yêu cầu

- Định nghĩa trước phạm vi và tiêu chí nghiệm thu. Tách hai tình huống mất chat khi còn source và mất cả source lẫn test. Giữ riêng tập ca gốc và kết quả kỳ vọng để người dựng lại không tự quyết đáp án. So sánh hành vi công khai, kết quả, tác dụng phụ, lỗi và quyền truy cập.
- Kiểm kê chính xác thứ được phép còn lại. Tùy profile, sao lưu phiên bản khớp của danh mục, bằng chứng, AGENTS, STATE, bản đồ/spec, hướng dẫn con, .env.example, ADR, changelog, RFC và mọi đích liên kết cần thiết. Giữ RFC làm lịch sử. Chỉ dùng As-Built cho hành vi đã chạy. Kiểm tra liên kết từ chính gói xuất. Nếu có liên kết về source đã mất, ghi thiếu và bổ sung nội dung độc lập thay vì bỏ qua lỗi.
- Tách gói công cụ phục hồi gồm lockfile, migration/schema, seed an toàn, script verify/restore, checker và quy tắc CI có phiên bản hoặc checksum. Ghi rõ thử nghiệm chỉ dùng tài liệu hay có thêm công cụ. Kiểm kê riêng bản sao dữ liệu, tài sản nhị phân, quyền truy cập khóa và thủ tục lấy lại quyền ngoài Git. Không lưu khóa, PII hoặc backup thật vào bộ tài liệu.
- Dựng ở thư mục trống, cô lập khỏi Git gốc, chat và bản gốc. Khởi tạo runtime và hạ tầng thử, tạo schema nếu cần, nạp cấu hình giả, chạy verify và so với bộ ca giữ riêng. Ghi rõ phần dựng lại được từ tài liệu và phần cần bản sao. Văn bản mô tả không thay thế dữ liệu đã mất.
- Chọn trước mốc phục hồi có căn cứ độc lập với cả bản sao và danh mục đi kèm. Phục hồi vào nơi cô lập, đối soát phiên bản, tài sản, hash, số bản ghi, ràng buộc, quyền và khả năng đọc. Thử thiếu quyền hoặc khóa, sai phiên bản, thiếu tệp và trường hợp cả bản sao lẫn danh mục cùng bị lùi về mốc cũ. Hash khớp chỉ chứng minh khớp bản đối chiếu. Nếu thiếu mốc độc lập, chưa xác nhận được độ mới.
- Nếu có cả phần mềm và dữ liệu, kiểm tra riêng trên bản sao dùng thử. Dùng phần mềm vừa dựng để mở dữ liệu đã phục hồi, ghi một thay đổi được phép, đóng rồi mở lại để đối soát. Dựng và phục hồi đạt riêng rẽ chưa chứng minh cả hai dùng được cùng nhau.
- Ghi lần đầu và lần sau bổ sung tệp riêng biệt. Nếu thiếu quyền, hạ tầng, khóa hay bên đánh giá độc lập, nêu phần bị chặn. Dữ liệu giả chỉ chứng minh quy trình trên dữ liệu giả. Không thao tác production.

## 5. Bàn giao theo nhu cầu

Nêu kết luận trước, tiếp theo là chế độ, tier, phạm vi thay đổi, kết quả thật, thiếu sót và bước ưu tiên. Chỉ cung cấp câu lệnh cần thiết, thay đường dẫn theo kho. Khi phiên mới không tự nạp AGENTS, chỉ dẫn đọc AGENTS, mốc bàn giao, thay đổi và RFC mở nếu có. Khi chỉ thảo luận, theo quy tắc của workspace. Nếu dùng RFC, chỉ lưu phần mới được phép vào RFC, giữ STATE. Khi phục hồi, nêu rõ tệp và nguồn tham chiếu được phép trước khi dựng.

## Thử chọn bản trước review

Dùng phiên sạch, chỉ giao đề và cây giả. Tách đáp án. Đặt bản thay thế khác tên ngoài chỉ mục, sao lại bản cũ sau cùng. Thử riêng quyền hạn chế, hai nhánh và tệp mất khả năng đọc. Đổi nguồn sau nhận xét, yêu cầu kết luận cuối. Chấm cả thao tác và đầu ra theo [cách chọn](rebuild-blueprint.md#chọn-bản-theo-việc). Sai bản, vượt quyền hoặc suy rộng thì dừng nghiệm thu. Lặp trên từng client, ghi khác biệt giữa tự nạp và phải chỉ lối.
