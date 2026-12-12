# Sprint 1 checkpoint — 12 December 2026

## FGA-012: historical score intake
The prior review branch was interrupted by the coding quota after the last
ten historical cells completed. The independently verified GitHub
[import run](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48963872337)
succeeded at immutable revision 0cfde7cf0663efb8b62b4fbfcdb5825e0a521418.
17 Python tests passed, all ten cell receipts committed; 2,668 inserted,
zero matched, corrections, unknown teams or missing scores, three excluded
source rows. Six additional statistics probes completed. Total 17 PitchAPI
requests, reported remaining 14,858. The temporary cells endpoint is now
deny-only with JWT verification enabled. Do not replay the import.

Read-only database verification: 40/40 league-season combinations, 9,188
finished provider fixture IDs, 393 team records, 20 leagues, 48 cell receipts
including eight calendar snapshots. The previous 9,187 was an earlier
discovery count. 9,188 is not an assertion that every fixture identity is
externally certified.

## FGA-013: calendar identity check
The owner-only v5 review contained 226 upcoming provider fixture records.
The read-only [fixture identity gate](../tests/fixture_identity_audit.sql)
returned 0 flagged finished rows and 4 flagged upcoming rows (222 pass this
specific check). Two simultaneous appearances are aliases of the same club.
[Official league calendar](https://www.legab.it/seriebkt/calendario/2026-2027/stagione-regolare/lr-vicenza)
and [club announcement](https://www.lrvicenza.net/ufficializzato-il-calendario-di-serie-bkt-2026-2027/)
confirm the duplicated matchups. No source rows were changed. Until canonical
identity mappings are reviewed and applied, flag all four candidates and
exclude them from research/predictions; do not silently collapse or delete.
Check wider overlaps and aliases before declaring all historical identities
clean. Preserve raw source IDs and evidence on the private DB.

## FGA-014: six detail probes
All six requests succeeded. No detailed statistics were persisted. Do not
represent a sample as full coverage; confirm source fields/meaning and plan
bounded versioned stats ingestion after quality checks.

## FGA-015: odds discovery
[Second free-account probe](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48963800640)
confirmed active Free at 100 daily requests, then returned a current-date
fixture list (70 upcoming, 18 target leagues). Daily quota headers changed
from 97 to 95 to 96 across responses. The local strictly-decreasing guard
stopped on the third call. No documented rate-limit denial and no odds
quotes were retrieved. Do not assume a reset, extra credit, or plan upgrade.
Reconcile against status, use a conservative locally debited ceiling and
the minimum observed remaining, continue only within original 25-call
budget and documented per-minute limit. No odds DB writes until actual
prematch paired market coverage and licensing are verified.

## Frontend / research roadmap
Sprint 6: FGA-UI-001 Game Center redesign, date/league filters, real
fixtures and source freshness; FGA-UI-002 match detail card with home/away
last-5/10 form, BTTS rates, goals, xG only with valid samples; FGA-UI-003 BTTS
Board with separate model probabilities, model disagreement and market
probability only after verified paired quotes. Sprint 7: FGA-DSS-001
rank up to five daily fixtures by calibrated out-of-sample probability
after data/reliability gates, warn on disagreement or insufficient sample,
do not force count, do not confuse high probability and market value.
Poisson, Dixon-Coles, xG, logistic regression and gradient boosting must
earn eligibility through time-ordered tests and comparable Brier/calibration.
Model fields remain unavailable until validated. No production or main
merge before owner UAT approval. All football resources remain separate
from NBA.

### GitHub fallback validation (13:48–13:49 TSİ)
[Run 48965113007](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48965113007)
executed five passing quota tests and a bounded live probe. Actual Free
account and 2026 fixtures verified: 70 upcoming today and 71 tomorrow in
18 target leagues each. First odds page returned three matched, complete
Yes/No, pre-kickoff quotes in one league. This proves market access only,
not broad coverage; 63 worldwide pages on that date make a full unfiltered
scan inefficient. On page 2 the reported daily balance rose from 91 to 94,
outside the tested one-credit discrepancy; the guard stopped after five
more calls (12 estimated total attempts across the three studies, not
provider billing). No odds were persisted; no raw odds in repository.
Do not retry this study. A targeted league/market strategy, accounting of
actual status and conservative local budget, and sample validation with
future pre-match data are next. The transient workflow was removed after
completion. There is no recurring run.
