"""One-time items the RFP prices separately (S5-02) and option items kept out of the base total (S3-05).

ONE_TIME: (group, task, RFP reference, {role: hours}). Hours are direct; no PM / BrSE percentage is added on top.
OPTIONS: (item, RFP reference, MD estimate, note). Shown for information only, never summed into the base price.
"""
MIG, TRN, HYP = "Chuyển đổi dữ liệu", "Đào tạo", "Hypercare 4 tuần"

ONE_TIME = [
    (MIG, "Profiling 6 nhóm nguồn: master 11 CSV, tồn ~28.000 dòng, lịch sử giao 3 năm, nhiệt ~2,5 triệu, tuyến / POD 180.000, gạo / bò", "S4-01", {"BE": 24}),
    (MIG, "Workshop mapping, chủ dữ liệu ký duyệt mapping và danh sách ngoại lệ", "S4-01, DR-MIG-01", {"BrSE": 24, "BE": 8}),
    (MIG, "Công cụ chuyển đổi có lineage: file, dòng, biến đổi, ACCEPT / REJECT / DUPLICATE / BUSINESS-REVIEW + lý do", "DR-MIG-01", {"BE": 48}),
    (MIG, "Quy tắc biến đổi: ngày đa định dạng không tự suy, đổi mã khách, dòng hoàn âm, mã bò 9 chữ số → review", "S4-01, R-06", {"BE": 24}),
    (MIG, "Chuyển ảnh POD cũ khi hash và liên kết đầy đủ", "S4-01", {"BE": 12}),
    (MIG, "Dry run, rehearsal 1, rehearsal 2, final load: chạy + đối chiếu nguồn = nhận + loại + trùng", "S4-01, ACC-MIG-01", {"BE": 48, "QA": 32, "Infra": 12}),
    (MIG, "Báo cáo đối chiếu theo loại bản ghi, bộ hồ sơ ký nghiệm thu", "S4-01", {"BE": 16, "BrSE": 16}),
    (MIG, "Runbook cutover: đóng băng master T-5, đơn T-8h, snapshot rollback, go / no-go", "S4-02", {"PM": 16, "Infra": 12, "BE": 8}),
    (MIG, "Tuần chạy song song: hệ thống cũ chỉ đọc, giải trình chênh lệch báo cáo", "S4-02", {"BrSE": 16, "BE": 8}),
    (TRN, "Tài liệu đào tạo tiếng Nhật theo 7 nhóm vai trò + bài kiểm tra kiến thức", "OPS-TRN-01", {"BrSE": 48, "QA": 16, "Design": 8}),
    (TRN, "Sandbox dữ liệu che (masked) dùng chung cho đào tạo và UAT", "OPS-TRN-01, OPS-ENV-01", {"Infra": 8, "BE": 8}),
    (TRN, "Buổi đào tạo theo vai trò (7 nhóm × 2 buổi × 3h) + đào tạo lại", "OPS-TRN-01", {"BrSE": 50, "BE": 21}),
    (HYP, "Trực hypercare 4 tuần: severity matrix, leo thang, báo cáo SLA", "OPS-SUP-01", {"BE": 80, "FE": 40, "QA": 40, "Infra": 16, "BrSE": 80, "PM": 16}),
]

OPTIONS = [
    ("Kết nối datalogger / IoT trực tiếp (thay cho import CSV)", "S3-05, FIG-036", 30, "RFP để ngoài gói cơ bản; ước tính gồm AWS IoT Core, cổng nhận dữ liệu, quản lý mất kết nối"),
    ("Dự báo nhu cầu, đề xuất bổ sung tồn / giảm hủy", "S3-05, D8", None, "Ngoài phạm vi; cần dữ liệu R-03 đầy đủ để ước tính"),
]
