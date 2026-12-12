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

## 14:11 TSİ — independent source coverage and identity review
Read-only tests of a league-scoped, evidence-backed alias projection show
that one Serie B club's provider IDs divide 16 completed current-season
matches into 11 and 5. Canonicalizing those two IDs without changing raw
records yields all 9,188 distinct historical matchup groups and 224
upcoming matchup groups (226 raw rows, two excess duplicate rows). No
canonical self-matches or score conflicts. The canonical projection must
store reviewed provider aliases with league and valid dates, source URL,
review timestamp; use exact identifiers privately, not fuzzy merges.
Group by league/season/UTC kickoff/ordered canonical teams, preserve every
source ID and count; with conflicting score or ambiguous schedule park the
whole group. For reviewed duplicate upcoming groups show one matchup,
preserve both IDs for provenance, never silently delete. Version and freeze
the identity map before modeling. This is a read-only proof, not yet an
applied DB view or updated UAT.

### Completed-season coverage
For the 20 preceding seasons, audit distinct ordered home-away pair slots
against each roster's round-robin expectation; additional playoff or split
round meetings are not duplicates. 17 leagues had all expected pair slots.
Three leagues had five missing slots in total: Denmark 2, France Ligue 2
2, Norway 1. This is a coverage signal, not automatic permission to insert.
Authoritative sources establish three played matches and two interrupted/
administratively settled contests. The latter should be accounted for
separately and excluded from standard 90-minute training and BTTS grading.
Use source-specific fixture identity and verified kickoff/score, distinguish
publication and capture time, do not manufacture provider IDs or scores
and do not present administrative scores as played events.

