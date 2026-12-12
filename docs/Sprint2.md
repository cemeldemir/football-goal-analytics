# Sprint 2 · Causal feature preparation

No models trained. Freeze the identity review version, data version and UTC
prediction cutoff for every experiment. Never retroactively use a later
correction. Record exclusion counts by league, season and reason.

| Task | Acceptance gate |
|---|---|
| FGA-016 | Apply [row masks](../eligibility.py) to point-in-time inputs. Resolve the two disputed kickoffs or hold affected records. Unknown standard-90 status fails closed. |
| FGA-017 | Build prior home and away goals for/against, exposure, BTTS and rest at fixed windows. Keep denominators and missing indicators. Poisson and Dixon–Coles use only eligible prior scores. |
| FGA-018 | Build separate xG windows from eligible paired observations. Tag opponent-derived xGA explicitly. Preserve zeros, nulls and coverage by side. |
| FGA-019 | Freeze chronological walk-forward folds, predeclare minimum samples and compare model families on common eligible fixtures. Report Brier score, calibration by bin and withheld coverage. |

FGA-016 has an offline tested predicate. DB integration remains pending.
Require verified canonical identity known before cutoff, a distinct historical
fixture, played final and settled standard time with no ambiguity. Require
kickoff before score observation, observation no later than ingestion and
ingestion strictly before the cutoff, itself strictly before target kickoff.
xG additionally requires the same timing checks on stats and a valid
nonnegative pair. Build labels separately after settlement. Never use
the target final, its stats, future snapshots, season-end ranks or later
mapping decisions. Historical observations imported today cannot justify
predictions made months earlier. Archive prospective snapshots only under
verified rights. Do not impute missing xG from goals or pregame prices.
Only after evaluation may UI-003 or DSS-001 consume forecasts.
