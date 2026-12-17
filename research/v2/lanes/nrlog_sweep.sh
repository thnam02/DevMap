#!/bin/bash
# nrlog_sweep.sh (user, 2026-12-12): compresses finished NameRTS/EkstaP logs (nrlog_compress.py; reader helper nrlog.py).
# First pass: B1 (complete projects not queued again), held-out, B3 non-sympy, then B3 sympy's finished instances.
# Then every 30 minutes: B3 sympy instances whose every case has finished since (never an instance in progress).
# (user, 2026-12-17, after C: filled on 12-16) Every pass also takes b1b-sympy: the finished instances of B1b sympy's
# v2.5.1 run (never the instance in progress); nrlog_compress.py says how a log is assigned to its instance.
# Each pass is a unit on the side slice at idle CPU and IO priority (CPU 5, SCHED_IDLE, idle IO, MemoryMax 2G); it does
# not wait at side.hold, since its purpose is disk space. results/nrlog_manifest.jsonl is committed after a pass that
# changed it. Tmux nrsweep.
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; V=$DEV/research/v2; L=$HOME/proviso-logs/resume.log
LOG=$HOME/proviso-logs/nrlog.log; G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
log() { echo "$(date -u +%FT%TZ) nrlog_sweep: $*" >> $L; }
pass() {
  systemctl --user reset-failed nrlog-compress 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=nrlog-compress --slice=app-side.slice -p Nice=19 -p CPUWeight=1 \
    -p IOWeight=1 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p AllowedCPUs=5 -p MemoryMax=2G \
    -p MemorySwapMax=0 -p WorkingDirectory=$V -p StandardOutput=append:$LOG -p StandardError=append:$LOG \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin \
    $HOME/proviso-work/venv/bin/python -u nrlog_compress.py run $1
  log "pass $1 exit $?"
  cd $DEV; f=research/v2/results/nrlog_manifest.jsonl
  if [ -e $f ]; then git add -- $f; git diff --cached --quiet -- $f || \
    $G commit -q -m "nrlog_manifest.jsonl: NameRTS/EkstaP logs compressed, each verified by sha256 and size ($(wc -l < $f) logs)" -- $f
    GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'; fi
}
pass b1,heldout,b3-other,b3-sympy,b1b-sympy
while true; do sleep 1800; pass b3-sympy,b1b-sympy; done
