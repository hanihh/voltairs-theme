# Model x skill x effort benchmark: results

Runs graded: 156. Total agent cost: $32.21 (list price, from `total_cost_usd`). Judge cost: $27.68.

## Recommendation per task type (cheapest setup that meets the bar)

| Task | Pick | Cost per success | Success rate | Bar |
|---|---|---|---|---|
| Frontend dashboard (design) | opus + impeccable | $1.06 | 67% | all functional checks pass in >= 2 of 3 runs AND judged quality not clearly below the best setup (95% CI overlaps) |
| Feature in existing code (JS) | haiku + none | $0.014 | 100% | hidden tests / key fully met in >= 2 of 3 runs |
| Bug fix (Python) | haiku + none | $0.007 | 100% | hidden tests / key fully met in >= 2 of 3 runs |
| Code review (planted bugs) | haiku + superpowers | $0.005 | 100% | hidden tests / key fully met in >= 2 of 3 runs |
| Hard spec task: EDIFACT parser (Python) | haiku + none | $0.018 | 100% | hidden tests / key fully met in >= 2 of 3 runs |

## Frontend dashboard (design)

| Model | Skill | Effort | Runs | Success | Mean score | Mean cost | Cost per success | Mean time | Skill used | Judge Elo (95% CI) | Judge win rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| haiku | impeccable | medium | 3 | 67% | 0.98 | $0.027 | $0.041 | 116s | 100% | 1055 (778-1231) | 16% |
| haiku | none | medium | 3 | 100% | 1.00 | $0.035 | $0.035 | 161s | - | 1447 (1317-1596) | 46% |
| haiku | superpowers | medium | 3 | 100% | 1.00 | $0.028 | $0.028 | 118s | 100% | 1850 (1757-2011) | 77% |
| haiku | uiux | medium | 3 | 100% | 1.00 | $0.031 | $0.031 | 128s | 100% | 1475 (1358-1578) | 48% |
| sonnet | impeccable | medium | 3 | 67% | 0.98 | $0.342 | $0.513 | 103s | 100% | 1364 (1216-1489) | 39% |
| sonnet | none | medium | 3 | 100% | 1.00 | $0.291 | $0.291 | 76s | - | 1019 (825-1161) | 14% |
| sonnet | superpowers | medium | 3 | 100% | 1.00 | $0.287 | $0.287 | 83s | 100% | 894 (524-1051) | 7% |
| sonnet | uiux | medium | 3 | 100% | 1.00 | $0.315 | $0.315 | 80s | 100% | 1278 (1140-1372) | 32% |
| opus | impeccable | medium | 3 | 67% | 0.98 | $0.707 | $1.06 | 146s | 100% | 2055 (1925-2345) | 91% |
| opus | none | medium | 3 | 67% | 0.98 | $0.924 | $1.39 | 193s | - | 1980 (1839-2210) | 86% |
| opus | superpowers | medium | 3 | 67% | 0.98 | $0.694 | $1.04 | 131s | 100% | 1702 (1580-1850) | 66% |
| opus | uiux | medium | 3 | 67% | 0.98 | $0.746 | $1.12 | 140s | 100% | 1881 (1746-2056) | 80% |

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
| opus | none | high | 2 | 100% | 1.00 | $0.299 | $0.299 | 59s | - |
| opus | none | low | 2 | 100% | 1.00 | $0.292 | $0.292 | 52s | - |

## Bug fix (Python)

| Model | Skill | Effort | Runs | Success | Mean score | Mean cost | Cost per success | Mean time | Skill used |
|---|---|---|---|---|---|---|---|---|---|
| haiku | none | medium | 3 | 100% | 1.00 | $0.007 | $0.007 | 21s | - |
| haiku | superpowers | medium | 3 | 100% | 1.00 | $0.012 | $0.012 | 30s | 100% |
| sonnet | none | medium | 3 | 100% | 1.00 | $0.106 | $0.106 | 24s | - |
| sonnet | superpowers | medium | 3 | 100% | 1.00 | $0.149 | $0.149 | 24s | 100% |
| opus | none | medium | 3 | 100% | 1.00 | $0.201 | $0.201 | 29s | - |
| opus | superpowers | medium | 3 | 100% | 1.00 | $0.307 | $0.307 | 31s | 100% |
| haiku | none | high | 2 | 100% | 1.00 | $0.009 | $0.009 | 33s | - |
| haiku | none | low | 2 | 100% | 1.00 | $0.006 | $0.006 | 19s | - |
| sonnet | none | high | 2 | 100% | 1.00 | $0.092 | $0.092 | 22s | - |
| sonnet | none | low | 2 | 100% | 1.00 | $0.087 | $0.087 | 19s | - |
| opus | none | high | 2 | 100% | 1.00 | $0.220 | $0.220 | 34s | - |
| opus | none | low | 2 | 100% | 1.00 | $0.173 | $0.173 | 25s | - |

