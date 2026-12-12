-- Private, one use only. Require full eligibility and an empty ledger.
with ranked as (
 select provider,league_id,season_id,source_ids[1] fixture_id,
 row_number() over(partition by provider,league_id,season_id order by kickoff,source_ids[1]) rn,
 count(*) over(partition by provider,league_id,season_id) n
 from fga_core.canonical_v1 g
 where provider='pitchapi' and kind='final' and raw_count=1 and not quarantined
 and not exists(select from fga_core.stats s where s.provider=g.provider and s.fixture_id=g.source_ids[1])
 and not exists(select from fga_core.sample_scope s where s.provider=g.provider and s.fixture_id=g.source_ids[1])
), chosen as (
 select row_number() over(order by league_id,season_id) slot,provider,fixture_id,league_id,season_id
 from ranked where rn=(n+1)/2
), frozen as (
 insert into fga_core.strata(slot,provider,fixture_id,league_id,season_id)
 select * from chosen where (select count(*) from chosen)=40 and (select count(*) from ranked)=9182
 and not exists(select from fga_core.strata) and not exists(select from fga_core.strata_quality)
 and not exists(select from fga_core.runs where job='FGA-014-strata')
 returning slot
)
select count(*) frozen from frozen;
