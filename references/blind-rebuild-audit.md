# Tự Kiểm chứng 2 Lớp & Quy trình Bàn giao (`ai-portable-spec: v2`)

Tài liệu tham chiếu cho **Pha 4** của skill `ai-portable-repo`.

---

## Lớp 1 — Kiểm chứng Thực thi (`verify` & `check-docs`)

1. Chạy thực tế lệnh kiểm tra tài liệu (`node scripts/check-docs.mjs` hoặc `python scripts/check-docs.py`) và chạy trọn lệnh `verify` của dự án **sau lần chỉnh sửa file cuối cùng**.
2. Toàn bộ cổng **mới dựng** (`check-docs`, `check-arch` nếu có) BẮT BUỘC `PASS` 100% (exit code `0`).
3. **Xử lý lỗi sẵn có ở `In-Flight` / `Brownfield`:**
   - Nếu lint, typecheck hoặc test sẵn có của mã nguồn cũ đang `FAIL`, **TUYỆT ĐỐI KHÔNG** tự ý refactor mù logic nghiệp vụ cũ và **KHÔNG** tắt rule/xóa test để ép xanh.
   - Ghi nhận trung thực trạng thái lỗi sẵn có vào mục `Baseline Known Debt` trong `STATE.md` và tách bạch rõ trong báo cáo bàn giao: *Cổng mới dựng: PASS* vs *Baseline Known Debt (sẵn có trước chuẩn hóa)*.
4. Không bao giờ báo `PASS` cho bất kỳ lệnh nào chưa chạy thật sau chỉnh sửa cuối.

---

## Lớp 2 — Kiểm toán `Blind-Rebuild Audit` (6/6 Nhị phân trên vùng `As-Built`)

Thực hiện bài kiểm tra tư duy nghiêm ngặt: **giả định toàn bộ mã nguồn và `tests/` đã bị xóa sạch**, chỉ còn `AGENTS.md` + `STATE.md` + `docs/` (`As-Built`) + `.env.example`. Đọc lại từng file vừa viết và tự chấm ĐẠT/CHƯA ĐẠT từng tiêu chí:

1. **[ ] Schema, Hợp đồng & Tương thích Dữ liệu Cũ:**
   - Có đủ định nghĩa bảng/cột/kiểu/ràng buộc/index/RLS/RPC, hợp đồng API/CLI/Event, và mọi hằng số mã hóa/AAD/định dạng backup để bản dựng lại đọc & giải mã được 100% dữ liệu backup cũ không?
2. **[ ] Nghiệp vụ, Công thức, State Machine & Edge Cases:**
   - Có đủ mọi route/màn hình/lệnh, công thức tính toán chính xác, vòng đời trạng thái, quy tắc múi giờ/locale, edge cases, fallback và Non-Goals không?
3. **[ ] Bảo mật, Phân quyền & Vùng cấm:**
   - Có đủ mô hình Auth/Session/MFA/Fail-Closed, ma trận phân quyền, quy tắc mã hóa/che dữ liệu, cấm rò rỉ cache/log và danh sách vùng cấm không?
4. **[ ] Giao diện & Trải nghiệm Cốt lõi (hoặc ghi rõ `N/A — không có UI`):**
   - Nếu có UI: đủ design tokens, bố cục Desktop vs Mobile, chuẩn component, ngôn ngữ hiển thị, phím tắt và hành vi tương tác chính không?
5. **[ ] Hạ tầng, Thứ tự Rebuild & Kiểm kê Tài sản Nhị phân:**
   - Có đủ `External Topology` (0 secret), `.env.example`, trình tự dựng lại từng bước từ thư mục trắng, bảng `Asset & Data Inventory` (ảnh/media/backup ngoài Git) và quy ước off-site backup bộ tài liệu không?
6. **[ ] Ma trận Kịch bản Nghiệm thu Cốt lõi (`Golden Acceptance Scenarios`):**
   - Đủ kịch bản Given/When/Then & bất biến để viết lại bộ kiểm thử và xác minh bản dựng lại khớp 100% hành vi gốc không?

**Quy tắc bắt buộc:** Bất kỳ tiêu chí nào chưa ĐẠT phải bổ sung ngay vào đúng file `As-Built` tương ứng (hoặc gắn nhãn `[CẦN XÁC NHẬN]` nếu code/Git không có thông tin và người dùng bỏ qua ở Pha 2) rồi chạy lại `check-docs` trước khi bàn giao.

---

## Mẫu Báo cáo Bàn giao Gọn (5 Mục)

Kết thúc Pha 4 bằng đúng 5 mục ngắn gọn, rõ ràng:

1. **Phân loại & Danh sách File:** `Mode`, `Tier` (kèm cờ `Monorepo` nếu có) và danh sách file đã tạo mới / hợp nhất.
2. **Kết quả chạy thực tế `verify`:** Lệnh đã chạy, kết quả thực tế (tách rõ cổng mới `PASS` vs `Baseline Known Debt` nếu có, kèm mọi warning từ `check-docs`).
3. **Kết quả `Blind-Rebuild Audit`:** Điểm `6/6` (ghi rõ từng mục và `N/A` nếu không có UI).
4. **Danh sách `[CẦN XÁC NHẬN]` còn mở:** Liệt kê theo file (hoặc ghi *Không có*).
5. **3 Câu lệnh Copy-Paste Sẵn** *(tùy biến tên file/lệnh `verify` khớp đúng dự án vừa chuẩn hóa)*:

### Mẫu 3 Câu lệnh Bàn giao

**(a) Mở phiên làm việc chuẩn** *(dành cho AI/web chat không tự đọc `AGENTS.md`)*:
```text
Hãy đọc AGENTS.md và STATE.md, kiểm tra `git status --short` (và `git log` sau lần commit STATE.md gần nhất nếu có), quét nhanh trạng thái các file trong docs/rfc/, sau đó xác nhận đã nắm ngữ cảnh và kích hoạt cơ chế Guarded Auto-RFC trước khi trao đổi hoặc sửa code.
```

**(b) Chốt / ép lưu phiên thảo luận hiện tại** *(dùng khi muốn khóa RFC sang `READY_TO_BUILD` hoặc khi phiên dài không thấy dòng biên nhận `📝 Auto-RFC:`)*:
```text
Chốt phiên thảo luận này (KHÔNG sửa code và KHÔNG ghi vào tài liệu As-Built): chưng cất toàn bộ quyết định, phương án đã loại bỏ + lý do, edge cases và câu hỏi mở vào docs/rfc/<chủ-đề>.md (cập nhật Status phù hợp), lọc sạch mọi dữ liệu nhạy cảm/PII, và cập nhật mốc tóm tắt vào STATE.md nếu đây là mốc chốt chính.
```

**(c) Kích hoạt dựng lại toàn bộ dự án từ con số 0** *(khi chỉ còn bộ `AGENTS.md` + `STATE.md` + `docs/`)*:
```text
Toàn bộ mã nguồn dự án đã mất, hiện chỉ còn AGENTS.md, STATE.md và thư mục docs/. Hãy đọc toàn bộ tài liệu As-Built theo thứ tự trong docs/README.md và docs/runbook.md, lập kế hoạch tái tạo 100% hành vi, schema, hằng số tương thích dữ liệu cũ, bảo mật và kịch bản nghiệm thu cốt lõi, liệt kê các tài sản nhị phân/backup cần nạp từ Asset & Data Inventory, và chốt kế hoạch trước khi bắt đầu dựng code.
```
