# ADR-006 — Tối ưu tuyến bằng OR-Tools chạy nền; tuân thủ giờ lái do validator độc lập quyết định

| | |
|---|---|
| Trạng thái | Đề xuất (Proposed) — chờ Tech Lead / khách xác nhận |
| Ngày | 2026-12-06 |
| Người viết | AI draft (Claude) — chờ review |
| Liên quan | OPTIMIZE_ROUTES_TECH, VALIDATE_DRIVER_HOURS_TECH, DLV-1, DLV-3, DLV-4 |

## Bối cảnh

Lập lịch giao phải tuân thủ giới hạn giờ lái 2024 (改善基準告示 sửa đổi). Bộ giải VRP là heuristic: có thể trả kết quả gần đúng, ràng buộc mềm, hoặc mô hình hoá sai. DSP còn chỉnh tay sau khi giải. Sai tuân thủ là rủi ro pháp lý cho khách.

## Quyết định

- Optimizer (Python, OR-Tools VRPTW) chạy như job nền, giới hạn ≤ 5 phút, có mô hình chèn điểm nghỉ trước 4h lái liên tục.
- **Validator giờ lái** viết riêng trong NestJS, tất định, có test đơn vị theo từng quy tắc `R_*`; chạy sau mỗi lần giải, mỗi lần chỉnh tay (DLV-3) và bắt buộc khi phát hành (DLV-4).
- Vi phạm cứng → chặn phát hành; cảnh báo → cho phát hành kèm lý do. Kết quả ghi `route_violations` với khoảng thời gian chính xác.
- Validator dùng cả lịch sử thực tế `driver_work_events` (ca trước, trung bình 2 ngày / 2 tuần, ràng buộc tháng).

## Phương án đã cân nhắc

| Phương án | Ưu | Nhược | Kết luận |
|---|---|---|---|
| Tin ràng buộc trong solver | Một chỗ | Không kiểm chứng được; chỉnh tay phá ràng buộc | Loại |
| Dịch vụ thương mại (Routific…) | Nhanh có | Không mô hình được đủ quy tắc Nhật; phí theo lượt | Loại |
| Solver + validator độc lập | Tuân thủ kiểm chứng được, giải thích được | Hai nơi biết quy tắc (solver dạng gần đúng, validator dạng chuẩn) | **Chọn** |

## Hệ quả

- Validator là nguồn chân lý; solver chỉ cần "đủ tốt" để ít vi phạm.
- PoC tuần 3–5 (kế hoạch LAB-1) phải đo tỷ lệ phương án solver bị validator chặn.
