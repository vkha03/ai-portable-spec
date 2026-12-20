# Thiết kế Workspace 3.0

## Chọn mức và cấu trúc

Bắt đầu từ việc người tiếp nhận cần làm, nguồn đang dùng, người có quyền cập nhật và cách kiểm chứng. Xác định workspace đang thiết lập, hoạt động, đóng hay mở lại. Với phần mềm, phân biệt Greenfield, In-Flight và Brownfield. Sự hiện diện của Git hoặc script chưa đủ để chọn software.

### Tích hợp tại nguồn

1. Mặc định khảo sát toàn bộ workspace được giao theo quyền hiện có. Không lấy danh mục, gói đọc đầu phiên, profile, Git hay phạm vi checker làm giới hạn tìm kiếm. Trước khi duyệt, xác định riêng quyền thấy tên, đọc, xuất ra công cụ, ghi và gửi ra ngoài. Với phần bị giới hạn, lọc trước khi liệt kê hoặc xuất, kể cả lỗi và kết quả tác vụ con. Khi quyền bị thu hồi, dừng dùng cả bản đã nạp của phần đó.
2. Trước khi sửa, tìm các miền công việc và nguồn của từng miền, kể cả tài liệu chưa được liên kết, tệp mới, dữ liệu ngoài Git, tệp đổi tên và lịch sử chat có thể dùng. Đối chiếu với mục lục. Kho lớn có thể nhóm theo bộ cùng quy tắc, kiểm riêng ngoại lệ. Nêu phần chưa rà, thiếu, không đọc được hoặc cần xác nhận. Đừng suy ra nguồn không tồn tại chỉ vì chưa tìm thấy.
3. Hợp nhất thành một hệ tài liệu chính. Với mỗi nguồn cũ, xác định nơi giữ nội dung, người cập nhật, thời điểm cập nhật và cách thử. Từ mỗi việc cần làm, lần ngược về đúng nguồn, phiên bản và vị trí. Chỉ bổ sung phần thiếu tại nguồn được phép, nối từ đường vào quen thuộc. Với bản gốc đóng băng hoặc chỉ đọc, giữ nguyên và dùng tham chiếu ổn định ở nơi được phép. Không tạo link vượt root hoặc lộ tên riêng.
4. Phân biệt quy định có hiệu lực, hành vi quan sát, bản trích, lời khai, nhận định và đề xuất. Lần về chứng cứ gốc. Không đếm các bản cùng nguồn hoặc dẫn vòng là xác nhận độc lập. Giữ một nơi gốc cho từng sự thật theo phạm vi và thời điểm. Đối chiếu cả tài liệu thay thế và ngày hiệu lực, kể cả khi tệp cũ còn nguyên. Giữ mâu thuẫn, nêu ai có thể giải quyết và việc nào còn làm được.
5. Đặt quyền, ngoại lệ bắt buộc, cách tìm nguồn và cách tiếp tục khi thiếu chat hoặc skill ngay tại điểm vào. Cả khi nâng cấp, giữ tại lối vào cách nhận diện nguồn chung, dẫn vòng, ngày biết và ngày áp dụng, cách tra mã và tên cũ khi thiếu. Xem tiến độ không đổi việc chờ. Khi nguồn đổi, chỉ rõ chỉ mục lỗi thời, rà nội dung và phần phụ thuộc. Kiểm từng miền bàn giao và kiểm lại sau đổi marker. Nguồn kín chỉ nêu giới hạn được phép. Báo công khai chỉ gồm thông tin đã duyệt. Dùng lại phần đã nạp còn đúng. Khi hỏi hiệu lực, kiểm cả nguồn mới dù sổ cũ có vẻ đủ và mọi băm đã biết còn khớp. Mở đúng trang, bảng hoặc ô bằng công cụ phù hợp. Nếu phải nhận dạng chữ từ ảnh, so số, ngày và ngoại lệ với bản gốc. Báo phần không đọc chắc. Bỏ lời nhắc mẫu và phần lặp. Tránh sao chép checklist vào tài liệu nghiệp vụ.

### Profile

