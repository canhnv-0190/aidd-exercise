#!/usr/bin/env python3
"""Render 01-backlog/product-backlog.md from product-b-backlog.tsv (the single source of the backlog).

Usage (from repo root): python3 05-tasks-progress/tools/render-backlog-markdown.py
If 01-backlog/github-issue-map.tsv exists, task IDs link to their GitHub issues.
"""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BACKLOG = ROOT / "05-tasks-progress/01-backlog/product-b-backlog.tsv"
ISSUE_MAP = ROOT / "05-tasks-progress/01-backlog/github-issue-map.tsv"
OUT = ROOT / "05-tasks-progress/01-backlog/product-backlog.md"
REPO_URL = "https://github.com/canhnv-0190/aidd-exercise"
DRIVER = "GIO-LAI-2024"
SPRINTS = {"S0": "Sprint 0 (chuẩn bị, tuần 3–5)", "S1": "Sprint 1 (15–26/02/2027)", "S2": "Sprint 2 (01–12/03)",
           "S3": "Sprint 3 (15–26/03)", "S4": "Sprint 4 (29/03–16/04, 3 tuần)"}


def load():
    rows = list(csv.DictReader(BACKLOG.open(encoding="utf-8"), delimiter="\t"))
    issues = {}
    if ISSUE_MAP.exists():
        issues = {r["id"]: r["number"] for r in csv.DictReader(ISSUE_MAP.open(encoding="utf-8"), delimiter="\t")}
    return rows, issues


def link_id(item_id, issues):
    num = issues.get(item_id)
    return f"[{item_id}]({REPO_URL}/issues/{num})" if num else item_id


def spec_link(path):
    # backlog md sits in 05-tasks-progress/01-backlog → repo root is ../../
    return f"[{Path(path).stem}](../../{path})" if path else ""


def main():
    rows, issues = load()
    epics = [r for r in rows if r["type"] == "epic"]
    tasks = [r for r in rows if r["type"] == "task"]
    subs = defaultdict(list)
    for r in rows:
        if r["type"] == "subtask":
            subs[r["parent"]].append(r)
    by_epic = defaultdict(list)
    for t in tasks:
        by_epic[t["parent"]].append(t)

    sp = lambda ts: sum(int(t["sp"]) for t in ts)
    hrs = lambda ts: sum(float(t["hours"]) for t in ts)
    driver = [t for t in tasks if t["constraint"] == DRIVER]

    lines = [
        "# Product backlog — Product B (kho lạnh)",
        "",
        "> Sinh tự động từ [`product-b-backlog.tsv`](./product-b-backlog.tsv) bằng `tools/render-backlog-markdown.py`. Sửa TSV rồi chạy lại, không sửa tay file này.",
        "> Nguồn: bộ thiết kế LAB-4 [`04-design/specs/`](../../04-design/specs/). Mỗi task dẫn link tới tài liệu thiết kế làm căn cứ.",
        "",
        "## 1. Tổng quan",
        "",
        f"- **{len(epics)} epic · {len(tasks)} task · {sum(len(v) for v in subs.values())} subtask · {sp(tasks)} SP · {hrs(tasks):.0f} giờ.**",
        "- Quy tắc tách: task ≤ 8 SP và ≤ 24 giờ; giờ của task = tổng giờ subtask; SP theo Fibonacci (1, 2, 3, 5, 8), phản ánh độ phức tạp và độ chưa chắc chắn, không quy đổi cứng từ giờ.",
        f"- Task chịu ràng buộc giờ lái 2024 gắn nhãn `{DRIVER}` và gom riêng vào **EP-09**: {len(driver)} task · {sp(driver)} SP · {hrs(driver):.0f} giờ "
        f"({hrs(driver) / hrs(tasks):.0%} tổng giờ).",
        "",
        "| Epic | Tên | Task | SP | Giờ | Sprint |",
        "|---|---|---|---|---|---|",
    ]
    for e in epics:
        ts = by_epic[e["id"]]
        sprints = ", ".join(sorted({t["sprint"] for t in ts}))
        mark = " ⚠ giờ lái 2024" if e["constraint"] == DRIVER else ""
        lines.append(f"| {link_id(e['id'], issues)} | {e['title']}{mark} | {len(ts)} | {sp(ts)} | {hrs(ts):.0f} | {sprints} |")
    lines += ["| | **Tổng** | " + f"**{len(tasks)}** | **{sp(tasks)}** | **{hrs(tasks):.0f}** | |", ""]

    lines += ["## 2. Theo sprint", "", "| Sprint | Task | SP | Giờ | Trong đó giờ lái 2024 |", "|---|---|---|---|---|"]
    for key, name in SPRINTS.items():
        ts = [t for t in tasks if t["sprint"] == key]
        d = [t for t in ts if t["constraint"] == DRIVER]
        lines.append(f"| {name} | {len(ts)} | {sp(ts)} | {hrs(ts):.0f} | {hrs(d):.0f} h ({len(d)} task) |")
    lines.append("")

    lines += ["## 3. Chi tiết theo epic", ""]
    for e in epics:
        ts = by_epic[e["id"]]
        lines += [f"### {e['id']} — {e['title']}", "", f"Căn cứ: {spec_link(e['spec'])} · {len(ts)} task · {sp(ts)} SP · {hrs(ts):.0f} giờ", "",
                  "| Task | Tên | Phụ trách | SP | Giờ | Sprint | Phụ thuộc | Subtask (giờ) | Hoàn thành khi | Thiết kế |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        for t in ts:
            sub = "<br>".join(f"{s['title']} ({float(s['hours']):g}h)" for s in subs[t["id"]])
            flag = " ⚠" if t["constraint"] == DRIVER else ""
            lines.append(f"| {link_id(t['id'], issues)}{flag} | {t['title']} | {t['owner']} | {t['sp']} | {float(t['hours']):g} | {t['sprint']} "
                         f"| {t['depends']} | {sub} | {t['done_when']} | {spec_link(t['spec'])} |")
        lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(tasks)} tasks, {sp(tasks)} SP, {hrs(tasks):.0f} h")


if __name__ == "__main__":
    main()
