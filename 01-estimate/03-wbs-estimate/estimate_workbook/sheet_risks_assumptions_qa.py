"""Risk register, assumptions and open customer questions."""
from .sheet_styles import header, style_row, title, widths

# (id, risk, category, probability 1-5, impact 1-5, mitigation)
RISKS = [
    ("R1", "Lịch nén (thiết kế cơ bản 5 tuần thay vì 8, UAT chồng kiểm thử tích hợp) để kịp go-live 01/06/2027", "Lịch", 4, 4, "Tăng lên 12 người; chốt yêu cầu tuần 3; khách cử chủ sở hữu từ đầu; theo dõi đường găng hằng tuần"),
    ("R2", "Quy tắc hạn dùng / 日付逆転 / khung hạn hiểu sai vì là nghiệp vụ đặc thù", "Phạm vi", 4, 4, "Dùng đúng fixture RFP (R-04, R-06) làm test case; BrSE chốt bảng quy tắc với khách"),
    ("R3", "Thuật toán tối ưu tuyến không đạt chất lượng / thời gian giải với dữ liệu thật", "Kỹ thuật", 3, 5, "PoC sớm với routes-and-drivers.csv; dự phòng: lập tay + kiểm tra ràng buộc"),
    ("R4", "Dữ liệu cũ bẩn (ngày đa định dạng, đổi mã khách, hoàn âm) làm rehearsal không đạt", "Dữ liệu", 4, 4, "Profiling ngay tuần đầu; chủ dữ liệu ký danh sách ngoại lệ trước rehearsal 1"),
    ("R5", "Hàng đợi POD offline (PWA, mã hóa, 8h) khó ổn định trên thiết bị tài xế", "Kỹ thuật", 3, 4, "PoC trên thiết bị quản lý thật; kiểm thử ngắt mạng tại điểm bàn giao"),
    ("R6", "Thao tác mobile trong kho lạnh (găng tay, mạng yếu)", "Kỹ thuật", 3, 3, "Kiểm thử tại kho thực tế; nút lớn, quét mã là chính"),
    ("R8", "Không tuyển / gán được người đạt level ở vị trí then chốt (tối ưu tuyến, PWA offline, Data Lead, BrSE N1)", "Nhân sự", 3, 5, "Chốt người trước kick-off theo sheet Skill Check; dự phòng chuyên gia ngoài 0.2 FTE"),
    ("R7", "Quy định giờ lái / HACCP thay đổi hoặc diễn giải khác nhau", "Bên ngoài", 2, 4, "Quy tắc lưu dạng cấu hình có phiên bản; kiểm lại nguồn pháp lý trước khi chốt thiết kế (OPS-LAW-01)"),
]
ASSUMPTIONS = [
    "Phạm vi theo RFP YCL-RFP-2026-01 v2.0; đối chiếu từng mã ở sheet RFP Coverage.",
    "Web tiếng Nhật responsive + PWA cho mobile; không làm app native; kho không chạy offline, chỉ POD có hàng đợi offline 8h.",
    "Dữ liệu nhiệt nhận bằng file CSV từ datalogger (IF-LOG-01); kết nối IoT trực tiếp là hạng mục tùy chọn, không nằm trong giá cơ bản.",
    "Đơn xuất, lịch hẹn nhập, kết quả tồn trao đổi với ERP bằng CSV qua SFTP; SSO bằng OIDC với IdP công ty; email qua mail relay công ty.",
    "Tối ưu tuyến cho 1 kho, 9 tài xế; năng lực hệ thống tính cho 80 người dùng đồng thời và 300.000 dòng giao (NFR-PERF).",
    "Chuyển đổi dữ liệu, đào tạo, hypercare 4 tuần tách giá riêng (sheet Migration-Training).",
    "Chưa gồm: chi phí cloud hằng tháng, phí API bản đồ, hỗ trợ sau hypercare, đi lại, thuế (báo riêng theo mẫu S5-02).",
    "Tất cả hệ số (UT, Fix bug, năng suất QA, buffer, PM, BrSE, đơn giá) ở sheet Appendix.",
    "Lịch: bắt đầu 04/01/2027, go-live 01/06/2027 bằng cách tăng lên 12 người (cao điểm ~9,6 FTE); thiết kế cơ bản rút còn 5 tuần, chạy song song UI/UX và profiling dữ liệu.",
]
# (question, estimate impact, functions, answer from the RFP or "" if still open)
QUESTIONS = [
    ("Ngưỡng nhiệt cụ thể của Yuki cho 常温 / 冷蔵 / 冷凍?", "Thấp", "A4, B2, E4", "RFP D2 / R-01: 15–25°C, 0–5°C, ≤-18°C; logger 15 phút."),
    ("賞味期限: ngưỡng cho phép xuất (vd. quy tắc 1/3) có khác nhau theo khách không?", "Cao", "C3, D2", "RFP D3 / R-04: theo hợp đồng khách – SKU (ONE_THIRD / ONE_HALF / LABEL_DATE_ONLY); 2 dòng chưa chốt → business review."),
    ("日付逆転: so theo sản phẩm × khách hay sản phẩm × điểm giao? Ngoại lệ do ai duyệt?", "Cao", "D3, D4", "RFP BR-DATE-01: khách × SKU. Người duyệt ngoại lệ: chưa nêu, còn mở."),
    ("Hãng / giao thức cảm biến nhiệt, tần suất gửi? Đã có thiết bị chưa?", "Cao", "E1, E2, Infra", "RFP S3-05 / IF-LOG-01: chỉ nhận CSV từ datalogger theo ca / ngày; kết nối trực tiếp ngoài phạm vi."),
    ("Thời gian lưu sổ HACCP; mẫu biểu đang dùng?", "Trung bình", "E5", "RFP S3-04 / R-05: 3 năm (nhiệt, phiếu, sai lệch, tuyến); 1 năm (vệ sinh, ra vào); mẫu FORM-HACCP-01, FORM-DEV-01."),
    ("Số xe, tài xế, điểm giao/ngày; xe nhiều khoang nhiệt? Có nhiều kho xuất phát không?", "Cao", "F3, F4", "RFP S1-02: 1 trung tâm, 9 tài xế; số xe và xe nhiều khoang: chưa nêu, còn mở."),
    ("Đơn xuất có cần nhận qua API / EDI từ chuỗi bán lẻ không?", "Trung bình", "D1", "RFP IF-ERP-01: CSV UTF-8 qua SFTP với ERP (orders, inbound, inventory-result)."),
    ("Có cần di chuyển dữ liệu từ hệ thống / Excel hiện tại không?", "Trung bình", "A8", "RFP S4-01: có, 6 nhóm nguồn, 2 rehearsal + final load; tách giá riêng."),
    ("Ngân sách cloud hằng tháng, yêu cầu đặt dữ liệu tại Nhật?", "Trung bình", "Infra", "Ngân sách: chưa nêu. RFP S5-02 yêu cầu báo phí cloud định kỳ theo giả định 80 người dùng."),
    ("日付逆転: lúc go-live chưa có lịch sử giao. Khách cung cấp được 'lô / hạn dùng đã giao gần nhất' theo khách × sản phẩm từ hệ thống cũ không? Nếu không, lần giao đầu xử lý thế nào?", "Cao", "D3, D4", "RFP S4-01: chuyển lịch sử giao 3 năm (FY2024–FY2026); dòng thiếu hạn → business review."),
    ("Giờ lái: quy tắc nghỉ giữa 2 ca cần giờ kết thúc ca hôm trước. Ngày go-live lấy từ chấm công hiện tại hay nhập tay?", "Trung bình", "F2, F4b", ""),
    ("Đăng nhập: có cần SSO (Google Workspace / Microsoft 365 / Entra ID) hay xác thực 2 lớp không? Hiện nhân viên dùng tài khoản công ty nào? Tài xế, nhân viên kho thời vụ có tài khoản công ty không?", "Trung bình", "A1, A2", "RFP NFR-SEC-01 / IF-IDP-01: SSO bằng OIDC, MFA cho vai trò đặc quyền, xác thực thiết bị cho tài xế. IdP cụ thể: chưa nêu."),
    ("Lịch: RFP đặt bắt đầu 2026-10-05, go-live 2027-06-01. Bên mình đề xuất bắt đầu 04/01/2027, giữ go-live 01/06 bằng cách tăng người. Khách đồng ý rút thiết kế cơ bản từ 8 xuống 5 tuần không? Phía Yuki bố trí được 6 chủ sở hữu và người UAT từ tuần 16 không?", "Cao", "Schedule", ""),
]

