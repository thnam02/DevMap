#!/bin/bash
# lanes/part2_lane.sh (user, 2026-12-18): item e of the after-tag order. The audit's Part 2 (research/v2/part2_run.py,
# 76 cases, phase timing on, three workers), then the sqlalchemy part of the v2.5.1 ablation.
# Gates: after Track E and Track F (overnight/after_tag.done), the B3 testmon reruns (no b3tm_after.sh), NameRTS's
# isolation queue (overnight/nriso_full.done), regeneration stage 2 and the deferred pairs (no regen_lane.sh), no
# main.window. Benchmark and fix-round jobs come first: Part 2 starts only when none of them is left.
# Part 2 holds overnight/main_rerun.lock while it runs (other main-slice reruns wait). Its results are committed one
# file per commit, then the ablation runs once as slot_1216.sh specified it (MemoryMax 14G, one CPU, side-slice settings,
# side.lock, quiet slot: MemAvailable >= 14336 MB, no main.window; a kill is reported, not retried).
# Alerts "PART 2:"; log ~/proviso-logs/part2.log. tmux part2.
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; DEV=$HOME/proviso-dev; RES=$DEV/research/v2/results
WT=$HOME/devmap-v251-6de5486; NB=$W/nrbench-venvs; SQ=$HOME/proviso-work/venv/bin/python
L=$HOME/proviso-logs/part2.log; A=$HOME/proviso-logs/nightwatch.alerts
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
log() { echo "$(date -u +%FT%TZ) part2_lane: $*" >> $L; }
say() { echo "$(date -u +%FT%TZ) PART 2: $*" >> $A; log "$*"; }
c() { cd $DEV && git add -- "$1" 2>/dev/null && { git diff --cached --quiet -- "$1" || for i in 1 2 3 4 5; do $G commit -q -m "$2" -- "$1" && break; sleep 15; done; }; }
push() { cd $DEV && GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>/dev/null || log "push failed (heartbeat retries)"; }
killed() { journalctl --user -u $1 --since "$2" --no-pager 2>/dev/null | grep -cE 'oom-kill|code=killed|OOM killer'; }
mavail() { awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo; }

ready() { [ -f $OV/after_tag.done ] && [ -f $OV/nriso_full.done ] && [ ! -f $OV/main.window ] &&
          ! pgrep -f 'b3tm_after.sh' > /dev/null && ! pgrep -f 'regen_lane.sh' > /dev/null; }
log "waiting: after_tag.done, nriso_full.done, no b3tm_after.sh, no regen_lane.sh, no main.window"
until ready; do sleep 600; done

if [ ! -f $OV/part2.done ]; then
  say "Part 2 starts: 76 cases, three workers, phase timing on (part2_run.py $(cd $DEV && git log -1 --format=%h -- research/v2/part2_run.py))"
  cd $DEV/research/v2
  flock $OV/main_rerun.lock $SQ part2_run.py run >> $L 2>&1
  rc=$?; log "part2_run.py run exit $rc"
  $SQ part2_run.py collect >> $L 2>&1
  for f in $(cd $DEV && git ls-files --others --modified --exclude-standard -- research/v2/results/audit/part2); do
    c "$f" "audit Part 2: $(basename $f) (part2_run.py collect)"
  done
  c research/v2/results/stats/phases_part2.json "stats/phases_part2.json: Part 2 phase timing (phases.py part2)"
  c research/v2/results/stats/PHASES_PART2.md "stats/PHASES_PART2.md: Part 2 phase timing (phases.py part2)"
  push
  touch $OV/part2.done
  say "Part 2 done (run exit $rc): $($SQ part2_run.py status 2>/dev/null | tr '\n' ' ')"
fi

# the sqlalchemy part of the v2.5.1 ablation, once
left() { (cd $WT && PROVISO_WORK=$W RESCORE_RESULTS=$RES $SQ research/v2/abl251.py todo $1 2>/dev/null | awk '{print $2}'); }
if [ ! -f $OV/abl251x-sqlalchemy.tried ]; then
  n=$(left sqlalchemy)
  if [ -n "$n" ] && [ "$n" -gt 0 ]; then
    until [ ! -f $OV/main.window ] && [ "$(mavail)" -ge 14336 ]; do sleep 120; done
    touch $OV/abl251.pending $OV/abl251x-sqlalchemy.tried
    NOTE="one-off 14G run in a quiet slot (user 2026-12-16), side slice settings, one CPU: record_s, secs and selection times are not used for overhead"
    say "v2.5.1 ablation sqlalchemy: $n pairs, one-off MemoryMax 14G, one CPU (CPUQuota 100%)"
    t0=$(date -u '+%F %T'); systemctl --user reset-failed abl251x-sqlalchemy 2>/dev/null
    flock $OV/side.lock systemd-run --user --wait --collect --quiet --unit=abl251x-sqlalchemy --slice=app-side.slice -p Nice=19 -p CPUWeight=1 \
      -p IOWeight=1 -p OOMScoreAdjust=900 -p LimitNOFILE=65536 -p MemoryMax=14G -p MemorySwapMax=0 -p CPUQuota=100% \
      -p StandardOutput=append:$HOME/proviso-logs/vo.log -p StandardError=append:$HOME/proviso-logs/vo.log \
      -p WorkingDirectory=$WT -E PROVISO_WORK=$W -E NAMERTS_HOME=$W/NameRTS -E TDAD_SRC=$W/TDAD/tdad/src \
      -E NAMERTS_WORKERS=1 -E RESCORE_RESULTS=$RES -E B1_OUT=$RES/b1 -E "VO_TIMING_NOTE=$NOTE" -E PROVISO_TAG=proviso-v2.5.1 \
      -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin $NB/sqlalchemy/bin/python research/v2/abl251.py run sqlalchemy
    rc=$?; k=$(killed abl251x-sqlalchemy "$t0"); log "abl251x-sqlalchemy exit $rc, kill lines $k"
    (cd $WT && RESCORE_RESULTS=$RES PROVISO_WORK=$W $SQ research/v2/abl251.py write >> $HOME/proviso-logs/vo.log 2>&1)
    m=$(python3 -c "import json;rs=[json.loads(l) for l in open('$RES/b1/sqlalchemy/ablation-v2.5.1.jsonl')];print(len({r['id'] for r in rs if 'error' not in r}))" 2>/dev/null)
    c research/v2/results/b1/sqlalchemy/ablation-v2.5.1.jsonl "B1 sqlalchemy: RQ2 ablation on v2.5.1 from the v2.5.1 maps, one part off at a time ($m pairs; one-off 14G run)"
    c research/v2/results/b1/ABLATION_V251.md "ABLATION_V251.md: RQ2 ablation on v2.5.1, sqlalchemy (one-off 14G run)"
    push
    if [ "$k" != 0 ]; then say "v2.5.1 ablation sqlalchemy was KILLED at 14G ($m pairs written): not a result, not retried; waiting for the user"
    else say "v2.5.1 ablation sqlalchemy: exit $rc, $m pairs written, $(left sqlalchemy) left"; fi
    rest=0; for p in pvlib pygments loguru datasette sqlglot pylint seaborn sympy sphinx xarray dask sqlalchemy; do
      x=$(left $p); [ -n "$x" ] && rest=$((rest + x)); done
    [ $rest = 0 ] && rm -f $OV/abl251.pending && log "no ablation pair left: abl251.pending removed"
  else
    log "ablation sqlalchemy: no pair left ($n)"
  fi
fi
say "item e finished (Part 2 and the sqlalchemy ablation)"
