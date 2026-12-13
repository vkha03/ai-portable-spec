# Rebuild-from-Zero Blueprint & RFC Architecture (`ai-portable-spec: v2`)

Tài liệu tham chiếu chi tiết cho **Pha 3** của skill `ai-portable-repo`. Chỉ đọc khi bắt đầu dựng hoặc hợp nhất bộ tài liệu `On-Demand` của kho mã nguồn.

---

## 1. Cấu trúc theo Cấp độ (`Tier`)

### `Tier: Lite` (script / prototype / < 15 file mã nguồn)
Gộp toàn bộ đặc tả vào **1 file duy nhất `docs/spec.md`** + `.env.example` (chỉ tạo nếu dự án có biến môi trường):
- **Phần 1 — `As-Built`:**
  - Mục tiêu & phạm vi (`Goals` / `Non-Goals`)
  - Input / Output / Validation / Edge cases
  - Logic cốt lõi, công thức, hằng số bất biến
  - Biến môi trường & ràng buộc bảo mật (nếu có — tuyệt đối 0 secret)
  - Kịch bản kiểm chứng cốt lõi
  - Trình tự dựng lại từ thư mục trắng
- **Phần 2 — `## Đang thảo luận / Chưa triển khai (RFC)`** (đặt tách biệt ở cuối file):
  - Mỗi ý tưởng/tính năng đang bàn gắn nhãn `Status: EXPLORING | READY_TO_BUILD | REJECTED`
  - Chưng cất: phương án chọn, phương án loại + lý do, edge cases, câu hỏi mở
  - Sau khi code xong: chuyển phần chuẩn lên Phần 1 (`As-Built`) và xóa mục RFC tương ứng.

---

### `Tier: Standard` & `Full`
Tạo mới (hoặc hợp nhất bảo toàn vào cấu trúc `docs/` sẵn có mà không làm đứt link):
- `CHANGELOG.md`
- `.env.example` (chỉ gồm tên biến + mô tả + giá trị mẫu giả định không nhạy cảm)
- `docs/README.md` (dùng mẫu `resources/docs-readme.md.tmpl` — bản đồ định tuyến `On-Demand` tách rõ Vùng A `As-Built` vs Vùng B `docs/rfc/`, và lối vào Rebuild từ số 0)

#### Vùng A — `As-Built` (BẮT BUỘC phủ kín 6 miền tái tạo, tách rõ 2 lớp)

##### Lớp 1 — Độc lập Nền tảng (*What & Rules*)
1. **Nghiệp vụ & Luật cốt lõi (`docs/product-spec.md`):**
   - Toàn bộ màn hình / route / lệnh CLI / luồng người dùng chính
   - Quy tắc validation đầu vào & thông điệp lỗi cốt lõi
   - **Mọi công thức tính toán**, làm tròn, tiền tệ, đơn vị
   - **Vòng đời trạng thái (State Machine)** & điều kiện chuyển trạng thái hợp lệ/cấm
   - Quy tắc sắp xếp, phân trang, múi giờ, locale/ngôn ngữ
   - Edge cases, hành vi fallback và danh sách **Non-Goals** (những thứ cố ý KHÔNG làm)
2. **Giao diện & Trải nghiệm (`docs/ui-ux.md` — chỉ tạo khi dự án có UI):**
   - Design tokens (bảng màu, typography, spacing, radius, dark/light mode nếu có)
   - Bố cục Desktop vs Mobile / breakpoints
   - Chuẩn component cốt lõi & trạng thái (loading, empty, error, disabled)
   - Ngôn ngữ hiển thị, quy ước thuật ngữ UI, phím tắt và hành vi tương tác chính
