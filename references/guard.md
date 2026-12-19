# Kiểm tiến độ và dựng bản phục hồi riêng

Công cụ thử nghiệm tùy chọn, Python 3.10+, thư viện chuẩn. Không tự cài hook. Dùng script đã kiểm từ nơi tin cậy, chỉ trong thư mục riêng không có tiến trình khác thay đổi. Audit và Plan không tạo mốc. Tôn trọng lệnh dừng và quyền mới nhất trước mọi thao tác.

## Kiểm tiến độ

Tạo kế hoạch JSON UTF-8 ngoài workspace khi được phép. Ví dụ trên Linux với thư mục gốc đã chuẩn hóa.

```json
{"task":"ABC","goal":"Kiểm thử bản thử","root":"/work/demo","steps":{"A4":"So đối chứng","B7":"Kiểm lại"}}
```

Ghi riêng SHA-256 của byte kế hoạch tại nơi tin cậy. Tiến độ ngoài workspace có dạng sau. Thay các giá trị HASH bằng SHA-256 chữ thường tương ứng.

```json
{"plan":"HASH","status":"active","done":{"A4":{"path":"docs/results.md","sha256":"HASH"}}}
```

Chạy từ kho skill với đường dẫn phù hợp.

```sh
python -I scripts/portable_guard.py check --root /work/demo --plan /private/plan.json HASH --progress /private/progress.json --report /private/report.txt
```

Ghi việc con như Apply thành bước riêng nếu thuộc kế hoạch. Khi Stop trả pending, xem mã bước thiếu bằng chứng. Khi trả report, xem mã còn thiếu trong báo cáo. Chỉ dùng mã công khai vì chúng có thể xuất hiện trong lời nhắc.

Mã 0 cần complete, đủ minh chứng còn khớp và mỗi dòng báo cáo bắt đầu bằng [ABC], [A4] hoặc [B7] kèm nội dung, đủ cả ba. Mã 1 khi chưa đạt, kể cả blocked, approval, cancelled. Mã 2 khi đầu vào lỗi. Đối chiếu ngữ nghĩa bằng người đọc, kiểm quyền và kết quả thật. Cùng một tệp có thể chứng minh nhiều bước. Băm không xác minh tác giả hay chất lượng.

Với [Codex hooks](https://developers.openai.com/codex/hooks/), thay check bằng stop, thay --report FILE bằng --session ID thật đã chốt. Dùng đường dẫn tuyệt đối, không ghép lệnh từ đầu vào. Chỉ bật sau khi chủ phiên duyệt. Đọc JSON Stop từ stdin, chỉ đề nghị xem lại một lần khi đúng phiên, đúng cwd và stop_hook_active là false. Cho dừng khi hủy, chờ duyệt, bị chặn hoặc đã nhắc. Nếu người dùng đổi ý, ưu tiên lệnh mới, cập nhật tiến độ trước khi kiểm. Thiếu sự kiện, lỗi cấu hình hoặc chưa duyệt hook thì không bảo đảm nhắc. Không dùng làm cơ chế kiểm soát quyền.

## Phục hồi

Chọn rõ từng đường dẫn tương đối kể cả tệp dự định tạo. Trước Apply, sau Apply và ngay trước khi gỡ, chạy lệnh đầu với ba tên mới và cùng danh sách. Lưu ba băm in ra độc lập. Mốc chứa nguyên nội dung ở dạng base64, không mã hóa bảo mật. Không đưa bí mật vào mốc. Kiểm quyền thư mục và lưu bản độc lập được phép.

```sh
python -I scripts/portable_guard.py snapshot --root /work/demo --out /private/before.json AGENTS.md docs/start.md
python -I scripts/portable_guard.py rollback --root /work/demo --before /private/before.json OLD --after /private/after.json NEW --current /private/current.json NOW
```

Mặc định chỉ xem. Thêm --stage /private/new-folder để dựng riêng phần đã chọn trong thư mục mới. Nếu được duyệt riêng cho tệp mới chưa đổi, thêm --omit docs/start.md để bỏ nó khỏi bản dựng. Không xóa nguồn. Tệp còn bằng sau Apply được đưa về byte gốc nếu có. Giữ sửa riêng và báo conflict khi cả hai phía thay đổi. Tệp mất cần xét riêng. Mã 1 còn việc phải xét, 2 lỗi thì bỏ bản dựng dở. Mã 0 vẫn cần kiểm liên kết, ý nghĩa, phần ngoài danh sách và so lại nguồn trước khi [gỡ theo quyền](rollback.md).

Giới hạn 1.024 đường dẫn, tổng 8 MiB mỗi mốc, JSON tối đa 16 MiB. Chỉ tệp thường, không liên kết, không lưu ACL, timestamp, luồng phụ, chỉ mục Git hay thư mục rỗng. Không chống tráo đường dẫn đồng thời, mount bí danh hay người sửa được cả mốc lẫn băm. Không dùng trên cây không tin cậy.
