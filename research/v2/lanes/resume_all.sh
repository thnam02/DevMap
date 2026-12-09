#!/bin/bash
# resume_all.sh MODE (user, 2026-12-05): bring back B1 sqlalchemy, B1 xarray beside it and every helper, in
# RESTART_PLAN.md's order (A1 loggers and guards, A2 sqlalchemy lane and watchers, A3 xarray beside, A4 waiters), each
# only if it is not running already. MODE: boot (from proviso-resume.service at WSL boot), now (by hand), dry-run (print
# what would be done, change nothing).
# Refuses to resume when: WSL does not see the expected memory (memory=25400MB -> MemTotal about 24,844 MB); unit b1 or
# b1x is active (a run is going: nothing to do). (user, 2026-12-07) After sqlalchemy has really finished
# (overnight/sqla.done is a file): the loggers and guards, the held-out lane, the B3 starter and the queue after
# sqlalchemy (after_sqla4.sh, resumable by its done markers) and its waiters are resumed; sqlalchemy and xarray-beside
# are not. Runs resume at the first pair without a row (b1.py's own rule). A pair
# folder left by an interrupted pair (newest folder, no row, newer than the rows files) is moved aside first, so its
# possibly half-written map is not reused. Writes "RESUMED AFTER BOOT" (boot) or "RESUMED" (now) to overnight.log.
set -u
MODE=${1:-now}
W=$HOME/proviso-work/v2; RES=$HOME/proviso-dev/research/v2/results; B=$HOME/proviso-logs/bin
L=$HOME/proviso-logs/resume.log; O=$HOME/proviso-logs/overnight.log
MEM_MIN=24300; MEM_MAX=25300
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
log() { echo "$(date -u +%FT%TZ) resume_all($MODE): $*" >> $L; [ "$MODE" = dry-run ] && echo "  log: $*"; return 0; }
say() { [ "$MODE" = dry-run ] && { echo "  overnight: $*"; return; }; echo "$(date -u +%FT%TZ) $*" >> $O; }
do_() { if [ "$MODE" = dry-run ]; then echo "  would run: $*"; else "$@"; fi; }
okrows() { python3 -c "import json,glob;print(sum(1 for f in glob.glob('$RES/b1/$1/rows.w*.jsonl') for l in open(f) if l.strip() and json.loads(l).get('status')=='ok'))"; }
tsess() {   # tmux session NAME CMD, in a scope of its own (outlives this script and its service)
  if tmux has-session -t "=$1" 2>/dev/null; then log "$1: already running"; return 0; fi
  if [ "$MODE" = dry-run ]; then echo "  would start tmux $1: $2"; return 0; fi
  systemd-run --user --scope --quiet --collect --slice=app-tmux.slice tmux new-session -d -s "$1" "$2"
  sleep 1; tmux has-session -t "=$1" 2>/dev/null && log "$1: started" || log "$1: FAILED to start"
}
[ "$MODE" = dry-run ] && echo "resume_all dry-run $(date -u +%FT%TZ)"

