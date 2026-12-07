# Architecture Decision Records — Product B

> Mới tạo cho LAB-4 (spec-standard không có biểu mẫu ADR). Định dạng ADR rút gọn: Bối cảnh · Quyết định · Phương án · Hệ quả.

| ADR | Quyết định | Trạng thái |
|---|---|---|
| [ADR-001](./ADR-001-target-architecture-modular-monolith-aws.md) | Kiến trúc đích: modular monolith NestJS + Next.js + optimizer Python trên AWS Tokyo | Đề xuất |
| [ADR-002](./ADR-002-business-rules-in-service-with-row-locks.md) | Quy tắc nghiệp vụ lõi đặt ở tầng service, khoá dòng trong transaction; DB là lớp chặn cuối | Đề xuất |
| [ADR-003](./ADR-003-date-reversal-from-immutable-shipment-history.md) | 日付逆転 so theo lịch sử giao bất biến của khách × SKU | Đề xuất |
| [ADR-004](./ADR-004-versioned-temperature-bands-and-driving-rules.md) | Ngưỡng nhiệt và quy tắc giờ lái lưu dạng dữ liệu có phiên bản theo ngày hiệu lực | Đề xuất |
| [ADR-005](./ADR-005-logger-csv-import-and-partitioned-readings.md) | Dữ liệu nhiệt: import CSV idempotent, xử lý nền, bảng đọc chia partition theo tháng; IoT là option | Đề xuất |
| [ADR-006](./ADR-006-route-optimizer-with-independent-driver-hours-validator.md) | Tối ưu tuyến bằng OR-Tools chạy nền; tuân thủ giờ lái do validator độc lập quyết định | Đề xuất |
| [ADR-007](./ADR-007-oidc-login-and-rbac-in-api.md) | Xác thực OIDC qua Cognito, RBAC 8 vai trò kiểm ở API, không dùng RLS | Đề xuất |
| [ADR-008](./ADR-008-pwa-for-warehouse-and-driver-mobile.md) | Mobile cho kho và tài xế bằng PWA; quét mã bằng camera hoặc máy quét chế độ bàn phím | Đề xuất |
