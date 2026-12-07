#!/usr/bin/env python3
"""Create (or reuse) the GitHub Project for the Product B backlog and fill its fields from the backlog + sprint simulation.

Needs: gh token with the `project` scope (gh auth refresh -s project) and 01-backlog/github-issue-map.tsv
(written by create-github-issues-from-backlog.py). Re-runnable: the project is found by title, existing items are reused.
Reads the reviewed SWP from 01-backlog/swp-reviewed.tsv (output of the estimate-swp skill, accepted by a person).
Usage (repo root): python3 05-tasks-progress/tools/sync-github-project-board.py [--only "Field A,Field B"]
"""
import argparse
import csv
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "05-tasks-progress"
OWNER, REPO = "canhnv-0190", "aidd-exercise"
TITLE = "Product B — Kho lạnh (LAB-5 backlog)"
DRIVER = "GIO-LAI-2024"
STATUSES = [("Todo", "GRAY"), ("In Progress", "BLUE"), ("In Review", "PURPLE"), ("Blocked", "RED"), ("Done", "GREEN")]
SPRINT_NAMES = {"S0": "S0 Chuẩn bị", "S1": "S1 15–26/02", "S2": "S2 01–12/03", "S3": "S3 15–26/03", "S4": "S4 29/03–16/04"}
SELECTS = {"Sprint": list(SPRINT_NAMES.values()), "Loại": ["Epic", "Task", "Bug"], "Ưu tiên": ["P1", "P2"],
           "Ràng buộc": ["Giờ lái 2024", "Không"],
           "Thành viên (giả lập)": ["TL", "BE1", "BE2", "DATA", "FE1", "FE2", "QA1", "QA2", "INFRA", "BRSE"],
           "Epic": [f"EP-{i:02d}" for i in range(1, 11)]}
NUMBERS = ["Story Points", "SWP (đã review)", "Ước lượng (h)", "Còn lại (h)"]
ITERATION_FIELD = "Iteration"
ITERATION_TITLES = {"S0": "Sprint 0 — Chuẩn bị", "S1": "Sprint 1", "S2": "Sprint 2", "S3": "Sprint 3", "S4": "Sprint 4"}


def gh(*args):
    out = subprocess.run(["gh", *args], capture_output=True, text=True)
    if out.returncode:
        raise RuntimeError(f"gh {' '.join(args[:4])}: {out.stderr.strip()}")
    return out.stdout


def graphql(query, **variables):
    args = ["api", "graphql", "-f", f"query={query}"]
    for k, v in variables.items():
        args += ["-F" if isinstance(v, int) else "-f", f"{k}={v}"]
    return json.loads(gh(*args))["data"]


def read_tsv(path):
    return list(csv.DictReader(path.open(encoding="utf-8"), delimiter="\t"))


def ensure_project():
    projects = json.loads(gh("project", "list", "--owner", OWNER, "--format", "json", "--limit", "100"))["projects"]
    found = [p for p in projects if p["title"] == TITLE]
    if found:
        return found[0]["number"], found[0]["id"]
    p = json.loads(gh("project", "create", "--owner", OWNER, "--title", TITLE, "--format", "json"))
    gh("project", "link", str(p["number"]), "--owner", OWNER, "--repo", f"{OWNER}/{REPO}")
    return p["number"], p["id"]


def ensure_fields(number, project_id):
    def listing():
        return {f["name"]: f for f in json.loads(gh("project", "field-list", str(number), "--owner", OWNER, "--format", "json", "--limit", "50"))["fields"]}
    fields = listing()
    status = fields["Status"]
    if [o["name"] for o in status.get("options", [])] != [s for s, _ in STATUSES]:
        opts = ", ".join(f'{{name: "{n}", color: {c}, description: ""}}' for n, c in STATUSES)
        graphql(f'mutation($id: ID!) {{ updateProjectV2Field(input: {{fieldId: $id, singleSelectOptions: [{opts}]}}) {{ projectV2Field {{ ... on ProjectV2SingleSelectField {{ id }} }} }} }}', id=status["id"])
    for name, options in SELECTS.items():
        if name not in fields:
            gh("project", "field-create", str(number), "--owner", OWNER, "--name", name, "--data-type", "SINGLE_SELECT",
               "--single-select-options", ",".join(options))
    for name in NUMBERS:
        if name not in fields:
            gh("project", "field-create", str(number), "--owner", OWNER, "--name", name, "--data-type", "NUMBER")
    return listing()


