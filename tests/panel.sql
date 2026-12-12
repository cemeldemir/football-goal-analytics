begin;
insert into fga_core.providers values('pitchapi',now(),'https://example.invalid');
insert into fga_core.leagues values('pitchapi','l','XX','L');
insert into fga_core.seasons select 'pitchapi','l',i::text from generate_series(1,100)i;
insert into fga_core.teams select 'pitchapi',i,i from unnest(array['a','b'])i;
insert into fga_core.runs(provider,run_id,job) values('pitchapi',md5('r')::uuid,'test');
insert into fga_core.fixtures(provider,fixture_id,league_id,season_id,home_id,away_id,kickoff,status,home_goals,away_goals,run_id,observed_at)
 select 'pitchapi',i,'l',i,'a','b',now()-interval '1 day','finished',1,0,md5('r')::uuid,now() from generate_series(1,100)i;
insert into fga_core.panel select i,'pitchapi',i,'l',i from generate_series(1,100)i;
set local role fga_panel;
do $$
declare d jsonb;v text:=repeat('a',40);h text:=repeat('b',64);
begin
 select jsonb_agg(jsonb_build_array(i::text,now(),0,1.1,2,3,0,2,'PPPM',false) order by i) into d from generate_series(1,100)i;
 begin
 perform fga_core.save_panel('test-001','1',v,h,jsonb_set(d,'{99,6}','9'));
 raise exception 'shots';
 exception when check_violation then null;end;
 begin
 perform fga_core.save_panel('test-001','1',v,h,jsonb_set(d,'{0,0}','"101"'));
 raise exception 'scope';
 exception when no_data_found then null;end;
 d:=jsonb_set(d,'{0}',jsonb_build_array('1',now(),null,null,null,null,null,null,'MICM',false));
 perform fga_core.save_panel('test-001','1',v,h,d);
 begin
 perform fga_core.save_panel('test-002','2',v,h,d);
 raise exception 'replay';
 exception when raise_exception then if sqlerrm<>'scope' then raise;end if;end;
 if has_table_privilege('anon','fga_core.panel','select') or has_table_privilege('fga_panel','fga_core.panel','update') then raise exception 'grants';end if;
end$$;
reset role;
do $$begin
 if (select count(*) from fga_core.stats)<>198 or (select count(*) from fga_core.panel_quality)<>100 or (select count(*) from fga_core.stats where xga=0)<>99 then raise exception 'metrics';end if;
end$$;
rollback;
