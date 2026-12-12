# Sprint 0 · Agile / CRISP-DM

FGA-004 · Data understanding · **Review pending**. [Evidence](docs/Data%20Availability%20Matrix.md)

| Item | State | Acceptance evidence or remaining work |
|---|---|---|
| FGA-004.1 Account | Partial | Authenticated calls work. Billing tier unverified |
| FGA-004.2 Endpoints | Verified subset | Catalogue, season matches, stats |
| FGA-004.3 Mapping | Measured | 20 unique country-qualified league IDs resolved in memory |
| FGA-004.4 Seasons | Bounded | Three probes each including calendar years. Deeper archive untested |
| FGA-004.5 Fixtures | Sampled | 80 scored, identifiers checked |
| FGA-004.6 Stats | Partial | Paired xG and shots available. Validate derived xGA |
| FGA-004.7 BTTS | Gap | No odds endpoint. Find licensed pregame history |
| FGA-004.8 Quality | Partial | Expand sample, investigate 10 excluded rows and as-of history |
| FGA-004.9 Matrix | Ready for review | Check denominators independently |
| FGA-004.10 Source | Decision pending | Conditional research use only, no model approval |

## Roadmap continuity

- FGA-005 · API cost analysis pending. Free entitlements need monitoring.
- FGA-006 · GitHub setup evidenced by isolated branches, Actions and draft PRs.
- FGA-007 · Independent football project provisioned by owner and verified.
- FGA-008 · Private schema applied and audited. Architecture review pending.
- [UAT-001 and UAT-001.1](https://github.com/cemeldemir/football-goal-analytics/pull/2)
  retain the history of the early FGA-005 and FGA-005.1 labels. The first
  UI is private. The initial week was authorized and delivered in Sprint 1.

## Sprint 1 · Data Foundation · CRISP-DM data preparation

| Task | State | Acceptance |
|---|---|---|
| FGA-009 · Identity and writer | Complete | Pinned GitHub identity, authenticated import, endpoint closed |
| FGA-010 · Initial UTC week | Complete | 191 unique finished matches. One committed receipt |
| FGA-011 · UAT-001.1 | Complete | Owner verified v3, including 19 on Dec 11 and 61 on Dec 6 |
| FGA-012 · History | Coverage review | 40/40 cells, 9,188 finals, missing matches documented |
| FGA-013 · Identity | Private v6 | 226 observations, 224 matchups, 191 score rows preserved |
| FGA-014 · Stats | Stratified batch validated | 146 finals, 292 sides. Expansion pending |
| FGA-015 · Quotes | Free only | Dino offline tests pass. Separate key and scoped study pending |

## Sprint 2 · Feature preparation

[FGA-016 eligibility, FGA-017 score windows, FGA-018 xG windows and FGA-019 evaluation](docs/Sprint2.md). Offline masks tested. No model runs.

## Sprint 6 · Owner review and validation

- FGA-UI-001 · Game Center v6 published. UTC date filters, TSİ kickoff, league filters, source freshness and reviewed duplicate notices. Logos await rights.
- FGA-UI-002 · Venue form delivered with exact last-five and last-ten denominators, goals and BTTS. xG awaits adequate historical coverage.
- FGA-UI-003 · BTTS Board planned. Compare Poisson, Dixon-Coles, xG, logistic regression and gradient boosting on identical walk-forward folds. Show sample size, calibration, Brier score, disagreement and missing features. Keep bookmaker Yes/No and margin-adjusted market probability separate.

## Sprint 7 · Decision support

- FGA-DSS-001 · At most five daily KG VAR selections after independent calibration and reliability checks. Allow zero selections. Enforce feature capture before prediction, retain disagreement warnings and distinguish probability from value.

[Current evidence and next work](docs/Sprint1Checkpoint.md#private-v6-and-sample-reconciliation)
