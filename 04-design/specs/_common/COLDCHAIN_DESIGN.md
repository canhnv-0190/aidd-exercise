---
id: SPEC-SYS-001
title: Kiến trúc hệ thống Product B — Cold Chain WMS
type: system
subtype: system-design
design_id: COLDCHAIN
feature: _common
status: draft
version: "0.1.0"
owner: Tech Lead (AI draft — chờ review)
updated: 2026-12-06
language: vi
screens: [LOGIN, DASHBOARD, INBOUND_CHECK, INVENTORY_LIST, LOT_DETAIL, ORDER_ALLOCATION, OUTBOUND_DISPATCH, ALARM_QUEUE, ROUTE_PLANNING, DRIVER_SCHEDULE]
superseded_by:
related: [SPEC-SYS-002, ADR-001, ADR-002, ADR-003, ADR-004, ADR-005, ADR-006, ADR-007, ADR-008]
---

# COLDCHAIN — Kiến trúc hệ thống Product B (chuỗi kho lạnh)

---

## Thông tin tài liệu

| Key | Value |
|-----|-------|
| Design ID | `COLDCHAIN` |
| Feature | `_common` (dùng chung mọi feature) |
| Trạng thái | draft |
| Version | 0.1.0 |
| Người viết (R) | Tech Lead — bản nháp do AI viết, chờ review |
| Người duyệt (A) | PL / Tech Lead |
| Issue | N/A — bài lab chưa có issue tracker; LAB-5 sẽ tạo task từ tài liệu này |
| Màn hình liên quan | 10 màn hình trong frontmatter `screens` |

## Lịch sử phiên bản

| Version | Ngày | Mô tả | Tác giả |
|---------|------|-------|---------|
| 0.1.0 | 2026-12-06 | Tạo mới từ prototype LAB-2 + function list LAB-1 | AI draft (Claude) |

---

## 1. Phạm vi

**Thiết kế này giải quyết:**

- Thành phần hệ thống, luồng dữ liệu chính và điểm tích hợp cho 50 chức năng LAB-1 (`01-estimate/02-function-list/function-list.md`).
- Đường đi từ prototype LAB-2 (Next.js + Supabase trên Vercel) sang hệ thống thật trên AWS Tokyo.
- Nơi đặt các quy tắc nghiệp vụ lõi: 3 dải nhiệt, 消費期限 / 賞味期限, khung hạn giao, 日付逆転, giờ lái 2024.

**Thiết kế này KHÔNG làm (ranh giới):**

| Không làm | Ai làm / ở đâu |
|---|---|
| Item màn hình, validation hiển thị | BM-51 trong `specs/{feature}/screen-specification/` |
| Định nghĩa bảng, cột, index, ERD | [COLDCHAIN_DB.md](../system-design/database-design/COLDCHAIN_DB.md) |
| Hợp đồng từng endpoint | `specs/system-design/api-design/` + [api-list.md](./api-list.md) |
| Thuật toán phân bổ, kiểm xuất, import logger, kiểm giờ lái | BM-53 trong `specs/{feature}/technical-design/` |
| Kết nối datalogger IoT trực tiếp | Option RFP, ngoài gói (ADR-005); proposal upsale LAB-3 |
| Hồ sơ sai lệch, thu hồi, sổ HACCP đầy đủ (E5, E7–E10), 12 báo cáo (G1) | Có trong phạm vi LAB-1 nhưng chưa có spec chi tiết ở bộ này — xem `PREMISE.md` |
| Chuyển đổi dữ liệu cũ (S4-01) | Kế hoạch riêng của giai đoạn triển khai |

---

## 2. Bối cảnh & phương án

**Vấn đề đang giải:** prototype LAB-2 chứng minh được các quy tắc lõi (phân bổ đúng thứ tự loại, không phân bổ trùng, cách ly khi
nhiệt ngoài dải, gộp cảnh báo nhiệt), nhưng chạy trên Supabase public với quy tắc nằm trong hàm SQL và đăng nhập email/mật khẩu.
Hệ thống thật cần SSO công ty, dữ liệu đặt tại Nhật, job nền (import logger, tối ưu tuyến), tích hợp ERP / bản đồ / mail relay,
và một bộ tối ưu tuyến có ràng buộc giờ lái.

