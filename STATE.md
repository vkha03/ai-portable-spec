# ai-portable-spec · Bàn giao

- 14/12/2026 · [Phiên bản 3.0.0](./CHANGELOG.md) mở rộng bàn giao cho workspace có hoặc không có Git. Tên skill vẫn là `ai-portable-repo`.
- Software Standard phù hợp với nhiều luồng và hợp đồng CLI. Xem [mức bảo vệ](./docs/as-built.md#đối-chiếu-mức-bảo-vệ).
- [Kiểm định](./docs/release-validation.md) gồm CI ba hệ điều hành trên RC.2, thử tiếp nhận bằng Codex Desktop và phục hồi giả lập.
- Khi nâng cấp workspace cũ, kiểm tra nguồn, quyền và thay đổi cục bộ trước khi Apply. Hồ sơ hạn chế cần kênh xuất được duyệt và kiểm soát truy cập thực.
