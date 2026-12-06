"""Build the Product B estimate workbook (all sheets, formula-driven from the Appendix).

Run from this folder:  python3 build-product-b-estimate-workbook.py
Edit inputs in estimate_workbook/input_*.py, or edit coefficients directly in the Appendix sheet of the output.
"""
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook

from estimate_workbook.effort_calculator import P, one_time_totals, totals
from estimate_workbook.sheet_dev_estimates import write_dev_sheet
from estimate_workbook.sheet_function_list_appendix import write_appendix, write_function_list, write_function_list_md
from estimate_workbook.sheet_infra_diagram import write_infra_diagram
from estimate_workbook.sheet_qa_design_infra import write_design_sheet, write_infra_sheet, write_qa_sheet
from estimate_workbook.sheet_one_time_options import write_one_time_options
from estimate_workbook.sheet_rfp_coverage import write_rfp_coverage, write_rfp_coverage_md
from estimate_workbook.sheet_risks_assumptions_qa import write_risks_assumptions_qa
from estimate_workbook.sheet_schedule_gantt import write_schedule
from estimate_workbook.sheet_summary_tech import write_summary, write_tech_stack
from estimate_workbook.sheet_skill_check import write_skill_check
from estimate_workbook.sheet_team_resource import write_team_resource


def build(out_path):
    wb = Workbook()
    summary = wb.active
    summary.title = "Summary"
    write_function_list(wb)
    refs = {"BE": write_dev_sheet(wb, "BE"), "FE": write_dev_sheet(wb, "FE"), "QA": write_qa_sheet(wb),
            "Design": write_design_sheet(wb), "Infra": write_infra_sheet(wb)}
    write_infra_diagram(wb)
    write_tech_stack(wb)
    write_schedule(wb)
    one_time = write_one_time_options(wb)
    summary_mm = write_summary(summary, refs, one_time)
    write_team_resource(wb, summary_mm, one_time["ROLE_ROW"][1])
    write_skill_check(wb)
    write_appendix(wb)
    write_rfp_coverage(wb)
    write_risks_assumptions_qa(wb)
    wb.calculation.fullCalcOnLoad = True  # formulas have no cached values; ask Excel to compute on open
    wb.save(out_path)


if __name__ == "__main__":
    out = Path(__file__).parent / f"product-b-estimate-{datetime.now():%y%m%d}.xlsx"
    build(out)
    docs = Path(__file__).parents[1] / "02-function-list"
    write_rfp_coverage_md(docs / "rfp-coverage.md")
    write_function_list_md(docs / "function-list.md")
    print(out)
    for role, hours in totals().items():
        print(f"{role:7} {hours:8.1f} h  {hours / P['H_PER_MD']:6.1f} MD")
    for group, hours in one_time_totals().items():
        print(f"{group:20} {hours:8.1f} h  {hours / P['H_PER_MD']:6.1f} MD")
