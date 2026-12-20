# Findings: which Claude setup is most cost-effective per task type

Date: 2026-12-20. Models: Claude Code aliases haiku / sonnet / opus (5.5 family). 156 runs + 264 judge verdicts.
Cost: $32.21 agent runs + $27.68 LLM judges (list price). Full tables: [`report.md`](report.md).

Labels: **[E]** measured in this benchmark. **[I]** my inference from the measurements.

## TLDR

- **Code tasks with a clear spec: use Haiku.** Every setup passed every code task, including the hard EDIFACT parser. Haiku did it at 1/10 to 1/30 of the cost. [E]
- **UI where the look matters: Opus gives the best design, at about 25x the cost of Haiku.** Both judges picked Opus dashboards about 80% of the time. [E]
- **"Junior + training" works only with the right training.** Haiku + Superpowers came close to Opus (Elo 1850 vs 1980) for 1/33 of the cost. Haiku + the two design skills did not improve, or got worse. [E] The size of this gain is uncertain (only 3 dashboards per setup). [I]
- **Sonnet was the worst value for UI**: 10x the cost of Haiku and judged lower than Haiku by both judges. [E]
- **Higher effort and Superpowers added cost and no measurable quality on code tasks.** [E]

## Decision table

| Task type | Use | Why |
|---|---|---|
| Feature from a clear spec, bug fix with a clear report, review of a small PR, spec-heavy parser | **Haiku, low or medium effort, no skill** | 100% success in all 3 models [E]. Haiku cost per success: $0.004 to $0.018. Opus: $0.10 to $0.30 [E] |
| UI draft or iteration | **Haiku + Superpowers** | Elo 1850 at $0.028 per dashboard, 100% functional checks [E] |
| UI final, design quality matters | **Opus (none or impeccable) + a phone-width check** | Highest Elo (1980 to 2055) [E]. It failed the 390 px no-scroll rule in 4 of 12 runs (Haiku 1, Sonnet 1), so keep a check for it [E] |
| Anything | **Do not pay for high effort by default** | No success gain at high effort on any code task; cost usually higher (up to +64% for Haiku) [E] |
| Large codebase, long multi-step work, vague requirements | **Not measured. Start with Sonnet or Opus and test Haiku on it** | These tasks did not cover it [E]. The ceiling here says nothing about harder work [I] |

## Evidence in numbers

**Code tasks (medium effort, no skill)**

| Task | Haiku cost / success | Sonnet | Opus | Success (all models) |
|---|---|---|---|---|
| Feature in existing JS code (20 hidden tests) | $0.014 | $0.153 | $0.282 | 100% |
| Bug fix, Python, 4 bugs incl. DST (10 hidden tests) | $0.007 | $0.106 | $0.201 | 100% |
| Code review, 6 planted bugs + 2 decoys | $0.005 | $0.066 | $0.139 | 100% |
| Hard spec: EDIFACT parser (18 hidden tests) | $0.018 | $0.185 | $0.300 | 100% |

**Dashboard (3 runs per setup, blind pairwise judges: Sonnet + Opus, opposite order)**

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

1. **Ceiling effect.** Code tasks were small, single module and well specified. All models passed, so this test cannot rank them on hard work. [E]
2. **Small samples.** 3 runs per setup (2 for effort). The bootstrap interval covers judge noise, not dashboard-to-dashboard variance. The Haiku + Superpowers gain may shrink with more runs. [I]
3. **LLM judges, not people.** Judges were consistent and showed no self-bias, but people may weigh things differently. The human arena is the check. [I]
4. **Superpowers without its startup hook.** It was installed as project skills plus a prompt line. The real plugin may behave differently. [E]
5. **List prices.** `total_cost_usd` is list price. Plans and discounts change absolute cost, not the ratios. [I]

## Next step

Share the arena page with your team with **Contributor** access (view-only people cannot save votes), and collect about 300 votes, 10 or more per person. The Results tab then shows the human ranking next to the judge ranking.
