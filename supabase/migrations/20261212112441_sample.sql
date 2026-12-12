begin;
create role fga_sample nologin noinherit nobypassrls;
grant fga_sample to postgres with inherit false, set true;
grant usage on schema fga_core to fga_sample;
create table fga_core.sample_scope (
 provider text not null check(provider='pitchapi'),fixture_id text not null,
 slot smallint primary key check(slot between 1 and 6),
 unique(provider,fixture_id),foreign key(provider,fixture_id) references fga_core.fixtures
);
alter table fga_core.sample_scope enable row level security;
alter table fga_core.sample_scope force row level security;
revoke all on fga_core.sample_scope from public,anon,authenticated,service_role,fga_import;
grant select on fga_core.sample_scope to fga_sample;
create policy sample_read on fga_core.sample_scope for select to fga_sample using(true);
grant select(provider,fixture_id,status,kickoff) on fga_core.fixtures to fga_sample;
create policy sample_final on fga_core.fixtures for select to fga_sample using(status='finished' and (provider,fixture_id) in (select provider,fixture_id from fga_core.sample_scope));
grant insert on fga_core.stats,fga_core.runs,fga_core.receipts to fga_sample;
create policy sample_runs on fga_core.runs for insert to fga_sample with check(provider='pitchapi' and job='FGA-014' and accepted=12 and status='ok');
create policy sample_receipts on fga_core.receipts for insert to fga_sample with check(provider='pitchapi');
create policy sample_stats on fga_core.stats for insert to fga_sample with check(provider='pitchapi' and source_field_set='pitchapi.full.v1' and (provider,fixture_id) in (select provider,fixture_id from fga_core.sample_scope));
create unique index sample_once on fga_core.stats(provider,fixture_id,side) where source_field_set='pitchapi.full.v1';
create function fga_core.save_sample(token text,aid text,rev text,sha text,doc jsonb)
returns integer language plpgsql security invoker set search_path=pg_catalog,fga_core as $$
declare batch uuid:=gen_random_uuid(); r jsonb; obs timestamptz; pos int; other int;
begin
 if current_user<>'fga_sample' or jsonb_typeof(doc) is distinct from 'array' or jsonb_array_length(doc)<>6
 or (select count(distinct value->>0) from jsonb_array_elements(doc))<>6 then raise exception 'scope'; end if;
 insert into runs(provider,run_id,job,status,ended_at,accepted) values('pitchapi',batch,'FGA-014','ok',now(),12);
 insert into receipts(jti,actions_run,revision,digest,run_id) values(token,aid,rev,sha,batch);
 for r in select value from jsonb_array_elements(doc) loop
   obs:=(r->>1)::timestamptz;
   if obs is null or obs>clock_timestamp() or obs<clock_timestamp()-interval '10 minutes'
   or not exists(select from fixtures where provider='pitchapi' and fixture_id=r->>0 and status='finished' and kickoff<obs)
   or jsonb_array_length(r)<>8 or (r->>2 is null)<>(r->>3 is null)
   or (r->>4 is null)<>(r->>5 is null) or (r->>6 is null)<>(r->>7 is null)
   or (r->>4 is null and r->>6 is not null)
   or (r->>2 is null and r->>4 is null) then raise exception 'invalid';end if;
   for pos in 0..1 loop
     other:=1-pos;
     insert into stats(provider,fixture_id,side,observed_at,run_id,source_field_set,xg,xga,xga_method,shots,on_target)
     values('pitchapi',r->>0,case when pos=0 then 'home' else 'away' end,obs,batch,'pitchapi.full.v1',
      (r->>(2+pos))::numeric,(r->>(2+other))::numeric,case when r->>2 is not null then 'opponent_xg' end,
      (r->>(4+pos))::smallint,(r->>(6+pos))::smallint);
   end loop;
 end loop;
 return 12;
end$$;
revoke all on function fga_core.save_sample(text,text,text,text,jsonb) from public,anon,authenticated,service_role;
grant execute on function fga_core.save_sample(text,text,text,text,jsonb) to fga_sample;
commit;
