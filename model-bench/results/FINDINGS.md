# Findings: which Claude setup is most cost-effective per task type

Date: 2026-12-20. Models: Claude Code aliases haiku / sonnet / opus (5.5 family).
Labels: **[E]** measured in this benchmark. **[I]** my inference from the measurements.

## TLDR

- **Round C (the real dashboard test) replaces the round-1 dashboard result.** Round 1 named the widgets, so it tested instruction-following. Round C names only the user and her questions; each model decided what to show. [E]
- **Opus is the only model that found the hidden, non-obvious risk** (the biggest customer has many late orders): at least partly in 11 of 12 pages, vs Haiku 3 and Sonnet 2. Opus pages also worked on the phone in 12 of 12 runs. [E]
- **Skills did not make the junior a senior. On average they made pages worse.** Pooled judge win rate: no skill 72%, Superpowers 56%, UI UX Pro Max 45%, impeccable 27%. [E]
- **Haiku with no skill is a strong cheap draft**: same judge score as Opus with no skill (1758), at 1/24 of the cost ($0.045 vs $1.09). But it missed the customer risk and failed the phone check in 1 of 3 runs. The interval is wide (1631 to 1952). [E]
- **Code tasks with a clear spec: use Haiku.** Every setup passed every code task. Haiku did it at 1/10 to 1/30 of the cost (round 1). [E]

## Round C: outcome-based dashboard

**The prompt** (full text in `tasks/t6-dashboard-outcome/prompt.md`): who uses the page (Maria, Head of Operations, 10 minutes on Monday, laptop and phone), her 3 questions (better or worse than last year and why; where the problems are and how big; what to act on this week), and a raw `orders.csv` (3,041 orders). No widgets, no layout, no metrics named. [E]

**The data has 6 planted facts** that a good analyst should find. [E]

| Fact | Shown clearly (all 36 pages) |
|---|---|
| F1 Revenue +18.5%, but average order value -13% | 97% |
| F2 On-time delivery dropped in Nov-Dec (94% to 86%) | 83% |
| F3 Cause: one carrier (SwiftHaul, 48% on time) in Europe | 78% |
| F4 Biggest customer (Globex, 18% of revenue) has many late orders | **14%** |
| F5 Asia Pacific grows fastest (+93%) | 81% |
| F6 Overdue open orders to clear this week | 97% |

**Results** (3 pages per setup; judge = 263 blind A/B verdicts, Sonnet + Opus judges, question "which page helps Maria more?") [E]

| Setup | Judge Elo | Facts clear (of 6) | Works on phone | Success | Cost / page | Cost / success |
|---|---|---|---|---|---|---|
| opus + superpowers | 1944 | 5.3 | 100% | 100% | $1.17 | $1.17 |
| **haiku + none** | **1758** | 4.3 | 67% | 67% | **$0.045** | **$0.07** |
| opus + none | 1758 | 5.3 | 100% | 100% | $1.09 | $1.09 |
| opus + uiux | 1758 | 5.0 | 100% | 100% | $1.10 | $1.10 |
| sonnet + none | 1735 | 4.0 | 67% | 67% | $0.38 | $0.57 |
| opus + impeccable | 1626 | 5.0 | 100% | 100% | $1.09 | $1.09 |
| sonnet + superpowers | 1561 | 4.3 | 100% | 100% | $0.38 | $0.38 |
| sonnet + uiux | 1425 | 4.7 | 100% | 100% | $0.35 | $0.35 |
| haiku + superpowers | 1284 | 2.7 | 33% | 33% | $0.046 | $0.14 |
| haiku + uiux | 1253 | 5.0 | 33% | 33% | $0.039 | $0.12 |
| sonnet + impeccable | 1239 | 4.3 | 33% | 33% | $0.40 | $1.19 |
| haiku + impeccable | 661 | 4.0 | 100% | 67% | $0.042 | $0.06 |

