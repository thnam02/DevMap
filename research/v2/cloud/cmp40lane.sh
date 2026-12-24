#!/bin/bash
# cloud/cmp40lane.sh LANE CPU PROJECT:RANK... (tier 1 d, B1C_PREREG.md "Worker count on the ten finished projects" (b);
# priorities of 23 Dec ~18:40Z): the 40-pair comparison of 11 against 31 workers. Each pair's ValueRTS map is recorded
# afresh with 11 workers (b1c_tools.py B1C_ROUND=cmp40 B1C_RECORD_AGAIN=1, ValueRTS only): rows go to
# results/b1c/PROJECT/tools-cmp40.jsonl, files to PL.WORK/b1c-cmp40/b1/ID12; the step-4 folder is checked unchanged; no
# tool row is superseded. One pair at a time, pinned to logical CPU CPU, which no other job shares
# (~/cloud-queue/b1ct.reserved_cpus.LANE, as cloud/vrlane.sh). Before each pair it waits for any running B1c unit still
# pinned to that CPU to end; nothing is killed. Keys b1ct-PROJECT-rN-cmp40-aK (outside the scheduler's key pattern). A
# pair without exit 0 is tried once more. The comparison itself is cloud/cmp40_compare.py.
lane=$1; cpu=$2; shift 2; PAIRS="$*"
RND=${CMP40_ROUND:-cmp40}   # (2026-12-24) cmp40b: the 11-against-11 control round
H=/home/thnam; V=$H/proviso-dev/research/v2; Q=$H/cloud-queue; LOG=$H/cloud-logs/cmp40lane-$lane.log; RES=${CMP40_RES:-4}
export XDG_RUNTIME_DIR=/run/user/$(id -u)
log() { echo "$(date -u +%FT%TZ) $*" >> $LOG; }
exec 9>/tmp/cmp40lane-$lane.lock; flock -n 9 || { echo "lane $lane already running"; exit 1; }
echo $cpu > $Q/b1ct.reserved_cpus.$lane
log "BEGIN pairs $PAIRS on CPU $cpu (lane $lane)"
on_cpu() {
  for u in $(systemctl --user list-units 'cj-b1ct-*' --no-legend --state=active | awk '{print $1}'); do
    c=$(systemctl --user show -p ExecStart --value $u | grep -o 'B1C_CPUS\?=[0-9,]*' | head -1 | cut -d= -f2)
    case "$u" in *-cmp40-*|*-cmp40b-*|*-vr11-*) [ "$c" = "$cpu" ] || continue ;; esac
    echo ",$c," | grep -q ",$cpu," && echo $u
  done; }
# (2026-12-24) a pair is done only with exit 0 AND its newest round row ok: a run that writes an error row still exits 0
# (datasette r2, 05:13Z: two lanes cloned the round's source copy at once, one got an empty clone)
row_ok() { python3 -c "
import json, sys
rs = [json.loads(l) for l in open('$V/results/b1c/$1/tools-$RND.jsonl') if json.loads(l).get('rank') == $2]
sys.exit(0 if rs and max(rs, key=lambda r: r['start'])['status'] == 'ok' else 1)" 2>/dev/null; }
done_ok() { grep -q '"exit": 0' $V/results/cloud/jobs/$1.json 2>/dev/null && row_ok $2 $3; }
used() { [ -f $V/results/cloud/jobs/$1.json ]; }
for pr in $PAIRS; do
  p=${pr%%:*}; rk=${pr##*:}
  # the interpreter per project as the scheduler's (cloud/b1c_sched.py PY): datasette the PC's Python build,
  # pygments and sqlglot B1's 86 packages, the others their nrbench venv
  case $p in datasette) PY=$H/proviso-work/venv-pcpy-datasette/bin/python ;;
    pygments|sqlglot) PY=$H/proviso-work/venv-b1c-86/bin/python ;;
    *) PY=$H/proviso-work/v2/nrbench-venvs/$p/bin/python ;; esac
  for a in 1 2; do
    key=b1ct-$p-r$rk-$RND-a$a
    if done_ok $key $p $rk; then break; fi
    if used $key; then [ $a = 2 ] && log "FAULT $key: two runs without a good row; left aside"; continue; fi
    w=0; while [ -n "$(on_cpu)" ]; do [ $w = 0 ] && log "WAIT $key: CPU $cpu held by $(on_cpu | tr '\n' ' ')"; w=1; sleep 30; done
    log "START $key load $(cut -d' ' -f1-3 /proc/loadavg)"
    bash $V/cloud/cjob.sh $key $RES 1 audit /usr/bin/env B1C_MACHINE=cloud PROVISO_TEST_TIMEOUT=3600 B1C_TOOLS= PROVISO_WORKERS=11 \
      B1C_ROUND=$RND B1C_RECORD_AGAIN=1 B1C_CPU=$cpu $PY -u $V/b1c_tools.py pair $p $rk >> $H/cloud-logs/b1ct-cjob.log 2>&1
    log "END $key rc $? load $(cut -d' ' -f1-3 /proc/loadavg) record $(grep -o '"exit": [-0-9]*' $V/results/cloud/jobs/$key.json 2>/dev/null)"
    done_ok $key $p $rk && break
    [ $a = 2 ] && log "FAULT $key: two runs without exit 0 and a good row; left aside"
  done
done
rm -f $Q/b1ct.reserved_cpus.$lane
log "DONE lane $lane"
