# ADR-002 — Quy tắc nghiệp vụ lõi đặt ở tầng service, khoá dòng trong transaction; DB là lớp chặn cuối

| | |
|---|---|
| Trạng thái | Đề xuất (Proposed) — chờ Tech Lead / khách xác nhận |
| Ngày | 2026-12-06 |
| Người viết | AI draft (Claude) — chờ review |
| Liên quan | ALLOCATE_ORDER_TECH, DISPATCH_ORDER_TECH, RECEIVE_INBOUND_TECH |

## Bối cảnh

Prototype đặt phân bổ, kiểm xuất, kiểm nhập trong hàm PostgreSQL `SECURITY DEFINER` vì Supabase cho trình duyệt gọi thẳng database — đó là chỗ duy nhất chặn được người dùng sửa dữ liệu trái quy tắc. Review LAB-2 cho thấy: (1) phải lặp lại kiểm tra ở cả UI lẫn SQL, (2) gọi thẳng hàm bỏ qua được quy tắc khung hạn, (3) hàm SQL khó test đơn vị và khó đọc với đội TypeScript. Ở kiến trúc đích, database không mở ra ngoài.

## Quyết định

- Quy tắc nằm trong **domain service NestJS** (thuần TypeScript, test đơn vị được; tái dùng `allocation-rules.ts` của prototype làm điểm xuất phát).
- Thao tác ghi chạy trong **một transaction**, `SELECT … FOR UPDATE` các dòng `lots` / `delivery_orders` liên quan, **đánh giá lại toàn bộ quy tắc bên trong transaction** (không tin kết quả xem trước OUT-2).
- Database giữ ràng buộc làm lớp chặn cuối: CHECK (qty ≥ 0, hạn ≥ ngày SX, mã bò 10 số), UNIQUE (mã lô, hash file, idempotency key), FK, exclusion (phiên bản ngưỡng không chồng), CHECK người đề xuất ≠ người duyệt.
- App user DB không có UPDATE/DELETE trên bảng chỉ ghi thêm.

## Phương án đã cân nhắc

| Phương án | Ưu | Nhược | Kết luận |
|---|---|---|---|
| Giữ hàm PostgreSQL như prototype | Đã chạy, nguyên tử sẵn | Khó test, khó review, logic chia đôi SQL/TS | Loại |
| Optimistic lock (version column) | Không giữ khoá | Phân bổ tranh chấp cao giờ cao điểm → retry nhiều, UX kém | Loại cho phân bổ; dùng cho sửa master |
| Service + khoá dòng + ràng buộc DB | Test được, nguyên tử, có lớp chặn cuối | Phải chú ý thứ tự khoá để tránh deadlock | **Chọn** |

## Hệ quả

- Thứ tự khoá cố định (theo `lot_id` tăng dần) để tránh deadlock; ghi trong technical design.
- Test tích hợp bắt buộc cho 2 phân bổ đồng thời cùng lô (tương đương H2 của prototype).
- Mất lớp bảo vệ RLS → bù bằng việc DB chỉ nằm trong subnet riêng và app user quyền tối thiểu (ADR-007).
