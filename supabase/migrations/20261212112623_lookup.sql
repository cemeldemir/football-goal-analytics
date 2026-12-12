begin;
create table fga_core.lookup_scope (
 provider text not null check(provider='pitchapi'), league_id text not null,
 home_id text not null,away_id text not null check(home_id<>away_id),
 primary key(provider,league_id,home_id,away_id),
 foreign key(provider,league_id) references fga_core.leagues,
 foreign key(provider,home_id) references fga_core.teams,
 foreign key(provider,away_id) references fga_core.teams
);
alter table fga_core.lookup_scope enable row level security;
alter table fga_core.lookup_scope force row level security;
revoke all on fga_core.lookup_scope from public,anon,authenticated,service_role,fga_import;
grant select on fga_core.lookup_scope to fga_sample;
create policy lookup_read on fga_core.lookup_scope for select to fga_sample using(provider='pitchapi');
commit;
