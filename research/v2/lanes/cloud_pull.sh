#!/bin/bash
# cloud_pull.sh (PC, user 2026-12-20): results of the cloud's trace jobs back to the PC as each job ends: for every job
# record results/cloud/jobs/trace-*.json on the cloud not yet taken, its rows file (results/cloud/trace10/<job>/
# results/rows-<bench>.jsonl), its job record and, once written, the identity check
# (results/cloud/trace10/identity-sqlglot.json) are copied back, verified by sha256, committed one file each and pushed.
# Pauses while a timing block (trackf-*) runs on the PC. Reports: ~/proviso-logs/cloud_handover.log ("REPORT trace ...").   Never deletes on either side.
H=$HOME; DEV=$H/proviso-dev; V=$DEV/research/v2; ST=$H/proviso-work/v2/cloud-handover; L=$H/proviso-logs/cloud_handover.log
CV=/home/thnam/proviso-dev/research/v2; G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
log() { echo "$(date -u +%FT%TZ) cloud_pull: $*" >> $L; }
pushfile() {
  local f=$1 a b; mkdir -p $(dirname $DEV/$f)
  rsync -a -z cloud:proviso-dev/$f $DEV/$f || { log "copy back failed: $f"; return 1; }
  a=$(sha256sum $DEV/$f | cut -d' ' -f1); b=$(ssh -o BatchMode=yes cloud "sha256sum /home/thnam/proviso-dev/$f" | cut -d' ' -f1)
  [ "$a" = "$b" ] || { log "CHECKSUM DIFFERS after copy back: $f"; return 1; }
  (cd $DEV && git add -- $f && { git diff --cached --quiet -- $f || $G commit -q -m "$2" -- $f; } &&
   GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'); return 0
}
mkdir -p $ST
timing() { systemctl --user list-units 'trackf-*' --state=active --no-legend 2>/dev/null | grep -q .; }
while true; do
  while timing; do sleep 60; done   # a timing block on the PC: no copy, no ssh (user rule, as cloud_handover.sh)
  for k in $(ssh -o BatchMode=yes cloud "cd $CV/results/cloud/jobs 2>/dev/null && ls trace-*.json 2>/dev/null" | sed 's/\.json$//'); do
    [ -e $ST/$k.pulled ] && continue
    d=${k#trace-}; b=${d%%-*}
    if [ $k = trace-identity-sqlglot ]; then rows=research/v2/results/cloud/trace10/identity-sqlglot/results/rows-b1.jsonl
    else rows=research/v2/results/cloud/trace10/$d/results/rows-$b.jsonl; fi
    ok=1
    ssh -o BatchMode=yes cloud "test -e /home/thnam/proviso-dev/$rows" && { pushfile $rows "cloud/trace10/$d: traced rows from the cloud ($d)" || ok=0; }
    pushfile research/v2/results/cloud/jobs/$k.json "cloud/jobs/$k.json: cloud job record ($k)" || ok=0
    [ $ok = 1 ] || continue
    touch $ST/$k.pulled
    log "REPORT trace job $k: $(python3 -c "
import json, os
j = json.load(open('$V/results/cloud/jobs/$k.json')); p = '$DEV/$rows'
rs = [json.loads(l) for l in open(p)] if os.path.exists(p) else []
print(f\"exit {j['exit']}, {len(rs)} scenarios traced ({sum(1 for r in rs if r.get('reproduced'))} reproduced), peak {j['peak_gib']} GiB, {j['hours']} h\")")"
  done
  if [ ! -e $ST/identity.pulled ] && ssh -o BatchMode=yes cloud "test -e $CV/results/cloud/trace10/identity-sqlglot.json"; then
    pushfile research/v2/results/cloud/trace10/identity-sqlglot.json "cloud/trace10/identity-sqlglot.json: 3 PC-traced rows traced again on the cloud" &&
    touch $ST/identity.pulled && log "REPORT trace identity (B1 sqlglot, 3 rows): $(python3 -c "
import json; r = json.load(open('$V/results/cloud/trace10/identity-sqlglot.json'))
print('IDENTICAL' if r['identical'] else 'DIFFERS', [(c['id'][:10], c['sc'], c['fields_differ'][:4]) for c in r['compared']])")"
  fi
  sleep 120
done
