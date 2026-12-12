# Sprint 1 · Football data preparation

## FGA-009 and FGA-010 · Verified first import

The owner authorized a manual import of finished fixtures from 5 through
11 December 2026, using UTC kickoff dates. The private football project
was verified by immutable ref, name, region and healthy status before use.
Migration 20261212091651 (week) extends 20261212062305 with a private
receipt table, a restricted role and a transaction function.
Do not replay either migration. The project contains no public result API.

- [First attempt](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48956847317)
  passed signed authentication but returned 503. Zero rows and receipts
  persisted. A disposable Postgres.js test reproduced double JSON encoding.
  Explicit text then JSONB conversion preserved the object. The new signed
  preflight also checked the transaction role, binding and execute grant.
- [Successful retry](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48957051503)
  on d962b894879043c281179e0b5deaa66a9db37c05 returned 204 then 201.
  Each attempt used one catalogue and 20 league-season requests, capped
  at 21. The accepted batch was observed 12 December at 09:20:01 UTC.
  This is collection time, not pregame availability.
- The [read-only audit](../tests/week_audit.sql) confirmed 191 distinct
  finished fixtures, 20 leagues, 307 team records in the project, one
  successful receipt and no invalid dates, scores or BTTS labels. All
  fixtures join the same run. No individual data was committed here.
  No stats, odds or predictions were imported.

| UTC date | Finished | KG VAR | KG YOK |
|---|---:|---:|---:|
| 5 Dec | 75 | 48 | 27 |
| 6 Dec | 61 | 34 | 27 |
| 7 Dec | 10 | 7 | 3 |
| 8 Dec | 13 | 8 | 5 |
| 9 Dec | 13 | 4 | 9 |
| 10 Dec | 0 | 0 | 0 |
| 11 Dec | 19 | 13 | 6 |
| Total | 191 | 114 | 77 |

The 18 previously displayed on 11 December came from an earlier provider-date
aggregate. Both the time and date basis changed. The exact cause of the
difference was not established.

### Authentication and shutdown

The operator explicitly created the reviewed run ref once. No PR trigger,
schedule, generic dispatch, write token or persistent runner credential.
GitHub issued a short-lived OIDC token for the exact endpoint plus SHA-256
of the request. The handler checked the GitHub JWKS, RS256, issuer, exact
audience, token timing, owner and repo IDs, actor, hosted runner, event,
first attempt, ref, workflow path and both commit claims. The deployed pin
was the complete immutable SHA above. The source default is disabled.
This enforced the reviewed revision independently of mutable branch names.
GitHub branch protection settings were not modified.

Only the submit step received the existing provider key. HTTPS requests
do not follow redirects. The signed empty probe could not write. A signed
submission had to pass size, scope, ID, team, final status, date, score
and count checks. Database receipts uniquely bind token and run. Duplicate
tokens fail, and a fresh valid run may reuse identical source rows without
duplicating fixtures. Conflicting records cause atomic rollback. Unknown
or ambiguous mapping fails closed. Zero goals are valid. KG VAR is true
only for two positive final scores.

The Edge function used its built-in server DB connection. The transaction
switched to NOLOGIN, NOBYPASSRLS fga_import with provider-scoped SELECT
and INSERT only on seven relevant tables. No additional stored credentials.
No browser DB access. All 14 tables force RLS. Anonymous, authenticated
and service roles had no effective table access in these schemas. Zero
warning-or-higher issues reported at review. Anonymous and invalid requests
returned 401 before import. After success the function was replaced with
[deny-only code](../supabase/functions/fga-week/closed.ts), version 3 with
platform JWT verification enabled. Both checks again returned 401.
The role has no direct login. Future imports require new reviewed code,
authorization and an explicit pinned deployment.

