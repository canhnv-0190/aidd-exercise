"""Schedule, team, resource segments and tech stack. Weeks are numbered from PROJECT_START (Monday)."""
from datetime import date

PROJECT_START = date(2027, 1, 4)
TOTAL_WEEKS = 25
HOLIDAY_WEEKS = {6: "Tết", 18: "GW (JP)"}  # Tết: team VN nghỉ cả tuần; Golden Week: khách JP nghỉ 3/5–5/5
TEAM_OFF_WEEKS = {6}

# (phase, owner, start week, end week, colour). Go-live 2027-06-01 (Tue) falls in week 22.
PHASES = [
    ("Khởi động, phân tích yêu cầu, compliance matrix, chốt Q&A", "PM, BrSE, Tech Lead", 1, 3, "8EA9DB"),
    ("Thiết kế cơ bản: kiến trúc, mô hình dữ liệu / trạng thái, giao tiếp, bảo mật", "Tech Lead, BrSE", 2, 5, "A9D08E"),
    ("Thiết kế UI/UX (wireframe → UI)", "Designer", 2, 10, "F4B084"),
    ("PoC tối ưu tuyến & POD offline (PWA)", "Tech Lead, FE", 3, 5, "A9D08E"),
    ("Dựng hạ tầng dev / test, CI/CD, SSO", "Infra", 3, 5, "C9C9C9"),
    ("Profiling dữ liệu cũ, workshop mapping", "Data Lead, BrSE", 2, 5, "B4A7D6"),
    ("Sprint 1: Nền tảng, master, nhập kho (A, B)", "BE, FE, QA", 7, 8, "5B9BD5"),
    ("Sprint 2: Tồn kho, xuất kho (C, D)", "BE, FE, QA", 9, 10, "5B9BD5"),
    ("Sprint 3: HACCP, sai lệch, thu hồi (E)", "BE, FE, QA", 11, 12, "5B9BD5"),
    ("Sprint 4: Lập lịch, POD, báo cáo, ERP (F, G, H)", "BE, FE, QA", 13, 15, "5B9BD5"),
    ("Công cụ chuyển đổi dữ liệu + lineage", "Data Lead", 7, 13, "B4A7D6"),
    ("Dựng môi trường UAT / prod", "Infra", 12, 14, "C9C9C9"),
    ("Viết test case", "QA", 4, 12, "FFD966"),
    ("Thực thi test theo sprint", "QA", 9, 15, "FFD966"),
    ("Kiểm thử tích hợp, load test, bảo mật, accessibility", "QA, BE, Infra", 15, 17, "FFC000"),
    ("Rehearsal chuyển đổi 1 / 2", "Data Lead, QA", 14, 19, "8E7CC3"),
    ("UAT 6 tuần (khách hàng), fix bug UAT", "Khách, BrSE, BE, FE", 16, 21, "FF7C80"),
    ("Đào tạo theo vai trò", "BrSE, QA", 19, 21, "F6B26B"),
    ("Cutover, final load, go-live 01/06", "Infra, PM, Data Lead", 21, 22, "70AD47"),
    ("Hypercare 4 tuần", "BE, FE, QA, BrSE, Infra", 22, 25, "E2EFDA"),
]
MILESTONES = [("M1 Chốt yêu cầu", 3), ("M2 Duyệt thiết kế cơ bản", 5), ("M3 Code complete", 15),
              ("M4 Xong kiểm thử tích hợp", 17), ("M5 Khách nghiệm thu UAT", 21), ("M6 Go-live", 22),
              ("M7 Kết thúc hypercare", 25)]

# Resource plan: role -> [(start week, end week, FTE)]; Tết week is skipped automatically.
# Sized so FTE-weeks x 5 MD matches base + one-time effort per role (Summary + Migration-Training).
RESOURCE_SEGMENTS = {
    "BE": [(1, 2, 0.5), (3, 5, 2), (7, 15, 3.5), (16, 17, 2), (18, 21, 1), (22, 25, 0.5)],
    "FE": [(5, 5, 1), (7, 14, 2), (15, 17, 0.5), (22, 25, 0.25)],
    "QA": [(4, 5, 1), (7, 15, 1.5), (16, 17, 2), (18, 21, 1), (22, 25, 0.5)],
    "Design": [(2, 13, 1), (14, 17, 0.15)],
    "Infra": [(3, 5, 1), (7, 11, 0.2), (12, 14, 0.6), (15, 21, 0.2), (22, 22, 1), (23, 25, 0.2)],
    "PM": [(1, 3, 0.6), (4, 21, 0.45), (22, 25, 0.4)],
    "BrSE": [(1, 5, 1), (7, 15, 0.55), (16, 25, 1)],
}
ROLES = ["BE", "FE", "QA", "Design", "Infra", "PM", "BrSE"]

