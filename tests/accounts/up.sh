ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
set -e; cd /tmp/be; B=$(ls -d /usr/lib/postgresql/*/bin); rm -rf pg
runuser -u postgres -- $B/initdb -D /tmp/be/pg -A trust >/dev/null; runuser -u postgres -- $B/pg_ctl -D /tmp/be/pg -o "-p 5499 -k /tmp/be" -l /tmp/be/pg.log -w start >/dev/null
Q="psql -h /tmp/be -p 5499 -U postgres -q -v ON_ERROR_STOP=1"
$Q -c "create role anon nologin; create role authenticated nologin; create role service_role nologin bypassrls; create role authenticator login noinherit; grant anon,authenticated,service_role to authenticator; create role supabase_auth_admin login createrole; create schema auth authorization supabase_auth_admin; grant usage on schema auth to anon,authenticated,service_role; grant usage on schema public to anon,authenticated,service_role; alter role supabase_auth_admin set search_path=auth; grant create on database postgres to supabase_auth_admin; alter default privileges in schema public grant all on tables to anon,authenticated"
SECRET=super-secret-jwt-token-with-at-least-32-characters
cat > env.sh <<X
export GOTRUE_DB_DRIVER=postgres DATABASE_URL="postgres://supabase_auth_admin@localhost:5499/postgres?sslmode=disable" GOTRUE_DB_DATABASE_URL="postgres://supabase_auth_admin@localhost:5499/postgres?sslmode=disable" GOTRUE_API_HOST=127.0.0.1 PORT=9999 GOTRUE_API_PORT=9999 API_EXTERNAL_URL=http://localhost:8130/auth/v1 GOTRUE_SITE_URL=http://localhost:8130/app/ GOTRUE_URI_ALLOW_LIST="http://localhost:8130/**" GOTRUE_JWT_SECRET=$SECRET GOTRUE_JWT_EXP=3600 GOTRUE_JWT_AUD=authenticated GOTRUE_JWT_DEFAULT_GROUP_NAME=authenticated GOTRUE_JWT_ADMIN_ROLES=service_role GOTRUE_EXTERNAL_EMAIL_ENABLED=true GOTRUE_MAILER_AUTOCONFIRM=\${CONFIRM:-false} GOTRUE_SMTP_HOST=127.0.0.1 GOTRUE_SMTP_PORT=2525 GOTRUE_SMTP_ADMIN_EMAIL=app@example.com GOTRUE_SMTP_SENDER_NAME=FoldiTrack GOTRUE_SMTP_MAX_FREQUENCY=1s GOTRUE_RATE_LIMIT_EMAIL_SENT=1000 GOTRUE_PASSWORD_MIN_LENGTH=8 GOTRUE_MAILER_URLPATHS_CONFIRMATION=/auth/v1/verify GOTRUE_MAILER_URLPATHS_RECOVERY=/auth/v1/verify GOTRUE_LOG_LEVEL=warn GOTRUE_SECURITY_REFRESH_TOKEN_ROTATION_ENABLED=true GOTRUE_SECURITY_REFRESH_TOKEN_REUSE_INTERVAL=10
X
. ./env.sh; ./auth migrate > mig.log 2>&1 || (tail -n 5 mig.log; exit 1)
$Q -f $ROOT/accounts.sql
cat > pgrst.conf <<X
db-uri = "postgres://authenticator@localhost:5499/postgres"
db-schemas = "public"
db-anon-role = "anon"
jwt-secret = "$SECRET"
server-port = 3999
X
echo up
