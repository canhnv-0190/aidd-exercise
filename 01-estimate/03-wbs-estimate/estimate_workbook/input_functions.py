"""Function list of Product B with per-role sizing inputs.

be = (base MD, complexity, domain factor); fe = (base MD, complexity). Implementation hours = product x hours/MD.
qa = complexity level used to look up the test-case count in Appendix. risk = buffer level in Appendix.
"""

MUST, NICE, LOW = "Must", "Nice to have", "Low"
S, M, C, VC = "Đơn giản", "Trung bình", "Phức tạp", "Rất phức tạp"
R_LOW, R_MID, R_HIGH = "Thấp", "Trung bình", "Cao"
DOM = 1.25  # domain factor for cold-chain / JP-regulation rules

# (id, group, name, business rule / note, roles, priority, be, fe, qa, risk)
FUNCTIONS = [
    ("A1", "A. Nền tảng", "Đăng nhập SSO, MFA, phân quyền RBAC", "OIDC với IdP công ty; MFA vai trò đặc quyền; 8 vai trò; tách người lập / người duyệt; máy dùng chung: phiên ngắn, tự khóa", "Tất cả", MUST, (3.5, 1.3, 1.0), (1.5, 1.0), C, R_MID),
    ("A2", "A. Nền tảng", "Quản lý người dùng, tài xế, thiết bị", "Xác thực thiết bị quản lý cho tài xế; hồ sơ tài xế / người nhận tối thiểu (DR-PRIV-01)", "ADM", MUST, (1.5, 1.0, 1.0), (1.0, 1.0), M, R_LOW),
    ("A3", "A. Nền tảng", "Kho / khu / vị trí kệ", "Vị trí gắn 1 dải nhiệt, sức chứa, trạng thái đóng; khu cách ly -Q", "ADM, WM", MUST, (1.0, 1.2, 1.0), (1.0, 1.2), M, R_LOW),
    ("A4", "A. Nền tảng", "Ngưỡng nhiệt 3 dải", "15–25 / 0–5 / ≤-18°C; phiên bản theo ngày hiệu lực; giao dịch cũ giữ phiên bản đã dùng", "ADM, QA", MUST, (1.5, 1.2, DOM), (1.0, 1.0), M, R_LOW),
    ("A5", "A. Nền tảng", "Sản phẩm", "Dải nhiệt; loại hạn 賞味/消費; làn truy xuất (gạo / bò / nội bộ)", "ADM", MUST, (1.5, 1.2, DOM), (1.0, 1.2), M, R_LOW),
    ("A6", "A. Nền tảng", "Khách hàng, điểm giao, nhà cung cấp", "Khung giờ nhận hàng từng điểm; nhà cung cấp gắn làn truy xuất", "ADM", MUST, (1.5, 1.0, 1.0), (1.5, 1.0), M, R_LOW),
    ("A7", "A. Nền tảng", "Xe", "Loại xe, khoang nhiệt, tải trọng", "ADM, DSP", MUST, (1.0, 1.0, 1.0), (0.75, 1.0), S, R_LOW),
    ("A8", "A. Nền tảng", "Nhập dữ liệu gốc từ CSV", "Báo lỗi từng dòng", "ADM", NICE, (1.5, 1.2, 1.0), (0.75, 1.0), M, R_LOW),
    ("A9", "A. Nền tảng", "Duyệt & phiên bản dữ liệu gốc", "created → review → active → retired; người đề xuất không tự duyệt; effective_from/to (DR-MST-01)", "ADM", MUST, (2.5, 1.3, 1.0), (1.5, 1.0), C, R_MID),
    ("A10", "A. Nền tảng", "Hợp đồng khách – SKU", "Điều kiện giao 車上/軒先; quy tắc khung hạn ONE_THIRD / ONE_HALF / LABEL_DATE_ONLY; chưa chốt → business review (R-04)", "ADM", MUST, (1.5, 1.2, DOM), (1.0, 1.0), M, R_MID),
    ("B1", "B. Nhập kho", "Lịch hẹn nhập (appointment)", "ETA nhà cung cấp, dải nhiệt xe, số dòng dự kiến; cảnh báo trùng mã tham chiếu", "WM", MUST, (1.5, 1.2, 1.0), (1.5, 1.0), M, R_LOW),
    ("B2", "B. Nhập kho", "Kiểm hàng nhập (mobile)", "Quét mã; bao bì, số lượng, lô, loại hạn, hạn, nhiệt, ảnh; nhận / từ chối / giữ theo mã lý do; thiếu trường P0 → chặn", "WS", MUST, (2.0, 1.2, DOM), (2.5, 1.2), C, R_LOW),
    ("B3", "B. Nhập kho", "Mã truy xuất gạo / bò", "Gạo: nguồn gốc + giao dịch; bò: đúng 10 chữ số; thiếu → chặn", "WS", MUST, (1.0, 1.2, DOM), (0.75, 1.0), M, R_LOW),
    ("B4", "B. Nhập kho", "Gợi ý vị trí cất hàng", "Theo dải nhiệt, sức chứa, FEFO; chọn vị trí khác phải có lý do; vị trí sai luôn chặn", "WS", MUST, (1.5, 1.2, 1.0), (1.0, 1.0), M, R_LOW),
    ("C1", "C. Tồn kho", "Tra cứu tồn", "Theo SKU / lô / nhà cung cấp / hạn / loại hạn / dải / trạng thái / vị trí", "WM, WS", MUST, (1.5, 1.2, 1.0), (1.5, 1.2), M, R_LOW),
    ("C2", "C. Tồn kho", "Chuyển vị trí, kiểm kê mù, điều chỉnh", "Ghi nguồn / đích / thiết bị; kiểm kê không hiện số sổ; điều chỉnh vượt ngưỡng cần 2 người duyệt", "WM", MUST, (2.5, 1.3, 1.0), (1.5, 1.0), C, R_LOW),
    ("C3", "C. Tồn kho", "Quy tắc hạn dùng & khung hạn giao", "消費期限 quá hạn → chặn cứng; 賞味期限 cảnh báo; khung hạn theo hợp đồng khách – SKU (BR-DELWIN-01)", "WM, QA", MUST, (2.5, 1.5, DOM), (0.5, 1.0), C, R_MID),
    ("C4", "C. Tồn kho", "Trạng thái lô: cách ly / giải phóng / hủy", "Chỉ cho chuyển trạng thái hợp lệ; lịch sử bất biến; lô cách ly không phân bổ, không picking", "WM, QA", MUST, (1.5, 1.2, 1.0), (0.75, 1.0), M, R_LOW),
    ("D1", "D. Xuất kho", "Đơn xuất", "Nhập tay + file ERP (H1); báo lỗi master chưa định nghĩa, trùng tham chiếu", "WM", MUST, (1.5, 1.2, 1.0), (1.5, 1.0), M, R_LOW),
    ("D2", "D. Xuất kho", "Phân bổ lô FEFO/FIFO", "Loại theo thứ tự: 消費期限 → dải nhiệt → cách ly → khung hạn → 日付逆転; phân bổ nguyên tử, không phân bổ trùng", "Hệ thống", MUST, (2.5, 1.5, DOM), None, VC, R_MID),
    ("D3", "D. Xuất kho", "Lịch sử giao theo lô", "Khách × SKU × hạn; bất biến, sửa bằng sự kiện đảo có người duyệt (DR-HIST-01)", "Hệ thống", MUST, (1.5, 1.2, DOM), None, S, R_LOW),
    ("D4", "D. Xuất kho", "Chặn 日付逆転", "So với lô đã giao cho cùng khách – SKU; không mượn lịch sử khách khác; ngoại lệ cần duyệt", "Hệ thống, WM", MUST, (2.0, 1.5, DOM), (1.0, 1.0), VC, R_MID),
    ("D5", "D. Xuất kho", "Picking (mobile)", "Gom task theo khu / tuyến / thứ tự xếp xe; quét sai lô → chặn", "WS", MUST, (2.0, 1.2, 1.0), (2.0, 1.2), C, R_LOW),
    ("D6", "D. Xuất kho", "Kiểm xếp xe, kiểm trước xuất, phiếu giao", "Quét SKU / lô / số lượng / xe / số seal; nhiệt xe + hàng; ngoài ngưỡng → sai lệch, chặn xuất", "WS", MUST, (2.0, 1.2, DOM), (1.5, 1.0), C, R_LOW),
    ("D7", "D. Xuất kho", "Trả hàng / khiếu nại", "Gắn dòng giao, lô, bằng chứng, trạng thái, lịch sử giám hộ; xử lý tồn tách riêng", "CS, QA", MUST, (1.5, 1.2, 1.0), (1.5, 1.0), M, R_LOW),
    ("E1", "E. HACCP & nhiệt độ", "Import CSV datalogger", "Lưu hash SHA-256; file trùng xử lý idempotent; lỗi định dạng từ chối theo số dòng; timezone thiết bị", "QA", MUST, (2.0, 1.2, 1.0), (0.75, 1.0), M, R_LOW),
    ("E2", "E. HACCP & nhiệt độ", "Quản lý thiết bị logger", "Gắn khu; hiệu lực vận hành", "ADM", MUST, (1.0, 1.0, 1.0), (0.75, 1.0), S, R_LOW),
    ("E3", "E. HACCP & nhiệt độ", "Biểu đồ nhiệt theo khu", "Từ dữ liệu đã import", "WM, QA", NICE, (1.0, 1.2, 1.0), (1.5, 1.2), M, R_LOW),
    ("E4", "E. HACCP & nhiệt độ", "Đánh giá & hàng đợi cảnh báo", "Theo phiên bản ngưỡng; first/last/peak/duration; review lần đầu ≤15 phút, quá hạn đánh dấu; email qua mail relay", "QA, WM", MUST, (2.0, 1.3, DOM), (1.5, 1.0), C, R_MID),
    ("E5", "E. HACCP & nhiệt độ", "Sổ HACCP & hàng đợi thiếu bản ghi", "Logger 15 phút, mỗi lần nhập/xuất, vệ sinh mỗi ca, ra vào; thiếu → completeness queue, không tự đóng; review ngày / tháng", "QA", MUST, (2.5, 1.3, DOM), (1.5, 1.0), C, R_MID),
    ("E6", "E. HACCP & nhiệt độ", "Truy xuất nguồn gốc", "Tìm theo lô / SKU / NCC / nguồn gốc gạo / mã bò; hiện điểm dữ liệu kết thúc", "QA", MUST, (2.0, 1.2, DOM), (1.0, 1.0), C, R_LOW),
    ("E7", "E. HACCP & nhiệt độ", "Hồ sơ sai lệch (deviation case)", "Cảnh báo → điều tra → bằng chứng → khắc phục → quyết định giải phóng / hủy; thiếu lý do hoặc tệp → không đóng", "QA", MUST, (2.0, 1.3, DOM), (1.5, 1.2), C, R_MID),
    ("E8", "E. HACCP & nhiệt độ", "Nhật ký vệ sinh ca, khách & tài xế ra vào", "Bản ghi HACCP hằng ngày (lưu 1 năm)", "WS, QA", MUST, (1.0, 1.0, 1.0), (1.0, 1.0), S, R_LOW),
    ("E9", "E. HACCP & nhiệt độ", "Ca thu hồi (recall case)", "Phạm vi, lô, khách, đầu mối, task, hạn; đối chiếu affected = on-hand + shipped = returned + unresolved + disposed", "QA", MUST, (2.0, 1.3, DOM), (1.5, 1.0), C, R_MID),
    ("E10", "E. HACCP & nhiệt độ", "Thông báo thu hồi", "Sinh từ dữ liệu ca; có phiên bản; cần duyệt trước khi gửi", "QA", MUST, (1.0, 1.2, 1.0), (0.75, 1.0), M, R_LOW),
    ("F1", "F. Lập lịch giao", "Quy tắc giờ lái 2024", "Năm 960h / 3.300h, tháng 284h, ngày 13–15h, nghỉ 11h (tối thiểu 9h), lái TB, liên tục 4h; có phiên bản", "ADM", MUST, (2.0, 1.3, DOM), (1.0, 1.0), M, R_MID),
    ("F2", "F. Lập lịch giao", "Ghi giờ làm tài xế (mobile)", "Bắt đầu / nghỉ / kết thúc", "DRV", MUST, (1.0, 1.2, 1.0), (1.5, 1.0), S, R_LOW),
    ("F3", "F. Lập lịch giao", "Ma trận quãng đường", "Dịch vụ bản đồ có bản quyền; timeout + cache; ước tính quá 24h → không phát hành", "Hệ thống", MUST, (2.0, 1.2, 1.0), None, S, R_LOW),
    ("F4a", "F. Lập lịch giao", "Tối ưu tuyến – mô hình VRP", "Khung giờ, tải trọng, khoang nhiệt xe, service time, giờ depot", "Hệ thống", MUST, (3.0, 1.5, 1.0), None, None, R_HIGH),
    ("F4b", "F. Lập lịch giao", "Tối ưu tuyến – ràng buộc giờ lái", "Chèn điểm nghỉ trước 4h lái liên tục; vi phạm → hiện khoảng thời gian chính xác", "Hệ thống", MUST, (2.5, 1.5, DOM), None, None, R_HIGH),
    ("F4c", "F. Lập lịch giao", "Tối ưu tuyến – API, chạy nền, giới hạn thời gian giải", "Đơn chưa xếp và lý do luôn hiển thị", "DSP", MUST, (2.0, 1.2, 1.0), None, VC, R_MID),
    ("F5", "F. Lập lịch giao", "Màn điều phối", "Xem đề xuất, kéo thả chỉnh tay, kiểm tra lại ràng buộc", "DSP", MUST, (1.5, 1.2, 1.0), (3.0, 1.4), C, R_LOW),
    ("F6", "F. Lập lịch giao", "Màn tài xế", "Lịch trình, điểm nghỉ, checkpoint POD", "DRV", MUST, (1.0, 1.0, 1.0), (1.5, 1.2), M, R_LOW),
    ("F7", "F. Lập lịch giao", "Phát hành tuyến có phiên bản", "Gắn phiên bản quy tắc lúc phát hành; sửa sau phát hành phải nhập lý do; tài xế nhận bản mới", "DSP", MUST, (1.0, 1.2, 1.0), (0.75, 1.0), M, R_LOW),
    ("F8", "F. Lập lịch giao", "Sự cố bất khả kháng", "Tai nạn, hỏng xe, thiên tai có bằng chứng; tách khỏi báo cáo tuân thủ, không ghi đè kết quả", "DRV, DSP", MUST, (1.0, 1.0, 1.0), (1.0, 1.0), S, R_LOW),
    ("F9", "F. Lập lịch giao", "POD theo điều kiện giao + hàng đợi offline", "車上/軒先: bằng chứng khác nhau; ảnh băm hash, sửa = phiên bản mới; mất mạng: hàng đợi mã hóa tối đa 8h, đồng bộ không trùng", "DRV", MUST, (2.0, 1.3, DOM), (3.0, 1.4), VC, R_HIGH),
    ("G1", "G. Báo cáo", "12 báo cáo vận hành", "Theo catalog RFP (tồn theo hạn, cận hạn, cách ly, thiếu HACCP, vượt nhiệt, SLA cảnh báo, chênh lệch nhập, giao hàng, POD, giờ lái, đối chiếu thu hồi, thay đổi); lọc + CSV", "WM, ADM", MUST, (4.0, 1.2, 1.0), (3.0, 1.0), C, R_MID),
    ("G3", "G. Báo cáo", "Audit log", "Sự kiện chỉ ghi thêm: trạng thái, master, phê duyệt, export, đăng nhập", "ADM, QA", MUST, (1.5, 1.0, 1.0), (0.5, 1.0), S, R_LOW),
    ("G4", "G. Báo cáo", "Xuất bằng chứng kiểm toán", "Hồ sơ, sự kiện, tệp đính kèm, index, hash nguồn; manifest checksum; tái tạo được; lưu trữ PDF/CSV", "QA, AUD", MUST, (2.0, 1.2, 1.0), (1.0, 1.0), M, R_LOW),
    ("H1", "H. Giao tiếp", "Trao đổi file ERP qua SFTP", "orders / inbound / inventory-result CSV UTF-8; theo lịch batch; schema version, idempotency key; sai checksum / trùng key → từ chối cả file", "Hệ thống", MUST, (3.0, 1.3, 1.0), (0.5, 1.0), C, R_MID),
]

