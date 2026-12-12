begin;
set local search_path=pg_catalog;
create table fga_core.cells (
  provider text not null check(provider='pitchapi'),
  run_id uuid primary key,
  actions_id text not null check(actions_id ~ '^[0-9]{1,20}$'),
  revision text not null check(revision ~ '^[a-f0-9]{40}$'),
  token_id text unique not null check(length(token_id) between 8 and 150),
  digest text not null check(digest ~ '^[a-f0-9]{64}$'),
  cell smallint not null check(cell between 0 and 47),
  observed_at timestamptz not null,
  inserted integer not null check(inserted>=0),
  matched integer not null check(matched>=0),
  corrections integer not null check(corrections>=0),
  unknown_teams integer not null check(unknown_teams>=0),
  missing_scores integer not null check(missing_scores>=0),
  excluded integer not null check(excluded>=0),
  unique(actions_id,cell),
  foreign key(provider,run_id) references fga_core.runs
);
create table fga_core.schedule (
  provider text not null check(provider='pitchapi'),
  run_id uuid not null,
  fixture_id text not null check(btrim(fixture_id)<>''),
  league_id text not null,
  home_id text not null,
  away_id text not null check(away_id<>home_id),
  kickoff timestamptz not null,
  observed_at timestamptz not null check(observed_at<kickoff),
  status text not null check(status='not_started'),
  primary key(run_id,fixture_id),
  foreign key(run_id) references fga_core.cells deferrable initially deferred,
  foreign key(provider,league_id) references fga_core.leagues,
  foreign key(provider,home_id) references fga_core.teams,
  foreign key(provider,away_id) references fga_core.teams
);
create index schedule_time on fga_core.schedule(kickoff,league_id);
create index schedule_match on fga_core.schedule(provider,fixture_id);
create index schedule_home on fga_core.schedule(provider,home_id);
create index schedule_away on fga_core.schedule(provider,away_id);
create index schedule_league on fga_core.schedule(provider,league_id);
do $$
declare t text;
begin
  foreach t in array array['cells','schedule'] loop
    execute format('alter table fga_core.%I enable row level security',t);
    execute format('alter table fga_core.%I force row level security',t);
    execute format('revoke all on fga_core.%I from public,anon,authenticated,service_role',t);
    execute format('grant select,insert on fga_core.%I to fga_import',t);
    execute format('create policy cell_access on fga_core.%I to fga_import using(provider=''pitchapi'') with check(provider=''pitchapi'')',t);
  end loop;
end $$;

grant update(status,ended_at,accepted,rejected) on fga_core.runs to fga_import;
create policy finalize_cell on fga_core.runs for update to fga_import
 using(provider='pitchapi' and job in ('FGA-012','FGA-013') and status='running')
 with check(provider='pitchapi' and status='ok');
create function fga_core.load_cell(j text, aid text, rev text, sha text, doc jsonb)
returns integer language plpgsql security invoker set search_path=pg_catalog,fga_core
set timezone='UTC' as $$
declare
  batch uuid:=gen_random_uuid();
  c int:=(doc->>'cell')::int;
  obs timestamptz:=(doc->>'observed')::timestamptz;
  item jsonb; l jsonb; team jsonb; k timestamptz;
  added int:=0; same_count int:=0; changed int:=0;
  unknown_count int:=(doc->'flags'->>0)::int;
  missing int:=(doc->'flags'->>1)::int;
  skipped int:=(doc->'flags'->>2)::int;
  lid text; season text; expected int;
