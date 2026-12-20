#!/bin/bash
# cloud_handover.sh (PC, user 2026-12-20): hand each project to the cloud machine as soon as it can go, never skipping a
# check. In order (the four large NameRTS projects, then projects with trace rows still to do, then the rest), per
# project: copy its work folder (and, once at the start, the shared code and environments) at normal priority, pausing
# while a Track F timing block runs; verify the copy by checksum (rsync -c, dry run: no file differs; else copy and
# verify again); start its equivalence check on the cloud (cloud/equiv_one.sh). A background watcher reads each result:
#   passed  -> overnight/cloud_moved/<name> is written (the PC's NameRTS and trace runs skip the project from their
#              next unit), the PC unit in progress for it is waited for, then its cloud work starts (NameRTS isolation
#              on the cloud for the projects whose isolation is not finished; the rest queued for the cloud queue);
#   differed -> reported; nothing moves; the project stays on the PC until the user answers.
# Each check result and each finished cloud job is copied back, verified by sha256, committed (one file each) and
# pushed. Reports: ~/proviso-logs/cloud_handover.log.   Never deletes on either side.
H=$HOME; W=$H/proviso-work/v2; DEV=$H/proviso-dev; V=$DEV/research/v2; OV=$W/overnight
L=$H/proviso-logs/cloud_handover.log; ST=$W/cloud-handover; mkdir -p $ST $OV/cloud_moved
cd $H   # rsync paths and anchored excludes are relative to the home folder (the same on both machines)
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
CV=/home/thnam/proviso-dev/research/v2
log() { echo "$(date -u +%FT%TZ) cloud_handover: $*" >> $L; }
busy() { systemctl --user list-units --type=service --state=active --no-legend 'trackf-*' | grep -q .; }
EXC=(--exclude 'nr-logs/' --exclude 'nr-cache/' --exclude 'nr-cache-*/' --exclude 'ek-cache/' --exclude '*.log'
     --exclude '*.log.gz' --exclude '__pycache__/' --exclude '.pytest_cache/' --exclude 'b1-killed-*/'
     --exclude 'b1-stopped-*/' --exclude 'toolcost/' --exclude 'rescore/' --exclude '/proviso-dev/.git/config'
     --exclude '/proviso-dev/research/v2/results/cloud/' --exclude '/proviso-dev/research/v2/results/cloud_equiv/'
     --exclude '/proviso-dev/research/v2/results/impacted/' --exclude '/proviso-work/v2/overnight/')
