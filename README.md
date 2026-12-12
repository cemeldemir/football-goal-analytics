# Football Goal Analytics

Research project for pre-match both teams to score (BTTS) probabilities across 20 domestic leagues.

## Sprint 0
Validate PitchAPI access and coverage before selecting data sources or building models.

## Configuration
Store the API key in GitHub Actions repository secret `PITCH_API_KEY`. Never commit credentials.

## Scope
England: Premier League, Championship; Germany: Bundesliga, 2. Bundesliga; Spain: La Liga, Segunda División; France: Ligue 1, Ligue 2; Italy: Serie A, Serie B; Netherlands: Eredivisie; Belgium: Pro League; Portugal: Primeira Liga; Türkiye: Süper Lig; Denmark: Superliga; Norway: Eliteserien; Austria: Bundesliga; Switzerland: Super League; Poland: Ekstraklasa; Czechia: First League.

Methodology: Agile + CRISP-DM. Research only until independent validation and UAT.

## FGA-004 · Data discovery

See the [Data Availability Matrix](docs/Data%20Availability%20Matrix.md) and [Sprint 0 backlog](BACKLOG.md).
Run offline checks with `python3 -B -m unittest` from the repository root.
The manual research command `python3 -I -B discovery.py --cap 181` is restricted to the
owner's first push run on research/fga-004 that changes the CLI or workflow.
Review both files before any such push. Documentation edits do not initiate discovery.
No local key, raw response files, artifacts, schedules or deployment are required.

## FGA-007 and FGA-008 · Sprint 1

[Architecture, dictionary, migration evidence and ingestion plan](docs/Architecture.md).
Run `bash tests/postgres.sh` for an isolated Docker regression test. The
football project already has this migration. Never replay it there.
The [UAT work](https://github.com/cemeldemir/football-goal-analytics/pull/2)
remains separate and has no database access.

## Sprint 1 · Data Foundation

[Delivery evidence and current restrictions](docs/Sprint1.md) supersede the
empty database baseline above. The initial week was imported once. Its
endpoint is closed. No schedules or live read API. The owner-only UAT
uses a private snapshot. The public review directory deliberately has
no match records. Never save the private build to this repository.

Private v6 groups 226 calendar observations into 224 fixtures and shows
venue form. [Current evidence](docs/Sprint1Checkpoint.md#private-v6-and-sample-reconciliation)
supersedes earlier status reports. No predictions or odds are published.

[Expanded 40-cell sample and Norway audit](docs/Sprint1Checkpoint.md#stratified-reconciliation--12-december-2026)
and [conditional odds portfolio](docs/Odds.md#fga-015--conditional-portfolio-12-december)
record the latest review. Bulk intake remains off.

[100-match panel and private UAT v7](docs/Sprint1Checkpoint.md#panel-of-100--12-december-2026)
supersede prior sample counts. See the [free-source study](docs/Odds.md#free-only-decision--fga-015)
and [Sprint 2 feature gates](docs/Sprint2.md). No active provider job.
