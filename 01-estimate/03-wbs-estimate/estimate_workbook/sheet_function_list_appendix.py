"""Function List sheet (priority source of truth) and Appendix sheet (coefficients as defined names)."""
from openpyxl.styles import Font
from openpyxl.worksheet.datavalidation import DataValidation

from .input_appendix_design_infra_qa import APPENDIX_PARAMS, PERCENT_KEYS, RISK_TABLE, SCREEN_TABLE, TC_TABLE
from .input_functions import DEPENDENCIES, FUNCTIONS, LOW, MUST, NICE
from .sheet_styles import INPUT_FILL, PCT_FMT, define_name, fill, header, style_row, title, widths

FUNC_SHEET, APPX_SHEET = "Function List", "Appendix"
PRIORITY_COLORS = {MUST: "F8CBAD", NICE: "DDEBF7", LOW: "EDEDED"}


def write_function_list(wb):
    ws = wb.create_sheet(FUNC_SHEET)
    title(ws, "Function List – Product B", "Ưu tiên: Must / Nice to have / Low (chọn từ danh sách). Đổi ưu tiên ở đây → sheet BE/FE/QA và Summary tự cập nhật.")
    header(ws, 3, ["ID", "Nhóm", "Chức năng", "Quy tắc nghiệp vụ / ghi chú", "Vai trò dùng", "Ưu tiên",
                   "Độ phức tạp (test)", "Mức rủi ro", "BE", "FE", "QA", "Phụ thuộc (làm trước)"])
    row = 4
    for fid, group, name, rule, roles, prio, be, fe, qa, risk in FUNCTIONS:
        ws.append([fid, group, name, rule, roles, prio, qa or "—", risk,
                   "✓" if be else "", "✓" if fe else "", "✓" if qa else "", DEPENDENCIES[fid]])
        style_row(ws, row, 1, 12)
        ws.cell(row=row, column=6).fill = fill(PRIORITY_COLORS[prio])
        ws.cell(row=row, column=7).fill = ws.cell(row=row, column=8).fill = INPUT_FILL
        row += 1
    last = row - 1
    define_name(wb, "FUNC_TABLE", FUNC_SHEET, f"$A$4:$K${last}")
    for options, col in (((MUST, NICE, LOW), "F"), ((r[0] for r in TC_TABLE), "G"), ((r[0] for r in RISK_TABLE), "H")):
        dv = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{col}4:{col}{last}")
    row += 1
    ws.cell(row=row, column=2, value="Đếm theo ưu tiên").font = Font(bold=True)
    for i, prio in enumerate((MUST, NICE, LOW), start=1):
        ws.cell(row=row + i, column=2, value=prio)
        ws.cell(row=row + i, column=3, value=f'=COUNTIF($F$4:$F${last},B{row + i})')
        style_row(ws, row + i, 2, 3)
    widths(ws, {"A": 7, "B": 20, "C": 38, "D": 60, "E": 14, "F": 14, "G": 16, "H": 12, "I": 5, "J": 5, "K": 5, "L": 26})
    ws.freeze_panes = "D4"
    return ws


def _lookup_table(wb, ws, start_row, caption, labels, rows, name, value_fmt=None):
    ws.cell(row=start_row, column=1, value=caption).font = Font(bold=True)
    header(ws, start_row + 1, labels)
    r = start_row + 2
    for key, value, note in rows:
        ws.cell(row=r, column=1, value=key)
        ws.cell(row=r, column=2, value=value).fill = INPUT_FILL
        ws.cell(row=r, column=3, value=note)
        style_row(ws, r, 1, 3, fmt={2: value_fmt} if value_fmt else None)
        r += 1
    define_name(wb, name, APPX_SHEET, f"$A${start_row + 2}:$C${r - 1}")
    return r + 1


def write_appendix(wb):
    ws = wb.create_sheet(APPX_SHEET)
    title(ws, "Appendix – Hệ số tính công", "Ô màu xanh lá là giá trị nhập; mọi sheet BE/FE/QA/Design/Infra/Summary tính theo các ô này.")
    header(ws, 3, ["Tên tham chiếu", "Hệ số", "Giá trị", "Đơn vị", "Ghi chú"])
    r = 4
    for key, label, value, unit, note in APPENDIX_PARAMS:
        ws.append([key, label, value, unit, note])
        style_row(ws, r, 1, 5, fmt={3: PCT_FMT} if key in PERCENT_KEYS else None)
        ws.cell(row=r, column=3).fill = INPUT_FILL
        define_name(wb, key, APPX_SHEET, f"$C${r}")
        r += 1
    r += 1
    r = _lookup_table(wb, ws, r, "Buffer rủi ro theo mức", ["Mức rủi ro", "Buffer", "Khi nào dùng"], RISK_TABLE, "RISK_TABLE", PCT_FMT)
    r = _lookup_table(wb, ws, r, "Số test case theo độ phức tạp chức năng", ["Độ phức tạp", "Số TC", "Mô tả"], TC_TABLE, "TC_TABLE")
    r = _lookup_table(wb, ws, r, "Giờ thiết kế theo độ phức tạp màn hình", ["Độ phức tạp", "Giờ / màn hình", "Mô tả"], SCREEN_TABLE, "SCREEN_TABLE")
    ws.cell(row=r, column=1, value="Công thức").font = Font(bold=True)
    formulas = [
        "BE/FE: Implement (h) = Base MD × Hệ số phức tạp × Hệ số domain × H_PER_MD",
        "BE/FE: UT = Implement × *_UT; Fix bug = Implement × *_FIX; Buffer = (Implement + UT + Fix) × Buffer rủi ro",
        "QA: Viết TC (h) = Số TC / QA_CREATE_RATE; Thực thi (h) = Số TC / QA_EXEC_RATE × (1 + QA_RETEST)",
        "QA: + Báo cáo / quản lý bug = (Viết + Thực thi) × QA_MGMT; + công việc cố định (test plan, tích hợp, UAT…)",
        "Design: Giờ màn hình theo bảng trên × (1 + DES_REVISION) + design system, prototype",
        "PM, BrSE = % tổng giờ BE + FE + QA + Design + Infra",
    ]
    for i, text in enumerate(formulas, start=1):
        ws.cell(row=r + i, column=1, value=text)
    widths(ws, {"A": 22, "B": 38, "C": 14, "D": 30, "E": 36})
    ws.sheet_properties.tabColor = "70AD47"
    return ws


def write_function_list_md(path):
    """Regenerate function-list.md from FUNCTIONS so the markdown never drifts from the workbook."""
    lines = ["# Function List — Product B (Cold Chain WMS)", "",
             "> Nguồn: `../01-requirements-input/product-b-rfp-ja-v2.0-rc4.pdf` (RFP v2.0) và requirement ban đầu. "
             "Sinh từ `estimate_workbook/input_functions.py`; đối chiếu RFP: `rfp-coverage.md`.",
             "> Ưu tiên: **Must** · **Nice to have** · **Low**. Vai trò: xem `role-list.md`.", ""]
    for group in dict.fromkeys(f[1] for f in FUNCTIONS):
        lines += [f"## {group}", "| ID | Chức năng | Quy tắc / ghi chú | Vai trò | Ưu tiên | Phụ thuộc |", "|---|---|---|---|---|---|"]
        lines += [f"| {f[0]} | {f[2]} | {f[3]} | {f[4]} | {f[5]} | {DEPENDENCIES.get(f[0], '—')} |" for f in FUNCTIONS if f[1] == group]
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