3. **Bảo mật & Kịch bản Nghiệm thu Cốt lõi (`docs/security-and-acceptance.md`):**
   - Mô hình ranh giới tin cậy: Auth / Session / MFA / Fail-Closed / RBAC-ABAC / RLS
   - Quy tắc che/mã hóa dữ liệu nhạy cảm, cấm rò rỉ qua cache, log, error stack, telemetry
   - Vùng cấm đụng & bất biến an ninh (Security Invariants)
   - **Ma trận Kịch bản Nghiệm thu Cốt lõi (`Golden Acceptance Scenarios & Invariants`):** đủ rõ (Given / When / Then + dữ liệu biên) để bất kỳ AI nào tự viết lại bộ test và kiểm chứng khớp 100% hành vi ngay cả khi mất sạch thư mục `tests/`.

##### Lớp 2 — Gắn Nền tảng & Vận hành (*How & Ops*)
4. **Kiến trúc, Hiệu năng & Quyết định (`docs/architecture.md`, `docs/anti-patterns.md`, `docs/adr/0001-*.md`):**
   - Ranh giới module, chiều phụ thuộc được phép/cấm, luồng dữ liệu end-to-end
   - Ràng buộc phi chức năng & ngân sách hiệu năng (latency, concurrency, size limit, rate limit)
   - Thư viện đã chọn / thư viện cấm dùng và lý do (*ADR* — bắt đầu từ `docs/adr/0001-*.md`)
   - `docs/anti-patterns.md`: ghi cặp **Sai vs Đúng** cho mọi lỗi/bẫy không thể khóa bằng test/lint tự động (**Vòng lặp Tự miễn dịch**)
5. **Hợp đồng Dữ liệu, API & Hằng số Bất biến (`docs/data-and-contracts.md`):**
   - Schema đầy đủ: bảng/collection, cột/trường, kiểu dữ liệu, ràng buộc (`PK`, `FK`, `UNIQUE`, `CHECK`), index, RLS policy, RPC/stored procedure, migration invariants
   - Hợp đồng API / CLI / Event / Webhook: đường dẫn, method, auth, request/response schema, mã lỗi chuẩn, idempotency
   - **Mọi hằng số tương thích dữ liệu cũ:** thuật toán mã hóa, định dạng phiên bản payload (`enc:v1:...`), AAD/KDF params, schema file backup/export-import để bản dựng lại đọc & giải mã được 100% dữ liệu cũ
6. **Vận hành & Dựng lại Từ Số 0 (`docs/runbook.md`):**
   - Cài đặt và chạy local (yêu cầu runtime, lệnh cài, seed dữ liệu dev)
   - Bảng **`External Topology`** (0 secret): dịch vụ cloud, DB, storage, CI/CD, region, nơi quản lý secret (Vault/Secret Manager), endpoint healthcheck
   - **Thứ tự dựng lại từng bước từ thư mục trắng:** khởi tạo hạ tầng → áp schema/migration → nạp biến môi trường → phục hồi backup dữ liệu & tài sản nhị phân → chạy kiểm chứng nghiệm thu
   - Bảng **`Asset & Data Inventory`:** kiểm kê mọi tài sản nhị phân không tái tạo được từ chữ (logo, ảnh, font riêng, chứng chỉ, file mẫu) & vị trí sao lưu DB thật
   - Quy ước lưu bản sao bộ `AGENTS.md` + `STATE.md` + `docs/` tách rời ngoài máy cục bộ (Git remote / off-site backup).

#### Vùng B — Ngăn Tiền-Triển-Khai (`docs/rfc/`)
- Tạo `docs/rfc/_template.md` từ mẫu `resources/rfc-template.md`.
- **Trạng thái hợp lệ (`Status:` BẮT BUỘC nằm trong 5 dòng đầu của mỗi file RFC):**
  - `EXPLORING`: đang phân tích, còn câu hỏi mở hoặc phương án đang cân nhắc
  - `READY_TO_BUILD`: đã chốt yêu cầu, phương án và edge cases; sẵn sàng lập kế hoạch code
  - `IMPLEMENTED`: đã triển khai xong và thăng cấp đặc tả sang Vùng A (`As-Built`) + `ADR` (chờ dọn hoặc lưu trữ)
  - `REJECTED`: đã bác bỏ, giữ lại lý do để các phiên AI sau không đề xuất lại vết xe đổ
  - `SUPERSEDED`: đã bị thay thế bởi RFC khác (ghi rõ link RFC thay thế)
