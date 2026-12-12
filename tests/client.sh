#!/usr/bin/env bash
set -eu
sock=$(mktemp -d /tmp/pgsock.XXXXXX)
container=$(docker run --rm -d --network none --tmpfs /var/lib/postgresql/data -v "$sock:/var/run/postgresql" -e POSTGRES_HOST_AUTH_METHOD=trust postgres@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67)
trap 'docker stop -t 1 "$container" >/dev/null' EXIT
for attempt in {1..30}; do docker exec "$container" pg_isready -h 127.0.0.1 -U postgres >/dev/null && break; sleep 1; done
docker exec -i "$container" psql -Xq -U postgres -v ON_ERROR_STOP=1 <<< 'create role anon; create role authenticated; create role service_role bypassrls;'
for f in supabase/migrations/*.sql;do docker exec -i "$container" psql -Xq -U postgres -v ON_ERROR_STOP=1 < "$f";done
SOCK=$sock node --input-type=module <<'JS'
import postgres from 'postgres'
const sql=postgres({host:process.env.SOCK,user:'postgres',database:'postgres',prepare:false,max:1})
const body='{"games":[]}'
await sql.begin(async tx=>{
 await tx`set local role fga_import`
 const [row]=await tx`select jsonb_typeof(${body}::jsonb) before,jsonb_typeof(${body}::text::jsonb) after,current_user`
 if(row.after!=="object"||row.current_user!=="fga_import")throw Error("binding")
})
await sql.end()
JS
