#!/bin/bash
# v26c_after_side.sh (user, 2026-12-16): when Track C's side queue (v26queue2.sh) ends, the preliminary gate table:
# v26_explain.py pick (the records measured so far), v26_explain.py run for the projects measured on the side slice
# (sympy and sqlalchemy are explained on the main slice by v26c_main.sh), then v26_write.py --preliminary. Side slice
# (v26eval.sh: CPU 5, 2G, idle). The result is reported in nightwatch.alerts; committing and sending it is by hand.
L=$HOME/proviso-logs/v26eval.log; A=$HOME/proviso-logs/nightwatch.alerts; B=$HOME/proviso-logs/bin/v26eval.sh
say() { echo "$(date -u +%FT%TZ) V26C after-side: $*" | tee -a $L >> $HOME/proviso-logs/overnight.log; }
say "waiting for the side queue to end"
until grep -q 'v26queue2 side done' $L; do sleep 300; done
run() {   # the same unit settings as v26eval.sh, for another script of the worktree
  local u=v26x-$(echo "$*" | tr ' ' '-' | tr -d '.'); systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app-side.slice -p MemoryMax=2G -p MemorySwapMax=0 \
    -p AllowedCPUs=5 -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p CPUQuota=100% \
    -p StandardOutput=append:$L -p StandardError=append:$L -p WorkingDirectory=$HOME/devmap-v26/research/v2 \
    -E PROVISO_WORK=$HOME/proviso-work/v2 -E HOME=$HOME -E PATH=/usr/local/bin:/usr/bin:/bin \
    $HOME/proviso-work/venv-v26/bin/python "$@"
  local rc=$?; say "$* exit $rc"; return $rc
}
run v26_explain.py pick
for p in pvlib pygments loguru datasette sqlglot pylint seaborn sphinx xarray dask; do run v26_explain.py run $p; done
if run v26_write.py --preliminary; then
  echo "$(date -u +%FT%TZ) V26C: preliminary gate table written (results/V26_GATE_PRELIMINARY.md): commit and send" >> $A
else
  echo "$(date -u +%FT%TZ) V26C: preliminary gate table failed: see v26eval.log" >> $A
fi
say "end"