def write_risks_assumptions_qa(wb):
    ws = wb.create_sheet("Rủi ro")
    title(ws, "Rủi ro")
    header(ws, 3, ["ID", "Rủi ro", "Loại", "Xác suất (1-5)", "Tác động (1-5)", "Điểm", "Giảm thiểu"])
    for i, (rid, risk, cat, p, imp, mit) in enumerate(RISKS, start=4):
        ws.append([rid, risk, cat, p, imp, f"=D{i}*E{i}", mit])
        style_row(ws, i, 1, 7)
    widths(ws, {"A": 6, "B": 55, "C": 12, "D": 10, "E": 10, "F": 8, "G": 60})

    ws = wb.create_sheet("Giả định")
    title(ws, "Giả định ước lượng")
    header(ws, 3, ["#", "Giả định"])
    for i, text in enumerate(ASSUMPTIONS, start=1):
        ws.append([i, text])
        style_row(ws, i + 3, 1, 2)
    widths(ws, {"A": 5, "B": 120})

    ws = wb.create_sheet("Q&A")
    title(ws, "Câu hỏi cần khách trả lời")
    header(ws, 3, ["#", "Câu hỏi", "Ảnh hưởng estimate", "Chức năng", "Trả lời", "Trạng thái"])
    for i, (q, impact, funcs, answer) in enumerate(QUESTIONS, start=1):
        ws.append([i, q, impact, funcs, answer, "Answered (RFP)" if answer else "Open"])
        style_row(ws, i + 3, 1, 6)
    widths(ws, {"A": 5, "B": 70, "C": 14, "D": 16, "E": 40, "F": 16})
