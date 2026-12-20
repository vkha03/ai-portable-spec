<a id="ai-portable-spec--310"></a>

# AI-Portable Workspace

**Tiếp tục công việc khi đổi AI, đổi tài khoản hoặc mất lịch sử chat.**

Skill `ai-portable-repo` giúp bạn tổ chức tài liệu đang dùng thành bộ tài liệu chính của workspace. Người tiếp nhận có thể tìm lại quyết định, xem căn cứ và biết bước tiếp theo từ chính các tệp được bàn giao.

Dùng cho dự án phần mềm, khóa học, bộ tài liệu, kho lưu trữ và hồ sơ vụ việc, kể cả khi thư mục không có Git.

[**Tải v3.2.1 khi đã phát hành**](https://github.com/vkha03/ai-portable-spec/releases/tag/v3.2.1) · [Cài đặt](#cài-và-nâng-cấp) · [Dùng trong Codex](#dùng-trong-codex) · [Thử bàn giao](#tiếp-tục-công-việc-sau-apply) · [Công cụ kiểm tra](#check-docs) · [Lịch sử thay đổi](CHANGELOG.md)

## Dùng trong Codex

Nếu đã cài skill, hãy mở **thư mục bạn muốn bàn giao** trong Codex và gửi yêu cầu sau trong chat.

```text
$ai-portable-repo Apply v3.2 cho workspace hiện tại. Tự khảo sát toàn diện, nâng cấp nếu đã có phiên bản cũ, triển khai và kiểm chứng đầy đủ theo skill.
```

Dùng cùng yêu cầu cho workspace mới và workspace đã có khung. Nếu có vùng chỉ đọc, giới hạn người nhận hoặc tài liệu không được phép xuất, hãy nêu rõ trong yêu cầu.

| Bạn muốn | Yêu cầu ngắn | Kết quả |
| --- | --- | --- |
| Biết đang thiếu gì | `$ai-portable-repo Audit workspace này.` | Phát hiện, căn cứ và phần chưa xác minh. |
| Xem trước thay đổi | `$ai-portable-repo Plan nâng cấp workspace này.` | Kế hoạch giữ, gộp hoặc tạo tệp, cách kiểm tra và hoàn tác. |
| Triển khai | `$ai-portable-repo Apply workspace này.` | Cập nhật tài liệu trong phạm vi được ghi, thử bàn giao và báo kết quả. |

`Audit` và `Plan` chỉ đọc, không chạy thử hay ghi tệp. Với `Apply`, AI thực hiện [quy trình trong SKILL.md](SKILL.md). Các lệnh ở phần [Check-docs](#check-docs) chỉ kiểm tra.

### Phân biệt skill và tài liệu của dự án

`SKILL.md`, `references/`, `resources/` và `scripts/` thuộc sản phẩm. Khi Apply, AI điền mẫu trong `resources/` bằng thông tin của workspace đích. `AGENTS.md`, `STATE.md`, `CLAUDE.md` và `docs/` tại gốc kho phát triển phục vụ chính kho đó. Không sao chép các tệp quản lý này vào dự án khác.

### Sau khi triển khai

- **Điểm bắt đầu.** `AGENTS.md` nêu phạm vi, quyền và đường đến nguồn chính. Tiến độ nằm trong `STATE.md` hoặc tại nơi workspace đã dùng để theo dõi công việc.
- **Tài liệu chính được nối lại với nhau.** Quyết định, lý do, ngoại lệ và cách kiểm chứng nằm cạnh nội dung liên quan. Giữ nguồn gốc, bản đã ký, tùy chỉnh và đường tra cứu cũ. Trước khi sửa hoặc gộp, phải lấy lại được bản ngay trước thay đổi, kể cả phần chưa commit.
- **Kết quả bàn giao.** Người nhận biết việc gì đã thử, bằng chứng ở đâu, còn vướng gì và nên làm gì tiếp theo. Chạy lại Apply với cùng đầu vào phải giữ nguyên nội dung và thời gian sửa tệp.

### Chọn loại workspace

AI chọn một **profile chính** theo công việc cần tiếp tục. Profile bổ sung mô tả các phần việc khác trong cùng workspace.

| Profile | Nguồn cần giữ | Một câu hỏi để thử bàn giao |
| --- | --- | --- |
| `software` · Phần mềm | Đặc tả, mã, kiểm thử, hướng dẫn vận hành | Quy tắc tính phí nằm ở đâu và chạy ca nào để kiểm tra đúng ngưỡng? |
| `learning` · Học tập | Học liệu, bài làm, kết quả theo từng người | Bài nào đã tự làm đạt, bài nào mới hoàn thành khi có gợi ý? |
| `knowledge` · Tài liệu | Bản được duyệt, ngày hiệu lực, trang hoặc mục | Tại ngày cần xét, điều khoản nào áp dụng và có ngoại lệ gì? |
| `archive` · Lưu trữ | Danh mục, bản gốc, phiên bản, mốc đối soát | Làm sao biết tệp cùng tên đã bị thay bằng bản khác? |
| `case` · Hồ sơ | Chứng cứ, diễn biến, lời trình bày và mâu thuẫn | Sự kiện nào đã xác minh và nhận định nào còn thiếu căn cứ? |

Ví dụ, một khóa học có thư viện tra cứu dùng chung có thể dùng dòng đầu `AGENTS.md` như sau.

```markdown
<!-- ai-portable-spec: v3.0 | tier: standard | profiles: learning,knowledge -->
```

**Skill 3.2.1 vẫn dùng marker `v3.0`.** Marker mô tả định dạng workspace. Không thay marker bằng số phiên bản skill. Profile đầu tiên quyết định cấu trúc gốc. Danh sách không có khoảng trắng hoặc tên lặp. Mức bảo vệ (`tier`) phụ thuộc vào [rủi ro thực tế](#đánh-giá-lại-mức-yêu-cầu).

## Tiếp tục công việc sau Apply

[Chọn đúng bản theo việc](references/rebuild-blueprint.md#chọn-bản-theo-việc) trước khi review. Ví dụ khi Word đã sửa nhưng PDF chưa xuất lại, kiểm bản làm việc và bản định gửi riêng. Nâng cấp bằng cách gộp hướng dẫn vào lối vào thực dùng và thử lại khi mất chat. Cài skill riêng không cập nhật các kho cũ.

Với kế hoạch nhiều giai đoạn, agent lưu mục tiêu, điểm duyệt và việc còn thiếu khi được phép. Sau việc con, agent đối chiếu tiến độ từng chặng trước khi tiếp tục hoặc báo xong.

Sau Apply, bạn có thể giao việc như thường lệ. AI kết hợp lịch sử chat còn liên quan với tài liệu gốc và chỉ nạp sâu phần cần cho công việc. Khi được phép ghi, AI cập nhật quyết định, lý do và việc dở ngay tại nguồn. Bạn không cần gọi lại skill cho từng câu hỏi.

**Mặc định AI có thể tìm và đọc toàn workspace được giao**, kể cả tệp chưa có trong mục lục và tệp ngoài Git. Giới hạn của người dùng, quy định còn hiệu lực và quyền hệ thống vẫn áp dụng. Quyền đọc, sửa, xuất dữ liệu và gửi cho người khác được xét riêng.

Ví dụ, một bộ kiểm hồ sơ chỉ xét sáu tệp. Khi bạn hỏi hạn nộp, AI vẫn cần tìm thông báo mới của trường ngoài sáu tệp đó nếu được phép. Nếu thông báo mới chỉ là dự thảo, AI phải phân biệt nó với quy định đã có hiệu lực.

### Ngừng dùng hoặc khôi phục tài liệu

Bạn có thể yêu cầu bằng lời ngay trong workspace.

- “Xem trước rollback AI-Portable, chỉ đọc. Cho biết phần nào sẽ được giữ.”
- “Ngừng dùng AI-Portable ở workspace này. Gỡ hướng dẫn tự động, giữ tài liệu.”
- “Khôi phục tài liệu về trước lần Apply đầu tiên. Giữ sửa đổi của tôi, bỏ qua và báo mục xung đột.”

Đây là [quy trình do agent thực hiện](references/rollback.md), không có lệnh CLI tự xóa. Kho cũ thiếu bản trước hoặc sau Apply có thể chỉ gỡ được một phần. Gỡ skill khỏi máy không tự sửa các workspace.

### Thử trong phiên mới

Mở workspace bằng một phiên không có chat cũ. Nếu công cụ không tự đọc hướng dẫn, dùng yêu cầu sau. Có thể thay câu hỏi cuối bằng một việc thật trong [bảng profile](#chọn-loại-workspace).

```text
Đọc riêng AGENTS.md trước để xác định quyền, rồi tìm nguồn liên quan trong phạm vi được phép.
Việc gần nhất đang dừng ở đâu? Nêu căn cứ, phần chưa xác minh và bước tiếp theo có thể làm an toàn.
```

Đối chiếu câu trả lời với một mốc đã kiểm. Sau đó thử làm tiếp một bước có kết quả quan sát được, chẳng hạn chạy lại ca kiểm thử về phí. Ghi riêng kết quả tìm đúng nguồn và kết quả thực hiện. Xem [cách thử khi không có skill](references/blind-rebuild-audit.md#thử-tiếp-nhận-không-cần-skill).

### Nếu mất dữ liệu

Skill không tự sao lưu, đồng bộ tài khoản hay lưu lại một phiên chat đã mất. Muốn khôi phục sau sự cố, cần bản sao độc lập, khóa và cách lấy lại quyền truy cập. Hãy [diễn tập ở nơi tách biệt](references/blind-rebuild-audit.md#4-diễn-tập-độc-lập-khi-được-yêu-cầu), kiểm riêng việc dựng lại hành vi, lấy lại đúng tài sản và sử dụng được dữ liệu sau phục hồi.

## Cài và nâng cấp

**Cài skill một lần cho Codex. Chạy Apply riêng trên từng workspace.** Nếu đã có bản cài, xem [cách nâng cấp](#đã-có-bản-cũ) trước khi tải. Cập nhật skill không tự thay đổi tài liệu trong workspace cũ.

### Cài từ bản phát hành

Gói cài đặt chứa 20 tệp, gồm skill, hướng dẫn, mẫu và công cụ. Mã nguồn theo tag có thêm tài liệu phát triển, kiểm thử và cấu hình CI.

1. Tải [ai-portable-repo-v3.2.1.zip](https://github.com/vkha03/ai-portable-spec/releases/download/v3.2.1/ai-portable-repo-v3.2.1.zip) và [SHA256SUMS](https://github.com/vkha03/ai-portable-spec/releases/download/v3.2.1/SHA256SUMS). So SHA-256 của ZIP với mốc tin cậy trước khi giải nén. Trên PowerShell, chạy `Get-FileHash .\ai-portable-repo-v3.2.1.zip -Algorithm SHA256` trong thư mục tải xuống.
2. Giải nén vào thư mục tạm. Đặt thư mục `ai-portable-repo` vào `~/.agents/skills/` nếu đích còn trống. Kiểm tra đường dẫn cuối là `~/.agents/skills/ai-portable-repo/SKILL.md`.
3. Mở phiên Codex mới. Kiểm tra `metadata.version` trong `SKILL.md` và thử `$ai-portable-repo Audit workspace này.` trên một thư mục được phép đọc.

### Cài bằng Git

Nếu chọn Git, chạy **một** trong hai lệnh sau với thư mục đích chưa tồn tại. Ví dụ ghim bản [v3.2.1](https://github.com/vkha03/ai-portable-spec/releases/tag/v3.2.1).

**PowerShell**

```powershell
git clone --branch v3.2.1 https://github.com/vkha03/ai-portable-spec.git "$env:USERPROFILE\.agents\skills\ai-portable-repo"
```

**macOS hoặc Linux**

```sh
git clone --branch v3.2.1 https://github.com/vkha03/ai-portable-spec.git "$HOME/.agents/skills/ai-portable-repo"
```

### Đã có bản cũ

Kiểm tra đường dẫn Codex thực sự nạp và đích của liên kết thư mục nếu có. Nếu thư mục skill trỏ tới kho phát triển, Codex có thể thấy cả thay đổi chưa commit. Giữ một bản đang bật, tránh cài trùng trong `~/.codex/skills/`.

Sao lưu tùy chỉnh, đối chiếu với [bản phát hành](https://github.com/vkha03/ai-portable-spec/releases) rồi hợp nhất phần cần nâng cấp. Mở từng workspace đích, dùng `Audit` nếu cần xem hiện trạng, sau đó `Apply` và thử tiếp nhận. Với workspace đã có marker `v3.0`, vẫn cần rà hướng dẫn, nguồn và việc dở.

## Kiểm tiến độ và chuẩn bị phục hồi

[Guard](references/guard.md) là công cụ thử nghiệm tùy chọn dùng Python 3.10+. Lệnh `check` đối chiếu các chặng đã khai báo với bằng chứng và báo cáo. Lệnh `snapshot` lưu các tệp đã chọn ở nơi riêng. Lệnh `rollback` mặc định chỉ xem trước và có thể dựng bản sao ở thư mục mới. Xem [cách xử lý xung đột](references/rollback.md) trước khi gỡ. Không có hook nào tự bật khi cài skill.

## Check-docs

Dùng [Python 3.10+](scripts/check-docs.py) **hoặc** [Node.js 20+](scripts/check-docs.mjs). Hai bản chạy độc lập bằng thư viện chuẩn. Chạy từ thư mục skill đã tin cậy. Thay `PATH` bằng đường dẫn thật đến thư mục gốc được phép kiểm tra. Checker từ chối `--root` trỏ trực tiếp tới symlink hoặc junction. Nếu bỏ `--root`, công cụ kiểm thư mục làm việc hiện tại.

**Chỉ chạy kiểm tra toàn bộ hoặc `--open-rfcs` khi được phép duyệt cả cây và xuất chẩn đoán**, kể cả tên tệp. Nếu chỉ được đọc một phần, dùng bản bàn giao đã lọc hoặc đối chiếu thủ công. Không chạy mã từ kho chưa tin cậy.

Chọn một runtime và chạy từng lệnh riêng. Xem mã thoát ngay sau mỗi lệnh bằng `$LASTEXITCODE` trong PowerShell hoặc `echo $?` trong shell POSIX. Lệnh liệt kê RFC có thể thành công dù kiểm tra cấu trúc vừa thất bại.

```sh
python scripts/check-docs.py --root "PATH"
python scripts/check-docs.py --root "PATH" --open-rfcs
```

```sh
node scripts/check-docs.mjs --root "PATH"
node scripts/check-docs.mjs --root "PATH" --open-rfcs
```

| Chế độ | Phạm vi | Cách đọc kết quả |
| --- | --- | --- |
| Mặc định | Cấu trúc, liên kết Markdown cục bộ, trạng thái đề xuất (RFC), ô mẫu còn sót và một số mẫu bí mật | `0` đạt hoặc chỉ có cảnh báo, `1` vi phạm hoặc lỗi đọc, `2` sai đối số. |
| `--open-rfcs` | Liệt kê vị trí và trạng thái `EXPLORING` hoặc `READY_TO_BUILD` | Kiểm mã thoát kể cả khi không có dòng nào. Trạng thái sai vẫn gây lỗi. |
| `--assess` | Đọc marker gốc và so với tín hiệu được cung cấp | [Đánh giá mức bảo vệ](#đánh-giá-lại-mức-yêu-cầu) riêng. Không dùng cùng `--open-rfcs`. |

### Cấu trúc cần kiểm

Với `software`, mọi mức đều cần `AGENTS.md` và `STATE.md`. Bảng sau ghi phần bổ sung cho định dạng v2.1 và v3.0.

| Mức | Tệp hoặc mục bắt buộc |
| --- | --- |
| `lite` | `docs/spec.md` có mục `## RFC`. |
| `standard` | `docs/README.md`, `docs/rfc/_template.md`, `CHANGELOG.md` và `.env.example`. |
| `full` | Như Standard và thêm ít nhất một bản ghi quyết định kiến trúc (ADR) trong `docs/adr/`. |

Với profile chính khác, `AGENTS.md` cần liên kết Markdown cục bộ đến một tệp nguồn hoặc danh mục khác có nội dung. Đặt liên kết đầy đủ trên một dòng, ngoài khối mã. Nếu dùng định nghĩa tham chiếu, phải có chỗ sử dụng. Tệp Markdown chỉ chứa khoảng trắng, ký tự điều khiển hoặc định dạng không đủ làm nguồn. Có thể giữ tiến độ ngay trong danh mục. Xem [cấu trúc theo loại workspace](references/rebuild-blueprint.md#chọn-mức-và-cấu-trúc).

### Khi có cảnh báo hoặc lỗi

- `TEMPLATE_FIELD` báo ô hướng dẫn của mẫu v3.0 còn nguyên. Điền dữ kiện đã kiểm, đánh dấu phần chưa rõ hoặc bỏ mục không áp dụng.
- Mỗi RFC hoặc chủ đề Lite cần đúng một khai báo `Status` trong năm dòng đầu. Dòng thụt như mã không được tính. Rà cảnh báo khi RFC đã triển khai còn nằm trong thư mục đang theo dõi, đề xuất bị thay thế thiếu liên kết hoặc đề xuất sẵn sàng vẫn còn điểm chờ xác nhận.
- Workspace v2.1 giữ marker dạng `<!-- ai-portable-spec: v2.1 | tier: lite -->` cho đến khi nâng cấp. V2 có cảnh báo `LEGACY_V2`. Rà thủ công v1 và định dạng chưa biết.

Checker duyệt cả Markdown chưa commit, kể cả trong `.agents` và gói con. Danh sách bỏ qua độc lập với `.gitignore`, gồm `.git`, thư mục thư viện, bản dựng, `docs/archive` và liên kết tượng trưng. Kiểm liên kết không xác nhận website hay tiêu đề đích. Phép dò bí mật trên Markdown và `.env.example` có giới hạn. Xem [quy tắc và ngoại lệ](docs/as-built.md#kiểm-tài-liệu).

## Đánh giá lại mức yêu cầu

Rà lại khi thay đổi người dùng, dữ liệu, quyền, tích hợp hoặc yêu cầu phục hồi. Số tệp tăng có thể khiến bạn cần chia lại mục lục. **Chọn mức theo rủi ro cao nhất** trong phần dùng chung.

| Tín hiệu | Khi dùng | Mức tối thiểu |
| --- | --- | --- |
| `low` | Một luồng đơn giản, đã xác nhận ít rủi ro | Lite |
| `multi-flow`, `shared` | Nhiều luồng hoặc nhiều bên phối hợp | Standard |
| `sensitive`, `money`, `complex-access` | Dữ liệu nhạy cảm, tiền thật hoặc quyền phức tạp | Full |
| `critical-recovery`, `production`, `critical-integration` | Phục hồi trọng yếu, dữ liệu production hoặc tích hợp rủi ro cao | Full |
| `volume` | Chỉ tăng khối lượng | Chưa xác định |
| `unknown` | Còn điều kiện chưa rõ | Cần rà thêm |

Truyền một danh sách viết thường, dùng dấu phẩy, không có khoảng trắng hoặc tín hiệu lặp. Ví dụ với kho Standard sắp xử lý dữ liệu nhạy cảm, hai lệnh sau cho cùng kết quả.

```sh
python scripts/check-docs.py --root "PATH" --assess multi-flow,sensitive
node scripts/check-docs.mjs --root "PATH" --assess multi-flow,sensitive
```

```text
[ASSESS] declared=standard required=full action=UPGRADE verified=no
```

- `UPGRADE` (mã 1) khi mức cần thiết cao hơn khai báo, kể cả khi còn điều chưa rõ. Dừng thao tác thiếu kiểm soát và [rà điều kiện nâng cấp](references/rebuild-blueprint.md#đánh-giá-lại).
- `REVIEW` (mã 1) khi chưa cần nâng theo bằng chứng hiện có nhưng còn `unknown` hoặc chỉ có `volume`. Khi chưa suy ra được mức, kết quả ghi `required=unknown`.
- `KEEP` (mã 0) cho trường hợp còn lại, kể cả khi mức khai báo cao hơn mức cần thiết. Lỗi đọc hoặc marker trả 1, sai đối số trả 2.

`verified=no` nghĩa là công cụ chỉ so tín hiệu được cung cấp. Nó không kiểm quyền thực tế, tự sửa marker hay chạy nền. Việc nâng cấp cần được thực hiện và kiểm chứng trong một phiên làm việc.

## Đối chiếu dòng quan trọng

Dùng [review-facts.py](scripts/review-facts.py) khi có hai tệp văn bản UTF-8 độc lập được phép đọc toàn bộ. Chọn số dòng vật lý của **bản tham chiếu đã duyệt**, đếm từ 1. Ví dụ sau so hai điều khoản ở dòng 8 và 11, kể cả khi chúng đã chuyển vị trí trong bản làm việc. Thay hai đường dẫn mẫu bằng đường dẫn tuyệt đối đến tệp của bạn.

```sh
python -I -B scripts/review-facts.py --reference "/data/approved.md" --current "/data/working.md" --line 8 --line 11
```

| Kết quả | Ý nghĩa |
| --- | --- |
| `0 · MATCH` | Mỗi dòng chọn khớp duy nhất sau khi chuẩn hóa khoảng trắng. Với bảng đơn giản, ô đầu là khóa duy nhất và công cụ so cả hàng. |
| `1 · REVIEW` | Dòng hoặc khóa trong bản hiện tại bị thiếu, thay đổi hoặc trùng. Mở nguồn để xem lý do trước khi sửa. |
| `2 · BLOCKED` | Đầu vào không hợp lệ, không đọc được hoặc bản tham chiếu mơ hồ. |

- Dùng Python 3.10+. Chỉ định mỗi đường dẫn một lần. Số dòng phải là số nguyên dương viết bằng chữ số ASCII.
- Dùng hai tệp cục bộ khác nhau. Tránh `..`, tệp có nhiều liên kết cứng và đường dẫn qua symlink hoặc junction, kể cả ở thư mục cha. Đường dẫn tương đối được tính từ thư mục chạy lệnh.
- Công cụ bỏ dòng trắng, đoạn trích dẫn kể cả dòng nối, chú thích HTML đơn giản, mã thụt lề, khối mã có hàng rào và khối `pre` hoặc `code` mở đầu dòng. Tách trích dẫn khỏi dữ kiện bằng dòng trắng. Kiểm thủ công với cú pháp lồng nhau hoặc bảng có dấu phân cột trong ô.

**Một câu có thể vẫn khớp khi văn bản đã hết hiệu lực.** Trước khi kết luận, [đối chiếu tại nguồn](references/blind-rebuild-audit.md#đối-chiếu-dữ-kiện) để tìm bản thay thế, ngoại lệ, phạm vi áp dụng và ngày hiệu lực.

## Rà soát khi mã thay đổi

Với kho Git, [review-changes.py](scripts/review-changes.py) giúp tìm tài liệu mô tả hành vi hiện tại (As-Built) cần xem lại. Chạy bằng Python 3.10+ từ thư mục skill, với `PATH` trỏ tới gốc kho cần kiểm tra.

```sh
python scripts/review-changes.py --root "PATH"
python scripts/review-changes.py --root "PATH" --base HEAD --scope src/orders=docs/orders.md --scope src/auth=docs/security.md
```

Mặc định, mốc so sánh là commit gần nhất sửa `STATE.md` ở gốc, dự phòng bằng `HEAD`. Công cụ xét cả thay đổi đã stage, chưa stage và tệp mới chưa bị Git bỏ qua. Mỗi `--scope` ghép một tệp hoặc thư mục nguồn với một tài liệu, đánh số từ 1 theo thứ tự nhập.

`DOC_REVIEW` đề nghị rà lại, `DOC_MISSING` báo thiếu đích và `DOC_TOUCHED` nhắc kiểm hành vi dù cả mã và tài liệu đã đổi. Cảnh báo vẫn trả 0. Mã 2 báo không kiểm được. Nếu không có Git, so trực tiếp với bản lưu và nêu phần lịch sử còn thiếu. Xem [quy tắc chọn đường dẫn](docs/as-built.md#rà-soát-theo-git).

## Kiểm thử chính skill

Phần này dành cho người phát triển `ai-portable-spec`. Đọc riêng [AGENTS.md](AGENTS.md) để xác định quyền trước, rồi mở phần được phép của [STATE.md](STATE.md) và [bản đồ tài liệu](docs/README.md). Kho này dùng `software`, mức Standard, marker `v3.0`.

Từ gốc kho, khi được phép duyệt và chạy thử, dùng Git, Python 3.10+ và Node.js 20+.

```sh
python scripts/check-docs.py --root .
node scripts/check-docs.mjs --root .
python tests/run.py
```

Bộ kiểm thử dựng workspace tạm, chạy cả hai checker, kiểm mẫu, cảnh báo Git và lối vào `CLAUDE.md`. [CI](.github/workflows/verify.yml) chạy cùng lệnh cuối. Đọc cả cảnh báo và ca bỏ qua. Kiểm cấu trúc đạt vẫn cần [thử bàn giao và phục hồi](references/blind-rebuild-audit.md).

[Mốc phát hành 3.2.1](docs/as-built.md#mốc-phát-hành-321) · [Kiểm định 3.0.0](docs/release-validation.md) · [Kế hoạch ban đầu](docs/workspace-v3.md)
