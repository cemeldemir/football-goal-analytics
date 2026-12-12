-- Private in-memory input for norway.py only. Suppress query output in logs.
select f.home_id h,f.away_id a,extract(epoch from kickoff)::bigint k,
 home_goals x,away_goals y
from fga_core.fixtures f join fga_core.leagues l using(provider,league_id)
where f.provider='pitchapi' and l.name='Eliteserien' and season_id='2026'
and status='finished' and kickoff<'2026-12-07 00:00Z' order by kickoff;
