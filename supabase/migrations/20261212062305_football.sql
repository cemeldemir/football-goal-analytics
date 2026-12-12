-- FGA-008. One-time, transactional migration. No shared or public objects.
begin;
set local search_path = pg_catalog;
set local timezone = 'UTC';
create schema fga_core;
create schema fga_lab;
revoke all on schema fga_core, fga_lab from public, anon, authenticated, service_role;
alter default privileges in schema fga_core, fga_lab revoke all on tables from public, anon, authenticated, service_role;

create table fga_core.providers (
  provider text primary key check (provider ~ '^[a-z][a-z0-9_]{0,62}$'),
  terms_checked_at timestamptz not null,
  terms_url text not null check (terms_url like 'https://%')
);
create table fga_core.runs (
  provider text references fga_core.providers,
  run_id uuid default gen_random_uuid(),
  job text not null check (btrim(job) <> ''),
  started_at timestamptz not null default now(),
  ended_at timestamptz,
  status text not null default 'running' check (status in ('running','ok','failed')),
  accepted integer not null default 0 check (accepted >= 0),
  rejected integer not null default 0 check (rejected >= 0),
  primary key(provider,run_id),
  check ((status='running') = (ended_at is null)),
  check (ended_at >= started_at)
);
create table fga_core.leagues (
  provider text references fga_core.providers,
  league_id text check (btrim(league_id) <> ''),
  country_code text not null check (btrim(country_code) <> ''),
  name text not null check (btrim(name) <> ''),
  primary key(provider,league_id)
);
create table fga_core.seasons (
  provider text,
  league_id text,
  season_id text check (btrim(season_id) <> ''),
  starts_on date,
  ends_on date,
  primary key(provider,league_id,season_id),
  foreign key(provider,league_id) references fga_core.leagues,
  check (ends_on >= starts_on)
);
create table fga_core.teams (
  provider text references fga_core.providers,
  team_id text check (btrim(team_id) <> ''),
  name text not null check (btrim(name) <> ''),
  primary key(provider,team_id)
);
create table fga_core.fixtures (
  provider text,
  fixture_id text check (btrim(fixture_id) <> ''),
  league_id text not null,
  season_id text not null,
  home_id text not null,
  away_id text not null,
  kickoff timestamptz not null,
  status text not null check(status in ('scheduled','live','postponed','cancelled','finished')),
  home_goals smallint check(home_goals >= 0),
  away_goals smallint check(away_goals >= 0),
  btts boolean generated always as
    (case when status='finished' and home_goals is not null and away_goals is not null
          then home_goals>0 and away_goals>0 end) stored,
  run_id uuid not null,
  observed_at timestamptz not null,
  ingested_at timestamptz not null default clock_timestamp(),
  primary key(provider,fixture_id),
  unique(provider,fixture_id,kickoff),
  foreign key(provider,league_id,season_id) references fga_core.seasons,
  foreign key(provider,home_id) references fga_core.teams,
  foreign key(provider,away_id) references fga_core.teams,
  foreign key(provider,run_id) references fga_core.runs,
  check (home_id <> away_id),
  check (status <> 'finished' or observed_at >= kickoff),
  check (observed_at <= ingested_at),
  check ((status='finished' and home_goals is not null and away_goals is not null)
      or (status<>'finished' and home_goals is null and away_goals is null))
);
create index fixtures_day on fga_core.fixtures(kickoff,provider,league_id);
create index fixtures_season on fga_core.fixtures(provider,league_id,season_id);
create index fixtures_home on fga_core.fixtures(provider,home_id,kickoff);
create index fixtures_away on fga_core.fixtures(provider,away_id,kickoff);
create index fixtures_run on fga_core.fixtures(provider,run_id);

create table fga_core.stats (
  provider text,
  fixture_id text,
  side text check(side in ('home','away')),
  observed_at timestamptz,
  ingested_at timestamptz not null default clock_timestamp(),
  run_id uuid not null,
  source_field_set text not null check (btrim(source_field_set)<>''),
  xg numeric check(xg >= 0 and xg < 'Infinity'::numeric),
  xga numeric check(xga >= 0 and xga < 'Infinity'::numeric),
  xga_method text check(xga_method in ('reported','opponent_xg')),
  shots smallint check(shots >= 0),
  on_target smallint check(on_target >= 0 and on_target <= shots),
  primary key(provider,fixture_id,side,observed_at),
  foreign key(provider,fixture_id) references fga_core.fixtures,
  foreign key(provider,run_id) references fga_core.runs,
  check ((xga is null)=(xga_method is null)),
  check (observed_at <= ingested_at)
);
create index stats_run on fga_core.stats(provider,run_id);

