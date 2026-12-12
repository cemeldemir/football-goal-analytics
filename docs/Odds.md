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
