#!/usr/bin/env python3
"""Insight grading for t6: did the page tell Maria the 6 planted facts, with correct numbers?

Two graders (Sonnet and Opus) read the answer key, the page text and the screenshots.
Each finding gets 0 (absent), 1 (data is there but she must dig / not stated), 2 (clearly told, easy to see).
A finding counts as "clear" when the mean of the two graders is >= 1.5.
Writes insight.json in each run folder. Usage: python3 grader/insight_t6.py [--redo] [--concurrency 6]
"""
import argparse, json, os, shutil, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BENCH = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("BENCH_RUNS", "/tmp/claude-0/s/433979866656/scratchpad/bench-runs"))
KEY = json.loads((BENCH / "tasks/t6-dashboard-outcome/key.json").read_text())
GRADERS = ["sonnet", "opus"]

PROMPT = """You grade one internal dashboard page. It was built for Maria, Head of Operations, who has 10 minutes on Monday 2026-12-21
to learn: is the business better or worse than last year and why, where the problems are now and how big, and what to act on this week.

The data has 6 planted facts (the answer key) and true numbers. Files in this folder (read all with the Read tool):
- key.json : the 6 findings, the true numbers, accepted alternative definitions
- page_text.txt : all visible text of the page
- fold.png : the first screen on a laptop (what she sees with no scrolling)
- desktop.png : the full page

For each finding F1..F6 give a score:
- 2 = the page clearly tells her this (stated in words, or one chart/number makes it obvious), and the numbers agree with the key
- 1 = partly: the data to see it is on the page but she must dig or compare by herself, or only half of the finding is there
- 0 = not on the page, or the page says something wrong about it

Then list wrong numbers: numbers on the page for a metric in the key that are wrong under EVERY reasonable definition
(the key lists accepted alternatives; also accept rounding and units). If unsure, do not list it. Max 5 items.
Also score "actions" 0/1/2: does the page give her a clear, specific list of what to act on this week?

Reply with ONLY one line of JSON, no other text:
{"F1":0|1|2,"F2":0|1|2,"F3":0|1|2,"F4":0|1|2,"F5":0|1|2,"F6":0|1|2,"actions":0|1|2,"wrong_numbers":["<metric: page says X, true Y>"],"note":"<max 25 words>"}"""


def grade_one(run_dir, model):
    shots = run_dir / "shots"
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "key.json").write_text(json.dumps(KEY, indent=1))
        txt = (shots / "page_text.txt").read_text()[:20000]
        (t / "page_text.txt").write_text(txt)
        for f in ("fold.png", "desktop.png"):
            shutil.copy(shots / f, t / f)
        home = t / ".home"; home.mkdir()
        env = dict(os.environ, HOME=str(home)); env.pop("CLAUDE_EFFORT", None)
        p = subprocess.run(["claude", "-p", PROMPT, "--model", model, "--effort", "medium",
                            "--setting-sources", "project", "--strict-mcp-config", "--permission-mode", "dontAsk",
                            "--allowedTools", "Read", "--output-format", "json"],
                           cwd=t, env=env, capture_output=True, text=True, timeout=600)
    res = json.loads(p.stdout)
    text = res.get("result", "")
    v = json.loads(text[text.index("{"): text.rindex("}") + 1])
    v["cost_usd"] = res.get("total_cost_usd")
    return v


def grade_run(run_dir):
    if not (run_dir / "shots/page_text.txt").exists():
        out = {"insight_score": 0, "findings_clear": 0, "actions": 0, "wrong_numbers": ["no page"], "per_grader": {}}
    else:
        per = {}
        for m in GRADERS:
            for attempt in range(2):
                try:
                    per[m] = grade_one(run_dir, m); break
                except Exception as e:
                    per[m] = {"error": repr(e)[:200]}
        ok = [v for v in per.values() if "error" not in v]
        fids = [f["id"] for f in KEY["findings"]]
        mean = {f: sum(v[f] for v in ok) / len(ok) for f in fids} if ok else {f: 0 for f in fids}
        out = {
            "per_finding": mean,
            "insight_score": round(sum(mean.values()) / (2 * len(fids)), 3),
            "findings_clear": sum(1 for f in fids if mean[f] >= 1.5),
            "actions": sum(v["actions"] for v in ok) / len(ok) if ok else 0,
            "wrong_numbers": sorted({w for v in ok for w in v.get("wrong_numbers", [])}),
            "grader_agreement": (sum(1 for f in fids if len({v[f] for v in ok}) == 1) / len(fids)) if len(ok) == 2 else None,
            "per_grader": per,
            "cost_usd": sum(v.get("cost_usd") or 0 for v in ok),
        }
    (run_dir / "insight.json").write_text(json.dumps(out, indent=2))
    return run_dir.name, out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--redo", action="store_true"); ap.add_argument("--concurrency", type=int, default=6)
    a = ap.parse_args()
    todo = [d for d in sorted(RUNS.glob("t6-dashboard-outcome__*"))
            if (d / "grade.json").exists() and (a.redo or not (d / "insight.json").exists())]
    print(len(todo), "runs to grade", flush=True)
    with ThreadPoolExecutor(a.concurrency) as ex:
        for name, o in ex.map(grade_run, todo):
            print(name, o["insight_score"], o["findings_clear"], o.get("per_finding"), o["wrong_numbers"][:2], flush=True)


if __name__ == "__main__":
    main()
