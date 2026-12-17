#!/bin/bash
# nriso_dask_freeze_rerun.sh (user, 2026-12-17): dask's registry-keyword NameRTS rerun (nriso_main.sh step 3), pair
# 267272a71604 (rank 37), timed out (NameRTS init, 1440 s) because the disk guard froze unit nrisok-dask from
# 2026-12-16T20:35:27Z to 2026-12-17T02:24:48Z. A time-limit failure overlapping the freeze is run again (user).
# After nriso_main.sh has committed dask's file (overnight/nriso_dask.done) and nrisok-dask has ended:
#   1. the error record is kept in results/b1/dask/namerts_kwregister.freeze-timeout.json (committed on its own);
#   2. the same command runs again in the same kind of unit (main slice, 16 GB, nice 10, OOMScoreAdjust 950, the
#      "ran beside" note) behind the same gate (no main-slice window, MemAvailable >= 18 GB, main_rerun.lock). It redoes
#      only pairs with an error; any error pair other than 267272a71604 is added to --skip and reported (not this rule);
#   3. namerts_kwregister.json is committed and nightwatch.alerts gets a line.
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; V=$DEV/research/v2; RES=$V/results; B=$HOME/proviso-logs
OV=$W/overnight; LOG=$B/nriso_main.log; A=$B/nightwatch.alerts
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
F=$RES/b1/dask/namerts_kwregister.json; KEEP=$RES/b1/dask/namerts_kwregister.freeze-timeout.json; PAIR=267272a71604
log() { echo "$(date -u +%FT%TZ) nriso_dask_freeze_rerun: $*" | tee -a $B/resume.log >> $LOG; }
commit() { cd $DEV && git add -- "$1" && { git diff --cached --quiet -- "$1" || $G commit -q -m "$2" -- "$1"; }
           GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'; cd $V; }
NOTE="ran beside: NameRTS's isolation run shared the machine with the held-out and B3 lanes (user, 2026-12-07); its set-up times are not comparable with a run alone; what ran beside it: overnight/main_overlap.json and the run's log line"
log "waiting for nriso_main.sh's dask step (overnight/nriso_dask.done) and nrisok-dask to end"
until [ -f $OV/nriso_dask.done ] && ! systemctl --user is-active -q nrisok-dask; do sleep 300; done
cd $V
others=$(python3 - "$F" "$KEEP" "$PAIR" <<'P'
import json, sys
f, keep, pair = sys.argv[1:4]
d = json.load(open(f))
err = {c: r for c, r in d["pairs"].items() if "error" in r}
mine = {c: r for c, r in err.items() if c.startswith(pair)}
if mine:
    json.dump({"why": "timed out while the disk guard froze unit nrisok-dask (2026-12-16T20:35:27Z to 2026-12-17T02:24:48Z); "
                      "run again by nriso_dask_freeze_rerun.sh (user, 2026-12-17)", "pairs": mine}, open(keep, "w"), indent=1)
print(",".join(c[:12] for c in err if not c.startswith(pair)))
P
)
[ -f $KEEP ] || { log "no error record for $PAIR in $F: nothing to rerun"; echo "$(date -u +%FT%TZ) NRISO DASK FREEZE RERUN: no error record for $PAIR; nothing run" >> $A; exit 0; }
commit research/v2/results/b1/dask/namerts_kwregister.freeze-timeout.json "dask namerts_kwregister.freeze-timeout.json: pair $PAIR's timeout during the disk freeze, kept before its rerun"
[ -n "$others" ] && { log "other error pairs, skipped here: $others"; echo "$(date -u +%FT%TZ) NRISO DASK FREEZE RERUN: other error pairs not covered by the freeze rule, skipped: $others" >> $A; }
exec 8>>$OV/main_rerun.lock
while true; do   # nriso_main.sh's gate
  av=$(awk '/^MemAvailable:/{print int($2/1024)}' /proc/meminfo)
  if [ ! -f $OV/main.window ] && [ $av -ge 18432 ]; then flock 8; [ -f $OV/main.window ] && { flock -u 8; continue; }; break; fi
  sleep 120
done
log "nrisok-dask-freeze starts (MemAvailable $av MB; beside: $(systemctl --user list-units --type=service --state=active --no-legend | awk '{print $1}' | grep -vE 'keepalive|resume|dbus' | paste -sd' '))"
systemctl --user reset-failed nrisok-dask-freeze 2>/dev/null
systemd-run --user --wait --collect --quiet --unit=nrisok-dask-freeze --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 \
  -p CPUQuota=1200% -p Nice=10 -p OOMScoreAdjust=950 -p OOMPolicy=continue -p LimitNOFILE=65536 \
  -p StandardOutput=append:$LOG -p StandardError=append:$LOG -p WorkingDirectory=$V \
  -E PROVISO_WORK=$W -E RESCORE_RESULTS=$RES -E HOME=$HOME -E PATH=$PATH -E PROVISO_TAG=proviso-v2.5.1 -E "NRISO_TIMING_NOTE=$NOTE" \
  /usr/bin/env NAMERTS_DEPS=$W/nr-deps-3.13 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $W/nrbench-venvs/dask/bin/python \
  -u namerts_setting_rerun.py run dask kwregister NAMERTS_REGISTRY_KEYWORDS=register --check 1 \
  --skip c68e71d204b3,bd14af0a9757,46751674abfc${others:+,$others}
rc=$?; flock -u 8; log "nrisok-dask-freeze exit $rc"
ok=$(python3 -c "import json; r=[v for c,v in json.load(open('$F'))['pairs'].items() if c.startswith('$PAIR')]; print('error' if not r or 'error' in r[0] else 'ok')")
commit research/v2/results/b1/dask/namerts_kwregister.json "dask namerts_kwregister.json: pair $PAIR run again after its disk-freeze timeout ($ok)"
echo "$(date -u +%FT%TZ) NRISO DASK FREEZE RERUN: pair $PAIR run again: $ok (exit $rc); the timed-out record is in namerts_kwregister.freeze-timeout.json" >> $A
