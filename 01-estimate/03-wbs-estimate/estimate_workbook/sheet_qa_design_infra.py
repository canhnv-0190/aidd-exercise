"""QA (create test cases + execution), Design (per screen) and Infra estimate sheets."""
from openpyxl.styles import Font
from openpyxl.worksheet.datavalidation import DataValidation

from .input_appendix_design_infra_qa import DESIGN_FIXED, INFRA_TASKS, QA_FIXED, SCREEN_TABLE, SCREENS
from .input_functions import FUNCTIONS
from .sheet_styles import HOURS_FMT, INPUT_FILL, SUB_FILL, TOTAL_FILL, header, style_row, title, widths


def _total_rows(ws, r, label, hours_col, md_col, hours_formula, last_col):
    ws.cell(row=r, column=2, value=label)
    ws.cell(row=r, column=hours_col, value=hours_formula)
    ws.cell(row=r, column=md_col, value=f"={chr(64 + hours_col)}{r}/H_PER_MD")
    style_row(ws, r, 1, last_col, fill_=TOTAL_FILL, bold=True, fmt={hours_col: HOURS_FMT, md_col: HOURS_FMT})


def write_qa_sheet(wb):
    ws = wb.create_sheet("QA")
    title(ws, "Estimate QA – Viết test case & thực thi test",
          "Số TC theo độ phức tạp (Function List → Appendix). Viết = TC / QA_CREATE_RATE; Thực thi = TC / QA_EXEC_RATE × (1 + QA_RETEST).")
    header(ws, 4, ["ID", "Chức năng", "Ưu tiên", "Độ phức tạp", "Số TC", "Viết TC (h)", "Thực thi (h)", "Tổng (h)", "Tổng (MD)"])
    r = first = 5
    for fid, _, name, *_rest in (f for f in FUNCTIONS if f[8]):
        ws.append([fid, name, f'=VLOOKUP($A{r},FUNC_TABLE,6,FALSE)', f'=VLOOKUP($A{r},FUNC_TABLE,7,FALSE)',
                   f"=VLOOKUP(D{r},TC_TABLE,2,FALSE)", f"=E{r}/QA_CREATE_RATE", f"=E{r}/QA_EXEC_RATE*(1+QA_RETEST)",
                   f"=F{r}+G{r}", f"=H{r}/H_PER_MD"])
        style_row(ws, r, 1, 9, fmt={6: HOURS_FMT, 7: HOURS_FMT, 8: HOURS_FMT, 9: HOURS_FMT})
        r += 1
    sub = r
    ws.cell(row=sub, column=2, value="Cộng theo chức năng")
    for col in "EFGHI":
        ws[f"{col}{sub}"] = f"=SUM({col}{first}:{col}{sub - 1})"
    style_row(ws, sub, 1, 9, fill_=SUB_FILL, bold=True, fmt={c: HOURS_FMT for c in (6, 7, 8, 9)})
    r = sub + 1
    ws.append(["QA-01", "Báo cáo test, quản lý bug", "Chung", "", "", "", "", f"=(F{sub}+G{sub})*QA_MGMT", f"=H{r}/H_PER_MD"])
    style_row(ws, r, 1, 9, fmt={8: HOURS_FMT, 9: HOURS_FMT})
    for i, (task, hours) in enumerate(QA_FIXED, start=2):
        r += 1
        ws.append([f"QA-{i:02d}", task, "Chung", "", "", "", "", hours, f"=H{r}/H_PER_MD"])
        style_row(ws, r, 1, 9, fmt={8: HOURS_FMT, 9: HOURS_FMT})
        ws.cell(row=r, column=8).fill = INPUT_FILL
    total = r + 1
    _total_rows(ws, total, "TỔNG QA", 8, 9, f"=H{sub}+SUM(H{sub + 1}:H{r})", 9)
    widths(ws, {"A": 7, "B": 52, "C": 13, "D": 14, "E": 8, "F": 11, "G": 11, "H": 11, "I": 10})
    ws.freeze_panes = "C5"
    return {"total": f"'QA'!$H${total}", "prio": f"'QA'!$C${first}:$C${r}", "hours": f"'QA'!$H${first}:$H${r}"}


