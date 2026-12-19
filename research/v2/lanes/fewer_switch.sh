#!/bin/bash
# fewer_switch.sh (user, 2026-12-19): one selection per switch (v26_switch_one.py: off, F1, F3, F5, F6, default) on
# throwaway copies for five rows of results/v26/FEWER_THAN_OFF.md: the two that are not pylint (held-out s3transfer
# e4c1f404a22e F, B1b pydata__xarray-5731 R) and three of the 19 pylint rows Track C did not run, drawn with
#   random.Random(20261217).sample(sorted((bench, id, sc) of those rows), 3)
# = b1b pylint-dev__pylint-5730 R; b3 pylint-dev__pylint-4492::test/20240728_sweagent_gpt4o A;
#   b3 pylint-dev__pylint-4970::verified/20240820_honeycomb A.
# Side slice (CPU 5, 2G, idle), one row at a time, never during a Track F block. Output: $W/tri/fewer-switch/<n>/.
W=$HOME/proviso-work/v2; OUTB=$W/tri/fewer-switch; LOG=$HOME/proviso-logs/v26switch.log
trackf_open() { pgrep -f 'trackf_block.sh' > /dev/null || [ "$(systemctl --user list-units --state=active --no-legend 'trackf-*' | grep -c .)" -gt 0 ]; }
n=0
while read -r bench proj rid sc; do
  n=$((n + 1))
  while trackf_open; do sleep 60; done
  O=$OUTB/$n; rm -rf $O; mkdir -p $O
  echo "$(date -u +%FT%TZ) fewer_switch $n: $bench $proj $rid $sc" >> $LOG
  systemctl --user reset-failed v26sw-fewer 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=v26sw-fewer --slice=app-side.slice -p MemoryMax=2G -p AllowedCPUs=5 \
    -p Nice=19 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p MemorySwapMax=0 -p CPUQuota=100% \
    -p WorkingDirectory=$HOME/devmap-v26/research/v2 -E PROVISO_WORK=$W -E HOME=$HOME \
    -E PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin -p StandardOutput=append:$LOG -p StandardError=append:$LOG \
    $HOME/proviso-work/venv-v26/bin/python v26_switch_one.py $bench $proj "$rid" $O $sc
  echo "$(date -u +%FT%TZ) fewer_switch $n: exit $?" >> $LOG
done <<'ROWS'
heldout s3transfer e4c1f404a22e F
b1b pydata__xarray pydata__xarray-5731 R
b1b pylint-dev__pylint pylint-dev__pylint-5730 R
b3 pylint-dev__pylint pylint-dev__pylint-4492::test/20240728_sweagent_gpt4o A
b3 pylint-dev__pylint pylint-dev__pylint-4970::verified/20240820_honeycomb A
ROWS
echo "$(date -u +%FT%TZ) fewer_switch: done" >> $LOG