### Phương án đã cân nhắc và loại bỏ

| Phương án | Vì sao loại | Điều kiện nào thì nên xem lại |
|---|---|---|
| Giữ nguyên Vercel + Supabase của prototype | Dữ liệu phải ở Nhật và gần ERP / SFTP của khách; cần job nền dài (tối ưu tuyến ≤ 5 phút), SSO OIDC với IdP công ty, mạng riêng tới mail relay. Supabase mở bảng ra trình duyệt nên phải dựa vào RLS (LAB-2 đã có lỗi RLS `using (true)`) | Khách chấp nhận SaaS ngoài Nhật và không cần tích hợp mạng nội bộ |
| Giữ quy tắc trong hàm PostgreSQL (SECURITY DEFINER) | Khó test đơn vị, khó đọc với đội FE/BE TypeScript, khó gọi chung với validator giờ lái và audit; xem ADR-002 | Hiệu năng khoá dòng trở thành nút thắt |
| Microservice tách theo nghiệp vụ | Đội 6–8 người, 30–50 người dùng: chi phí vận hành không xứng | Mở nhiều kho / nhiều khách thuê hệ thống |
| App native cho kho và tài xế | Tăng chi phí 2 nền tảng; PWA đủ cho quét mã và offline 8h | Cần chạy offline sâu hoặc SDK máy quét không có bản web (ADR-008) |

**Phương án đã chọn:** modular monolith NestJS + Next.js (web + PWA) + dịch vụ tối ưu tuyến Python riêng, PostgreSQL RDS, trên AWS
Tokyo — đổi lại phải tự vận hành hạ tầng (ECS, RDS, Redis) thay cho nền tảng có sẵn của prototype.

---

## 3. Kiến trúc & thành phần

```mermaid
flowchart LR
  subgraph Users[Người dùng]
    WEB[Trình duyệt<br/>WM · QA · DSP · ADM · CS · AUD]
    HT[Máy cầm tay PWA<br/>WS]
    DRVAPP[Điện thoại PWA<br/>DRV]
  end
  subgraph AWS[AWS ap-northeast-1 Tokyo]
    CF[CloudFront + WAF]
    FE[Next.js<br/>ECS Fargate]
    API[NestJS API /api/v1<br/>ECS Fargate]
    WK[Worker BullMQ<br/>import logger · gửi mail · xuất PDF]
    OPT[Optimizer Python<br/>FastAPI + OR-Tools]
    RDS[(PostgreSQL 16<br/>RDS Multi-AZ)]
    REDIS[(ElastiCache Redis<br/>hàng đợi + cache)]
    S3[(S3<br/>file logger · ảnh · PDF)]
    COG[Cognito<br/>broker OIDC]
    SFTP[Transfer Family SFTP]
  end
  IDP[IdP công ty<br/>OIDC]
  ERP[ERP khách]
  LOG[PC kho / datalogger<br/>file CSV]
  MAP[Google Routes API]
  MAIL[Mail relay công ty]

  WEB & HT & DRVAPP --> CF --> FE --> API
  API --> RDS
  API --> REDIS
  API --> S3
  API --> COG --> IDP
  REDIS --> WK --> RDS
  WK --> MAIL
  API -- job tối ưu --> REDIS --> OPT
  OPT --> MAP
  OPT -- kết quả tuyến --> API
  ERP <--> SFTP <--> WK
  LOG -- upload TMP-1 --> API
```

