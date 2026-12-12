begin;
create role fga_strata nologin noinherit nobypassrls;
grant fga_strata to postgres with inherit false, set true;
grant usage on schema fga_core to fga_strata;
create table fga_core.strata (
 slot smallint primary key check(slot between 1 and 40),
 provider text not null check(provider='pitchapi'), fixture_id text not null,
 league_id text not null, season_id text not null, frozen_at timestamptz not null default now(),
 foreign key(provider,fixture_id) references fga_core.fixtures,
 foreign key(provider,league_id,season_id) references fga_core.seasons,
 unique(provider,fixture_id),unique(provider,league_id,season_id)
);
create table fga_core.strata_quality (
 slot smallint primary key references fga_core.strata,
 provider text not null check(provider='pitchapi'), run_id uuid not null,
 observed_at timestamptz not null, flags text not null check(flags ~ '^[PMIC]{4}$'),
 repeated boolean not null, foreign key(provider,run_id) references fga_core.runs
);
alter table fga_core.strata enable row level security;
alter table fga_core.strata force row level security;
alter table fga_core.strata_quality enable row level security;
alter table fga_core.strata_quality force row level security;
revoke all on fga_core.strata,fga_core.strata_quality from public,anon,authenticated,service_role,fga_import,fga_sample;
grant select on fga_core.strata,fga_core.strata_quality to fga_strata;
grant select(provider,fixture_id,status,kickoff,home_id,away_id,season_id,league_id) on fga_core.fixtures to fga_strata;
grant select(provider,fixture_id) on fga_core.stats to fga_strata;
grant insert on fga_core.runs,fga_core.receipts,fga_core.stats,fga_core.strata_quality to fga_strata;
create policy scope_read on fga_core.strata for select to fga_strata using(true);
create policy quality_read on fga_core.strata_quality for select to fga_strata using(true);
create policy quality_write on fga_core.strata_quality for insert to fga_strata with check(provider='pitchapi');
create policy strata_finals on fga_core.fixtures for select to fga_strata using(status='finished' and
 (provider,fixture_id,league_id,season_id) in (select provider,fixture_id,league_id,season_id from fga_core.strata));
create policy strata_stats_read on fga_core.stats for select to fga_strata using((provider,fixture_id) in (select provider,fixture_id from fga_core.strata));
create policy strata_stats on fga_core.stats for insert to fga_strata with check(provider='pitchapi' and source_field_set='pitchapi.full.v1' and (provider,fixture_id) in (select provider,fixture_id from fga_core.strata));
create policy strata_runs on fga_core.runs for insert to fga_strata with check(provider='pitchapi' and job='FGA-014-strata' and status='ok' and accepted+rejected=40);
create policy strata_receipts on fga_core.receipts for insert to fga_strata with check(provider='pitchapi');
create function fga_core.save_strata(token text,aid text,rev text,sha text,doc jsonb)
returns integer language plpgsql security invoker set search_path=pg_catalog,fga_core as $$
declare batch uuid:=gen_random_uuid(); r jsonb; obs timestamptz; pos int; n int; accepted_count int; flag text; i int;
begin
 perform pg_advisory_xact_lock(1493226102);
 if current_user<>'fga_strata' or jsonb_typeof(doc) is distinct from 'array' or jsonb_array_length(doc)<>40
 or (select count(distinct value->>0) from jsonb_array_elements(doc))<>40
 or exists(select from strata_quality) or exists(select from stats where provider='pitchapi') then raise exception 'scope';end if;
 select count(*) into accepted_count from jsonb_array_elements(doc) where left(value->>8,2) like 'P%' or substr(value->>8,2,1)='P';
 insert into runs(provider,run_id,job,status,ended_at,accepted,rejected)
 values('pitchapi',batch,'FGA-014-strata','ok',now(),accepted_count,40-accepted_count);
 insert into receipts(jti,actions_run,revision,digest,run_id) values(token,aid,rev,sha,batch);
 for r in select value from jsonb_array_elements(doc) loop
   obs:=(r->>1)::timestamptz;
   flag:=r->>8;
   select s.slot into strict n from strata s join fixtures f using(provider,fixture_id,league_id,season_id)
   where s.fixture_id=r->>0 and f.status='finished' and f.kickoff<obs and s.frozen_at<=obs;
   if obs>clock_timestamp() or obs<clock_timestamp()-interval '10 minutes' or jsonb_array_length(r)<>10 then raise exception 'scope';end if;
   for i in 0..2 loop
     if ((r->>(2+i*2) is not null)<>(substr(flag,i+1,1)='P')) or
        ((r->>(3+i*2) is not null)<>(substr(flag,i+1,1)='P')) then raise exception 'pair';end if;
   end loop;
   if substr(flag,3,1)='P' and substr(flag,2,1)<>'P' then raise exception 'shots';end if;
   insert into strata_quality values(n,'pitchapi',batch,obs,flag,(r->>9)::boolean);
   if r->>2 is null and r->>4 is null then continue;end if;
   for pos in 0..1 loop
     insert into stats(provider,fixture_id,side,observed_at,run_id,source_field_set,xg,xga,xga_method,shots,on_target)
     values('pitchapi',r->>0,case when pos=0 then 'home' else 'away' end,obs,batch,'pitchapi.full.v1',
      (r->>(2+pos))::numeric,(r->>(3-pos))::numeric,case when r->>2 is not null then 'opponent_xg' end,
      (r->>(4+pos))::smallint,(r->>(6+pos))::smallint);
   end loop;
 end loop;
 return 40;
end$$;
revoke all on function fga_core.save_strata(text,text,text,text,jsonb) from public,anon,authenticated,service_role;
grant execute on function fga_core.save_strata(text,text,text,text,jsonb) to fga_strata;
commit;
