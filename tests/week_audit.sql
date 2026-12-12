-- Read-only. Restrict to the committed one-time batch.
select count(*) as fixtures, count(distinct f.fixture_id) as distinct_fixtures,
       count(distinct f.league_id) as leagues, count(*) filter(where f.btts) as kg_var,
       count(*) filter(where not f.btts) as kg_yok,
       count(*) filter(where f.kickoff >= '2026-12-11T00:00:00Z') as last_day,
       count(*) filter(where f.kickoff < '2026-12-05T00:00:00Z' or f.kickoff >= '2026-12-12T00:00:00Z'
          or f.status <> 'finished' or f.home_goals is null or f.away_goals is null
          or f.btts is distinct from (f.home_goals>0 and f.away_goals>0)) as invalid,
       max(f.observed_at) as observed_at, count(distinct f.run_id) as batches
from fga_core.fixtures f join fga_core.receipts r using(provider,run_id)
join fga_core.runs u using(provider,run_id)
where f.provider='pitchapi' and r.actions_run='48957051503'
and r.revision='d962b894879043c281179e0b5deaa66a9db37c05' and u.status='ok';