# Team diagram: (label, responsibility, level 0-2, slot 1-6, colour). Level 1 reports to PM; level 2 to the box above.
TEAM = [
    ("Khách hàng\nCông ty Logistics Lạnh Yuki", "", 0, 1, "FCE4D6"),
    ("PM / Service Lead\n1 người (0.45 FTE)", "QCD, RAID, cutover, hypercare", 0, 3, "8EA9DB"),
    ("BrSE / Cold-chain BA\n1 người", "Q&A, nghiệp vụ, tài liệu JP, đào tạo", 1, 1, "B4C6E7"),
    ("Designer\n1 người", "UI/UX, WCAG 2.2 AA", 1, 2, "F4B084"),
    ("Tech Lead / Architect\n1 người", "Kiến trúc, tối ưu tuyến, review", 1, 3, "A9D08E"),
    ("QA / Test Lead\n1 người", "Test plan, truy vết, load test", 1, 5, "FFD966"),
    ("Infra & Security Lead\n1 người (bán thời gian)", "AWS, SSO, sao lưu, bảo mật", 1, 6, "D9D9D9"),
    ("BE dev 2 người\n+ Data Lead 1 người", "API, HACCP; chuyển đổi dữ liệu, ERP", 2, 3, "C6E0B4"),
    ("FE dev\n2 người", "Web + PWA offline", 2, 4, "C6E0B4"),
    ("QA\n1 người", "Thực thi test", 2, 5, "FFE699"),
]

# (layer, proposal, reason, alternative)
TECH_STACK = [
    ("Frontend web", "Next.js 15 (React, TypeScript), Ant Design, TanStack Query, react-i18next (tiếng Nhật)",
     "Màn nghiệp vụ nhiều bảng/form; Ant Design có sẵn bảng, form, date picker tốt", "Vue 3 + Nuxt"),
    ("Mobile (kho, tài xế)", "Cùng codebase Next.js, responsive + PWA; quét mã bằng camera (ZXing) hoặc máy quét cầm tay",
     "Không làm app native; POD offline 8h: Service Worker + IndexedDB mã hóa (Web Crypto)", "React Native nếu cần chạy offline sâu"),
    ("Biểu đồ / bản đồ", "Apache ECharts; Google Maps JavaScript API", "Biểu đồ nhiệt theo khu, hiển thị tuyến", "Recharts; Mapbox"),
    ("Backend API", "NestJS (Node.js 22, TypeScript), REST + OpenAPI, Prisma ORM", "Cùng ngôn ngữ với FE, cấu trúc module rõ, dễ chia việc",
     "Spring Boot; Laravel"),
    ("Xử lý nền / realtime", "BullMQ + Redis cho job (import CSV, tối ưu tuyến, PDF); WebSocket cho hàng đợi cảnh báo", "Review cảnh báo ≤15 phút, job tối ưu tuyến chạy lâu",
     "AWS SQS + Lambda"),
    ("Tối ưu tuyến", "Python 3.12 + FastAPI + Google OR-Tools (VRP có khung giờ, tải trọng, khoang nhiệt, giờ lái)",
     "OR-Tools miễn phí, hỗ trợ sẵn VRPTW và ràng buộc tùy biến", "Dịch vụ thương mại (Routific, NextBillion)"),
    ("Database", "PostgreSQL 16 (Amazon RDS); bảng nhiệt độ chia partition theo tháng (pg_partman)",
     "Giao dịch kho cần ACID; partition đủ cho vài triệu bản ghi nhiệt/tháng. RDS không hỗ trợ TimescaleDB", "Amazon Timestream cho dữ liệu nhiệt nếu tăng mạnh"),
    ("Cache / hàng đợi", "Amazon ElastiCache for Redis", "Hàng đợi BullMQ, cache dữ liệu gốc", "—"),
    ("Dữ liệu nhiệt", "Upload CSV datalogger (hash SHA-256, idempotent) → Worker đánh giá ngưỡng", "RFP IF-LOG-01: không kết nối live",
     "Tùy chọn: AWS IoT Core"),
    ("Giao tiếp ERP", "AWS Transfer Family (SFTP), CSV UTF-8 có schema version, idempotency key", "RFP IF-ERP-01", "—"),
    ("Quãng đường", "Google Maps Routes API (Compute Route Matrix)", "Dữ liệu đường Nhật chính xác; tính phí theo lượt", "OSRM tự host (miễn phí, kém chính xác hơn)"),
    ("Thông báo / file", "Mail relay công ty (RFP IF-MAIL-01), Web Push; S3 lưu file; Puppeteer xuất PDF phiếu giao, sổ HACCP", "", "LINE WORKS cho thông báo"),
    ("Xác thực", "OIDC với IdP công ty (SSO), MFA vai trò đặc quyền; RBAC + tách người lập / duyệt", "RFP NFR-SEC-01, IF-IDP-01", "Amazon Cognito làm broker"),
    ("Hạ tầng", "AWS ap-northeast-1 (Tokyo): ECS Fargate, ALB, CloudFront + S3, Route 53, ACM, WAF, Secrets Manager",
     "Không quản lý server, dữ liệu đặt tại Nhật", "GCP Cloud Run"),
    ("IaC / CI/CD", "Terraform; GitHub Actions → ECR → ECS", "Dựng lại môi trường giống nhau, triển khai tự động", "AWS CDK; CodePipeline"),
    ("Giám sát", "CloudWatch, OpenTelemetry trace có correlation ID, Sentry", "", "Datadog"),
    ("Kiểm thử", "Jest (BE/FE), pytest (tối ưu tuyến), Playwright (E2E), k6 (load test 80 user), axe (WCAG)", "", ""),
    ("Môi trường", "dev · test · UAT (dữ liệu che) · prod: RDS Multi-AZ, PITR (RPO 15 phút), mỗi service 2 task", "", ""),
]
