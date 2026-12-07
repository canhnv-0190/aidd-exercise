#!/usr/bin/env python3
"""Compute a sprint burndown (remaining hours per working day) and draw it as a dependency-free SVG.

Inputs : 01-backlog/product-b-backlog.tsv (hours, SP) + 03-sprints/<sprint>/<sprint>-simulation.tsv
         (per task: start/finish working day, remaining hours at sprint end, end status, day it was added).
Output : 03-sprints/<sprint>/<sprint>-burndown.svg, and the daily numbers on stdout for the report.
Usage  : python3 05-tasks-progress/tools/render-sprint-burndown.py sprint-01
Each task burns linearly from its start day to its finish day; a task added mid-sprint counts from that day.
"""
import csv
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPRINT_START = {"sprint-01": date(2027, 2, 15)}
DAYS = 10
W, H, PAD_L, PAD_R, PAD_T, PAD_B = 760, 380, 60, 170, 40, 60


def working_days(start):
    days, d = [], start
    while len(days) < DAYS:
        if d.weekday() < 5:
            days.append(d)
        d += timedelta(days=1)
    return days


def remaining_at(task, hours, day):
    if task["added_day"] and day < int(task["added_day"]):
        return 0.0
    s, f, r = int(task["start_day"]), int(task["finish_day"]), float(task["remaining_end"])
    if day < s:
        return hours
    if day >= f:
        return r
    return hours - (hours - r) * (day - s + 1) / (f - s + 1)


def main(sprint):
    folder = ROOT / "05-tasks-progress/03-sprints" / sprint
    backlog = {r["id"]: r for r in csv.DictReader((ROOT / "05-tasks-progress/01-backlog/product-b-backlog.tsv").open(encoding="utf-8"), delimiter="\t")}
    sim = list(csv.DictReader((folder / f"{sprint}-simulation.tsv").open(encoding="utf-8"), delimiter="\t"))
    hours = {t["task"]: float(backlog[t["task"]]["hours"]) for t in sim}
    planned = sum(h for t in sim for h in [hours[t["task"]]] if not t["added_day"])
    actual = [round(sum(remaining_at(t, hours[t["task"]], d) for t in sim), 1) for d in range(DAYS + 1)]
    ideal = [round(planned * (1 - d / DAYS), 1) for d in range(DAYS + 1)]
    dates = working_days(SPRINT_START[sprint])

    ymax = max(max(actual), planned) * 1.1
    x = lambda d: PAD_L + d * (W - PAD_L - PAD_R) / DAYS
    y = lambda v: PAD_T + (1 - v / ymax) * (H - PAD_T - PAD_B)
    pts = lambda series: " ".join(f"{x(d):.1f},{y(v):.1f}" for d, v in enumerate(series))
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="sans-serif" font-size="12">',
           f'<rect width="{W}" height="{H}" fill="#fff"/>',
           f'<text x="{PAD_L}" y="22" font-size="15" font-weight="bold">Burndown {sprint} — giờ còn lại (giả lập)</text>']
    for v in range(0, int(ymax) + 1, 50):
        svg.append(f'<line x1="{PAD_L}" y1="{y(v):.1f}" x2="{W - PAD_R}" y2="{y(v):.1f}" stroke="#e5e5e5"/>'
                   f'<text x="{PAD_L - 8}" y="{y(v) + 4:.1f}" text-anchor="end" fill="#555">{v}</text>')
    for d in range(DAYS + 1):
        label = "Bắt đầu" if d == 0 else f"D{d} {dates[d - 1]:%d/%m}"
        svg.append(f'<text x="{x(d):.1f}" y="{H - PAD_B + 18}" text-anchor="middle" fill="#555" font-size="10">{label}</text>')
    svg.append(f'<polyline points="{pts(ideal)}" fill="none" stroke="#999" stroke-width="2" stroke-dasharray="6 4"/>')
    svg.append(f'<polyline points="{pts(actual)}" fill="none" stroke="#1f6feb" stroke-width="3"/>')
    for d, v in enumerate(actual):
        svg.append(f'<circle cx="{x(d):.1f}" cy="{y(v):.1f}" r="3.5" fill="#1f6feb"/>')
    for t in sim:
        if t["added_day"]:
            d = int(t["added_day"])
            svg.append(f'<line x1="{x(d):.1f}" y1="{PAD_T}" x2="{x(d):.1f}" y2="{H - PAD_B}" stroke="#d29922" stroke-dasharray="3 3"/>'
                       f'<text x="{x(d) + 4:.1f}" y="{PAD_T + 12}" fill="#9a6700" font-size="11">+{hours[t["task"]]:g}h {t["task"]}</text>')
    lx = W - PAD_R + 16
    svg += [f'<line x1="{lx}" y1="60" x2="{lx + 26}" y2="60" stroke="#999" stroke-width="2" stroke-dasharray="6 4"/><text x="{lx + 32}" y="64">Lý tưởng</text>',
            f'<line x1="{lx}" y1="84" x2="{lx + 26}" y2="84" stroke="#1f6feb" stroke-width="3"/><text x="{lx + 32}" y="88">Thực tế</text>',
            f'<text x="{lx}" y="120">Kế hoạch: {planned:g}h</text>', f'<text x="{lx}" y="138">Còn cuối sprint: {actual[-1]:g}h</text>',
            f'<text x="{lx}" y="156" fill="#555" font-size="10">Trục X: ngày làm việc</text>', "</svg>"]
    (folder / f"{sprint}-burndown.svg").write_text("\n".join(svg), encoding="utf-8")

    print("day\tdate\tideal\tactual")
    for d in range(DAYS + 1):
        print(f"D{d}\t{'' if d == 0 else dates[d - 1]}\t{ideal[d]}\t{actual[d]}")
    sp_total = sum(int(backlog[t["task"]]["sp"]) for t in sim)
    sp_done = sum(int(backlog[t["task"]]["sp"]) for t in sim if t["status_end"] == "Done")
    print(f"planned_h={planned:g} added_h={sum(hours[t['task']] for t in sim if t['added_day']):g} remaining_h={actual[-1]:g} sp_done={sp_done}/{sp_total}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sprint-01")
