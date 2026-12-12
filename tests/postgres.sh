#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
image=postgres@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67
container=$(docker run -d --rm --network none --tmpfs /var/lib/postgresql/data -e POSTGRES_HOST_AUTH_METHOD=trust "$image")
trap 'docker stop -t 1 "$container" >/dev/null' EXIT
for attempt in {1..40}; do
  if docker exec "$container" pg_isready -h 127.0.0.1 -U postgres >/dev/null; then break; fi
  sleep 1
done
run_sql() { docker exec -i "$container" psql -X -v ON_ERROR_STOP=1 -U postgres; }
run_sql <<'SQL'
show server_version;
create role anon;
create role authenticated;
create role service_role bypassrls;
SQL
run_sql < supabase/migrations/20261212062305_football.sql
run_sql < tests/smoke.sql
run_sql < tests/permissions.sql

run_sql < supabase/migrations/*_week.sql
run_sql < tests/week.sql

run_sql < supabase/migrations/*_cells.sql
run_sql < tests/cells.sql

run_sql < supabase/migrations/*_identity.sql
run_sql < tests/identity.sql

run_sql < supabase/migrations/*_gate.sql
run_sql < tests/identity.sql

run_sql < supabase/migrations/*_sample.sql
run_sql < tests/sample.sql
run_sql < supabase/migrations/*_lookup.sql
run_sql <<'SQL'
do $$begin
 if has_table_privilege('anon','fga_core.lookup_scope','select') or has_table_privilege('fga_sample','fga_core.lookup_scope','insert')
 or not has_table_privilege('fga_sample','fga_core.lookup_scope','select') then raise exception 'lookup scope';end if;
end$$;
SQL

run_sql < supabase/migrations/*_strata.sql
run_sql < tests/strata.sql

run_sql < supabase/migrations/*_panel.sql
run_sql < tests/panel.sql