# A5 (2026-12-05, user; side_reruns, called after A4, and also when sqlalchemy has finished) the NameRTS settings reruns on the side lane. Both are resumable per pair. They are not resumed
# once the user's stop file (overnight/nrchain_f.stop) or nrchain_f.done exists.
#   nrdask46: dask with NameRTS's registry keywords {"register"}, until results/b1/dask/namerts_kwregister.json has its
#             46 pairs (49 ok rows, less the 3 that after_sqla3.sh step 2 reruns first; those are done later by hand);
#   nrchainf: after nrdask46, pvlib with NameRTS's blacklist, then the isolation pilot and its report (nrchain_f.sh).
# Side-job windows in main_overlap.json still open from before this boot are closed at the boot time first.
side_reruns() {
if [ ! -e $W/overnight/nrchain_f.stop ] && [ ! -e $W/overnight/nrchain_f.done ]; then
  bt=$(date -u -d "$(uptime -s)" +%FT%TZ)
  if [ "$MODE" = dry-run ]; then echo "  would close side-job windows opened before $bt"; else
    python3 - "$bt" <<'PYW' >> $L 2>&1
import json, os, sys
p = os.path.expanduser("~/proviso-work/v2/overnight/main_overlap.json")
d = json.load(open(p))
n = 0
for w in d:
    if w[1] is None and w[2].startswith("side jobs") and w[0] < sys.argv[1]:
        w[1] = sys.argv[1]
        w[2] += " (ended by the WSL restart; end = boot time)"
        n += 1
json.dump(d, open(p + ".new", "w"), indent=1)
os.replace(p + ".new", p)
print("resume_all: side-job windows closed at boot time", sys.argv[1], n)
PYW
  fi
  nd=$(python3 -c "import json,os;f='$RES/b1/dask/namerts_kwregister.json';print(len(json.load(open(f))['pairs']) if os.path.exists(f) else 0)")
  if [ "$nd" -lt 46 ] && ! systemctl --user is-active -q side-nrdask46 && ! pgrep -f 'sidejob.sh nrdask46' > /dev/null; then
    if [ "$MODE" != dry-run ]; then
      python3 - <<'PYW'
import json, os, time
p = os.path.expanduser("~/proviso-work/v2/overnight/main_overlap.json")
d = json.load(open(p))
d.append([time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), None,
          "side jobs (user, 2026-12-05, resumed at boot): NameRTS's dask rerun with its own registry keywords "
          "(namerts_setting_rerun.py: NameRTS's set-up, a full instrumented pytest run of dask's suite, and selection "
          "per pair, in its own tree nrset-w0), 1 CPU (any CPU), MemoryMax 2 GB, lowest CPU and I/O priority"])
json.dump(d, open(p + ".new", "w"), indent=1)
os.replace(p + ".new", p)
PYW
    fi
    tsess nrdask46 "cd ~/proviso-dev/research/v2 && ~/proviso-logs/bin/sidejob.sh nrdask46 env NAMERTS_DEPS=$W/nr-deps-3.13 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $W/nrbench-venvs/dask/bin/python -u namerts_setting_rerun.py run dask kwregister NAMERTS_REGISTRY_KEYWORDS=register --check 1 --skip c68e71d204b3,bd14af0a9757,46751674abfc"
    started="$started; side job nrdask46 (dask NameRTS rerun, $nd/46 pairs done)"
  fi
  tsess nrchainf "bash ~/proviso-logs/bin/nrchain_f.sh"
fi
}
started=""

mem=$(awk '/^MemTotal:/{print int($2/1024)}' /proc/meminfo)
if [ "$mem" -lt $MEM_MIN ] || [ "$mem" -gt $MEM_MAX ]; then
  log "NOT RESUMED: WSL sees $mem MB, expected $MEM_MIN-$MEM_MAX MB (memory=25400MB in .wslconfig)"
  say "NOT RESUMED ($MODE): WSL sees $mem MB of memory, not the expected about 24,844 MB (memory=25400MB); check .wslconfig"
  [ "$MODE" = dry-run ] || exit 1
  echo "  (dry-run goes on past the memory check)"
fi
if systemctl --user is-active -q b1 || systemctl --user is-active -q b1x; then
  log "unit b1 or b1x is active: a run is going, nothing to do"; exit 0
fi
sq=$(okrows sqlalchemy); xr=$(okrows xarray)
log "MemTotal $mem MB; ok rows: sqlalchemy $sq, xarray $xr"

