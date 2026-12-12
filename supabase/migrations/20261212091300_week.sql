begin;
set local search_path = pg_catalog;
create role fga_import nologin noinherit nobypassrls;
grant fga_import to postgres with inherit false, set true;
grant usage on schema fga_core to fga_import;
create table fga_core.receipts (
  jti text primary key check (length(jti) between 8 and 150),
  actions_run text not null unique check (actions_run ~ '^[0-9]{1,20}$'),
  revision text not null check (revision ~ '^[a-f0-9]{40}$'),
  digest text not null check (digest ~ '^[a-f0-9]{64}$'),
  provider text not null default 'pitchapi' check (provider='pitchapi'),
  run_id uuid not null unique,
  received_at timestamptz default clock_timestamp() not null,
  foreign key (provider,run_id) references fga_core.runs deferrable initially deferred
);
alter table fga_core.receipts enable row level security;
alter table fga_core.receipts force row level security;
revoke all on fga_core.receipts from public,anon,authenticated,service_role;
do $$
declare t text;
begin
  foreach t in array array['receipts','providers','runs','leagues','seasons','teams','fixtures'] loop
    execute format('grant select,insert on fga_core.%I to fga_import',t);
    execute format('create policy week_read on fga_core.%I for select to fga_import using (provider=''pitchapi'')',t);
    execute format('create policy week_write on fga_core.%I for insert to fga_import with check (provider=''pitchapi'')',t);
  end loop;
end $$;

create function fga_core.insert_week(token_id text, actions_id text, revision text, body_hash text, payload jsonb)
returns integer language plpgsql security invoker set search_path = pg_catalog, fga_core
set timezone = 'UTC' as $$
declare
  batch uuid := gen_random_uuid();
  obs timestamptz := (payload->>'observed')::timestamptz;
  n integer;
  current_count integer;
  league jsonb;
  game jsonb;
  team jsonb;
  k timestamptz;
begin
  if current_user <> 'fga_import' or obs is null or obs > clock_timestamp()+interval '10 seconds'
      or obs < clock_timestamp()-interval '10 minutes'
      or jsonb_array_length(payload->'leagues') is distinct from 20
      or jsonb_array_length(payload->'games') is distinct from 191 then
    raise exception 'invalid scope';
  end if;
  perform pg_advisory_xact_lock(1493226102);
  insert into receipts(jti,actions_run,revision,digest,run_id)
    values(token_id,actions_id,revision,body_hash,batch);
  insert into providers values ('pitchapi','2026-12-12T09:13:00Z','https://pitchapi.dev/terms')
    on conflict do nothing;
  insert into runs(provider,run_id,job,started_at,ended_at,status,accepted)
    values('pitchapi',batch,'FGA-010',least(obs,now()),clock_timestamp(),'ok',191);
  for league in select value from jsonb_array_elements(payload->'leagues') loop
    insert into leagues values ('pitchapi',league->>0,league->>1,league->>2) on conflict do nothing;
    if not exists (select from leagues where provider='pitchapi' and league_id=league->>0
                    and country_code=league->>1 and name=league->>2) then
      raise exception 'league conflict';
    end if;
    insert into seasons(provider,league_id,season_id)
      values('pitchapi',league->>0,league->>3) on conflict do nothing;
  end loop;
  select count(distinct value->>0) into n from jsonb_array_elements(payload->'games');
  if n<>191 then raise exception 'duplicate'; end if;
  for game in select value from jsonb_array_elements(payload->'games') loop
    league := payload->'leagues'->((game->>1)::integer);
    k := (game->>2)::timestamptz;
    if k < '2026-12-05T00:00Z' or k >= '2026-12-12T00:00Z' or game->>7 is distinct from 'finished' then
      raise exception 'outside window';
    end if;
    foreach team in array array[game->3,game->4] loop
      insert into teams values ('pitchapi',team->>0,team->>1) on conflict do nothing;
      if not exists(select from teams where provider='pitchapi' and team_id=team->>0 and name=team->>1)
        then raise exception 'team conflict'; end if;
    end loop;
    insert into fixtures(provider,fixture_id,league_id,season_id,home_id,away_id,kickoff,
                         status,home_goals,away_goals,run_id,observed_at)
      values('pitchapi',game->>0,league->>0,league->>3,game->3->>0,game->4->>0,k,
             'finished',(game->>5)::smallint,(game->>6)::smallint,batch,obs)
      on conflict (provider,fixture_id) do nothing;
    if not exists (select from fixtures where provider='pitchapi' and fixture_id=game->>0
      and league_id=league->>0 and season_id=league->>3 and kickoff=k and status='finished'
      and home_id=game->3->>0 and away_id=game->4->>0
      and home_goals=(game->>5)::smallint and away_goals=(game->>6)::smallint)
      then raise exception 'fixture conflict'; end if;
  end loop;
  select count(*), count(*) filter(where kickoff >= '2026-12-11T00:00Z')
    into n,current_count from fixtures where provider='pitchapi'
      and kickoff >= '2026-12-05T00:00Z' and kickoff < '2026-12-12T00:00Z';
  if n<>191 or current_count<>19 then raise exception 'unexpected totals'; end if;
  return n;
end $$;
revoke all on function fga_core.insert_week(text,text,text,text,jsonb) from public,anon,authenticated,service_role;
grant execute on function fga_core.insert_week(text,text,text,text,jsonb) to fga_import;
commit;
