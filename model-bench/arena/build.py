#!/usr/bin/env python3
"""Builds arena/dist: index.html, data.json, d/<id>.html for each round C (outcome-based) dashboard."""
import json, os, shutil
from pathlib import Path
BENCH = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("BENCH_RUNS", "/tmp/claude-0/s/433979866656/scratchpad/bench-runs"))
DIST = BENCH / "arena" / "dist"
shutil.rmtree(DIST, ignore_errors=True); (DIST / "d").mkdir(parents=True)
s1 = json.loads((BENCH / "results/summary.json").read_text())
s6 = json.loads((BENCH / "results/t6/summary.json").read_text())
dashboards = []
for d in sorted(RUNS.glob("t6-dashboard-outcome__*__medium__*")):
    f = d / "work/index.html"
    if not f.exists():
        continue
    _, model, skill, effort, rep = d.name.split("__")
    short = f"c-{model}-{skill}-{rep}"  # "c-" = round C; old round-1 votes use other ids and are ignored
    shutil.copy(f, DIST / "d" / f"{short}.html")
    dashboards.append(dict(id=short, cell=f"{model}+{skill}", model=model, skill=skill, rep=rep))
from importlib.machinery import SourceFileLoader
names = SourceFileLoader("an", str(BENCH / "grader/analyze.py")).load_module().TASK_NAMES
code_tasks = [t for t in names if t != "t1-dashboard"]
cells6 = [{k: c[k] for k in ("setup", "model", "skill", "n", "mean_cost", "clear", "functional", "success_rate",
                             "cost_per_success", "elo", "ci")} for c in s6["cells"]]
data = dict(dashboards=dashboards, brief=(BENCH / "tasks/t6-dashboard-outcome/prompt.md").read_text(),
            summary=dict(
                c=dict(cells=cells6, finding_rate=s6["finding_rate"], judge_verdicts=(s6["judge"] or {}).get("n_verdicts"),
                       note=f"{s6['runs']} dashboards, agent cost ${s6['agent_cost']:.2f}. Success = works on laptop and phone AND clearly shows at least 4 of 6 planted facts."),
                code=dict(rec={t: s1["recommendation"][t] for t in code_tasks if t in s1["recommendation"]},
                          cells=[c for c in s1["cells"] if c["task"] in code_tasks], task_names={t: names[t] for t in code_tasks})))
(DIST / "data.json").write_text(json.dumps(data))
shutil.copy(BENCH / "arena/index.html", DIST / "index.html")
print(len(dashboards), "dashboards")
