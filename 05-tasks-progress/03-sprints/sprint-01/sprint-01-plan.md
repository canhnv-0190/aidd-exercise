# Sprint 1 — Kế hoạch (giả lập)

| Mục | Nội dung |
|---|---|
| Thời gian | 15/02/2027 (thứ Hai) – 26/02/2027 (thứ Sáu), 10 ngày làm việc. Tuần 6 (08–12/02) nghỉ Tết |
| Mục tiêu sprint | Có nền tảng chạy trên môi trường dev, đăng nhập bằng IdP của khách, kiểm hàng nhập end-to-end (nhận / cách ly / từ chối theo 3 dải nhiệt); chốt cách hiểu luật giờ lái 2024 trước khi làm validator |
| Cam kết | 16 task · 63 SP · 209 giờ (danh sách ở bảng dưới) |
| Năng lực cho backlog này | ~230 giờ. Đã trừ họp, review, và phần việc ngoài phạm vi LAB-4 (master, chuyển đổi dữ liệu) |
| Điều kiện từ khách | Tenant IdP test + tài khoản MFA (cần ngày 15/02); trả lời Q&A 起算日 tính giờ lái 2 tuần |
| Nguồn | [`product-b-backlog.tsv`](../../01-backlog/product-b-backlog.tsv) (cột `sprint = S1`), Sprint 0 đã xong trước |

## Task cam kết

| Task | Tên | Phụ trách | SP | Giờ |
|---|---|---|---|---|
| T-105 | Schema DB nền, audit_events | DATA | 5 | 18 |
| T-106 | Phiên bản dải nhiệt + MST-2 | BE1 | 3 | 13 |
| T-107 | Master xe / khoang, tài xế | BE2 | 3 | 11 |
| T-108 | Worker BullMQ | TL | 3 | 10 |
| T-201 | Đăng nhập OIDC qua Cognito | TL | 8 | 20 |
| T-202 | Guard RBAC 8 vai trò | BE1 | 3 | 12 |
| T-203 | Màn LOGIN | FE2 | 2 | 6 |
| T-204 | API DASH-1 | BE2 | 3 | 9 |
| T-205 | Màn DASHBOARD | FE2 | 3 | 11 |
| T-206 | QA đăng nhập, dashboard | QA1 | 3 | 10 |
| T-301 | API INB-1 | BE2 | 3 | 12 |
| T-302 | API INB-2 kiểm hàng nhập | BE1 | 8 | 24 |
| T-303 | Màn INBOUND_CHECK | FE1 | 5 | 16 |
| T-304 | QA nhập hàng | QA1 | 5 | 14 |
| T-901 | ⚠ Spike luật giờ lái (解釈通達) | BRSE | 3 | 12 |
| T-903 | ⚠ Phiên bản quy tắc giờ lái | BE2 | 3 | 11 |
| | **Tổng** | | **63** | **209** |

Phát sinh trong sprint: T-305 (bug biên -18°C, 1 SP, 3 giờ), thêm ngày D7.

**Vì sao kéo 2 task giờ lái vào Sprint 1:** luật có chỗ phải hiểu đúng (ngày đặc định, 1日 = 24h, 起算日 block 2 tuần). Nếu đợi tới Sprint 3–4 mới hỏi thì không còn thời gian xoay nếu khách trả lời khác giả định.
