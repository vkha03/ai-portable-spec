# RFC: <Tên tính năng / Chủ đề phân tích>
Status: EXPLORING
Updated: <YYYY-MM-DD>
<!-- Giá trị Status hợp lệ (BẮT BUỘC giữ dòng Status: trong 5 dòng đầu):
     EXPLORING | READY_TO_BUILD | IMPLEMENTED | REJECTED | SUPERSEDED -->

## 1. Bối cảnh & Mục tiêu
- **Bài toán cần giải quyết:** <Mô tả ngắn>
- **Phạm vi (`In-Scope` / `Non-Goals`):** <Nêu rõ làm gì và cố ý không làm gì>

## 2. Phương án Đã Xét
- **Phương án A:** <Tóm tắt ngắn + ưu/nhược>
- **Phương án B:** <Tóm tắt ngắn + ưu/nhược>

## 3. Phương án Chọn & Lý do *(nếu đã chốt)*
- **Lựa chọn:** `<Phương án X | Chưa chốt>`
- **Lý do chính:** <Lập luận ngắn gọn dựa trên ràng buộc dự án>

## 4. Phương án Đã Loại Bỏ & Lý do *(bắt buộc ghi để phiên sau không đề xuất lại)*
- **<Phương án bị loại>:** <Lý do cụ thể vì sao không dùng>

## 5. Edge Cases, Bảo mật & Rủi ro
- `<Edge case / rủi ro bảo mật / ràng buộc hiệu năng cần xử lý>`

## 6. Câu hỏi Mở
- [ ] `<Câu hỏi cần chốt trước khi chuyển sang READY_TO_BUILD>`

## 7. Promotion Checklist *(thực hiện khi code xong)*
- [ ] Cập nhật đặc tả chính thức vào file `As-Built` tương ứng trong `docs/`
- [ ] Tạo `docs/adr/XXXX-*.md` nếu có quyết định kiến trúc dài hạn
- [ ] Thêm kiểm chứng vào `verify` / Golden Acceptance Scenarios
- [ ] Đổi dòng `Status:` ở đầu file này sang `IMPLEMENTED` (hoặc lưu trữ/dọn)
