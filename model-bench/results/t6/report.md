# Round C: outcome-based dashboard (no widgets named)

Runs: 36. Agent cost $18.41. Insight-grader cost $7.17. Judge cost $32.37, 263 verdicts, judges agree 88%, position A wins 51%.

Success = page works on laptop and phone AND it clearly tells Maria at least 4 of the 6 planted facts.

| Setup | Judge Elo (95% CI) | Facts clear (of 6) | Action list (0-2) | Works on phone | Success | Cost / page | Cost / success |
|---|---|---|---|---|---|---|---|
| opus+superpowers | 1944 (1813..2171) | 5.33 | 2.0 | 100% | 100% | $1.172 | $1.17 |
| haiku+none | 1758 (1631..1952) | 4.33 | 2.0 | 67% | 67% | $0.045 | $0.07 |
| opus+none | 1758 (1642..1908) | 5.33 | 2.0 | 100% | 100% | $1.094 | $1.09 |
| opus+uiux | 1758 (1653..1915) | 5 | 2.0 | 100% | 100% | $1.098 | $1.10 |
| sonnet+none | 1735 (1648..1871) | 4 | 2.0 | 67% | 67% | $0.381 | $0.57 |
| opus+impeccable | 1626 (1522..1752) | 5 | 2.0 | 100% | 100% | $1.092 | $1.09 |
| sonnet+superpowers | 1561 (1422..1699) | 4.33 | 2.0 | 100% | 100% | $0.377 | $0.38 |
| sonnet+uiux | 1425 (1301..1563) | 4.67 | 2.0 | 100% | 100% | $0.354 | $0.35 |
| haiku+superpowers | 1284 (1099..1407) | 2.67 | 1.33 | 33% | 33% | $0.046 | $0.14 |
| haiku+uiux | 1253 (1030..1369) | 5 | 2.0 | 33% | 33% | $0.039 | $0.12 |
| sonnet+impeccable | 1239 (1044..1328) | 4.33 | 2.0 | 33% | 33% | $0.398 | $1.19 |
| haiku+impeccable | 661 (531..732) | 4 | 2.0 | 100% | 67% | $0.042 | $0.06 |

How often each fact was shown clearly (all runs):

- F1 Revenue up, but order value down: 97%
- F2 On-time drop in Nov-Dec: 83%
- F3 Cause: SwiftHaul / Europe: 78%
- F4 Top customer Globex at risk: 14%
- F5 Asia Pacific grows fastest: 81%
- F6 Stuck orders to clear: 97%

Harness: Bash ran in an OS sandbox (writes only in the run folder, no network). Refused Bash calls per setup: opus+none 2.

Insight graders (Sonnet + Opus) give the same score on 94% of facts.
Judge bias check: opus judge on haiku: 31%; opus judge on opus: 74%; opus judge on sonnet: 46%; sonnet judge on haiku: 30%; sonnet judge on opus: 73%; sonnet judge on sonnet: 47%.