def write_design_sheet(wb):
    ws = wb.create_sheet("Design")
    title(ws, "Estimate Design – UI/UX theo màn hình", "Giờ / màn hình theo độ phức tạp (Appendix). Gồm wireframe + UI.")
    header(ws, 4, ["STT", "Màn hình", "Nền tảng", "Chức năng liên quan", "Độ phức tạp", "Giờ", "MD"])
    r = first = 5
    for i, (screen, platform, funcs, cx) in enumerate(SCREENS, start=1):
        ws.append([i, screen, platform, funcs, cx, f"=VLOOKUP(E{r},SCREEN_TABLE,2,FALSE)", f"=F{r}/H_PER_MD"])
        style_row(ws, r, 1, 7, fmt={6: HOURS_FMT, 7: HOURS_FMT})
        ws.cell(row=r, column=5).fill = INPUT_FILL
        r += 1
    dv = DataValidation(type="list", formula1='"' + ",".join(s[0] for s in SCREEN_TABLE) + '"')
    ws.add_data_validation(dv)
    dv.add(f"E{first}:E{r - 1}")
    sub = r
    ws.cell(row=sub, column=2, value=f'=COUNTA(B{first}:B{sub - 1})&" màn hình"')
    ws[f"F{sub}"], ws[f"G{sub}"] = f"=SUM(F{first}:F{sub - 1})", f"=F{sub}/H_PER_MD"
    style_row(ws, sub, 1, 7, fill_=SUB_FILL, bold=True, fmt={6: HOURS_FMT, 7: HOURS_FMT})
    r = sub + 1
    ws.append(["", "Chỉnh sửa theo feedback khách", "", "", "", f"=F{sub}*DES_REVISION", f"=F{r}/H_PER_MD"])
    style_row(ws, r, 1, 7, fmt={6: HOURS_FMT, 7: HOURS_FMT})
    for task, hours in DESIGN_FIXED:
        r += 1
        ws.append(["", task, "", "", "", hours, f"=F{r}/H_PER_MD"])
        style_row(ws, r, 1, 7, fmt={6: HOURS_FMT, 7: HOURS_FMT})
        ws.cell(row=r, column=6).fill = INPUT_FILL
    total = r + 1
    _total_rows(ws, total, "TỔNG DESIGN", 6, 7, f"=SUM(F{sub}:F{r})", 7)
    widths(ws, {"A": 6, "B": 44, "C": 10, "D": 20, "E": 14, "F": 10, "G": 10})
    ws.freeze_panes = "C5"
    return {"total": f"'Design'!$F${total}"}


def write_infra_sheet(wb):
    ws = wb.create_sheet("Infra")
    title(ws, "Estimate Infra – AWS, CI/CD, IoT, giám sát", "Sơ đồ kiến trúc: xem sheet 'Infra Diagram'.")
    header(ws, 4, ["STT", "Hạng mục", "Giờ", "Mức rủi ro", "Buffer (h)", "Tổng (h)", "MD"])
    r = first = 5
    for i, (task, hours, risk) in enumerate(INFRA_TASKS, start=1):
        ws.append([i, task, hours, risk, f"=C{r}*VLOOKUP(D{r},RISK_TABLE,2,FALSE)", f"=C{r}+E{r}", f"=F{r}/H_PER_MD"])
        style_row(ws, r, 1, 7, fmt={c: HOURS_FMT for c in (3, 5, 6, 7)})
        ws.cell(row=r, column=3).fill = ws.cell(row=r, column=4).fill = INPUT_FILL
        r += 1
    total = r
    ws.cell(row=total, column=2, value="TỔNG INFRA")
    for col in "CEFG":
        ws[f"{col}{total}"] = f"=SUM({col}{first}:{col}{total - 1})"
    style_row(ws, total, 1, 7, fill_=TOTAL_FILL, bold=True, fmt={c: HOURS_FMT for c in (3, 5, 6, 7)})
    ws.cell(row=total + 2, column=2, value="Chi phí cloud hằng tháng chưa tính – cần chốt cấu hình (xem Q&A).").font = Font(italic=True)
    widths(ws, {"A": 6, "B": 58, "C": 10, "D": 12, "E": 11, "F": 11, "G": 10})
    return {"total": f"'Infra'!$F${total}"}
