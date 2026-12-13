---
name: ai-portable-repo
description: >-
  Chuẩn hóa, nâng cấp hoặc kiểm toán bất kỳ kho mã nguồn nào thành chuẩn
  AI-Portable & Rebuildable Repository (ai-portable-spec: v2) với khung 2 tầng
  (AGENTS.md ≤ 150 dòng + docs/ On-Demand tách As-Built vs docs/rfc/), cơ chế
  Guarded Auto-RFC chống mất phân tích khi xóa phiên chat, cổng verify OS-agnostic
  (check-docs) và kiểm toán Blind-Rebuild Audit 6/6. Kích hoạt khi người dùng yêu
  cầu chuẩn hóa repo cho AI, dựng/nâng cấp AGENTS.md/STATE.md/docs, nâng chuẩn
  từ ai-portable-spec v1 lên v2, hoặc kiểm toán khả năng tái tạo từ con số 0.
  KHÔNG kích hoạt cho các phiên code/hỏi-đáp tính năng thường nhật trong repo
  đã chuẩn hóa (các phiên đó tuân thủ trực tiếp AGENTS.md của chính repo).
---

# AI-Portable & Rebuildable Repository (`ai-portable-spec: v2`)

Chuẩn hóa kho mã nguồn hiện tại thành một **AI-Portable & Rebuildable Repository** đạt đồng thời 3 mục đích:
1. **Độc lập AI & lịch sử chat (cả code lẫn phân tích):** Bất kỳ AI nào mở repo lần đầu đều nắm đúng cả hiện trạng mã nguồn lẫn các quyết định phân tích tiền-triển-khai mà không cần lịch sử hội thoại cũ.
2. **Ngữ cảnh bám sát thực tế, tách rõ `As-Built` vs `RFC`:** Thay đổi thực tế lẫn tri thức thảo luận đều được chưng cất tự động có kiểm soát đúng chỗ (`Guarded Auto-RFC`), không conflict `STATE.md` và không phình rác.
3. **Tái tạo 100% từ con số 0 (`Rebuild-Ready`):** Dù mất sạch mã nguồn và `tests/`, chỉ cần còn bộ tài liệu cùng bản sao dữ liệu/tài sản nhị phân đi kèm là bất kỳ AI nào cũng dựng lại hoàn chỉnh 100% hành vi, dữ liệu, bảo mật và trải nghiệm tương đương.

## Ràng buộc An toàn Bắt buộc (KHÔNG ĐƯỢC VI PHẠM)
- **Không phá code cũ (`Non-Destructive`):** TUYỆT ĐỐI KHÔNG tự ý refactor logic nghiệp vụ đang chạy, KHÔNG xóa file hiện có, KHÔNG chạy migrate/deploy production, KHÔNG `git push`.
- **Hợp nhất, không ghi đè:** Nếu repo đã có `AGENTS.md`, `README.md`, `docs/`, script hoặc CI, BẮT BUỘC giữ nguyên cấu trúc tốt đang hoạt động và hợp nhất bảo toàn mọi quyết định cũ; KHÔNG đổi tên/di chuyển hàng loạt file đang dùng gây đứt liên kết.
- **Không tự bịa (`Zero Fabrication`):** Mọi chi tiết code và Git không chứng minh được BẮT BUỘC hỏi ở Pha 2 hoặc gắn nhãn `[CẦN XÁC NHẬN]`.
- **Không lộ bí mật (`Zero Secret`):** CẤM TUYỆT ĐỐI ghi API key, token, mật khẩu, connection string hoặc dữ liệu cá nhân nhạy cảm (PII)/payload thật vào tài liệu, RFC, `.env.example` hay script.
- **Không lưu chat thô & không trộn `RFC` vào `As-Built`:** CẤM chép nguyên văn lịch sử hỏi-đáp vào repo; mọi phân tích chưa triển khai chỉ được chưng cất vào ngăn `RFC` tách biệt, TUYỆT ĐỐI KHÔNG ghi lẫn vào `As-Built` hay sửa code khi chỉ đang thảo luận.
- **Không gian lận kiểm thử:** CẤM xóa test, bỏ qua test hoặc hạ luật lint/type để ép cổng kiểm tra xanh.
- **Bằng chứng thật:** Chỉ báo `PASS` cho lệnh vừa chạy thực tế sau lần chỉnh sửa cuối; luôn tách bạch rõ phần đã chạy thật vs chỉ đọc mã.

