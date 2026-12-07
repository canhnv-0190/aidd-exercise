# ADR-001 — Kiến trúc đích: modular monolith NestJS + Next.js + optimizer Python trên AWS Tokyo

| | |
|---|---|
| Trạng thái | Đề xuất (Proposed) — chờ Tech Lead / khách xác nhận |
| Ngày | 2026-12-06 |
| Người viết | AI draft (Claude) — chờ review |
| Liên quan | COLDCHAIN_DESIGN §2–3, LAB-1 tech stack |

## Bối cảnh

Prototype LAB-2 chạy Next.js API route + Supabase (Postgres + Auth) trên Vercel và đã chứng minh các quy tắc lõi. LAB-1 đề xuất NestJS + PostgreSQL RDS trên AWS Tokyo. Hệ thống thật cần: dữ liệu đặt tại Nhật, SSO với IdP công ty, job nền dài (tối ưu tuyến ≤ 5 phút, import logger), tích hợp SFTP với ERP và mail relay nội bộ. Đội 6–8 người, 30–50 người dùng.

## Quyết định

- Frontend: Next.js (giữ từ prototype; một codebase cho web và PWA).
- Backend: **NestJS modular monolith** (module: auth, master, inbound, inventory, outbound, temperature, scheduling, audit) + process worker BullMQ dùng chung code.
- Tối ưu tuyến: **dịch vụ Python riêng** (FastAPI + OR-Tools) vì hệ sinh thái OR-Tools mạnh nhất ở Python.
- Dữ liệu: PostgreSQL 16 trên RDS Multi-AZ, Redis ElastiCache, S3.
- Hạ tầng: AWS ap-northeast-1, ECS Fargate, Terraform.
- Prototype **không** copy thẳng vào code chính; chỉ mang theo quy tắc (đã có test) và schema làm điểm xuất phát.

## Phương án đã cân nhắc

| Phương án | Ưu | Nhược | Kết luận |
|---|---|---|---|
| Giữ Vercel + Supabase | Có sẵn, rẻ, đội đã quen | Dữ liệu ngoài kiểm soát vị trí; job dài và mạng nội bộ khó; bảng mở ra trình duyệt phải dựa RLS | Loại |
| Next.js full-stack (API route) trên AWS | Ít thành phần | Job nền, worker, module hoá nghiệp vụ kém; khó chia việc FE/BE | Loại |
| Microservices theo nghiệp vụ | Mở rộng độc lập | Chi phí vận hành lớn so với quy mô | Loại |
| Modular monolith NestJS | Một deploy, ranh giới module rõ, TypeScript chung FE/BE | Phải giữ kỷ luật ranh giới module | **Chọn** |

## Hệ quả

- Thêm chi phí vận hành ECS / RDS / Redis so với prototype; bù lại bằng Terraform và môi trường dev/test/UAT/prod giống nhau.
- Tách optimizer giúp chạy giới hạn CPU riêng, không ảnh hưởng API.
- Khi mở thêm kho / khách thuê → xem lại tách service (điều kiện ghi ở COLDCHAIN_DESIGN §2).
