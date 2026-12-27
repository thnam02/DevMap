#!/bin/bash
# cloud/vrlane.sh PROJECT LANE CPU RANK... (user, 2026-12-23 ~18:40Z; B1C_PREREG.md, tier 1 c): ValueRTS-only reruns of
# PROJECT at 11 workers, one pair at a time, pinned to logical CPU CPU (B1C_CPU, as the project's own B1c runs), which no
# other job shares: ~/cloud-queue/b1ct.reserved_cpus.LANE holds it (cloud/b1ct_sched.py places no run there and keeps
# one place of its cap per lane). Before each pair it waits for any running B1c unit still pinned to that CPU (a later-
# round run placed before the reservation) to end; nothing is killed. Keys b1ct-PROJECT-rN-vr11-aK (outside the
# scheduler's key pattern). Load average logged at the start and end of each pair; a pair without exit 0 is tried once more.
p=$1; lane=$2; cpu=$3; shift 3; RANKS="$*"
H=/home/thnam; V=$H/proviso-dev/research/v2; Q=$H/cloud-queue; LOG=$H/cloud-logs/vrlane-$lane.log
PY=$H/proviso-work/v2/nrbench-venvs/$p/bin/python; RES=${VRLANE_RES:-4}
export XDG_RUNTIME_DIR=/run/user/$(id -u)
log() { echo "$(date -u +%FT%TZ) $*" >> $LOG; }
exec 9>/tmp/vrlane-$lane.lock; flock -n 9 || { echo "lane $lane already running"; exit 1; }
echo $cpu > $Q/b1ct.reserved_cpus.$lane
log "BEGIN $p ranks $RANKS on CPU $cpu (lane $lane)"
on_cpu() {   # running B1c units (other than this lane's) whose command pins them to the CPU
  for u in $(systemctl --user list-units 'cj-b1ct-*' --no-legend --state=active | awk '{print $1}'); do
    c=$(systemctl --user show -p ExecStart --value $u | grep -o 'B1C_CPUS\?=[0-9,]*' | head -1 | cut -d= -f2)
    case "$u" in *-vr11-*) [ "$c" = "$cpu" ] || continue ;; esac
    echo ",$c," | grep -q ",$cpu," && echo $u
  done; }
done_ok() { grep -q '"exit": 0' $V/results/cloud/jobs/$1.json 2>/dev/null; }
for rk in $RANKS; do
  for a in 1 2; do
    key=b1ct-$p-r$rk-vr11-a$a
    if done_ok $key; then break; fi
    w=0; while [ -n "$(on_cpu)" ]; do [ $w = 0 ] && log "WAIT $key: CPU $cpu held by $(on_cpu | tr '\n' ' ')"; w=1; sleep 30; done
    log "START $key load $(cut -d' ' -f1-3 /proc/loadavg)"
    bash $V/cloud/cjob.sh $key $RES 1 audit /usr/bin/env B1C_MACHINE=cloud PROVISO_TEST_TIMEOUT=3600 B1C_TOOLS= PROVISO_WORKERS=11 \
      B1C_CPU=$cpu $PY -u $V/b1c_tools.py pair $p $rk >> $H/cloud-logs/b1ct-cjob.log 2>&1
    log "END $key rc $? load $(cut -d' ' -f1-3 /proc/loadavg) record $(grep -o '"exit": [-0-9]*' $V/results/cloud/jobs/$key.json 2>/dev/null)"
    done_ok $key && break
    [ $a = 2 ] && log "FAULT $key: two runs without exit 0; left aside"
  done
done
rm -f $Q/b1ct.reserved_cpus.$lane
log "DONE lane $lane"
