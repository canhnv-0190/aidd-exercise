#!/usr/bin/env python3
"""Create GitHub labels, sprint milestones and one issue per epic / task from product-b-backlog.tsv.

Tasks become sub-issues of their epic; subtasks are a checklist in the task body (ticked from the sprint simulation);
tasks Done in the simulation (and every Sprint 0 task) are closed. Re-runnable: items already in
01-backlog/github-issue-map.tsv are not created again, only their body / state / assignee are refreshed.
Usage (repo root, gh logged in with repo scope): python3 05-tasks-progress/tools/create-github-issues-from-backlog.py
"""
import csv
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "05-tasks-progress"
REPO = "canhnv-0190/aidd-exercise"
ASSIGNEE = "canhnv-0190"
BLOB = f"https://github.com/{REPO}/blob/main/"
DRIVER = "GIO-LAI-2024"
MILESTONES = {"S0": ("Sprint 0 — Chuẩn bị", "2027-02-05"), "S1": ("Sprint 1 — Nền tảng, nhập hàng", "2027-02-26"),
              "S2": ("Sprint 2 — Tồn kho, phân bổ", "2027-03-12"), "S3": ("Sprint 3 — Kiểm xuất, nhiệt độ, validator", "2027-03-26"),
              "S4": ("Sprint 4 — Lập tuyến, giờ lái 2024", "2027-04-16")}
LABELS = {"epic": "5319e7", "task": "0e8a16", "bug": "d73a4a", DRIVER: "b60205", "role:BE": "c5def5", "role:FE": "bfd4f2",
          "role:QA": "fef2c0", "role:Infra": "d4c5f9", "role:BrSE": "f9d0c4"}
ROLE = {"TL": "BE", "BE1": "BE", "BE2": "BE", "DATA": "BE", "FE1": "FE", "FE2": "FE", "QA1": "QA", "QA2": "QA", "INFRA": "Infra", "BRSE": "BrSE"}
MAP_FILE = BASE / "01-backlog/github-issue-map.tsv"


