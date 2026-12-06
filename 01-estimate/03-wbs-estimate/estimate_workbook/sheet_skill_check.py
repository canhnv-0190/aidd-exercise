"""Skill Check sheet: minimum level per position and RFP technical demands vs the planned team."""
from openpyxl.styles import Font

from .input_skill_requirements import DEMANDS, POSITIONS
from .sheet_styles import fill, header, style_row, title, widths

RISK_COLORS = {"Cao": "F4B084", "Trung bình": "FFF2CC", "Thấp": "E2EFDA"}


def write_skill_check(wb):
    ws = wb.create_sheet("Skill Check")
    title(ws, "Kiểm tra level thành viên so với yêu cầu kỹ thuật RFP",
          "Chưa có danh sách người thật: khi gán người, điền cột 'Người được gán' và 'Đạt?'.")
    header(ws, 3, ["Vị trí", "Số người", "Level tối thiểu", "Kỹ năng bắt buộc", "Tiếng Nhật", "Người được gán", "Đạt?"])
    for i, row in enumerate(POSITIONS, start=4):
        ws.append(list(row) + ["", ""])
        style_row(ws, i, 1, 7)
    r = 4 + len(POSITIONS) + 2
    ws.cell(row=r, column=1, value="Yêu cầu kỹ thuật khó trong RFP và level cần có").font = Font(bold=True, size=12)
    header(ws, r + 1, ["Yêu cầu RFP", "Kỹ năng", "Vị trí", "Level", "Rủi ro nếu thiếu", "Biện pháp", ""])
    for i, row in enumerate(DEMANDS, start=r + 2):
        for c, v in enumerate(row, start=1):
            ws.cell(row=i, column=c, value=v)
        style_row(ws, i, 1, 6)
        ws.cell(row=i, column=5).fill = fill(RISK_COLORS[row[4]])
    widths(ws, {"A": 34, "B": 34, "C": 20, "D": 48, "E": 14, "F": 60, "G": 8})
