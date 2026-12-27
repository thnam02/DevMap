#!/bin/bash
# cloud/tmcglane.sh LANE CPU PROJECT:RANK... (user, 2026-12-24; B1C_PREREG.md 85a4ff329 item 3; tier 1, before scoring):
# testmon rerun with the cwd plugin (plug/cwdguard.py, PROVISO_TESTMON_CWDGUARD=1) on B1c rows whose testmon recording is
# short (datasette, loguru). Run as a later round of the pair (b1c_tools.py B1C_ROUND=tmcg, B1C_TOOLS=testmon): it starts
# from a copy of the step-4 map (ValueRTS is not recorded again; its entries in these rows are a by-product, not
# scored), writes to PL.WORK/b1c-tmcg/b1/ID12 and results/b1c/PROJECT/tools-tmcg.jsonl, and checks the step-4 folder
# unchanged, so nothing of the stored pair is removed. One pair at a time on a reserved CPU (as vrlane.sh); waits for
# units pinned to that CPU to end, kills nothing. Keys b1ct-PROJECT-rN-tmcg-aK (outside the scheduler's pattern); a pair
# without exit 0 is tried once more.
lane=$1; cpu=$2; shift 2; PAIRS="$*"
H=/home/thnam; V=$H/proviso-dev/research/v2; Q=$H/cloud-queue; LOG=$H/cloud-logs/tmcglane-$lane.log; RES=${TMCG_RES:-3}
export XDG_RUNTIME_DIR=/run/user/$(id -u)
log() { echo "$(date -u +%FT%TZ) $*" >> $LOG; }
exec 9>/tmp/tmcglane-$lane.lock; flock -n 9 || { echo "lane $lane already running"; exit 1; }
echo $cpu > $Q/b1ct.reserved_cpus.$lane
log "BEGIN pairs $PAIRS on CPU $cpu (lane $lane)"
on_cpu() {
  for u in $(systemctl --user list-units 'cj-b1ct-*' --no-legend --state=active | awk '{print $1}'); do
    c=$(systemctl --user show -p ExecStart --value $u | grep -o 'B1C_CPUS\?=[0-9,]*' | head -1 | cut -d= -f2)
    case "$u" in *-tmcg-*|*-cmp40-*|*-vr11-*) [ "$c" = "$cpu" ] || continue ;; esac
    echo ",$c," | grep -q ",$cpu," && echo $u
  done; }
done_ok() { grep -q '"exit": 0' $V/results/cloud/jobs/$1.json 2>/dev/null; }
for pr in $PAIRS; do
  p=${pr%%:*}; rk=${pr##*:}
  # the interpreter per project as the scheduler's (cloud/b1c_sched.py PY): datasette the PC's Python build,
  # pygments and sqlglot B1's 86 packages, the others their nrbench venv
  case $p in datasette) PY=$H/proviso-work/venv-pcpy-datasette/bin/python ;;
    pygments|sqlglot) PY=$H/proviso-work/venv-b1c-86/bin/python ;;
    *) PY=$H/proviso-work/v2/nrbench-venvs/$p/bin/python ;; esac
  for a in 1 2; do
    key=b1ct-$p-r$rk-tmcg-a$a
    if done_ok $key; then break; fi
    w=0; while [ -n "$(on_cpu)" ]; do [ $w = 0 ] && log "WAIT $key: CPU $cpu held by $(on_cpu | tr '\n' ' ')"; w=1; sleep 30; done
    log "START $key load $(cut -d' ' -f1-3 /proc/loadavg)"
    bash $V/cloud/cjob.sh $key $RES 1 audit /usr/bin/env B1C_MACHINE=cloud PROVISO_TEST_TIMEOUT=3600 B1C_TOOLS=testmon \
      PROVISO_WORKERS=11 B1C_ROUND=tmcg PROVISO_TESTMON_CWDGUARD=1 B1C_CPU=$cpu $PY -u $V/b1c_tools.py pair $p $rk >> $H/cloud-logs/b1ct-cjob.log 2>&1
    log "END $key rc $? load $(cut -d' ' -f1-3 /proc/loadavg) record $(grep -o '"exit": [-0-9]*' $V/results/cloud/jobs/$key.json 2>/dev/null)"
    done_ok $key && break
    [ $a = 2 ] && log "FAULT $key: two runs without exit 0; left aside"
  done
done
rm -f $Q/b1ct.reserved_cpus.$lane
log "DONE lane $lane"
