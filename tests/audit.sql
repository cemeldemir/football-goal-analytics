with t as (select c.oid,c.relname,c.relrowsecurity,c.relforcerowsecurity,c.relnamespace from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname in ('fga_core','fga_lab') and c.relkind='r')
select count(*) as tables, count(*) filter(where relrowsecurity and relforcerowsecurity) as forced_rls,
(select count(*) from pg_policies where schemaname in ('fga_core','fga_lab')) as policies,
(select count(*) from t cross join (values ('anon'),('authenticated'),('service_role')) r(who) where has_schema_privilege(who,t.relnamespace,'USAGE,CREATE') or has_table_privilege(who,t.oid,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER')) as client_access,
(select count(*) from information_schema.table_privileges where table_schema in ('fga_lab','fga_core') and grantee='PUBLIC') as public_grants,
(select count(*) from information_schema.tables where table_schema='public' and table_type='BASE TABLE') as public_tables,
(select jsonb_object_agg(contype,n) from (select contype,count(*) n from pg_constraint where conrelid in (select oid from t) group by contype) counts) as constraints,
(select count(*) from pg_constraint where conrelid in (select oid from t) and not convalidated) as invalid,
(select is_generated from information_schema.columns where table_schema='fga_core' and table_name='fixtures' and column_name='btts') as btts,
(select count(*) from fga_core.providers)+
(select count(*) from fga_core.runs)+
(select count(*) from fga_core.leagues)+
(select count(*) from fga_core.seasons)+
(select count(*) from fga_core.teams)+
(select count(*) from fga_core.fixtures)+
(select count(*) from fga_core.stats)+
(select count(*) from fga_lab.btts_quotes)+
(select count(*) from fga_lab.features)+
(select count(*) from fga_lab.models)+
(select count(*) from fga_lab.predictions)+
(select count(*) from fga_lab.backtests)+
(select count(*) from fga_lab.simulations) as total_rows
from t;
