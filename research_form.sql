-- Private projection. Same league, last ten recorded finals played before the snapshot.
-- Retrospective form only. Never imply an observation time before a historical prediction.
with pool as materialized (select * from fga_core.canonical_v1 where not quarantined),
sides as materialized (
 select provider,league_id,kickoff,home_id team,home_goals gf,away_goals ga,true at_home from pool where kind='final'
 union all
 select provider,league_id,kickoff,away_id,away_goals,home_goals,false from pool where kind='final'
), cards as (
 select g.kickoff,g.league_id,g.raw_count,g.observed_at,h.name home,a.name away,
  x.at_home,z.cutoff,z.n,z.scored,z.conceded,z.paired_count
 from pool g join fga_core.teams h on (h.provider,h.team_id)=(g.provider,g.home_id)
 join fga_core.teams a on (a.provider,a.team_id)=(g.provider,g.away_id)
 cross join lateral (values(true,g.home_id),(false,g.away_id)) x(at_home,team)
 cross join lateral (
   select cutoff,count(gf) n,coalesce(sum(gf),0) scored,coalesce(sum(ga),0) conceded,
   count(*) filter(where gf>0 and ga>0) paired_count
   from (values(5),(10)) w(cutoff)
   left join lateral (select gf,ga from sides s where s.provider=g.provider and s.league_id=g.league_id
    and s.team=x.team and s.at_home=x.at_home and s.kickoff<least(g.kickoff,g.observed_at)
    order by s.kickoff desc limit w.cutoff) hist on true group by cutoff
 ) z
 where g.kind='upcoming'
)
select to_char(kickoff at time zone 'UTC','YYYY-MM-DD"T"HH24:MI:SS"Z"') k,
 l.country_code cc,l.name n,home h,away a,raw_count r,
 to_char(observed_at at time zone 'UTC','YYYY-MM-DD HH24:MI:SS') obs,
 json_agg(json_build_array(c.n,scored,conceded,paired_count) order by at_home desc,cutoff) form
from cards c join fga_core.leagues l using(league_id)
group by kickoff,l.country_code,l.name,home,away,raw_count,observed_at order by kickoff,home;
