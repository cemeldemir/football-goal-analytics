-- One reviewed panel. Select without considering score, BTTS or metric availability.
with ranked as (
 select provider,league_id,season_id,source_ids[1] fixture_id,
 row_number() over(partition by provider,league_id,season_id order by kickoff,source_ids[1]) rn,
 count(*) over(partition by provider,league_id,season_id) n
 from fga_core.canonical_v1 g
 where provider='pitchapi' and kind='final' and raw_count=1 and not quarantined
 and not exists(select from fga_core.stats s where s.provider=g.provider and s.fixture_id=g.source_ids[1])
 and not exists(select from fga_core.sample_scope s where s.provider=g.provider and s.fixture_id=g.source_ids[1])
 and not exists(select from fga_core.strata s where s.provider=g.provider and s.fixture_id=g.source_ids[1])
), sizes as (
 select *,case when dense_rank() over(order by n desc,league_id,season_id)<=20 then 3 else 2 end take_n
 from ranked
), chosen as (
 select row_number() over(order by league_id,season_id,rn) slot,provider,fixture_id,league_id,season_id
 from sizes cross join lateral generate_series(1,take_n) i
 where rn=(n+1)*i/(take_n+1)
), frozen as (
 insert into fga_core.panel(slot,provider,fixture_id,league_id,season_id)
 select * from chosen where (select count(*) from chosen)=100 and (select count(*) from ranked)=9142
 and (select count(distinct(league_id,season_id)) from chosen)=40
 and not exists(select from fga_core.panel) and not exists(select from fga_core.panel_quality)
 and not exists(select from fga_core.runs where job='FGA-014-panel')
 returning slot
)
select count(*) frozen from frozen;
