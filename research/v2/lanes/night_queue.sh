#!/bin/bash
# night_queue.sh (user, 2026-12-19, night watch): the queue after Track F, in the user's order, each step once
# (overnight/nq.<step>.done), so a restart resumes where it stopped. Decisions go to results/NIGHT_WATCH_1220.md.
#  2 the testmon make-up block (option a): pygments and sqlglot, testmon alone, in a copy of the shared venv without
#    httpcore and httpx (regen_run.py prepare-env b1; the live venv only read), as a quiet main-slice block
#    (trackf.py makeup; unit trackf-makeup-*, so every lane that waits on trackf-* units waits). Before it, each
#    project's package and tests at every pair commit are searched for an import of httpcore or httpx: a hit stops that
#    project's make-up. Projects added by a failed pre-check use another environment: not in this copy, recorded.
#  3 the paused side loops continued (Track F is over); paper_checks.py run and write on the side slice, committed.
#  4 main.window removed: the B3 testmon reruns (b3tm_after.sh) and NameRTS's isolation queue (nriso_full.sh) start on
#    their own gates.
#  5 the shared trace and both simulations (lanes/trace10_run.sh side | main | sim), when that script is committed;
#    the main-slice part after nriso_full.done and the end of b3tm_after.sh.
#  6 overnight/after_tag.done made: section 8 (part8_run.sh) and the rest of the earlier queue go on their own gates.
# Disk: below 12 GB free on C: (projected), the step about to write waits, recorded.
W=$HOME/proviso-work/v2; OV=$W/overnight; DEV=$HOME/proviso-dev; V=$DEV/research/v2; B=$HOME/proviso-logs
LOG=$B/night_queue.log; PYV=$HOME/proviso-work/venv-v26/bin/python; PS=$HOME/proviso-work/venv-stats/bin/python
SQ=$HOME/proviso-work/venv/bin/python; COPY=$W/regen-envs/venv-nohttpx/bin/python
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
NW="bash $V/lanes/nw_note.sh"
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
say() { echo "$(date -u +%FT%TZ) night_queue: $*" >> $LOG; echo "$(date -u +%FT%H:%MZ) $*" > $OV/current_job.txt; }
done_() { [ -e $OV/nq.$1.done ]; }
mark() { date -u +%FT%TZ > $OV/nq.$1.done; }
freegb() { df --output=avail -BG /mnt/c | tail -1 | tr -dc 0-9; }
disk() {   # disk STEP: wait while C: has under 12 GB free
  local said=0
  while [ "$(freegb)" -lt 12 ]; do
    [ $said = 0 ] && { $NW "disk: C: free $(freegb) GB < 12 GB: $1 paused before writing"; said=1; }
    sleep 300
  done
  [ $said = 1 ] && $NW "disk: C: free $(freegb) GB: $1 resumed"
}
commit() { cd $DEV && git add -- "$1" && { git diff --cached --quiet -- "$1" || $G commit -q -m "$2" -- "$1"; }; cd $V; }
side() {   # side UNIT ARGS...: one side-slice unit (CPU 5, idle, 2G)
  systemctl --user reset-failed $1 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$1 --slice=app-side.slice -p MemoryMax=2G -p AllowedCPUs=5 \
    -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p MemorySwapMax=0 -p WorkingDirectory=$V \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$PATH -p StandardOutput=append:$LOG -p StandardError=append:$LOG "${@:2}"
}
continue_loops() {
  [ -s $OV/after_tag.paused ] || return 0
  while read -r pid name; do kill -CONT $pid 2>/dev/null && say "loop $name (pid $pid) continued"; done < $OV/after_tag.paused
  : > $OV/after_tag.paused
}
say "waiting for Track F to end (overnight/trackf.done)"
until [ -e $OV/trackf.done ]; do sleep 60; done

