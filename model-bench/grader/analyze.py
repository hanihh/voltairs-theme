#!/usr/bin/env python3
"""Builds results/summary.json, results/runs.csv and results/report.md from graded runs and judge verdicts."""
import csv, json, math, os, random, statistics as st
from collections import defaultdict
from pathlib import Path

BENCH = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("BENCH_RUNS", "/tmp/claude-0/s/433979866656/scratchpad/bench-runs"))
VERDICTS = RUNS.parent / "judge" / "verdicts.jsonl"
OUT = BENCH / "results"
TASK_NAMES = {"t1-dashboard": "Frontend dashboard (design)", "t2-feature": "Feature in existing code (JS)",
              "t3-bugfix": "Bug fix (Python)", "t4-review": "Code review (planted bugs)",
              "t5-hard-parser": "Hard spec task: EDIFACT parser (Python)"}


def load_runs():
    rows = []
    for d in sorted(RUNS.iterdir()):
        m, g = d / "meta.json", d / "grade.json"
        if not (m.exists() and g.exists()):
            continue
        meta, grade = json.loads(m.read_text()), json.loads(g.read_text())
        if meta["task"].startswith("t6"):  # round C has its own report (analyze_t6.py)
            continue
        rows.append(dict(id=meta["id"], task=meta["task"], model=meta["model"], skill=meta["skill"],
                         effort=meta["effort"], rep=meta["rep"], cost=meta.get("cost_usd") or 0.0,
                         turns=meta.get("num_turns"), wall_s=meta.get("wall_s"), timed_out=meta.get("timed_out"),
                         is_error=meta.get("is_error"), skills_invoked=meta.get("skills_invoked", []),
                         score=grade.get("score", 0), success=bool(grade.get("success")), grade=grade))
    return rows


def bradley_terry(items, comparisons, iters=300):
    """comparisons: list of (winner, loser, weight). Ties are given as two half-weight wins. Returns strength (log scale, mean 0)."""
    p = {i: 1.0 for i in items}
    wins = defaultdict(float); pair_n = defaultdict(float)
    for w, l, wt in comparisons:
        wins[w] += wt; pair_n[frozenset((w, l))] += wt
    for _ in range(iters):
        newp = {}
        for i in items:
            denom = sum(n / (p[i] + p[j]) for pair, n in pair_n.items() if i in pair for j in pair if j != i)
            newp[i] = (wins[i] + 0.5) / (denom + 1.0 / (p[i] + 1.0))  # small prior keeps it finite
        s = math.exp(st.mean(math.log(v) for v in newp.values()))
        p = {i: v / s for i, v in newp.items()}
    return {i: math.log(v) for i, v in p.items()}


