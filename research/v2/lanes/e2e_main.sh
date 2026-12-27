#!/bin/bash
# e2e_main.sh (user, 2026-12-06): what test time leaves out, measured. On 3 pairs per B1 project (the 3 lowest-rank
# v2.5.1 rows; sympy has none yet), scenario S, from the worktree at proviso-v2.5.1: ValueRTS's selection really run
# (cold and warm), then pytest on exactly the selected tests and pytest on the whole suite, each timed from process
# start to exit with a phases plugin (research/v2/end_to_end.py measure). On the main slice when it is free:
# heldout_b1.sh (after_sqla3.sh's held-out step) calls it after nriso_main.sh and before the held-out lane resumes alone;
# it holds overnight/main_rerun.lock for its whole run, as TOOL_COST does. One unit per project: 12 CPUs, nice 10,
# MemoryMax 16 GB, OOMPolicy=continue. Then END_TO_END.md is written again. Done: overnight/e2e_main.done.
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; V=$DEV/research/v2; RES=$V/results; WT=$HOME/devmap-v251-6de5486
B=$HOME/proviso-logs; L=$B/resume.log; O=$B/overnight.log; LOG=$B/e2e_main.log; OV=$W/overnight
SQ=$HOME/proviso-work/venv/bin/python; NB=$W/nrbench-venvs
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
PROJECTS="${E2E_PROJECTS:-pvlib pygments loguru datasette sqlglot pylint seaborn sphinx xarray dask sqlalchemy}"   # (2026-12-11) the second quiet window passes its own list and order
# (2026-12-11, user) as B1 ran them: datasette's temporary files on tmpfs (per-test SQLite databases; fsync on WSL's
# virtual disk), xarray on one CPU (results/b1/XARRAY_SEGFAULT.md: netCDF4 under dask threads crashes with several CPUs)
tmpof() { [ "$1" = datasette ] && echo /dev/shm/proviso-tmp-e2e-$1 || echo /tmp/proviso-tmp-e2e-$1; }
bindof() { [ "$1" = xarray ] && echo "/usr/bin/taskset -c 11"; }
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
log() { echo "$(date -u +%FT%TZ) e2e_main: $*" | tee -a $L >> $LOG; }
say() { echo "$(date -u +%FT%TZ) $*" >> $O; log "$*"; }
[ -f $OV/e2e_main.done ] && { log "already done"; exit 0; }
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
commit() { cd $DEV && git add -- "$1" && { git diff --cached --quiet -- "$1" || $G commit -q -m "$2" -- "$1"; }
           GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'; cd $V; }
pyof() { case $1 in sqlglot|pygments|datasette) echo $SQ ;; *) echo $NB/$1/bin/python ;; esac; }
# the worktree runs the measurement (its src is v2.5.1; ~/proviso-dev's src is the frozen v2.3.2)
for f in end_to_end.py plug/e2e_phases.py; do cmp -s $V/$f $WT/research/v2/$f || cp $V/$f $WT/research/v2/$f; done

exec 8>>$OV/main_rerun.lock
log "waiting for main_rerun.lock"; flock 8; log "main_rerun.lock held"
TEXT="end-to-end gap measurement (e2e_main.sh, user 2026-12-06): 3 pairs per B1 project, ValueRTS's selection and pytest on the selected tests and on the whole suite, main slice, one unit per project, 12 CPUs, nice 10, MemoryMax 16 GB; nothing timed beside it"
window open "$TEXT"
trap 'window close "$TEXT"' EXIT
log "running beside it: $(systemctl --user list-units --type=service --state=active --no-legend | awk '{print $1}' | grep -vE 'keepalive|resume|dbus' | paste -sd' ')"
say "E2E MAIN: measuring what test time leaves out, 3 pairs per B1 project ($PROJECTS)"
for p in $PROJECTS; do
  u=e2e-$p; systemctl --user reset-failed $u 2>/dev/null
  TD=$(tmpof $p); rm -rf $TD; mkdir -p $TD
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 \
    -p CPUQuota=1200% -p Nice=10 -p OOMScoreAdjust=600 -p OOMPolicy=continue -p LimitNOFILE=65536 \
    -p StandardOutput=append:$LOG -p StandardError=append:$LOG -p WorkingDirectory=$WT \
    -E PROVISO_WORK=$W -E NAMERTS_HOME=$W/NameRTS -E TDAD_SRC=$W/TDAD/tdad/src -E PROVISO_TAG=proviso-v2.5.1 \
    -E PROVISO_WORKERS=4 -E B1_PAIR_WORKERS=1 -E RESCORE_RESULTS=$RES -E B1_OUT=$RES/b1 -E TMPDIR=$TD \
    -E HOME=$HOME -E PATH=$PATH $(bindof $p) $(pyof $p) -u research/v2/end_to_end.py measure $p
  log "$p exit $?"
  rm -rf $TD
  commit research/v2/results/end_to_end_gap.json "end_to_end_gap.json: what test time leaves out, measured on 3 $p pairs (main slice)"
done
( cd $V && RESCORE_RESULTS=$RES python3 end_to_end.py report ) >> $LOG 2>&1
commit research/v2/results/end_to_end.json "end_to_end.json: end-to-end time per tool and pair, with the main-slice gap measurement"
commit research/v2/results/END_TO_END.md "END_TO_END.md: section 2, what test time leaves out, measured on 3 pairs per B1 project"
touch $OV/e2e_main.done
say "E2E MAIN: done (results/END_TO_END.md section 2); the held-out lane goes on"
