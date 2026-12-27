#!/bin/bash
# nriso_defer.sh (user's standing instruction, 2026-12-11: B3 sympy goes before any timing or cost measurement; the
# measurement is deferred to the second quiet window). NameRTS's isolation measurement (nriso_main.sh) runs one 16 GB
# unit at a time beside B3; nrisom-sympy-2 (17:50-17:58Z) took the memory down to 6,137 MB and the 6 GB guard paused
# B3 worker 2 (17:57:34Z). This holds nriso_main.sh at its own gate without killing anything: it takes
# overnight/main_rerun.lock, which nriso_main.sh's gate needs before each run, as soon as the run in flight ends (the
# unit releases it), and keeps it while overnight/nriso.defer exists. The second window's script opens main.window
# first (nriso_main.sh's gate then waits for the window by itself) and only then removes nriso.defer. Tmux nriso-defer.
OV=$HOME/proviso-work/v2/overnight; L=$HOME/proviso-logs/resume.log; O=$HOME/proviso-logs/overnight.log
log() { echo "$(date -u +%FT%TZ) nriso_defer: $*" >> $L; }
[ -f $OV/nriso.defer ] || { log "overnight/nriso.defer absent: nothing held"; exit 0; }
exec 9>>$OV/main_rerun.lock
log "waiting for main_rerun.lock: the run in flight ends first"
flock 9
log "main_rerun.lock held: NameRTS's isolation measurement waits at its gate (deferred to the second quiet window; B3 sympy first)"
echo "$(date -u +%FT%TZ) NRISO DEFERRED: the rest of NameRTS's isolation measurement waits for the second quiet window (B3 sympy first; user's standing instruction 2026-12-11)" >> $O
while [ -f $OV/nriso.defer ]; do sleep 60; done
log "overnight/nriso.defer removed: main_rerun.lock released"