def judge_results(cells):
    if not VERDICTS.exists():
        return None
    vs = [json.loads(l) for l in VERDICTS.read_text().splitlines()]
    vs = [v for v in vs if v.get("winner") in ("A", "B", "tie")]
    cell_of = lambda run: "+".join(run.split("__")[1:3])
    comps = []
    for v in vs:
        a, b = cell_of(v["A_run"]), cell_of(v["B_run"])
        if v["winner"] == "A": comps.append((a, b, 1.0))
        elif v["winner"] == "B": comps.append((b, a, 1.0))
        else: comps += [(a, b, 0.5), (b, a, 0.5)]
    items = sorted({c for x in comps for c in x[:2]})
    bt = bradley_terry(items, comps)
    rnd = random.Random(1); boots = defaultdict(list)
    for _ in range(200):
        sample = [rnd.choice(comps) for _ in comps]
        b = bradley_terry(items, sample, iters=120)
        for i in items: boots[i].append(b[i])
    stats = {}
    for i in items:
        games = [v for v in vs if cell_of(v["A_run"]) == i or cell_of(v["B_run"]) == i]
        w = sum(1 for v in games if (v["winner"] == "A" and cell_of(v["A_run"]) == i) or (v["winner"] == "B" and cell_of(v["B_run"]) == i))
        t = sum(1 for v in games if v["winner"] == "tie")
        bad = sum(1 for v in games if v.get("both_bad"))
        sb = sorted(boots[i])
        stats[i] = dict(bt=round(bt[i], 3), ci_low=round(sb[int(0.025 * len(sb))], 3), ci_high=round(sb[int(0.975 * len(sb)) - 1], 3),
                        elo=round(1500 + 400 / math.log(10) * bt[i]), games=len(games),
                        win_rate=round((w + 0.5 * t) / len(games), 3) if games else None,
                        both_bad_rate=round(bad / len(games), 3) if games else None)
    # judge agreement: same comparison, two judges, opposite order
    by_cmp = defaultdict(dict)
    for v in vs:
        key = v["job_id"].rsplit("|", 1)[0]
        winner_run = v["A_run"] if v["winner"] == "A" else v["B_run"] if v["winner"] == "B" else "tie"
        by_cmp[key][v["judge"]] = winner_run
    both = [x for x in by_cmp.values() if len(x) == 2]
    agree = sum(1 for x in both if len(set(x.values())) == 1)
    pos_a = sum(1 for v in vs if v["winner"] == "A") / len(vs)
    bj = defaultdict(lambda: [0.0, 0])
    for v in vs:
        for side in "AB":
            m = v[side + "_run"].split("__")[1]
            bj[(v["judge"], m)][0] += 1 if v["winner"] == side else 0.5 if v["winner"] == "tie" else 0
            bj[(v["judge"], m)][1] += 1
    by_judge = {f"{j} judge on {m}": round(a / n, 3) for (j, m), (a, n) in bj.items()}
    return dict(cells=stats, n_verdicts=len(vs), judge_agreement=round(agree / len(both), 3) if both else None,
                position_A_rate=round(pos_a, 3), by_judge=by_judge, judge_cost=round(sum(v.get("cost_usd") or 0 for v in vs), 2))


def aggregate(rows):
    cells = defaultdict(list)
    for r in rows:
        cells[(r["task"], r["model"], r["skill"], r["effort"])].append(r)
    out = []
    for (task, model, skill, effort), rs in sorted(cells.items()):
        sr = sum(r["success"] for r in rs) / len(rs)
        mc = st.mean(r["cost"] for r in rs)
        out.append(dict(task=task, model=model, skill=skill, effort=effort, n=len(rs),
                        mean_cost=round(mc, 4), mean_score=round(st.mean(r["score"] for r in rs), 3),
                        success_rate=round(sr, 3), cost_per_success=round(mc / sr, 4) if sr else None,
                        mean_wall_s=round(st.mean(r["wall_s"] or 0 for r in rs), 1),
                        mean_turns=round(st.mean(r["turns"] or 0 for r in rs), 1),
                        skill_used_rate=round(sum(1 for r in rs if skill != "none" and any(
                            s and (s == {"uiux": "ui-ux-pro-max"}.get(skill, skill) or skill == "superpowers" and s != "dataviz")
                            for s in r["skills_invoked"])) / len(rs), 3) if skill != "none" else None))
    return out


def recommend(cells, judge):
    rec = {}
    for task in TASK_NAMES:
        cs = [c for c in cells if c["task"] == task and c["effort"] == "medium"]
        if not cs:
            continue
        if task == "t1-dashboard" and judge:
            best = max(judge["cells"].values(), key=lambda s: s["bt"])
            ok = [c for c in cs if c["success_rate"] >= 0.66 and f"{c['model']}+{c['skill']}" in judge["cells"]
                  and judge["cells"][f"{c['model']}+{c['skill']}"]["ci_high"] >= best["bt"]]
            bar = "all functional checks pass in >= 2 of 3 runs AND judged quality not clearly below the best setup (95% CI overlaps)"
        else:
            ok = [c for c in cs if c["success_rate"] >= 0.66]
            bar = "hidden tests / key fully met in >= 2 of 3 runs"
        pick = min(ok, key=lambda c: c["cost_per_success"]) if ok else None
        rec[task] = dict(bar=bar, pick=pick, candidates=len(ok))
    return rec


