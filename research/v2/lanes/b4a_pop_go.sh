#!/bin/bash
# b4a_pop_go.sh (user, 2026-12-12): the B4a comparison draw and the download of both groups' sessions (RULE.md A6.4,
# seed 20261213), after the compression pass made 20 GB reusable inside WSL (results/nrlog_manifest.jsonl). Each step
# runs as a unit on the side slice: CPU 5, idle CPU and IO scheduling, nice 19, MemoryMax 2G, no swap; it waits while
# overnight/main.window exists and at the side gate (side.hold, the memory guard's side.pause). 1. `b4a_pop.py match`
# (report.json files only; no session is downloaded or read) -> results/b4a/comparison_draw.json, committed alone.
# 2. `b4a_pop.py fetch`: stops if over 20 GB (A6.2) or 10 GB, or after 4 h downloading; pauses while C: has under
# 20 GB free; alerts go to nightwatch.alerts and overnight.log.
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; B=$HOME/proviso-logs; DEV=$HOME/proviso-dev; V=$DEV/research/v2
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"; LOG=$B/b4a_pop.log
say() { echo "$(date -u +%FT%TZ) B4A POP: $*" | tee -a $B/nightwatch.alerts >> $B/overnight.log; }
made=$(python3 -c "import json;print(sum(r['size']-r['gz_size'] for r in map(json.loads,open('$V/results/nrlog_manifest.jsonl'))))")
[ "$made" -ge 20000000000 ] || { say "not started: compression has made $((made/1000000000)) GB reusable, under 20 GB"; exit 1; }
while [ -f $OV/main.window ]; do sleep 60; done
unit() {
  systemd-run --user --wait --collect --quiet --unit=b4apop-$1 --slice=app-side.slice -p Nice=19 -p CPUWeight=1 \
    -p IOWeight=1 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p AllowedCPUs=5 -p MemoryMax=2G \
    -p MemorySwapMax=0 -p WorkingDirectory=$DEV -p StandardOutput=append:$LOG -p StandardError=append:$LOG \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin \
    python3 -u research/v2/b4a_pop.py $1
}
say "draw starts (b4a_pop.py match, seed 20261213; report.json files only)"
unit match; rc=$?
[ $rc = 0 ] || { say "draw ended with exit $rc; nothing downloaded; waiting for the user"; exit 2; }
cd $DEV && $G add -- research/v2/results/b4a/comparison_draw.json && \
  $G commit -q -m "b4a comparison_draw.json: RULE.md A6.4 draw, seed 20261213 (b4a_pop.py match), before any session is read" -- research/v2/results/b4a/comparison_draw.json
GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'
say "draw committed ($(git log --oneline -1 | cut -c1-8)): $(python3 -c "import json;c=json.load(open('$V/results/b4a/comparison_draw.json'))['counts'];print(c['matched'],'of',c['regressing_readable'],'matched;',round(c['comparison_bytes']/1e9,2),'GB')")"
unit fetch; rc=$?
say "download ended with exit $rc (0 done, 2 stopped before downloading, 3 stopped after 4 h); see $LOG"
