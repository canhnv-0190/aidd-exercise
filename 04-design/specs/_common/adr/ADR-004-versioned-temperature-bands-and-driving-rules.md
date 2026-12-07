# ADR-004 — Ngưỡng nhiệt và quy tắc giờ lái lưu dạng dữ liệu có phiên bản theo ngày hiệu lực

| | |
|---|---|
| Trạng thái | Đề xuất (Proposed) — chờ Tech Lead / khách xác nhận |
| Ngày | 2026-12-06 |
| Người viết | AI draft (Claude) — chờ review |
| Liên quan | COLDCHAIN_DB `temperature_band_versions`, `driving_rule_versions` |

## Bối cảnh

Mỗi công ty logistics tự công bố ngưỡng 3 dải; quy định giờ lái đã đổi năm 2024 và có thể đổi tiếp. RFP yêu cầu giao dịch cũ giữ phiên bản đã dùng (A4, F1, F7). Prototype để ngưỡng trong bảng `temperature_bands` không có phiên bản.

## Quyết định

- `temperature_band_versions` và `driving_rule_versions` có `effective_from` / `effective_to`, ràng buộc không chồng thời gian.
- Mọi giao dịch lưu id phiên bản đã dùng: `inbound_checks`, `lots`, `dispatch_checks`, `alarms` (ngưỡng); `route_plans` (quy tắc giờ lái).
- Đổi giá trị = tạo phiên bản mới qua duyệt (A9), không sửa bản đang dùng.
- Ngưỡng cụ thể không viết cứng trong code; code chỉ biết mã quy tắc (`R_*`) và cách tính.

## Phương án đã cân nhắc

| Phương án | Ưu | Nhược | Kết luận |
|---|---|---|---|
| Hằng số trong code | Đơn giản | Đổi phải deploy; không trả lời được "lúc đó ngưỡng là bao nhiêu" | Loại |
| Bảng cấu hình không phiên bản | Đổi nhanh | Giao dịch cũ bị diễn giải lại theo ngưỡng mới | Loại |
| Bảng có phiên bản + id trên giao dịch | Kiểm toán được, đổi không deploy | Thêm join khi báo cáo | **Chọn** |

## Hệ quả

- Seed 2 bảng là bước bắt buộc trước go-live.
- Báo cáo HACCP hiển thị ngưỡng theo phiên bản của từng bản ghi.
