#!/usr/bin/env python3
"""Builds arena/dist: index.html, data.json (dashboards + benchmark summary), d/<run>.html for each t1 dashboard."""
import json, os, shutil
from pathlib import Path
BENCH = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("BENCH_RUNS", "/tmp/claude-0/s/433979866656/scratchpad/bench-runs"))
DIST = BENCH / "arena" / "dist"
shutil.rmtree(DIST, ignore_errors=True); (DIST / "d").mkdir(parents=True)
summary = json.loads((BENCH / "results/summary.json").read_text())
dashboards = []
for d in sorted(RUNS.glob("t1-dashboard__*__medium__*")):
    f = d / "work/index.html"
    if not f.exists():
        continue
    _, model, skill, effort, rep = d.name.split("__")
    short = f"{model}-{skill}-{rep}"
    shutil.copy(f, DIST / "d" / f"{short}.html")
    dashboards.append(dict(id=short, cell=f"{model}+{skill}", model=model, skill=skill, rep=rep))
from importlib.machinery import SourceFileLoader
names = SourceFileLoader("an", str(BENCH / "grader/analyze.py")).load_module().TASK_NAMES
total = sum(r["cost"] for r in summary["runs"])
data = dict(dashboards=dashboards, summary=dict(cells=summary["cells"], judge=summary["judge"],
            recommendation=summary["recommendation"], task_names=names,
            note=f"{len(summary['runs'])} graded runs, total agent cost ${total:.2f} at list price. Success = all hidden tests pass (code tasks), at least 5 of 6 planted bugs found with no false alarm on decoys (review), all 16 functional checks pass (dashboard)."))
(DIST / "data.json").write_text(json.dumps(data))
shutil.copy(BENCH / "arena/index.html", DIST / "index.html")
print(len(dashboards), "dashboards")