begin
  if current_user<>'fga_import' or c not between 0 and 47 or obs is null
     or obs<clock_timestamp()-interval '10 minutes' or obs>clock_timestamp()+interval '10 seconds'
     or jsonb_array_length(doc->'leagues') is distinct from 20
     or jsonb_array_length(doc->'games')>900 then raise exception 'scope'; end if;
  perform pg_advisory_xact_lock(1493226102);
  if exists(select from cells where token_id=j or (actions_id=aid and cell=c))
    then raise exception 'replay' using errcode='23505'; end if;
  if (select count(*) from leagues x join jsonb_array_elements(doc->'leagues') a(v)
      on x.league_id=v->>0 and x.country_code=v->>1 and x.name=v->>2
      where provider='pitchapi')<>20 then raise exception 'mapping'; end if;
  if c<40 then
    lid:=doc->'leagues'->(c%20)->>0;
    season:=case when c=15 then '2026' when c=35 then '2025'
      when c<20 then '2026/2027' else '2025/2026' end;
    insert into seasons(provider,league_id,season_id) values('pitchapi',lid,season) on conflict do nothing;
    select count(*) into expected from fixtures where provider='pitchapi' and league_id=lid and season_id=season;
    if c=1 and expected=0 then raise exception 'pilot overlap unavailable'; end if;
  end if;
  if (select count(distinct value->>0) from jsonb_array_elements(doc->'games'))<>jsonb_array_length(doc->'games')
    then raise exception 'duplicate'; end if;
  insert into runs(provider,run_id,job,started_at) values('pitchapi',batch,case when c<40 then 'FGA-012' else 'FGA-013' end,least(obs,now()));
  for item in select value from jsonb_array_elements(doc->'games') loop
    k:=(item->>2)::timestamptz;
    l:=doc->'leagues'->((item->>1)::int);
    if c<40 then
      if (item->>1)::int<>c%20 or item->>7 is distinct from 'finished' or k>obs
        or k<'2024-01-01' or k>='2026-12-13' or item->>5 is null or item->>6 is null then raise exception 'result'; end if;
    else
      if item->>7 is distinct from 'not_started' or k<=obs or k::date<>date '2026-12-12'+(c-40)
        or item->>5 is not null or item->>6 is not null then raise exception 'schedule'; end if;
      if exists(select from fixtures where provider='pitchapi' and fixture_id=item->>0) then
        changed:=changed+1; continue;
      end if;
    end if;
    if exists(select from teams where provider='pitchapi' and
      ((team_id=item->3->>0 and name<>item->3->>1) or (team_id=item->4->>0 and name<>item->4->>1))) then
      unknown_count:=unknown_count+1; continue;
    end if;
    if c<40 and exists(select from fixtures where provider='pitchapi' and fixture_id=item->>0) then
      if exists(select from fixtures where provider='pitchapi' and fixture_id=item->>0
        and league_id=lid and season_id=season and home_id=item->3->>0 and away_id=item->4->>0
        and kickoff=k and status='finished' and home_goals=(item->>5)::int and away_goals=(item->>6)::int) then
        same_count:=same_count+1;
      else changed:=changed+1; end if;
      continue;
    end if;
    foreach team in array array[item->3,item->4] loop
      insert into teams values('pitchapi',team->>0,team->>1) on conflict do nothing;
    end loop;
    if c<40 then
      insert into fixtures(provider,fixture_id,league_id,season_id,home_id,away_id,kickoff,status,home_goals,away_goals,run_id,observed_at)
        values('pitchapi',item->>0,lid,season,item->3->>0,item->4->>0,k,'finished',(item->>5)::smallint,(item->>6)::smallint,batch,obs);
    else
      insert into schedule values('pitchapi',batch,item->>0,l->>0,item->3->>0,item->4->>0,k,obs,'not_started');
    end if;
    added:=added+1;
  end loop;
  if c=1 and (same_count<>expected or changed<>0 or added+same_count=0) then raise exception 'pilot mismatch'; end if;
  insert into cells values('pitchapi',batch,aid,rev,j,sha,c,obs,added,same_count,changed,unknown_count,missing,skipped);
  update runs set status='ok',ended_at=clock_timestamp(),accepted=added+same_count,
    rejected=changed+unknown_count+missing+skipped where provider='pitchapi' and run_id=batch;
  if not found then raise exception 'run'; end if;
  return added+same_count;
end $$;
revoke all on function fga_core.load_cell(text,text,text,text,jsonb) from public,anon,authenticated,service_role;
grant execute on function fga_core.load_cell(text,text,text,text,jsonb) to fga_import;
commit;
