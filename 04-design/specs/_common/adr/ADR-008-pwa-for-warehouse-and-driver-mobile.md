# ADR-008 — Mobile cho kho và tài xế bằng PWA; quét mã bằng camera hoặc máy quét chế độ bàn phím

| | |
|---|---|
| Trạng thái | Đề xuất (Proposed) — chờ Tech Lead / khách xác nhận |
| Ngày | 2026-12-06 |
| Người viết | AI draft (Claude) — chờ review |
| Liên quan | INBOUND_CHECK_SPEC, OUTBOUND_DISPATCH_SPEC, DRIVER_SCHEDULE_SPEC |

## Bối cảnh

WS kiểm hàng trong kho lạnh (đeo găng, máy dùng chung); tài xế cần lịch trình và POD offline tới 8h (F9). LAB-1 chọn PWA cùng codebase Next.js. Prototype giả lập quét bằng ô nhập mã.

## Quyết định

- PWA cùng codebase Next.js; nút thao tác ≥ 48px, một tay.
- Quét: máy quét cầm tay ở chế độ bàn phím (gõ vào ô có focus) là mặc định; camera (ZXing) dự phòng.
- Offline: Service Worker + IndexedDB mã hoá (Web Crypto) cho hàng đợi POD tài xế, tối đa 8h, đồng bộ idempotent. Kiểm hàng kho **yêu cầu online** (quy tắc phải kiểm ở server).

## Phương án đã cân nhắc

| Phương án | Ưu | Nhược | Kết luận |
|---|---|---|---|
| App native (iOS/Android) | Offline và SDK máy quét tốt nhất | 2 nền tảng, phát hành qua store | Loại |
| React Native | Một codebase mobile | Thêm codebase thứ hai | Dự phòng |
| PWA | Một codebase, cập nhật tức thì | Hạn chế SDK máy quét, offline giới hạn | **Chọn** |

## Hệ quả

- Phải khảo sát loại máy cầm tay khách dùng (có chế độ bàn phím không).
- Kiểm hàng kho mất mạng → không ghi được; ghi rõ trong spec và runbook.