# (user, 2026-12-20) compressed in transit with zstd: measured on 2 dask pair folders (423 MiB) at 10:58Z, beside the
# sympy copy: none 10.0 MiB/s, zlib 53.3, zstd 59.9, lz4 29.9. Already compressed files are sent as they are.
ZC="-z --zc=zstd --skip-compress=gz/zst/zstd/xz/bz2/zip/whl/jpg/jpeg/png/gif/7z/lz4/tgz/npz/parquet/pkl.gz"
xfer() {   # xfer copy|check PATH [extra rsync args]: copy, or checksum dry run (0: nothing differs)
  local mode=$1 p=$2 r rc stopped n; shift 2
  while true; do
    while busy; do sleep 30; done
    if [ $mode = copy ]; then rsync -a --partial --relative $ZC "${EXC[@]}" "$@" "$p" cloud: &
    else rsync -a --relative -n -c --itemize-changes "${EXC[@]}" "$@" "$p" cloud: > $ST/check.out & fi
    r=$!; stopped=0
    while kill -0 $r 2>/dev/null; do
      if busy; then kill $r; stopped=1; log "$p: $mode stopped for a timing block (resumes after it)"; fi
      sleep 5
    done
    wait $r; rc=$?
    [ $stopped = 1 ] && continue
    if [ $rc != 0 ]; then log "$p: $mode: rsync exit $rc; again in 60 s"; sleep 60; continue; fi
    [ $mode = copy ] && return 0
    n=$(grep -cE '^(>|<|c|\*deleting)' $ST/check.out); return $(( n > 0 ))
  done
}
place() {   # place PATH [args]: copy until the checksum check finds no file that differs
  local p=$1 i; shift
  for i in 1 2 3 4 5; do
    xfer copy "$p" "$@"
    if xfer check "$p" "$@"; then return 0; fi
    log "$p: checksum check: $(grep -cE '^(>|<|c|\*deleting)' $ST/check.out) files differ after copy $i (written meanwhile on the PC?); copying again"
  done
  log "$p: checksums still differ after 5 copies: $(grep -E '^(>|<|c)' $ST/check.out | head -5 | tr '\n' ' ')"
  return 1
}
paths() {   # paths SPEC: the project's folders (relative to $HOME) and extra rsync args, one per line "PATH|ARGS"
  local b=${1%%:*} p=${1##*:}
  case $b in
    b1|heldout) echo "proviso-work/v2/$p|--exclude=/proviso-work/v2/$p/trees/"
                [ $b = heldout ] && echo "proviso-work/v2/heldout/$p|" ;;
    b1b) echo "proviso-work/v2/b1b-$p|"; [ -d $W/b3-$p ] && echo "proviso-work/v2/b3-$p|" ;;
  esac
}
units_of() {   # the PC's active units for a project (NameRTS, trace, held-out lanes, B3 testmon reruns; never timing)
  local b=${1%%:*} p=${1##*:} s
  s=$p; [ $b = b1b ] && s="${p%%__*}|${p#*__}|$p"
  systemctl --user list-units --type=service --state=active,activating --no-legend | awk '{print $1}' \
    | grep -vE '^trackf' | grep -E "^(nrisof|nrisofb|nrisof3|tr10|hb1|heldout|b3tm|nriso)" | grep -E -- "-($s)(\.|-)" || true
}
nriso_work() {   # the NameRTS isolation jobs still to run, per spec (namerts_isolation_full.json's queue + the large)
  case $1 in
    b1:sympy|b1:dask|b1:xarray|b1:sqlalchemy|b1:sphinx|b1:sqlglot) echo "b1 ${1##*:}" ;;
    b1b:sympy__sympy|b1b:pydata__xarray|b1b:mwaskom__seaborn|b1b:sphinx-doc__sphinx|b1b:pallets__flask)
      echo "b1b ${1##*:}"; echo "b3 ${1##*:}" ;;
  esac
}
pushfile() {   # pushfile REL_PATH(research/v2/...) MESSAGE: copy back from the cloud, verify sha256, commit, push
  local f=$1 a b
  mkdir -p $(dirname $DEV/$f)
  rsync -a cloud:proviso-dev/$f $DEV/$f || { log "copy back failed: $f"; return 1; }
  a=$(sha256sum $DEV/$f | cut -d' ' -f1); b=$(ssh -o BatchMode=yes cloud "sha256sum /home/thnam/proviso-dev/$f" | cut -d' ' -f1)
  [ "$a" = "$b" ] || { log "CHECKSUM DIFFERS after copy back: $f"; return 1; }
  (cd $DEV && git add -- $f && { git diff --cached --quiet -- $f || $G commit -q -m "$2" -- $f; } &&
   GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap')
  return 0
}

watcher() {
  while true; do
    for s in $(ls $ST/*.started 2>/dev/null); do
      spec=$(basename $s .started); b=${spec%%-*}; p=${spec#*-}; [ -e $ST/$spec.verdict ] && continue
      ex=$(ssh -o BatchMode=yes cloud "cat /home/thnam/cloud-logs/equiv-$b-$p.exit 2>/dev/null")
      [ -z "$ex" ] && continue
      if [ "$ex" = netns ]; then echo fault > $ST/$spec.verdict
        log "REPORT $b $p: STOPPED: an offline namespace reached the network on the cloud; no check ran, nothing moves"; continue; fi
      f=research/v2/results/cloud_equiv/$b-$p.json
      if [ "$ex" != 0 ] || ! pushfile $f "cloud_equiv/$b-$p.json: equivalence check of the cloud environment ($b $p)"; then
        echo fault > $ST/$spec.verdict
        log "REPORT $b $p: CHECK FAULT (exit $ex): $(ssh -o BatchMode=yes cloud "tail -3 /home/thnam/cloud-logs/equiv-$b-$p.log" | tr '\n' ' ' | cut -c1-300); nothing moves"
        continue
      fi
      summ=$(python3 -c "import json;r=json.load(open('$DEV/$f'));print(('PASSED' if r['equal'] else 'DIFFERED'), '; '.join(f\"{x['id'][:24]}: tests PC {x['tests_pc']} / cloud {x['tests_cloud']}, only PC {x['only_pc_n']}, only cloud {x['only_cloud_n']}, pass/fail differs {x['pass_fail_differs_n']}\" for x in r['pairs']))")
      if [ "${summ%% *}" != PASSED ]; then echo differed > $ST/$spec.verdict
        log "REPORT $b $p: DIFFERED: $summ. Nothing moves; the PC keeps the project until the user answers"; continue; fi
      echo passed > $ST/$spec.verdict
      name=$p; touch $OV/cloud_moved/$name
      log "$b $p: check passed; overnight/cloud_moved/$name written: the PC starts no new unit for it"
      ( u=$(units_of $b:$p); [ -n "$u" ] && log "$b $p: waiting for the PC unit in progress: $u"
        while [ -n "$(units_of $b:$p)" ]; do sleep 60; done
        moved="the PC's remaining NameRTS isolation and trace units for it (they now skip it)"
        started=""
        while read -r nb nn; do
          [ -z "$nb" ] && continue
          # the PC's finished records go with it, so the cloud run does not redo them
          ssh -o BatchMode=yes cloud "mkdir -p $CV/results/cloud/nriso"
          [ -e $V/results/namerts_isolation_full.json ] && ssh -o BatchMode=yes cloud "test -e $CV/results/cloud/nriso/$nb-$nn.json" || \
            rsync -a $V/results/namerts_isolation_full.json cloud:$CV/results/cloud/nriso/$nb-$nn.json
          rsync -a --relative "${EXC[@]}" $(cd $H && echo proviso-dev/research/v2/*.py proviso-dev/research/v2/cloud proviso-dev/research/v2/dc_engine) cloud: 2>/dev/null
          ssh -o BatchMode=yes cloud "tmux new-session -d -s nriso-$nb-$nn 'bash $CV/cloud/nriso_cloud.sh $nb $nn'"
          echo "nriso-$nb-$nn" >> $ST/jobs; started="$started NameRTS isolation $nb $nn;"
        done <<< "$(nriso_work $b:$p)"
        ssh -o BatchMode=yes cloud "mkdir -p /home/thnam/cloud-queue/ready && touch /home/thnam/cloud-queue/ready/$b-$p"
        log "REPORT $b $p: PASSED: $summ. Moved: $moved. Started on the cloud:${started:- nothing yet (no NameRTS isolation left)}; the rest of its work (trace rows, later queue items) waits in the cloud queue"
      ) &
    done
    for k in $(cat $ST/jobs 2>/dev/null); do
      [ -e $ST/$k.pushed ] && continue
      ssh -o BatchMode=yes cloud "test -e $CV/results/cloud/jobs/$k.json" || continue
      nb=$(echo $k | cut -d- -f2); nn=$(echo $k | cut -d- -f3-)
      pushfile research/v2/results/cloud/jobs/$k.json "cloud/jobs/$k.json: cloud job record ($k)" &&
      pushfile research/v2/results/cloud/nriso/$nb-$nn.json "cloud/nriso/$nb-$nn.json: NameRTS isolated on the cloud ($nb $nn)" &&
      touch $ST/$k.pushed &&
      log "REPORT job $k: $(python3 -c "
import json
j=json.load(open('$V/results/cloud/jobs/$k.json')); r=json.load(open('$V/results/cloud/nriso/$nb-$nn.json'))
c=[v for v in r['pairs'].values() if v.get('machine')=='cloud']
print(f\"exit {j['exit']}, {len(c)} records on the cloud ({sum(1 for v in c if 'error' in v)} with an error), peak {j['peak_gib']} GiB, {j['hours']} h\")")"
    done
    sleep 60
  done
}

SPECS="b1:sympy b1:dask b1:xarray b1:sqlalchemy b1b:sympy__sympy b1b:pydata__xarray
b1:sqlglot b1b:mwaskom__seaborn b1b:pallets__flask b1b:pylint-dev__pylint b1b:pytest-dev__pytest b1b:sphinx-doc__sphinx
b1:datasette b1:loguru b1:pvlib b1:pygments b1:pylint b1:seaborn b1:sphinx
heldout:packaging heldout:urllib3 heldout:s3transfer heldout:fsspec heldout:networkx heldout:boto3"

log "start (user, 2026-12-20): per-project copy, checksum, check, handover"
# a transfer left by an earlier run of this script (restarted between folders) finishes first; it is not restarted
while pgrep -f "^rsync -a --partial --relative" >/dev/null; do sleep 30; done
watcher &
if [ ! -e $ST/common.ok ]; then
  for c in proviso-dev proviso-work/venv proviso-work/venv-v26 proviso-work/venv-stats proviso-work/v2/NameRTS \
           proviso-work/v2/TDAD proviso-work/v2/nr-deps-3.12 proviso-work/v2/nr-deps-3.13 proviso-work/v2/nrbench \
           proviso-work/v2/nrbench-venvs proviso-work/v2/swe devmap-v26 devmap-v26d devmap-v251-6de5486 \
           proviso-work/v2/heldout/netns-hosts; do
    place $c || { log "STOPPED: shared folder $c does not verify; no check starts"; wait; exit 1; }
    log "shared $c: copied, checksums equal"
  done
  ssh -o BatchMode=yes cloud "cd /home/thnam/proviso-dev && git config --unset credential.helper; git remote remove origin 2>/dev/null; true"
  touch $ST/common.ok
fi
for spec in $SPECS; do
  b=${spec%%:*}; p=${spec##*:}
  [ -e $ST/$b-$p.started ] && continue
  ok=1
  while IFS='|' read -r path args; do
    [ -z "$path" ] && continue
    if place $path $args; then log "$b $p: $path copied, checksums equal"; else ok=0; fi
  done <<< "$(paths $spec)"
  [ $ok = 1 ] || { log "REPORT $b $p: copy does not verify; check not started (retried at the end)"; continue; }
  rsync -a --relative "${EXC[@]}" proviso-dev/research/v2/cloud cloud: 2>/dev/null
  ssh -o BatchMode=yes cloud "tmux new-session -d -s eq-$b-$p 'bash $CV/cloud/equiv_one.sh $b $p'"
  touch $ST/$b-$p.started; log "$b $p: equivalence check started on the cloud"
done
log "every project copied; checks started; the watcher continues"
wait
