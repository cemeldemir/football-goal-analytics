# FGA-015 · Pregame BTTS feasibility

Documentation reviewed 12 December 2026. No coverage claim for any of the
20 competitions. No odds import or publication authorized by this study.

## First candidate

[API-Football Free](https://www.api-football.com/pricing) lists 100 requests
per day with limited seasons. Verify actual seasons and odds coverage via
/leagues per country and competition. Do not assume prior seasons are
included. [Terms](https://www.api-football.com/terms) do not grant a
publication licence. Confirm permitted storage, retention, private display
and any betting-related rights before collection. No resale.

If approved, the owner can put a separate football-only Free key in this
repository under Settings → Secrets and variables → Actions → New repository
secret named FGA_API_FOOTBALL_KEY. Never send it in chat. Only a reviewed,
pinned owner run may use it via x-apisports-key at v3.football.api-sports.io.

[Official v3 reference](https://www.api-football.com/documentation-v3)
and [spec](https://www.api-football.com/public/doc/openapi.yaml) show
Both Teams Score (example ID 8). Resolve the exact full-time market through
/odds/bets first. Reject half, combination and live markets. Check /odds/mapping
and /odds/bookmakers. Query /odds?date=YYYY-MM-DD&bet=8&page=1 only if
confirmed. Follow paging.current through paging.total, ten results per page.
The stated 1–14 day pregame window, approximately three-hour refresh and
seven-day history vary by competition. History does not prove a pregame
observation. Start with /status, cap pilot at 25 calls including metadata
and pagination, preserve at least 20 daily calls, stop on unclear balance,
403 or 429. Label truncated pages incomplete.

## Fallback

[The Odds API](https://the-odds-api.com/) lists 500 monthly free credits.
Use [v4 events](https://the-odds-api.com/liveapi/guides/v4/) for sport and
event IDs, then /v4/sports/{sport}/events/{eventId}/odds?regions=eu&markets=btts&oddsFormat=decimal.
[Full-time btts](https://the-odds-api.com/sports-odds-data/betting-markets.html)
is event-specific. Budget per returned market and region per event, check
remaining credits after each request. Historical access is paid. Review
[terms](https://the-odds-api.com/terms-and-conditions.html) before use,
especially standalone redistribution restrictions. No fallback credential
or requests without separate approval.

## Measurement and integrity

Freeze the verified eight-day schedule as denominator. Match /fixtures by
reviewed country, competition, season and oriented team ID crosswalks plus
exact kickoff UTC. Never join by names alone. Quarantine reschedules,
ambiguous matches and reversed sides. Retain the schedule provider ID until
a verified final links to the internal fixture. For each league and day
report eligible, uniquely mapped, unresolved, queried, full-time market,
paired Yes/No and usable pre-cutoff counts. Separate unsupported, untested,
partial, stale and missing. No denominator means no coverage estimate.

Proposed private record includes both source match IDs, source, bookmaker ID,
market ID, decimal Yes and No from the same book and observation, kickoff UTC,
provider update (response.update or market.last_update), observed UTC and run.
Require both prices above one, both timestamps before kickoff and prediction
cutoff, update no later than observation and within the reviewed freshness
window. Exclude missing timestamps. Preserve successive observations, deduplicate
retries by provider/event/book/market/run and flag changed payloads. Never
backdate a later fetch. Publish aggregate evidence only.

## Free probe

[Run 48962041086](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48962041086)
used code 2f781ec2647cab7d44f60ed4d5ecfdf3b6d866a0 and a read-only,
owner-triggered workflow. Four HTTP 200 responses with nine-second gaps.
Status confirmed active Free, 100/day and 100 remaining. The pilot
reserved 25 and capped attempts at 25. The last validated daily balance
was 97 after the catalogue. No retry. Workflow retired.

The full-time Both Teams Score market resolved to 8. All 20 exact
country and competition mappings listed 2026 and flagged odds metadata.

| Country | Competition and API-Football ID |
|---|---|
| England | Premier League 39, Championship 40 |
| Germany | Bundesliga 78, 2. Bundesliga 79 |
| Spain | La Liga 140, Segunda División 141 |
| France | Ligue 1 61, Ligue 2 62 |
| Italy | Serie A 135, Serie B 136 |
| Netherlands | Eredivisie 88 |
| Belgium | Pro League 144 |
| Portugal | Primeira Liga 94 |
| Turkey | Süper Lig 203 |
| Denmark | Superliga 119 |
| Norway | Eliteserien 103 |
| Austria | Bundesliga 218 |
| Switzerland | Super League 207 |
| Poland | Ekstraklasa 106 |
| Czech Republic | First League 345 |

The Dec 12 fixtures response failed the daily header check before analysis.
The guard requires a limit of 100 and numeric remaining between 25 and
the prior balance exclusive at the upper bound. The failing component was
not logged. No explicit plan denial or quota exhaustion established.
No verified fixture denominator, explicit 2026 endpoint entitlement,
Dec 13 query, odds pages, paired books or pregame timestamp measurements.
The 142 PitchAPI fixtures for these two dates are a separate snapshot.
Do not interpret missing evidence as zero coverage.

Next check provider guidance on endpoint-specific quota reporting and
prepare narrowly classified header diagnostics before a new authorized
probe. Keep plan, HTTP and error-envelope stops, reserve and same-book
pairing. No account details, odds rows, artifacts or DB writes retained.

Post-run tests cover split bookmakers, missing or nondecreasing balances,
reserve, 403/429 and HTTP 200 plan errors. Future failures report only the
failed check names. No further provider call was made.

## FGA-015 · Conditional portfolio, 12 December

Documentation only. No account, credentials, quote requests, storage or
purchase. API-Football Free remains stopped after the explicit season
restriction in [run 48968054747](https://github.com/cemeldemir/football-goal-analytics/actions/runs/48968054747).
[Terms](https://www.api-football.com/terms) prohibit resale and do not
confer publication rights. An upgrade would still need written rights
review and explicit owner approval.

| Candidate | Public listing signal | Constraint and next question |
|---|---|---|
| [PropLine](https://prop-line.com/soccer-odds-api) | 15/20, excluding Ligue 2, Denmark, Austria, Poland and Czechia | 1,000 requests/day. The soccer guide lists both_teams_to_score on event odds. Establish that an independent football entitlement is permitted first. |
| [Dino](https://dino.markets/odds/) | Earlier shortlist 11/20. Current page source links all 20 targeted league pages, including Denmark, Poland and Czechia | [2,500 credits/month](https://dino.markets/pricing/), current prices cost one credit per priced fixture returned, up to 100 per call. Event discovery can also consume credits. Verify the exact full-time BTTS market before considering as a source. |
| [The Odds API](https://the-odds-api.com/sports-odds-data/sports-apis.html) | 19/20, excluding Czechia | [500 monthly free credits](https://the-odds-api.com/). Event-level [btts](https://the-odds-api.com/sports-odds-data/betting-markets.html) priced by region and market. Suitable for a small comparison only. |

The original Dino count is an earlier shortlist. The current catalogue
includes league-page paths for epl, championship, bundesliga, 2-bundesliga,
la-liga, la-liga-2, ligue-1, ligue-2, serie-a, serie-b, eredivisie,
belgian-pro-league, primeira-liga, turkey-super-lig, danish-superliga,
eliteserien, austrian-bundesliga, swiss-super-league, ekstraklasa and
czech-first-league. A route may exist for
an inactive league. No measured quote denominator for any candidate.

[PropLine terms](https://prop-line.com/terms) allow internal use subject
to restrictions on bulk redistribution, history and sharing. Treat the
key and sports budget as shared at account level. No other project's
credentials or quota, and no duplicate registration. [Dino terms](https://dino.markets/terms/)
describe own-record use and display but restrict raw and derived feeds
and datasets. [The Odds API terms](https://the-odds-api.com/terms-and-conditions.html)
also restrict redistribution. Confirm exact snapshot retention, historical
analysis, display, attribution, geography and permitted research uses
before any provider is enabled.

If the owner chooses free research, establish a permitted football-only
source, check market definitions, then test the smallest licensed sample
against frozen canonical fixtures. Prioritize the five PropLine gaps for
Dino if it supports full-time BTTS. Use The Odds API only as a selective
cross-check within a measured monthly budget. If PropLine cannot be used
independently, omit it. For a paid option, obtain a written season and
market entitlement plus permitted use before considering cost. No provider
should be ranked from catalogue counts alone. Require both sides at one
bookmaker and timestamp, an unambiguous ordered fixture match, capture
before kickoff and prediction cutoff, explicit unsupported or missing
states, bookmaker counts and denominators for each league. No imputed odds.

## Free-only decision · FGA-015

Cem chose free sources. API-Football's explicit season denial remains a
stop. Do not reuse a different project's subscription or split accounts.
No live odds request was made in this pass. Credential names could not be
enumerated because the GitHub Actions secret metadata endpoint returned
403 to this integration. No environment values were inspected.

**Dino first.** The [signup page](https://dino.markets/signup/) offers
Google, GitHub and email. Use a permitted owner account on Free, no card.
In [Dashboard → Keys](https://dino.markets/dashboard/#keys) create a
football-only key if needed. It is shown once. Save directly in the
[football repository Actions secrets](https://github.com/cemeldemir/football-goal-analytics/settings/secrets/actions)
as FGA_DINO_API_KEY. Never put keys in chat, URLs, code or client assets.
See [key instructions](https://dino.markets/docs/keys/). No new account
was created. No key presence or balance is assumed.

The [BTTS guide](https://dino.markets/guides/both-teams-to-score-odds-api/)
explicitly includes this market on Free. The [schema](https://api.dino.markets/v2/openapi.json)
documents GET /v2/odds with league, status=scheduled, period=game,
markets=both_teams_to_score, bounded start_after/start_before, limit=5
and cursor. Use bearer auth in the reviewed runner only. The catalogue
has 20 matching pages. Actual measured Dino coverage remains untested.
Confirm settlement conventions for regulation time and stoppage before
matching markets. updated_at means first sight of the current prices,
distinct from local capture and the page's as_of.

[Terms](https://dino.markets/terms/) allow own-record retention and
display subject to restrictions. [Acceptable use](https://dino.markets/acceptable-use/)
prohibits splitting accounts to bypass limits. No feed, dataset export,
credential sharing or public quote publication. No historical plan.

| Conditional study | Max calls | Credit cap | Minimum reserve |
|---|---:|---:|---:|
| Dino Free | 5 | 20 | 500 monthly |
| The Odds API | 6 | 4 | 100 monthly |
| PropLine | 5 | 5 | 250 daily |

All local caps include metadata and pagination. Minimum 10-second gaps.
For Dino, verify the actual Free dashboard allowance before a reviewed
zero-cost leagues request. Then at most four pages of five priced events,
one league/day per scope, using a licensed football crosswalk. Current
prices debit per priced event, event lists per listed event. Verify
[credit headers](https://dino.markets/docs/credits/) last, used, remaining,
100/minute Free limit and remaining. Stop on missing or inconsistent
accounting, unexpected plan or response, reset ambiguity, errors or denial.
If a cursor remains, label the scope partial. Never treat a missing page
as no market. No transport is enabled in the offline harness.

[Adapter and harness](../free_odds.py) use a reviewed oriented event and team
crosswalk plus exact UTC kickoff, one active bookmaker market with Yes
and No above one, observed before kickoff and by the evaluation cutoff.
The proposed 30-minute freshness rule is conservative and configurable.
Exclude ambiguous mappings and conflicting duplicates. Report paired games
against all frozen eligible games, per league, and no rate on partial pages
or an empty denominator. Synthetic tests are not actual coverage evidence.
Only consider separate FGA_ODDS_API_KEY or FGA_PROPLINE_API_KEY if Dino
leaves a measured gap and independent lawful quota is confirmed. Neither
fallback credential is requested now.