| Thành phần | Trách nhiệm | **Không làm gì (ranh giới)** | Repo / Owner |
|---|---|---|---|
| Next.js (web + PWA) | Giao diện theo vai trò, quét mã (camera ZXing / máy quét chế độ bàn phím), hàng đợi offline POD (IndexedDB mã hoá) | Không quyết định quy tắc nghiệp vụ — chỉ hiển thị kết quả API trả về; không giữ token trong localStorage | `web` — FE |
| NestJS API | Xác thực phiên, RBAC, toàn bộ quy tắc nghiệp vụ trong transaction (phân bổ, kiểm xuất, kiểm nhập, đổi trạng thái lô), validator giờ lái, audit | Không chạy tác vụ dài > 10 giây (đẩy sang worker); không gọi trực tiếp OR-Tools | `api` — BE |
| Worker BullMQ | Parse CSV logger, đánh giá ngưỡng, gộp cảnh báo, quét cảnh báo quá hạn mỗi phút, gửi mail, nhận / xuất file ERP, xuất PDF | Không nhận request người dùng; không tự đổi trạng thái lô (chỉ tạo cảnh báo, QA quyết định) | `api` (cùng repo, process riêng) — BE |
| Optimizer Python | Giải VRPTW (khung giờ, tải trọng, khoang nhiệt, service time, chèn điểm nghỉ) trong giới hạn thời gian | **Không phải nguồn chân lý về tuân thủ giờ lái** — kết quả luôn qua validator của API (ADR-006); không ghi DB trực tiếp | `optimizer` — Tech Lead |
| PostgreSQL RDS | Dữ liệu nghiệp vụ, ràng buộc CHECK / UNIQUE / FK / exclusion làm lớp chặn cuối, partition bảng nhiệt | Không chứa logic nghiệp vụ dạng hàm (khác prototype); app user không có quyền UPDATE/DELETE trên bảng chỉ ghi thêm | Infra + BE |
| Redis | Hàng đợi job, cache master, cache ma trận quãng đường | Không lưu dữ liệu duy nhất (mất Redis không mất nghiệp vụ) | Infra |
| Cognito | Broker OIDC giữa app và IdP công ty, MFA cho vai trò đặc quyền | Không lưu vai trò nghiệp vụ (vai trò ở bảng `user_roles`) | Infra |
| Transfer Family SFTP | Điểm trao đổi file ERP | Không kiểm schema (worker kiểm) | Infra |

**Luồng dữ liệu chính:**

```mermaid
sequenceDiagram
  autonumber
  participant ERP
  participant WS as WS (PWA)
  participant WM
  participant QA
  participant API as NestJS API
  participant DB as PostgreSQL
  participant WK as Worker
  ERP->>WK: orders.csv / inbound.csv qua SFTP (EV1)
  WK->>DB: delivery_orders, inbound_appointments (idempotency key)
  WS->>API: INB-2 kiểm hàng nhập (nhiệt, hạn, mã gạo/bò)
  API->>DB: lots (available | quarantine), inbound_checks, lot_events
  QA->>API: TMP-1 upload CSV logger
  API->>WK: job import
  WK->>DB: temperature_readings, alarms (review_due_at = import xong + 15')
  QA->>API: TMP-3 review / INV-3 cách ly - giải phóng
  WM->>API: OUT-2 xem ứng viên → OUT-3 phân bổ (khoá dòng lots)
  API->>DB: order_line_allocations (loại theo 消費期限 → dải → cách ly → khung hạn → 日付逆転)
  WS->>API: OUT-4 kiểm xuất (quét lô, nhiệt xe, seal)
  API->>DB: dispatch_checks, shipment_history (nguồn cho 日付逆転 lần sau)
  WK->>ERP: inventory-result.csv (EV2)
```

Luồng lập lịch giao (F1–F9): DSP gọi DLV-1 → job → optimizer (ma trận quãng đường EV4) → API ghi `routes`/`route_stops`
→ validator giờ lái ghi `route_violations` → DSP chỉnh (DLV-3, validator chạy lại) → DLV-4 phát hành (chặn nếu còn vi phạm cứng)
→ DRV xem DLV-5, ghi giờ làm DLV-6 → dữ liệu `driver_work_events` dùng cho lần lập lịch sau.

---

## 4. Ảnh hưởng tới dữ liệu

| Câu hỏi | Trả lời |
|---|---|
| Có đổi schema không | Có — schema mới dựa trên 19 bảng của prototype, thêm master có phiên bản, phân bổ nhiều lô, lập lịch giao, audit (≈ 36 bảng) |
| **Ai sở hữu migration** | BE lead; migration bằng Prisma Migrate, review bởi Tech Lead |
| **Thứ tự triển khai** | Migration chạy trước deploy code (expand → deploy → contract). Seed `temperature_band_versions` và `driving_rule_versions` là bước bắt buộc trước go-live |

