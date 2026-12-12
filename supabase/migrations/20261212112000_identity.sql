begin;
create table fga_core.identity_reviews (
 provider text not null, league_id text not null, season_id text not null,
 alias_id text not null, canonical_id text not null, valid_from date not null, valid_until date not null,
 evidence text not null check(evidence like 'https://%'),
 corroboration text not null check(corroboration like 'https://%'),
 reviewed_at timestamptz not null default clock_timestamp(),
 primary key(provider,league_id,season_id,alias_id),
 foreign key(provider,league_id,season_id) references fga_core.seasons,
 foreign key(provider,alias_id) references fga_core.teams,
 foreign key(provider,canonical_id) references fga_core.teams,
 check(alias_id<>canonical_id and valid_from<valid_until)
);
alter table fga_core.identity_reviews enable row level security;
alter table fga_core.identity_reviews force row level security;
revoke all on fga_core.identity_reviews from public,anon,authenticated,service_role,fga_import;
-- Version 1 freezes the reviewed December snapshot. Other calendar windows fail closed.
create view fga_core.canonical_v1 with(security_invoker=true) as
with source as (
 select provider,fixture_id,league_id,season_id,kickoff,home_id,away_id,home_goals,away_goals,observed_at,'final' kind
 from fga_core.fixtures where status='finished'
 union all
 select s.provider,s.fixture_id,s.league_id,
 case when l.country_code in ('NO','NOR') then '2026' else '2026/2027' end,
 s.kickoff,s.home_id,s.away_id,null,null,s.observed_at,'upcoming'
 from fga_core.schedule s join fga_core.leagues l using(provider,league_id)
 join fga_core.cells c using(provider,run_id)
 where c.cell between 40 and 47 and s.kickoff>='2026-12-12 00:00Z' and s.kickoff<'2026-12-20 00:00Z'
), mapped as (
 select s.*,coalesce(h.canonical_id,s.home_id) h_id,coalesce(a.canonical_id,s.away_id) a_id,
 greatest(h.reviewed_at,a.reviewed_at) review_time
 from source s
 left join fga_core.identity_reviews h on (h.provider,h.league_id,h.season_id,h.alias_id)=(s.provider,s.league_id,s.season_id,s.home_id)
 and (s.kickoff at time zone 'UTC')::date <@ daterange(h.valid_from,h.valid_until)
 left join fga_core.identity_reviews a on (a.provider,a.league_id,a.season_id,a.alias_id)=(s.provider,s.league_id,s.season_id,s.away_id)
 and (s.kickoff at time zone 'UTC')::date <@ daterange(a.valid_from,a.valid_until)
), grouped as (
 select provider,league_id,season_id,kickoff,h_id home_id,a_id away_id,
 min(kind) kind,min(home_goals) home_goals,min(away_goals) away_goals,
 array_agg(fixture_id order by fixture_id) source_ids,count(*) raw_count,
 max(observed_at) observed_at,max(review_time) reviewed_at,
 count(distinct (kind,home_goals,away_goals))>1 or h_id=a_id or
 (count(*)>1 and (min(kind)='final' or count(review_time)=0)) disputed
 from mapped group by provider,league_id,season_id,kickoff,h_id,a_id
), busy as (
 select provider,team,(kickoff at time zone 'UTC')::date as match_day from grouped
 cross join lateral unnest(array[home_id,away_id]) team group by 1,2,3 having count(*)>1
)
select g.*,disputed or exists(select from busy b where b.provider=g.provider and b.team in(g.home_id,g.away_id)
 and b.match_day=(g.kickoff at time zone 'UTC')::date) quarantined from grouped g;
revoke all on fga_core.canonical_v1 from public,anon,authenticated,service_role,fga_import;
commit;