def iteration_ids(project_id):
    """Iteration title -> id; the iteration field itself is created once with createProjectV2Field (see AI-report.md)."""
    data = graphql('query($id: ID!) { node(id: $id) { ... on ProjectV2 { field(name: "Iteration") { ... on ProjectV2IterationField {'
                   ' configuration { iterations { id title } completedIterations { id title } } } } } } }', id=project_id)
    conf = data["node"]["field"]["configuration"]
    return {i["title"]: i["id"] for i in conf["iterations"] + conf["completedIterations"]}


def remaining_hours(row, sim):
    s = sim.get(row["id"], {})
    if row["sprint"] == "S0":
        return "Done", 0.0
    if s:
        return s["status_end"], float(s["remaining_end"])
    return "Todo", float(row["hours"])


def item_values(row, sim, swp, tasks):
    if row["type"] == "epic":
        status = {"EP-01": "Done", "EP-02": "In Progress", "EP-03": "In Progress", "EP-09": "In Progress"}.get(row["id"], "Todo")
        children = [t for t in tasks if t["parent"] == row["id"]]
        return {"Status": status, "Loại": "Epic", "Epic": row["id"], "Ràng buộc": "Giờ lái 2024" if row["constraint"] == DRIVER else "Không",
                "SWP (đã review)": float(swp[row["id"]]), "Ước lượng (h)": sum(float(t["hours"]) for t in children),
                "Còn lại (h)": sum(remaining_hours(t, sim)[1] for t in children)}
    status, remaining = remaining_hours(row, sim)
    return {"Status": status, ITERATION_FIELD: ITERATION_TITLES[row["sprint"]], "SWP (đã review)": float(swp[row["id"]]), "Loại": "Bug" if row["title"].startswith("[Bug]") else "Task", "Epic": row["parent"],
            "Sprint": SPRINT_NAMES[row["sprint"]], "Ưu tiên": row["priority"], "Thành viên (giả lập)": row["owner"],
            "Ràng buộc": "Giờ lái 2024" if row["constraint"] == DRIVER else "Không",
            "Story Points": float(row["sp"]), "Ước lượng (h)": float(row["hours"]), "Còn lại (h)": remaining}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="comma-separated field names to write (default: all)")
    only = set(parser.parse_args().only.split(",")) if parser.parse_args().only else None
    rows = [r for r in read_tsv(BASE / "01-backlog/product-b-backlog.tsv") if r["type"] in ("epic", "task")]
    tasks = [r for r in rows if r["type"] == "task"]
    sim = {r["task"]: r for r in read_tsv(BASE / "03-sprints/sprint-01/sprint-01-simulation.tsv")}
    issues = {r["id"]: r for r in read_tsv(BASE / "01-backlog/github-issue-map.tsv")}
    swp = {r["id"]: r["swp"] for r in read_tsv(BASE / "01-backlog/swp-reviewed.tsv")}
    number, project_id = ensure_project()
    fields = ensure_fields(number, project_id)
    iterations = iteration_ids(project_id)
    items = json.loads(gh("project", "item-list", str(number), "--owner", OWNER, "--format", "json", "--limit", "500"))["items"]
    by_issue = {str(i["content"].get("number")): i["id"] for i in items if i.get("content")}

    for row in rows:
        num = issues[row["id"]]["number"]
        item_id = by_issue.get(num) or json.loads(gh("project", "item-add", str(number), "--owner", OWNER, "--url",
                                                      f"https://github.com/{OWNER}/{REPO}/issues/{num}", "--format", "json"))["id"]
        for name, value in item_values(row, sim, swp, tasks).items():
            if only and name not in only:
                continue
            field = fields[name]
            args = ["project", "item-edit", "--id", item_id, "--project-id", project_id, "--field-id", field["id"]]
            if name == ITERATION_FIELD:
                args += ["--iteration-id", iterations[value]]
            elif isinstance(value, float):
                args += ["--number", f"{value:g}"]
            else:
                option = next(o["id"] for o in field["options"] if o["name"] == value)
                args += ["--single-select-option-id", option]
            gh(*args)
        print("item", row["id"], f"#{num}")
    print(f"project https://github.com/users/{OWNER}/projects/{number}")


if __name__ == "__main__":
    main()
