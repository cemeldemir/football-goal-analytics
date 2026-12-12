# FGA-008 · Football data architecture

**Scope.** FGA-007 supplied the independent football project. FGA-008
created storage structures only. No provider import, model, live endpoint,
scheduler, app credential or production release. No shared project,
cross-project query, shared keys or inherited sports data.

## Applied evidence · 12 December 2026

The Supabase connector verified football-goal-analytics, Frankfurt
(eu-central-1), ACTIVE_HEALTHY and PostgreSQL 17.12. The public schema
and migration history were empty. Neither target schema existed.
The exact project reference stays in the private handoff. Verify it
against the owner's record on every operation, even when the organization
or name is familiar.

The reviewed [SQL at 8576218](https://github.com/cemeldemir/football-goal-analytics/blob/8576218e3831724570481b23696b5aef1d9adee3/supabase/migrations/20261212091700_football.sql)
was applied once via apply_migration as **20261212062305 / football**.
The [tracked migration](../supabase/migrations/20261212062305_football.sql)
was renamed to the server version without changing bytes.
SHA-256 `56b7d1511b37edfcd17eacf7469198d182f922b59d1c428adb462933bfc356c2`.

[Read-only audit](../tests/audit.sql) found 13 tables, 13 forced RLS,
0 policies, no effective schema or table access for anon, authenticated
or service_role, 0 PUBLIC table grants, 0 public tables and 0 rows total.
All 13 primary keys, 18 foreign keys, 55 checks and 5 extra unique
constraints validated. BTTS is ALWAYS generated. No remote test inserts.

The [security advisor](https://supabase.com/docs/guides/database/database-linter?lint=0008_rls_enabled_no_policy)
reported RLS without policies at INFO. Default denial is intentional.
Performance reported [unindexed foreign keys](https://supabase.com/docs/guides/database/database-linter?lint=0001_unindexed_foreign_keys)
and [unused indexes](https://supabase.com/docs/guides/database/database-linter?lint=0005_unused_index)
at INFO. A catalog check identified five composite references with
partial prefix coverage only. Quotes and features reference fixtures,
predictions reference models and features, and backtests reference models.
The existing prefixes include the identifying key. Review query plans at
representative volume before adding wider indexes. Empty tables give no
useful evidence for dropping indexes. No advisor warnings or errors.

## Entity relationships

All boxes below exist. The diagram omits repeated provider and run links
for readability. Counts and predictions are never synthesized for UAT.

```mermaid
erDiagram
  providers ||--o{ runs : records
  providers ||--o{ leagues : identifies
  providers ||--o{ teams : identifies
  leagues ||--o{ seasons : includes
  seasons ||--o{ fixtures : schedules
  teams ||--o{ fixtures : home
  teams ||--o{ fixtures : away
  runs ||--o{ fixtures : observes
  fixtures ||--o{ stats : measures
  fixtures ||--o{ btts_quotes : quotes
  fixtures ||--o{ features : snapshots
  features ||--o{ predictions : inputs
  models ||--o{ predictions : generates
  models ||--o{ backtests : evaluates
  backtests ||--o{ simulations : studies
```

## Data dictionary

Provider identifiers are opaque text, scoped to a provider. Store the
exact season key in its competition, including calendar years. A different
source has its own namespace. Never join providers by team name alone.

| Private table | Grain and meaning |
|---|---|
| fga_core.providers | Provider code, terms URL and review timestamp |
| fga_core.runs | Provider and run UUID, job, start/end, status and accepted/rejected counts |
| fga_core.leagues | Provider and league ID, country code, display name |
| fga_core.seasons | League key and season ID, optional calendar bounds |
| fga_core.teams | Provider and team ID, current display name |
| fga_core.fixtures | Provider and match ID, season, two team keys, kickoff, status, goals, generated BTTS, run and observation/ingestion times |
| fga_core.stats | Fixture, side and observation time, run and field set, nullable xG, xGA and method, shots and shots on target |
| fga_lab.btts_quotes | Fixture, quote source, bookmaker and observed time, paired decimal prices, run and ingestion time |
| fga_lab.features | UUID, fixture, spec version and cutoff, latest input availability, computation time, run and nullable goal rates |
| fga_lab.models | UUID, family and version, code revision, training cutoff and registration time |
| fga_lab.predictions | Model, snapshot and replay/prospective mode, timestamps, raw probability and optional calibrated probability with version |
| fga_lab.backtests | Evaluation UUID, model, chronological interval, sample size, Brier score and optional calibration version |
| fga_lab.simulations | Research scenario UUID, backtest, decision rule version, threshold and simulation timestamp. No transaction capability |

Only finished fixtures carry both integer scores. Zero is valid. A missing
final pair is rejected and pending labels are null. KG VAR requires two
positive scores. KG YOK requires a verified final with at least one zero.
Keep shot and xG missingness distinct from zero. Mark opposing xG as
derived and require compatible periods and metrics.

All event instants use timestamptz. Query UTC days as half-open intervals
and convert only at display time. Observed means known at source, ingested
means received locally. Latest input availability must precede kickoff
through the feature cutoff. Training ends before that cutoff. Replay
can be computed later and must never count as prospective. Prospective
generation must precede kickoff. A copied kickoff is tied to the actual
fixture by FK. Quarantine reschedules that conflict with stored snapshots.
Timestamps constrain ordering, not truth. Validate source evidence, model
registration, calibration fit window and immutable inputs before scoring.

## Ingestion and access plan · separate approval required

1. Keep both schemas outside exposed Data API schemas. No browser keys,
   direct table reads, public views or privileged frontend clients. RLS
   does not constrain BYPASSRLS roles. Recheck grants after every migration,
   including future objects. Keep service_role out of the application.
2. Before ingestion, approve a dedicated football backend and an identity
   trust policy scoped to the immutable GitHub repository ID, owner ID,
   branch, pinned reviewed workflow and audience. Use a protected job
   with short-lived OIDC only after separate authorization. No broader
   repository access, PAT, DB password or service key in GitHub. Keep the
   provider secret in the existing trusted runner. Never print tokens.
3. Backend validates signature, audience, issuer, expiry, replay ID,
   request limits and a normalized allowlist over TLS. Reject unexpected
   properties, raw responses, ambiguous IDs, future observations, uncertain
   scores and non-final labels. Send only necessary identifiers, names,
   UTC times, statuses and scores. Keep payloads out of artifacts, caches,
   logs, error traces and the public repo. Count failures by category.
4. Review a new least-privilege ingestion role, narrow grants and policies
   before enabling any writes. In one transaction resolve provider, run,
   league, season and team keys first. Upsert stable keys with ON CONFLICT.
   Accept only newer observations for the same identity. Ignore identical
   replays and quarantine conflicts or final reversals. Deduplicate run
   retries separately. Retain no raw payload. Define deletion and retention
   windows with the owner before first import.
5. A separate owner-authenticated backend may later read a minimal result
   projection by league and UTC date after authorization. Validate owner
   identity server-side on every request. Return only date, league, team
   names, goals and BTTS with private no-store responses. Compare by date
   against runner counts in UAT before sign-off. The current static Site
   has no backend, tokens, result records or DB grants.

## Research horizon and deferred work

[Discovery](Data%20Availability%20Matrix.md) confirmed 40/60 season probes
across 20 leagues. Two accessible seasons include a partial current season.
Five seasons per league would mean 100 league-seasons, leaving 60 outside
the measured accessible set. Only one older season per league was tested.
Reassess licensing and cost in FGA-005. PitchAPI supplies no documented
BTTS odds feed. Do not populate quotes without independently licensed
pregame observations. Do not infer availability from kickoff or a final
score. The 80 sampled matches cannot establish full historical quality.

The six research tables are empty foundations. Deferred structures include
cross-provider identity bridges, immutable fixture revisions, input-level
lineage, calibration fits and bins, per-fold backtest membership and DSS
scenario outcomes. Implement those before claiming reproducible models
or simulations. No betting execution.

## Reproduction and change control

Run `bash tests/postgres.sh` with Docker. It starts a disposable PostgreSQL
17.12 container without networking, uses synthetic rows and mock roles,
tests duplicate and retry handling, foreign keys, UTC date boundaries,
missing scores, four BTTS combinations, shots, cutoff leakage, probability
bounds and direct RLS denial even with local test grants. Both suites
roll back and the container is removed. Never run the test harness against
hosted credentials.

Already applied. For an independently authorized empty target, verify
the owner's exact ref, region, project health, schema absence and empty
history. Compare the SHA above, review SQL and use the migration connector
once with name football. Stop on any mismatch. Inspect history, run
tests/audit.sql read-only, then both advisors. Never run a blanket push,
repair history automatically or drop schemas. Correct drift with a reviewed
forward migration.

Official guidance reviewed on 12 December 2026 included
[securing the API](https://supabase.com/docs/guides/api/securing-your-api),
[RLS and grants](https://supabase.com/docs/guides/database/postgres/row-level-security),
[default exposure changes](https://supabase.com/changelog/45329-breaking-change-tables-not-exposed-to-data-and-graphql-api-automatically)
and [PostgreSQL changes](https://supabase.com/changelog/postgres-15-19-17-11-breaking-changes).
