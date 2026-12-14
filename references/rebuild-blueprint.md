# Thiết kế Workspace 3.0

## Chọn mức và cấu trúc

Bắt đầu từ việc người tiếp nhận cần làm, nguồn đang dùng, người có quyền cập nhật và cách kiểm chứng. Xác định workspace đang thiết lập, hoạt động, đóng hay mở lại. Với phần mềm, phân biệt Greenfield, In-Flight và Brownfield. Sự hiện diện của Git hoặc script chưa đủ để chọn software.

### Tích hợp tại nguồn

1. Liệt kê theo nhiệm vụ. Nêu nguồn và quyền, phần giữ hay bổ sung, khoảng thiếu, đường vào từ tài liệu cũ và cách thử. Giữ nguyên thay đổi đang làm và vùng đóng băng.
2. Dùng nguồn đang có nếu đủ. Bổ sung ngay tại nguồn được phép khi có căn cứ. Nếu thiếu, tạo phần nhỏ nhất có người dùng và điều kiện cập nhật rõ, nối từ điểm tra cứu quen thuộc. Với nguồn chỉ đọc, giữ mã tham chiếu ổn định trong vùng được phép. Không tạo link vượt root hoặc lộ tên hồ sơ riêng.
3. Phân biệt văn bản có hiệu lực, hành vi quan sát, bản trích, lời khai, nhận định và đề xuất. Nêu sai lệch và thẩm quyền xử lý. Giữ một nơi gốc cho mỗi thông tin và phạm vi hiệu lực. Khi nguồn đổi, sửa đúng nơi và kiểm tra đường dẫn từ điểm vào cũ.
4. Ghi hướng dẫn đủ dùng tại điểm vào quen thuộc khi không có skill. Kết hợp các mục cùng ý, bỏ hướng dẫn mẫu và thông tin không áp dụng. Không sao chép nguyên checklist vào tài liệu nghiệp vụ. Luôn giữ quyền, ngoại lệ bắt buộc và cách tìm nguồn. Phần còn lại tra theo nhiệm vụ. Mở rộng khi thiếu sót có thể đổi kết luận, quyền, ảnh hưởng hoặc cách thử. Nếu thiếu nguồn thiết yếu, báo chưa xác minh.

### Profile

