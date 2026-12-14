# Thiết kế kho cho ai-portable-spec v2.1

## Chọn mức và cấu trúc

Chọn theo rủi ro cao nhất. Một dịch vụ nhỏ có giao dịch tiền thật, dữ liệu nhạy cảm hoặc khôi phục phức tạp vẫn cần Full. Giữ tier hiện có khi phù hợp. Chỉ hạ tier khi có quyết định rõ ràng và đã bảo toàn tri thức.

| Mức | Dấu hiệu | Tệp nguồn |
| --- | --- | --- |
| Lite | Tiện ích, nguyên mẫu ít rủi ro, một luồng đơn giản | [AGENTS Lite](../resources/AGENTS-lite.md.tmpl), [spec Lite](../resources/spec-lite.md.tmpl) thành `docs/spec.md` |
| Standard | API, ứng dụng hoặc dịch vụ có nhiều luồng, hợp đồng ổn định | [AGENTS](../resources/AGENTS.md.tmpl), [bản đồ](../resources/docs-readme.md.tmpl) thành `docs/README.md`, [mẫu RFC](../resources/rfc-template.md) thành `docs/rfc/_template.md`, `CHANGELOG.md` và `.env.example` |
| Full | Dữ liệu production, phân quyền phức tạp, nhiều tích hợp hoặc yêu cầu phục hồi cao | Standard cùng ít nhất một ADR thực chất trong `docs/adr/`, kiểm tra ranh giới kiến trúc và CI gọi verify |

Mọi mức dùng [STATE](../resources/STATE.md.tmpl) và [cầu nối CLAUDE](../resources/CLAUDE.md.tmpl). Điền đầy đủ thông tin vào các tài liệu thật. Giữ các ô hướng dẫn điền trong mẫu RFC và ví dụ minh họa đặt trong khối mã. Dòng đầu AGENTS theo mẫu `<!-- ai-portable-spec: v2.1 | tier: standard -->` với tier thực. Tối đa 150 dòng ở gốc, 80 dòng mỗi AGENTS con, 60 dòng STATE. Giới hạn dòng là trần. Tránh nhồi nội dung vào dòng dài. Để sổ đội ngũ và lịch sử ở tệp riêng, nạp phần liên quan. Chỉ tạo cầu nối IDE khác nếu dự án sử dụng.

- Lite đặt phần `## RFC` cuối spec. Mỗi đề xuất có tiêu đề `### Tên` và duy nhất một dòng `Status: EXPLORING` trong năm dòng đầu kể từ tiêu đề. Bỏ hướng dẫn ví dụ có thể bị đếm là RFC thật. Chỉ tạo .env.example khi cần.
- Monorepo dùng quy tắc gốc và chỉ dẫn con theo stack, lệnh riêng và ngoại lệ. Giữ bản đồ chung trỏ đúng miền. Chạy checker với từng root độc lập nếu đó là các dự án chuẩn hóa riêng.
- Ghi tên và ý nghĩa biến môi trường, dùng giá trị giả an toàn hoặc chú thích khi không cần biến nào. Với Full, chọn quyết định kiến trúc hiện hữu có bằng chứng làm ADR. Kho mới ghi rõ đề xuất và phần chờ duyệt, không bịa quyết định hay trạng thái vận hành.

## Dựng theo thứ tự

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

## Hợp nhất và nâng cấp

