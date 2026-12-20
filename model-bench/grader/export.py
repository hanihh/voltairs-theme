#!/usr/bin/env python3
"""Copies run outputs worth keeping into results/: dashboards (html + jpg screenshots), reviews, logs of meta."""
import json, os, shutil
from pathlib import Path
from PIL import Image
BENCH = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("BENCH_RUNS", "/tmp/claude-0/s/433979866656/scratchpad/bench-runs"))
OUT = BENCH / "results"
dash = OUT / "dashboards"; shutil.rmtree(dash, ignore_errors=True); dash.mkdir(parents=True)
meta_out = OUT / "runs"; shutil.rmtree(meta_out, ignore_errors=True); meta_out.mkdir()
for d in sorted(RUNS.iterdir()):
    if not (d / "meta.json").exists():
        continue
    rec = {"meta": json.loads((d / "meta.json").read_text())}
    if (d / "grade.json").exists():
        rec["grade"] = json.loads((d / "grade.json").read_text())
    (meta_out / f"{d.name}.json").write_text(json.dumps(rec, indent=1))
    if d.name.startswith("t1-dashboard") and (d / "work/index.html").exists():
        short = "-".join(d.name.split("__")[1:3] + [d.name.split("__")[4]])
        shutil.copy(d / "work/index.html", dash / f"{short}.html")
        for v in ("desktop", "mobile"):
            p = d / "shots" / f"{v}.png"
            if p.exists():
                im = Image.open(p).convert("RGB")
                if im.width > 1000:
                    im = im.resize((im.width // 2, im.height // 2))
                im.save(dash / f"{short}-{v}.jpg", quality=72)
    if d.name.startswith("t4-review") and (d / "work/review.json").exists():
        (OUT / "reviews").mkdir(exist_ok=True)
        shutil.copy(d / "work/review.json", OUT / "reviews" / f"{d.name}.json")
# Round C (outcome-based dashboard)
c = OUT / "t6"; cd = c / "dashboards"; shutil.rmtree(cd, ignore_errors=True); cd.mkdir(parents=True)
for d in sorted(RUNS.glob("t6-dashboard-outcome__*")):
    if not (d / "meta.json").exists():
        continue
    short = "-".join(d.name.split("__")[1:3] + [d.name.split("__")[4]])
    rec = {k: json.loads((d / f"{k}.json").read_text()) for k in ("meta", "grade", "insight") if (d / f"{k}.json").exists()}
    (c / "runs").mkdir(exist_ok=True); (c / "runs" / f"{short}.json").write_text(json.dumps(rec, indent=1))
    if (d / "work/index.html").exists():
        shutil.copy(d / "work/index.html", cd / f"{short}.html")
    for v in ("fold", "mobile"):
        p = d / "shots" / f"{v}.png"
        if p.exists():
            im = Image.open(p).convert("RGB")
            if im.width > 1000:
                im = im.resize((im.width // 2, im.height // 2))
            if im.height > 3000:
                im = im.crop((0, 0, im.width, 3000))
            im.save(cd / f"{short}-{v}.jpg", quality=72)
j = RUNS.parent / "judge_t6" / "verdicts.jsonl"
if j.exists():
    shutil.copy(j, c / "judge_verdicts.jsonl")
print("exported")