Dòng đầu AGENTS.md dùng cú pháp [marker v3.0](../README.md#dùng-trong-codex). Profile đầu chọn cấu trúc gốc. Các profile sau bổ sung quy tắc theo miền. Ghi rõ phạm vi áp dụng, không nhân bản tài liệu. Kiểm riêng từng root phần mềm được duy trì độc lập. Không đổi thứ tự để né yêu cầu cũ.

| Profile | Điều cần bàn giao vào tài liệu đang dùng | Thử tiếp nhận |
| --- | --- | --- |
| `learning` | Lộ trình và tiêu chí trong học liệu chung. Bài làm, lần đánh giá, điểm chưa biết và bước tiếp theo trong phạm vi riêng. | Phân biệt đã xem, đã luyện, đạt qua đánh giá. Không suy diễn năng lực từ số bài. |
| `knowledge` | Nguồn được phép, cơ quan phê duyệt, phiên bản, phạm vi và khoảng hiệu lực, trang hoặc mục, quan hệ thay thế. | Trả lời theo ngày được hỏi. Nhận ra dự thảo mới hơn và báo nếu thiếu căn cứ. |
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

Mọi mức phần mềm dùng [STATE](../resources/STATE.md.tmpl) và [cầu nối CLAUDE](../resources/CLAUDE.md.tmpl). Điền đầy đủ thông tin vào các tài liệu thật. Giữ các ô hướng dẫn điền trong mẫu RFC và ví dụ minh họa đặt trong khối mã. Dòng đầu AGENTS theo mẫu `<!-- ai-portable-spec: v3.0 | tier: standard | profiles: software -->` với tier thực. Tối đa 150 dòng ở gốc, 80 dòng mỗi AGENTS con, 60 dòng STATE. Giới hạn dòng là trần. Tránh nhồi nội dung vào dòng dài. Để sổ đội ngũ và lịch sử ở tệp riêng, nạp phần liên quan. Chỉ tạo cầu nối IDE khác nếu dự án sử dụng.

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

1. **Đầu phiên** dùng hướng dẫn đang có, rà thay đổi liên quan từ mốc đã kiểm thành công. Có Git thì xem diff, index và tệp mới. Dùng `--base` nếu mốc rà khác commit sửa STATE. Không có Git thì đối chiếu danh mục, phiên bản, lịch sử hoặc xác nhận của người phụ trách. Không có mốc thì nêu giới hạn.
2. **Trước thay đổi hệ trọng** rà mục đích, người dùng, dữ liệu, quyền, tiền thật và phục hồi. Hỏi về điều ngoài kho nếu ảnh hưởng quyết định. Có thể dùng [--assess](../README.md#đánh-giá-lại-mức-yêu-cầu) với các tín hiệu đã xác định. Không tự gắn tín hiệu nếu chỉ gặp ví dụ trong tài liệu.
3. **Quyết định** nêu mức khai báo, mức cần, bằng chứng và khoảng thiếu. Thiếu thông tin thì REVIEW. Mức cần cao hơn thì UPGRADE. Giữ an toàn ngay, dừng riêng hành động có rủi ro chưa kiểm soát. Nếu đã được phép, bổ sung phần thiếu và thử. Nếu chưa, nêu phần cần quyền. Không tự hạ mức. KEEP vẫn cần kiểm chứng hành vi.
4. **Khi bàn giao** chỉ cập nhật nguồn đã đổi và mốc rà ở nơi sẵn có khi đã thực sự kiểm tra. Giữ mốc cũ nếu gián đoạn. Không đổi ngày hay sinh nhật ký khi không có thay đổi. Khi đóng kho, giữ mốc chốt và cách đối soát. Khi mở lại, kiểm tra quyền và hiệu lực nguồn.

## Hợp nhất và nâng cấp

- Trước khi ghi, liệt kê tệp mới, tệp hợp nhất, quy tắc giữ lại và cách phục hồi bằng bản sao riêng. Không reset, stash hoặc ghi đè thay đổi của người khác. Giữ nguyên ràng buộc riêng trong CLAUDE hoặc chuyển đầy đủ sang AGENTS trước khi dùng cầu nối ba dòng. Nếu giới hạn xung đột, giữ quy tắc quan trọng và báo phần cần xử lý.
- Phân biệt chính sách được ký duyệt với hành vi đang chạy. Khi hai nguồn lệch nhau, giữ nguyên quy định đã ký, mô tả hành vi quan sát được trong As-Built, trỏ qua lại nếu được phép và ghi điểm chờ xác nhận. Không tự sửa luật nghiệp vụ.
- Nâng v2.1 theo từng root. Đối chiếu marker, quy tắc và lệnh đang chạy. Giữ nguyên tier và cấu trúc phần mềm mặc định. Nếu đổi profile, bảo toàn mọi kiểm tra và tài liệu cũ còn áp dụng. Nâng checker trước marker. Thử marker mới trên bản sao được phép, đồng thời giữ bản gốc đến khi đã kiểm chứng. Đổi marker ở nguồn sau cùng, chạy lại và so diff. Không tự đồng bộ các bản cài.
- Nếu checker cũ chỉ nhận v2.1, không đưa marker mới vào cổng cũ rồi bỏ qua lỗi. Bảo toàn luật riêng, kiểm tra bản chuyển đổi trên fixture đạt và vi phạm. Nếu chưa thể tương thích, giữ marker đang dùng và báo chặn. Lỗi giữa chừng thì đối chiếu bản lưu, chỉ phục hồi phần của mình, không xóa nội dung mới của người khác. Tiếp tục từ phần đã kiểm, không nhân đôi mục.
- V1 bổ sung trạng thái, phân biệt As-Built/RFC và kịch bản nghiệm thu còn thiếu. V2 giữ lại RFC, liên kết và lịch sử. Tách phần phân tích khỏi mô tả hành vi. Nâng marker khi cấu trúc đã sẵn sàng, kiểm tra lại sau khi đổi. Gặp phiên bản mới hơn hoặc định dạng lạ thì báo thay vì hạ phiên bản.
- Lite lên Standard/Full chuyển từng chủ đề vào RFC riêng, giữ trạng thái, lý do và đường dẫn từ spec. Thay phần chủ đề đã chuyển bằng liên kết đến RFC mới để tránh hai nguồn và đếm trùng. Khi nâng phần mềm từ Standard lên Full, bổ sung ADR, ranh giới và phục hồi. Không xóa bản cũ tự động. Với dự án có cấu trúc khác, dùng bản đồ và liên kết về nguồn hiện hữu, tránh tạo hai bản mô tả.
- Dự án Greenfield phân biệt điều đã thống nhất, thiết kế chưa triển khai và hành vi đã chạy. Chỉ dựng kiểm tra phù hợp stack đã chọn. Không tạo backend hoặc test giả để lấy PASS.

## Vận hành và RFC

Chỉ dùng RFC ở nơi đã chọn quy trình này. Với các miền khác, lưu vào nguồn chuyên môn được phép, chẳng hạn lần đánh giá hoặc bảng đối chiếu. Không ghi vào bản gốc đóng băng.

Lưu theo chủ đề khi xuất hiện quyết định, lý do loại phương án, câu hỏi hoặc rủi ro mới có giá trị cho dự án. Tra cứu, nhắc lại và việc của dự án khác không tự sinh RFC. Không lưu nguyên văn chat. Phân biệt người dùng chốt với gợi ý của AI. Đối chiếu trạng thái hiện tại trước khi cập nhật để tránh ghi đè hoặc hồi sinh đề xuất cũ.

Mặc định EXPLORING. READY_TO_BUILD cần xác nhận phạm vi, tiêu chí và xử lý các câu hỏi chặn. REJECTED giữ lý do. SUPERSEDED trỏ đến thay thế. Sau khi thực hiện, cập nhật đúng As-Built, ADR nếu cần và kiểm chứng rồi chuyển IMPLEMENTED. Quyết định cũ chỉ được dùng theo đúng trạng thái. Không tự ý dọn tệp.

## Kiểm tra và phát hiện thay đổi

- Với software, sao chép [Node](../scripts/check-docs.mjs) hoặc [Python](../scripts/check-docs.py) vào scripts của dự án tùy runtime. Khi trùng tên, giữ kiểm tra riêng, dùng tên khác cho bản chung rồi nối hai lệnh và thử trường hợp vi phạm quy tắc cũ. Dùng đúng tên thực trong hướng dẫn. Với checker v2 cũ chạy song song, số RFC có thể khác vì bản cũ bỏ qua mục RFC trong Lite. Dùng checker 3.0 để liệt kê. Đọc tệp UTF-8 tường minh trên Windows PowerShell. Nếu repo có phạm vi tài liệu đặc thù, đánh giá chênh lệch, bảo toàn phạm vi được yêu cầu và thêm test. Xem [giao diện checker](../README.md#check-docs).
- Với software, một lệnh verify bằng runtime sẵn có, thí dụ `npm run verify` hay `python scripts/verify.py`. Giữ lint, test, build, truyền mã lỗi. Full bổ sung kiểm tra import cấm và CI theo nền tảng dự án nếu được phép. Tránh phụ thuộc shell riêng hệ điều hành. Không buộc cài runtime mới chỉ để áp dụng skill.
- Với software, đối chiếu module đổi với đặc tả và test. Có thể dùng [review-changes.py](../scripts/review-changes.py) từ skill khi có Python và Git, hoặc đối chiếu thủ công. Chỉ cập nhật phần thực sự lệch. Với thay đổi nghiệp vụ trong phạm vi được phép, ưu tiên chuyển ca biên còn thiếu thành regression test thực thi. Không coi việc hai tệp cùng thay đổi là bằng chứng khớp.
