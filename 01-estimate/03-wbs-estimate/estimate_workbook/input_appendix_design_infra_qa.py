"""Appendix coefficients plus the Design, Infra and QA work items.

Every coefficient becomes an Excel defined name (key) so role sheets reference it by formula.
"""
from .input_functions import C, M, R_HIGH, R_LOW, R_MID, S, VC

# (defined name, label, value, unit, note)
APPENDIX_PARAMS = [
    ("H_PER_MD", "Số giờ / 1 MD", 8, "giờ", ""),
    ("MD_PER_MM", "Số MD / 1 MM (người-tháng)", 20, "MD", ""),
    ("COST_MD", "Đơn giá", 40000, "¥/MD", "Áp dụng chung mọi vai trò"),
    ("BE_UT", "BE – Unit test", 0.20, "% Implement", "Viết + chạy unit test"),
    ("BE_FIX", "BE – Fix bug", 0.15, "% Implement", "Sửa bug do QA/UAT phát hiện"),
    ("FE_UT", "FE – Unit test", 0.15, "% Implement", "Test component / logic màn hình"),
    ("FE_FIX", "FE – Fix bug", 0.15, "% Implement", ""),
    ("QA_CREATE_RATE", "QA – Năng suất viết test case", 6, "TC / giờ", "Gồm review TC"),
    ("QA_EXEC_RATE", "QA – Năng suất thực thi test", 12, "TC / giờ", "Vòng 1, gồm log bug"),
    ("QA_RETEST", "QA – Vòng 2 (retest + hồi quy)", 0.50, "% vòng 1", ""),
    ("QA_MGMT", "QA – Báo cáo test, quản lý bug", 0.10, "% (viết + thực thi)", ""),
    ("DES_REVISION", "Design – Chỉnh sửa theo feedback", 0.20, "% thiết kế màn hình", ""),
    ("PM_PCT", "PM", 0.10, "% tổng công BE+FE+QA+Design+Infra", ""),
    ("BRSE_PCT", "BrSE", 0.14, "% tổng công BE+FE+QA+Design+Infra", "BrSE middle + comtor"),
]
PERCENT_KEYS = {"BE_UT", "BE_FIX", "FE_UT", "FE_FIX", "QA_RETEST", "QA_MGMT", "DES_REVISION", "PM_PCT", "BRSE_PCT"}

RISK_TABLE = [(R_LOW, 0.05, "Nghiệp vụ rõ, công nghệ quen"), (R_MID, 0.10, "Quy tắc nghiệp vụ đặc thù cần xác nhận"),
              (R_HIGH, 0.20, "Chưa rõ thiết bị / thuật toán, cần PoC")]
TC_TABLE = [(S, 20, "CRUD đơn giản, ít quy tắc"), (M, 40, "Nhiều trường / trạng thái"),
            (C, 60, "Nhiều luồng, quy tắc nghiệp vụ, thiết bị"), (VC, 90, "Thuật toán / quy tắc đặc thù, nhiều tổ hợp dữ liệu")]
SCREEN_TABLE = [(S, 4, "List / form đơn giản"), (M, 8, "Nhiều trạng thái, bảng + form"), (C, 16, "Dashboard, biểu đồ, kéo thả, mobile nghiệp vụ")]

