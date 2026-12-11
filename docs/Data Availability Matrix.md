# FGA-004 · Data Availability Matrix

**Recommendation for review** — retain PitchAPI for exploratory scores and
match statistics. Defer source approval for prediction. Two seasons are a
short baseline, and historical feature availability and odds remain unresolved.

20/20 unique mappings from 77 catalogue entries. 40/60 probes accessible,
20/60 older seasons plan-blocked (403, no 404 counts), including four absent
from the catalogue. Of 9,197 returned rows, 9,187 passed finished status.
All had valid IDs, distinct within their cells. Ten other statuses excluded.
80/80 sampled fixtures had both scores, xG, shots and shots on target.
Direct xGA 0/80 on the tested key. No conflicting pairs found.
141 requests in the corrected run, 286 including initial and diagnostic runs.

## Protocol and rights · 11 December 2026

[Official guide](https://pitchapi.dev/docs) · [contract](https://pitchapi.dev/openapi.json) · [pricing](https://pitchapi.dev/pricing) · [terms](https://pitchapi.dev/terms) · [catalogue](https://pitchapi.dev/leagues)

Use HTTPS GET at https://api.pitchapi.dev/v1 with X-API-KEY. Free documents
15,000 requests/day (UTC reset), 600/min sustained, current and previous
seasons. Legacy entitlements can differ. Successful calls alone do not prove
the billing tier. Terms permit research and derivatives, impose no explicit
API response retention deadline and give no third-party ownership guarantee.
Export retention is separate. Here responses live only in runner memory.

Resolve /leagues by country_code and exact competition name alternatives.
Reject ambiguity. Recheck league.id and season on /leagues/{id}/matches
with status=played. Only status=finished qualifies. Sort unique valid id
values lexically and inspect at most two per cell. Check score_home and
score_away as nonnegative integers. Use /matches/{id}/stats only after
matching match_id. Require both home and away numeric values in a recognized
whole-match period. Zero counts. Missing or unrecognized fields do not.
Opposing xG could supply derived xGA, subject to definition checks.
This deterministic convenience sample cannot establish population coverage.

[Pricing](https://pitchapi.dev/pricing) excludes odds and the official contract
has no odds route. BTTS yes, no and historical quote timestamps are **not
offered** in that contract and **not tested** by API. time_utc is kickoff,
never evidence of quote time. Use scores only for labels. Exclude same-game
statistics from predictors. Prior-match inputs require evidence they were
available before the prediction cutoff. Require independently licensed,
timestamped pre-cutoff quotes before any market benchmark.

## Evidence and reading the table

[Connection](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48884528708) succeeded on main.
[Initial probe](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48885743350)
used 141 calls. Its title matching gave false negatives.
[A four-call diagnostic](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48886013839)
identified duplicate entries. Use only the
[corrected run](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48886109326)
for the matrix. Five offline tests passed locally and on Actions.

Listed indicates catalogue membership (1 = yes). Played counts all returned
rows before checking status. Valid and distinct IDs are within finished
rows per cell. Sample is the denominator for every field count from Scores
through Direct xGA. Stats counts returned responses. Full period counts
recognized periods. Conflicts counts metric groups with disagreeing pairs.
Exact keys tested are expected_goals, total_shots, ShotsOnTarget and
expected_goals_against. Direct xGA covers only that candidate key. A zero
means no usable pair under that rule. NT means untested. Dashes exclude
unavailable cells from all field denominators.

| League | Season | Listed | Played | Finished | Valid IDs | Distinct IDs | Sample | Scores | Stats | Full period | xG pair | Shots | On target | Direct xGA | Conflicts |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Premier League | 2026/2027 | 1 | 140 | 140 | 140 | 140 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Premier League | 2025/2026 | 1 | 380 | 380 | 380 | 380 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Premier League | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Championship | 2026/2027 | 1 | 241 | 241 | 241 | 241 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Championship | 2025/2026 | 1 | 560 | 555 | 555 | 555 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Championship | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Bundesliga DE | 2026/2027 | 1 | 109 | 109 | 109 | 109 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Bundesliga DE | 2025/2026 | 1 | 306 | 306 | 306 | 306 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Bundesliga DE | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| 2. Bundesliga | 2026/2027 | 1 | 119 | 119 | 119 | 119 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| 2. Bundesliga | 2025/2026 | 1 | 306 | 306 | 306 | 306 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| 2. Bundesliga | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| La Liga | 2026/2027 | 1 | 153 | 153 | 153 | 153 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| La Liga | 2025/2026 | 1 | 380 | 380 | 380 | 380 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| La Liga | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Segunda División | 2026/2027 | 1 | 187 | 187 | 187 | 187 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Segunda División | 2025/2026 | 1 | 466 | 466 | 466 | 466 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Segunda División | 2024/2025 | 0 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Ligue 1 | 2026/2027 | 1 | 118 | 118 | 118 | 118 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Ligue 1 | 2025/2026 | 1 | 306 | 306 | 306 | 306 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Ligue 1 | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Ligue 2 | 2026/2027 | 1 | 121 | 121 | 121 | 121 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Ligue 2 | 2025/2026 | 1 | 306 | 304 | 304 | 304 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Ligue 2 | 2024/2025 | 0 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Serie A | 2026/2027 | 1 | 141 | 141 | 141 | 141 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Serie A | 2025/2026 | 1 | 380 | 380 | 380 | 380 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Serie A | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Serie B | 2026/2027 | 1 | 160 | 160 | 160 | 160 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Serie B | 2025/2026 | 1 | 390 | 390 | 390 | 390 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Serie B | 2024/2025 | 0 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Eredivisie | 2026/2027 | 1 | 134 | 134 | 134 | 134 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Eredivisie | 2025/2026 | 1 | 309 | 309 | 309 | 309 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Eredivisie | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Belgium Pro League | 2026/2027 | 1 | 118 | 118 | 118 | 118 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Belgium Pro League | 2025/2026 | 1 | 313 | 313 | 313 | 313 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Belgium Pro League | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Primeira Liga | 2026/2027 | 1 | 108 | 108 | 108 | 108 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Primeira Liga | 2025/2026 | 1 | 306 | 306 | 306 | 306 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Primeira Liga | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Süper Lig | 2026/2027 | 1 | 127 | 127 | 127 | 127 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Süper Lig | 2025/2026 | 1 | 306 | 306 | 306 | 306 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Süper Lig | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Superliga DK | 2026/2027 | 1 | 102 | 102 | 102 | 102 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Superliga DK | 2025/2026 | 1 | 191 | 191 | 191 | 191 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Superliga DK | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Eliteserien | 2026 | 1 | 192 | 192 | 192 | 192 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Eliteserien | 2025 | 1 | 240 | 239 | 239 | 239 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Eliteserien | 2024 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Bundesliga AT | 2026/2027 | 1 | 91 | 91 | 91 | 91 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Bundesliga AT | 2025/2026 | 1 | 195 | 195 | 195 | 195 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Bundesliga AT | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Super League CH | 2026/2027 | 1 | 96 | 96 | 96 | 96 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Super League CH | 2025/2026 | 1 | 229 | 228 | 228 | 228 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Super League CH | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| Ekstraklasa | 2026/2027 | 1 | 153 | 153 | 153 | 153 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Ekstraklasa | 2025/2026 | 1 | 306 | 306 | 306 | 306 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| Ekstraklasa | 2024/2025 | 0 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
| First League CZ | 2026/2027 | 1 | 136 | 136 | 136 | 136 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| First League CZ | 2025/2026 | 1 | 276 | 275 | 275 | 275 | 2 | 2 | 2 | 2 | 2 | 2 | 2 | 0 | 0 |
| First League CZ | 2024/2025 | 1 | Unavailable | — | — | — | — | — | — | — | — | — | — | — | — |
