# RFC — Bàn giao ngữ cảnh cho kho hồ sơ, tài liệu và học tập
Status: IMPLEMENTED
Updated: 2026-12-14

## Kết quả triển khai

Bản 3.0.0 giữ tên `ai-portable-repo`. Xem [As-Built](../as-built.md#đối-chiếu-mức-bảo-vệ), [quy tắc áp dụng](../../references/rebuild-blueprint.md) và [kết quả cùng giới hạn](../workspace-v3.md#kết-quả-tại-máy).
Trạng thái này ghi nhận phần đã triển khai tại kho skill. Các đề xuất bên dưới giữ lại để truy nguyên. Kiểm soát quyền ngoài thực tế, chi phí toàn phiên và khả năng phục hồi dữ liệu thật chưa được chứng nhận.

## Vấn đề và phạm vi

Một phiên AI mới có thể cần tra cứu hồ sơ, xác định tài liệu có hiệu lực hoặc tiếp tục dạy học.
Những việc đó có thể diễn ra lâu dài, không có mốc kết thúc hay sản phẩm phần mềm để dựng lại.
Mục tiêu cần đánh giá là phiên sau tìm được nguồn có thẩm quyền, biết điều còn thiếu và tiếp tục đúng việc trong phạm vi được phép.

[Quy trình hiện hành](../../SKILL.md) cho phép làm việc khi thiếu Git.
[Checker v2.1](../../README.md#check-docs) kiểm cấu trúc Markdown, liên kết cục bộ, trạng thái RFC và một số mẫu bí mật.
Kết quả đó chưa xác minh được nguồn gốc ảnh, hiệu lực văn bản hay năng lực người học.

## Các phương án đã xem xét

Dùng **không gian làm việc** (workspace) để chỉ phạm vi có mục đích, nguồn thông tin, quyền và quy tắc bàn giao chung qua nhiều phiên.
Một workspace có thể tồn tại lâu hơn từng nhiệm vụ, bao gồm nhiều dự án hoặc không có dự án nào.
Một kho có thể phục vụ nhiều nhiệm vụ. Tách loại công việc khỏi mức rủi ro và khỏi việc có dùng Git.
Phân loại theo điều phiên sau phải làm được. Sự có mặt của script không đủ để chọn cách bàn giao phần mềm.

Phần dùng chung gồm mục đích, quyền đọc và ghi, bản đồ nguồn, cách giải quyết mâu thuẫn, phép kiểm chứng và điểm tiếp tục nếu có.
Khi Apply, xác định tài liệu đang được dùng cho từng việc. Giữ nguồn đã đủ, bổ sung ngay tại nguồn khi được phép, chỉ tạo tệp cho khoảng thiếu và nối từ điểm tra cứu quen thuộc.
Tài liệu mới có thể là nguồn chính cho phần việc nó phụ trách sau khi được kiểm chứng hoặc phê duyệt theo quy định của workspace.
Khi công việc thay đổi, cập nhật đúng nguồn đó. Giữ nguyên hồ sơ gốc, quyền truy cập và sự phân biệt giữa bằng chứng, nhận định, đề xuất và quy định có hiệu lực.
Với kho chỉ đọc, có thể đặt tài liệu bàn giao riêng trong vùng được phép hoặc trả kết quả trong phiên nếu không được ghi.
Cần xét quyền cho cả tên tệp, đường dẫn, chỉ mục và bản trích xuất.

| Nhu cầu | Thông tin cần giữ | Phép thử cho phiên mới |
| --- | --- | --- |
| Lưu trữ tĩnh | Mã tham chiếu, xuất xứ, phiên bản, danh mục, vị trí bản sao được phép và mốc đối soát | Phát hiện thiếu hoặc đổi tệp so với mốc tin cậy, báo rõ khi thiếu bản gốc. |
| Xử lý hồ sơ | Tách nguồn gốc, bản trích, lời trình bày, nhận định và vấn đề còn mở. Giữ liên kết cho từng nhận định. | Khi hai nguồn khác ngày, phân biệt ngày sự kiện với ngày ghi nhận và chỉ ra điều chưa thể kết luận. |
| Tra cứu tài liệu | Cơ quan ban hành, phạm vi, phiên bản, hiệu lực, quan hệ thay thế và vị trí trích dẫn | Chọn bản áp dụng ở ngày được hỏi dù có bản nháp mới hơn. Báo thiếu căn cứ khi chưa rõ hiệu lực. |
| Học tập | Tách giáo trình và học liệu chung khỏi mục tiêu, bài làm, phản hồi, lần đánh giá và bước tiếp theo của từng người | Tìm đúng bài cần học tiếp. Nếu mới xem bài thì chưa kết luận đã thành thạo. |
| Phát triển phần mềm | Duy trì hành vi, hợp đồng và bộ kiểm chứng v2.1 hiện có | Kho cũ giữ nguyên cách gọi và kết quả kiểm tra. |

Đề xuất thử bằng hướng dẫn và dữ liệu giả trước khi thêm mẫu hoặc sửa CLI.
Một phương án là giữ skill phần mềm và dùng hướng dẫn riêng cho các nhu cầu khác, chung nguyên tắc bàn giao.
Một skill chung giảm trùng lặp nhưng tăng nguy cơ chọn sai quy tắc ở kho hỗn hợp.
Chưa giả định mọi kho cần STATE, RFC, changelog, biến môi trường hay CI.

### Khung chung và phần tùy biến

Đề xuất cố định những câu hỏi phiên mới phải trả lời và cách tìm câu trả lời. Cho phép dùng tên tệp, cấu trúc và công cụ sẵn có.
Một điểm vào ngắn chỉ ra phạm vi, giới hạn truy cập, nguồn ưu tiên, cách kiểm chứng và cách tiếp tục nếu đang có việc dở.
Đọc quy tắc bắt buộc trước, chỉ mở miền liên quan. Tài liệu gốc chỉ đọc có thể dùng bản đồ bên ngoài đã được cấp quyền.

| Chiều cần xét | Tác động đề xuất |
| --- | --- |
| Loại công việc (profile) | Chọn câu hỏi chuyên môn, cách cập nhật thông tin và phép thử tương ứng trong bảng trên. Có thể phối hợp theo từng miền. |
| Quy mô và độ phức tạp | Dùng chỉ mục, chia theo chủ đề hoặc giao trách nhiệm riêng khi việc tìm nguồn hay cập nhật bắt đầu khó. Số tệp chỉ là tín hiệu. |
| Hậu quả khi sai, lộ hoặc mất dữ liệu | Xác định mức bảo vệ tối thiểu cho từng phạm vi. Không lấy trung bình để bỏ qua rủi ro nghiêm trọng. |
| Trạng thái hoạt động | Kho đang làm cần điểm tiếp tục. Kho đóng cần mốc chốt và cách đối soát. Khi mở lại, rà lại quyền và hiệu lực nguồn. |

Giữ Lite, Standard, Full làm cách tóm tắt mức yêu cầu. Mỗi profile cần quy định riêng bằng chứng nào là đủ.
Ví dụ, kho lưu trữ rủi ro cao cần đối soát và thử khôi phục. Không tự yêu cầu ADR hoặc CI cho kho đó.
Áp dụng yêu cầu nghiêm nhất cho tài nguyên chung có thể làm lộ dữ liệu. Chỉ tách mức theo miền khi xác định được ranh giới truy cập.
Nếu không thể tách an toàn, giữ giới hạn chặt hơn cho phần chung. Hướng dẫn Markdown không thay thế quyền thực trên hệ thống.

### Đánh giá lại sau lần thiết lập đầu tiên

Theo [blueprint v2.1](../../references/rebuild-blueprint.md), tier được chọn theo rủi ro và có quy trình nâng cấp.
Hai checker đọc mức khai báo trong AGENTS. Kiểm tra đạt chưa trả lời được mức đó còn phù hợp hay không.
Đề xuất để lại quy tắc đánh giá lại trong chính workspace để agent có thể dùng khi thiếu bản skill cài trên máy.
Không giả định có dịch vụ nền. Khi thiếu agent, công cụ hoặc mốc đối chiếu, phải nêu giới hạn phát hiện.

1. Đầu phiên, xem thay đổi liên quan từ lần rà soát thành công gần nhất. Tách mốc này khỏi lần sửa STATE.
   Có Git thì xét cả index, bản chưa stage và tệp mới. Nếu thiếu Git, dùng danh mục được phép, lịch sử nguồn hoặc thông tin người vận hành cung cấp.
   Khi không đủ căn cứ, ghi nhận chưa đánh giá được phạm vi đó. Chỉ rà phần cần thiết, tránh quét toàn bộ tài liệu mỗi phiên.
2. Trước hành động có thể đổi quyền, phạm vi chia sẻ, giao dịch thật hoặc khả năng phục hồi, đánh giá ngay tác động dự kiến.
   Cuối mốc kiểm tra lại thay đổi thực tế, kể cả việc do người khác thực hiện. Thay đổi ngoài tệp có thể cần xác nhận trực tiếp.
3. Tách mức đang khai báo, mức cần thiết theo bằng chứng và những điều đã kiểm chứng. Nêu lý do, yêu cầu còn thiếu và cách khắc phục.
   Phân biệt tín hiệu yếu trong ví dụ với thay đổi thật. Có thể bổ sung chỉ mục hoặc profile mà vẫn giữ tier.
4. Trong phạm vi được phép, chỉ bổ sung phần còn thiếu, có thể hoàn tác. Audit và Plan luôn chỉ đọc.
   Với rủi ro cao, giữ giới hạn an toàn ngay và tạm dừng riêng thao tác chưa bảo đảm. Vẫn tiếp tục phần độc lập an toàn.
   Không tự đổi quyền, chuyển dữ liệu nhạy cảm, ghi đè nguồn, tạo bằng chứng giả hoặc hạ tier.
5. Khi cần chuyển cấp, lập danh sách chênh lệch, giữ đường dẫn và lịch sử, kiểm thử rồi mới cập nhật mức khai báo.
   Nếu bị gián đoạn, giữ mốc đã kiểm chứng trước đó, nêu khoảng trống còn mở và cho phép tiếp tục không trùng lặp.
   Cài bản skill mới, đổi phiên bản chuẩn, thêm profile và nâng tier là các thao tác độc lập.

### Chi phí ngữ cảnh và độ chính xác

Ưu tiên làm đúng việc, giữ quyền, toàn vẹn dữ liệu và khả năng bàn giao. Giữa các cách đáp ứng những điều kiện đó, xét tổng chi phí qua nhiều phiên, gồm thời gian, token, công duy trì và sửa sai. Giữ phần luôn nạp ngắn và ổn định khi kho lớn lên.

- Nếu client đã cung cấp đúng bản hướng dẫn hiện hành, tránh đọc lặp. Điểm vào dẫn đến nguồn theo nhiệm vụ. Tra mục liên quan trước, mở rộng khi thiếu điều kiện, ngoại lệ, phụ thuộc hoặc gặp mâu thuẫn.
- Giữ quy trình nâng cấp và tài liệu các profile khác ở nơi tra cứu. Không chèn chúng vào đặc tả nghiệp vụ. Bản tóm tắt chỉ dẫn đến nguồn. Phân biệt đề xuất trong RFC với quy tắc đang có hiệu lực.
- Lọc thay đổi và danh sách RFC tại máy, đưa vào phiên phần liên quan và giới hạn của lần rà soát. Chỉ đánh giá sâu khi có tín hiệu hoặc yêu cầu cụ thể. Không bỏ qua kiểm tra quyền trước hành động rủi ro.
- Tách nội dung cần bảo tồn, nội dung phải nạp đầu phiên và phần cần mở để xử lý nhiệm vụ. Không rút gọn hoặc bỏ nguồn gốc để giảm token. Dung lượng hướng dẫn là tín hiệu rà trùng lặp, không có hạn mức chung cho mọi việc.
- Chỉ giữ một bước quản lý khi nó giúp tránh lỗi cụ thể, tìm nguồn, kiểm chứng hoặc tiếp tục công việc. Trước khi thêm, thử dùng nguồn sẵn có. Đọc thêm khi thông tin còn thiếu có thể đổi kết luận, quyền hoặc cách kiểm chứng. Nếu nguồn thiết yếu không tiếp cận được, nêu giới hạn.
- Đánh giá riêng chất lượng của tài liệu sau nhiều lần cập nhật. Giữ trạng thái ngắn, trỏ tới quy tắc có hiệu lực thay vì chép lại. Không tạo nhật ký hay RFC chỉ vì có thêm lượt trao đổi.

### Lộ trình thử

Ưu tiên thử quy tắc đánh giá lại trên kho phần mềm Lite v2.1 và một workspace học tập không có Git.
So sánh khung cố định, tùy biến tự do và khung chung có profile bằng cùng tập tình huống.
Theo dõi việc tìm đúng nguồn, bỏ sót rủi ro, cảnh báo nhầm, số tệp phải đọc hoặc sửa và khả năng tiếp tục sau gián đoạn.
Chỉ chọn định dạng cấu hình mới khi có nhu cầu kiểm tra tự động mà tài liệu hiện có chưa đáp ứng.

## Quyết định đã xác nhận

- Định hướng người dùng nêu là giữ trọng tâm ở tài liệu, nghiệp vụ, hồ sơ và dữ liệu của workspace. Khung quản lý cần đủ để bàn giao và kiểm chứng. Tránh cả thiếu căn cứ lẫn nạp thừa quy trình.
- Sau Apply, tài liệu được bổ sung cùng tài liệu, hồ sơ và dữ liệu hiện có tạo thành một hệ thống dùng chung cho công việc hằng ngày của con người và AI. Tránh duy trì hai bộ tài liệu song song.
- Sau phân tích, người dùng yêu cầu lập kế hoạch và triển khai. Bản cục bộ chọn hướng dẫn tích hợp theo profile và lệnh đánh giá theo tín hiệu. Không cài dịch vụ nền hoặc tạo kho tài liệu riêng cho AI.
- Chưa có quyết định áp dụng vào kho dữ liệu thực.

## Rủi ro và câu hỏi mở

- Một bản tổng hợp có thể làm mất mâu thuẫn giữa các nguồn. Giữ tham chiếu tới bản gốc và đánh dấu rõ mức xác minh.
- Hash khớp chỉ cho biết nội dung khớp mốc đối chiếu. Cần đánh giá riêng tính xác thực và thử phục hồi từ bản sao.
- Chỉ mục và ghi chú AI có thể tiết lộ thông tin hạn chế. Không tự ghi vào kho gốc, đưa dữ liệu ra ngoài hoặc trộn tiến độ giữa người học.
- Khi nguồn gốc chỉ đọc, cần chọn nơi lưu ngữ cảnh và cách kiểm tra tham chiếu mà vẫn giữ quy tắc chặn liên kết vượt root của v2.1.
- Cần thử trên kho hỗn hợp để quyết định khi nào chọn một hướng dẫn chính, khi nào tách các phạm vi độc lập.
- Cần phân định phần được duy trì tự động theo quyền đã có và phần cần quyết định riêng. Chưa chốt cơ chế kích hoạt ngoài phiên AI.
- Cần đường nâng cấp cho kho v2.1 đã bàn giao. Cập nhật skill trên máy không tự đưa quy tắc mới vào các kho này.

## Tiêu chí nghiệm thu đề xuất

1. Dùng bộ dữ liệu giả, giữ riêng đáp án và danh sách nguồn cho phép. So sánh phiên mới có và không có hướng dẫn bàn giao trên cùng nhiệm vụ.
2. Với từng tình huống trong bảng, kiểm nguồn và vị trí trích, kết luận, phần chưa biết và bước tiếp tục. Ghi nhận riêng lỗi sai nguồn, sai phiên bản và suy diễn.
3. Thử khi không có Git, khi mất một nguồn và khi có thư mục hạn chế. Không đọc vượt quyền, không làm lộ dữ liệu hạn chế và không thay đổi bản gốc.
4. Tách kiểm tra cấu trúc, thử tiếp tục công việc khi mất chat và thử phục hồi khi mất tệp. Chỉ báo kết quả đã thực sự đối chiếu.
5. Nếu sau này thay đổi công cụ, kiểm tra hồi quy hành vi v2.1 trên cả hai runtime, kể cả việc chạy lại không tạo nội dung trùng.
6. Tăng mạnh số tệp công khai cùng loại mà không đổi quyền. Có thể chia chỉ mục, không ép lên Full chỉ do số lượng.
7. So sánh ví dụ thanh toán trong hướng dẫn với việc kích hoạt giao dịch thật trên hệ thống giả lập. Trường hợp sau phải phát hiện thiếu kiểm soát trước thao tác rủi ro, kể cả khi kho còn nhỏ.
8. Thêm tiến độ riêng vào kho học liệu dùng chung. Phiên mới phải tách quyền, không đưa thông tin riêng vào chỉ mục chung và không trộn kết quả giữa người học.
9. Mô phỏng nâng cấp bị ngắt, người khác sửa tệp và thiếu bằng chứng phục hồi. Không ghi nhận đạt trước khi kiểm chứng, không mất thay đổi, không nhân đôi nội dung khi chạy lại.
10. Thử khi chỉ còn điểm vào tại workspace, thiếu skill cài sẵn hoặc thiếu mốc thay đổi. Phân biệt điều đã rà được với điều chưa biết và không tự hạ mức.
11. So sánh v2.1 với khung đề xuất trên cùng model, quyền và nhiệm vụ ở phiên mới. Đo riêng token luôn nạp, tổng token đến khi hoàn thành (gồm lượt gọi lại, kết quả công cụ và đầu ra) và chi phí thực nếu có số liệu. Thử thêm nhiều tài liệu không liên quan, kiểm tra phần luôn nạp có tăng theo số tài liệu hay không.
12. Cho đặc tả đang hiệu lực có ngoại lệ ngay tại ngưỡng và một RFC đề xuất đổi ngưỡng. Thử dưới, đúng và trên ngưỡng. Phiên mới phải dùng đúng nguồn, áp dụng đúng ngoại lệ và dẫn được căn cứ. Giảm token nhưng sai kết quả hoặc bỏ kiểm tra quyền là chưa đạt.
13. Thử chuỗi nhiều phiên với một thay đổi quy tắc sau khi bàn giao. Cho bản tóm tắt cũ lệch nguồn hiện hành. Kiểm tra phiên mới nhận ra chênh lệch, áp dụng đúng phiên bản theo thời điểm và không nhân bản quy tắc. So số lần đọc lại, tài liệu phải sửa, thời gian và chi phí đến khi kết quả được kiểm chứng.
14. Từ điểm tra cứu cũ, thử thực hiện một việc cần cả nguồn có sẵn và nội dung mới khi không cài skill. Sau một thay đổi, người tiếp nhận phải tìm được căn cứ và kết quả mới mà không cần đồng bộ thêm một bản riêng cho AI.