def fmt_money(x):
    return "n/a" if x is None else (f"${x:.3f}" if x < 1 else f"${x:.2f}")


def report(rows, cells, judge, rec):
    L = ["# Model x skill x effort benchmark: results", ""]
    total = sum(r["cost"] for r in rows)
    L.append(f"Runs graded: {len(rows)}. Total agent cost: ${total:.2f} (list price, from `total_cost_usd`)."
             + (f" Judge cost: ${judge['judge_cost']:.2f}." if judge else ""))
    L.append("")
    L.append("## Recommendation per task type (cheapest setup that meets the bar)")
    L.append("")
    L.append("| Task | Pick | Cost per success | Success rate | Bar |")
    L.append("|---|---|---|---|---|")
    for t, r in rec.items():
        p = r["pick"]
        L.append(f"| {TASK_NAMES[t]} | {p['model']} + {p['skill']} | {fmt_money(p['cost_per_success'])} | {p['success_rate']:.0%} | {r['bar']} |"
                 if p else f"| {TASK_NAMES[t]} | none met the bar | | | {r['bar']} |")
    L.append("")
    for t in TASK_NAMES:
        cs = [c for c in cells if c["task"] == t]
        if not cs:
            continue
        L.append(f"## {TASK_NAMES[t]}")
        L.append("")
        hdr = "| Model | Skill | Effort | Runs | Success | Mean score | Mean cost | Cost per success | Mean time | Skill used |"
        if t == "t1-dashboard" and judge:
            hdr = hdr + " Judge Elo (95% CI) | Judge win rate |"
        L.append(hdr); L.append("|" + "---|" * (hdr.count("|") - 1))
        for c in sorted(cs, key=lambda c: (c["effort"] != "medium", ["haiku", "sonnet", "opus"].index(c["model"]), c["skill"])):
            su = c["skill_used_rate"]
            su_s = "-" if su is None else f"{su:.0%}"
            line = (f"| {c['model']} | {c['skill']} | {c['effort']} | {c['n']} | {c['success_rate']:.0%} | {c['mean_score']:.2f} | "
                    f"{fmt_money(c['mean_cost'])} | {fmt_money(c['cost_per_success'])} | {c['mean_wall_s']:.0f}s | {su_s} |")
            if t == "t1-dashboard" and judge:
                j = judge["cells"].get(f"{c['model']}+{c['skill']}")
                elo = lambda b: round(1500 + 400 / math.log(10) * b)
                line += (f" {j['elo']} ({elo(j['ci_low'])}-{elo(j['ci_high'])}) | {j['win_rate']:.0%} |" if j and c["effort"] == "medium" else " | |")
            L.append(line)
        L.append("")
    # Quality vs cost frontier for the design task.
    if judge:
        L.append("## Dashboard: quality vs cost frontier")
        L.append("")
        L.append("A setup is on the frontier when no other setup is both cheaper and judged better. "
                 "Elo gap -> expected win rate: 100 = 64%, 200 = 76%, 400 = 91%.")
        L.append("")
        L.append("| Setup | Mean cost | Judge Elo | Functional success | On frontier |")
        L.append("|---|---|---|---|---|")
        t1 = [c for c in cells if c["task"] == "t1-dashboard" and c["effort"] == "medium"]
        for c in sorted(t1, key=lambda c: c["mean_cost"]):
            j = judge["cells"][f"{c['model']}+{c['skill']}"]
            dominated = any(o["mean_cost"] < c["mean_cost"] and judge["cells"][f"{o['model']}+{o['skill']}"]["elo"] > j["elo"] for o in t1)
            L.append(f"| {c['model']} + {c['skill']} | {fmt_money(c['mean_cost'])} | {j['elo']} | {c['success_rate']:.0%} | {'yes' if not dominated else ''} |")
        L.append("")
        if judge.get("by_judge"):
            L.append("Judge bias check (win rate of each model's dashboards, per judge): " + "; ".join(
                f"{k}: {v:.0%}" for k, v in sorted(judge["by_judge"].items())) + ".")
            L.append("")
    # Skill lift per model: the "junior + training vs senior" question.
    L.append("## Skill lift per model (does a skill help the small model more?)")
    L.append("")
    L.append("| Task | Model | Skill | Success none -> skill | Score none -> skill | Cost none -> skill | Judge Elo none -> skill |")
    L.append("|---|---|---|---|---|---|---|")
    idx = {(c["task"], c["model"], c["skill"], c["effort"]): c for c in cells}
    for t in TASK_NAMES:
        for m in ["haiku", "sonnet", "opus"]:
            base = idx.get((t, m, "none", "medium"))
            if not base:
                continue
            for sk in ["uiux", "impeccable", "superpowers"]:
                c = idx.get((t, m, sk, "medium"))
                if not c:
                    continue
                je = ""
                if t == "t1-dashboard" and judge:
                    a, b = judge["cells"].get(f"{m}+none"), judge["cells"].get(f"{m}+{sk}")
                    je = f"{a['elo']} -> {b['elo']} ({b['elo'] - a['elo']:+d})" if a and b else ""
                L.append(f"| {TASK_NAMES[t]} | {m} | {sk} | {base['success_rate']:.0%} -> {c['success_rate']:.0%} | "
                         f"{base['mean_score']:.2f} -> {c['mean_score']:.2f} | {fmt_money(base['mean_cost'])} -> {fmt_money(c['mean_cost'])} | {je} |")
    L.append("")
    # Effort sweep.
    eff = [c for c in cells if c["skill"] == "none" and c["task"] != "t1-dashboard"]
    if any(c["effort"] != "medium" for c in eff):
        L.append("## Effort level (no skill, code tasks)")
        L.append("")
        L.append("| Task | Model | low: success / cost | medium: success / cost | high: success / cost |")
        L.append("|---|---|---|---|---|")
        for t in [t for t in TASK_NAMES if t != "t1-dashboard"]:
            for m in ["haiku", "sonnet", "opus"]:
                parts = []
                for e in ["low", "medium", "high"]:
                    c = idx.get((t, m, "none", e))
                    parts.append(f"{c['success_rate']:.0%} / {fmt_money(c['mean_cost'])}" if c else "-")
                if any(p != "-" for p in parts):
                    L.append(f"| {TASK_NAMES[t]} | {m} | " + " | ".join(parts) + " |")
        L.append("")
    if judge:
        L.append(f"Judge stats: {judge['n_verdicts']} verdicts, judges agree on {judge['judge_agreement']:.0%} of comparisons, "
                 f"position A wins {judge['position_A_rate']:.0%}.")
    return "\n".join(L) + "\n"


def main():
    rows = load_runs()
    cells = aggregate(rows)
    t1cells = sorted({f"{c['model']}+{c['skill']}" for c in cells if c["task"] == "t1-dashboard"})
    judge = judge_results(t1cells)
    rec = recommend(cells, judge)
    OUT.mkdir(exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(dict(cells=cells, judge=judge, recommendation=rec,
                                                      runs=[{k: v for k, v in r.items() if k != "grade"} for r in rows]), indent=2))
    with open(OUT / "runs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "task", "model", "skill", "effort", "rep", "cost_usd", "turns", "wall_s", "score", "success", "skills_invoked"])
        for r in rows:
            w.writerow([r["id"], r["task"], r["model"], r["skill"], r["effort"], r["rep"], round(r["cost"], 5), r["turns"],
                        r["wall_s"], r["score"], r["success"], ";".join(s or "" for s in r["skills_invoked"])])
    (OUT / "report.md").write_text(report(rows, cells, judge, rec))
    print((OUT / "report.md").read_text())


if __name__ == "__main__":
    main()
