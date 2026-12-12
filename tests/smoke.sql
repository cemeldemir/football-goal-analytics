begin;
set local timezone='UTC';
do $test$
declare
  r uuid;
  f uuid;
  m uuid;
  k timestamptz := '2025-12-11 00:15:00+03';
  n integer;
begin
  insert into fga_core.providers values ('test',now(),'https://example.invalid');
  insert into fga_core.runs(provider,job) values ('test','synthetic') returning run_id into r;
  insert into fga_core.leagues values ('test','l','XX','Synthetic');
  insert into fga_core.seasons(provider,league_id,season_id) values ('test','l','2025');
  insert into fga_core.teams values ('test','a','A'),('test','b','B');
  insert into fga_core.fixtures(provider,fixture_id,league_id,season_id,home_id,away_id,kickoff,status,run_id,observed_at)
    values ('test','x','l','2025','a','b',k,'scheduled',r,k);
  begin
    insert into fga_core.fixtures(provider,fixture_id,league_id,season_id,home_id,away_id,kickoff,status,run_id,observed_at)
    values ('test','x','l','2025','a','b',k,'scheduled',r,k);
    raise exception 'duplicate fixture';
  exception when unique_violation then null; end;
    insert into fga_core.fixtures(provider,fixture_id,league_id,season_id,home_id,away_id,kickoff,status,run_id,observed_at)
    values ('test','x','l','2025','a','b',k,'scheduled',r,k) on conflict(provider,fixture_id) do nothing;
  if (select kickoff::date <> date '2025-12-10' or btts is not null from fga_core.fixtures where provider='test' and fixture_id='x') then
    raise exception 'date or pending label';
  end if;
  begin
    insert into fga_core.teams values ('test','a','A');
    raise exception 'duplicate';
  exception when unique_violation then null; end;
  begin
    update fga_core.fixtures set away_id='missing' where provider='test';
    raise exception 'foreign key';
  exception when foreign_key_violation then null; end;
  begin
    update fga_core.fixtures set home_goals=0 where provider='test';
    raise exception 'unplayed score';
  exception when check_violation then null; end;
  begin
    update fga_core.fixtures set status='finished' where provider='test';
    raise exception 'missing score';
  exception when check_violation then null; end;
  for n in 0..3 loop
    update fga_core.fixtures set status='finished',home_goals=n/2,away_goals=n%2 where provider='test';
    if (select btts is distinct from (n=3) from fga_core.fixtures where provider='test') then
      raise exception 'BTTS'; end if;
  end loop;
  insert into fga_core.stats(provider,fixture_id,side,observed_at,run_id,source_field_set,xg,shots)
    values('test','x','home',k,r,'test',0,null);
  begin
    update fga_core.stats set shots=1,on_target=2 where provider='test';
    raise exception 'shot bound';
  exception when check_violation then null; end;
  begin
    insert into fga_lab.btts_quotes values ('test','x',k,'test',r,'test',k,now(),2,2);
    raise exception 'at kickoff';
  exception when check_violation then null; end;
  insert into fga_lab.features(provider,fixture_id,kickoff,spec_version,latest_available_at,as_of,run_id)
    values ('test','x',k,'v1',k-interval '2h',k-interval '1h',r) returning snapshot_id into f;
  begin
    update fga_lab.features set latest_available_at=k where snapshot_id=f;
    raise exception 'future observation';
  exception when check_violation then null; end;
  insert into fga_lab.models(family,version,code_sha,trained_through)
    values('test','1',repeat('a',40),k-interval '2d') returning model_id into m;
  insert into fga_lab.predictions(model_id,trained_through,snapshot_id,as_of,kickoff,mode,probability)
    values(m,k-interval '2d',f,k-interval '1h',k,'replay',0);
  begin
    update fga_lab.predictions set mode='prospective' where model_id=m;
    raise exception 'retrospective';
  exception when check_violation then null; end;
  begin
    update fga_lab.predictions set probability=1.01 where model_id=m;
    raise exception 'probability';
  exception when check_violation then null; end;
end
$test$;
rollback;
