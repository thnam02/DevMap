#!/bin/bash
# nrdask_kw_apply.sh (user, 2026-12-17, decision 8): NameRTS's own registry keywords ({"register"}) become the B1 dask
# NameRTS rows. After the freeze rerun of pair 267272a71604 (nriso_dask_freeze_rerun.sh, tmux nrdaskfreeze) has ended:
#   1. namerts_setting_rerun.py apply dask kwregister: NameRTS's S and F entries rewritten from
#      results/b1/dask/namerts_kwregister.json (old entry under `as_is`, old rows in results/b1/dask/superseded.jsonl);
#      a pair still with an error there is left as it is and listed;
#   2. each rows file and superseded.jsonl committed on its own;
#   3. nr_dask_kw_beforeafter.py -> results/b1/dask/namerts_kwregister_beforeafter.json, committed; alert.
# File rewrites only (side slice). Never kills anything.
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; V=$DEV/research/v2; L=$HOME/proviso-logs/nrdask_kw_apply.log
A=$HOME/proviso-logs/nightwatch.alerts; G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
log() { echo "$(date -u +%FT%TZ) nrdask_kw_apply: $*" | tee -a $L; }
log "waiting for the dask freeze rerun (nriso_dask_freeze_rerun.sh) to end"
while pgrep -f nriso_dask_freeze_rerun.sh > /dev/null; do sleep 300; done
cd $V || exit 1
S="systemd-run --user --wait --collect --quiet --slice=app-side.slice -p MemoryMax=2G -p MemorySwapMax=0 -p AllowedCPUs=5
   -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p WorkingDirectory=$V -p StandardOutput=append:$L
   -p StandardError=append:$L -E HOME=$HOME -E PROVISO_WORK=$W"
$S --unit=nrkw-apply $HOME/proviso-work/venv/bin/python namerts_setting_rerun.py apply dask kwregister; rc=$?
if [ $rc -ne 0 ]; then log "apply exited $rc"; echo "$(date -u +%FT%TZ) NRDASK KW APPLY: apply exited $rc (log $L)" >> $A; exit 1; fi
for f in $(cd $DEV && git status --porcelain -- research/v2/results/b1/dask/rows.w*.jsonl | awk '{print $2}'); do
  $G -C $DEV commit -q -m "$(basename $f) (dask): NameRTS entries with NameRTS's own registry keywords (user, 2026-12-17); old entries under as_is" -- $f
done
$G -C $DEV add research/v2/results/b1/dask/superseded.jsonl
$G -C $DEV commit -q -m "b1/dask/superseded.jsonl: dask rows before NameRTS's registry keywords were applied" -- research/v2/results/b1/dask/superseded.jsonl
$S --unit=nrkw-ba /usr/bin/python3 nr_dask_kw_beforeafter.py
$G -C $DEV add research/v2/results/b1/dask/namerts_kwregister_beforeafter.json
$G -C $DEV commit -q -m "b1/dask/namerts_kwregister_beforeafter.json: NameRTS before/after the registry keywords, dask and all B1 projects" -- research/v2/results/b1/dask/namerts_kwregister_beforeafter.json
$G -C $DEV push -q 2>>$L
log "done"; echo "$(date -u +%FT%TZ) NRDASK KW APPLY: applied and committed; before/after in results/b1/dask/namerts_kwregister_beforeafter.json" >> $A
