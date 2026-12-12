begin;
do $$
declare t record; who text; n int:=0; rows bigint;
begin
  for t in select c.oid,c.relrowsecurity,c.relforcerowsecurity,c.relnamespace
    from pg_class c join pg_namespace s on s.oid=c.relnamespace
    where s.nspname in ('fga_core','fga_lab') and c.relkind='r' loop
    n:=n+1;
    if not t.relrowsecurity or not t.relforcerowsecurity then raise exception 'RLS'; end if;
    foreach who in array array['anon','authenticated','service_role'] loop
      if has_schema_privilege(who,t.relnamespace,'USAGE,CREATE') or
         has_table_privilege(who,t.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER')
         then raise exception 'grant'; end if;
    end loop;
    execute format('select count(*) from %s',t.oid::regclass) into rows;
    if rows<>0 then raise exception 'unexpected rows'; end if;
  end loop;
  if n<>13 then raise exception 'count'; end if;
end $$;
-- Isolate RLS from ACL checks using a temporary local test role.
create role local_probe;
grant usage on schema fga_core to local_probe;
grant select,insert on fga_core.providers to local_probe;
insert into fga_core.providers values('test',now(),'https://example.invalid');
set local role local_probe;
do $$
begin
  if exists(select from fga_core.providers) then raise exception 'RLS read'; end if;
  begin
    insert into fga_core.providers values('other',now(),'https://example.invalid');
    raise exception 'RLS write';
  exception when insufficient_privilege then null; end;
end $$;
rollback;
