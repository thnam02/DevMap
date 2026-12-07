#!/bin/bash
# tdadcap_sqla.sh (user, 2026-12-07): TDAD with and without its cap on B1 sqlalchemy's 2 scenarios (tdad_uncapped.py,
# TDADCAP_ONLY=sqlalchemy), one target at a time, each only when all of these hold:
#   B1 sqlalchemy has finished: overnight/sqla.done is a regular file (as after_sqla4.sh waits for it) and its tool
#     rerun (unit sqlarerun) is not running;
#   MemAvailable is at least 12 GB;
#   not in the quiet-machine window: no overnight/main.window, and the window is not due (after_sqla4.sh's quiet_due)
#     unless it is over (overnight/quiet.done).
# Unit: MemoryMax 8 GB (not raised further), OOMPolicy=continue, Nice 19, CPUWeight 1, OOMScoreAdjust 900, on the least
# busy core (cores.log). If the index goes over 8 GB, the run stops: TDAD "did not complete" on both, as on sympy.
# Then TDAD_UNCAPPED.md and tdad_uncapped.json are rewritten and committed (one file each). Lines: overnight.log "TDADCAP SQLA".
W=$HOME/proviso-work/v2; OV=$W/overnight; LG=$HOME/proviso-logs; DEV=$HOME/proviso-dev; RES=$DEV/research/v2/results
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
say() { echo "$(date -u +%FT%TZ) $*" >> $LG/overnight.log; }
[ -f $OV/tdadcap_sqla.done ] && exit 0
b3_phase1_done() {
  [ -f $OV/b3.done ] && return 0
  [ -f $OV/b3.phase1.w0 ] || return 1
  if [ -f $RES/b3/rows.w1.jsonl ] || tmux has-session -t =b3-w1 2>/dev/null; then [ -f $OV/b3.phase1.w1 ] || return 1; fi
  return 0
}
quiet_due() {
  grep -qx 'now' $OV/quiet_window.at 2>/dev/null && return 0
  local latest=$(awk '$1=="latest"{print $2; exit}' $OV/quiet_window.at 2>/dev/null)
  [ -n "$latest" ] && [ $(date +%s) -ge $(date -d "$latest" +%s 2>/dev/null || echo 9999999999) ] && return 0
  [ -f $OV/heldout.done ] && b3_phase1_done && return 0
  return 1
}
avail_gb() { awk '/^MemAvailable:/{printf "%d", $2/1048576}' /proc/meminfo; }
why_not() {
  [ -f $OV/sqla.done ] || { echo "B1 sqlalchemy not finished"; return; }
  systemctl --user is-active -q sqlarerun && { echo "sqlalchemy's tool rerun running"; return; }
  [ -f $OV/main.window ] && { echo "a main window is open"; return; }
  if quiet_due && [ ! -f $OV/quiet.done ]; then echo "the quiet-machine window is due or running"; return; fi
  [ $(avail_gb) -ge 12 ] || { echo "MemAvailable $(avail_gb) GB < 12"; return; }
}
say "TDADCAP SQLA: waiting (B1 sqlalchemy finished, MemAvailable >= 12 GB, not in the quiet-machine window)"
last=""
while :; do
  n=$(cd $DEV/research/v2 && TDADCAP_ONLY=sqlalchemy $W/../venv/bin/python -c "
import os, json, tdad_uncapped as U
done = {json.loads(l)['key'] for l in open(U.OUT)} if os.path.exists(U.OUT) else set()
print(sum(1 for t in U.targets(('B1',)) if t['project'] == 'sqlalchemy' and t['key'] not in done))" 2>/dev/null)
  [ "$n" = 0 ] && break
  w=$(why_not)
  if [ -n "$w" ]; then
    [ "$w" != "$last" ] && echo "$(date -u +%FT%TZ) waiting: $w" >> $LG/tdadcap.log; last=$w; sleep 300; continue
  fi
  core=$(tail -1 $LG/cores.log | grep -o '[0-9]*:[0-9]*' | sort -t: -k2,2n | head -1 | cut -d: -f1)
  say "TDADCAP SQLA: one target starts on core ${core:-8}, MemAvailable $(avail_gb) GB, cap 8 GB"
  systemctl --user reset-failed tdadcap-sqla 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=tdadcap-sqla --slice=app.slice -p MemoryMax=8G -p MemorySwapMax=0 \
    -p OOMScoreAdjust=900 -p OOMPolicy=continue -p Nice=19 -p CPUWeight=1 -p WorkingDirectory=$DEV/research/v2 \
    -E HOME=$HOME -E TDADCAP_ONLY=sqlalchemy -E TDADCAP_LIMIT=1 -E TDADCAP_CAP="8 GB" \
    -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -p StandardOutput=append:$LG/tdadcap.log \
    -p StandardError=append:$LG/tdadcap.log \
    /usr/bin/taskset -c ${core:-8} $W/../venv/bin/python -u tdad_uncapped.py run
  res=$(tail -1 $W/tdadcap/results.jsonl | python3 -c "import json,sys; r=json.loads(sys.stdin.read()); print(r['key'], r.get('did_not_complete') or r.get('error') or 'ok', r.get('peak_rss_mb'))")
  say "TDADCAP SQLA: $res"
  case "$res" in *"did not complete"*|*error*|*signal*) say "TDADCAP SQLA: stopped (user: no cap above 8 GB); TDAD did not complete on B1 sqlalchemy"; break;; esac
done
cd $DEV/research/v2 && $W/../venv/bin/python tdad_uncapped.py write > /dev/null 2>&1
cd $DEV
$G commit -q -m "TDAD_UNCAPPED.md: B1 sqlalchemy's 2 scenarios (8 GB cap, after B1 sqlalchemy)" -- research/v2/results/TDAD_UNCAPPED.md
$G commit -q -m "tdad_uncapped.json: B1 sqlalchemy's 2 scenarios" -- research/v2/results/tdad_uncapped.json
touch $OV/tdadcap_sqla.done
say "TDADCAP SQLA: done; TDAD_UNCAPPED.md and tdad_uncapped.json rewritten and committed"
