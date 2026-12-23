#!/bin/bash
# cloud/sqlrepeat.sh (user, 2026-12-23 ~15:10Z): the sqlalchemy trial's losses remained on both pairs (ranks 31 and 3), so
# one pair (rank 31) is repeated when dask and sympy have no run active. Waits for that (no cj-b1ct-dask-*/sympy-* unit
# active and none queued in /tmp/cloudjobs, checked twice 2 minutes apart), then runs cloud/sqltrial.sh with rank 31.
H=/home/thnam; V=$H/proviso-dev/research/v2; LOG=$H/cloud-logs/sqltrial.log
export XDG_RUNTIME_DIR=/run/user/$(id -u)
busy() { systemctl --user list-units 'cj-b1ct-dask-*' 'cj-b1ct-sympy-*' --no-legend --state=active | grep -q . || ls /tmp/cloudjobs 2>/dev/null | grep -q 'b1ct-\(dask\|sympy\)-'; }
echo "$(date -u +%FT%TZ) REPEAT waiting: rank 31 once dask and sympy have no run active" >> $LOG
while true; do
  if ! busy; then sleep 120; busy || break; fi
  sleep 300
done
echo "$(date -u +%FT%TZ) REPEAT start (dask and sympy idle)" >> $LOG
SQLTRIAL_RANKS=31 bash $V/cloud/sqltrial.sh