- Nếu Pha 2 có tính năng/ý tưởng đang bàn dở ngoài code, tạo ngay file `docs/rfc/<ten-tinh-nang>.md` ở trạng thái `EXPLORING` hoặc `READY_TO_BUILD`.
- **Luật thăng cấp (`Promotion`):** Khi triển khai xong một RFC, BẮT BUỘC cập nhật đặc tả chính thức vào đúng file `As-Built` tương ứng (+ `ADR` nếu đổi kiến trúc) rồi mới đổi trạng thái RFC sang `IMPLEMENTED`.

---

### Bổ sung riêng cho `Tier: Full`
- **Script `check-arch`** (viết bằng runtime sẵn có của dự án: `.mjs` hoặc `.py`): kiểm tra ranh giới import giữa các module và chặn thư viện bị cấm trong `docs/architecture.md` / `adr/`.
- **CI Workflow** (GitHub Actions / GitLab CI / tương ứng theo repo hiện tại): gọi duy nhất lệnh `verify` trên mỗi PR/push.
- **Contract / Smoke tests** cho luồng sống còn (áp dụng khi ở `Greenfield` hoặc khi người dùng yêu cầu).

---

## 2. Quy tắc Cầu nối Mỏng (Shim) & `Monorepo`
- **`CLAUDE.md`:** luôn tạo/hợp nhất đúng 3 dòng từ `resources/CLAUDE.md.tmpl` (không sao chép nội dung từ `AGENTS.md`).
- **Shim IDE khác:** chỉ tạo `.cursor/rules/ai-portable.mdc`, `.github/copilot-instructions.md` hoặc `.windsurfrules` nếu repo đã sử dụng công cụ tương ứng (nội dung chỉ dẫn đọc & tuân thủ `AGENTS.md`, không nhân bản quy tắc).
- **`Monorepo`:** ngoài `AGENTS.md` gốc (≤ 150 dòng), tạo `AGENTS.md` con (≤ 80 dòng) trong từng sub-project chỉ chứa stack, thư mục, quy tắc đặc thù và lệnh test/verify riêng của sub-project đó.

---

## 3. Cổng Kiểm chứng `verify` Đa Hệ Điều Hành (`OS-Agnostic`)
- Hợp nhất vào **1 lệnh duy nhất** theo stack:
  - Node/JS/TS: `"verify": "node scripts/check-docs.mjs && ..."` trong `package.json` (dùng chuỗi lệnh đa nền tảng hoặc script điều phối `.mjs` gọi tuần tự các bước kiểm tra).
  - Python: `python scripts/check-docs.py` kết hợp vào `Makefile`/`justfile`/script `scripts/verify.py`.
  - Stack khác (Go/Rust/.NET/Java): gọi `check-docs.mjs` hoặc `check-docs.py` tùy runtime có sẵn trong CI và local.
- Không dùng cú pháp đặc thù bash (`&&` trong file `.sh` chỉ chạy Unix) hay PowerShell (`.ps1` chỉ chạy Windows) làm cổng kiểm tra duy nhất.
- `check-docs` bắt buộc kiểm tra đủ 4 hạng mục:
  1. `0` broken relative Markdown links trên toàn bộ tài liệu active (bao gồm cả `docs/rfc/`).
  2. `AGENTS.md ≤ 150` dòng (`AGENTS.md` con ≤ 80 dòng) và `STATE.md ≤ 60` dòng.
  3. Không phát hiện chuỗi secret hiển nhiên trong tài liệu, `docs/rfc/` và `.env.example`.
  4. Với `Standard`/`Full`: mọi file `.md` trong `docs/rfc/` (trừ `_template.md` và `README.md`) đều khai báo đúng 1 `Status:` hợp lệ trong 5 dòng đầu, và in **cảnh báo (warning, không làm fail build)** nếu còn file ở trạng thái `IMPLEMENTED`.
