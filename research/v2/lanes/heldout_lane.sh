#!/bin/bash
# heldout_lane.sh MODE (user, 2026-12-05): the held-out result runs (research/v2/heldout_b1.py, B1 protocol: 50 pairs, S
# and F, all six tools, plain-run universe, v2.5.1, visible-rule fields, retry-once rule, testmon's collection errors),
# in list order networkx, boto3, packaging, urllib3, s3transfer, fsspec; packaging waits for overnight/heldout-packaging.go
# (the user's go after DIAG_PACKAGING_R1.md and the testmon decision). Before each project after networkx: its checks
# (b1-venv, one "every tool ran" pair and the no-change check, check mode, CHECKS_<P>.md committed); a failed check stops
# the lane. Rows: results/heldout/b1/<p>/rows.w0.jsonl, each with timing_note_beside; committed at each project's end.
# MODE beside: beside B1 sqlalchemy (CPUs 0-5) and xarray (CPU 9): 1 worker bound to CPUs 6,7,8,10,11, 4 recording
#   processes, MemoryMax 3.5 GB, no swap, OOMScoreAdjust 700 (kill order: side lanes 900, held-out 700, xarray 500,
#   sqlalchemy 200). First, once: networkx's pair peak with 4 recording processes measured on one check pair; the lane
#   starts only if it is at most 3 GB. Guard (user, 2026-12-06: on MemAvailable, so page cache does not count): MemAvailable
#   below 5 GB: held-out waits between pairs (overnight/b1-pause-<p>), lifted above 7 GB. Side lanes stay off (no side
#   job is started; side.hold holds the others).
# (user, 2026-12-07) The lane goes on when B1 sqlalchemy ends (no stop at its end, no refusal to start after it): it
#   runs beside whatever runs then (B3, NameRTS's isolation runs, the side lanes). While overnight/main.window exists
#   (a planned main-slice window: dask's 3 pairs, then the quiet-machine measurements; after_sqla4.sh writes it), the
#   lane waits at its pair boundary (b1-pause-<p>, held while the window lasts, marked b1-pause-<p>.window) and starts
#   no check, offline confirmation or result run. The lane's own check steps (unit b1h-chk) run with
#   SIDE_HOLD_EXEMPT=1: overnight/side.hold holds the side lanes, not this lane (boto3's no-change check waited on it).
# MODE checkrest P (user, 2026-12-07): only the check steps after the check pair (the no-change check, CHECKS_<P>.md,
#   the verdict), then exit; overnight/heldout.checked-<p> on a pass.
# MODE alone: the same lane settings with nothing beside it (rows keep a timing note naming what ran at each pair).
# NameRTS: one process on networkx, its own isolation mode from boto3 on (nriso_selftest, nr_mode; user 2026-12-05).
# (user, 2026-12-06) overnight/heldout-nr-oneprocess: the self-test failed for memory, so NameRTS runs in one process on
# every held-out project, each row marked "one process, provisional"; it is redone in isolation with the full rerun.
# ValueRTS misses: a watcher writes "HELDOUT MISS" lines to overnight.log as soon as a row has one.
# (user, 2026-12-06) Workers by memory: each project's result run uses 1 to 3 workers, from its first (check) pair's
#   pair peak (the latest ok check row's mem.pair_peak_mb): under 1.5 GB -> 3, 1.5 to 2.5 GB -> 2, else 1; 4 recording
#   processes per map (PROVISO_WORKERS = 4 x workers, B1_PAIR_WORKERS = workers, as B1's normal set-up); MemoryMax 5 GB
#   above 1 worker (3.5 GB at 1); same CPUs; the check pairs stay at 1 worker. The count is in overnight/heldout-workers-<p>
#   (and .why) and in every row (lane_workers). While a run has more than 1 worker, the side lane's failure-message
#   runner (unit mc-b1b-23, miss_causes.py) is frozen between items; it is thawed when B1 xarray finishes (or when the
#   lane is back at 1 worker). If the guard pauses held-out more than twice within an hour, the project drops one worker:
#   its workers stop at their next pair boundary (b1-stop-<p>, overnight/heldout-drop-<p>) and the run restarts with one
#   fewer. When B1 xarray finishes, the freed memory is logged (XARRAY FINISHED, overnight/xarray_freed.json) for the
#   user's choice (more held-out workers, the B3 lane, or both). A 5 s memory log of the lane's units:
#   ~/proviso-logs/heldout_mem_<p>.log (for phase_peaks.py).
set -u
MODE=${1:-beside}
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; WT=$HOME/devmap-v251-6de5486; B=$HOME/proviso-logs; O=$B/overnight.log
L=$B/resume.log; LOG=$B/heldout_lane.log; RES=$DEV/research/v2/results; OV=$W/overnight
CORES=6,7,8,10,11; CAP=3584; CAP_MULTI=5120; GUARD_HI=22528; GUARD_LO=21504; SIDE_UNIT=mc-b1b-23
AVAIL_PAUSE=5120; AVAIL_RESUME=7168   # (user, 2026-12-06) the pause rule on MemAvailable: pause below 5 GB, lift above 7 GB
PROJECTS="networkx boto3 packaging urllib3 s3transfer fsspec"
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
if [ "$MODE" = beside ]; then
  NOTE="held-out lane: 1 to 3 workers by project on CPUs 6,7,8,10,11 (4 recording processes per map, MemoryMax 3.5 GB at 1 worker, 5 GB above) run beside other lanes (B1 sqlalchemy and xarray while they ran, then B3, NameRTS's isolation runs, side lanes): its times are not comparable with a project run alone"
