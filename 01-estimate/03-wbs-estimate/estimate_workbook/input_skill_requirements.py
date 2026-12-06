"""Minimum member level per position and the RFP technical demands each level must cover (Skill Check sheet).

No named roster exists yet: 'Người được gán' and 'Đạt?' stay blank for the PM to fill when assigning people.
"""
# (position, headcount, minimum level, must-have skills, Japanese)
POSITIONS = [
    ("PM / Service Lead", 1, "Senior", "Dự án JP offshore, cutover, hypercare, RAID, báo cáo theo bằng chứng", "N2"),
    ("BrSE / Cold-chain BA", 1, "Senior", "Nghiệp vụ kho lạnh / thực phẩm: 賞味・消費期限, 日付逆転, 3分の1ルール, HACCP, 改善基準告示", "N1"),
    ("Tech Lead / Architect", 1, "Senior (≥7 năm)", "NestJS, PostgreSQL, thiết kế sự kiện bất biến + audit, phân bổ đồng thời, OR-Tools VRP", "N3"),
    ("BE dev", 2, "Middle+", "NestJS, PostgreSQL transaction / khóa, idempotency, test tự động", "—"),
    ("Data Lead (BE)", 1, "Senior", "Profiling, ETL có lineage, dữ liệu bẩn, đối chiếu số lượng, SFTP batch", "N3"),
    ("FE dev", 2, "1 Senior + 1 Middle", "Next.js; Senior: PWA offline (Service Worker, IndexedDB, Web Crypto), quét mã; WCAG", "—"),
    ("Designer", 1, "Middle+", "UX màn kho / mobile găng tay, WCAG 2.2 AA, UI tiếng Nhật", "N3"),
    ("QA / Test Lead", 1, "Senior", "Test truy vết yêu cầu ↔ defect, k6 load test, axe accessibility, kiểm thử bảo mật cơ bản", "N2"),
    ("QA", 1, "Middle", "Thực thi test nghiệp vụ, test mobile thực địa", "N3"),
    ("Infra & Security Lead", 1, "Senior", "AWS (PITR, RTO / RPO, Transfer Family, WAF), OIDC, SBOM, quét lỗ hổng, Terraform", "—"),
]

# (RFP demand, skill, position, minimum level, risk if missing, mitigation)
DEMANDS = [
    ("FR-SCH-01–03, F4: tối ưu tuyến có ràng buộc giờ lái", "Mô hình VRPTW với OR-Tools, ràng buộc tùy biến", "Tech Lead", "Senior", "Cao",
     "Hiếm người từng làm VRP thực tế: PoC tuần 3–5; nếu không có, mượn chuyên gia tối ưu 0.2 FTE trong 6 tuần đầu"),
    ("FR-OUT-06, NFR-AVL-02: POD offline mã hóa 8h", "PWA offline, đồng bộ không trùng, mã hóa phía client", "FE dev (Senior)", "Senior", "Cao",
     "Bắt buộc 1 FE Senior từng làm PWA offline; PoC tuần 3–5 trên thiết bị tài xế thật"),
    ("S4-01, DR-MIG-01, ACC-MIG-01: chuyển đổi dữ liệu", "ETL có lineage, xử lý dữ liệu bẩn, đối chiếu", "Data Lead", "Senior", "Cao",
     "Vị trí mới so với bản 04/12; cần người có kinh nghiệm migration thật, không giao cho Junior"),
    ("BR-EXP / BR-DATE / BR-DELWIN, S5-03 lỗi nghiêm trọng", "Hiểu đúng 賞味 / 消費期限, 日付逆転, 3分の1ルール không phải luật", "BrSE", "Senior + N1", "Cao",
     "Nhầm các quy tắc này bị RFP coi là lỗi nghiêm trọng: BrSE học R-07, R-08 trước kick-off; QA Lead review chéo"),
    ("FR-OUT-02: phân bổ nguyên tử, không phân bổ trùng", "Transaction, khóa dòng, test đồng thời", "Tech Lead, BE dev", "Middle+", "Trung bình",
     "Tech Lead viết khung phân bổ; test đồng thời bắt buộc trong CI"),
    ("NFR-SEC-01/02/03, IF-IDP-01: SSO, MFA, mã hóa", "OIDC, quản lý phiên máy dùng chung, threat model", "Infra & Security Lead", "Senior", "Trung bình",
     "RFP yêu cầu có security lead: gộp với Infra, tăng lên 0.4 FTE ở tuần 3–5 và 15–17"),
    ("NFR-PERF-01/02: 80 người dùng, truy vết 3 năm ≤60s", "Index / partition PostgreSQL, k6 load test", "Tech Lead, QA Lead", "Senior", "Trung bình",
     "Sinh dữ liệu 300.000 dòng ngay sprint 2 để đo sớm"),
    ("NFR-BCP-01: RTO 4h, RPO 15 phút, diễn tập quý", "PITR, runbook khôi phục", "Infra & Security Lead", "Senior", "Thấp", "Diễn tập lần 1 trước UAT"),
    ("NFR-ACC-01: WCAG 2.2 AA", "Thiết kế và kiểm thử accessibility", "Designer, QA Lead", "Middle+", "Thấp", "Dùng axe trong CI, checklist WCAG khi review thiết kế"),
    ("S5-01, NFR-LOC-01: tài liệu, đào tạo, giao diện tiếng Nhật", "Tiếng Nhật nghiệp vụ", "BrSE, PM", "N1 / N2", "Trung bình",
     "Đào tạo 7 nhóm vai trò bằng tiếng Nhật: BrSE chính, cần thêm 1 comtor N2 ở tuần 19–21 nếu BrSE quá tải"),
]