# Common (non-function) rows: (id, name, base MD, complexity, apply UT/fix, risk)
BE_COMMON = [
    ("BE-01", "Khởi tạo dự án BE: cấu trúc, xác thực chung, logging, xử lý lỗi", 2.0, 1.0, False, R_LOW),
    ("BE-02", "Thiết kế kiến trúc ứng dụng, mô hình dữ liệu, đặc tả API", 3.0, 1.2, False, R_LOW),
    ("BE-03", "Hỗ trợ UAT (6 tuần)", 4.5, 1.0, False, R_LOW),
    ("BE-04", "Observability: correlation ID, structured log, trace, alert có runbook (NFR-OPS-01)", 2.0, 1.0, False, R_LOW),
    ("BE-05", "Bảo mật: mã hóa DB / tệp / hàng đợi offline, threat model, SBOM, quét lỗ hổng (NFR-SEC-03)", 3.0, 1.0, False, R_LOW),
    ("BE-06", "Hiệu năng: truy vết 3 năm ≤60 giây (300.000 dòng giao, 2,5 triệu bản ghi nhiệt), p95 (NFR-PERF)", 2.5, 1.2, False, R_MID),
]
FE_COMMON = [
    ("FE-01", "Khởi tạo dự án FE: layout, tiếng Nhật / JST, WCAG 2.2 AA, component dùng chung, quét mã bằng camera", 4.0, 1.0, False, R_LOW),
    ("FE-02", "Hỗ trợ UAT (6 tuần)", 3.0, 1.0, False, R_LOW),
]

