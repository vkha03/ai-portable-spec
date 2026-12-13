# ai-portable-spec (`ai-portable-repo` Skill)

Agent Skill (`ai-portable-spec: v2`) giúp chuẩn hóa, nâng cấp và kiểm toán bất kỳ kho mã nguồn nào thành **AI-Portable & Rebuildable Repository** — độc lập công cụ AI, không mất ngữ cảnh phân tích khi xóa phiên chat, và có thể tái tạo 100% từ con số 0.

## 3 Trụ cột cốt lõi

1. **Độc lập AI & lịch sử chat (cả code lẫn phân tích):** Khung 2 tầng gọn (`AGENTS.md ≤ 150 dòng` + `STATE.md ≤ 60 dòng` + `docs/` nạp theo nhu cầu), 100% trung lập công cụ AI (Antigravity, Claude Code, Codex, Cursor, Windsurf, Cline...).
2. **`Guarded Auto-RFC` (Tách rạch ròi `As-Built` vs `docs/rfc/`):** Tự động chưng cất quyết định phân tích, phương án đã loại bỏ và edge cases vào `docs/rfc/` dựa trên 4 tín hiệu kích hoạt và 5 hàng rào kiểm soát (cô lập `STATE.md` để không conflict, lọc `Zero Secret`, in biên nhận `📝 Auto-RFC:`, fallback chỉ-đọc, opt-out 1 câu).
3. **`Rebuild-Ready` + Cổng kiểm chứng đa HĐH:** Phủ kín 6 miền tái tạo từ con số 0, kiểm toán `Blind-Rebuild Audit 6/6`, kèm sẵn bộ script kiểm tra `check-docs.mjs` (Node.js) và `check-docs.py` (Python 3) không phụ thuộc thư viện ngoài.

## Cấu trúc Skill

```text
ai-portable-repo/
├── SKILL.md                       # Quy trình 4 pha chuẩn hóa / nâng cấp / kiểm toán
├── README.md                      # Hướng dẫn cài đặt và sử dụng
├── references/
│   ├── rebuild-blueprint.md       # Chi tiết 6 miền As-Built, ngăn docs/rfc/, quy tắc Lite/Standard/Full
│   └── blind-rebuild-audit.md     # Quy trình kiểm toán Blind-Rebuild Audit 6/6 & mẫu báo cáo bàn giao
├── resources/
│   ├── AGENTS.md.tmpl             # Mẫu Always-Load (≤ 150 dòng, tích hợp Guarded Auto-RFC)
│   ├── STATE.md.tmpl              # Mẫu STATE.md (≤ 60 dòng)
│   ├── CLAUDE.md.tmpl             # Cầu nối mỏng 3 dòng
│   ├── docs-readme.md.tmpl        # Bản đồ định tuyến As-Built vs RFC
│   └── rfc-template.md            # Mẫu docs/rfc/_template.md (Status: trong 5 dòng đầu)
└── scripts/
    ├── check-docs.mjs             # Script check-docs OS-agnostic cho Node.js (0 dependency)
    └── check-docs.py              # Script check-docs OS-agnostic cho Python 3 (stdlib only)
```

## Cài đặt

### Cách 1 — Clone trực tiếp vào thư mục Global Skills
- **Dùng chung cho nhiều coding agent** (`~/.agents/skills/`):
  ```bash
  git clone https://github.com/vkha03/ai-portable-spec.git ~/.agents/skills/ai-portable-repo
  ```
- **Windows PowerShell:**
  ```powershell
  git clone https://github.com/vkha03/ai-portable-spec.git "$env:USERPROFILE\.agents\skills\ai-portable-repo"
  ```

### Cách 2 — Dùng `npx skills` (nếu cài sẵn)
```bash
npx skills add vkha03/ai-portable-spec
```

## Cách sử dụng

Mở bất kỳ dự án nào bằng coding agent hỗ trợ `SKILL.md` và gửi 1 trong các lệnh:

- **Khởi tạo dự án mới (`Greenfield`) hoặc chuẩn hóa dự án cũ (`Brownfield`/`In-Flight`):**
  > `Chuẩn hóa repo này theo skill ai-portable-repo.`
- **Nâng cấp dự án đã dùng bản `v1` lên `v2` (`Guarded Auto-RFC`):**
  > `Nâng cấp chuẩn ai-portable-spec của repo này lên v2 bằng skill ai-portable-repo.`
- **Chạy kiểm toán tài liệu độc lập:**
  ```bash
  node scripts/check-docs.mjs
  # hoặc
  python scripts/check-docs.py
  ```

## Lưu ý kiến trúc

Skill `ai-portable-repo` là **bộ khởi tạo / nâng cấp / kiểm toán** chạy theo nhu cầu (*On-Demand*). Sau khi chạy xong trên một dự án, toàn bộ luật vận hành hàng ngày (bao gồm `Guarded Auto-RFC`) nằm ngay trong `AGENTS.md` và `docs/` của dự án đó — bất kỳ ai clone dự án về và dùng bất kỳ AI nào cũng làm việc đồng nhất mà **không cần cài lại Skill này**.