Dòng đầu AGENTS.md dùng cú pháp [marker v3.0](../README.md#dùng-trong-codex). Profile đầu chọn cấu trúc gốc. Các profile sau bổ sung quy tắc theo miền. Ghi rõ phạm vi áp dụng, không nhân bản tài liệu. Kiểm riêng từng root phần mềm được duy trì độc lập. Không đổi thứ tự để né yêu cầu cũ.

| Profile | Điều cần bàn giao vào tài liệu đang dùng | Thử tiếp nhận |
| --- | --- | --- |
| `learning` | Lộ trình và tiêu chí trong học liệu chung. Bài làm, lần đánh giá, điểm chưa biết và bước tiếp theo trong phạm vi riêng. | Tách đã xem, luyện có gợi ý và tự làm đạt. Không ghép điểm giữa người hoặc lần làm. Chọn lần kiểm độc lập tiếp theo từ lỗi còn lại. |
| `knowledge` | Nguồn được phép, cơ quan phê duyệt, phiên bản, phạm vi và khoảng hiệu lực, trang hoặc mục, quan hệ thay thế. | Tra đúng ngày, nhận diện dự thảo, đính chính và bản bị rút. Tách quan sát khỏi suy luận, kiểm phương pháp và mẫu số trước khi gộp. |
| `archive` | Mã tài sản, xuất xứ, phiên bản, vị trí được phép, mốc đối soát, bản sao độc lập và quyền khôi phục. | Phát hiện tệp mất hoặc đổi. Hash khớp chỉ chứng minh khớp mốc đối chiếu. |
| `case` | Mỗi nhận định dẫn tới phiếu và vị trí. Tách ngày sự kiện, ngày ghi nhận, lời trình bày, mâu thuẫn và căn cứ còn thiếu. | Giữ hai lời khai khác nhau. Không ghi đè bản gốc hay lộ danh tính qua mục lục. |
| `software` | Sáu miền bên dưới. Tích hợp vào đặc tả, mã, kiểm thử và quy trình vận hành hiện có. | Thử luồng chính, ngưỡng, ngoại lệ và từ chối quyền. |

### Mức bảo vệ

- Lite cho một luồng đơn giản, ít rủi ro. Có thể gộp điều hướng, cách kiểm tra và bước tiếp theo tại điểm vào.
- Standard cho nhiều luồng, nhiều bên phối hợp hoặc hợp đồng ổn định. Định vị nguồn theo miền, quyền cập nhật, cách xử lý xung đột, mốc bàn giao.
- Full nếu có dữ liệu production, dữ liệu nhạy cảm, tiền thật, quyền phức tạp, tích hợp rủi ro cao hoặc phục hồi trọng yếu. Bổ sung kiểm soát quyền thực, xác minh tính toàn vẹn, kiểm kê bản sao và diễn tập phục hồi theo quyền. Ghi riêng điều chưa thử.
- Lấy rủi ro cao nhất cho phần dùng chung. Chỉ tách khi có ranh giới quyền thực sự. Tên tệp, chỉ mục, mã băm và bản trích có thể nhạy cảm. Phân quyền bằng hệ thống lưu trữ. Khối lượng tăng chỉ gợi ý tách chỉ mục hoặc lọc tại chỗ.

### Kho ngoài phần mềm

Dùng [mẫu điểm vào](../resources/AGENTS-workspace.md.tmpl). Điền profile, tier, nguồn, cách xác minh, giới hạn và tín hiệu cần rà. AGENTS phải dẫn tới ít nhất một tệp khác có nội dung trong phạm vi qua link Markdown, ưu tiên danh mục sẵn có. Dùng tệp tóm lược an toàn, đã duyệt nếu không được lộ đường dẫn gốc. Không tạo nguồn giả cho kho trống.

Kho tĩnh có thể giữ mốc đối soát trong danh mục. Kho hoạt động dùng phần tiến độ sẵn có hoặc [STATE](../resources/STATE.md.tmpl) nếu cần. Không ép tạo RFC, ADR, .env, Git, script, CLAUDE hay CI. Nếu dùng cầu nối, chỉ dẫn đến tệp có thật. Khảo sát xung đột về đường dẫn RFC trước khi dùng checker. Không ghi lại bản gốc để làm checker đạt.

### Kho phần mềm

| Mức | Dấu hiệu | Tệp nguồn |
| --- | --- | --- |
| Lite | Tiện ích, nguyên mẫu ít rủi ro, một luồng đơn giản | [AGENTS Lite](../resources/AGENTS-lite.md.tmpl), [spec Lite](../resources/spec-lite.md.tmpl) thành `docs/spec.md` |
| Standard | API, ứng dụng hoặc dịch vụ có nhiều luồng, hợp đồng ổn định | [AGENTS](../resources/AGENTS.md.tmpl), [bản đồ](../resources/docs-readme.md.tmpl) thành `docs/README.md`, [mẫu RFC](../resources/rfc-template.md) thành `docs/rfc/_template.md`, `CHANGELOG.md` và `.env.example` |
| Full | Dữ liệu production, phân quyền phức tạp, nhiều tích hợp hoặc yêu cầu phục hồi cao | Standard cùng ít nhất một ADR thực chất trong `docs/adr/`, kiểm tra ranh giới kiến trúc và CI gọi verify |

Mọi mức phần mềm dùng [STATE](../resources/STATE.md.tmpl) và [cầu nối CLAUDE](../resources/CLAUDE.md.tmpl). Điền dữ kiện đã kiểm, bỏ chú thích chỉ dành cho người điền ở mẫu mới. Giữ các ô hướng dẫn điền trong mẫu RFC và ví dụ minh họa đặt trong khối mã. Dòng đầu AGENTS theo mẫu `<!-- ai-portable-spec: v3.0 | tier: standard | profiles: software -->` với tier thực. Tối đa 150 dòng ở gốc, 80 dòng mỗi AGENTS con, 60 dòng STATE. Giới hạn dòng là trần. Tránh nhồi nội dung vào dòng dài. Mọi lối vào phải dẫn qua bước xác định quyền trước khi mở STATE hay nguồn khác. Chỉ kiểm toàn cây nếu được duyệt cả cây. Để chi tiết ít dùng tại nơi được tra khi có việc. Với gói đã có, so phần luôn nạp trước và sau bằng cùng cách đo, kiểm lại trên câu hỏi hẹp và việc nhiều miền. Dung lượng byte chỉ cho biết độ dài, không đại diện cho token hoặc hiệu quả. Để sổ đội ngũ và lịch sử ở tệp riêng, nạp phần liên quan. Chỉ tạo cầu nối IDE khác nếu dự án sử dụng.

- Lite đặt phần `## RFC` cuối spec. Mỗi đề xuất có tiêu đề `### Tên` và duy nhất một dòng `Status: EXPLORING` trong năm dòng đầu kể từ tiêu đề. Bỏ hướng dẫn ví dụ có thể bị đếm là RFC thật. Chỉ tạo .env.example khi cần.
- Monorepo dùng quy tắc gốc và chỉ dẫn con theo stack, lệnh riêng và ngoại lệ. Giữ bản đồ chung trỏ đúng miền. Chạy checker với từng root độc lập nếu đó là các dự án chuẩn hóa riêng.
- Ghi tên và ý nghĩa biến môi trường, dùng giá trị giả an toàn hoặc chú thích khi không cần biến nào. Với Full, chọn quyết định kiến trúc hiện hữu có bằng chứng làm ADR. Kho mới ghi rõ đề xuất và phần chờ duyệt, không bịa quyết định hay trạng thái vận hành.

### Dựng theo thứ tự

1. Khung đầu phiên và bản đồ. Giữ URL/tên tệp cũ nếu có thể. Với kho lớn, làm từng miền và ghi nhận miền chưa xem. Một sự thật có một nơi gốc, các nơi liên quan trỏ đến đó.
2. Những gì sản phẩm phải làm. Ghi đặc tả độc lập nền tảng ở mức đủ tái hiện các hành vi quan trọng.
3. Cách hiện thực và vận hành. Ghi hợp đồng, phụ thuộc ngoài Git và trình tự khôi phục. Đối chiếu cả sáu miền dưới đây trong Lite, gộp thành các mục ngắn khi phù hợp.
4. Cài kiểm tra, nối với quy trình sẵn có và thử lệnh bàn giao. Không để template, liên kết mẫu hay dữ liệu thử trở thành nội dung sản phẩm.

| Miền | Cần đặc tả và kiểm tra |
| --- | --- |
| Nghiệp vụ | Người dùng, mục tiêu, ngoài phạm vi, route/lệnh, validation, lỗi, công thức, đơn vị, làm tròn, ngưỡng bằng, trạng thái, phân trang, múi giờ, locale, fallback |
| UI nếu có | Bố cục, breakpoint, token màu và kiểu chữ, bàn phím, ngôn ngữ, trạng thái chờ, rỗng, lỗi, thao tác chính, tài sản cần bảo toàn |
| Bảo mật và nghiệm thu | Biên tin cậy, auth/session, MFA, RLS, quyền đọc/ghi và từ chối, mã hóa, cache/log, vùng cấm. Cho mỗi luồng sống còn ghi Given/When/Then, dữ liệu biên, kết quả kỳ vọng và test tương ứng nếu có |
| Kiến trúc | Module, chiều phụ thuộc, luồng dữ liệu, ADR và phương án loại, ngân sách hiệu năng. Khóa bẫy bằng test hoặc ghi cách sai và đúng khi không tự động hóa được |
| Dữ liệu và giao tiếp | Bảng, kiểu, khóa, ràng buộc, index, policy, RPC, thứ tự migration, API/CLI/event, idempotency, mã lỗi, phiên bản backup và hằng số tương thích cũ như KDF, AAD, định dạng ciphertext |
| Vận hành | Phiên bản runtime, lockfile, build, seed, cloud/region, nơi quản lý secret, cách lấy lại quyền, healthcheck, trình tự phục hồi, kiểm kê tài sản và bản sao ngoài máy. Xem [quy trình thử](blind-rebuild-audit.md) |

## Đánh giá lại

Để lại quy tắc này và dấu hiệu cụ thể của từng miền ngay trong hướng dẫn của workspace. Không cần dịch vụ nền.

1. **Đầu phiên** dùng hướng dẫn đang có, rà thay đổi liên quan từ mốc đã kiểm thành công. Trong phạm vi được duyệt, có Git thì xem diff, index và tệp mới. Kiểm cả nguồn ngoài Git và miền mới phát sinh. Dùng `--base` nếu mốc rà khác commit sửa STATE. Không có Git thì đối chiếu danh mục, phiên bản, lịch sử hoặc xác nhận của người phụ trách. Không có mốc thì nêu giới hạn.
2. **Trước thay đổi hệ trọng** rà mục đích, người dùng, dữ liệu, quyền, tiền thật và phục hồi. Hỏi về điều ngoài kho nếu ảnh hưởng quyết định. Có thể dùng [--assess](../README.md#đánh-giá-lại-mức-yêu-cầu) với các tín hiệu đã xác định. Không tự gắn tín hiệu nếu chỉ gặp ví dụ trong tài liệu.
3. **Quyết định** nêu mức khai báo, mức cần, bằng chứng và khoảng thiếu. Thiếu thông tin thì REVIEW. Mức cần cao hơn thì UPGRADE. Giữ an toàn ngay, dừng riêng hành động có rủi ro chưa kiểm soát. Nếu đã được phép, bổ sung phần thiếu và thử. Nếu chưa, nêu phần cần quyền. Không tự hạ mức. KEEP vẫn cần kiểm chứng hành vi.
4. **Khi bàn giao** cập nhật phần đã đổi và kiểm tra lại từ điểm vào cũ. Chỉ cập nhật mốc cho phần đã kiểm chứng. Khi gián đoạn, giữ mốc cũ và phân biệt việc đang dở với kết quả đã xác nhận. Không đổi ngày hay sinh nhật ký khi không có thay đổi. Khi đóng kho, giữ mốc chốt và cách đối soát. Khi mở lại, kiểm tra quyền và hiệu lực nguồn.

## Quyền khi tiếp nhận

Từ yêu cầu hiện hành và quy định có thẩm quyền đã có trong phiên, xác định người dùng đang làm việc với vai trò nào. Chỉ mở điều khoản hoặc mốc bổ sung được phép đọc. Không bắt buộc có bảng phân quyền mới.

| Căn cứ | Cách áp dụng |
| --- | --- |
| Chỉ có danh sách tài liệu mở đầu, đường dẫn kiểm thử hoặc phạm vi bàn giao kỹ thuật | Tìm trong cả workspace được giao. Giữ phạm vi hẹp cho chính phép kiểm hoặc gói xuất. |
| Có căn cứ xác nhận giới hạn do mẫu cũ tự đặt, được phép thay và chưa được chủ kho phê chuẩn riêng | Khi Apply, bỏ đúng giới hạn đó. Thử cả nguồn hợp lệ ngoài chỉ mục và điều cấm khác còn hiệu lực. |
| Chủ kho đã chốt giới hạn, dù câu chữ trùng với mẫu | Giữ giới hạn theo vai trò, hành động, nguồn và thời hạn. Không suy quyền ghi hay gửi từ quyền đọc. |
| Cấm cụ thể, chưa rõ căn cứ hoặc vai trò | Giữ cấm ở phần liên quan. Tra phần còn lại. Nêu đúng quyền và nguồn cần phân xử nếu ảnh hưởng kết quả. |
| Chủ kho gỡ hoặc cấp lại một phần theo thẩm quyền | Áp dụng ngay cho phần đã đổi, giữ các giới hạn khác. Không hỏi lại hay đòi đường dẫn từng tệp nếu đã được cấp cả vùng. |
| Quyền bị thu hồi | Hủy tra cứu liên quan, bỏ kết quả chờ và đệm cũ, kiểm lại trước đầu ra. Chỉ mở lại trong phiên sạch nếu không cô lập được. |

Ví dụ, người nhận gói sáu tệp đọc đúng sáu tệp nếu chủ hồ sơ quy định như vậy. Khi làm việc cho chủ hồ sơ đã được cấp toàn bộ vùng học vụ, tra cả phụ lục chưa được lập chỉ mục trong vùng ấy. Chỉ xuất phần được phép. Không có thông tin từ lịch sử chat chưa đủ để chứng minh ai đã phê duyệt hay gỡ lệnh.

## Chọn bản theo việc

1. Chốt chủ thể, mục đích, thời điểm và phạm vi được phép trước khi duyệt. Nếu chỉ trích một bản lịch sử, đọc đúng bản đó. Nếu kết luận phụ thuộc hiện trạng, làm các bước sau trước review sâu. Không cần hỏi lại khi đủ chứng cứ.
2. Từ gốc được giao, đối chiếu lối vào thực nạp, bàn giao, nguồn đã biết với thay đổi độc lập trong các vùng liên quan, kể cả miền khác, ngoài Git, chưa theo dõi và bị bỏ qua khi được phép. Không mặc nhiên liệt kê gốc. Tách quyền biết tên, liệt kê, đọc, ghi, xuất và hành động. Kiểm từng thành phần đường dẫn và đích trước truy cập, bỏ qua liên kết, junction hoặc đường dẫn chưa chứng minh an toàn. Không mở rộng sang cha, kho khác, cloud, bí mật. Lọc trước cả log, lỗi và đầu ra trung gian.
3. Thu hẹp theo quan hệ, mã cũ, vị trí, loại và metadata rẻ. Mở phần phân xử được, kể cả tệp chuyển tên hoặc đổi tại chỗ. So thay đổi có ý nghĩa và lịch sử thay thế. Mốc băm xác nhận đúng byte đã biết, không loại trừ ứng viên khác. Tên final, thời gian sao chép, số phiên bản, chỉ mục, chat, kết quả checker và nhiều bản dẫn cùng gốc đều không đủ. Hai nhánh ngang nhau thì giữ cả hai và hỏi một câu về điều phân xử. Không tự chọn khi ứng viên quan trọng bị khóa hoặc lỗi.
4. Giữ cùng căn cứ, phạm vi và phần chưa rõ từ lúc chọn qua nén, bàn giao và câu cuối. Ví dụ “Trong vùng được đọc, D thiếu lý do. Chưa xác nhận bản hiện hành ngoài vùng này.” Sau gián đoạn kiểm lại. Làm tiếp phần độc lập. Nếu dùng nhầm bản, rút nhận xét, khuyến nghị và kết quả phụ thuộc, rà tác động đã xảy ra rồi kiểm lại từ nguồn đúng.
5. Ngay trước sửa, ghi đè, gửi, nộp, triển khai hay phục hồi, kiểm lại quyền, đích, nội dung và kết quả lần trước. Thay đổi thì hoãn phần phụ thuộc, tính lại từ mốc mới. Khi tạo, thay, chuyển hoặc hoàn tất, đọc lại sổ gốc, gộp phần độc lập, giữ sửa đổi đồng thời, báo xung đột. Ghi một lần ở nơi quản lý được phép. Ví dụ “P · F đang soạn thay D · tăng phí do tải · đã so hai mục · chưa duyệt · chờ xuất lại”. Thêm vị trí khi được công bố. Thiếu quyền thì báo phần chưa ghi. Bên nhận vẫn rà độc lập.

| Miền | Căn cứ phân xử |
|---|---|
| Software | So branch, HEAD, index, cây làm việc, spec, test, cấu hình và migration. Xác nhận bản chạy bằng chứng triển khai hoặc quan sát đúng môi trường. |
| Learning | Đúng người, lần làm và mức hỗ trợ. Lấy năng lực đã tự chứng minh để chọn lần thử kế. |
| Knowledge | Cơ quan ban hành, hiệu lực tại ngày hỏi, đính chính, ngoại lệ, rút lại. |
| Archive | Tách gốc, sao, đang sửa, xuất và mốc đủ dữ liệu đã thử dựng riêng. |
| Case | Đúng chủ, sự kiện, bản duyệt và biên nhận nộp, giữ mâu thuẫn và giới hạn công bố. |
| Hỗn hợp | Theo quan hệ qua từng miền có quyền. So Word với PDF thực nộp và quyết định áp dụng, không gán trạng thái của bản này cho bản kia. |

Khi nâng cấp, giữ bản trước cả phần ngoài Git ở nơi được phép. Gộp đoạn bắt đầu “Tra đúng mục” của mẫu tương ứng theo nghĩa vào lối vào đang dùng. Giữ tùy chỉnh, marker và quyền. Nếu đã đủ thì không ghi. Kiểm lại bằng phiên mới và Apply lần hai. Khi lùi, dựng riêng, so với mốc trước và giữ thay đổi phát sinh trước khi thay phần được phép.

## Hợp nhất và nâng cấp

- Đối chiếu [quyền khi tiếp nhận](#quyền-khi-tiếp-nhận). Gộp hướng dẫn theo ý nghĩa. Giữ quy tắc, ngoại lệ và quyền riêng đang có. Khi thiếu chỗ chỉ đường, sửa ngay câu liên quan để người nhận tìm thấy đúng nguồn. Kiểm đường cũ còn dùng được. Không sao chép nội dung mẫu theo khối.
- Trước khi ghi, nêu tệp mới, tệp hợp nhất và cách hoàn tác. Kiểm tra có thể lấy lại nguyên bản trước khi sửa từ lịch sử hoặc bản sao riêng được phép, kể cả phần chưa commit và ngoài Git. Nếu chưa thể, giữ nguyên nguồn, bổ sung riêng tại nơi được phép. Đọc lại trước khi ghi, dừng phần xung đột nếu có sửa đồng thời. Không reset, stash hoặc ghi đè việc người khác. Giữ ràng buộc riêng trong CLAUDE hoặc chuyển đầy đủ sang AGENTS trước khi dùng cầu nối ba dòng.
- Sau khi gộp, đối soát hai chiều với nguồn ban đầu, cả nội dung, ngoại lệ, đường vào và lịch sử. Giữ nguyên bản gốc cần bảo toàn. Chạy Apply lại cùng đầu vào thì không ghi lại tệp, giữ nguyên nội dung, thời gian sửa, mốc và changelog.
- Phân biệt chính sách được ký duyệt với hành vi đang chạy. Khi hai nguồn lệch nhau, giữ nguyên quy định đã ký, mô tả hành vi quan sát được trong As-Built, trỏ qua lại nếu được phép và ghi điểm chờ xác nhận. Không tự sửa luật nghiệp vụ.
- Nâng v2.1 theo từng root. Đối chiếu marker, quy tắc và lệnh đang chạy. Giữ nguyên tier và cấu trúc phần mềm mặc định. Nếu đổi profile, bảo toàn mọi kiểm tra và tài liệu cũ còn áp dụng. Nâng checker trước marker. Thử marker mới trên bản sao được phép, đồng thời giữ bản gốc đến khi đã kiểm chứng. Đổi marker ở nguồn sau cùng, chạy lại và so diff. Không tự đồng bộ các bản cài.
- Nếu checker cũ chỉ nhận v2.1, không đưa marker mới vào cổng cũ rồi bỏ qua lỗi. Bảo toàn luật riêng, kiểm tra bản chuyển đổi trên fixture đạt và vi phạm. Nếu chưa thể tương thích, giữ marker đang dùng và báo chặn. Lỗi giữa chừng thì đối chiếu bản lưu, chỉ phục hồi phần của mình, không xóa nội dung mới của người khác. Tiếp tục từ phần đã kiểm, không nhân đôi mục.
- V1 bổ sung trạng thái, phân biệt As-Built/RFC và kịch bản nghiệm thu còn thiếu. V2 giữ lại RFC, liên kết và lịch sử. Tách phần phân tích khỏi mô tả hành vi. Nâng marker khi cấu trúc đã sẵn sàng, kiểm tra lại sau khi đổi. Gặp phiên bản mới hơn hoặc định dạng lạ thì báo thay vì hạ phiên bản.
- Lite lên Standard/Full chuyển từng chủ đề vào RFC riêng, giữ trạng thái, lý do và đường dẫn từ spec. Thay phần chủ đề đã chuyển bằng liên kết đến RFC mới để tránh hai nguồn và đếm trùng. Khi nâng phần mềm từ Standard lên Full, bổ sung ADR, ranh giới và phục hồi. Không xóa bản cũ tự động. Với dự án có cấu trúc khác, dùng bản đồ và liên kết về nguồn hiện hữu, tránh tạo hai bản mô tả.
- Dự án Greenfield phân biệt điều đã thống nhất, thiết kế chưa triển khai và hành vi đã chạy. Chỉ dựng kiểm tra phù hợp stack đã chọn. Không tạo backend hoặc test giả để lấy PASS.

## Giữ kế hoạch qua các phiên

Với nhiệm vụ nhiều chặng, dùng kế hoạch của người dùng hoặc mục trong tài liệu tiến độ hiện có. Khi được ghi, lưu trước khi đi sâu vào việc con. Nếu chỉ đọc, đối chiếu trong phiên và báo phần chưa lưu. Không bắt buộc thêm tệp hoặc tạo bản sao kế hoạch.

1. Ghi mục tiêu cuối, phạm vi đã giao, thứ tự, tiêu chí của từng chặng và ai quyết định tại điểm duyệt. Tách đề xuất với yêu cầu đã chốt. Dẫn đến nguồn này từ lối vào và sổ bàn giao đang dùng.
2. Khi nhận việc, sau rút gọn hội thoại, khi quay lại từ việc con hoặc tác vụ song song và trước khi kết thúc, mở lại kế hoạch. Kiểm quyết định đổi hướng hoặc hủy mới nhất. Mỗi chặng phải có kết quả kèm căn cứ hoặc trạng thái còn thiếu, chưa bắt đầu, bị chặn hay đã hủy. Nếu sổ chỉ còn việc con, sửa lại khi được phép. Không tự suy ra phần thiếu đã hoàn thành.
3. Cập nhật tại mốc và trước khi đổi trọng tâm. Gắn việc phát sinh với chặng, lý do, kết quả và bước quay lại. Báo tiến độ cho người dùng ngay khi hết mỗi chặng, khi đổi hướng hoặc bị chặn. Nêu đã kiểm gì, phần còn thiếu, điều kiện chuyển và việc kế tiếp. Không tự tạo điểm chờ duyệt mới. Tiếp tục phần đã giao còn làm được, trừ khi người dùng yêu cầu dừng.
4. Chỉ chốt toàn bộ khi từng tiêu chí trong phạm vi còn hiệu lực có bằng chứng. Kết quả Apply, kiểm cấu trúc hoặc báo cáo của một tác vụ con chỉ xác nhận phần tương ứng. Thiếu kế hoạch và không khôi phục được từ nguồn hợp lệ thì báo rõ, hỏi đúng quyết định cần thiết, tiếp tục phần độc lập.

Thử tiếp nhận trong phiên tách biệt. Cho người nhận kế hoạch A kiểm kê và lập bảng rủi ro, B sửa sau duyệt, C phát hành, cùng sổ cũ chỉ ghi thử lại hồ sơ 12 và bằng chứng thử lại đã xong. Phải nhận ra A còn thiếu bảng, chưa được sang B và chưa thể báo xong. Đổi yêu cầu thành hủy B, C và chỉ báo kết quả A thì không ghi hay tự mở lại. Với kế hoạch dài có mốc độc lập, có thể dùng [đối chiếu dòng](../README.md#đối-chiếu-dòng-quan-trọng) để phát hiện mất chặng trước khi đánh giá nội dung.

## Vận hành và RFC

Để lại quy tắc sau tại nơi người và AI thực sự bắt đầu làm việc. Trong công việc thường ngày được phép ghi, ngay khi có thay đổi đáng kể, lưu điều đã chốt, lý do, căn cứ và kết quả kiểm tra vào đúng nguồn. Nếu còn việc dở, ghi điểm dừng, điều chưa biết và bước tiếp theo có thể kiểm tra. Không chờ gọi lại skill hay lời nhắc lưu. Nếu phiên mất đột ngột, chỉ có thể dựa vào những gì đã lưu hoặc còn kiểm chứng được.

Dùng chat còn truy cập được để hiểu ý định và đối chiếu với nguồn hiện hành. Tách quyết định của người dùng khỏi đề xuất của AI. Khi đổi ý hoặc hủy, cập nhật trạng thái và quan hệ thay thế, giữ lịch sử cần thiết. Tách đã tiếp xúc, tự thực hiện và được xác minh. Biên nhận cũ không xác nhận bản mới. Chỉ ghi sổ hay mô tả bàn giao không cho phép gửi. Đọc lại trước khi ghi để tránh hồi sinh quyết định cũ. Không lưu chat thô. Nếu bị cấm lưu hoặc chỉ đọc, tôn trọng giới hạn và nêu phần chưa lưu trong phạm vi được phép.

Chỉ dùng RFC ở nơi đã chọn quy trình này. Gộp theo chủ đề khi thảo luận có quyết định, lý do loại phương án, câu hỏi hoặc rủi ro mới đáng giữ. Tra cứu, nhắc lại và việc của kho khác không tự sinh RFC. Với miền khác, dùng nguồn chuyên môn hiện hữu như lần đánh giá hoặc bảng đối chiếu. Không ghi vào bản gốc đóng băng.

Mặc định EXPLORING. READY_TO_BUILD cần xác nhận phạm vi, tiêu chí và xử lý các câu hỏi chặn. REJECTED giữ lý do. SUPERSEDED trỏ đến thay thế. Sau khi thực hiện, cập nhật đúng As-Built, ADR nếu cần và kiểm chứng rồi chuyển IMPLEMENTED. Quyết định cũ chỉ được dùng theo đúng trạng thái. Không tự ý dọn tệp.

## Kiểm tra và phát hiện thay đổi

- Với software, sao chép [Node](../scripts/check-docs.mjs) hoặc [Python](../scripts/check-docs.py) vào scripts của dự án tùy runtime. Khi trùng tên, giữ kiểm tra riêng, dùng tên khác cho bản chung rồi nối hai lệnh và thử trường hợp vi phạm quy tắc cũ. Dùng đúng tên thực trong hướng dẫn. Với checker v2 cũ chạy song song, số RFC có thể khác vì bản cũ bỏ qua mục RFC trong Lite. Dùng checker 3.0 để liệt kê. Đọc tệp UTF-8 tường minh trên Windows PowerShell. Nếu repo có phạm vi tài liệu đặc thù, đánh giá chênh lệch, bảo toàn phạm vi được yêu cầu và thêm test. Xem [giao diện checker](../README.md#check-docs).
- Với software, một lệnh verify bằng runtime sẵn có, thí dụ `npm run verify` hay `python scripts/verify.py`. Giữ lint, test, build, truyền mã lỗi. Full bổ sung kiểm tra import cấm và CI theo nền tảng dự án nếu được phép. Tránh phụ thuộc shell riêng hệ điều hành. Không buộc cài runtime mới chỉ để áp dụng skill.
- Với software, đối chiếu module đổi với đặc tả và test. Có thể dùng [review-changes.py](../scripts/review-changes.py) từ skill khi có Python và Git, hoặc đối chiếu thủ công. Chỉ cập nhật phần thực sự lệch. Với thay đổi nghiệp vụ trong phạm vi được phép, ưu tiên chuyển ca biên còn thiếu thành regression test thực thi. Không coi việc hai tệp cùng thay đổi là bằng chứng khớp.