Evidence for the three played matches:
- [Norwegian league official match](https://www.eliteserien.no/import/tournament/eliteserien-2025/season/fotballsesongen-2025/match/round-29-valerenga-x-kristiansund).
- [Danish club official report](https://brondby.com/nyheder/herrer/2025/juli/sejr-i-saesonpremieren-mod-silkeborg-if).
- [Danish club official match](https://fck.dk/en/kamp/08-02-26/fc-midtjylland-fc-kobenhavn).

Evidence for two interrupted/administratively resolved cases:
- [LFP 22 Dec 2025 disciplinary ruling](https://www.lfp.fr/article/commission-de-discipline-les-decisions-du-22-decembre-2025).
- [LFP 13 May 2026 ruling](https://www.lfp.fr/article/commission-de-discipline-les-decisions-du-13-mai-2026).

Next: reconcile against source league-season endpoint and reason flags,
try exact documented match lookup for the three played fixtures within
budget. If unavailable, use separately attributable authoritative
source data with rights and identity verified, or explicit coverage gap.
Do not classify the 9,188 raw score rows as complete real-world history.
The current Norwegian season also warrants a separate cutoff-based
official calendar coverage comparison. No new API calls or production
writes during this independent review.

## Private v6 and sample reconciliation

12 December 2026. This section supersedes the earlier checkpoint.
No historical import was repeated. New private migrations only.

| Recorded version | Purpose |
|---|---|
| 20261212111918 | Date and league scoped evidence, source ID arrays, canonical view |
| 20261212112126 | Equivalent keyed joins for conflict checks |
| 20261212112441 | Non-login writer, allowlist and receipt-bound paired stats |
| 20261212112623 | Three ordered missing pair checks, read-only to the sample role |

### FGA-012 and FGA-013

One reviewed Serie B mapping applies from August 2026 through June 2027.
The private DB stores the exact identifiers, both official links above and
review time. Ordered canonical teams, league, season, provider and UTC kickoff
define the group. Fail closed on self-matches, score differences, unreviewed
duplication or multiple same-day assignments. Always filter quarantined rows
out of research. Version and freeze the map before any training. The current
view targets this calendar window only. Preserve 9,188 finished groups,
226 calendar source rows and 224 upcoming groups. Zero quarantined groups
under this check. Broader identity certification remains open.

The [official Norway results](https://www.eliteserien.no/resultater) through
6 December contain 232 played entries, versus 192 provider finals in 2026.
July has 27 versus zero, August 28 versus 15. Other monthly counts agree.
This is a count comparison. Reconcile exact fixture identities before any
backfill. [Schedule](https://www.eliteserien.no/terminliste) shows eight
remaining round 30 entries for 13 December.

Three documented date lookups with status=all checked the private ordered
league/team gap set for 22 Nov 2025, 20 July 2025 and 8 Feb 2026.
One Norwegian candidate did not meet final ID/status/score requirements.
Neither Danish date returned a matching ordered pair. All three remain
missing. Keep the two administrative cases separate from training and
grading. No substitute source ingested without verified rights.

### UAT evidence

Private source 39285029350224d949da35e4cc873142b2b496bc, deployment
appgdep_6b1d2ef125548191925c9afe02596fef succeeded. One owner, no other
users, groups, editors or external visitors. Anonymous root and five assets
401 before and after, source 401 after. Browser reached sign-in. Signed-in
v6 review remains pending. Results assets unchanged. UTC dates 12–19 now
show 71, 70, 11, 0, 1, 1, 11, 59 matchups. Snapshot 10:16 UTC.

Private build uses research_form.sql with the receipt for each day,
including the empty day. Descriptive same-league finals played before the
calendar cutoff, home side at home and away side away, across seasons.
Data was assembled later and is not a point-in-time backtest. Never
substitute kickoff for observation time. Local Playwright at 390 and
1440 px passed 147 results and 168 schedule selections per width, exact
team order, TSİ rollover, keyboard-expanded venue samples, goals, BTTS,
empty day and overflow checks. Model and quote fields unavailable.

### FGA-014

Select the earliest eligible single-source final per season, tie-break by
fixture ID, for England Premier League, Serie A and Eredivisie across both
seasons. [First job](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48968707773)
stopped with ValueError after one call and zero inserts. The original code
rejected repeated keys. The precise error was not logged. Require consensus
across groups and reject conflicting values. The [corrected job](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48968841688)
at c5da49bb2a817e7483b6c14e370f70947833abcb passed 24 Python tests,
three gap checks and six detail requests. Ten total requests including
the stopped attempt. Last reported balance 14,848. Endpoint v4 closed
with JWT enforcement. Invalid and anonymous probes both 401.

One receipt, six distinct matched final IDs and twelve sides verified
with paired full-period xG, shots and on-target counts. All six passed
shot bounds and opposite-side xGA equality. Derived xGA only. The earlier
discovery reported zero direct xGA pairs. Observation timestamps
11:29:25–11:29:27 UTC are postgame. Exclude from earlier predictions.
No general completeness inference from six matches.

Local PostgreSQL 17.12 tested date scope, collision quarantine, reviewed
grouping, RLS/grants, out-of-scope rejection, nulls, zero, shot bounds and
duplicate prevention. Signed JWT and payload tests and Deno check passed.
19 private tables with forced RLS and no anonymous or authenticated client
grants. Security and performance advisors returned no warnings or errors.
Informational findings include deny-all RLS and unindexed foreign keys.

Next proposal only. Recheck eligible IDs after gap reconciliation. At most
9,182 current unsampled IDs, one call each if supported. The last nominal
headroom above 1,500 was 13,348, not a future allowance. Start with a
separately reviewed stratified batch of up to 40 unsampled fixtures, one
per league-season. Record missing, incomplete and conflicting metrics by
cell and validate receipt counts before considering batches of 100.
Use a fresh manifest and least-privilege writer, skip prior receipts, stay
below four requests/second, stop on quota drift, stale dates, earliest reset,
403 or 429. No bulk authorization, unattended schedule or workflow left active.

### FGA-015

The [targeted study](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48968054747)
confirmed Free with 91 remaining. The first league/date/season fixture
request for 2026 returned HTTP 200 with a plan/season error naming 2022
and 2024. Stopped before the targeted bet 8 query. Two calls, 14 of 25
attempts across studies. No rate-limit denial established. An earlier
date-only result does not prove explicit season entitlement. No workaround,
new quotes, odds writes or publication. Current scoped coverage and
[licensing](https://www.api-football.com/terms) remain unresolved.

## Stratified reconciliation · 12 December 2026

FGA-014 completed the expanded sample, FGA-012 has open coverage issues
and FGA-015 remains on hold. Owner independently verified signed-in v6,
including a single reviewed card and venue form with partial samples.
No new Site release or historical score intake in this pass.

### FGA-014 · Coverage and provenance

[One-time job 48970951472](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48970951472)
ran revision 0cddad0cbc2f9cbdf75dad73bf72eb234a3b9b5f. Migration
20261212115100 added the private strata ledger and restricted writer.
The [one-use manifest query](../tests/strata_manifest.sql) required
9,182 eligible fixtures, zero prior strata jobs, no existing stats or
six-match scope overlap and 40 distinct cells. Selection was the lower
median by kickoff and fixture ID within each cell, without using outcomes.
The immutable runner pins the ordered identity digest and checks each
returned match ID and both team IDs. Source data never entered GitHub
logs or artifacts. Only a signed job could read the selection or submit
one atomic receipt. Endpoint fga-strata v2 is closed, JWT enforced.
Anonymous and invalid bearer checks returned 401 before and after.

| Full-match metric | New paired fixtures | Missing | Incomplete | Conflicting |
|---|---:|---:|---:|---:|
| xG | 39 | 1 | 0 | 0 |
| Shots | 40 | 0 | 0 | 0 |
| On target | 40 | 0 | 0 | 0 |
| Direct xGA | 0 | 40 | 0 | 0 |

Private flags P/M/I/C describe paired, missing, incomplete and conflict
in column order above. All 40 responses repeated at least one field.
Accept repeated pairs only on numeric agreement. The Czech 1. Liga
2026/27 sample retained null xG and xGA for both sides. Other xGA
values derive exclusively from opposing xG. The 40 observations span
11:52:39–11:53:02 UTC on 12 December, strictly after kickoff. They are
postgame research data. Never treat them as available for the match
being predicted. Historical backtests require evidence of feature
availability before each prediction cutoff.

[Receipt checks](../tests/strata_reconcile.sql) verified 40 matched
fixtures and 80 sides, full shot ordering, opposite xG and timestamps.
Together with the pilot the DB has 46 fixtures, 92 sides, 90 xG values
and 90 derived xGA values. One sample per cell does not establish league
coverage. Twenty-five Python tests passed locally and in CI. Local
Postgres 17.12 passed rollback, foreign-scope, replay, null, zero,
shot consistency and grant checks. Signed token and payload checks and
Deno type check passed. All 21 private tables force RLS with no anon or
authenticated table grants.

The first of 40 detail requests confirmed 14,847 remaining from 15,000
and a 47,240-second countdown. Last reported 14,808. No retries.
The earlier of reported reset and UTC midnight governed. No future
credits assumed. The nominal balance above reserve was 13,308.

**Proposal for review only.** 9,142 remaining finals before further
quality exclusions. Freeze a fresh, non-overlapping 100-fixture manifest
after excluding disputed times, administrative outcomes and unresolved
identities. Take two per eligible cell and distribute 20 extra slots by
unsampled volume with a documented tie-break. Keep a new disabled-by-default
writer and signed scope, small atomic receipts, duplicate rejection,
a fresh server quota check inside the cap and the 1,500 reserve. Stop
on ambiguous identity, quota drift, stale clocks, errors or denials.
Reconcile observed, paired, missing, incomplete and conflict denominators
by cell and side, repeated fields, shot bounds, timestamps, source and
run before further expansion. No such batch was started.

### FGA-012 · Exact Norway set comparison

The [official results](https://www.eliteserien.no/resultater) marked 232
distinct match IDs played through 6 December. [Audit](../research/norway.py)
compared the transient source with a [private query](../research/norway.sql).
It parsed Europe/Oslo times into UTC, checked both displayed final score
representations and required one-to-one ordered pairs. All 16 team
crosswalks had at least 19 independent unique kickoff, score and role
anchors with zero contradictory mappings. All 192 stored pairs mapped
to official entries and scores agreed for all 192. Two provider kickoffs
were later by 35 and 120 minutes. Flag these for review before time-sensitive
modeling. No source timestamps were overwritten.

The exact set difference contains 40 distinct played match IDs, 27 in
July and 13 in August. Rounds 2, 11, 13, 14, 15, 16 and 17 contributed
1, 1, 8, 8, 7, 8 and 7 respectively. No simultaneous club assignments
within this set. SHA-256 of newline-joined lexically sorted official IDs
without a trailing newline is
`60573a75e1f91c0ca2cc8c097ff2e144bf026ae57d5dbc466c1a0b84297769c3`.
This fingerprint identifies the set without distributing the rows.
The result establishes absence from the stored extract. No new provider
lookup was made for these fixtures.

The [league terms](https://www.eliteserien.no/vilkar-og-betingelser)
restrict copying, retention and redistribution. No permanent official
fixture list, score import or alias write. Do not archive the page.
After rights clearance only, review each official ID and match link,
club identity, round, final status, score, UTC kickoff, source publication
time if known and capture time. Use a separate provider namespace,
source-specific unique ID, evidence and rights scope. Anti-join against
canonical fixtures before insertion and whenever PitchAPI later fills a
gap. Quarantine any mismatch, never manufacture a PitchAPI identity.
The three earlier played gaps remain separate. The two administrative
cases stay excluded from 90-minute training and grading. No repeated lookup.

[Other league screen](../tests/season_signal.sql) reconfirmed 17/20 prior
seasons with all ordered pair slots and the five earlier gaps. Only Norway
had a current internal gap of at least 21 days (76 days). All 20 had a
final within 14 days of 12 December. Breaks, split rounds and future games
limit these signals. No claim of complete real-world coverage.

## Panel of 100 · 12 December 2026

[Run 48974998409](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48974998409)
used 550ed3d09530818f9c1da19c3dd5510f879917cd. Only the new
20261212123535 panel migration was applied to the football project.
[Selection](../tests/panel_manifest.sql) screened 9,142 remaining finals.
Exclude all earlier scopes, known quarantines and multi-source groups.
Two evenly spaced ranks in each smaller cell, three in each of the 20
largest cells, ordered by kickoff then ID, with league and season as size
tie-breakers. This gave 41 current and 59 preceding-season finals. Two
Norway 2026 selections each matched a unique official UTC kickoff and
score in a transient check. No official data retained or new gap lookup.
Selection was blind to outcomes and metric availability. No claim of
official certification across the rest of the sample.

The restricted writer used a frozen ordered digest, signed SHA/ref/workflow
and body, and verified the match and both participant IDs. First detail
response reported 14,807 remaining of 15,000, reset 44,592 seconds.
All 100 requests completed, no retry, last balance 14,708. Minimum 350 ms
between requests, a 1,500 reserve, dated clock and earliest-reset guard.
Endpoint fga-panel v2 is closed, JWT enforced. Both anonymous and invalid
token checks returned 401 before and after. The one-time workflow and
trigger ref were retired. Checkout emitted a Node runtime deprecation
warning. Review a newer pinned checkout before any later job.

[Receipt audit](../tests/panel_reconcile.sql) verified one atomic receipt,
100 quality entries across all 40 cells and 200 sides. No overlap with
the 46 earlier finals. All 100 full-match responses had paired xG, shots
and shots on target. Direct xGA 0/100. All had repeated keys with agreement
on normalized values. No incomplete or conflicting pairs. Observed
12:36:47–12:37:41 UTC. Never backdate availability to kickoff.

| Verified metric | New batch | Cumulative |
|---|---:|---:|
| Finals with paired observations | 100 | 146 |
| Team sides | 200 | 292 |
| Paired xG | 100 | 145 |
| Paired shots and shots on target | 100 | 146 |
| Derived xGA from opponent xG | 100 | 145 |
| Direct xGA | 0 | 0 |

9,188 final rows, 226 schedule rows and 48 intake cells were unchanged.
The Czech missing pair stays null. Twenty-three forced-RLS tables, no
anonymous/authenticated client table access. Security and performance
advisors had no warning or error. PostgreSQL 17.12 rollback tests covered
out-of-scope IDs, replay, rejected shot counts, nullable coverage and grants.
26 Python tests passed in CI, 36 locally after offline adapter and mask
work. Node signed identity and payload checks and Deno check passed.

Private v7 source 70ea675479b16db2bbd4b1850e52af56c14d8acd, deployment
appgdep_6b1d408290ec819186052715526a2b73 succeeded at the same URL.
Data Health only. Results, calendar, form and fixture timestamps unchanged.
One owner, no other audience. Anonymous root and all assets returned 401
before and after, source 401 after. Local private browser regression
passed at 390 and 1440 px, including health denominators, 147 result
selections and 168 calendar selections per width. Signed-in v7 pending.

### Next gate · No bulk job

9,042 remaining before exclusions. Nominal headroom at last observation
was 13,208 above reserve. No assumption that this balance will persist.
Propose a second independent 100, then at most 5 reviewed receipts of 100
per manual tranche. A reusable batch-scoped ledger must replace adding
one-off roles and tables before expansion. Freeze eligible single-source
IDs, exclude consumed IDs even when all fields were missing and hold
administrative outcomes, unresolved times and identity disputes. Reconcile
receipt, SHA, row and per-cell coverage before each next tranche. Stop on
quota/clock uncertainty, transport errors, denial, conflicts or unexpected
identity. Review new missingness before expanding. No automatic reruns.

### FGA-012 · Permitted-source decision

* [PitchAPI terms](https://pitchapi.dev/terms) permit internal research on
  returned data. [League documentation](https://pitchapi.dev/docs/leagues)
  covers calendar-year seasons. A future documented correction or licensed
  source with an exact crosswalk would justify a new review. No repeated
  failed lookups or guessed provider IDs.
* [OpenFootball Europe](https://github.com/openfootball/europe) offers
  public-domain data under CC0. The [Norway directory](https://github.com/openfootball/europe/tree/master/norway)
  reviewed here stopped at 2025. It cannot currently fill the 2026 gap.
* [Football-Data Norway](https://www.football-data.co.uk/norway.php)
  advertises a free file updated 8 December for quantitative spreadsheet
  testing. Its landing page does not establish a reusable DB or Site
  license, or exact kickoff, ID and status completeness. No file imported.
* The [official restrictions](https://www.eliteserien.no/vilkar-og-betingelser)
  still preclude treating the transient comparison as an ingestion license.
  Keep the 40 missing, two time conflicts, three earlier played gaps and
  two administrative cases separate. No official-source rows added.