else
  NOTE="held-out lane: 1 to 3 workers by project on CPUs 6,7,8,10,11 (4 recording processes per map, MemoryMax 3.5 GB at 1 worker, 5 GB above) after B1 sqlalchemy ended, on the main slice"
fi
pnote() {   # pnote WORKERS: the timing note of one unit's pairs
  local w=$1 cap=$CAP; [ $w -gt 1 ] && cap=$CAP_MULTI
  local what="run beside other lanes (at this unit's start: $(beside_now); what ran beside each pair: overnight/main_overlap.json)"; [ "$MODE" = alone ] && what="after B1 sqlalchemy ended, on the main slice"
  local also=""; [ $w -gt 1 ] && also=", $w pairs at once in the lane"
  echo "held-out lane: $w worker(s) on CPUs 6,7,8,10,11 (4 recording processes per map, MemoryMax $(awk "BEGIN{print $cap/1024}") GB$also) $what: its times are not comparable with a project run alone"
}
log() { echo "$(date -u +%FT%TZ) heldout_lane($MODE): $*" | tee -a $L >> $LOG; }
beside_now() {   # (user, 2026-12-07) the other lanes' units active now, named
  local out="" u d
  for u in $(systemctl --user list-units --type=service --state=active --no-legend 2>/dev/null | awk '{print $1}' | sed 's/\.service$//'); do
    case $u in
      b1) d=$(systemctl --user show b1 -p Description --value | grep -oE 'b1run_v25\.sh [0-9]+ [a-z0-9_]+' | awk '{print $3}'); out="$out, B1 ${d:-?} (unit b1)" ;;
      b1x) out="$out, B1 xarray (unit b1x)" ;;
      b3|b3-w*) out="$out, B3 ($u)" ;;
      side-*|mc-*) out="$out, side lane ($u)" ;;
      nriso*|e2e*|tc-*|toolcost*|b1b*|sqlarr*) out="$out, $u" ;;
    esac
  done
  out=${out#, }; echo "${out:-nothing else}"
}
window_wait() {   # (user, 2026-12-07) while overnight/main.window exists, nothing new starts in the lane
  if [ -f $OV/main.window ]; then
    say "HELDOUT: $1 waits for the main-slice window ($(cat $OV/main.window))"
    while [ -f $OV/main.window ]; do sleep 60; done
    log "main-slice window over: $1 goes on"
  fi
}
say() { echo "$(date -u +%FT%TZ) $*" >> $O; log "$*"; }
okrows() { python3 -c "import json,glob;print(sum(1 for f in glob.glob('$1/rows.w*.jsonl') for l in open(f) if l.strip() and json.loads(l).get('status')=='ok'))"; }
lane() {   # lane UNIT CHECK(0|1) WORKERS ARGS... : one held-out unit on the lane's CPUs and memory limit
  local u=$1 chk=$2 w=$3; shift 3
  local cap=$CAP; [ $w -gt 1 ] && cap=$CAP_MULTI
  local ex=""; [ "$u" = b1h-chk ] && ex="-E SIDE_HOLD_EXEMPT=1"   # (user, 2026-12-07) the lane's own check steps pass side.hold
  systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p CPUQuota=500% -p MemoryMax=${cap}M \
    -p MemorySwapMax=0 -p OOMScoreAdjust=700 -p Nice=10 -p LimitNOFILE=65536 \
    -p StandardOutput=append:$LOG -p StandardError=append:$LOG -p WorkingDirectory=$WT \
    -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E HOME=$HOME -E PATH=$PATH -E HELDOUT_CHECK=$chk \
    -E PROVISO_WORKERS=$((4 * w)) -E NAMERTS_WORKERS=${NRW:-1} -E "HELDOUT_NAMERTS_WHY=${NRWHY:-}" -E B1_PAIR_WORKERS=$w -E NAMERTS_HOME=$W/NameRTS \
    -E TDAD_SRC=$W/TDAD/tdad/src -E PROVISO_TAG=proviso-v2.5.1 -E NAMERTS_DEPS=$W/nr-deps-3.12 \
    -E HELDOUT_CAP_MB=$cap -E "HELDOUT_WORKERS_WHY=${WKWHY:-}" $ex \
    -E "HELDOUT_TIMING_NOTE=$(pnote $w)" /usr/bin/taskset -c $CORES "$@" > /dev/null
  local rc=$?; log "$u $* exit $rc"; return $rc
}
workers_for() {   # workers_for P: WK and WKWHY for P's result run (overnight/heldout-workers-<p>, else from its first pair)
  local p=$1 f=$OV/heldout-workers-$1 pk id
  if [ -s $f ]; then WK=$(head -1 $f); WKWHY=$(cat $f.why 2>/dev/null); return 0; fi
  read -r pk id <<< "$(python3 - $p <<'EOF'
import glob, json, os, sys
R = os.path.expanduser("~/proviso-dev/research/v2/results/heldout/check/b1/" + sys.argv[1])
rs = [json.loads(l) for f in glob.glob(R + "/rows.w*.jsonl") for l in open(f) if l.strip()]
rs = [r for r in rs if r.get("status") == "ok" and (r.get("mem") or {}).get("pair_peak_mb")]
r = max(rs, key=lambda r: r.get("rank", -1)) if rs else None
print(r["mem"]["pair_peak_mb"], r["id"][:12]) if r else print(0, "none")
EOF
)"
  if [ "${pk:-0}" -le 0 ] 2>/dev/null; then WK=1; WKWHY="no first-pair memory on record: 1 worker"
  elif [ $pk -lt 1536 ]; then WK=3; WKWHY="first pair $id: pair peak $pk MB, under 1.5 GB: 3 workers (user, 2026-12-06)"
  elif [ $pk -le 2560 ]; then WK=2; WKWHY="first pair $id: pair peak $pk MB, 1.5 to 2.5 GB: 2 workers (user, 2026-12-06)"
  else WK=1; WKWHY="first pair $id: pair peak $pk MB, above 2.5 GB: 1 worker (user, 2026-12-06)"; fi
  echo $WK > $f.tmp && mv $f.tmp $f; echo "$WKWHY" > $f.why
  say "HELDOUT WORKERS: $p: $WKWHY"
}
cg() { cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice/$1.service/memory.$2 2>/dev/null || echo 0; }
commit() { cd $DEV && git add -- "$1" && { git diff --cached --quiet -- "$1" || $G commit -q -m "$2" -- "$1"; }
           GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'; }
overlap() {   # overlap open|close: the lane's window in overnight/main_overlap.json (overlap_note.py's timing notes)
  python3 - "$1" "$NOTE" <<'EOF'
import json, os, sys, time
f = os.path.expanduser("~/proviso-work/v2/overnight/main_overlap.json")
w = json.load(open(f)) if os.path.exists(f) else []
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
if sys.argv[1] == "open":
    w.append([now, None, sys.argv[2]])
else:
    for x in w:
        if x[1] is None and x[2] == sys.argv[2]:
            x[1] = now
json.dump(w, open(f + ".tmp", "w"), indent=1); os.replace(f + ".tmp", f)
EOF
}

# (user, 2026-12-06) the side lane's failure-message runner is frozen while the held-out lane runs more than 1 worker
# (overnight/heldout.multi) and B1 xarray has not finished; frozen only between items (its unit holds no process but
# its own, i.e. no rerun in flight); thawed when xarray finishes or the lane is back at 1 worker. When xarray finishes
# (b1x no longer active and 50 ok xarray rows), the freed memory is logged once for the user's choice.
XA_LAST=0; XA_ANON=0; XA_PEAK=0
# (user, 2026-12-06) after the xarray report: a third held-out worker if it fits by the rules already given - the
# project's first pair under 1.5 GB (the 3-worker rule), the lanes' guard total plus one more pair under 22 GB, and
# MemAvailable minus the B3 lane's 4 GB cap above one more pair. The decision goes into xarray_freed.json and the log
# (report first), then a raise restarts the run at its pair boundary (heldout-drop-<p> + b1-stop-<p>).
third_worker() {
  local p=$(cat $OV/heldout.current 2>/dev/null); [ -n "$p" ] || return 0
  local wk=$(head -1 $OV/heldout-workers-$p 2>/dev/null || echo 1)
  local tot=$(( ( $(cg b1 current) + $(cg b1x current) + $(cg b1h current) + $(cg b1h-chk current) ) / 1048576 ))
  local avail=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
  local dec
  dec=$(python3 - $p $wk $tot $avail $GUARD_HI <<'EOF'
import glob, json, os, sys
p, wk, tot, avail, hi = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
R = os.path.expanduser("~/proviso-dev/research/v2/results/heldout/check/b1/" + p)
rs = [json.loads(l) for f in glob.glob(R + "/rows.w*.jsonl") for l in open(f) if l.strip()]
rs = [r for r in rs if r.get("status") == "ok" and (r.get("mem") or {}).get("pair_peak_mb")]
pk = max(rs, key=lambda r: r.get("rank", -1))["mem"]["pair_peak_mb"] if rs else 0
if wk >= 3:
    d = (False, f"{p} already runs 3 workers")
elif not pk or pk >= 1536:
    d = (False, f"{p}'s first pair peaked at {pk} MB, not under 1.5 GB: the rule gives it at most 2 workers")
elif tot + pk >= hi:
    d = (False, f"the lanes' guard total {tot} MB plus one more pair ({pk} MB) is not under 22 GB")
elif avail - 4096 <= pk:
    d = (False, f"MemAvailable {avail} MB minus the B3 lane's 4 GB cap leaves no room for one more pair ({pk} MB)")
else:
    d = (True, f"{p}'s first pair peaked at {pk} MB (under 1.5 GB); guard total {tot} MB + {pk} MB under 22 GB; "
               f"MemAvailable {avail} MB - 4096 MB (B3) above {pk} MB")
f = os.path.expanduser("~/proviso-work/v2/overnight/xarray_freed.json")
j = json.load(open(f)) if os.path.exists(f) else {}
j["heldout_third_worker"] = {"project": p, "workers_before": wk, "raise": d[0], "why": d[1]}
json.dump(j, open(f + ".tmp", "w"), indent=1); os.replace(f + ".tmp", f)
print(("yes " if d[0] else "no ") + d[1])
EOF
)
  if [ "${dec%% *}" = yes ]; then
    say "HELDOUT WORKERS: third worker after B1 xarray finished: ${dec#yes }: $p goes to 3 workers at its next pair boundary"
    echo 3 > $OV/heldout-workers-$p.tmp && mv $OV/heldout-workers-$p.tmp $OV/heldout-workers-$p
    echo "raised from $wk to 3 workers after B1 xarray finished (user, 2026-12-06): ${dec#yes }" > $OV/heldout-workers-$p.why
    touch $OV/heldout-drop-$p; mkdir -p $W/$p; touch $W/$p/b1-stop-$p
  else
    say "HELDOUT WORKERS: no third worker after B1 xarray finished: ${dec#no }"
  fi
}
side_frozen() { [ "$(systemctl --user show -p FreezerState --value $SIDE_UNIT 2>/dev/null)" = frozen ]; }
side_thaw() {
  if [ -f $OV/side-frozen-by-heldout ]; then
    side_frozen && systemctl --user thaw $SIDE_UNIT
    rm -f $OV/side-frozen-by-heldout; say "SIDE LANE RESUMED: $SIDE_UNIT (failure-message runner) thawed: $1"
  fi
}
xarray_done() { [ "$(okrows $RES/b1/xarray)" -ge 50 ]; }
side_and_xarray() {
  local xa=0; systemctl --user is-active -q b1x && xa=1
  if [ $xa = 1 ]; then
    XA_LAST=$(( $(cg b1x current) / 1048576 )); XA_PEAK=$(( $(cg b1x peak) / 1048576 ))
    XA_ANON=$(( $(awk '$1=="anon"{print $2}' /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice/b1x.service/memory.stat 2>/dev/null || echo 0) / 1048576 ))
  elif [ ! -f $OV/xarray_freed.json ] && [ $XA_PEAK -gt 0 ] && xarray_done; then
    local avail=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
    python3 - $XA_LAST $XA_ANON $XA_PEAK $avail "$(head -1 $OV/heldout-workers-$(cat $OV/heldout.current 2>/dev/null) 2>/dev/null)" <<'EOF'
import json, os, sys, time
last, anon, peak, avail, wk = sys.argv[1:6]
f = os.path.expanduser("~/proviso-work/v2/overnight/xarray_freed.json")
json.dump({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "b1x_last_mb": int(last), "b1x_last_anon_mb": int(anon),
           "b1x_peak_mb": int(peak), "mem_available_mb": int(avail), "heldout_workers": wk or None,
           "note": "b1x's last 10 s sample before it ended (page cache included; anon without it) and its unit peak; "
                   "the user chooses how to use it (more held-out workers, the B3 lane, or both)"}, open(f, "w"), indent=1)
EOF
    say "XARRAY FINISHED: B1 xarray ended with 50 ok rows; freed about $XA_LAST MB ($XA_ANON MB anon; its peak was $XA_PEAK MB); MemAvailable now $avail MB; held-out at $(head -1 $OV/heldout-workers-$(cat $OV/heldout.current 2>/dev/null) 2>/dev/null || echo 1) worker(s); report overnight/xarray_freed.json"
    side_thaw "B1 xarray finished"
    third_worker
  fi
  if [ -f $OV/heldout.multi ] && [ $xa = 1 ] && ! xarray_done && systemctl --user is-active -q $SIDE_UNIT && ! side_frozen; then
    local procs=$(wc -l < /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice/app-side.slice/$SIDE_UNIT.service/cgroup.procs 2>/dev/null || echo 9)
    if [ "$procs" -le 1 ] && systemctl --user freeze $SIDE_UNIT; then
      touch $OV/side-frozen-by-heldout
      say "SIDE LANE PAUSED: $SIDE_UNIT (failure-message runner) frozen between items while the held-out lane runs $(cat $OV/heldout.multi) workers; thawed when B1 xarray finishes (user, 2026-12-06)"
    fi
  elif [ ! -f $OV/heldout.multi ] && [ -f $OV/side-frozen-by-heldout ]; then
    side_thaw "the held-out lane is back at 1 worker"
  fi
}

# (user, 2026-12-06) a 5 s memory log of the lane's units for per-step peaks (phase_peaks.py LOG COL PAIRDIR START):
# columns after the timestamp: 1 b1h current MB, 2 b1h anon MB, 3 b1h-chk current MB, 4 b1h-chk anon MB, 5 guard total MB
memlog() {
  local A=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice
  while true; do
    p=$(cat $OV/heldout.current 2>/dev/null)
    if [ -n "$p" ]; then
      a1=$(awk '$1=="anon"{print int($2/1048576)}' $A/b1h.service/memory.stat 2>/dev/null); a2=$(awk '$1=="anon"{print int($2/1048576)}' $A/b1h-chk.service/memory.stat 2>/dev/null)
      echo "$(date -u +%FT%TZ) $(( $(cg b1h current) / 1048576 )) ${a1:-0} $(( $(cg b1h-chk current) / 1048576 )) ${a2:-0} $(( ( $(cg b1 current) + $(cg b1x current) + $(cg b1h current) + $(cg b1h-chk current) ) / 1048576 ))" >> $B/heldout_mem_$p.log
    fi
    sleep 5
  done
}

# guard, end-of-sqlalchemy stop and miss watcher, in the background while the lane runs
background() {
  local paused=0
  while true; do
    p=$(cat $OV/heldout.current 2>/dev/null); [ -n "$p" ] || { sleep 10; continue; }
    tot=$(( ( $(cg b1 current) + $(cg b1x current) + $(cg b1h current) + $(cg b1h-chk current) ) / 1048576 ))
    av=$(awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo)
    # (user, 2026-12-07) a planned main-slice window: wait at the pair boundary while it lasts
    if [ -f $OV/main.window ] && [ ! -f $OV/b1-pause-$p.window ]; then
      touch $OV/b1-pause-$p.window $OV/b1-pause-$p
      say "HELDOUT: $p waits at its pair boundary for the main-slice window ($(cat $OV/main.window))"
    elif [ ! -f $OV/main.window ] && [ -f $OV/b1-pause-$p.window ]; then
      rm -f $OV/b1-pause-$p.window
      if [ $av -gt $AVAIL_RESUME ]; then rm -f $OV/b1-pause-$p; say "HELDOUT: main-slice window over: $p resumes"
      else say "HELDOUT: main-slice window over; $p stays paused by the memory guard (MemAvailable $av MB)"; fi
    fi
    if [ -f $OV/main.window ]; then :
    elif [ $av -lt $AVAIL_PAUSE ] && [ ! -f $OV/b1-pause-$p ]; then
      touch $OV/b1-pause-$p; say "GUARD EVENT: MemAvailable $av MB below 5 GB (b1 + b1x + held-out $tot MB with page cache): held-out ($p) waits between pairs"
      # (user, 2026-12-06) more than twice within an hour: the project drops one worker at its next pair boundary
      now=$(date +%s); echo $now >> $OV/heldout-pauses-$p
      n=$(awk -v t=$((now - 3600)) '$1 >= t' $OV/heldout-pauses-$p | wc -l)
      wk=$(head -1 $OV/heldout-workers-$p 2>/dev/null || echo 1)
      if [ $n -gt 2 ] && [ "$wk" -gt 1 ] && [ ! -f $OV/heldout-drop-$p ]; then
        echo $((wk - 1)) > $OV/heldout-workers-$p.tmp && mv $OV/heldout-workers-$p.tmp $OV/heldout-workers-$p
        echo "dropped from $wk to $((wk - 1)) worker(s): the guard paused held-out $n times within an hour (user, 2026-12-06); before: $(cat $OV/heldout-workers-$p.why 2>/dev/null)" > $OV/heldout-workers-$p.why
        touch $OV/heldout-drop-$p; mkdir -p $W/$p; touch $W/$p/b1-stop-$p; : > $OV/heldout-pauses-$p
        say "HELDOUT WORKERS: the guard paused held-out $n times within an hour: $p drops to $((wk - 1)) worker(s); its workers stop at their next pair boundary and the run restarts"
      fi
    elif [ $av -gt $AVAIL_RESUME ] && [ -f $OV/b1-pause-$p ]; then
      rm -f $OV/b1-pause-$p; say "GUARD: MemAvailable $av MB above 7 GB (b1 + b1x + held-out $tot MB with page cache): held-out ($p) pause lifted"
    fi
    side_and_xarray
    python3 - <<'EOF' >> $O
import glob, json, os
seen_f = os.path.expanduser("~/proviso-work/v2/overnight/heldout_miss_seen.txt")
seen = set(open(seen_f).read().split()) if os.path.exists(seen_f) else set()
new = []
for f in glob.glob(os.path.expanduser("~/proviso-dev/research/v2/results/heldout/b1/*/rows.w*.jsonl")):
    p = f.split("/")[-2]
    for l in open(f):
        r = json.loads(l)
        if r.get("status") != "ok":
            continue
        for sc in ("S", "F"):
            m = ((r.get(sc) or {}).get("tools") or {}).get("proviso", {}).get("missed") or []
            k = f"{p}:{r['id'][:12]}:{sc}"
            if m and k not in seen:
                seen.add(k); new.append(k)
                print(f"{__import__('time').strftime('%Y-%m-%dT%H:%M:%SZ', __import__('time').gmtime())} HELDOUT MISS: {p} "
                      f"{r['id'][:12]} {sc}: ValueRTS v2.5.1 misses {len(m)} failing test(s): {', '.join(m)[:400]}")
if new:
    open(seen_f, "w").write("\n".join(sorted(seen)) + "\n")
EOF
    sleep 10
  done
}

checks() {   # checks P: b1-venv, one "every tool ran" pair, the no-change check, CHECKS_<P>.md; 0 when both pass
  local p=$1 py=$W/heldout/$1/b1-venv/bin/python
  (cd $DEV/research/v2 && python3 heldout_b1.py env $p) >> $LOG 2>&1 || { say "HELDOUT STOP: $p b1-venv did not build"; return 1; }
  local n=$(( $(okrows $RES/heldout/check/b1/$p) + 1 ))
  window_wait "$p's check pair"
  echo "$p" > $OV/heldout.current
  lane b1h-chk 1 1 $py research/v2/heldout_b1.py $p $n
  checks_rest $p
}
checks_rest() {   # checks_rest P: after the check pair: the no-change check, CHECKS_<P>.md, the verdict (0 on a pass)
  local p=$1 py=$W/heldout/$1/b1-venv/bin/python
  window_wait "$p's no-change check"
  echo "$p" > $OV/heldout.current
  lane b1h-chk 1 1 $py research/v2/heldout_b1.py nochange $p
  (cd $DEV/research/v2 && python3 heldout_b1.py checks-write $p) >> $LOG 2>&1
  commit research/v2/results/heldout/check/b1/$p/rows.w0.jsonl "held-out check: $p rows.w0.jsonl, its every-tool-ran pair before its result run (v2.5.1)"
  commit research/v2/results/heldout/CHECKS_${p^^}.md "CHECKS_${p^^}.md: the no-change and every-tool-ran checks on $p before its held-out run"
  python3 - $p <<'EOF'
import glob, json, os, sys
p = sys.argv[1]; R = os.path.expanduser("~/proviso-dev/research/v2/results/heldout/check/b1/" + p)
rows = [json.loads(l) for f in glob.glob(R + "/rows.w*.jsonl") for l in open(f) if l.strip()]
last = max(rows, key=lambda r: r.get("rank", -1)) if rows else {}
six = ["run_all", "proviso", "traditional", "testmon", "namerts", "tdad"]
ran = last.get("status") == "ok" and all(t in last[sc]["tools"] and "error" not in last[sc]["tools"][t] for sc in ("S", "F") for t in six)
nc = os.path.expanduser(f"~/proviso-work/v2/heldout/check/{p}/gaps/nochange-g6de5486.json")
nc = json.load(open(nc)) if os.path.exists(nc) else {"error": "not run"}
ncok = not nc.get("error") and (nc.get("a") or {}).get("values") == 0
print(f"every tool ran on {last.get('id', '?')[:12]}: {'yes' if ran else 'no'}; no-change: "
      f"{'0 values' if ncok else nc.get('error') or str((nc.get('a') or {}).get('values')) + ' values'}")
sys.exit(0 if ran and ncok else 1)
EOF
}

# (user, 2026-12-05) NameRTS's own isolation mode from boto3 on (networkx: one process, redone with the full rerun).
# Once, before the first project after networkx: a self-test on one networkx pair, one process against -n 2 and -n 4
# --dist=isolation, which also picks the pool n (NameRTS's default 60 if it fits the lane's memory, else the largest
# that does); a failed self-test stops the lane. EkstaP is never isolated (NameRTS's own evaluate_ekstazip).
nriso_selftest() {
  local py=$W/heldout/networkx/b1-venv/bin/python S=$DEV/research/v2/nr_iso_selftest.py rc
  echo networkx > $OV/heldout.current
  say "HELDOUT: NameRTS isolation self-test before boto3: one networkx pair, one process, then pytest -n 2 and -n 4 --dist=isolation"
  for m in plain iso:2 iso:4; do lane b1h-chk 0 1 $py $S run $m; done
  (cd $DEV/research/v2 && python3 nr_iso_selftest.py decide) >> $LOG 2>&1; rc=$?
  commit research/v2/results/heldout/namerts_isolation_selftest.json "held-out: NameRTS isolation self-test data (one networkx pair, one process against --dist=isolation)"
  commit research/v2/results/heldout/NAMERTS_ISOLATION_SELFTEST.md "NAMERTS_ISOLATION_SELFTEST.md: NameRTS's isolation mode checked on one networkx pair before boto3; pool chosen"
  [ $rc = 0 ] && touch $OV/heldout-nriso.ok && say "HELDOUT: NameRTS isolation self-test passed: pool n=$(cat $OV/heldout-namerts-pool) from boto3 on (results/heldout/NAMERTS_ISOLATION_SELFTEST.md)"
  return $rc
}

nr_mode() {   # NRW / NRWHY for project $1
  if [ $1 = networkx ]; then NRW=1; NRWHY=""
  elif [ -f $OV/heldout-nr-oneprocess ]; then   # (user, 2026-12-06) the isolation self-test failed for memory: one process
    NRW=1; NRWHY="one process, provisional (user, 2026-12-06): as on networkx (xargs -a tests_to_run.txt pytest); NameRTS's isolation self-test was killed for memory at the lane's 3.5 GB (results/heldout/NAMERTS_ISOLATION_SELFTEST.md); to be redone in isolation with the full rerun"
  else NRW=$(cat $OV/heldout-namerts-pool)
       NRWHY="NameRTS's own isolation mode (user, 2026-12-05), as its scripts run it (pytest -n <n> --dist=isolation); n=$NRW: NameRTS's default for projects it never configured is 60; the lane's choice by memory is in results/heldout/NAMERTS_ISOLATION_SELFTEST.md"
  fi
}

run_project() {   # run_project P: the 50-pair result run; rows committed; 2 when stopped for sqlalchemy's end
  local p=$1 py=$W/heldout/$1/b1-venv/bin/python
  echo "$p" > $OV/heldout.current
  local ok
  while true; do
    rm -f $W/$p/b1-stop-$p $OV/heldout-drop-$p
    workers_for $p
    if [ $WK -gt 1 ]; then echo $WK > $OV/heldout.multi; else rm -f $OV/heldout.multi; fi
    say "HELDOUT: $p result run starts ($MODE, $WK worker(s): $WKWHY; rows so far $(okrows $RES/heldout/b1/$p))"
    if [ $WK -gt 1 ]; then lane b1h 0 $WK $py research/v2/heldout_b1.py $p 50 --workers $WK
    else lane b1h 0 1 $py research/v2/heldout_b1.py $p 50; fi
    rm -f $OV/heldout.multi
    ok=$(okrows $RES/heldout/b1/$p)
    for f in $RES/heldout/b1/$p/rows.w*.jsonl; do
      [ -e $f ] && commit ${f#$DEV/} "held-out $p $(basename $f): $ok ok (Proviso v2.5.1, $MODE)"
    done
    # (user, 2026-12-06) a worker drop (guard paused held-out more than twice in an hour): restart with one fewer
    if [ -f $OV/heldout-drop-$p ] && [ "$ok" -lt 50 ]; then
      say "HELDOUT WORKERS: $p stopped at its pair boundary at $ok ok rows; it restarts with $(head -1 $OV/heldout-workers-$p) worker(s)"
      continue
    fi
    break
  done
  rm -f $OV/heldout-drop-$p
  if [ -f $W/$p/b1-stop-$p ] && [ "$ok" -lt 50 ]; then say "HELDOUT: $p stopped at a pair boundary at $ok ok rows ($W/$p/b1-stop-$p: the skip alarm or a lane restart)"; return 2; fi
  say "HELDOUT: $p result run ended with $ok ok rows"
}

if [ "$MODE" = checkrest ]; then   # (user, 2026-12-07) the check steps after the check pair, then exit
  p=${2:?checkrest needs a project}
  nr_mode $p
  if checks_rest $p; then touch $OV/heldout.checked-$p; say "HELDOUT CHECKS PASSED: $p (results/heldout/CHECKS_${p^^}.md)"; exit 0
  else say "HELDOUT STOP: a check failed on $p (results/heldout/CHECKS_${p^^}.md); waiting for the user"; exit 1; fi
fi
cp $DEV/research/v2/heldout_b1.py $WT/research/v2/heldout_b1.py
rm -f $OV/heldout.paused
background & BG=$!
memlog & ML=$!
# (user, 2026-12-06) a side runner frozen by this lane is thawed when the lane stops (nothing then watches xarray)
trap 'kill $BG $ML 2>/dev/null; rm -f $OV/heldout.multi; side_thaw "the held-out lane stopped"; overlap close; rm -f $OV/heldout.current' EXIT
overlap open
say "HELDOUT LANE starts ($MODE): $NOTE"

if [ "$MODE" = beside ] && [ ! -f $OV/heldout.measured ]; then   # (a) networkx's pair peak with 4 recording processes
  n=$(( $(okrows $RES/heldout/check/b1/networkx) + 1 ))
  echo networkx > $OV/heldout.current
  ( pk=0; while true; do c=$(cg b1h-chk peak); [ "$c" -gt "$pk" ] 2>/dev/null && pk=$c && echo $(( pk / 1048576 )) > $OV/heldout.measure_unit_peak; sleep 5; done ) & MP=$!
  lane b1h-chk 1 1 $W/heldout/networkx/b1-venv/bin/python research/v2/heldout_b1.py networkx $n
  kill $MP 2>/dev/null
  read -r pp rp st id <<< "$(python3 -c "
import json,glob
rs=[json.loads(l) for f in glob.glob('$RES/heldout/check/b1/networkx/rows.w*.jsonl') for l in open(f) if l.strip()]
r=max(rs,key=lambda r:r.get('rank',-1)); m=r.get('mem') or {}
print(m.get('pair_peak_mb',0), m.get('record_processes',0), r.get('status'), r['id'][:12])")"
  up=$(cat $OV/heldout.measure_unit_peak 2>/dev/null || echo 0)
  commit research/v2/results/heldout/check/b1/networkx/rows.w0.jsonl "held-out check: networkx rows.w0.jsonl, pair peak with 4 recording processes on the held-out lane"
  if [ "$st" = ok ] && [ "$rp" = 4 ] && [ "$pp" -le 3072 ]; then
    echo "$id pair_peak_mb=$pp unit_peak_mb=$up record_processes=$rp" > $OV/heldout.measured
    say "HELDOUT: networkx pair $id with 4 recording processes: pair peak $pp MB (unit $up MB with page cache) <= 3 GB: the held-out lane starts"
  else
    say "HELDOUT NOT STARTED: networkx pair $id ($st, $rp recording processes): pair peak $pp MB (unit $up MB): not <= 3 GB; waiting for the user"
    exit 1
  fi
fi

for p in $PROJECTS; do
  [ "$(okrows $RES/heldout/b1/$p)" -ge 50 ] && continue
  if [ $p = packaging ] && [ ! -f $OV/heldout-packaging.go ]; then
    say "HELDOUT: packaging waits for overnight/heldout-packaging.go (DIAG_PACKAGING_R1.md reported; testmon decision)"
    until [ -f $OV/heldout-packaging.go ]; do sleep 300; done
  fi
  if [ $p != networkx ] && [ ! -f $OV/heldout-nriso.ok ] && [ ! -f $OV/heldout-nr-oneprocess ]; then
    nriso_selftest || { say "HELDOUT STOP: NameRTS isolation self-test failed (results/heldout/NAMERTS_ISOLATION_SELFTEST.md); waiting for the user"; exit 1; }
  fi
  nr_mode $p
  window_wait "$p"
  if [ $p != networkx ] && [ ! -f $OV/heldout.checked-$p ]; then
    if checks $p; then touch $OV/heldout.checked-$p; say "HELDOUT CHECKS PASSED: $p (results/heldout/CHECKS_${p^^}.md)"
    else say "HELDOUT STOP: a check failed on $p (results/heldout/CHECKS_${p^^}.md); waiting for the user"; exit 1; fi
  fi
  # (user, 2026-12-06) every held-out project but networkx runs offline (heldout_b1.py): before its timed run, its offline
  # check pair confirms that every tool ran to the end offline and that the plain run gives the probe's offline outcomes
  if [ $p != networkx ] && [ ! -f $OV/heldout.offline-ok-$p ]; then
    (cd $DEV/research/v2 && python3 heldout_offline_confirm.py $p) >> $LOG 2>&1; rc=$?
    commit research/v2/results/heldout/OFFLINE_CONFIRM_${p^^}.md "OFFLINE_CONFIRM_${p^^}.md: $p's offline check pair (every tool ran; plain-run outcomes against the probe's) before its timed run"
    [ $rc = 0 ] || { say "HELDOUT STOP: the offline confirmation failed on $p (results/heldout/OFFLINE_CONFIRM_${p^^}.md); waiting for the user"; exit 1; }
    touch $OV/heldout.offline-ok-$p; say "HELDOUT OFFLINE CONFIRMED: $p (results/heldout/OFFLINE_CONFIRM_${p^^}.md); its timed run starts"
  fi
  window_wait "$p's result run"
  run_project $p; rc=$?
  if [ $rc = 2 ]; then touch $OV/heldout.paused; say "HELDOUT: lane stopped at a pair boundary ($p, b1-stop-$p; heldout.paused); it is restarted by hand"; exit 0; fi
done
touch $OV/heldout.done
say "HELDOUT LANE: all six projects done ($MODE)"
