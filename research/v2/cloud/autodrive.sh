#!/bin/bash
# cloud/autodrive.sh (cloud, user 2026-12-21: "the logic that acts on a verdict and starts the next job must run on the
# cloud, so a PC outage does not idle it"). Tmux autodrive. Every 60 s, for each finished equivalence check
# (~/cloud-logs/equiv-SPEC.exit) without a verdict in ~/cloud-queue/verdict:
#   - verdict: netns (an offline namespace reached the network), fault (exit not 0 or no result), differed, passed
#     (results/cloud_equiv/SPEC.json "equal");
#   - passed: unless the PC holds the project (~/cloud-queue/pc-hold/SPEC, kept by the PC while a PC unit of it runs;
#     then it waits), its NameRTS isolation jobs start (cloud/nriso_cloud.sh, the PC's finished records first, from
#     ~/cloud-queue/pc_nriso_full.json) and it is marked ready for cloud/queue.sh (trace; a trace the PC owns is skipped).
# The PC only copies back, verifies, commits and pushes (lanes/cloud_handover.sh reads the verdicts written here).
H=/home/thnam; V=$H/proviso-dev/research/v2; Q=$H/cloud-queue; L=$H/cloud-logs; LOG=$L/autodrive.log
mkdir -p $Q/verdict $Q/pc-hold $Q/pc-owns $Q/ready $Q/nriso-started $V/results/cloud/nriso
log() { echo "$(date -u +%FT%TZ) autodrive: $*" >> $LOG; }
nriso_work() {   # as lanes/cloud_handover.sh: the NameRTS isolation still to run per spec
  case $1 in
    b1-sympy|b1-dask|b1-xarray|b1-sqlalchemy|b1-sphinx|b1-sqlglot) echo "b1 ${1#b1-}" ;;
    b1b-sympy__sympy|b1b-pydata__xarray|b1b-mwaskom__seaborn|b1b-sphinx-doc__sphinx|b1b-pallets__flask)
      echo "b1b ${1#b1b-}"; echo "b3 ${1#b1b-}" ;;
  esac
}
exec 9>/tmp/autodrive.lock; flock -n 9 || exit 0
log "start"
while true; do
  for e in $(ls $L/equiv-*.exit 2>/dev/null); do
    spec=$(basename $e .exit); spec=${spec#equiv-}
    case $spec in *.*) continue ;; esac        # kept-aside runs (name.run1, name.unbound-1)
    [ -e $Q/verdict/$spec ] && continue
    ex=$(cat $e); f=$V/results/cloud_equiv/$spec.json
    if [ "$ex" = netns ]; then v=netns
    elif [ "$ex" != 0 ] || [ ! -s $f ]; then v=fault
    elif python3 -c "import json,sys; sys.exit(0 if json.load(open('$f'))['equal'] else 1)"; then v=passed
    else v=differed; fi
    echo $v > $Q/verdict/$spec; log "$spec: $v"
  done
  for vf in $(grep -l '^passed$' $Q/verdict/* 2>/dev/null); do
    spec=$(basename $vf)
    [ -e $Q/nriso-started/$spec ] && continue
    if [ -e $Q/pc-hold/$spec ]; then
      [ -e $Q/pc-hold/$spec.said ] || { log "$spec: passed; waiting for the PC unit in progress (pc-hold)"; touch $Q/pc-hold/$spec.said; }
      continue
    fi
    while read -r nb nn; do
      [ -z "$nb" ] && continue
      tmux has-session -t "=nriso-$nb-$nn" 2>/dev/null && continue
      [ -e $V/results/cloud/nriso/$nb-$nn.json ] || cp $Q/pc_nriso_full.json $V/results/cloud/nriso/$nb-$nn.json
      tmux new-session -d -s nriso-$nb-$nn "bash $V/cloud/nriso_cloud.sh $nb $nn"
      echo "nriso-$nb-$nn" >> $Q/jobs; log "$spec: NameRTS isolation $nb $nn started"
    done <<< "$(nriso_work $spec)"
    touch $Q/nriso-started/$spec
    [ -e $Q/ready/$spec ] || { touch $Q/ready/$spec; log "$spec: ready for the queue (trace)"; }
  done
  # (user, 2026-12-21) trace before the check passes: ~/cloud-queue/trace-early/SPEC ("cond=any" or "cond=ids": the
  # check's test ids equal on both machines). The PC's rows of the project must be here (results/trace10/rows-b1.jsonl,
  # synced by the PC). 3 rows the PC traced are traced here and compared (cloud/trace_identity.sh); identical: the
  # PC's ownership marker is removed and the project is marked ready (the queue traces the rest); differs: stopped.
  for tf in $(ls $Q/trace-early 2>/dev/null); do
    spec=$tf; [ -e $Q/trace-early.done/$spec ] && continue
    cond=$(sed -n 's/^cond=//p' $Q/trace-early/$spec)
    if [ "$cond" = ids ]; then
      f=$V/results/cloud_equiv/$spec.json; [ -s $f ] || continue
      python3 -c "import json,sys; r=json.load(open('$f')); sys.exit(0 if all(x['only_pc_n']==0 and x['only_cloud_n']==0 for x in r['pairs']) else 1)" || {
        [ -e $Q/verdict/$spec ] && { mkdir -p $Q/trace-early.done; echo "ids differ" > $Q/trace-early.done/$spec; log "$spec: early trace STOPPED: the check's ids still differ"; }
        continue; }
    fi
    mkdir -p $Q/trace-early.done; echo running > $Q/trace-early.done/$spec
    p=${spec#b1-}; log "$spec: early trace: identity check of 3 rows the PC traced"
    ( bash $V/cloud/trace_identity.sh $p > $L/identity-$p.log 2>&1
      if python3 -c "import json,sys; sys.exit(0 if json.load(open('$V/results/cloud/trace10/identity-$p.json'))['identical'] else 1)"; then
        rm -f $Q/pc-owns/$spec.trace; touch $Q/ready/$spec; echo identical > $Q/trace-early.done/$spec
        log "$spec: identity identical: its trace is handed to the cloud (ready)"
      else echo differs > $Q/trace-early.done/$spec; log "$spec: identity DIFFERS: early trace STOPPED (reported)"; fi ) &
  done
  sleep 60
done
