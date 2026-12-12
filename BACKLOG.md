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

## UAT-001 (formerly FGA-005) · Dashboard UAT · In review

Separate UAT branch based on FGA-004. Game Center, League Explorer,
Data Health and Model Lab implemented. Browser checks passed.
Owner sign-in, user acceptance, and hosting remediation remain open.
See [UAT evidence](docs/UAT.md). No release approval.

### UAT-001.1 · Results (formerly FGA-005.1)

[Draft PR #2](https://github.com/cemeldemir/football-goal-analytics/pull/2)
retains the historical UAT references. Runner validation passed. Private
transfer awaits separately authorized ingestion and an owner-only read path.

### Original roadmap

- FGA-005 · API cost analysis pending
- FGA-006 · GitHub setup evidenced by branches, CI and draft PRs
- FGA-007 · Independent football Supabase project verified
- FGA-008 · Private schema applied and audited, see [draft PR #3](https://github.com/cemeldemir/football-goal-analytics/pull/3)
