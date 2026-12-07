#!/bin/bash
# tdadcap.sh (user, 2026-12-07, lowest priority): TDAD with and without its cap on the rows where it missed
# (research/v2/tdad_uncapped.py run), one target at a time on a free core (8), Nice 19, CPUWeight 1, MemoryMax 4 GB,
# OOMScoreAdjust 900 (first to go); waits while overnight/side.pause or main.window exists. Lines: overnight.log "TDADCAP".
# Each target runs in its own child process and OOMPolicy=continue, so the memory cap kills one target only.
# TDADCAP_SKIP (default sqlalchemy: its TDAD index went over 4 GB at 03:58Z and 03:59Z) is left for later.
LG=$HOME/proviso-logs; DEV=$HOME/proviso-dev
say() { echo "$(date -u +%FT%TZ) $*" >> $LG/overnight.log; }
SKIP=${TDADCAP_SKIP-sqlalchemy}
say "TDADCAP: started (read-only, own clones under tdadcap/, core 8, Nice 19, MemoryMax 4 GB; left for later: ${SKIP:-none})"
systemctl --user reset-failed tdadcap 2>/dev/null
systemd-run --user --wait --collect --quiet --unit=tdadcap --slice=app.slice -p MemoryMax=4G -p MemorySwapMax=0 \
  -p OOMScoreAdjust=900 -p OOMPolicy=continue -p Nice=19 -p CPUWeight=1 -p WorkingDirectory=$DEV/research/v2 \
  -E HOME=$HOME -E TDADCAP_SKIP=$SKIP \
  -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -p StandardOutput=append:$LG/tdadcap.log \
  -p StandardError=append:$LG/tdadcap.log \
  /usr/bin/taskset -c 8 $HOME/proviso-work/venv/bin/python -u tdad_uncapped.py run
say "TDADCAP: finished, exit $? ($(wc -l < $HOME/proviso-work/v2/tdadcap/results.jsonl) targets in results.jsonl)"