---

## Quy trình Thực thi (4 Pha Tuần tự)

### Pha 1 — Khảo sát Chỉ-đọc & Phân loại (KHÔNG sửa file)
Kiểm tra cấu trúc thư mục, runtime/stack, schema/API, config build/test/CI, tài liệu hiện có và trạng thái/lịch sử Git (nếu có) để xác định:
1. **Chế độ (`Mode`):** `Greenfield` (chưa có code nghiệp vụ) | `In-Flight` (đang build dở) | `Brownfield` (đã có sản phẩm/code cũ) | `Upgrade` (đã có `ai-portable-spec: v1` hoặc `AGENTS.md` cũ cần nâng lên `v2`).
2. **Cấp độ (`Tier`):**
   - `Lite`: script / prototype / < 15 file mã nguồn.
   - `Standard`: ứng dụng web, mobile, API hoặc service vừa.
   - `Full`: hệ thống dài hạn có DB production, bảo mật phức tạp, nhiều module hoặc nhiều tích hợp ngoài.
   - Gắn thêm cờ `Monorepo` nếu có nhiều sub-project khác stack trong cùng repo.
3. **Ngôn ngữ tài liệu:** Theo ngôn ngữ hiện tại của repo; nếu repo mới hoàn toàn thì dùng **tiếng Việt**.

### Pha 2 — Chốt Tri thức Ngoài Code (Cổng dừng tối đa 5 câu)
Chỉ hỏi người dùng **tối đa 5 câu ngắn gọn** cho những thông tin code và Git không tự chứng minh được (bỏ qua câu nào đã rõ):
- Mục tiêu cốt lõi, đối tượng sử dụng và các luồng sống còn của sản phẩm.
- Vùng cấm đụng, phần đang đóng băng hoặc quyết định lịch sử không được phá.
- Hạ tầng ngoài Git (cloud/DB/CI/region, nơi quản lý secret — KHÔNG lấy giá trị secret) và nơi lưu trữ tách rời cho tài sản nhị phân/backup dữ liệu.
- Các ý tưởng/tính năng đang bàn dở ngoài code cần đưa sẵn vào ngăn `RFC` (nếu có).
- Với `Greenfield`: stack, ranh giới kiến trúc và những thứ cố ý không làm (để lập `ADR-0001`).

Nếu người dùng yêu cầu chạy theo mặc định hoặc bỏ qua chi tiết nào, gắn `[CẦN XÁC NHẬN]` rồi chuyển ngay sang Pha 3.

### Pha 3 — Dựng / Hợp nhất Khung 2 Tầng (`Always-Load` + `On-Demand`)
Đọc [references/rebuild-blueprint.md](./references/rebuild-blueprint.md) trước khi bắt đầu tạo tài liệu.

*Phân chặng bắt buộc cho `Tier = Full` hoặc `Brownfield` lớn:* thực hiện tuần tự 4 chặng (**Chặng 1:** `AGENTS.md` + shim + `STATE.md` + `docs/README.md` + `docs/rfc/_template.md` → **Chặng 2:** Lớp `What & Rules` → **Chặng 3:** Lớp `How & Ops` → **Chặng 4:** Cổng `verify`/`check-docs`/`check-arch`) để không cắt xén chi tiết khi ngữ cảnh dài.

1. **Dựng / hợp nhất tầng `Always-Load` & cầu nối mỏng:**
   - Dùng mẫu [resources/AGENTS.md.tmpl](./resources/AGENTS.md.tmpl) — BẮT BUỘC giữ `AGENTS.md ≤ 150` dòng, dòng đầu `<!-- ai-portable-spec: v2 | tier: <lite|standard|full> -->`, 100% trung lập công cụ AI, tích hợp trọn vẹn 4 ngưỡng cập nhật & cơ chế `Guarded Auto-RFC` (4 tín hiệu kích hoạt + 5 hàng rào kiểm soát).
   - Nếu `Monorepo`: tạo `AGENTS.md` con (≤ 80 dòng) trong từng sub-project cho quy tắc riêng của stack đó.
   - Dùng [resources/CLAUDE.md.tmpl](./resources/CLAUDE.md.tmpl) (đúng 3 dòng). Chỉ tạo thêm shim mỏng tương ứng (`.cursor/rules/`, `.github/copilot-instructions.md`, `.windsurfrules`...) nếu repo đã dùng công cụ tương ứng.
   - Dùng [resources/STATE.md.tmpl](./resources/STATE.md.tmpl) — BẮT BUỘC `≤ 60` dòng, TUYỆT ĐỐI KHÔNG ghi tay commit hash và không ép cập nhật từng lượt thảo luận.