| Bảng | Kiểu tác động | Tài liệu schema |
|---|---|---|
| Toàn bộ (master + giao dịch) | mới | [COLDCHAIN_DB.md](../system-design/database-design/COLDCHAIN_DB.md) |

---

## 5. Batch / Event / Tích hợp ngoài

| # | Tên | Loại | Lịch / Trigger | Timeout | Retry | **Lỗi thì nghiệp vụ dừng hay đi tiếp** | **Cách bù dữ liệu** |
|---|---|---|---|---|---|---|---|
| EV1 | Nhận đơn xuất / lịch hẹn nhập từ ERP (H1, IF-ERP-01) | batch SFTP | 4 lần/ngày (giờ chốt khách xác nhận) | 5 phút / file | 3 lần, cách 5 phút | Đi tiếp: đơn chưa về thì WM nhập tay D1; sai checksum / trùng key → từ chối cả file, báo WM | Đặt lại file đúng tên; idempotency key chống nhận trùng |
| EV2 | Xuất kết quả tồn cho ERP | batch SFTP | Cuối ngày 23:30 JST | 5 phút | 3 lần | Đi tiếp; ERP nhận trễ | Chạy lại job thủ công theo ngày |
| EV3 | Import CSV datalogger (E1, IF-LOG-01) | event (upload TMP-1) → job | Mỗi lần upload, tối thiểu mỗi ca | 2 phút / file | 2 lần | Dừng với file đó: file lỗi định dạng từ chối theo dòng; nghiệp vụ kho đi tiếp | Upload lại; file trùng hash bị từ chối, không nhân đôi bản ghi |
| EV4 | Ma trận quãng đường Google Routes API (F3) | API ngoài | Mỗi lần tối ưu | 20 giây / request | 2 lần, lùi 2 s / 4 s; cache 7 ngày theo cặp điểm | Dừng tối ưu nếu thiếu cặp điểm chưa cache: phương án báo lỗi `EXTERNAL_UNAVAILABLE`, DSP dùng phương án đã phát hành | Chạy lại DLV-1 khi API phục hồi |
| EV5 | Gửi mail cảnh báo quá hạn review (E4, IF-MAIL-01) | job | Quét mỗi 1 phút | 10 giây | 3 lần | Đi tiếp: cảnh báo vẫn hiển thị đỏ trên `ALARM_QUEUE` | `overdue_notified_at` null → lần quét sau gửi lại |
| EV6 | Đăng nhập OIDC (A1, IF-IDP-01) | API ngoài | Mỗi lần đăng nhập | 10 giây | Không | Dừng đăng nhập (M_09); phiên đang có vẫn dùng được tới hết hạn | Không cần bù |
| EV7 | Job tối ưu tuyến (F4c) | job | DLV-1 | 5 phút (giới hạn giải) | Không tự retry | Dừng phương án đó; tuyến đã phát hành giữ nguyên | DSP chạy lại |

---

## 6. Quy tắc nghiệp vụ & Giả định

Ngưỡng chi tiết là nguồn duy nhất ở [spec-conventions.md](./spec-conventions.md) §3; ở đây ghi ai sở hữu và lưu ở đâu.

