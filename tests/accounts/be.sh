ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# start everything fresh; site built with accounts on, into /tmp/site
runuser -u postgres -- $(ls -d /usr/lib/postgresql/*/bin)/pg_ctl -D /tmp/be/pg stop -m immediate >/dev/null 2>&1
for f in /tmp/be/*.pid; do [ -f $f ] && kill $(cat $f) 2>/dev/null; rm -f $f; done; rm -f /tmp/be/down
bash $ROOT/tests/accounts/up.sh
rm -rf /tmp/site && cp -r $ROOT /tmp/site && cd /tmp/site && echo '{"operator":"Test Person","contact":"help@example.com","place":"Testland","feedbackKey":"testkey","accountsUrl":"http://localhost:8130","accountsKey":"anonkey"}' > site.json && python3 build.py
cd /tmp/be && . ./env.sh && (setsid ./auth > auth.log 2>&1 & echo $! > a.pid); (setsid ./postgrest pgrst.conf > rest.log 2>&1 & echo $! > r.pid); (setsid python3 $ROOT/tests/accounts/gate.py /tmp/site/docs > gate.log 2>&1 & echo $! > g.pid); sleep 4; tail -n 2 auth.log; tail -n 2 rest.log