# Design: (screen, platform, related functions, complexity)
SCREENS = [
    ("Đăng nhập SSO", "Web", "A1", S), ("Báo cáo vận hành (12 loại)", "Web", "G1", C), ("Người dùng, tài xế, thiết bị", "Web", "A2", S), ("Duyệt dữ liệu gốc", "Web", "A9", M), ("Hợp đồng khách – SKU", "Web", "A10", M),
    ("Kho / khu / vị trí", "Web", "A3", M), ("Ngưỡng nhiệt 3 dải", "Web", "A4", M), ("Sản phẩm", "Web", "A5", M),
    ("Khách hàng & điểm giao", "Web", "A6", M), ("Xe", "Web", "A7", S), ("Nhập CSV", "Web", "A8, B1, D1", S),
    ("Lịch hẹn nhập", "Web", "B1", M), ("Tồn kho", "Web", "C1", M), ("Kiểm kê / điều chỉnh", "Web", "C2", M),
    ("Trạng thái lô", "Web", "C4", S), ("Trả hàng / khiếu nại", "Web", "D7", M), ("Đơn xuất", "Web", "D1", M), ("Duyệt ngoại lệ 日付逆転", "Web", "D4", M),
    ("Phiếu giao (bản in)", "Web", "D6", S), ("Biểu đồ nhiệt", "Web", "E3", M), ("Import CSV logger", "Web", "E1", S), ("Hàng đợi cảnh báo", "Web", "E4", M), ("Hồ sơ sai lệch", "Web", "E7", C),
    ("Sổ HACCP", "Web", "E5", M), ("Truy xuất nguồn gốc", "Web", "E6", M), ("Ca thu hồi & thông báo", "Web", "E9, E10", C), ("Thiết bị logger", "Web", "E2", S),
    ("Quy tắc giờ lái", "Web", "F1", M), ("Điều phối / lịch giao", "Web", "F4, F5, F7", C), ("Sự cố bất khả kháng", "Web", "F8", S),
    ("Audit log & xuất bằng chứng", "Web", "G3, G4", M), ("Giám sát file ERP", "Web", "H1", S),
    ("Menu kho", "Mobile", "—", S), ("Kiểm hàng nhập", "Mobile", "B2, B3", C), ("Cất hàng", "Mobile", "B4", M),
    ("Picking", "Mobile", "D5", C), ("Kiểm hàng xuất", "Mobile", "D6", M), ("Tài xế – chấm giờ", "Mobile", "F2", S), ("Vệ sinh ca / ra vào", "Mobile", "E8", S),
    ("Tài xế – danh sách điểm giao", "Mobile", "F6", M), ("Tài xế – POD theo điều kiện giao", "Mobile", "F9", C), ("Tài xế – báo sự cố", "Mobile", "F8", S),
]
DESIGN_FIXED = [("Design system / style guide (màu theo dải nhiệt, component)", 24),
                ("Prototype click-through cho khách duyệt", 16),
                ("Rà soát WCAG 2.2 AA: tương phản, focus, nhãn, lỗi (NFR-ACC-01)", 12)]

# Infra: (task, hours, risk)
INFRA_TASKS = [
    ("Thiết kế kiến trúc hạ tầng, ước tính chi phí cloud", 12, R_LOW),
    ("AWS account, IAM, VPC / subnet / NAT cho 4 môi trường dev / test / UAT / prod (OPS-ENV-01)", 32, R_LOW),
    ("IaC Terraform cho toàn bộ tài nguyên", 24, R_MID),
    ("ECS Fargate + ALB: API, Optimizer, Worker (4 môi trường)", 40, R_LOW),
    ("CloudFront + S3 cho FE, Route 53, chứng chỉ ACM", 8, R_LOW),
    ("RDS PostgreSQL (Multi-AZ ở prod), ElastiCache Redis", 16, R_LOW),
    ("SFTP cho ERP (AWS Transfer Family), kết nối IdP OIDC, mail relay công ty", 16, R_MID),
    ("CI/CD GitHub Actions: FE, API, Optimizer, Worker", 32, R_LOW),
    ("Giám sát: dashboard, alarm, trace, diễn tập observability (NFR-OPS-01)", 32, R_LOW),
    ("Bảo mật: WAF, Secrets Manager, GuardDuty, mã hóa, quét lỗ hổng", 16, R_LOW),
    ("Sao lưu PITR, diễn tập khôi phục (RTO 4h, RPO 15 phút), phát hành có checksum + rollback", 24, R_MID),
    ("Tài liệu vận hành, runbook", 16, R_LOW),
    ("Hỗ trợ go-live, chuyển môi trường prod", 16, R_MID),
]

# QA fixed work: (task, hours)
QA_FIXED = [
    ("Lập test plan / chiến lược kiểm thử", 16),
    ("Kiểm thử tích hợp: nhập → tồn → xuất → giao", 29),
    ("Kiểm thử HACCP & truy xuất end-to-end", 19),
    ("Kiểm thử trên thiết bị mobile thực tế tại kho lạnh", 16),
    ("Kiểm thử mất mạng: hàng đợi POD offline 8h, đồng bộ lại (NFR-AVL-02)", 12),
    ("Load test 80 người dùng đồng thời, p95 đọc ≤2s / ghi ≤3s (NFR-PERF-01)", 24),
    ("Kiểm thử truy vết 3 năm ≤60s với dữ liệu 300.000 dòng (NFR-PERF-02)", 8),
    ("Kiểm thử accessibility WCAG 2.2 AA + báo cáo (NFR-ACC-01)", 16),
    ("Ma trận truy vết test ↔ yêu cầu ↔ defect, bằng chứng nghiệm thu ACC-* (OPS-TEST-01)", 24),
    ("Demo bằng fixture RFP: 12 SKU, biên nhiệt, 日付逆転, tuyến không khả thi, dữ liệu bẩn (R-06)", 12),
    ("Kiểm thử hồi quy trước phát hành", 24),
    ("Hỗ trợ UAT (6 tuần)", 24),
]