- Trước khi ghi, liệt kê tệp mới, tệp hợp nhất, quy tắc giữ lại và cách phục hồi bằng bản sao riêng. Không reset, stash hoặc ghi đè thay đổi của người khác. Giữ nguyên ràng buộc riêng trong CLAUDE hoặc chuyển đầy đủ sang AGENTS trước khi dùng cầu nối ba dòng. Nếu giới hạn xung đột, giữ quy tắc quan trọng và báo phần cần xử lý.
- Phân biệt chính sách được ký duyệt với hành vi đang chạy. Khi hai nguồn lệch nhau, giữ nguyên quy định đã ký, mô tả hành vi quan sát được trong As-Built, trỏ qua lại nếu được phép và ghi điểm chờ xác nhận. Không tự sửa luật nghiệp vụ.
- V1 bổ sung trạng thái, phân biệt As-Built/RFC và kịch bản nghiệm thu còn thiếu. V2 giữ lại RFC, liên kết và lịch sử. Tách phần phân tích khỏi mô tả hành vi. Nâng marker khi cấu trúc đã sẵn sàng, kiểm tra lại sau khi đổi. Gặp phiên bản mới hơn hoặc định dạng lạ thì báo thay vì hạ phiên bản.
- Lite lên Standard/Full chuyển từng chủ đề vào RFC riêng, giữ trạng thái, lý do và đường dẫn từ spec. Thay phần chủ đề đã chuyển bằng liên kết đến RFC mới để tránh hai nguồn và đếm trùng. Standard lên Full bổ sung ADR, ranh giới và phục hồi. Không xóa bản cũ tự động. Với dự án có cấu trúc khác, dùng bản đồ và liên kết về nguồn hiện hữu, tránh tạo hai bản mô tả.
- Dự án Greenfield phân biệt điều đã thống nhất, thiết kế chưa triển khai và hành vi đã chạy. Chỉ dựng kiểm tra phù hợp stack đã chọn. Không tạo backend hoặc test giả để lấy PASS.

## Vận hành và RFC

Lưu theo chủ đề khi xuất hiện quyết định, lý do loại phương án, câu hỏi hoặc rủi ro mới có giá trị cho dự án. Ba lượt chỉ là dịp xem lại. Tra cứu, nhắc lại và việc của dự án khác không tự sinh RFC. Không lưu nguyên văn chat. Phân biệt người dùng chốt với gợi ý của AI. Đối chiếu trạng thái hiện tại trước khi cập nhật để tránh ghi đè hoặc hồi sinh đề xuất cũ.

Mặc định EXPLORING. READY_TO_BUILD cần xác nhận phạm vi, tiêu chí và xử lý các câu hỏi chặn. REJECTED giữ lý do. SUPERSEDED trỏ đến thay thế. Sau khi thực hiện, cập nhật đúng As-Built, ADR nếu cần và kiểm chứng rồi chuyển IMPLEMENTED. Quyết định cũ chỉ được dùng theo đúng trạng thái. Không tự ý dọn tệp.

## Kiểm tra và phát hiện thay đổi

- Sao chép [Node](../scripts/check-docs.mjs) hoặc [Python](../scripts/check-docs.py) vào scripts của dự án tùy runtime. Khi trùng tên, giữ kiểm tra riêng, dùng tên khác cho bản chung rồi nối hai lệnh và thử trường hợp vi phạm quy tắc cũ. Dùng đúng tên thực trong hướng dẫn. Với checker v2 cũ chạy song song, số RFC có thể khác vì bản cũ bỏ qua mục RFC trong Lite. Dùng bản 2.1 để liệt kê. Đọc tệp UTF-8 tường minh trên Windows PowerShell. Nếu repo có phạm vi tài liệu đặc thù, đánh giá chênh lệch, bảo toàn phạm vi được yêu cầu và thêm test. Xem [giao diện checker](../README.md#check-docs).
- Một lệnh verify bằng runtime sẵn có, thí dụ `npm run verify` hay `python scripts/verify.py`. Giữ lint, test, build, truyền mã lỗi. Full bổ sung kiểm tra import cấm và CI theo nền tảng dự án nếu được phép. Tránh phụ thuộc shell riêng hệ điều hành. Không buộc cài runtime mới chỉ để áp dụng skill.
- Đối chiếu module đổi với đặc tả và test. Có thể dùng [review-changes.py](../scripts/review-changes.py) từ skill khi có Python và Git, hoặc đối chiếu thủ công. Chỉ cập nhật phần thực sự lệch. Với thay đổi nghiệp vụ trong phạm vi được phép, ưu tiên chuyển ca biên còn thiếu thành regression test thực thi. Không coi việc hai tệp cùng thay đổi là bằng chứng khớp.
