#!/usr/bin/env python3
"""Round C report: outcome-based dashboard (t6). Writes results/t6/summary.json and results/t6/report.md."""
import json, statistics as st
from collections import defaultdict
from pathlib import Path
import analyze as A

A.VERDICTS = A.RUNS.parent / "judge_t6" / "verdicts.jsonl"
OUT = A.BENCH / "results" / "t6"
FIDS = ["F1", "F2", "F3", "F4", "F5", "F6"]
FNAME = {"F1": "Revenue up, but order value down", "F2": "On-time drop in Nov-Dec", "F3": "Cause: SwiftHaul / Europe",
         "F4": "Top customer Globex at risk", "F5": "Asia Pacific grows fastest", "F6": "Stuck orders to clear"}


def denials(run_dir):
    """Bash calls the harness refused (dataviz skill blocks are by design and not counted)."""
    n = 0
    for l in (run_dir / "stream.jsonl").read_text().splitlines():
        if '"type":"result"' in l.replace(" ", ""):
            e = json.loads(l)
            n = sum(1 for x in e.get("permission_denials") or [] if x.get("tool_name") != "Skill")
    return n


def main():
    rows = []
    for d in sorted(A.RUNS.glob("t6-dashboard-outcome__*")):
        m, g, i = d / "meta.json", d / "grade.json", d / "insight.json"
        if not (m.exists() and g.exists() and i.exists()):
            continue
        meta, grade, ins = (json.loads(x.read_text()) for x in (m, g, i))
        rows.append(dict(id=meta["id"], model=meta["model"], skill=meta["skill"], rep=meta["rep"], cost=meta.get("cost_usd") or 0,
                         wall_s=meta.get("wall_s"), functional_ok=bool(grade.get("functional_ok")),
                         mobile_ok=bool(grade.get("checks", {}).get("mobile_no_hscroll")), exists=grade.get("exists"),
                         insight=ins["insight_score"], clear=ins["findings_clear"], actions=ins.get("actions", 0),
                         per_finding=ins.get("per_finding", {}), wrong=ins.get("wrong_numbers", []),
                         success=bool(grade.get("success")), denials=denials(d), agree=ins.get("grader_agreement"), grade_cost=ins.get("cost_usd", 0)))
    cells = defaultdict(list)
    for r in rows:
        cells[f"{r['model']}+{r['skill']}"].append(r)
    judge = A.judge_results(None)
    out = []
    for c, rs in cells.items():
        mc = st.mean(r["cost"] for r in rs); sr = sum(r["success"] for r in rs) / len(rs)
        j = (judge or {}).get("cells", {}).get(c, {})
        out.append(dict(setup=c, model=rs[0]["model"], skill=rs[0]["skill"], n=len(rs), mean_cost=round(mc, 4),
                        insight=round(st.mean(r["insight"] for r in rs), 3), clear=round(st.mean(r["clear"] for r in rs), 2),
                        actions=round(st.mean(r["actions"] for r in rs), 2), functional=round(sum(r["functional_ok"] for r in rs) / len(rs), 2),
                        success_rate=round(sr, 2), cost_per_success=round(mc / sr, 3) if sr else None,
                        wrong_numbers=sum(len(r["wrong"]) for r in rs), denials=sum(r["denials"] for r in rs), elo=j.get("elo"), ci=(j.get("ci_low"), j.get("ci_high")),
                        win_rate=j.get("win_rate"),
                        per_finding={f: round(st.mean(r["per_finding"].get(f, 0) for r in rs), 2) for f in FIDS}))
    out.sort(key=lambda x: -(x["elo"] or 0))
    OUT.mkdir(parents=True, exist_ok=True)
    finding_rate = {f: round(sum(1 for r in rows if r["per_finding"].get(f, 0) >= 1.5) / len(rows), 2) for f in FIDS}
    summary = dict(runs=len(rows), agent_cost=round(sum(r["cost"] for r in rows), 2),
                   grade_cost=round(sum(r["grade_cost"] or 0 for r in rows), 2), judge=judge, cells=out, finding_rate=finding_rate,
                   grader_agreement=round(st.mean(r["agree"] for r in rows if r["agree"] is not None), 2), runs_detail=rows)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    L = ["# Round C: outcome-based dashboard (no widgets named)", "",
         f"Runs: {len(rows)}. Agent cost ${summary['agent_cost']:.2f}. Insight-grader cost ${summary['grade_cost']:.2f}."
         + (f" Judge cost ${judge['judge_cost']:.2f}, {judge['n_verdicts']} verdicts, judges agree {judge['judge_agreement']:.0%}, "
            f"position A wins {judge['position_A_rate']:.0%}." if judge else ""), "",
         "Success = page works on laptop and phone AND it clearly tells Maria at least 4 of the 6 planted facts.", "",
         "| Setup | Judge Elo (95% CI) | Facts clear (of 6) | Action list (0-2) | Works on phone | Success | Cost / page | Cost / success |",
         "|---|---|---|---|---|---|---|---|"]
    for c in out:
        ci = f"{c['elo']} ({A.fmt_money(0) if False else ''}{round(1500 + 173.7 * c['ci'][0]) if c['ci'][0] is not None else '-'}..{round(1500 + 173.7 * c['ci'][1]) if c['ci'][1] is not None else '-'})" if c["elo"] else "-"
        L.append(f"| {c['setup']} | {ci} | {c['clear']} | {c['actions']} | {c['functional']:.0%} | {c['success_rate']:.0%} | "
                 f"${c['mean_cost']:.3f} | {('$%.2f' % c['cost_per_success']) if c['cost_per_success'] else 'never'} |")
    L += ["", "How often each fact was shown clearly (all runs):", ""]
    L += [f"- {f} {FNAME[f]}: {finding_rate[f]:.0%}" for f in FIDS]
    L += ["", f"Harness: Bash ran in an OS sandbox (writes only in the run folder, no network). Refused Bash calls per setup: "
          + ", ".join(f"{c['setup']} {c['denials']}" for c in out if c["denials"]) + "."]
    L += ["", f"Insight graders (Sonnet + Opus) give the same score on {summary['grader_agreement']:.0%} of facts."]
    if judge and judge.get("by_judge"):
        L.append("Judge bias check: " + "; ".join(f"{k}: {v:.0%}" for k, v in sorted(judge["by_judge"].items())) + ".")
    (OUT / "report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
