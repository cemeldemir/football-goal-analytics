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

## UAT-001 (formerly FGA-005) · Private dashboard review

Serve only the static directory with `python3 -m http.server 8844 --bind 127.0.0.1 --directory uat`.
Open http://127.0.0.1:8844 locally. See [UAT checks](docs/UAT.md) for scope and limits.