def gh(*args, data=None):
    out = subprocess.run(["gh", *args], input=data, capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError(f"gh {' '.join(args)}: {out.stderr.strip()}")
    return out.stdout


def read_tsv(path):
    return list(csv.DictReader(path.open(encoding="utf-8"), delimiter="\t"))


def ensure_labels_and_milestones():
    for name, color in LABELS.items():
        gh("label", "create", name, "--repo", REPO, "--color", color, "--force")
    existing = {m["title"]: m["number"] for m in json.loads(gh("api", f"repos/{REPO}/milestones?state=all&per_page=100"))}
    numbers = {}
    for key, (title, due) in MILESTONES.items():
        if title not in existing:
            existing[title] = json.loads(gh("api", f"repos/{REPO}/milestones", "-f", f"title={title}", "-f", f"due_on={due}T09:00:00Z"))["number"]
        numbers[key] = title
    return numbers


def checklist(task, subs, sim):
    done_h = float(task["hours"]) if task["sprint"] == "S0" else 0.0
    if task["id"] in sim:
        s = sim[task["id"]]
        done_h = float(task["hours"]) - float(s["remaining_end"])
    lines, acc = [], 0.0
    for s in subs:
        acc += float(s["hours"])
        lines.append(f"- [{'x' if acc <= done_h + 1e-9 else ' '}] {s['title']} ({float(s['hours']):g}h)")
    return lines


def ref(item_id, mapping):
    return f"#{mapping[item_id]['number']} ({item_id})" if item_id in mapping else item_id


def body_for(row, rows, mapping, sim):
    if row["type"] == "epic":
        tasks = [r for r in rows if r["parent"] == row["id"] and r["type"] == "task"]
        sp, hrs = sum(int(t["sp"]) for t in tasks), sum(float(t["hours"]) for t in tasks)
        lines = [f"**Epic {row['id']}** · {len(tasks)} task · **{sp} SP · {hrs:g} giờ**",
                 f"**Thiết kế:** [{Path(row['spec']).name}]({BLOB}{row['spec']})"]
        if row["constraint"] == DRIVER:
            lines.append("**Ràng buộc:** ⚠ Giới hạn giờ lái xe tải 2024 (改善基準告示) — tách riêng khỏi EP-08 để thấy rõ effort và rủi ro.")
        lines += ["", "### Task", *[f"- {ref(t['id'], mapping)} {t['title']} — {t['sp']} SP / {float(t['hours']):g}h ({t['sprint']})" for t in tasks]]
    else:
        subs = [r for r in rows if r["parent"] == row["id"]]
        deps = ", ".join(ref(d.strip(), mapping) for d in row["depends"].split(",") if d.strip()) or "—"
        lines = [f"**Epic:** {ref(row['parent'], mapping)}",
                 f"**Story point:** {row['sp']} · **Ước lượng:** {float(row['hours']):g} giờ · **Sprint:** {row['sprint']} · **Ưu tiên:** {row['priority']} · **Phụ trách (giả lập):** {row['owner']}",
                 f"**Phụ thuộc:** {deps}", f"**Thiết kế:** [{Path(row['spec']).name}]({BLOB}{row['spec']})"]
        if row["constraint"] == DRIVER:
            lines.append("**Ràng buộc:** ⚠ Giới hạn giờ lái xe tải 2024 (改善基準告示)")
        if row["id"] in sim and sim[row["id"]]["note"]:
            lines.append(f"**Ghi chú sprint:** {sim[row['id']]['note']}")
        lines += ["", "### Subtask", *checklist(row, subs, sim), "", "### Hoàn thành khi", row["done_when"]]
    lines += ["", "---", f"Nguồn: [`product-b-backlog.tsv`]({BLOB}05-tasks-progress/01-backlog/product-b-backlog.tsv) (LAB-5, dữ liệu sprint là giả lập)"]
    return "\n".join(lines)


def labels_for(row):
    if row["type"] == "epic":
        return ["epic"] + ([DRIVER] if row["constraint"] == DRIVER else [])
    out = ["bug" if row["title"].startswith("[Bug]") else "task", f"role:{ROLE[row['owner']]}"]
    return out + ([DRIVER] if row["constraint"] == DRIVER else [])


def save_map(mapping):
    with MAP_FILE.open("w", encoding="utf-8") as f:
        f.write("id\tnumber\tnode_id\n")
        for k, v in mapping.items():
            f.write(f"{k}\t{v['number']}\t{v['node_id']}\n")


def main():
    rows = [r for r in read_tsv(BASE / "01-backlog/product-b-backlog.tsv") if r["type"] in ("epic", "task")]
    all_rows = read_tsv(BASE / "01-backlog/product-b-backlog.tsv")
    sim = {r["task"]: r for r in read_tsv(BASE / "03-sprints/sprint-01/sprint-01-simulation.tsv")}
    mapping = {r["id"]: r for r in read_tsv(MAP_FILE)} if MAP_FILE.exists() else {}
    milestones = ensure_labels_and_milestones()

    for row in rows:  # pass 1: create missing issues
        if row["id"] in mapping:
            continue
        args = ["issue", "create", "--repo", REPO, "--title", f"{row['id']} {row['title']}", "--body", "(đang tạo)"]
        for lb in labels_for(row):
            args += ["--label", lb]
        if row["type"] == "task":
            args += ["--milestone", milestones[row["sprint"]]]
        url = gh(*args).strip()
        number = url.rsplit("/", 1)[1]
        node = json.loads(gh("api", f"repos/{REPO}/issues/{number}"))["node_id"]
        mapping[row["id"]] = {"number": number, "node_id": node}
        save_map(mapping)
        print("created", row["id"], url)

    existing_subs = {}
    for row in rows:  # pass 2: final body, sub-issue link, state, assignee
        num = mapping[row["id"]]["number"]
        gh("issue", "edit", num, "--repo", REPO, "--body-file", "-", data=body_for(row, all_rows, mapping, sim))
        if row["type"] == "epic":
            continue
        parent = mapping[row["parent"]]["number"]
        if parent not in existing_subs:
            existing_subs[parent] = {str(i["number"]) for i in json.loads(gh("api", f"repos/{REPO}/issues/{parent}/sub_issues?per_page=100"))}
        if num not in existing_subs[parent]:
            issue_id = json.loads(gh("api", f"repos/{REPO}/issues/{num}"))["id"]
            gh("api", "-X", "POST", f"repos/{REPO}/issues/{parent}/sub_issues", "-F", f"sub_issue_id={issue_id}")
        done = row["sprint"] == "S0" or sim.get(row["id"], {}).get("status_end") == "Done"
        if row["sprint"] in ("S0", "S1"):
            gh("issue", "edit", num, "--repo", REPO, "--add-assignee", ASSIGNEE)
        if done:
            gh("issue", "close", num, "--repo", REPO, "--reason", "completed")
        print("synced", row["id"], f"#{num}", "closed" if done else "open")
    save_map(mapping)


if __name__ == "__main__":
    main()
