#!/bin/bash
# after_window_side.sh (user, 2026-12-11): side work that waits for B3 sympy to end; it starts once the second quiet
# window has closed (overnight/second_window.closed; side jobs are held during the window) and C: has 20 GB free.
#  1. MISS_CAUSES for B1 sqlalchemy, once, with MemoryMax 6G: above the 2 GB side limit for this one job, because it
#     loads a pair's ~800 MB coverage map (2.09 GB when killed at 2G on 11 Dec 18:48Z). Side priority (nice 19, CPU and IO
#     weight 1, one CPU), under the memory guard (sidegate in heldout_select._turn). It goes before the v2.5.1 ablation
#     (user, 2026-12-11): overnight/abl251.pending is moved aside for it and put back, and miss_causes_run.sh's own
#     mc-sqlalchemy unit (2G), if it is waiting at its gate, is frozen meanwhile and thawed after.
#  2. The v2.5.1 ablation (abl251.py, worktree proviso-v2.5.1) for xarray, sqlalchemy and dask's last pair, as lane251b.sh
#     ran it (side slice, MemoryMax 6G, side.lock) plus a CPU limit (CPUQuota 100%) and no swap. abl251.pending is
#     removed when no ablation pair is left. Each result file committed on its own. Tmux afterwin.
W=$HOME/proviso-work/v2; OV=$W/overnight; DEV=$HOME/proviso-dev; RES=$DEV/research/v2/results; WT=$HOME/devmap-v251-6de5486
L=$HOME/proviso-logs/resume.log; O=$HOME/proviso-logs/overnight.log; A=$HOME/proviso-logs/nightwatch.alerts
SQ=$HOME/proviso-work/venv/bin/python; NB=$W/nrbench-venvs; PEND=$OV/abl251.pending; LOCK=$OV/side.lock
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
NOTE="side slice (nice 19, CPU weight 1, one CPU) beside B1b sympy on the main slice: record_s, secs and selection times are not used for overhead"
log() { echo "$(date -u +%FT%TZ) after_window_side: $*" >> $L; }
say() { echo "$(date -u +%FT%TZ) AFTER WINDOW SIDE: $*" >> $O; log "$*"; }
cfree() { df -B1 --output=avail /mnt/c | tail -1; }
c() { cd $DEV && git add -- "$1" 2>/dev/null && { git diff --cached --quiet -- "$1" || $G commit -q -m "$2" -- "$1"; }; }
envof() { case $1 in sqlalchemy) echo "" ;; *) echo "-E NAMERTS_DEPS=$W/nr-deps-3.13" ;; esac; }
killed() { journalctl --user -u $1 --since "$2" --no-pager 2>/dev/null | grep -cE 'oom-kill|code=killed|OOM killer'; }
log "waiting for the second window to close and 20 GB free on C:"
until [ -f $OV/second_window.closed ]; do sleep 300; done
until [ $(cfree) -ge $((20 * 1073741824)) ]; do sleep 300; done

# 1.
if [ ! -f $OV/mc6g-sqlalchemy.done ]; then
  vs=$(python3 -c "
import json, glob
print(' '.join(sorted({str(json.loads(l).get('format', '')).split('/', 1)[-1] for f in glob.glob('$RES/b1/sqlalchemy/rows.w*.jsonl') for l in open(f)})))")
  fz=""; if systemctl --user is-active -q mc-sqlalchemy; then systemctl --user freeze mc-sqlalchemy && fz=1 && log "miss_causes_run.sh's mc-sqlalchemy (2G) frozen while the 6G run goes"; fi
  [ -e $PEND ] && mv $PEND $PEND.aside-for-mc6g && log "abl251.pending moved aside for MISS_CAUSES sqlalchemy (6G)"
  say "MISS_CAUSES sqlalchemy with MemoryMax 6G (above the 2 GB side limit for this one job: it loads an ~800 MB map), versions: $vs"
  for v in $vs; do
    case $v in 2.3*) dir=$DEV ;; 2.5) dir=$HOME/devmap-tag-v2.5 ;; 2.5.1) dir=$WT ;; *) continue ;; esac
    t0=$(date -u '+%F %T'); systemctl --user reset-failed mc6g-sqlalchemy 2>/dev/null
    systemd-run --user --wait --collect --quiet --unit=mc6g-sqlalchemy --slice=app-side.slice -p Nice=19 -p CPUWeight=1 \
      -p IOWeight=1 -p OOMScoreAdjust=900 -p LimitNOFILE=65536 -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=100% \
      -p StandardOutput=append:$HOME/proviso-logs/misscause.log -p StandardError=append:$HOME/proviso-logs/misscause.log \
      -p WorkingDirectory=$dir -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E B1_OUT=$RES/b1 -E HOME=$HOME \
      -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $NB/sqlalchemy/bin/python research/v2/miss_causes.py run b1 sqlalchemy
    rc=$?; k=$(killed mc6g-sqlalchemy "$t0"); log "mc6g-sqlalchemy v$v exit $rc, kill lines $k"
    [ "$k" = 0 ] || { m="MISS_CAUSES sqlalchemy (6G) was killed (v$v): not a result, not retried; see misscause.log"; echo "$(date -u +%FT%TZ) $m" | tee -a $O >> $A; }
  done
  [ -e $PEND.aside-for-mc6g ] && mv $PEND.aside-for-mc6g $PEND && log "abl251.pending put back"
  [ -n "$fz" ] && systemctl --user thaw mc-sqlalchemy && log "mc-sqlalchemy (2G) thawed: it waits for the ablation at its gate as before"
  (cd $DEV/research/v2 && PROVISO_WORK=$W $SQ miss_causes.py write >> $HOME/proviso-logs/misscause.log 2>&1)
  f=research/v2/results/b1/MISS_CAUSES.md
  c $f "MISS_CAUSES.md: B1 sqlalchemy added (one 6G side run, user 2026-12-11)"
  touch $OV/mc6g-sqlalchemy.done
