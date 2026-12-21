#!/bin/bash
# cloud/da_envcopy_launch.sh (cloud, 2026-12-21 ~03:58Z): the SWE audit units that share a repository's environments
# with another audit unit run in the copy root (cloud/envcopy.sh: /home/thnam/proviso-work/v2-swecopy2), but only after
# cloud/envcopy_check.py found the same test ids in both roots (results/cloud/envcopy_check.json "equal"). Units:
# B3 pytest, seaborn, xarray, sympy and B1b sphinx (B3 sphinx started in the first root before the copies existed). A
# unit's waiting chain in the first root, if any, is stopped first (it has started nothing). Check not equal: nothing
# is launched in the copy; the units are launched in the first root and wait for its lock (logged).
H=/home/thnam; V=$H/proviso-dev/research/v2; R=$H/proviso-work/v2-swecopy2; L=$H/cloud-logs/da_envcopy.log
log() { echo "$(date -u +%FT%TZ) da_envcopy: $*" >> $L; }
UNITS="b3:pytest-dev__pytest b3:mwaskom__seaborn b3:pydata__xarray b3:sympy__sympy b1b:sphinx-doc__sphinx"
while tmux has-session -t =envcopy 2>/dev/null; do sleep 30; done
eq=$(python3 -c "import json; print(json.load(open('$V/results/cloud/envcopy_check.json'))['equal'])" 2>/dev/null)
log "environment copy check: equal=$eq"
for u in $UNITS; do b=${u%%:*}; p=${u#*:}; key=da-$b-$p-c0
  systemctl --user is-active -q cj-$key && { log "$key already running: left as it is"; continue; }
  for q in $(pgrep -f "cloud/cjob.sh $key "); do kill $q; done
  for q in $(pgrep -f "cloud/slot.sh [0-9]+ [0-9]+ audit $key\$"); do kill $q; done
  tmux kill-session -t =da2-$b-$p-c0 2>/dev/null
  if [ "$eq" = True ]; then
    tmux new-session -d -s da3-$b-$p "DA_WORK=$R bash $V/cloud/da_cloud.sh $b $p"; log "$key launched in the copy root"
  else
    tmux new-session -d -s da3-$b-$p "bash $V/cloud/da_cloud.sh $b $p"; log "$key launched in the first root (check not equal)"
  fi
  sleep 2
done
