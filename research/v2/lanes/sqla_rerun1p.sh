#!/bin/bash
# sqla_rerun1p.sh (user, 2026-12-11, option (b)): B1 sqlalchemy's 15 pairs before the general rule (ranks 0-14, whose
# NameRTS and EkstaP runs stopped at collection on the two *_py314.py files) rerun for both tools ONE PROCESS at a time
# with the rule on, as ranks 15-51 ran, so sqlalchemy is one mode throughout (b1_tool_rerun.py, tag cfgx1p; the failed
# 11 Dec isolation attempt stays in tools_rerun_cfgx.json).
# When: after the second quiet window closes (overnight/second_window.closed), beside B1b sympy; never beside TOOL_COST
# or another main-slice measurement (each tool run takes overnight/main_rerun.lock). Waits while drive C: has under 20 GB.
# Where: CPUs 0-5, nice 10, MemoryMax 7G with no swap: the 11 Dec main process reached 4.18 GB (it reloads the ~800 MB
# map per pair) and one-process set-up peaks at 1.44 GB (NameRTS) / 1.33 GB (EkstaP), about 5.7 GB in all.
# A run whose unit was killed (memory or otherwise) is not a result: run again (resumable per pair and tool) up to 4
# times; rows are rewritten (apply) only when all 15 pairs have both tools without error. Times are marked as measured
# beside other jobs (RERUN_TIMING_NOTE). Each file committed on its own. Done: overnight/sqla_rerun1p.done. Tmux sqlarerun1p.
W=$HOME/proviso-work/v2; OV=$W/overnight; DEV=$HOME/proviso-dev; V=$DEV/research/v2; RES=$V/results
L=$HOME/proviso-logs/resume.log; O=$HOME/proviso-logs/overnight.log; A=$HOME/proviso-logs/nightwatch.alerts
LOG=$HOME/proviso-logs/sqla_rerun1p.log; PY=$W/nrbench-venvs/sqlalchemy/bin/python; U=sqlarerun1p; TAG=cfgx1p
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
NOTE="measured beside other jobs (B1b sympy and side lanes), CPUs 0-5, nice 10: init_s and selection_s are not used as cost figures; durations on the wall clock"
log() { echo "$(date -u +%FT%TZ) sqla_rerun1p: $*" >> $L; }
cfree() { df -B1 --output=avail /mnt/c | tail -1; }
[ -f $OV/sqla_rerun1p.done ] && { log "already done"; exit 0; }
log "waiting for the second window to close (overnight/second_window.closed)"
until [ -f $OV/second_window.closed ]; do sleep 300; done
# (user, 2026-12-16 05:05Z: "start the sqlalchemy rerun now") the 20 GB C: start gate is waived while
# overnight/sqla_rerun1p.cgate_waived exists (C: had 12 GB; cdisk_watch.sh still freezes app.slice under 2 GB)
[ -f $OV/sqla_rerun1p.cgate_waived ] && log "C: start gate waived by the user ($(( $(cfree) / 1073741824 )) GB free)" || \
until [ $(cfree) -ge $((20 * 1073741824)) ]; do sleep 300; done
complete() {
  python3 - $RES/b1/sqlalchemy/tools_rerun_$TAG.json <<'PY'
import json, sys
try:
    r = json.load(open(sys.argv[1]))
except Exception:
    sys.exit(1)
todo, pairs = r.get("todo") or [], r.get("pairs") or {}
ok = [c for c, rec in pairs.items() if all(t in rec and "error" not in rec[t] for t in ("namerts", "ekstap"))]
print(len(ok), "of", len(todo))
sys.exit(0 if len(todo) == 15 and len(ok) == 15 else 1)
PY
}
echo "$(date -u +%FT%TZ) SQLA RERUN 1P: NameRTS and EkstaP one process with the rule on, sqlalchemy ranks 0-14 (option (b)), CPUs 0-5, 7G, beside B1b sympy" >> $O
k=0
until complete >> $L 2>&1; do
  k=$((k + 1)); [ $k -le 4 ] || { m="SQLA RERUN 1P: not complete after 4 runs; rows not rewritten (tools_rerun_$TAG.json)"; echo "$(date -u +%FT%TZ) $m" | tee -a $O >> $A; exit 1; }
  t0=$(date -u '+%F %T')
  systemctl --user reset-failed $U 2>/dev/null
  cd $V && systemd-run --user --wait --collect --quiet --unit=$U --slice=app.slice -p MemoryMax=7G -p MemorySwapMax=0 \
    -p Nice=10 -p OOMScoreAdjust=600 -p OOMPolicy=continue -p WorkingDirectory=$V \
    -E PROVISO_WORK=$W -E NAMERTS_HOME=$W/NameRTS -E NRRERUN_POOL=1 -E NRRERUN_LOCK=$OV/main_rerun.lock \
    -E "RERUN_TIMING_NOTE=$NOTE" -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin \
    /usr/bin/taskset -c 0-5 $PY -u b1_tool_rerun.py run sqlalchemy $TAG >> $LOG 2>&1
  rc=$?
  killed=$(journalctl --user -u $U --since "$t0" --no-pager 2>/dev/null | grep -cE 'oom-kill|code=killed|OOM killer')
  log "run $k exit $rc (kill lines in the unit's journal: $killed)"
done
cd $V && PROVISO_WORK=$W $PY b1_tool_rerun.py apply sqlalchemy $TAG >> $LOG 2>&1
log "apply exit $?"
cd $DEV
for f in research/v2/results/b1/sqlalchemy/tools_rerun_$TAG.json research/v2/results/b1/sqlalchemy/rows.w*.jsonl research/v2/results/b1/sqlalchemy/superseded.jsonl; do
  [ -e $f ] || continue; git add -- $f; git diff --cached --quiet -- $f && continue
  $G commit -q -m "B1 sqlalchemy $(basename $f): NameRTS and EkstaP one process with the rule on, ranks 0-14 (option (b), b1_tool_rerun.py $TAG)" -- $f
done
GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'
echo "$(date -u +%FT%TZ) SQLA RERUN 1P: done; results/b1/sqlalchemy/tools_rerun_$TAG.json, rows re-scored" | tee -a $O >> $A
touch $OV/sqla_rerun1p.done
