# Model x skill x effort benchmark: results

Runs graded: 132. Total agent cost: $26.44 (list price, from `total_cost_usd`). Judge cost: $1.08.

## Recommendation per task type (cheapest setup that meets the bar)

| Task | Pick | Cost per success | Success rate | Bar |
|---|---|---|---|---|
| Frontend dashboard (design) | haiku + superpowers | $0.028 | 100% | all functional checks pass in >= 2 of 3 runs AND judged quality not clearly below the best setup (95% CI overlaps) |
| Feature in existing code (JS) | haiku + none | $0.014 | 100% | hidden tests / key fully met in >= 2 of 3 runs |
| Bug fix (Python) | haiku + none | $0.007 | 100% | hidden tests / key fully met in >= 2 of 3 runs |
| Code review (planted bugs) | haiku + superpowers | $0.005 | 100% | hidden tests / key fully met in >= 2 of 3 runs |
| Hard spec task: EDIFACT parser (Python) | haiku + none | $0.018 | 100% | hidden tests / key fully met in >= 2 of 3 runs |

## Frontend dashboard (design)

| Model | Skill | Effort | Runs | Success | Mean score | Mean cost | Cost per success | Mean time | Skill used  Judge Elo (95% CI) | Judge win rate |
|---|---|---|---|---|---|---|---|---|---|---|
| haiku | impeccable | medium | 3 | 67% | 0.98 | $0.027 | $0.041 | 116s | 100% | 1096 (1093-1138) | 0% |
| haiku | none | medium | 3 | 100% | 1.00 | $0.035 | $0.035 | 161s | - | 1654 (1561-1720) | 100% |
| haiku | superpowers | medium | 3 | 100% | 1.00 | $0.028 | $0.028 | 118s | 100% | 1654 (1560-1720) | 100% |
| haiku | uiux | medium | 3 | 100% | 1.00 | $0.031 | $0.031 | 128s | 100% | 1597 (1503-1677) | 100% |
| sonnet | impeccable | medium | 3 | 67% | 0.98 | $0.342 | $0.513 | 103s | 100% | | |
| sonnet | none | medium | 3 | 100% | 1.00 | $0.291 | $0.291 | 76s | - | | |
| sonnet | superpowers | medium | 3 | 100% | 1.00 | $0.287 | $0.287 | 83s | 100% | | |
| sonnet | uiux | medium | 3 | 100% | 1.00 | $0.315 | $0.315 | 80s | 100% | | |
| opus | impeccable | medium | 3 | 33% | 0.94 | $0.707 | $2.12 | 146s | 100% | | |
| opus | none | medium | 3 | 67% | 0.98 | $0.924 | $1.39 | 193s | - | | |
| opus | superpowers | medium | 3 | 67% | 0.98 | $0.694 | $1.04 | 131s | 100% | | |
| opus | uiux | medium | 3 | 67% | 0.98 | $0.746 | $1.12 | 140s | 100% | | |

## Feature in existing code (JS)

| Model | Skill | Effort | Runs | Success | Mean score | Mean cost | Cost per success | Mean time | Skill used |
|---|---|---|---|---|---|---|---|---|---|
| haiku | none | medium | 3 | 100% | 1.00 | $0.014 | $0.014 | 60s | - |
| haiku | superpowers | medium | 3 | 100% | 1.00 | $0.019 | $0.019 | 74s | 100% |
| sonnet | none | medium | 3 | 100% | 1.00 | $0.153 | $0.153 | 44s | - |
| sonnet | superpowers | medium | 3 | 100% | 1.00 | $0.219 | $0.219 | 58s | 100% |
| opus | none | medium | 3 | 100% | 1.00 | $0.282 | $0.282 | 53s | - |
| opus | superpowers | medium | 3 | 100% | 1.00 | $0.426 | $0.426 | 69s | 100% |
| haiku | none | high | 2 | 100% | 1.00 | $0.023 | $0.023 | 103s | - |
| haiku | none | low | 2 | 100% | 1.00 | $0.012 | $0.012 | 47s | - |
| sonnet | none | high | 2 | 100% | 1.00 | $0.215 | $0.215 | 62s | - |
| sonnet | none | low | 2 | 100% | 1.00 | $0.128 | $0.128 | 36s | - |
| opus | none | high | 1 | 100% | 1.00 | $0.309 | $0.309 | 60s | - |
| opus | none | low | 1 | 100% | 1.00 | $0.299 | $0.299 | 54s | - |

## Bug fix (Python)

