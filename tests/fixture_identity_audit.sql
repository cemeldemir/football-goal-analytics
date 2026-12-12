-- FGA data-quality gate. Read only; never delete provider records.
-- A model should exclude flagged rows until identity evidence is reviewed.
-- This conservative test finds simultaneous appearances by exact provider
-- team ID and normalized team name. It is not a full identity resolution.
WITH fixtures AS (
  SELECT 'final' AS kind, provider, fixture_id, league_id, home_id, away_id, kickoff
  FROM fga_core.fixtures WHERE status = 'finished'
  UNION ALL
  SELECT 'upcoming', provider, fixture_id, league_id, home_id, away_id, kickoff
  FROM fga_core.schedule
), members AS (
  SELECT kind, provider, fixture_id, league_id, kickoff, home_id AS team_id FROM fixtures
  UNION ALL
  SELECT kind, provider, fixture_id, league_id, kickoff, away_id AS team_id FROM fixtures
), keys AS (
  SELECT m.*, 'id:' || m.team_id AS identity_key FROM members m
  UNION ALL
  SELECT m.*, 'name:' || lower(regexp_replace(t.name, '[^[:alnum:]]', '', 'g'))
  FROM members m JOIN fga_core.teams t ON t.provider=m.provider AND t.team_id=m.team_id
), conflict_groups AS (
  SELECT kind, provider, league_id, kickoff, identity_key
  FROM keys
  GROUP BY kind, provider, league_id, kickoff, identity_key
  HAVING count(DISTINCT fixture_id) > 1
), flagged AS (
  SELECT DISTINCT k.kind, k.provider, k.fixture_id FROM keys k
  JOIN conflict_groups c USING(kind,provider,league_id,kickoff,identity_key)
)
SELECT f.kind, count(*) AS raw_records,
       count(*) FILTER (WHERE x.fixture_id IS NOT NULL) AS quarantine_candidates,
       count(*) FILTER (WHERE x.fixture_id IS NULL) AS records_passing_this_check
FROM fixtures f LEFT JOIN flagged x USING(kind,provider,fixture_id)
GROUP BY f.kind ORDER BY f.kind;