# interrupted pair folders: the newest folder without a row, newer than the project's rows files
for p in sqlalchemy xarray dask networkx boto3 packaging urllib3 s3transfer fsspec; do   # dask: its 3 pairs after sqlalchemy
  case $p in sqlalchemy|xarray|dask) R=$RES/b1/$p ;; *) R=$RES/heldout/b1/$p ;; esac   # held-out lane (heldout_lane.sh)
  d=$(ls -td $W/$p/b1/*/ 2>/dev/null | grep -vE '/[0-9a-f]{12}\.[^/]*/$' | head -1); d=${d%/}; [ -n "$d" ] || continue
  id=$(basename $d)
  grep -qh "\"id\": \"$id" $R/rows.w*.jsonl 2>/dev/null && continue
  newest_rows=$(ls -t $R/rows.w*.jsonl 2>/dev/null | head -1)
  [ -n "$newest_rows" ] && [ $d -nt "$newest_rows" ] || continue
  to=$d.interrupted-$(date -u +%Y%m%dT%H%MZ)
  do_ mv $d $to && log "$p: pair $id has no row and its folder is newer than the rows: moved aside to $(basename $to)"
done

# A1 loggers and guards
tsess loadmon "bash ~/proviso-logs/bin/loadmon.sh >> ~/proviso-logs/load.log"
tsess memmon "bash ~/proviso-logs/bin/memmon.sh >> ~/proviso-logs/mem.log"
tsess sidewatch "bash ~/proviso-logs/bin/sidewatch2.sh >> ~/proviso-logs/sidewatch.log 2>&1"
tsess recwatch "cd /home/thnam/proviso-dev && RESCORE_RESULTS=/home/thnam/proviso-dev/research/v2/results PROVISO_WORK=/home/thnam/proviso-work/v2 nice -n 5 python3 research/v2/recwatch.py watch >> /home/thnam/proviso-logs/recwatch.log 2>&1"
tsess progress "bash ~/proviso-logs/bin/progress_loop.sh >> ~/proviso-logs/progress.log 2>&1"
tsess heartbeat "bash ~/proviso-logs/bin/heartbeat.sh >> ~/proviso-logs/heartbeat.log 2>&1"
tsess mempressure "cd ~/proviso-dev/research/v2 && PROVISO_WORK=$HOME/proviso-work/v2 python3 -u mempressure.py watch >> ~/proviso-logs/mempressure.log 2>&1"   # (user, 2026-12-06) memory-pressure marking
tsess lanes-sync "bash ~/proviso-logs/bin/lanes_sync.sh >> ~/proviso-logs/lanes_sync.log 2>&1"   # (user, 2026-12-06) research/v2/lanes/ in step
[ -f $HOME/proviso-work/v2/overnight/b3.done ] || tsess b3-start "python3 -u ~/proviso-logs/bin/b3_start.py >> ~/proviso-logs/b3_start.log 2>&1"   # (user, 2026-12-06) B3 lane: workers by the fit rule
[ -f $HOME/proviso-work/v2/overnight/b3.done ] || tsess b3-daily "bash ~/proviso-logs/bin/b3_daily.sh >> ~/proviso-logs/b3_daily.log 2>&1"   # (user, 2026-12-06) B3 line for the morning report
[ -f $HOME/proviso-work/v2/overnight/b3.w1-wait ] && tsess b3-w1wait "python3 -u ~/proviso-logs/bin/b3_w1wait.py >> ~/proviso-logs/b3_start.log 2>&1"   # (user, 2026-12-08) B3 sympy: second worker after sqlalchemy, measured peak, 12 GB
[ -f $HOME/proviso-work/v2/overnight/b3.w2-wait ] && tsess b3-w2wait "python3 -u ~/proviso-logs/bin/b3_w2wait.py >> ~/proviso-logs/b3_start.log 2>&1"   # (user, 2026-12-09) B3 sympy: third worker after sqlalchemy, its limit reruns and the dask window
[ -f $HOME/proviso-work/v2/overnight/nightwatch.on ] && tsess nightwatch "bash ~/proviso-logs/bin/nightwatch.sh >> ~/proviso-logs/nightwatch.log 2>&1"   # (user, 2026-12-09) night watcher: safe fixes, alerts for the rest
[ -f $HOME/proviso-work/v2/overnight/sqlapace.on ] && tsess sqlapace "bash ~/proviso-logs/bin/sqlapace.sh"   # (user, 2026-12-09) sqlalchemy pair times against the earlier median, 15% line
[ -f $HOME/proviso-work/v2/overnight/b3guard6.on ] && tsess b3guard6 "bash ~/proviso-logs/bin/b3_newest_guard.sh"   # (user, 2026-12-09) B3 third worker: under 6 GB MemAvailable the newest worker pauses first
[ -f $HOME/proviso-work/v2/overnight/b3.done ] || tsess b3memwatch "bash ~/proviso-logs/bin/b3_memwatch.sh b3"   # (user, 2026-12-08) B3 step peaks beside the unit
[ -f $HOME/proviso-work/v2/overnight/heldout.done ] || tsess heldoutmemstop "bash ~/proviso-logs/bin/heldout_memstop.sh >> ~/proviso-logs/heldout_memstop.log 2>&1"   # (user, 2026-12-08) a held-out harness process killed for memory stops the lane at its pair boundary
tsess b1 "tail -f ~/proviso-logs/b1.log"
tsess b1b "tail -f ~/proviso-logs/b1b.log"

# (user, 2026-12-07) after B1 sqlalchemy: the lanes go on and the queue after it resumes (after_sqla4.sh: the dask
# window, NameRTS's isolation runs beside the lanes, the quiet-machine window, b1v251_queue.sh; RESTART_PLAN.md)
if [ -f $W/overnight/sqla.done ]; then
  started="B1 sqlalchemy has finished: the queue after it"
  if [ -f $W/overnight/heldout.lane ] && [ ! -f $W/overnight/heldout.done ] && [ ! -f $W/overnight/heldout.paused ]; then
    tsess heldout "bash ~/proviso-logs/bin/heldout_lane.sh beside"; started="$started; held-out lane"
  fi
  tsess aftersqla4 "bash ~/proviso-logs/bin/after_sqla4.sh"
  tsess misswatch "bash ~/proviso-logs/bin/misswatch.sh"
  [ -f $HOME/proviso-work/v2/overnight/nrchain_f.stop ] || tsess guardpause "bash ~/proviso-logs/bin/guardpause.sh >> ~/proviso-logs/guardpause.log 2>&1"
  [ -f $HOME/proviso-work/v2/overnight/misscause.after-sqla ] || tsess misscause "bash ~/proviso-logs/bin/miss_causes_run.sh; echo '[miss_causes_run finished]'; sleep infinity"   # (user, 2026-12-07) off after the side-lane drop until after_sqla4 step 3
  [ -f $W/overnight/sqla_rerun.done ] || tsess sqlarerun "bash ~/proviso-logs/bin/sqla_rerun.sh"
  [ -f $W/overnight/audit_after_b1.done ] || tsess auditwait "bash ~/proviso-logs/bin/audit_after_b1.sh"
  side_reruns
  word=$([ "$MODE" = boot ] && echo "RESUMED AFTER BOOT" || echo "RESUMED")
  say "$word: ${started}; ok rows sqlalchemy $sq/50, xarray $xr/50; helpers per RESTART_PLAN.md (MemTotal $mem MB)"
  log "$word: done (after sqlalchemy)"
  exit 0
fi

# A2 sqlalchemy
started=""
if [ "$sq" -lt 50 ]; then
  [ -f $W/sqlalchemy/b1-stop-sqlalchemy ] && { do_ rm -f $W/sqlalchemy/b1-stop-sqlalchemy; log "sqlalchemy stop file removed"; }
  tsess b1memfine "bash ~/proviso-logs/bin/b1memfine.sh"
  tsess sqlalane "bash ~/proviso-logs/bin/capped.sh b1 ~/proviso-logs/b1.log /usr/bin/taskset -c 0-5 /usr/bin/env B1_WORKERS_sqlalchemy=1 PW_sqlalchemy=4 B1_VER=2.5.1 PROVISO_TEST_TIMEOUT=3600 B1_MARK_SUITE_LIMIT=1 /bin/bash ~/proviso-logs/bin/b1run_v25.sh 50 sqlalchemy"   # (user, 2026-12-07) 3600 s from the start, sqlalchemy only
  started="sqlalchemy (1 worker, 4 recording processes, CPUs 0-5) from ok row $sq"
  if [ "$MODE" != dry-run ]; then
    for k in $(seq 1 90); do systemctl --user is-active -q b1 && break; sleep 2; done
    systemctl --user is-active -q b1 && log "unit b1 active" || log "WARNING: unit b1 not active after 180 s"
  fi
  tsess sqlarestart "bash ~/proviso-logs/bin/sqla_lane.sh"
  tsess sidebind "bash ~/proviso-logs/bin/sidebind.sh"
  tsess stallwatch "bash ~/proviso-logs/bin/stallwatch.sh sqlalchemy"
fi

# (user, 2026-12-07) 50 ok rows but overnight/sqla.done not yet a file: sqla_lane.sh goes on with sqlalchemy's suite-limit
# reruns (3600 s, one pair per fresh process), then writes sqla.done
if [ "$sq" -ge 50 ] && [ ! -f $W/overnight/sqla.done ]; then
  tsess sqlarestart "bash ~/proviso-logs/bin/sqla_lane.sh"; started="${started:+$started; }sqlalchemy's suite-limit reruns (sqla_lane.sh)"
fi

# A3 xarray beside sqlalchemy
if [ "$xr" -lt 50 ] && [ "$sq" -lt 50 ]; then
  if [ -e $W/overnight/beside.end ]; then
    do_ mv $W/overnight/beside.end $W/overnight/beside.end.before-$(date -u +%Y%m%dT%H%MZ)
    log "beside.end left by the stop moved aside (xarray has $xr ok rows, sqlalchemy not finished)"
  fi
  tsess beside "bash ~/proviso-logs/bin/beside3.sh"
  started="$started; xarray beside it (1 worker, CPU 9, 5,632 MB, 19 GB guard) from ok row $xr"
fi

# (2026-12-05, user) the held-out lane beside sqlalchemy and xarray, unless it has finished or stopped
# (user, 2026-12-07: no longer tied to sqlalchemy running)
if [ -f $W/overnight/heldout.lane ] && [ ! -f $W/overnight/heldout.done ] && [ ! -f $W/overnight/heldout.paused ]; then
  tsess heldout "bash ~/proviso-logs/bin/heldout_lane.sh beside"
  started="$started; held-out lane (CPUs 6,7,8,10,11, 3.5 GB)"
fi

# A4 waiters
tsess aftersqla4 "bash ~/proviso-logs/bin/after_sqla4.sh"   # (user, 2026-12-07) replaces after_sqla3.sh
tsess visend "bash ~/proviso-logs/bin/vis_end.sh"
tsess misswatch "bash ~/proviso-logs/bin/misswatch.sh"
# (user, overnight 2026-12-05/06) more than 2 memory-guard pauses in an hour: drop the side lane (guardpause.sh)
[ -f $HOME/proviso-work/v2/overnight/nrchain_f.stop ] || tsess guardpause "bash ~/proviso-logs/bin/guardpause.sh >> ~/proviso-logs/guardpause.log 2>&1"
[ -f $HOME/proviso-work/v2/overnight/misscause.after-sqla ] || tsess misscause "bash ~/proviso-logs/bin/miss_causes_run.sh; echo '[miss_causes_run finished]'; sleep infinity"   # (user, 2026-12-07) off after the side-lane drop until after_sqla4 step 3
[ -f $W/overnight/sqla_rerun.done ] || tsess sqlarerun "bash ~/proviso-logs/bin/sqla_rerun.sh"   # (2026-12-06, user)
[ -f $W/overnight/audit_after_b1.done ] || tsess auditwait "bash ~/proviso-logs/bin/audit_after_b1.sh"   # (2026-12-06, user) set-up audit after B1 sqlalchemy and xarray end

side_reruns

word=$([ "$MODE" = boot ] && echo "RESUMED AFTER BOOT" || echo "RESUMED")
say "$word: ${started:-no run to resume}; ok rows sqlalchemy $sq/50, xarray $xr/50; helpers per RESTART_PLAN.md (MemTotal $mem MB)"
log "$word: done"