[Supabase authentication](https://supabase.com/docs/guides/functions/auth)
· [Server connection](https://supabase.com/docs/guides/functions/connect-to-postgres)
· [RLS](https://supabase.com/docs/guides/database/postgres/row-level-security)
· [GitHub OIDC](https://docs.github.com/en/actions/reference/security/oidc)
· [Provider terms](https://pitchapi.dev/terms)

## FGA-011 · Owner-only snapshot

Site version 3 was published against the same private source repository.
Private source revision faf2c9399710bed06732ae6857469110b604aee2 matched the
saved version. The service-reported archive hash differed from the local
tar digest, so hosted byte equality is unconfirmed. The sign-in screen
blocked authenticated browser inspection. Owner acceptance remains open.

The owner connector read only the successful batch from the football DB.
The private packaging step checked fixture ID uniqueness, country and
competition mapping, final pairs and generated labels. The build retained
only UTC date, league index, team names and scores. KG labels and all day
totals are derived in the browser. Earlier discovery aggregates are
separately labeled. No stored secrets or raw payloads. Anonymous checks
before and after publication returned 401 for the source repository,
root and all five static files. The audience contained only the owner.

Local Chromium tests rendered the actual private distribution at 390×950
and 1440×950. At each size all seven dates times 21 selections (all
leagues plus each league) matched every expected name, score, league,
label and subtotal. Checks included keyboard dates, empty states, search,
Data Health, Model Lab, page errors and horizontal overflow. The tests
run offline with no screenshots or row logs.

### Test commands

Use Node 24, Python 3.12, Docker and a local Chromium with Playwright.
From the repo root run these on a clean checkout.

```sh
npm ci --ignore-scripts
npm test
python3 -B -m unittest
bash tests/postgres.sh
bash tests/client.sh
```

Nine Python tests, signed positive and negative OIDC cases, invalid
payload cases, Deno type check and isolated PostgreSQL 17.12 suites passed.
The SQL tests simulate conflicting retries, replay, UTC limits, BTTS,
RLS and transaction rollback. No synthetic tests ran in the hosted DB.
The private browser suite requires the owner-only build and accepts its
directory as the argument to tests/browser_week.py. Never run private
packaging or browser validation in public CI.

## FGA-012 · Original historical intake plan

1. Confirm owner approval, the Free allowance and same-day consumption
   immediately before starting. Prior discovery returned 40 accessible
   league-seasons. Request 2026/27 and 2025/26 using the provider's long
   season labels, or 2026 and 2025 for Norway. Verify catalogue membership
   and exact IDs again. The current year is partial.
2. Start with one catalogue call. Read X-Quota-Remaining and reset headers
   in memory. Stop if absent or inconsistent. Reserve at least 500 calls
   or 10% of the daily allowance, whichever is larger. Spend at most 41
   requests in the first pass, including catalogue, pagination and retries.
   Move unfinished cells to the next approved batch. Stop on 403 or 429.
   Stay below 4 requests/second and honor stricter provider headers.
3. Review a replacement window validator and per-cell transaction first.
   Do not relax the existing pinned week. Verify a single cell, then expand
   using separate receipts. Compare overlaps with these 191. Quarantine
   corrections, unresolved identities and missing scores. Reconcile by UTC
   day and competition. Keep historical imports out of the UAT bundle.
4. Treat stats as a separate decision. The discovery baseline of 9,187
   finished fixtures implies up to roughly that many extra detail calls
   before pagination or retries. Sample first, cap each approved batch by
   observed remaining budget and measure field coverage. Preserve nulls.
   The provider does not document BTTS odds. A separate licensed source
   with verified quote timestamps is required. Never infer pregame data
   from final outcomes. No schedule or purchase is part of this plan.

## December 12 checkpoint

### FGA-012 · Quota blocked

[Run 48958749811](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48958749811)
at ea5b7b4f512cdd9381727abbfbd3344df39985d5 failed after signed
preflight returned 204. One catalogue attempt, no validated remaining
balance or reset, no retry. Same-day consumption is unknown. The run
does not distinguish transport failure from invalid quota metadata.
Later diagnostics report field names or failed checks only. Do not infer
a rate-limit response. A diagnostic-only request needs separate approval.

Only migration 20261212093751 (cells) was applied. The filename reflects
the recorded remote version. No earlier migration was reapplied remotely.
The temporary function is closed (deny-only v2). Anonymous and invalid
bearer probes returned 401. Read-only checks found 16 forced-RLS tables,
no anonymous or authenticated client access and no advisor warnings or
errors. Zero new receipts, schedules or stats. The baseline remains 191
distinct finals across 5–11 December UTC, 307 teams and 20 leagues.
No new fixtures or duplicates. All 40 target cells remain unverified this
pass, including both Norwegian calendar years. No live overlap, correction,
missing-score or retry evidence. The prior 9,187 is a discovery count only.

Before another run review the exact UTC window, date lock and new SHA.
Require the documented 15,000 limit, decreasing balance and reset seconds
consistent with UTC midnight. Reserve 1,500. Stop on any HTTP error,
pagination or uncertainty. History gets at most 41 requests including
catalogue, no retries, 350 ms minimum spacing. Confirm Championship overlap
before the other 39 single-transaction receipts. Reconcile receipt flags,
unique provider IDs, final scores and UTC day/league totals before publishing.
Do not replay the old ref or reuse an expired date lock.

### FGA-013 · Owner-only calendar

[PitchAPI schedule](https://pitchapi.dev/docs/schedule) defaults to played.
Use GET /v1/date/{UTC-date}?status=upcoming for each day, not the mixed
all feed. After history, require fresh headroom for eight calls above
reserve. Keep nonfinal observations separate from results, with no scores
or BTTS. Only project confirmed day receipts and scoped fixtures into the
private build. Use UTC grouping and Europe/Istanbul for local kickoff dates.
A zero requires a successful receipt. No schedule calls were made.

Owner-only v4 source 9ce7fdba84dd6e24e5b921e5cfb7499914894eb3 retained
the v3 results and counts unchanged. Anonymous root and assets returned
401 before and after publication. Hosted browser required login. Owner
verified v3, signed-in v4 still pending. Local private build passed
tests/browser_week.py at 390 and 1440 px, 191 scores, 147 date/league
selections per width, eight unverified upcoming dates, TSİ rollover and
overflow checks. Future rows could not be verified against live data.

Local checks passed with 12 Python unit tests, npm test (signed identity
and payload scope), Deno type checking and tests/postgres.sh on disposable
PostgreSQL 17.12 including replay, overlap, correction protection, schedule
validation and permissions. Local tests do not establish provider access.

### FGA-014 · Statistics sample pending

After history and calendar, budget six additional detail calls above
reserve. Select one deterministic fixture per season for England Premier
League, Italy Serie B and Norway Eliteserien. Report paired xG, direct
xGA, shots and shots on target against actual responses, preserving zero
and null. No new sample ran. Compare with earlier discovery before deciding
whether to expand. Estimate calls from distinct missing details and measured
pagination, split by daily headroom and never use final stats as pregame
observations. No bulk detail import.

### FGA-015 · Odds

[Source and matching study](Odds.md). No keys created or odds requests made.

## FGA-012 and FGA-013 · Single diagnostic follow-up

[Diagnostic 48961000251](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48961000251)
at 76e6aa798a812983cbf6487365a50894c12dd718 made one GET /v1/leagues.
HTTP 200, no exception. No body read, retry, OIDC write token or DB endpoint.
The temporary workflow was retired. Two of 41 first-pass attempts are
accounted for including the earlier attempt. The remaining 39 are on hold.

| Observation | Value |
|---|---|
| Server Date | 2026-12-12 10:03:15 UTC |
| Daily limit / remaining | 15,000 / 14,914 |
| Implied usage in provider window | 86 |
| Reset countdown | 53,804 seconds |
| Seconds to UTC midnight | 50,205 |
| Implied reset | 2026-12-13 00:59:59 UTC |

[Docs](https://pitchapi.dev/docs) identify the three quota headers.
[OpenAPI](https://pitchapi.dev/openapi.json) defines remaining against the
current UTC day and reset in seconds. The 3,599-second discrepancy exceeds
the 90-second tolerance. Local replay isolates the reset check. The original
run's cause remains unconfirmed. No evidence of a live 403 or 429.
The balance exceeds reserve but the window cannot be verified. Keep the
guard unchanged. Obtain provider clarification or a corrected documented
reset before approving another check. Do not infer a fixed timezone offset.
A fresh catalogue plus all 40 cells cannot fit the 39 remaining attempts.
Plan a smaller batch and defer outstanding cells to a separately authorized
pass. No history, calendar or detail calls followed. No database or Site
changes. FGA-015 still awaits rights review and a football-only key.

Local regression tests cover the observed mismatch, a valid midnight control,
single-request behavior, response body isolation and redacted transport errors.

## Verified calendar and history

This 12 December checkpoint supersedes the earlier holds. [Run 48962208074](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48962208074)
succeeded at 3e4f7eb976865b835ab1b9fec37fcd4b244e25e6. No migration replay.
The signed writer accepted only the new ref, SHA and scoped cells. Deny-only
v4 restored after completion. Anonymous and invalid bearer returned 401.

Two prior attempts plus one catalogue, eight dates and 30 historical
requests consumed all 41 attempts. The new catalogue reported 14,913
remaining of 15,000. Last reported balance 14,875. No credits assumed.
Check every response against server time within 30 seconds, strictly
decreasing balance and the earlier of UTC midnight and reported reset.
Only the documented boundary or the observed +3,599 seconds within two
seconds is accepted, with no drift beyond two seconds from the first reset.
Stop one minute early, reserve 1,500, never cross into a new day or retry.
This policy does not establish a new provider reset time.

### FGA-013 · Calendar snapshot

| UTC day in December 2026 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Upcoming | 72 | 70 | 11 | 0 | 1 | 1 | 11 | 60 |

Eight receipts between 10:16:28 and 10:16:55 UTC on December 12.
226 unique future-at-observation fixtures in 19 of 20 leagues. Denmark
returned none in scope. No final fixture conflicts, no score or BTTS fields.
This snapshot does not track subsequent changes or matches going live.

Owner-only v5 source 86f4de29ee230c35821690b8457c7cd304b65d4d retained
the original 191 scores. Only a private build overlays scheduleDays with
receipt times and kickoff, league index and team names from the DB.
No expanded history or credentials sent to the Site. Publication succeeded
with one owner and no other audience. Anonymous root and all assets returned
401 before and after, source 401 after. Signed-in v5 review pending.
Local Playwright at 390 and 1440 px passed 147 result and 168 calendar
selections per width, exact team order and TSİ date/time, midnight rollover,
empty day, no upcoming score badges and overflow checks.

### FGA-012 · History reconciliation

| Scope | Receipts | New | Already matched | Excluded |
|---|---:|---:|---:|---:|
| Current incl Norway 2026 | 20 | 2,556 | 191 | 0 |
| Previous | 10 | 3,773 | 0 | 7 |

Championship pilot matched all 24 existing fixtures among 241 validated
rows before expansion. Seven prior-season rows were excluded by status/time
or identity validation (Championship five, Ligue 2 two). Individual reasons
were not retained. Zero corrections, unknown-team flags or missing-score flags.
Read-only reconciliation found 6,520 unique finals across 20 competitions
from 2025-08-01 to 2026-12-11 UTC, zero invalid finals or BTTS mismatches
and 372 teams across the project. No remote receipt replay. Local tests
cover replay rejection. No coverage claim beyond these receipts.

Deferred previous seasons for Netherlands, Belgium, Portugal, Turkey,
Denmark, Norway (2025), Austria, Switzerland, Poland and Czechia.
A new bounded run would need fresh scope, budget and identity pin.
FGA-014 made zero calls. FGA-015 stopped independently at the
[Free probe](Odds.md#free-probe). No recurring jobs.
