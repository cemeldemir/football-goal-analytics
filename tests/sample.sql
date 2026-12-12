begin;
insert into fga_core.providers values('pitchapi',now(),'https://example.invalid');
insert into fga_core.leagues values('pitchapi','l','XX','L');
insert into fga_core.seasons values('pitchapi','l','2026');
insert into fga_core.teams select 'pitchapi',i,i from unnest(array['a','b']) i;
insert into fga_core.runs(provider,run_id,job) values('pitchapi',md5('r')::uuid,'test');
insert into fga_core.fixtures(provider,fixture_id,league_id,season_id,home_id,away_id,kickoff,status,home_goals,away_goals,run_id,observed_at)
 select 'pitchapi',i,'l','2026','a','b',now()-interval '1 day','finished',1,0,md5('r')::uuid,now() from generate_series(1,7)i;
insert into fga_core.sample_scope select 'pitchapi',i,i from generate_series(1,6)i;
set local role fga_sample;
do $$
declare d jsonb; v text:=repeat('a',40); h text:=repeat('a',64);
begin
 select jsonb_agg(jsonb_build_array(i::text,now(),0,1.1,2,3,0,2) order by i) into d from generate_series(1,6)i;
 begin
 perform fga_core.save_sample('test-001','1',v,h,jsonb_set(d,'{0,6}','9'));
 raise exception 'shots';
 exception when check_violation then null; end;
 begin
 perform fga_core.save_sample('test-001','1',v,h,jsonb_set(d,'{0,0}','"7"'));
 raise exception 'scope';
 exception when raise_exception then if sqlerrm<>'invalid' then raise;end if;end;
 d:=jsonb_set(jsonb_set(d,'{0,2}','null'),'{0,3}','null');
 perform fga_core.save_sample('test-001','1',v,h,d);
 begin
 perform fga_core.save_sample('test-002','2',v,h,d);
 raise exception 'replay';
 exception when unique_violation then null;end;
 if has_table_privilege('anon','fga_core.sample_scope','select') or has_table_privilege('fga_sample','fga_core.fixtures','insert') then raise exception 'grants';end if;
end$$;
reset role;
do $$begin
 if (select count(*) from fga_core.stats)<>12 or (select count(xga) from fga_core.stats)<>10 or (select count(*) from fga_core.stats where xga=0)<>5 then raise exception 'metrics';end if;
end$$;
rollback;