| Model | Skill | Effort | Runs | Success | Mean score | Mean cost | Cost per success | Mean time | Skill used |
|---|---|---|---|---|---|---|---|---|---|
| haiku | none | medium | 3 | 100% | 1.00 | $0.007 | $0.007 | 21s | - |
| haiku | superpowers | medium | 3 | 100% | 1.00 | $0.012 | $0.012 | 30s | 100% |
| sonnet | none | medium | 3 | 100% | 1.00 | $0.106 | $0.106 | 24s | - |
| sonnet | superpowers | medium | 3 | 100% | 1.00 | $0.149 | $0.149 | 24s | 100% |
| opus | none | medium | 3 | 100% | 1.00 | $0.201 | $0.201 | 29s | - |
| opus | superpowers | medium | 3 | 100% | 1.00 | $0.307 | $0.307 | 31s | 100% |
| haiku | none | high | 1 | 100% | 1.00 | $0.010 | $0.010 | 35s | - |
| haiku | none | low | 1 | 100% | 1.00 | $0.006 | $0.006 | 19s | - |
| sonnet | none | high | 1 | 100% | 1.00 | $0.088 | $0.088 | 21s | - |
| sonnet | none | low | 1 | 100% | 1.00 | $0.090 | $0.090 | 21s | - |
| opus | none | high | 1 | 100% | 1.00 | $0.228 | $0.228 | 33s | - |
| opus | none | low | 1 | 100% | 1.00 | $0.169 | $0.169 | 22s | - |

## Code review (planted bugs)

| Model | Skill | Effort | Runs | Success | Mean score | Mean cost | Cost per success | Mean time | Skill used |
|---|---|---|---|---|---|---|---|---|---|
| haiku | none | medium | 3 | 100% | 1.00 | $0.005 | $0.005 | 17s | - |
| haiku | superpowers | medium | 3 | 100% | 1.00 | $0.005 | $0.005 | 16s | 100% |
| sonnet | none | medium | 3 | 100% | 1.00 | $0.066 | $0.066 | 20s | - |
| sonnet | superpowers | medium | 2 | 100% | 1.00 | $0.072 | $0.072 | 20s | 100% |
| opus | none | medium | 2 | 100% | 1.00 | $0.155 | $0.155 | 27s | - |
| opus | superpowers | medium | 2 | 100% | 1.00 | $0.154 | $0.154 | 22s | 100% |
| haiku | none | high | 1 | 100% | 1.00 | $0.006 | $0.006 | 26s | - |
| haiku | none | low | 1 | 100% | 1.00 | $0.004 | $0.004 | 14s | - |
| sonnet | none | high | 1 | 0% | 1.00 | $0.064 | n/a | 20s | - |
| sonnet | none | low | 1 | 100% | 1.00 | $0.064 | $0.064 | 17s | - |
| opus | none | high | 1 | 100% | 1.00 | $0.116 | $0.116 | 22s | - |
| opus | none | low | 1 | 100% | 1.00 | $0.096 | $0.096 | 12s | - |

## Hard spec task: EDIFACT parser (Python)

| Model | Skill | Effort | Runs | Success | Mean score | Mean cost | Cost per success | Mean time | Skill used |
|---|---|---|---|---|---|---|---|---|---|
| haiku | none | medium | 3 | 100% | 1.00 | $0.018 | $0.018 | 81s | - |
| haiku | superpowers | medium | 3 | 100% | 1.00 | $0.022 | $0.022 | 93s | 100% |
| sonnet | none | medium | 3 | 100% | 1.00 | $0.185 | $0.185 | 58s | - |
| sonnet | superpowers | medium | 3 | 100% | 1.00 | $0.226 | $0.226 | 69s | 100% |
| opus | none | medium | 3 | 100% | 1.00 | $0.300 | $0.300 | 67s | - |
| opus | superpowers | medium | 3 | 100% | 1.00 | $0.388 | $0.388 | 71s | 100% |
| haiku | none | high | 1 | 100% | 1.00 | $0.031 | $0.031 | 147s | - |
| haiku | none | low | 1 | 100% | 1.00 | $0.015 | $0.015 | 69s | - |
| sonnet | none | high | 1 | 100% | 1.00 | $0.207 | $0.207 | 74s | - |
| sonnet | none | low | 1 | 100% | 1.00 | $0.139 | $0.139 | 44s | - |
| opus | none | high | 1 | 100% | 1.00 | $0.370 | $0.370 | 90s | - |