# ---------------------------------------------------------------------------------------------- 2 make-up block
if ! done_ makeup; then
  say "make-up: import check"
  mk=""
  for p in pygments sqlglot; do
    grep -qx $p $OV/makeup_projects 2>/dev/null || continue
    hits=$(cd $V && PROVISO_WORK=$W $PYV - $p <<'PYX'
import subprocess, sys, os, trackf
p = sys.argv[1]
clone = os.path.join(trackf.W, p, "src")
hits = set()
for b, q, i, sc, r, st in trackf.items():
    if q != p:
        continue
    for c in (r["parent"], i):
        o = subprocess.run(["git", "-C", clone, "grep", "-nIE", r"^\s*(import|from)\s+(httpx|httpcore)\b", c, "--"],
                           capture_output=True, text=True)
        if o.returncode not in (0, 1):
            hits.add(f"git grep failed at {c[:12]}: {o.stderr.strip()[:120]}")
        hits |= {l.split(":", 1)[1].split(":", 1)[0] for l in o.stdout.splitlines()}
print("; ".join(sorted(hits))[:600])
PYX
)
    if [ -n "$hits" ]; then
      $NW "make-up $p: STOPPED: its package or tests import httpcore/httpx at a pair commit ($hits); for the user"
    else
      mk="$mk $p"; say "make-up $p: no import of httpcore or httpx in the package or tests at any pair commit"
    fi
  done
  for p in $(cat $OV/makeup_projects 2>/dev/null); do
    case $p in pygments|sqlglot) ;; *) $NW "make-up $p: its testmon failed the pre-check in its own environment, not the shared venv; a copy of that environment is not made tonight (environment work waits for the user)";; esac
  done
  if [ -n "$mk" ]; then
    disk "make-up environment copy"
    if [ ! -x $COPY ]; then
      say "make-up: environment copy (regen_run.py prepare-env b1)"
      side nq-prepenv $SQ regen_run.py prepare-env b1
    fi
    if [ -x $COPY ] && ! $COPY -c "import httpx" 2>/dev/null && ! $COPY -c "import httpcore" 2>/dev/null; then
      $NW "make-up: environment copy $W/regen-envs/venv-nohttpx ready (httpx and httpcore not importable; the live venv only read)"
      exec 8>>$OV/main_rerun.lock
      for try in 1 2 3; do
        left=$(cd $V && PROVISO_WORK=$W $PYV - $mk <<'PYX'
import sys, trackf
ps = sys.argv[1:]
disc = {b["block"] for b in trackf.lines("blocks.jsonl") if b.get("end") and b.get("discarded")}
ok = {r["key"] for r in trackf.lines("rows_makeup.jsonl") if r.get("block") not in disc
      and (r["settings"].get("testmon") or {}).get("rc") == 0}
print(sum(1 for b, p, i, sc, *_ in trackf.items() if p in ps and f"{b}/{p}/{i}/{sc}" not in ok))
PYX
)
        [ "$left" = 0 ] && break
        flock 8
        u=trackf-makeup-$(date -u +%Y%m%dT%H%M%S)
        say "make-up block (try $try; $left items left): $u"
        systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 \
          -p WorkingDirectory=$V -E HOME=$HOME -E PATH=$PATH -E PROVISO_WORK=$W \
          $PYV $V/trackf.py makeup $COPY $mk >> $B/trackf.log 2>&1
        rc=$?; flock -u 8
        say "make-up block exit $rc"
      done
      [ "$left" = 0 ] && $NW "make-up block done for$mk (testmon timed in the environment copy venv-nohttpx)" \
                      || $NW "make-up block: $left items not timed after 3 tries; recorded as not timed, queue goes on"
      commit research/v2/results/trackf/rows_makeup.jsonl "trackf/rows_makeup.jsonl: testmon make-up block,$mk, environment copy without httpcore/httpx"
      commit research/v2/results/trackf/blocks.jsonl "trackf/blocks.jsonl: blocks to the make-up block"
    else
      $NW "make-up: the environment copy could not be made or still imports httpx/httpcore; make-up skipped, recorded for the user"
    fi
  fi
  mark makeup
fi

# ---------------------------------------------------------------------------------------------- 3 paper checks
if ! done_ paper; then
  continue_loops
  $NW "Track F and its make-up block over: the paused side loops continued (standing rule of 2026-12-19)"
  disk "paper checks"
  say "paper checks: run"
  side nq-paper $PS paper_checks.py run; rc=$?
  side nq-paperw $PS paper_checks.py write
  for f in paper_checks.json STATS.md stats.json classic.md classic.json; do
    commit research/v2/results/paper_checks/$f "paper_checks/$f: paper checks from stored data (paper_checks.py run)"
  done
  commit research/v2/results/PAPER_CHECKS.md "PAPER_CHECKS.md: paper checks 1-7 (numbers; prose of items 1 and 2 added by hand)"
  $NW "paper checks run (exit $rc) and written; the prose of items 1 and 2 is added by hand"
  mark paper
fi

# ---------------------------------------------------------------------------------------------- 4 benchmark jobs
if ! done_ window; then
  rm -f $OV/main.window
  $NW "main.window removed: the B3 testmon reruns and NameRTS's isolation queue start on their own gates"
  mark window
fi

# ---------------------------------------------------------------------------------------------- 5 shared trace
if ! done_ trace; then
  said=0
  until (cd $DEV && git ls-files --error-unmatch research/v2/lanes/trace10_run.sh >/dev/null 2>&1); do
    [ $said = 0 ] && { say "trace: waiting for lanes/trace10_run.sh to be committed"; said=1; }; sleep 600
  done
  for mode in side main sim; do
    done_ trace.$mode && continue
    if [ $mode = main ]; then
      say "trace main: waiting for nriso_full.done and the end of b3tm_after.sh"
      until [ -e $OV/nriso_full.done ] && ! pgrep -f 'bin/b3tm_after.sh' > /dev/null; do sleep 300; done
    fi
    disk "trace $mode"
    say "trace $mode"
    bash $V/lanes/trace10_run.sh $mode; rc=$?
    $NW "trace step $mode exit $rc"
    mark trace.$mode
  done
  mark trace
fi

# ---------------------------------------------------------------------------------------------- 6 the rest
if ! done_ rest; then
  touch $OV/after_tag.done
  $NW "after_tag.done made: section 8 (part8_run.sh) and the rest of the earlier queue go on their own gates"
  mark rest
fi
say "night queue done"