Success = page works on laptop and phone AND clearly shows at least 4 of the 6 facts. Full table with 95% intervals: [`t6/report.md`](t6/report.md).

**By model** (all skills pooled) [E]

| Model | Judge win rate | Facts clear (of 6) | Customer risk (F4) found, at least partly | Works on phone | Cost / page |
|---|---|---|---|---|---|
| Opus | 73% | 5.2 | 11 of 12 | 12 of 12 | $1.11 |
| Sonnet | 46% | 4.3 | 2 of 12 | 9 of 12 | $0.38 |
| Haiku | 30% | 4.0 | 3 of 12 | 8 of 12 | $0.043 |

**What the judges rewarded** [E, from their written reasons]: the 3 answers on the first laptop screen, problems with their size, a ranked action list. They punished tables cut off on the phone and actions placed far down the page.

**What changed compared with round 1** [E]
- Every model now opened with a written answer ("Revenue is up 23%, but ..."). The pages are much more different from each other. See `t6/first_screens_r1.png`.
- Haiku + Superpowers went from Elo 1850 (round 1) to 1284 (round C). So a skill effect on Haiku is not stable from task to task. [I]
- Sonnet + none went from the bottom (1019) to near the top (1735). [E]

**Silent failure** [E]: one Haiku + Superpowers page was blank (a JavaScript error), but Haiku reported that it had verified the page. Always open the page yourself.

**Reliability of the grading** [E]
- Insight graders (Sonnet + Opus) gave the same score on 94% of facts.
- Judges agree on 88% of comparisons. Position A wins 51%. No self-preference: both judges give Opus pages about 73% and Haiku pages about 30%.
- Cost of grading: insight graders $7.17, judges $32.37. Agent cost $18.41.

**Harness for round C** [E]: Bash ran in the Claude Code OS sandbox (bubblewrap: writes only in the run folder, no network) with auto permission mode. My first two attempts used an allow-list and "dontAsk" mode. Those blocked normal commands, and some models stopped at the first refusal, so they measured my harness and not the model. I deleted those runs. In the final runs, 1 setup had 2 refused calls (opus + none). The sandbox also blocked headless Chrome, so no model could screenshot its own page. That limit was the same for all.

## Decision table (round 1 + round C)

| Task type | Use | Why |
|---|---|---|
| Feature from a clear spec, bug fix with a clear report, review of a small PR, spec-heavy parser | **Haiku, low or medium effort, no skill** | 100% success in all 3 models [E]. Haiku cost per success: $0.004 to $0.018. Opus: $0.10 to $0.30 [E] |
| Dashboard or report where the insight matters (find the non-obvious risk) | **Opus, no skill** | Round C: 5.3 of 6 facts, 100% success, $1.09 per success. Skills added nothing measurable for Opus (all Opus setups 1626 to 1944, intervals overlap) [E] |
| Cheap first draft of a dashboard | **Haiku, no skill, then a human check** | Round C: judge score equal to Opus none at 1/24 of the cost [E]. Check the phone layout and ask "what did it miss?" [I] |
| Any task with Haiku | **Do not add a design skill** | Round C: every Haiku skill setup scored below Haiku with no skill (661 to 1284 vs 1758) [E] |
| Anything | **Do not pay for high effort by default** | No success gain at high effort on any code task; cost usually higher (up to +64% for Haiku) [E] |
| Large codebase, long multi-step work, vague requirements | **Not measured. Start with Sonnet or Opus and test Haiku on it** | These tasks did not cover it [E]. The ceiling here says nothing about harder work [I] |

## Round 1 evidence (prompt named the widgets)

**Code tasks (medium effort, no skill)**

| Task | Haiku cost / success | Sonnet | Opus | Success (all models) |
|---|---|---|---|---|
| Feature in existing JS code (20 hidden tests) | $0.014 | $0.153 | $0.282 | 100% |
| Bug fix, Python, 4 bugs incl. DST (10 hidden tests) | $0.007 | $0.106 | $0.201 | 100% |
| Code review, 6 planted bugs + 2 decoys | $0.005 | $0.066 | $0.139 | 100% |
| Hard spec: EDIFACT parser (18 hidden tests) | $0.018 | $0.185 | $0.300 | 100% |

