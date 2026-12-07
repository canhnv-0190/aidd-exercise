# Danh sách API — Product B

> File dùng chung theo quy ước của BM-2-901-51 (spec màn hình tra API ID ở đây, không tự khai API mới).
> Base path hệ thống thật: `/api/v1`. Xác thực: session cookie HttpOnly sau OIDC (xem `COLDCHAIN_DESIGN.md` mục 7).
> Cột "Prototype" ghi route tương ứng đã chạy ở LAB-2 (`02-prototype/02-source/product-b-prototype/src/app/api/`).
> Cột "BM-52" link tới API Design chi tiết nếu có; API đọc đơn giản chỉ khai ở đây.

| API ID | Method | URL | Mục đích | Vai trò được gọi | Prototype | BM-52 |
|---|---|---|---|---|---|---|
| AUTH-1 | GET | `/api/v1/auth/oidc/authorize` | Chuyển hướng sang IdP công ty (OIDC + PKCE) | ẩn danh | `POST /api/auth/login` (email + mật khẩu) | — |
| AUTH-2 | GET | `/api/v1/auth/oidc/callback` | Nhận code, tạo phiên | ẩn danh | — | — |
| AUTH-3 | POST | `/api/v1/auth/logout` | Huỷ phiên | đã đăng nhập | `POST /api/auth/logout` | — |
| AUTH-4 | GET | `/api/v1/me` | Người dùng hiện tại + vai trò | đã đăng nhập | `GET /api/me` | — |
| DASH-1 | GET | `/api/v1/dashboard/summary` | Tồn theo dải, lô cách ly, cảnh báo mở / quá hạn, đơn chờ | WM, WS, QA, DSP | `GET /api/dashboard` | — |
| INB-1 | GET | `/api/v1/inbound/lines?date=&status=` | Dòng hàng nhập dự kiến theo lịch hẹn, kèm dải nhiệt hiệu lực và `suggested_locations[]` (B4) | WM, WS | `GET /api/inbound/lines` | — |
| INB-2 | POST | `/api/v1/inbound/checks` | Ghi kết quả kiểm hàng nhập → nhận / cách ly / từ chối | WS, WM | `POST /api/inbound/checks` | [INB_2](../system-design/api-design/inbound/INB_2_API.md) |
| INV-1 | GET | `/api/v1/lots?sku=&supplier=&band=&expiry_type=&status=&expiry_before=&location=&page=&sort=` | Tra cứu tồn theo lô | WM, WS, QA, AUD | `GET /api/inventory` | — |
| INV-2 | GET | `/api/v1/lots/{lotId}` | Chi tiết lô + lịch sử sự kiện | WM, WS, QA, AUD | `GET /api/inventory/[lotId]` | — |
| INV-3 | POST | `/api/v1/lots/{lotId}/status-changes` | Cách ly / giải phóng / huỷ lô (bắt buộc lý do) | QA (giải phóng, huỷ); QA, WM (cách ly) | `POST /api/inventory/[lotId]/status` | [INV_3](../system-design/api-design/inventory/INV_3_API.md) |
| OUT-1 | GET | `/api/v1/orders?date=&status=` | Danh sách đơn xuất | WM, DSP, WS (chỉ đọc, đơn đã phân bổ) | `GET /api/orders` | — |
| OUT-2 | GET | `/api/v1/orders/{orderId}/allocation-candidates` | Lô ứng viên từng dòng, lô bị loại kèm lý do, gợi ý FEFO | WM; WS chỉ đọc phân bổ đã xác nhận khi kiểm xuất; QA, AUD chỉ đọc | `GET /api/orders/[orderId]` | [OUT_2](../system-design/api-design/outbound/OUT_2_API.md) |
| OUT-3 | POST | `/api/v1/orders/{orderId}/allocations` | Xác nhận phân bổ (nguyên tử, khoá dòng) | WM | `POST /api/orders/[orderId]/allocation` | [OUT_3](../system-design/api-design/outbound/OUT_3_API.md) |
| OUT-4 | POST | `/api/v1/orders/{orderId}/dispatch-checks` | Kiểm hàng xuất: quét lô, nhiệt xe, seal → ghi lịch sử giao | WS, WM | `POST /api/orders/[orderId]/dispatch` | [OUT_4](../system-design/api-design/outbound/OUT_4_API.md) |
| OUT-5 | GET | `/api/v1/shipment-history?customer=&sku=` | Lịch sử giao theo khách × SKU | WM, QA, CS, AUD | `GET /api/shipment-history` | — |
| OUT-6 | POST | `/api/v1/date-reversal-exceptions` | Đề xuất / duyệt ngoại lệ 日付逆転 | WM (đề xuất ≠ duyệt) | — (mới) | — (chưa có; màn duyệt chưa thiết kế — xem README §5) |
| OUT-7 | POST | `/api/v1/orders/{orderId}/allocations/{allocationId}/release` | Giải phóng một phân bổ (bắt buộc lý do) | WM | — (mới) | — |
| TMP-1 | POST | `/api/v1/logger-uploads` | Upload CSV datalogger (multipart) → bản ghi + cảnh báo | QA, WM | `POST /api/alarms/import` | [TMP_1](../system-design/api-design/temperature/TMP_1_API.md) |
| TMP-2 | GET | `/api/v1/alarms?status=&overdue=` | Hàng đợi cảnh báo + `summary` (số mở / quá hạn), zone, khoảng dải, tên file, review gần nhất | QA, WM | `GET /api/alarms` | — |
| TMP-4 | GET | `/api/v1/logger-uploads/{uploadId}` | Trạng thái job import + danh sách dòng bị loại (khi TMP-1 trả 202) | QA, WM | — (mới) | — |
| TMP-3 | POST | `/api/v1/alarms/{alarmId}/reviews` | Review cảnh báo (bắt buộc ghi chú) | QA | `POST /api/alarms/[alarmId]/review` | [TMP_3](../system-design/api-design/temperature/TMP_3_API.md) |
| DLV-0 | GET | `/api/v1/route-plans?date=` | Tìm phương án của ngày giao (mở màn hình) | DSP | — (mới) | — |
| DLV-1 | POST | `/api/v1/route-plans` | Tạo phương án tuyến cho ngày giao → chạy job tối ưu nền | DSP | — (mới) | [DLV_1](../system-design/api-design/delivery-scheduling/DLV_1_API.md) |
| DLV-2 | GET | `/api/v1/route-plans/{planId}` | Kết quả tuyến, đơn chưa xếp + lý do, vi phạm | DSP | — | — |
| DLV-3 | PATCH | `/api/v1/route-plans/{planId}/stops` | Chỉnh tay (kéo thả) → kiểm lại ràng buộc | DSP | — | — |
| DLV-4 | POST | `/api/v1/route-plans/{planId}/publish` | Phát hành tuyến có phiên bản (chặn nếu còn vi phạm cứng) | DSP | — | [DLV_4](../system-design/api-design/delivery-scheduling/DLV_4_API.md) |
| DLV-5 | GET | `/api/v1/drivers/me/schedule?date=` | Lịch trình tài xế: điểm dừng, điểm nghỉ | DRV | — | — |
| DLV-6 | POST | `/api/v1/drivers/me/work-events` | Ghi bắt đầu / nghỉ / kết thúc ca (F2) | DRV | — | — |
| DLV-7 | POST | `/api/v1/route-plans/{planId}/cancel` | Huỷ job tối ưu đang chạy | DSP | — (mới) | — |
| DLV-8 | POST | `/api/v1/force-majeure-incidents` | Báo sự cố bất khả kháng (F8) kèm bằng chứng; DSP duyệt | DRV (báo), DSP (duyệt) | — (mới) | — |
| DLV-9 | POST | `/api/v1/drivers/{driverId}/work-events` | DSP nhập tay giờ làm (ca trước go-live, sửa bằng sự kiện đảo) | DSP | — (mới) | — |
| DLV-10 | POST | `/api/v1/routes/{routeId}/acknowledgements` | Tài xế xác nhận đã nhận phiên bản tuyến mới | DRV | — (mới) | — |
| MST-1 | GET | `/api/v1/vehicles?active=true` | Xe + khoang nhiệt (chọn xe khi kiểm xuất, lập tuyến) | WS, WM, DSP | — (mới) | — |
| MST-3 | GET | `/api/v1/drivers?active=true` | Tài xế + có thỏa thuận lao động hay không (gán xe – tài xế) | DSP | — (mới) | — |
| MST-2 | GET | `/api/v1/temperature-bands?date=` | Ngưỡng 3 dải hiệu lực tại ngày (gợi ý dải trên form) | đã đăng nhập | — (mới) | — |

Mã lỗi trả về: [`error-codes.md`](./error-codes.md). Tất cả API ghi thêm `audit_events` cho thao tác ghi.