## Code review (planted bugs)

| Model | Skill | Effort | Runs | Success | Mean score | Mean cost | Cost per success | Mean time | Skill used |
|---|---|---|---|---|---|---|---|---|---|
| haiku | none | medium | 3 | 100% | 1.00 | $0.005 | $0.005 | 17s | - |
| haiku | superpowers | medium | 3 | 100% | 1.00 | $0.005 | $0.005 | 16s | 100% |
| sonnet | none | medium | 3 | 100% | 1.00 | $0.066 | $0.066 | 20s | - |
| sonnet | superpowers | medium | 3 | 100% | 1.00 | $0.070 | $0.070 | 18s | 100% |
| opus | none | medium | 3 | 100% | 1.00 | $0.139 | $0.139 | 23s | - |
| opus | superpowers | medium | 3 | 100% | 1.00 | $0.154 | $0.154 | 22s | 100% |
| haiku | none | high | 2 | 100% | 1.00 | $0.006 | $0.006 | 28s | - |
| haiku | none | low | 2 | 100% | 1.00 | $0.004 | $0.004 | 13s | - |
| sonnet | none | high | 2 | 0% | 1.00 | $0.063 | n/a | 21s | - |
| sonnet | none | low | 2 | 100% | 1.00 | $0.065 | $0.065 | 19s | - |
| opus | none | high | 2 | 100% | 1.00 | $0.118 | $0.118 | 21s | - |
| opus | none | low | 2 | 100% | 1.00 | $0.095 | $0.095 | 13s | - |

## Hard spec task: EDIFACT parser (Python)

| Model | Skill | Effort | Runs | Success | Mean score | Mean cost | Cost per success | Mean time | Skill used |
|---|---|---|---|---|---|---|---|---|---|
| haiku | none | medium | 3 | 100% | 1.00 | $0.018 | $0.018 | 81s | - |
| haiku | superpowers | medium | 3 | 100% | 1.00 | $0.022 | $0.022 | 93s | 100% |
| sonnet | none | medium | 3 | 100% | 1.00 | $0.185 | $0.185 | 58s | - |
| sonnet | superpowers | medium | 3 | 100% | 1.00 | $0.226 | $0.226 | 69s | 100% |
| opus | none | medium | 3 | 100% | 1.00 | $0.300 | $0.300 | 67s | - |
| opus | superpowers | medium | 3 | 100% | 1.00 | $0.388 | $0.388 | 71s | 100% |
| haiku | none | high | 2 | 100% | 1.00 | $0.029 | $0.029 | 140s | - |
| haiku | none | low | 2 | 100% | 1.00 | $0.015 | $0.015 | 68s | - |
| sonnet | none | high | 2 | 100% | 1.00 | $0.231 | $0.231 | 83s | - |
| sonnet | none | low | 2 | 100% | 1.00 | $0.127 | $0.127 | 38s | - |
| opus | none | high | 2 | 100% | 1.00 | $0.391 | $0.391 | 93s | - |
| opus | none | low | 2 | 100% | 1.00 | $1.55 | $1.55 | 451s | - |

## Dashboard: quality vs cost frontier

A setup is on the frontier when no other setup is both cheaper and judged better. Elo gap -> expected win rate: 100 = 64%, 200 = 76%, 400 = 91%.

| Setup | Mean cost | Judge Elo | Functional success | On frontier |
|---|---|---|---|---|
| haiku + impeccable | $0.027 | 1055 | 67% | yes |
| haiku + superpowers | $0.028 | 1850 | 100% | yes |
| haiku + uiux | $0.031 | 1475 | 100% |  |
| haiku + none | $0.035 | 1447 | 100% |  |
| sonnet + superpowers | $0.287 | 894 | 100% |  |
| sonnet + none | $0.291 | 1019 | 100% |  |
| sonnet + uiux | $0.315 | 1278 | 100% |  |
| sonnet + impeccable | $0.342 | 1364 | 67% |  |
| opus + superpowers | $0.694 | 1702 | 67% |  |
| opus + impeccable | $0.707 | 2055 | 67% | yes |
| opus + uiux | $0.746 | 1881 | 67% |  |
| opus + none | $0.924 | 1980 | 67% |  |

