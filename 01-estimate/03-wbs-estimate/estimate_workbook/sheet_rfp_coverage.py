"""RFP Coverage sheet and the matching markdown file, both built from input_rfp_coverage.COVERAGE."""
from collections import Counter

from .input_rfp_coverage import COVERAGE
from .sheet_styles import fill, header, style_row, title, widths

BEFORE_COLORS = {"Có": "E2EFDA", "Một phần": "FFF2CC", "Không": "FCE4D6", "Ngược": "F4B084"}
COLUMNS = ["Mã RFP", "Ưu tiên RFP", "Yêu cầu (tóm tắt)", "Bản 04/12", "Đáp ứng bởi (bản 05/12)"]


def write_rfp_coverage(wb):
    ws = wb.create_sheet("RFP Coverage")
    counts = Counter(row[3] for row in COVERAGE)
    title(ws, "Đối chiếu RFP YCL-RFP-2026-01 v2.0 với estimate",
          f"{len(COVERAGE)} dòng. Bản 04/12: " + ", ".join(f"{k} {counts[k]}" for k in BEFORE_COLORS)
          + ". Bản 05/12: mọi dòng đã có chức năng / hạng mục đáp ứng.")
    header(ws, 3, COLUMNS)
    for i, row in enumerate(COVERAGE, start=4):
        ws.append(list(row))
        style_row(ws, i, 1, 5)
        ws.cell(row=i, column=4).fill = fill(BEFORE_COLORS[row[3]])
    widths(ws, {"A": 26, "B": 10, "C": 70, "D": 12, "E": 34})
    ws.freeze_panes = "A4"


def write_rfp_coverage_md(path):
    counts = Counter(row[3] for row in COVERAGE)
    lines = ["# Đối chiếu RFP với estimate — Product B", "",
             "> Nguồn: `../01-requirements-input/product-b-rfp-ja-v2.0-rc4.pdf` (YCL-RFP-2026-01 v2.0). "
             "Bản chính: sheet RFP Coverage trong file Excel; file này sinh từ cùng dữ liệu.",
             f"> Bản 04/12: " + " · ".join(f"**{k}** {counts[k]}" for k in BEFORE_COLORS)
             + f" / {len(COVERAGE)} dòng. Bản 05/12 đã bổ sung đủ.", "",
             "| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    lines += ["| " + " | ".join(row) + " |" for row in COVERAGE]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
