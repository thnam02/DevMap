#!/bin/bash
# b3_unit.sh UNIT WHAT ARGS... (user, 2026-12-06): one B3 unit from the B3 worktree (~/devmap-v251-b3: src at
# proviso-v2.5.1, research/v2 from ~/proviso-dev), 1 worker, MemoryMax 4 GB (no swap), OOMScoreAdjust 800 (kill order:
# side lane 900, B3 800, held-out 700, xarray 500, sqlalchemy 200), nice 10, on the CPUs the other lanes use least
# (B3_CPUS, else overnight/b3.cpus.<UNIT>, else the 2 least busy over 10 s), OOMPolicy=continue. Its window goes to overnight/main_overlap.json.
# WHAT is the text of that window. ARGS: b3.py's arguments. Exit: the unit's exit status, or 4 after a memory kill.
# (user, 2026-12-08) B3_MEMMAX: the unit's MemoryMax (default 4G; the sympy phase reads overnight/b3.memmax.sympy in
# b3_run.sh); it goes into B3_TIMING_NOTE, so every row carries the cap it ran under. Every -E value is quoted (a value
# with spaces, such as B3_LAST_RESULT="worker exit 255", made systemd-run try to run `exit`). A process of the unit
# killed by the OOM killer (b3.py itself or any child) writes overnight/b3.memkill.<UNIT> and exits 4: b3_run.sh then
# stops that worker for good (no automatic restart) and b3_start.py starts nothing while such a file exists.
set -u
U=$1; WHAT=$2; shift 2
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; WT=$HOME/devmap-v251-b3; B=$HOME/proviso-logs; LOG=$B/b3.log
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
log() { echo "$(date -u +%FT%TZ) b3_unit $U: $*" | tee -a $B/resume.log >> $LOG; }
least_cpus() {   # the n CPUs with the least busy time over 10 s
  python3 - "$1" <<'EOF'
import sys, time
def snap():
    out = {}
    for l in open("/proc/stat"):
        if l.startswith("cpu") and l[3].isdigit():
            f = l.split(); v = list(map(int, f[1:]))
            out[int(f[0][3:])] = (sum(v) - v[3] - v[4], sum(v))
    return out
a = snap(); time.sleep(10); b = snap()
busy = sorted((round(100 * (b[c][0] - a[c][0]) / max(1, b[c][1] - a[c][1])), c) for c in a)
print(",".join(str(c) for _, c in sorted(busy)[:int(sys.argv[1])]), " ".join(f"{c}:{p}%" for p, c in sorted(busy, key=lambda x: x[1])))
EOF
}
window() {   # window open|close TEXT
  python3 - "$1" "$2" <<'EOF'
import json, os, sys, time
p = os.path.expanduser("~/proviso-work/v2/overnight/main_overlap.json")
d = json.load(open(p))
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
if sys.argv[1] == "open":
    d.append([now, None, sys.argv[2]])
else:
    for w in reversed(d):
        if w[1] is None and w[2] == sys.argv[2]:
            w[1] = now
            break
json.dump(d, open(p + ".new", "w"), indent=1)
os.replace(p + ".new", p)
EOF
}
# research/v2 from ~/proviso-dev into the worktree (its src stays at 6de5486)
rsync -a --exclude results/ --exclude __pycache__/ $DEV/research/v2/ $WT/research/v2/
[ -n "$(git -C $WT status --porcelain -- src)" ] && { log "STOP: the worktree's src has local changes"; exit 1; }
# (user, 2026-12-07) overnight/b3.cpus.<UNIT> names the unit's CPUs (b3: two of sqlalchemy's least used cores; b3-w1: 9)
if [ -n "${B3_CPUS:-}" ]; then CPUS=$B3_CPUS
elif [ -s $W/overnight/b3.cpus.$U ]; then CPUS=$(head -1 $W/overnight/b3.cpus.$U | tr -d ' 
'); log "CPUs from overnight/b3.cpus.$U: $CPUS"
else read -r CPUS LOAD <<< "$(least_cpus 2)"; log "CPU busy over 10 s: $LOAD"; fi
CAP=${B3_MEMMAX:-4G}
NOTE="B3 lane: 1 worker on CPUs $CPUS, MemoryMax $CAP, beside B1 sqlalchemy, B1 xarray, the held-out lane and the side lane: its times are not comparable with a run alone"
TEXT="$WHAT (b3_unit.sh $U, user 2026-12-06): 1 worker on CPUs $CPUS, MemoryMax $CAP, OOMScoreAdjust 800, nice 10"
window open "$TEXT"
trap 'window close "$TEXT"' EXIT
log "start on CPUs $CPUS: b3.py $*"
systemctl --user reset-failed $U 2>/dev/null
T0=$(date +%s)
systemd-run --user --wait --collect --quiet --unit=$U --slice=app.slice -p MemoryMax=$CAP -p MemorySwapMax=0 \
  -p CPUQuota=200% -p Nice=10 -p OOMScoreAdjust=800 -p OOMPolicy=continue -p LimitNOFILE=65536 \
  -p StandardOutput=append:$LOG -p StandardError=append:$LOG -p WorkingDirectory=$WT \
  -E "PROVISO_WORK=$W" -E "RESCORE_RESULTS=$DEV/research/v2/results" -E "B3_OUT=${B3_OUT:-$DEV/research/v2/results/b3}" \
  -E "B3_ONLY=${B3_ONLY:-}" -E "B3_TIMING_NOTE=$NOTE" -E "B3_LAST_RESULT=${B3_LAST_RESULT:-}" -E "B3_DEADLINE=${B3_DEADLINE:-}" \
  -E "PROVISO_TEST_TIMEOUT=${PROVISO_TEST_TIMEOUT:-1800}" -E "PROVISO_WORKERS=${PROVISO_WORKERS:-4}" -E NAMERTS_WORKERS=1 \
  -E NAMERTS_HOME=$W/NameRTS -E NAMERTS_DEPS=$W/nr-deps-3.12 -E TDAD_SRC=$W/TDAD/tdad/src -E PROVISO_TAG=proviso-v2.5.1 \
  -E HOME=$HOME -E PATH=$PATH /usr/bin/taskset -c $CPUS $W/../venv/bin/python -u research/v2/b3.py "$@"
rc=$?
log "exit $rc ($(systemctl --user show $U -p Result --value 2>/dev/null))"
oom=$(journalctl --user -u $U --since "@$T0" -o short-iso --no-pager 2>/dev/null | grep -m1 -iE "killed by the OOM killer|oom-kill")
if [ -n "$oom" ]; then
  echo "$(date -u +%FT%TZ) unit $U (MemoryMax $CAP): a process was killed for memory; journal: $oom" > $W/overnight/b3.memkill.$U
  log "memory kill (MemoryMax $CAP): $oom; wrote overnight/b3.memkill.$U; exit 4 (the worker stops for good)"
  exit 4
fi
exit $rc
