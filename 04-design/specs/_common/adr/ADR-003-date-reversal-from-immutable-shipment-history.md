# ADR-003 — 日付逆転 so theo lịch sử giao bất biến của khách × SKU

| | |
|---|---|
| Trạng thái | Đề xuất (Proposed) — chờ Tech Lead / khách xác nhận |
| Ngày | 2026-12-06 |
| Người viết | AI draft (Claude) — chờ review |
| Liên quan | ALLOCATE_ORDER_TECH, DISPATCH_ORDER_TECH, COLDCHAIN_DB `shipment_history` |

## Bối cảnh

Yêu cầu nhấn mạnh: cấm giao lô có hạn cũ hơn lô **đã giao trước đó cho cùng khách**, phải so theo lịch sử giao dịch từng khách, không so tĩnh với hôm nay. Prototype đã cài và kiểm chứng ca R-06 (CUS-003 / CHI-002). Q&A #3 (so theo khách hay điểm giao) và #9 (lịch sử lúc go-live) còn mở.

## Quyết định

- Nguồn so sánh duy nhất: `shipment_history` **chỉ ghi thêm**, ghi khi kiểm xuất đạt (không ghi lúc phân bổ).
- Mốc so = `max(expiry_date)` của cùng `customer_id` × `sku_id`, bỏ các dòng đã bị đảo (`reverses_id`). Hạn lô < mốc → chặn; bằng → cho phép.
- Kiểm ở 2 điểm: xác nhận phân bổ và kiểm xuất (lịch sử có thể đổi giữa hai thời điểm).
- Sửa lịch sử sai = dòng đảo có người duyệt (DR-HIST-01), không UPDATE.
- Ngoại lệ: `date_reversal_exceptions`, người đề xuất ≠ người duyệt.
- Giả định tạm cho Q&A #3: khách × SKU (khớp R-06). Nếu khách chọn điểm giao × SKU → thêm `point_id` vào khoá so sánh và index, không đổi luồng.

## Phương án đã cân nhắc

| Phương án | Ưu | Nhược | Kết luận |
|---|---|---|---|
| So với hạn của lô tồn khác (tĩnh) | Đơn giản | Sai nghiệp vụ: không phản ánh lần giao trước | Loại |
| Lưu "hạn đã giao gần nhất" vào bảng hợp đồng (cập nhật mỗi lần) | Đọc nhanh | Mất dấu vết, lỗi cập nhật đồng thời, không đảo được | Loại |
| Tính từ lịch sử bất biến + index | Đúng, kiểm toán được | Cần index (customer_id, sku_id, expiry_date desc) | **Chọn** |

## Hệ quả

- Lịch sử cũ phải chuyển đổi trước go-live (giả định A10), nếu không lần giao đầu không có mốc.
- Index bắt buộc; truy vấn mốc là O(log n).