Judge bias check (win rate of each model's dashboards, per judge): opus judge on haiku: 48%; opus judge on opus: 78%; opus judge on sonnet: 24%; sonnet judge on haiku: 46%; sonnet judge on opus: 83%; sonnet judge on sonnet: 22%.

## Skill lift per model (does a skill help the small model more?)

| Task | Model | Skill | Success none -> skill | Score none -> skill | Cost none -> skill | Judge Elo none -> skill |
|---|---|---|---|---|---|---|
| Frontend dashboard (design) | haiku | uiux | 100% -> 100% | 1.00 -> 1.00 | $0.035 -> $0.031 | 1447 -> 1475 (+28) |
| Frontend dashboard (design) | haiku | impeccable | 100% -> 67% | 1.00 -> 0.98 | $0.035 -> $0.027 | 1447 -> 1055 (-392) |
| Frontend dashboard (design) | haiku | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.035 -> $0.028 | 1447 -> 1850 (+403) |
| Frontend dashboard (design) | sonnet | uiux | 100% -> 100% | 1.00 -> 1.00 | $0.291 -> $0.315 | 1019 -> 1278 (+259) |
| Frontend dashboard (design) | sonnet | impeccable | 100% -> 67% | 1.00 -> 0.98 | $0.291 -> $0.342 | 1019 -> 1364 (+345) |
| Frontend dashboard (design) | sonnet | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.291 -> $0.287 | 1019 -> 894 (-125) |
| Frontend dashboard (design) | opus | uiux | 67% -> 67% | 0.98 -> 0.98 | $0.924 -> $0.746 | 1980 -> 1881 (-99) |
| Frontend dashboard (design) | opus | impeccable | 67% -> 67% | 0.98 -> 0.98 | $0.924 -> $0.707 | 1980 -> 2055 (+75) |
| Frontend dashboard (design) | opus | superpowers | 67% -> 67% | 0.98 -> 0.98 | $0.924 -> $0.694 | 1980 -> 1702 (-278) |
| Feature in existing code (JS) | haiku | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.014 -> $0.019 |  |
| Feature in existing code (JS) | sonnet | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.153 -> $0.219 |  |
| Feature in existing code (JS) | opus | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.282 -> $0.426 |  |
| Bug fix (Python) | haiku | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.007 -> $0.012 |  |
| Bug fix (Python) | sonnet | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.106 -> $0.149 |  |
| Bug fix (Python) | opus | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.201 -> $0.307 |  |
| Code review (planted bugs) | haiku | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.005 -> $0.005 |  |
| Code review (planted bugs) | sonnet | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.066 -> $0.070 |  |
| Code review (planted bugs) | opus | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.139 -> $0.154 |  |
| Hard spec task: EDIFACT parser (Python) | haiku | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.018 -> $0.022 |  |
| Hard spec task: EDIFACT parser (Python) | sonnet | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.185 -> $0.226 |  |
| Hard spec task: EDIFACT parser (Python) | opus | superpowers | 100% -> 100% | 1.00 -> 1.00 | $0.300 -> $0.388 |  |

## Effort level (no skill, code tasks)

| Task | Model | low: success / cost | medium: success / cost | high: success / cost |
|---|---|---|---|---|
| Feature in existing code (JS) | haiku | 100% / $0.012 | 100% / $0.014 | 100% / $0.023 |
| Feature in existing code (JS) | sonnet | 100% / $0.128 | 100% / $0.153 | 100% / $0.215 |
| Feature in existing code (JS) | opus | 100% / $0.292 | 100% / $0.282 | 100% / $0.299 |
| Bug fix (Python) | haiku | 100% / $0.006 | 100% / $0.007 | 100% / $0.009 |
| Bug fix (Python) | sonnet | 100% / $0.087 | 100% / $0.106 | 100% / $0.092 |
| Bug fix (Python) | opus | 100% / $0.173 | 100% / $0.201 | 100% / $0.220 |
| Code review (planted bugs) | haiku | 100% / $0.004 | 100% / $0.005 | 100% / $0.006 |
| Code review (planted bugs) | sonnet | 100% / $0.065 | 100% / $0.066 | 0% / $0.063 |
| Code review (planted bugs) | opus | 100% / $0.095 | 100% / $0.139 | 100% / $0.118 |
| Hard spec task: EDIFACT parser (Python) | haiku | 100% / $0.015 | 100% / $0.018 | 100% / $0.029 |
| Hard spec task: EDIFACT parser (Python) | sonnet | 100% / $0.127 | 100% / $0.185 | 100% / $0.231 |
| Hard spec task: EDIFACT parser (Python) | opus | 100% / $1.55 | 100% / $0.300 | 100% / $0.391 |

Judge stats: 264 verdicts, judges agree on 85% of comparisons, position A wins 47%.