-- Separate quote provider and match identity. No inference from final results.
create table fga_lab.btts_quotes (
  provider text not null,
  fixture_id text not null,
  kickoff timestamptz not null,
  quote_provider text not null,
  run_id uuid not null,
  book text not null check(btrim(book)<>''),
  observed_at timestamptz not null,
  ingested_at timestamptz not null default clock_timestamp(),
  yes_decimal numeric not null check(yes_decimal > 1 and yes_decimal < 'Infinity'::numeric),
  no_decimal numeric not null check(no_decimal > 1 and no_decimal < 'Infinity'::numeric),
  primary key(provider,fixture_id,quote_provider,book,observed_at),
  foreign key(provider,fixture_id,kickoff) references fga_core.fixtures(provider,fixture_id,kickoff),
  foreign key(quote_provider,run_id) references fga_core.runs,
  check(observed_at < kickoff and observed_at <= ingested_at)
);
create index quotes_run on fga_lab.btts_quotes(quote_provider,run_id);

create table fga_lab.features (
  snapshot_id uuid primary key default gen_random_uuid(),
  provider text not null,
  fixture_id text not null,
  kickoff timestamptz not null,
  spec_version text not null check(btrim(spec_version)<>''),
  latest_available_at timestamptz not null,
  as_of timestamptz not null,
  computed_at timestamptz not null default clock_timestamp(),
  run_id uuid not null,
  home_rate numeric check(home_rate>=0 and home_rate<'Infinity'::numeric),
  away_rate numeric check(away_rate>=0 and away_rate<'Infinity'::numeric),
  unique(provider,fixture_id,as_of,spec_version),
  unique(snapshot_id,as_of,kickoff),
  foreign key(provider,fixture_id,kickoff) references fga_core.fixtures(provider,fixture_id,kickoff),
  foreign key(provider,run_id) references fga_core.runs,
  check(latest_available_at <= as_of and as_of < kickoff and as_of <= computed_at)
);
create index features_run on fga_lab.features(provider,run_id);

create table fga_lab.models (
  model_id uuid primary key default gen_random_uuid(),
  family text not null check(btrim(family)<>''),
  version text not null check(btrim(version)<>''),
  code_sha text not null check(code_sha ~ '^[a-f0-9]{40}$'),
  trained_through timestamptz not null,
  registered_at timestamptz not null default clock_timestamp(),
  unique(family,version),
  unique(model_id,trained_through),
  check(trained_through <= registered_at)
);
create table fga_lab.predictions (
  model_id uuid,
  trained_through timestamptz not null,
  snapshot_id uuid,
  as_of timestamptz not null,
  kickoff timestamptz not null,
  generated_at timestamptz not null default clock_timestamp(),
  mode text not null check(mode in ('replay','prospective')),
  probability numeric not null check(probability between 0 and 1),
  calibrated numeric check(calibrated between 0 and 1),
  calibration_version text,
  primary key(model_id,snapshot_id,mode),
  foreign key(model_id,trained_through) references fga_lab.models(model_id,trained_through),
  foreign key(snapshot_id,as_of,kickoff) references fga_lab.features(snapshot_id,as_of,kickoff),
  check(trained_through < as_of and as_of <= generated_at),
  check(mode='replay' or generated_at < kickoff),
  check((calibrated is null)=(calibration_version is null))
);
create index predictions_snapshot on fga_lab.predictions(snapshot_id);
create table fga_lab.backtests (
  backtest_id uuid primary key default gen_random_uuid(),
  model_id uuid not null,
  trained_through timestamptz not null,
  test_start timestamptz not null,
  test_end timestamptz not null,
  evaluated_at timestamptz not null default clock_timestamp(),
  sample_size integer not null check(sample_size > 0),
  brier numeric not null check(brier between 0 and 1),
  calibration_version text,
  foreign key(model_id,trained_through) references fga_lab.models(model_id,trained_through),
  check(trained_through < test_start and test_start < test_end and test_end <= evaluated_at)
);
create index backtests_model on fga_lab.backtests(model_id);
create table fga_lab.simulations (
  simulation_id uuid primary key default gen_random_uuid(),
  backtest_id uuid not null references fga_lab.backtests,
  rule_version text not null check(btrim(rule_version)<>''),
  threshold numeric not null check(threshold between 0 and 1),
  simulated_at timestamptz not null default clock_timestamp()
);
create index simulations_test on fga_lab.simulations(backtest_id);

-- No policies or client grants. A future writer requires separate review.
do $guard$
declare t record;
begin
  for t in select schemaname,tablename from pg_tables
           where schemaname in ('fga_core','fga_lab') loop
    execute format('alter table %I.%I enable row level security',t.schemaname,t.tablename);
    execute format('alter table %I.%I force row level security',t.schemaname,t.tablename);
  end loop;
end
$guard$;
revoke all on all tables in schema fga_core, fga_lab from public, anon, authenticated, service_role;
commit;