2. **Dựng / hợp nhất tầng `On-Demand` (`As-Built` + `RFC`):**
   - Triển khai đúng theo `Tier` trong [references/rebuild-blueprint.md](./references/rebuild-blueprint.md).
   - Với `Standard`/`Full`, dùng [resources/docs-readme.md.tmpl](./resources/docs-readme.md.tmpl) và [resources/rfc-template.md](./resources/rfc-template.md) (đặt `Status:` trong 5 dòng đầu để quét đầu phiên siêu nhẹ).
3. **Thiết lập cổng kiểm chứng `verify` đa HĐH (`OS-Agnostic`):**
   - Cài đặt **1 lệnh `verify` duy nhất** theo stack (`npm run verify`, `make verify`, `just verify` hoặc script runtime chính).
   - Sao chép script phù hợp từ skill vào thư mục `scripts/` của repo dự án:
     - Stack Node/JS/TS: [scripts/check-docs.mjs](./scripts/check-docs.mjs)
     - Stack Python hoặc đa ngôn ngữ có Python 3: [scripts/check-docs.py](./scripts/check-docs.py)
   - CẤM tạo script phụ thuộc riêng bash hoặc PowerShell.

### Pha 4 — Tự Kiểm chứng 2 Lớp & Bàn giao
Đọc và thực hiện đúng quy trình trong [references/blind-rebuild-audit.md](./references/blind-rebuild-audit.md):
1. **Chạy thực tế lệnh `verify` (và riêng `check-docs`):** Toàn bộ cổng mới dựng BẮT BUỘC PASS 100%; nếu code cũ `In-Flight`/`Brownfield` sẵn lỗi lint/type/test thì giữ nguyên và ghi vào `Baseline Known Debt` trong `STATE.md`.
2. **Chạy `Blind-Rebuild Audit` (6/6 tiêu chí nhị phân trên vùng `As-Built`):** Mục nào chưa ĐẠT phải bổ sung ngay hoặc gắn `[CẦN XÁC NHẬN]` trước khi kết thúc.
3. **Xuất báo cáo bàn giao gọn 5 mục** kèm đúng **3 câu lệnh copy-paste sẵn** (mở phiên chuẩn · chốt/ép lưu RFC · dựng lại từ con số 0).

---

## Tài nguyên đi kèm Skill

| Loại | Đường dẫn | Mục đích |
| :--- | :--- | :--- |
| Reference | [references/rebuild-blueprint.md](./references/rebuild-blueprint.md) | Chi tiết 6 miền `As-Built`, ngăn `docs/rfc/`, quy tắc theo `Tier` |
| Reference | [references/blind-rebuild-audit.md](./references/blind-rebuild-audit.md) | Tiêu chí kiểm toán `Blind-Rebuild Audit` 6/6 & mẫu báo cáo bàn giao |
| Template | [resources/AGENTS.md.tmpl](./resources/AGENTS.md.tmpl) | Khung `AGENTS.md` (≤ 150 dòng, tích hợp `Guarded Auto-RFC`) |
| Template | [resources/STATE.md.tmpl](./resources/STATE.md.tmpl) | Khung `STATE.md` (≤ 60 dòng) |
| Template | [resources/CLAUDE.md.tmpl](./resources/CLAUDE.md.tmpl) | Cầu nối mỏng `CLAUDE.md` đúng 3 dòng |
| Template | [resources/docs-readme.md.tmpl](./resources/docs-readme.md.tmpl) | Bản đồ định tuyến `docs/README.md` tách `As-Built` vs `RFC` |
| Template | [resources/rfc-template.md](./resources/rfc-template.md) | Mẫu `docs/rfc/_template.md` (`Status:` trong 5 dòng đầu) |
| Script | [scripts/check-docs.mjs](./scripts/check-docs.mjs) | Cổng kiểm tra tài liệu OS-agnostic cho Node.js (0 dependency) |
| Script | [scripts/check-docs.py](./scripts/check-docs.py) | Cổng kiểm tra tài liệu OS-agnostic cho Python 3 (stdlib only) |