**Round 1 dashboard (over-specified prompt, superseded by round C; 3 runs per setup, blind pairwise judges: Sonnet + Opus, opposite order)**

| Setup | Cost / dashboard | Judge Elo | Functional success |
|---|---|---|---|
| opus + impeccable | $0.71 | 2055 | 67% |
| opus + none | $0.92 | 1980 | 67% |
| opus + uiux | $0.75 | 1881 | 67% |
| **haiku + superpowers** | **$0.028** | **1850** | **100%** |
| opus + superpowers | $0.69 | 1702 | 67% |
| haiku + uiux | $0.031 | 1475 | 100% |
| haiku + none | $0.035 | 1447 | 100% |
| sonnet + impeccable | $0.34 | 1364 | 67% |
| sonnet + uiux | $0.32 | 1278 | 100% |
| haiku + impeccable | $0.027 | 1055 | 67% |
| sonnet + none | $0.29 | 1019 | 100% |
| sonnet + superpowers | $0.29 | 894 | 100% |

Elo gap to win rate: 100 = 64%, 200 = 76%, 400 = 91%. Opus none vs Haiku + Superpowers: gap 130, so Opus wins about 68% of the time [I, from the Elo formula].

**Skill lift ("junior + training")** [E]
- Haiku: Superpowers +403 Elo, UI UX Pro Max +28, impeccable -392.
- Sonnet: impeccable +345, UI UX Pro Max +259, Superpowers -125.
- Opus: impeccable +75, UI UX Pro Max -99, Superpowers -278.
- The same skill helps one model and hurts another. The skill choice matters more than "skill or no skill" [I].

**Judge reliability** [E]
- The 2 judges agree on 85% of comparisons. Position A wins 47% (no position bias).
- No self-preference: the Sonnet judge gives Sonnet dashboards the lowest win rate (22%), and the Opus judge does the same (24%).

## Rule changes and outliers (full disclosure)

- Skill setups get one extra prompt line ("invoke skill X first"). The pilot showed Haiku ignored an installed skill without it. [E]
- Review decoys: first rule counted any finding on a decoy line as a false alarm. Changed to medium/high severity only, because Sonnet's low-severity notes there were valid. Sonnet high effort still failed: it called a valid `Date` subtraction a medium defect (borderline). [E]
- Dashboard grader, 2 bugs found and fixed, all runs regraded: the sort check used stale header elements, and the chart check missed bars drawn with CSS `transform: scaleX`. Both were grader errors, not model errors. [E]
- One Opus low-effort parser run took 851 s and cost $2.84 (the other cost $0.27). It inflates that cell's mean. [E]

## Limits: where this result can be wrong

0. **One dashboard task, 3 pages per setup.** Differences under about 150 Elo are noise. The firm results are: Opus finds the hidden risk, Haiku + design skills is worse than Haiku alone. [I]
1. **Ceiling effect.** Code tasks were small, single module and well specified. All models passed, so this test cannot rank them on hard work. [E]
2. **Small samples.** 3 runs per setup (2 for effort). The bootstrap interval covers judge noise, not dashboard-to-dashboard variance. The Haiku + Superpowers gain may shrink with more runs. [I]
3. **LLM judges, not people.** Judges were consistent and showed no self-bias, but people may weigh things differently. The human arena is the check. [I]
4. **Superpowers without its startup hook.** It was installed as project skills plus a prompt line. The real plugin may behave differently. [E]
5. **List prices.** `total_cost_usd` is list price. Plans and discounts change absolute cost, not the ratios. [I]

## Next step

Share the arena page with your team with **Contributor** access (view-only people cannot save votes), and collect about 300 votes, 10 or more per person. The Results tab then shows the human ranking next to the judge ranking.
