# ADR-005 — Dữ liệu nhiệt: import CSV idempotent, xử lý nền, bảng đọc chia partition theo tháng; IoT là option

| | |
|---|---|
| Trạng thái | Đề xuất (Proposed) — chờ Tech Lead / khách xác nhận |
| Ngày | 2026-12-06 |
| Người viết | AI draft (Claude) — chờ review |
| Liên quan | IMPORT_LOGGER_FILE_TECH, TMP-1 |

## Bối cảnh

RFP IF-LOG-01: upload CSV logger theo ca / ngày, không kết nối live; kết nối IoT là option ngoài gói (S3-05). Lưu ý: `non-function-list.md` (giả định LAB-1) ghi "cảm biến gửi 1–5 phút, cảnh báo ≤ 2 phút" — mâu thuẫn với RFP, đã phát hiện ở LAB-3. Khối lượng dự kiến vài triệu bản ghi / tháng.

## Quyết định

- Theo RFP: **upload CSV**, tính SHA-256, trùng hash → từ chối (idempotent), file lưu S3, job worker parse + đánh giá + gộp cảnh báo.
- `temperature_readings` partition theo tháng (pg_partman), giữ theo chính sách lưu trữ (Q&A #5).
- NFR "cảnh báo ≤ 2 phút" **không áp dụng** cho gói cơ bản; sửa `non-function-list.md` khi chốt với khách. IoT (AWS IoT Core) để mở rộng: cùng bảng readings, chỉ thêm nguồn nhập.

## Phương án đã cân nhắc

| Phương án | Ưu | Nhược | Kết luận |
|---|---|---|---|
| Kết nối IoT ngay | Cảnh báo gần thời gian thực | Ngoài phạm vi RFP, chi phí thiết bị | Option / upsale |
| Parse đồng bộ trong request | Đơn giản (prototype làm vậy) | File lớn làm timeout API | Loại |
| TimescaleDB | Tối ưu chuỗi thời gian | RDS không hỗ trợ | Loại |
| CSV + job + partition | Đúng RFP, chịu tải | Cảnh báo trễ theo nhịp upload | **Chọn** |

## Hệ quả

- Cảnh báo chỉ nhanh bằng nhịp upload — phải nói rõ với khách (rủi ro tranh chấp NFR).
- Thiết kế bảng sẵn cho IoT nên upsale không phải đổi schema.