fi

# 2.
left() { (cd $WT && PROVISO_WORK=$W RESCORE_RESULTS=$RES $SQ research/v2/abl251.py todo $1 2>/dev/null | awk '{print $2}'); }
for p in xarray sqlalchemy dask; do
  n=$(left $p); [ -n "$n" ] && [ "$n" -gt 0 ] || continue
  touch $PEND; say "v2.5.1 ablation $p: $n pairs (side slice, 6G, CPUQuota 100%)"
  t0=$(date -u '+%F %T'); systemctl --user reset-failed abl251-$p 2>/dev/null
  flock $LOCK systemd-run --user --wait --collect --quiet --unit=abl251-$p --slice=app-side.slice -p Nice=19 -p CPUWeight=1 \
    -p IOWeight=1 -p OOMScoreAdjust=900 -p LimitNOFILE=65536 -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=100% \
    -p StandardOutput=append:$HOME/proviso-logs/vo.log -p StandardError=append:$HOME/proviso-logs/vo.log \
    -p WorkingDirectory=$WT -E PROVISO_WORK=$W -E NAMERTS_HOME=$W/NameRTS -E TDAD_SRC=$W/TDAD/tdad/src \
    -E NAMERTS_WORKERS=1 -E RESCORE_RESULTS=$RES -E B1_OUT=$RES/b1 -E "VO_TIMING_NOTE=$NOTE" -E PROVISO_TAG=proviso-v2.5.1 \
    -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $(envof $p) $NB/$p/bin/python research/v2/abl251.py run $p
  rc=$?; k=$(killed abl251-$p "$t0"); log "abl251-$p exit $rc, kill lines $k"
  [ "$k" = 0 ] || { m="v2.5.1 ablation $p: unit killed (memory?); pairs not written are not results"; echo "$(date -u +%FT%TZ) $m" | tee -a $O >> $A; }
  (cd $WT && RESCORE_RESULTS=$RES PROVISO_WORK=$W $SQ research/v2/abl251.py write >> $HOME/proviso-logs/vo.log 2>&1)
  m=$(python3 -c "import json;rs=[json.loads(l) for l in open('$RES/b1/$p/ablation-v2.5.1.jsonl')];print(len({r['id'] for r in rs if 'error' not in r}))" 2>/dev/null)
  c research/v2/results/b1/$p/ablation-v2.5.1.jsonl "B1 $p: RQ2 ablation on v2.5.1 from the v2.5.1 maps, one part off at a time ($m pairs)"
  c research/v2/results/b1/ABLATION_V251.md "ABLATION_V251.md: RQ2 ablation on v2.5.1, $p added"
done
(cd $DEV && GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap')
rest=0; for p in pvlib pygments loguru datasette sqlglot pylint seaborn sympy sphinx xarray dask sqlalchemy; do
  n=$(left $p); [ -z "$n" ] || [ "$n" = 0 ] || rest=1; done
[ $rest = 0 ] && rm -f $PEND && log "no ablation pair left: abl251.pending removed"
say "done (ablation pairs left: $rest)"