| # | Quy tắc | Chi tiết | Ai chốt / ngày |
|---|---|---|---|
| A1 | **3 dải nhiệt có phiên bản** (BE-owned) | 常温 15–25°C, 冷蔵 0–5°C, 冷凍 ≤ -18°C, biên tính trong dải. Lưu `temperature_band_versions` theo ngày hiệu lực; mọi giao dịch (kiểm nhập, kiểm xuất, cảnh báo) lưu `band_version_id` đã dùng. Đổi ngưỡng = tạo phiên bản mới qua quy trình duyệt A9, không sửa bản cũ. Người dùng bị kẹt (nhiệt ngoài dải nhưng hàng tốt) → lô vào cách ly, QA giải phóng có lý do (INV-3) | RFP A4 · Q&A #1 còn mở (ngưỡng riêng của khách) |
| A2 | **消費期限 chặn cứng, 賞味期限 theo khung hạn** (BE-owned) | `USE_BY` hạn ≤ ngày giao → loại khi phân bổ và chặn khi kiểm xuất; `BEST_BEFORE` theo khung hạn A3 | RFP C3 |
| A3 | **Khung hạn giao theo hợp đồng khách – SKU** (BE-owned) | `ONE_THIRD` / `ONE_HALF` / `LABEL_DATE_ONLY` trên `customer_sku_agreements.window_rule`; null = chưa chốt → không phân bổ (M_23) → business review. Đường phục hồi: ADM cập nhật hợp đồng sau khi BrSE xác nhận | BR-DELWIN-01 · Q&A #2 |
| A4 | **日付逆転禁止** (BE-owned) | So với hạn lớn nhất trong `shipment_history` của cùng khách × SKU (bất biến, ADR-003). Kiểm cả lúc phân bổ (OUT-3) và lúc kiểm xuất (OUT-4). Đường phục hồi: ngoại lệ OUT-6 do WM khác duyệt | D3, D4, R-06 · Q&A #3, #9 |
| A5 | **Phân bổ nguyên tử, không trùng** (BE-owned) | Một transaction, `SELECT … FOR UPDATE` trên các lô; kiểm lại toàn bộ quy tắc trong transaction; tồn đổi → `STALE` | D2 · prototype H2 đã kiểm chứng |
| A6 | **Lô cách ly không xuất** (BE-owned) | Lô đã phân bổ mà bị cách ly sau đó vẫn bị chặn ở kiểm xuất (lỗi đã tìm thấy và sửa ở LAB-2) | C4, D6 |
| A7 | **Giờ lái 2024 có phiên bản** (BE-owned, validator) | Quy tắc `R_*` lưu `driving_rule_versions`; tuyến phát hành lưu `rule_version_id`. Vi phạm cứng chặn phát hành; cảnh báo cho phát hành kèm lý do. Đường phục hồi: DSP chỉnh tuyến / đổi tài xế; sự cố bất khả kháng ghi F8 riêng | F1, F4b, F7, F8 · Q&A #10 |
| A8 | **Cảnh báo nhiệt review ≤ 15 phút** (batch) | Gộp bản ghi ngoài dải liên tiếp; `review_due_at` = lúc import xong + 15' (không tính từ `first_at` vì CSV upload sau ca); quá hạn → mail 1 lần | E4 |
| A9 | **Tách người lập / người duyệt** (BE-owned) | Ngoại lệ 日付逆転, điều chỉnh tồn vượt ngưỡng, phiên bản master: người đề xuất ≠ người duyệt (CHECK ở DB + kiểm ở API) | A1, A9, C2 |
| A10 | **Giả định dữ liệu lịch sử lúc go-live** | Lịch sử giao 3 năm được chuyển đổi (S4-01) để 日付逆転 có dữ liệu ngay ngày đầu; khách × SKU không có lịch sử → cho phép lần giao đầu | Q&A #9 còn mở |

---

## 7. Bảo mật & phân quyền

