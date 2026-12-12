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
| FGA-012 · History | Partial | 30/40 cells, 6,520 unique finals. Ten prior-season cells deferred |
| FGA-013 · Calendar | Snapshot published | 226 upcoming, eight UTC receipts, private v5. Hosted owner review pending |
| FGA-014 · Statistics | Deferred | No detail calls. Separate sample budget needed |
| FGA-015 · BTTS | Blocked | Free confirmed, 20 mappings, bet 8. Daily quota check stopped fixture discovery |

Next investigate the API-Football daily headers before any new probe. See [Sprint 1](docs/Sprint1.md#verified-calendar-and-history).