## Skill lift per model (does a skill help the small model more?)

| Task | Model | Skill | Success none -> skill | Score none -> skill | Cost none -> skill | Judge Elo none -> skill |
|---|---|---|---|---|---|---|
| Frontend dashboard (design) | haiku | uiux | 100% -> 100% | 1.00 -> 1.00 | $0.035 -> $0.031 | 1654 -> 1597 (-57) |
| Frontend dashboard (design) | haiku | impeccable | 100% -> 67% | 1.00 -> 0.98 | $0.035 -> $0.027 | 1654 -> 1096 (-558) |
| Frontend dashboard (design) | haiku | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.035 -> $0.028 | 1654 -> 1654 (+0) |
| Frontend dashboard (design) | sonnet | uiux | 100% -> 100% | 1.00 -> 1.00 | $0.291 -> $0.315 |  |
| Frontend dashboard (design) | sonnet | impeccable | 100% -> 67% | 1.00 -> 0.98 | $0.291 -> $0.342 |  |
| Frontend dashboard (design) | sonnet | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.291 -> $0.287 |  |
| Frontend dashboard (design) | opus | uiux | 67% -> 67% | 0.98 -> 0.98 | $0.924 -> $0.746 |  |
| Frontend dashboard (design) | opus | impeccable | 67% -> 33% | 0.98 -> 0.94 | $0.924 -> $0.707 |  |
| Frontend dashboard (design) | opus | superpowers | 67% -> 67% | 0.98 -> 0.98 | $0.924 -> $0.694 |  |
| Feature in existing code (JS) | haiku | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.014 -> $0.019 |  |
| Feature in existing code (JS) | sonnet | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.153 -> $0.219 |  |
| Feature in existing code (JS) | opus | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.282 -> $0.426 |  |
| Bug fix (Python) | haiku | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.007 -> $0.012 |  |
| Bug fix (Python) | sonnet | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.106 -> $0.149 |  |
| Bug fix (Python) | opus | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.201 -> $0.307 |  |
| Code review (planted bugs) | haiku | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.005 -> $0.005 |  |
| Code review (planted bugs) | sonnet | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.066 -> $0.072 |  |
| Code review (planted bugs) | opus | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.155 -> $0.154 |  |
| Hard spec task: EDIFACT parser (Python) | haiku | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.018 -> $0.022 |  |
| Hard spec task: EDIFACT parser (Python) | sonnet | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.185 -> $0.226 |  |
| Hard spec task: EDIFACT parser (Python) | opus | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.300 -> $0.388 |  |

## Effort level (no skill, code tasks)

| Task | Model | low: success / cost | medium: success / cost | high: success / cost |
|---|---|---|---|---|
| Frontend dashboard (design) | haiku | - | 100% / $0.035 | - |
| Frontend dashboard (design) | sonnet | - | 100% / $0.291 | - |
| Frontend dashboard (design) | opus | - | 67% / $0.924 | - |
| Feature in existing code (JS) | haiku | 100% / $0.012 | 100% / $0.014 | 100% / $0.023 |
| Feature in existing code (JS) | sonnet | 100% / $0.128 | 100% / $0.153 | 100% / $0.215 |
| Feature in existing code (JS) | opus | 100% / $0.299 | 100% / $0.282 | 100% / $0.309 |
| Bug fix (Python) | haiku | 100% / $0.006 | 100% / $0.007 | 100% / $0.010 |
| Bug fix (Python) | sonnet | 100% / $0.090 | 100% / $0.106 | 100% / $0.088 |
| Bug fix (Python) | opus | 100% / $0.169 | 100% / $0.201 | 100% / $0.228 |
| Code review (planted bugs) | haiku | 100% / $0.004 | 100% / $0.005 | 100% / $0.006 |
| Code review (planted bugs) | sonnet | 100% / $0.064 | 100% / $0.066 | 0% / $0.064 |
| Code review (planted bugs) | opus | 100% / $0.096 | 100% / $0.155 | 100% / $0.116 |
| Hard spec task: EDIFACT parser (Python) | haiku | 100% / $0.015 | 100% / $0.018 | 100% / $0.031 |
| Hard spec task: EDIFACT parser (Python) | sonnet | 100% / $0.139 | 100% / $0.185 | 100% / $0.207 |
| Hard spec task: EDIFACT parser (Python) | opus | - | 100% / $0.300 | 100% / $0.370 |

Judge stats: 10 verdicts, judges agree on 100% of comparisons, position A wins 50%.
