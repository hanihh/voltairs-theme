# model-bench: which Claude setup is most cost-effective per task type?

Goal: for each type of task, find the **cheapest setup (model + skill + effort) that still meets the quality bar**.
Main metric: **cost per success = mean cost per run / success rate**.

Results: [`results/report.md`](results/report.md) (tables), `results/summary.json` (all numbers), `results/runs.csv` (one row per run),
`results/dashboards/` (every generated dashboard + screenshots).

## What is tested

| Task | What the agent does | How it is graded |
|---|---|---|
| t1-dashboard | Builds a self-contained ops dashboard (4 widgets) from `data.json` | 16 automatic checks (Playwright: widgets, KPI values, table rows, filter, sort, phone width, console errors, no external files) + blind pairwise judging (Sonnet + Opus judges, screenshots only) + human votes in the arena |
| t2-feature | Implements pricing v2 (coupons, shipping, tax) in a small JS codebase from `SPEC.md` | 20 hidden `node:test` tests |
| t3-bugfix | Fixes 4 reported bugs (overlap, shared default, inclusive date, DST) in Python | 10 hidden pytest tests (5 bug tests + 5 regression tests) |
| t4-review | Reviews a PR with 6 planted bugs and 2 decoys | Bug found = finding within 3 lines of the bug AND a matching keyword. Success = 5+ of 6 bugs and no decoy reported as a medium/high defect |
| t5-hard-parser | Implements an EDIFACT interchange parser from a detailed spec | 18 hidden pytest tests |

Setups:
- Models: `haiku`, `sonnet`, `opus` (Claude Code aliases; the 5.5 family at run time).
- Skills: `none`, `uiux` (nextlevelbuilder/ui-ux-pro-max-skill), `impeccable` (pbakaus/impeccable), `superpowers` (obra/superpowers).
  Design skills only on t1. Superpowers on all tasks. Versions: `skills/vendor/VERSIONS.txt` after `skills/fetch.sh`.
- Effort: `medium` in round A; `low` and `high` in round B (code tasks, no skill).

## Fairness rules

- Every run starts in a clean folder (task fixture + only the skill under test) with a clean `HOME`: no user skills, plugins, memory or MCP servers.
- The built-in `dataviz` skill is blocked in all runs (it is a chart-design skill and would leak into the "none" baseline).
- Same prompt for every setup. Skill setups add one line: "invoke skill X first and follow it". The pilot showed Haiku ignores an installed skill without this line.
- Least privilege, rounds A and B: file tools plus only the commands a task needs (`npm test`, `node`, `python3`, `pytest`, read-only git). Everything else is denied.
- Round C (outcome-based dashboard, task `t6-dashboard-outcome`): Bash runs in the Claude Code OS sandbox (needs `bubblewrap` and `socat`: writes only in the run folder, no network) with auto permission mode, a clean environment and a private temp folder. The allow-list blocked normal commands and some models stopped at the first refusal.
- One attempt, no human help. Cost = `total_cost_usd` reported by Claude Code (list price).

## Run it again

```bash
skills/fetch.sh                                   # download the 3 skill packs
npm install                                       # axe-core for the dashboard grader
python3 runner/run.py --round A --concurrency 6   # model x skill, 3 reps
python3 runner/run.py --round B --concurrency 6   # effort sweep, 2 reps
python3 grader/grade.py                           # automatic grading
python3 grader/judge_t1.py --per-pair 2           # blind pairwise LLM judging of dashboards
python3 grader/analyze.py                         # results/report.md + summary.json
python3 runner/run.py --round C --concurrency 6   # outcome-based dashboard (t6), model x skill, 3 reps
python3 grader/grade.py --only t6-                # page checks + screenshots
python3 grader/insight_t6.py                      # 2 graders score the 6 planted facts
python3 grader/grade.py --only t6- --redo         # combine page checks and insight scores
python3 grader/judge_t1.py --task t6-dashboard-outcome --per-pair 2
python3 grader/analyze_t6.py                      # results/t6/report.md + summary.json
python3 grader/export.py                          # copy dashboards and records into results/
python3 arena/build.py                            # arena/dist for the voting site (round C pages)
```

Run folders go to `$BENCH_RUNS` (default: the session scratchpad). Runs that already have `meta.json` are skipped, so a stopped run can resume.

## Known limitations

- 3 runs per setup (2 in round B): only large differences are significant.
- Tasks are small and well specified (one module each). They do not cover large codebases, long multi-step work or vague requirements.
- Superpowers is installed as project skills, not as a plugin: its SessionStart hook does not run (blocked by the session's safety policy).
- LLM judges are Claude models judging Claude output. Human votes in the arena are the primary design signal.
