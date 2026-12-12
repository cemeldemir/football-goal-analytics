begin;
insert into fga_core.providers values('pitchapi',now(),'https://example.invalid');
insert into fga_core.leagues values('pitchapi','l','XX','L');
insert into fga_core.seasons values('pitchapi','l','2026/2027');
insert into fga_core.teams select 'pitchapi',i,i from unnest(array['a','b','c','d']) i;
insert into fga_core.runs(provider,run_id,job) values('pitchapi',md5('r')::uuid,'test');
insert into fga_core.cells values('pitchapi',md5('r')::uuid,'1',repeat('a',40),'test-token',repeat('b',64),40,now(),2,0,0,0,0,0);
insert into fga_core.schedule select 'pitchapi',md5('r')::uuid,i,'l','a',i,'2026-12-12 21:00Z','2026-12-11','not_started' from unnest(array['b','c']) i;
do $$begin
 if (select count(*) from fga_core.canonical_v1 where quarantined)<>2 then raise exception 'collision';end if;
 insert into fga_core.identity_reviews values('pitchapi','l','2026/2027','c','b','2026-08-01','2027-07-01','https://example.org','https://example.com');
 if (select count(*) from fga_core.canonical_v1 where not quarantined and raw_count=2 and cardinality(source_ids)=2)<>1 then raise exception 'alias';end if;
 if has_table_privilege('anon','fga_core.canonical_v1','select') or has_table_privilege('authenticated','fga_core.identity_reviews','select') then raise exception 'access';end if;
 update fga_core.identity_reviews set valid_until='2026-12-12';
 if (select count(*) from fga_core.canonical_v1 where quarantined)<>2 then raise exception 'date';end if;
end$$;
rollback;