| Hạng mục | Quy định |
|---|---|
| Ai được gọi | Chỉ người đã đăng nhập; mọi API trừ AUTH-1/2 trả 401 khi chưa có phiên. Vai trò theo [api-list.md](./api-list.md) |
| Cách xác thực | OIDC (PKCE) qua Cognito tới IdP công ty; MFA cho ADM, QA, DSP. API cấp session cookie HttpOnly + Secure + SameSite=Lax, hết hạn 8h (máy dùng chung WS: khoá sau 5 phút không thao tác). Tài xế: thiết bị đăng ký (A2) |
| Kiểm quyền ở đâu | **NestJS là gốc** (guard theo vai trò + kiểm điều kiện nghiệp vụ trong service). FE chỉ ẩn / hiện. DB là lớp chặn cuối bằng ràng buộc và quyền GRANT (app user không UPDATE/DELETE bảng chỉ ghi thêm). Không dùng RLS vì DB không mở ra trình duyệt (khác prototype — ADR-007) |
| Dữ liệu nhạy cảm | Hồ sơ tài xế / người nhận tối thiểu (DR-PRIV-01); ảnh POD trên S3 mã hoá SSE-KMS, link ký có hạn 5 phút; secret ở Secrets Manager |
| Ghi log truy cập | `audit_events` chỉ ghi thêm: đăng nhập, đổi trạng thái, phê duyệt, export, sửa master (G3). Không log mật khẩu, token, nội dung ảnh. Lưu 3 năm (giả định, Q&A #5) |

---

## 8. Yêu cầu phi chức năng

| # | Nhóm | Yêu cầu | Ngưỡng số | Cách đo | Chủ sở hữu |
|---|---|---|---|---|---|
| N1 | Hiệu năng | Màn hình thường | p95 ≤ 2 giây với 80 người dùng đồng thời | k6 trên môi trường UAT | BE |
| N2 | Hiệu năng | Tối ưu tuyến | ≤ 5 phút cho 30 xe / 300 điểm | Job log trên dữ liệu mẫu | Tech Lead |
| N3 | Hiệu năng | Import CSV logger | file 10.000 dòng ≤ 60 giây tới khi cảnh báo hiện | Đo job | BE |
| N4 | Nghiệp vụ | Review cảnh báo | 100% cảnh báo quá 15 phút được đánh dấu và gửi mail trong ≤ 1 phút sau hạn | Test tích hợp với đồng hồ giả | QA |
| N5 | Sẵn sàng | Giờ làm việc | 99.5% | CloudWatch Synthetics | Infra |
| N6 | Khôi phục | RPO / RTO | RPO 15 phút (PITR), RTO 4h; diễn tập hằng quý | Biên bản diễn tập | Infra |
| N7 | Bảo mật | Không lỗ hổng mức cao khi go-live | 0 high / critical | Quét phụ thuộc + kiểm thử xâm nhập | Infra & Security |
| N8 | Lưu trữ | Sổ HACCP, nhiệt, lịch sử giao | 3 năm — mức dài nhất trong đầu vào, giả định tới khi khách chốt (Q&A #5, PREMISE §4) | Chính sách partition + S3 lifecycle | Infra |
| N9 | Đa ngôn ngữ | Nhật + Việt | 100% nhãn qua i18n | Kiểm tra key thiếu trong CI | FE |

---

## 9. Tiêu chí nghiệm thu

```gherkin
Feature: Kiến trúc Product B

  Scenario: Người lạ không thấy dữ liệu                       # phủ A9, mục 7
    Given chưa đăng nhập
    When gọi GET /api/v1/lots
    Then trả 401 và không có dữ liệu lô

  Scenario: 日付逆転 bị chặn cả khi phân bổ lẫn khi xuất      # phủ A4
    Given CUS-003 đã nhận CHI-002 hạn +15 ngày
    When WM phân bổ lô CHI002-A hạn +13 ngày
    Then API trả 409 BLOCKED reason BR_DATE_REVERSAL (M_21)

  Scenario: Đổi ngưỡng nhiệt không làm sai giao dịch cũ      # phủ A1
    Given lô nhận ngày D với band_version 1 (0–5°C)
    When ADM kích hoạt band_version 2 từ ngày D+10
    Then inbound_checks của ngày D vẫn tham chiếu band_version 1

  Scenario: Tuyến vi phạm giờ lái không phát hành được       # phủ A7, EV7
    Given phương án có tài xế lái liên tục 4h30 chưa nghỉ
    When DSP bấm phát hành
    Then API trả 409 BLOCKED reason BR_DRIVER_CONTINUOUS (M_40) và tuyến không đổi trạng thái

  Scenario: Cảnh báo nhiệt quá hạn được báo                  # phủ A8, EV3, EV5, N4
    Given file logger import xong lúc 10:00, có cảnh báo chưa review
    When đồng hồ qua 10:15
    Then cảnh báo hiển thị quá hạn và mail relay nhận đúng 1 mail
```

**Đối chiếu độ phủ:**

| Mã | Phủ ở | Mã | Phủ ở |
|---|---|---|---|
| A1 | AC3 · RECEIVE_INBOUND_TECH | N1–N3 | mục 8 cách đo |
| A2, A3, A5 | ALLOCATE_ORDER_TECH | N4 | AC5 |
| A4 | AC2 · ALLOCATE_ORDER_TECH · DISPATCH_ORDER_TECH | N5–N9 | mục 8 cách đo |
| A6 | DISPATCH_ORDER_TECH | EV1, EV2 | LAB-5 task tích hợp ERP |
| A7 | AC4 · VALIDATE_DRIVER_HOURS_TECH | EV3, EV5 | AC5 · IMPORT_LOGGER_FILE_TECH |
| A8 | AC5 | EV4, EV7 | OPTIMIZE_ROUTES_TECH |
| A9 | AC1 · CHANGE_LOT_STATUS_TECH | EV6 | LOGIN_SPEC |
| A10 | PREMISE.md giả định | D1–D6 | mục 10 |

---

## 10. Triển khai & hoàn nguyên

| Câu hỏi | Trả lời |
|---|---|
| Thứ tự triển khai | 1. Terraform hạ tầng (VPC, RDS, Redis, ECS, S3, Cognito, SFTP) → 2. migration schema + seed phiên bản ngưỡng / quy tắc → 3. API + worker → 4. Next.js → 5. optimizer → 6. chuyển đổi dữ liệu (dry run, 2 rehearsal, final) → 7. chạy song song 1 tuần |
| Có cần downtime không | Go-live: đóng băng master T-5 ngày, đơn T-8h (runbook cutover LAB-1). Sau go-live: deploy rolling, không downtime |
| **Hoàn nguyên bằng cách nào** | Code: quay lại image ECS trước. Migration: chỉ dạng expand-contract, bước contract chạy sau 1 bản phát hành. **Dữ liệu nghiệp vụ đã ghi (lịch sử giao, sự kiện lô) không hoàn nguyên được** — sửa bằng sự kiện đảo có duyệt |
| Cách biết là hỏng | Tỷ lệ 5xx > 1% trong 5 phút; job import lỗi > 3 file liên tiếp; tối ưu tuyến quá 5 phút 2 lần liên tiếp → dừng phát hành |

**Deliverables:**

| # | Hạng mục | Repo / Platform | Issue |
|---|---|---|---|
| D1 | Hạ tầng Terraform | `infra` | LAB-5 |
| D2 | NestJS API + worker | `api` | LAB-5 |
| D3 | Next.js web + PWA | `web` | LAB-5 |
| D4 | Optimizer OR-Tools | `optimizer` | LAB-5 |
| D5 | Migration + seed | `api` | LAB-5 |
| D6 | Công cụ chuyển đổi dữ liệu | `migration-tool` | LAB-5 |

---

## 11. Câu hỏi mở / TBD

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Hạn | Trạng thái |
|---|---|---|---|---|---|
| Q1 | Ngưỡng nhiệt riêng của khách có khác 15–25 / 0–5 / ≤ -18 không? (qa.md #1) | A1 | Khách (QA) | trước thiết kế chi tiết | open |
| Q2 | 日付逆転 so theo khách × SKU hay điểm giao × SKU? (qa.md #3) | A4 | Khách | trước sprint phân bổ | open — đang giả định khách × SKU |
| Q3 | Lịch sử giao cũ có chuyển được không? (qa.md #9) | A10 | Khách | trước chuyển đổi dữ liệu | open |
| Q4 | Thời gian lưu sổ HACCP 1 / 2 / 3 năm? (qa.md #5) | N8 | Khách | trước thiết kế partition | open |
| Q5 | Giờ kết thúc ca trước ngày go-live lấy từ đâu? (qa.md #10) | A7 | Khách | trước sprint lập lịch | open |
| Q6 | IdP công ty là gì; tài xế / thời vụ có tài khoản công ty không? (qa.md #11) | mục 7 | Khách | trước sprint đăng nhập | open |

> Tài liệu còn câu hỏi `open` nên giữ trạng thái `draft`.

---

## Tài liệu liên quan

| Loại | Tài liệu |
|---|---|
| Tài liệu yêu cầu | `01-estimate/02-function-list/function-list.md` (LAB-1), [PREMISE.md](../PREMISE.md) |
| Spec màn hình | `specs/{feature}/screen-specification/` — danh sách ở [README](../README.md) |
| Thiết kế dữ liệu | [COLDCHAIN_DB.md](../system-design/database-design/COLDCHAIN_DB.md) |
| Hợp đồng API | [api-list.md](./api-list.md), `specs/system-design/api-design/` |
| Quyết định kiến trúc | [adr/](./adr/) |
| Bảng mã lỗi chung | [error-codes.md](./error-codes.md) |
