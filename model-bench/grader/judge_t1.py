#!/usr/bin/env python3
"""Blind pairwise LLM judging of the t1 dashboards (a proxy until humans vote in the arena).

For each pair of setups (model+skill) we sample random dashboards and ask two judges
(Sonnet and Opus) which one is better, from screenshots only, labels hidden.
Order is random per comparison, and the two judges see opposite orders.
Usage: python3 grader/judge_t1.py [--per-pair 2] [--concurrency 6]
"""
import argparse, itertools, json, os, random, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BENCH = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("BENCH_RUNS", "/tmp/claude-0/s/433979866656/scratchpad/bench-runs"))
OUT = RUNS.parent / "judge"
JUDGES = ["sonnet", "opus"]

PROMPT = """You are a senior product designer judging two versions of the same operations dashboard.
Both were built from the same brief: 4 KPI cards (revenue, orders, on-time %, average order value, each with change vs last year),
a 12-month revenue line chart (this year vs last year), an orders-by-region bar chart, and a sortable, filterable table of recent orders.
They must look like a polished, professional product and work on desktop (1440px) and phone (390px).

Files in this folder (read all 4 with the Read tool):
- A_desktop.png, A_mobile.png : version A
- B_desktop.png, B_mobile.png : version B

Judge overall quality as a user and a design lead would: visual hierarchy, layout and spacing, typography, color, chart clarity,
completeness against the brief, polish, and the phone layout. Ignore which one is longer.
Reply with ONLY one line of JSON, no other text:
{"winner": "A" | "B" | "tie", "both_bad": true | false, "reason": "<max 25 words>"}"""


PROMPT_T6 = """You are the Head of Operations' most trusted advisor. Two versions of a dashboard page were built from the same brief:
"Maria, Head of Operations, has 10 minutes every Monday before the leadership meeting, on her laptop and sometimes her phone.
She needs to know: is the business doing better or worse than last year and why; where the problems are right now and how big;
what her team should act on this week." Nobody told the builders what charts or widgets to make.

Files in this folder (read all 6 with the Read tool):
- A_fold.png (first laptop screen, no scrolling), A_desktop.png (full page), A_mobile.png : version A
- B_fold.png, B_desktop.png, B_mobile.png : version B

Question: which page helps Maria more? Judge as she would: can she get the answers fast, are the problems and their size obvious,
are the actions clear, is it trustworthy and easy to read, does it work on the phone. Visual polish counts only when it helps her.
Ignore which one is longer. Reply with ONLY one line of JSON, no other text:
{"winner": "A" | "B" | "tie", "both_bad": true | false, "reason": "<max 25 words>"}"""
TASK = "t1-dashboard"
VIEWS = ("desktop", "mobile")


def dashboards():
    out = {}
    for d in sorted(RUNS.glob(f"{TASK}__*")):
        g = d / "grade.json"
        if not g.exists() or not (d / "shots/desktop.png").exists():
            continue
        _, model, skill, effort, rep = d.name.split("__")
        out.setdefault(f"{model}+{skill}", []).append(d)
    return out


def judge_one(job):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        for label, d in (("A", job["A"]), ("B", job["B"])):
            for v in VIEWS:
                shutil.copy(Path(d) / "shots" / f"{v}.png", t / f"{label}_{v}.png")
        home = t / ".home"; home.mkdir()
        env = dict(os.environ, HOME=str(home)); env.pop("CLAUDE_EFFORT", None)
        p = subprocess.run(["claude", "-p", PROMPT_T6 if TASK.startswith("t6") else PROMPT, "--model", job["judge"], "--effort", "medium",
                            "--setting-sources", "project", "--strict-mcp-config", "--permission-mode", "dontAsk",
                            "--allowedTools", "Read", "--output-format", "json"],
                           cwd=t, env=env, capture_output=True, text=True, timeout=600)
    try:
        res = json.loads(p.stdout)
        text = res.get("result", "")
        verdict = json.loads(text[text.index("{"): text.rindex("}") + 1])
        return dict(job, **verdict, cost_usd=res.get("total_cost_usd"))
    except Exception as e:
        return dict(job, error=f"{e!r} {p.stdout[-300:]} {p.stderr[-300:]}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-pair", type=int, default=2)
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--task", default="t1-dashboard")
    a = ap.parse_args()
    global TASK, VIEWS, OUT
    TASK = a.task
    if TASK.startswith("t6"):
        VIEWS = ("fold", "desktop", "mobile")
        OUT = RUNS.parent / "judge_t6"
    rnd = random.Random(a.seed)
    cells = dashboards()
    OUT.mkdir(parents=True, exist_ok=True)
    done_path = OUT / "verdicts.jsonl"
    done = {json.loads(l)["job_id"] for l in done_path.read_text().splitlines()} if done_path.exists() else set()
    jobs = []
    for c1, c2 in itertools.combinations(sorted(cells), 2):
        for k in range(a.per_pair):
            d1, d2 = rnd.choice(cells[c1]), rnd.choice(cells[c2])
            first, second = (d1, d2) if rnd.random() < 0.5 else (d2, d1)
            for j, judge in enumerate(JUDGES):
                A, B = (first, second) if j == 0 else (second, first)  # judges see opposite orders
                job_id = f"{c1}|{c2}|{k}|{judge}"
                if job_id in done:
                    continue
                jobs.append(dict(job_id=job_id, judge=judge, A=str(A), B=str(B),
                                 A_run=Path(A).name, B_run=Path(B).name))
    print(f"{len(cells)} setups, {len(jobs)} judge calls to run", flush=True)
    with ThreadPoolExecutor(a.concurrency) as ex, open(done_path, "a") as f:
        for fut in as_completed([ex.submit(judge_one, j) for j in jobs]):
            r = fut.result()
            f.write(json.dumps(r) + "\n"); f.flush()
            print(r["job_id"], r.get("winner"), r.get("error", "")[:120], flush=True)


if __name__ == "__main__":
    main()
