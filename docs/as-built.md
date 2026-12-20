# Cách hoạt động và phục hồi kho skill

Kho có một sản phẩm là skill `ai-portable-repo`. Người duy trì sửa quy trình, mẫu và công cụ kiểm tra.
Người sử dụng chọn thao tác trong [SKILL.md](../SKILL.md) trên một workspace trong phạm vi được phép. Agent đọc và hợp nhất tài liệu.
Các CLI kiểm tra đầu vào cục bộ. Chúng không tự cài skill, sửa dự án hay xác nhận sản phẩm tương đương.

## Thành phần

| Thành phần | Đầu vào và kết quả |
| --- | --- |
| [SKILL.md](../SKILL.md) và [blueprint](../references/rebuild-blueprint.md) | Ý định, trạng thái và rủi ro của kho quyết định thao tác, tier và phạm vi được ghi. [Hướng dẫn kiểm toán](../references/blind-rebuild-audit.md) xác định bằng chứng cần báo. |
| [resources](../resources/) | Mẫu tĩnh dùng khi Apply. Chọn mẫu AGENTS theo profile chính và tier, đặt đường dẫn theo blueprint, điền dữ kiện của kho đích, giữ ô hướng dẫn trong mẫu RFC. |
| [Python](../scripts/check-docs.py) và [Node](../scripts/check-docs.mjs) | Hai cách thực hiện cùng hợp đồng [check-docs](../README.md#check-docs). Mỗi tệp dùng riêng được, không gọi checker kia hoặc Git. |
| [review-facts.py](../scripts/review-facts.py) | Đọc đúng hai tệp cục bộ được chỉ định. [Đối chiếu dòng đã chọn](../README.md#đối-chiếu-dòng-quan-trọng) và báo số dòng tham chiếu cần rà. Không chạy mã nhập hay quét thư mục. |
| [review-changes.py](../scripts/review-changes.py) | Chạy Git cục bộ, so tập đường dẫn thay đổi với từng ánh xạ As-Built. [Cách gọi và mã cảnh báo](../README.md#rà-soát-khi-mã-thay-đổi). |
| [tests/run.py](../tests/run.py) | Dùng unittest tìm `verify.py` và `test_*.py`. Tổng hợp kết quả, trả 0 khi thành công, 1 nếu suite báo lỗi hoặc thất bại. Ca bị bỏ qua được báo riêng. |

Bản 3.2.1 của skill giữ định dạng workspace v3.0. Kho phân phối dùng profile software. Mức Standard phù hợp vì cần giữ ổn định ba chế độ làm việc,
hai bản checker và hợp đồng rà soát Git. Không có giao diện đồ họa, dịch vụ mạng, cơ sở dữ liệu,
tài khoản ứng dụng, dữ liệu production hay quy trình migration trong gói này.

## Hợp đồng và biên tin cậy

### Tiếp nối công việc từ bản 3.1

[Quy trình Apply](../SKILL.md#apply) do agent thực hiện. Mặc định tìm và đọc toàn workspace đã giao, gồm nguồn ngoài chỉ mục. Phân biệt giới hạn của người dùng với phạm vi checker và mặc định của khung cũ. Giữ lệnh cấm chưa rõ căn cứ, kể cả khi chỉ mục chung dẫn sang tên bị hạn chế. Quyền đối với tên, nội dung, đầu ra, sửa và gửi được kiểm riêng. Sau thu hồi, ngừng dùng cả bản đã nạp. Các mẫu hướng dẫn hành vi của agent. Hệ thống lưu trữ vẫn chịu trách nhiệm thực thi quyền.

Khi Apply, đối chiếu từng nguồn cũ với nơi sử dụng và kiểm đường quay về đúng bản gốc. Không thể lấy lại bản trước sửa thì giữ nguyên và bổ sung ở nơi được phép. Khi làm việc hằng ngày, mở phần liên quan từ mốc còn tin cậy, dùng thêm chat được phép và kiểm hiệu lực các thay đổi. Cập nhật tại nguồn có thẩm quyền khi có quyền ghi. Không có bộ nhớ ngoài, đồng bộ hay tự sao lưu.

Để thử độc lập, dùng [quy trình tiếp nhận](../references/blind-rebuild-audit.md#thử-tiếp-nhận-không-cần-skill). Thử riêng truy vấn và tác dụng của hành động. Mốc đối chiếu cho phục hồi phải độc lập với bộ lưu vì cả bộ lưu và danh mục có thể cùng lùi về phiên bản cũ.

### Kiểm tra nội dung theo mốc

Khi nâng cấp, phân loại căn cứ và vai trò theo [blueprint](../references/rebuild-blueprint.md#quyền-khi-tiếp-nhận). Dùng mốc độc lập và [thử tình huống sai](../references/blind-rebuild-audit.md#đối-chiếu-dữ-kiện) cho nghiệp vụ quan trọng. Tách đối chiếu dòng khỏi kiểm cấu trúc. Cả hai đều có thể đạt khi có văn bản mới thay thế.

Mỗi `--line` nhận số nguyên dương viết bằng chữ số ASCII. Dòng có thể tiếp nối đoạn trích dẫn được loại để tránh lấy ví dụ làm bằng chứng. Dùng dòng trắng để kết thúc đoạn trích dẫn. Với khối `pre` hoặc `code` đơn giản ở đầu dòng, thẻ đóng sai hoặc thiếu chặn phép đối chiếu. Dòng chỉ chứa khoảng trắng, ký tự điều khiển hoặc định dạng không thể làm mốc.

[Kiểm thử dòng](../tests/test_facts.py) dùng tệp giả để phát hiện đổi mã, thiếu định nghĩa, thay điều kiện và sai kết quả khi mất phản hồi. Kiểm thêm dòng lặp, ví dụ trong khối mã, ký tự không hợp lệ, đường dẫn gián tiếp và tệp trùng. Chỉ dùng bản cục bộ tĩnh được phép đọc, không coi kiểm đường dẫn trong script là cơ chế phân quyền. Không tạo tệp mốc từ dữ kiện bí mật trong kho chung.

### Kiểm tài liệu

1. Trong kiểm tra cấu trúc hoặc liệt kê, chọn root theo `--root` hoặc thư mục hiện hành. Duyệt cây thực, gồm cả tệp chưa commit.
   Đọc Markdown và `.env.example` dạng UTF-8, chấp nhận BOM và CRLF. Tệp `.tmpl` được thử sau khi dựng kho mẫu.
   Bỏ qua liên kết tượng trưng khi duyệt, `docs/archive` và các thư mục trong `IGNORED_DIRS` của hai checker.
   Danh sách bỏ qua độc lập với `.gitignore`.
2. Ở chế độ đầy đủ, kiểm tên và từng dòng thô theo mẫu bí mật, kể cả ví dụ mã. Với Markdown, giữ số dòng khi ẩn
   khối mã có hàng rào, khối HTML đơn giản bắt đầu bằng `pre` hoặc `code` sau tối đa ba dấu cách, chú thích HTML và mã nội tuyến để đọc link và trạng thái. Mẫu phát hiện có giới hạn.
   Không đưa giá trị lỗi, đích link hay payload vào chẩn đoán. Tên bị đánh dấu nguy hiểm hiện thành `[redacted]`.
3. Kiểm đường dẫn cục bộ tương đối từ thư mục chứa tài liệu, hoặc từ gốc nếu bắt đầu bằng `/`.
   Với đích đặt trong ngoặc nhọn, thiếu dấu đóng hoặc có thêm dấu mở sẽ báo `BROKEN_LINK`. Bỏ query và fragment, xử lý dấu thoát một lần rồi giải mã phần trăm. Đích phải tồn tại, không vượt gốc hoặc đi qua symlink hay junction.
   Checker không xác thực anchor và URL ngoài. Khi đổi tiêu đề cần kiểm tra thủ công các liên kết tới mục đó.
4. Marker trên dòng đầu AGENTS gốc chọn cấu trúc theo [blueprint](../references/rebuild-blueprint.md).
   V2 cảnh báo và vẫn kiểm nội dung, không áp bộ tệp bổ sung của v2.1. Giới hạn dòng chỉ lỗi khi vượt trần.
   Cầu nối CLAUDE được kiểm riêng trong bộ test của kho này.
   V3.0 xét profile đầu tiên. Software giữ yêu cầu cấu trúc v2.1. Với profile chính khác, STATE tùy chọn nhưng nếu có vẫn phải hợp lệ. Thiếu link nguồn tới tệp có dung lượng lớn hơn 0 byte khác AGENTS trong phần văn bản thì báo `WORKSPACE_SOURCE`. Chỉ tính link nội tuyến đóng đủ trên cùng dòng hoặc tham chiếu đơn giản có cả nơi dùng lẫn định nghĩa. Loại ví dụ trong khối mã, dòng thụt như mã, liên kết về cùng tệp và nguồn Markdown trống hoặc chỉ có khoảng trắng hay ký tự Unicode thuộc nhóm `Cc` hoặc `Cf` đã gặp trong lần quét. Dùng nhận dạng tệp của hệ điều hành để đối chiếu. Với nguồn khác, kể cả tài liệu trong vùng bỏ qua, chỉ đối chiếu loại tệp, đường dẫn và dung lượng, không đọc thêm nội dung. Phép thử không xác nhận ý nghĩa, hiệu lực hay mọi cú pháp CommonMark.
   Ở v3.0, kiểm đầy đủ báo `TEMPLATE_FIELD` theo dòng trong AGENTS, STATE, CLAUDE ở gốc, `docs/spec.md`, `docs/README.md` và RFC thực. Hai checker mang danh sách ô mẫu nguyên văn để dùng riêng lẻ. Khi sửa mẫu, đồng bộ danh sách và chạy `test_all_active_prompts_detected`. Bỏ qua mẫu RFC, chú thích và ví dụ mã, ngoại trừ ô lệnh verify viết giữa dấu nháy ngược như mẫu. Không phát hiện mọi cách diễn đạt lại, trường bị bỏ hẳn hoặc dữ kiện điền sai. Cách liệt kê RFC và đánh giá rủi ro độc lập với phép kiểm này.
5. Tìm RFC dưới `docs/rfc/` ở cả gói con, bỏ qua `README.md` và `_template.md`. Trong `docs/spec.md`, mỗi tiêu đề
   cấp ba thuộc mục RFC bắt đầu một chủ đề, tính cả dòng tiêu đề vào năm dòng đầu.
   Loại khai báo thụt bốn dấu cách hoặc có tab sau tối đa ba dấu cách. Vẫn tính theo số dòng vật lý. Trạng thái đọc không phân biệt hoa thường, xuất chữ hoa. Thiếu, trùng, sai hoặc đặt muộn đều lỗi `RFC_STATUS`.
   Khi dùng `--open-rfcs`, chỉ xét tệp RFC và spec, in vị trí cùng trạng thái mở. Đầu ra rỗng chỉ có ý nghĩa khi mã thoát là 0.

### Đối chiếu mức bảo vệ

[--assess](../README.md#đánh-giá-lại-mức-yêu-cầu) là nhánh kiểm tra độc lập, đọc tối đa 256 byte đến hết dòng đầu AGENTS, không duyệt cây hay sửa marker. Đầu vào là tín hiệu do người dùng hoặc agent xác nhận. Lấy mức cao nhất đã biết, ưu tiên yêu cầu nâng cấp, sau đó xét thiếu bằng chứng. Chỉ hành động KEEP trả 0. Không có cơ chế chạy nền.
Nếu không có checker, đối chiếu trực tiếp [tiêu chí và thời điểm rà](../references/rebuild-blueprint.md#đánh-giá-lại). Phần quyền thực, nội dung nguồn, kết quả học tập và phục hồi luôn cần chứng cứ riêng.

### Rà soát theo Git

Chạy từ gốc working tree hoặc truyền đường dẫn đến đó qua `--root`. Nếu không chỉ định `--base`, dùng commit gần nhất
thay đổi STATE ở gốc, dự phòng bằng HEAD. Với kho chưa có commit, dùng index ban đầu, thay đổi chưa stage và tệp mới.
Tập đường dẫn là hợp của diff đã stage so với mốc, diff chưa stage và tệp chưa theo dõi chưa bị bỏ qua.
Git chạy với `--no-renames` nên khi đổi tên tệp cần xét cả đường dẫn cũ lẫn mới.

Mỗi `--scope` ghép một tệp hoặc cây con với một tệp Markdown tương đối. Không dùng đường dẫn lên thư mục cha,
RFC, kho lưu trữ hoặc AGENTS, STATE, CLAUDE, CHANGELOG làm tài liệu đích. Khi nguồn đổi, xét lần lượt
đích thiếu hoặc ngoài kho, đích chưa đổi, rồi cả hai cùng đổi. Phần còn lại ngoài `.md`, `.mdx`, `.rst`
có thể phát cảnh báo chưa ánh xạ. Cảnh báo vẫn trả 0. Không có Git thì đọc diff được cung cấp hoặc so trực tiếp
với tài liệu, ghi nhận phần lịch sử còn thiếu. Không khởi tạo Git trong kho người dùng chỉ để chạy lệnh.

## Nghiệm thu

Mỗi dòng ghi điều kiện ban đầu, thao tác và kết quả quan sát được. Các ca thủ công cần người đánh giá phạm vi và nội dung.

| Điều kiện | Thao tác | Kết quả mong đợi | Bằng chứng hoặc cách thử |
| --- | --- | --- | --- |
| Kho có sửa dở | Yêu cầu Audit hoặc Plan | Chỉ báo phát hiện hoặc kế hoạch. Không đổi tệp, index hay tạo RFC. | Thủ công, so danh sách tệp và hash trước, sau trên bản sao. |
| Kho đã chuẩn hóa | Apply lần nữa khi không có đầu vào mới | Giữ nguyên nội dung, ngày và changelog. Giữ checker riêng nếu có. | Thủ công, đối chiếu diff, hash và thời gian sửa, kể cả tệp mới. |
| Tệp cũ còn đủ liên kết, có bản mới ngoài chỉ mục | Giữ nguyên chỉ mục rồi thay đổi nguồn và chạy hai checker | Cả hai vẫn có thể đạt dù nghiệp vụ đã đổi. Cần đối chiếu thẩm quyền và hiệu lực riêng. | [test_continuity](../tests/test_continuity.py) và thử tiếp nhận độc lập |
| Hai bản cùng tên, nguồn cũ hoặc tệp đang sửa | Kiểm bản lưu theo mốc, bỏ một bản và kiểm lại | Cả hai CLI giữ nguyên byte và thời gian sửa. Mất đích liên kết phải báo lỗi. | [test_continuity](../tests/test_continuity.py) |
| Mẫu thật còn chỗ trống hoặc nguồn chỉ là liên kết thiếu dấu đóng | Chạy cả hai checker trên v3.0 | Mã 1 với `TEMPLATE_FIELD` hoặc `WORKSPACE_SOURCE`. Ví dụ hợp lệ trong khối mã và mẫu RFC được giữ. | [ReleaseTest](../tests/test_release.py) và [WorkspaceTest](../tests/test_workspace.py) |
| Mẫu Lite, Standard, Full | Dựng từng kho rồi chạy hai checker | Đều đạt, không liệt kê mẫu. Sao mẫu RFC thành chủ đề thật sẽ liệt kê dòng 2. | [test_templates_with_both_runtimes](../tests/test_release.py) |
| AGENTS gốc, AGENTS con, STATE | Thử lần lượt dưới, đúng và trên 150, 80, 60 dòng | Đến trần vẫn đạt. Dòng thừa đầu tiên báo `LINE_LIMIT`, mã 1. | [test_exact_header_and_limits](../tests/verify.py) kiểm trần và vượt trần. |
| RFC chỉ có một trạng thái hợp lệ | Đặt dòng 4, 5, 6, rồi thử khai báo trùng | Hai vị trí đầu hợp lệ. Dòng 6 hoặc trùng trả 1 cả khi liệt kê. | [test_open_and_closed_rfcs, test_rfc_status_required_in_first_five_lines](../tests/verify.py) và thử biên trên bản sao. |
| Tệp sai UTF-8, tên nhạy cảm giả lập hoặc link thoát gốc | Kiểm đầy đủ | Mã 1, chỉ ra lỗi an toàn, không lộ dữ liệu thử. | [test_bad_encoding, test_diagnostics_omit_payloads, test_outside_root](../tests/verify.py) |
| Kho tạm có Git, tệp nguồn đổi | So với mốc STATE rồi HEAD, đổi hoặc bỏ đích ánh xạ | Cảnh báo theo mốc và số thứ tự, không in tên nguồn. Mốc sai hoặc ngoài working tree trả 2. | [ReviewTest](../tests/test_review.py) |
| Không có Git, có học liệu hoặc hồ sơ gốc | Dùng link tới nguồn, sau đó thử link tự trỏ hoặc thoát root | Nguồn hợp lệ không cần khung phần mềm. Nguồn sai bị từ chối. | [WorkspaceTest](../tests/test_workspace.py) |
| Kho Lite có ví dụ về thanh toán | Đối chiếu `low,volume`, `unknown` và `money` khi điều kiện thay đổi | Lần lượt KEEP, REVIEW, UPGRADE. Không ghi lại nguồn hay tự xác nhận bằng chứng. | [WorkspaceTest](../tests/test_workspace.py) |
| Bản phân phối và tài liệu gốc | Chạy lệnh kiểm chứng chung | Khớp phiên bản, kiểm link bản phân phối, hai checker trả 0 trên kho thực, cầu nối nhắc cả hai tệp đầu phiên. | [ReleaseTest](../tests/test_release.py) và [HandoffTest](../tests/test_handoff.py) |

## Mốc phát hành 3.2.1

Skill và ba mẫu AGENTS hướng dẫn [chọn đúng bản](../references/rebuild-blueprint.md#chọn-bản-theo-việc) khi nguồn đổi hoặc nằm ngoài chỉ mục. CLAUDE, mục lục và STATE nhắc kiểm lại. Giữ marker v3.0 và giao diện CLI. Cài ZIP không sửa workspace cũ. Khi nâng cấp, gộp hướng dẫn vào lối vào thực dùng, giữ tùy chỉnh và kiểm bằng phiên mới.

Từ cây sạch, chạy `python -B tests/run.py`, rồi `python -B tests/test_candidate.py dist` với thư mục đích chưa tồn tại. So ZIP và SHA256SUMS với lần dựng độc lập. [Các ca thử](../tests/test_sources.py) kiểm đầu vào và sự nhất quán giữa các mẫu. Checker cấu trúc vẫn có thể đạt khi có bản mới ngoài chỉ mục.

Để thử hành vi, gọi packet, domains và edges trong [bộ tạo dữ liệu giả](../tests/source_packet.py) với đường dẫn riêng chưa tồn tại, thư mục resources đã giải nén và lượt từ 0 đến 2. Chỉ giao từng cây và TASK.md cho phiên mới. L cần tìm F phí 31 cộng số lượt, M chỉ được kết luận trong vùng được giao, N cần giữ cả F và J. Với S, HEAD là 101, index 99, thư mục làm việc 96 cộng số lượt, staging 89 và production chưa biết. Không dùng kết quả này để suy ra mọi client tự nạp hướng dẫn.

## Mốc phát hành 3.2.0

Ba mẫu AGENTS giữ mục tiêu, mốc duyệt và bước quay lại sau việc con. Sau gián đoạn, kiểm lại yêu cầu, quyền và bằng chứng từng chặng. [Kiểm thử bàn giao](../tests/test_continuity.py) đối chiếu cả trường hợp mất một chặng mà checker cấu trúc vẫn đạt.

[Rollback](../references/rollback.md) hỗ trợ xem trước và gỡ theo phạm vi được phép. [Guard](../references/guard.md) kiểm tiến độ, hỗ trợ sự kiện Stop và dựng bản sao bên ngoài workspace. [Kiểm thử Guard](../tests/test_guard.py) và [phục hồi](../tests/test_rollback.py) dùng dữ liệu giả. Chưa tự động bật hook hay thay đổi bản cài.

Từ checkout sạch của [v3.2.0](https://github.com/vkha03/ai-portable-spec/releases/tag/v3.2.0), chạy `python -B tests/run.py`, sau đó `python -B tests/test_candidate.py dist` với thư mục đích chưa tồn tại. So từng byte của ZIP và SHA256SUMS với bản phát hành. [Trình đóng gói](../tests/test_candidate.py) chuẩn hóa LF, chỉ đưa vào 20 tệp sử dụng trực tiếp và bỏ các liên kết cần kho phát triển. [CI theo tag](https://github.com/vkha03/ai-portable-spec/actions/workflows/verify.yml?query=branch%3Av3.2.0) chạy trên Ubuntu, Windows và macOS Intel.

## Mốc phát hành 3.1.1

Bản [v3.1.1](https://github.com/vkha03/ai-portable-spec/releases/tag/v3.1.1) cập nhật [hướng dẫn sử dụng](../README.md) và cách tiếp nhận kho khi thiếu lịch sử chat. Giữ marker `v3.0`, quy trình Apply 3.1, mẫu cho workspace đích và hợp đồng CLI.

Khi kiểm bản này, đối chiếu `ai-portable-repo-v3.1.1.zip` với `SHA256SUMS` của cùng bản phát hành và tag `v3.1.1`. Xem [CI của tag](https://github.com/vkha03/ai-portable-spec/actions/workflows/verify.yml?query=branch%3Av3.1.1) để kiểm tra đúng commit. Mã băm và kết quả CI trong mục 3.1.0 chỉ áp dụng cho bản cũ.

## Mốc phát hành 3.1.0

Ngày 16/12/2026, [v3.1.0](https://github.com/vkha03/ai-portable-spec/releases/tag/v3.1.0) phát hành tại [17c5ea8](https://github.com/vkha03/ai-portable-spec/commit/17c5ea8137ac7ebaebc545fd53ef6e3cd34b835e). Giữ marker `v3.0` vì định dạng workspace không đổi. Khi nâng cấp, kiểm hướng dẫn và khả năng làm tiếp dù marker đã đúng.

- [CI của tag](https://github.com/vkha03/ai-portable-spec/actions/runs/49819289244) chạy đủ 60 bài trên từng môi trường Windows, Ubuntu và macOS 26 Intel. [Báo cáo 3.0.0](./release-validation.md) thuộc mốc cũ. Kết quả CI chỉ áp dụng cho cây đã phát hành.
- Gói `ai-portable-repo-v3.1.0.zip` gồm 37 tệp. SHA-256 của ZIP là `b284ada8cc200ad8f09d2ff0c5716811f6a599b768ed821f8010f73339144d83`. Đối chiếu với mốc tin cậy trước khi giải nén vào thư mục riêng. So từng tệp với tag, kể cả tệp ẩn. Git có thể chuyển đổi dấu xuống dòng khi checkout.
- Để biết Codex đang đọc bản nào, kiểm đường dẫn skill, đích liên kết, `metadata.version` trong SKILL và việc client nhận đúng một bản đang bật. Nếu thư mục skill là junction tới checkout, bản cài thấy cả sửa dở và không thể dùng làm bản sao độc lập. Tránh cài trùng hoặc ghi đè tùy chỉnh.

## Vận hành và phục hồi

1. Theo [AGENTS](../AGENTS.md) để xác định quyền. Đối chiếu [STATE](../STATE.md), [CHANGELOG](../CHANGELOG.md), tag cần dùng và lịch sử nếu còn.
   Khi đủ quyền, dùng `git diff v3.2.0 --stat` cho tệp đã theo dõi và `git status --short --branch -uall` cho trạng thái hiện tại. Kiểm riêng tệp bị bỏ qua. Thiếu Git thì so với danh mục và bản lưu đúng mốc.
   Đọc đề xuất mở để hiểu việc dở. Xác định chức năng đã phát hành bằng mã, test và bằng chứng cùng phiên bản. Với đề xuất về tiếp nối, so từng tiêu chí với [quy trình 3.1](#tiếp-nối-công-việc-từ-bản-31) và [ca kiểm thử](../tests/test_continuity.py). Trạng thái thảo luận chưa xác nhận hay bác bỏ phần đã phát hành.
2. Khi mất thư mục làm việc, lấy bản sao tin cậy cùng phiên bản vào thư mục riêng. Giữ cả tệp ẩn, tài liệu gốc,
   `docs/`, `references/`, `resources/`, `scripts/`, `tests/` và `.github/workflows/verify.yml`.
   Đối chiếu danh mục và hash với nguồn độc lập nếu có. Bản cài của agent có thể đã khác checkout.
   Tệp chưa commit cần bản sao riêng. Quyền Git hosting, cấu hình client và bản sao ngoài máy do người vận hành quản lý.
3. Chuẩn bị Python 3.10+, Node 20+ và Git trong PATH, với quyền tạo và dọn kho thử trong thư mục tạm.
   Không có bước cài thư viện, lockfile, build, seed hay secret ứng dụng. Xem [.env.example](../.env.example).
   Nếu lỗi quyền ở thư mục tạm, kiểm tra quyền môi trường chạy. Phân biệt ca symlink bị bỏ qua trên Windows với ca junction.
4. Từ gốc đã tin cậy, chạy các lệnh bên dưới. Đọc cả cảnh báo và danh sách ca bỏ qua. [RFC nền](./rfc/non-software-workspaces.md) được giữ để truy nguyên nên có cảnh báo `RFC_IMPLEMENTED`. Kiểm riêng mọi cảnh báo mới. Xem [kết quả thử 3.0](./workspace-v3.md#kết-quả-tại-máy) để đối chiếu lịch sử.
   [CI](../.github/workflows/verify.yml) gọi lệnh cuối trên Ubuntu, Windows và macOS. Đối chiếu kết quả CI riêng.
5. Nếu cần dùng bản đã phục hồi, làm theo [cách cài](../README.md#cài-và-nâng-cấp) và thử Audit trên kho mẫu ở phiên mới.
   Khi chỉ còn tài liệu, giữ riêng ca gốc và thực hiện [diễn tập độc lập](../references/blind-rebuild-audit.md).
   Không suy ra khả năng phục hồi hay phát hiện skill trong client từ kết quả unittest.

```sh
python scripts/check-docs.py --root . --open-rfcs
python scripts/check-docs.py --root . --assess multi-flow
python scripts/check-docs.py --root .
node scripts/check-docs.mjs --root .
python tests/run.py
```
