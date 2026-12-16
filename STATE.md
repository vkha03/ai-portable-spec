# ai-portable-spec · Bàn giao

- 16/12/2026 · [Phiên bản 3.1.0](./CHANGELOG.md) giữ tên `ai-portable-repo` và marker workspace v3.0. Dùng chat còn hiệu lực cùng tài liệu tại nguồn và kiểm khả năng tiếp nối theo từng việc.
- Software Standard phù hợp với nhiều luồng và hợp đồng CLI. Xem [mức bảo vệ](./docs/as-built.md#đối-chiếu-mức-bảo-vệ).
- Chạy [bộ kiểm thử](./README.md#kiểm-thử-chính-skill) và [đối chiếu dữ kiện](./README.md#đối-chiếu-dòng-quan-trọng) khi có mốc độc lập. [Báo cáo cũ](./docs/release-validation.md) chỉ áp dụng cho 3.0.0.
- Khi nâng cấp workspace cũ, kiểm tra nguồn, quyền và thay đổi cục bộ trước khi Apply. Hồ sơ hạn chế cần kênh xuất được duyệt và kiểm soát truy cập thực.