# Functions that must be done first (prerequisites). Shown in the Function List sheet and function-list.md.
DEPENDENCIES = {
    "A1": "—", "A2": "A1", "A3": "—", "A4": "—", "A5": "—", "A6": "—", "A7": "—", "A8": "A3, A5, A6, A7",
    "A9": "A1", "A10": "A5, A6",
    "B1": "A5, A6", "B2": "A3, A4, A5, B1", "B3": "A5, B2", "B4": "A3, B2",
    "C1": "B2, B4", "C2": "C1", "C3": "A5, A10, C1", "C4": "C1",
    "D1": "A5, A6", "D2": "C1, C3, C4, D1", "D3": "A5, A6 (dữ liệu ghi khi giao hoàn tất)", "D4": "D2, D3",
    "D5": "D2, D4", "D6": "D5", "D7": "F9",
    "E1": "E2", "E2": "A3", "E3": "E1", "E4": "A4, E1", "E5": "B2, D6, E4, E8", "E6": "B3, D3",
    "E7": "C4, E4", "E8": "A1", "E9": "E6", "E10": "E9",
    "F1": "—", "F2": "A2, F1", "F3": "A6", "F4a": "A6, A7, D1, F3", "F4b": "F1, F2, F4a", "F4c": "F4a, F4b",
    "F5": "F4c", "F6": "F7", "F7": "F5", "F8": "F6", "F9": "D6, F6",
    "G1": "C1, C3, E4, E5, F9", "G3": "A1", "G4": "G3",
    "H1": "D1, B1, C1",
}
