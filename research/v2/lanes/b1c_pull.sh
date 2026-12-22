#!/bin/bash
# lanes/b1c_pull.sh (PC, user 2026-12-21): every 20 minutes the cloud's B1c plain-run rows, warm-base replay rows and
# their job records come to the PC by rsync, are verified by sha256, committed one file each and pushed; the runs'
# stored outputs (not in git) are copied beside. Only the cloud projects' (sqlalchemy too from 2026-12-21) files: never the PC's own.
# Nothing is deleted on either side. Log: ~/proviso-logs/b1c_pull.log
D=$HOME/proviso-dev; R=$D/research/v2/results; W=$HOME/proviso-work/v2; L=$HOME/proviso-logs/b1c_pull.log
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"; CR=proviso-dev/research/v2/results
P="datasette loguru pvlib pygments pylint seaborn sqlglot xarray sphinx sqlalchemy"
log() { echo "$(date -u +%FT%TZ) b1c_pull: $*" >> $L; }
exec 9>/tmp/b1c_pull.lock; flock -n 9 || exit 0
log start
while true; do
  # a timing block (a trackf-* unit) on the PC: no transfer, no commit until it ends
  while systemctl --user list-units 'trackf-*' --state=active --no-legend | grep -q .; do sleep 30; done
  T=$(mktemp -d); n=0; bad=0
  if ssh -o BatchMode=yes -o ConnectTimeout=20 cloud "cd $CR && ls b1c/progress-cloud.json cloud/jobs/b1c-*.json cloud/jobs/wb-*.json cloud/jobs/wr2-*.json cloud/warm_base/*/results/*.jsonl cloud/warm_base2/*/results/*.jsonl cloud/warm_pairs2/*/pairs.jsonl cloud/jobs/wp2-*.json b1c/repinned.jsonl b1c/progress-tools.json cloud/jobs/b1ct-*.json $(for p in $P; do echo -n "b1c/$p/plain.jsonl b1c/$p/superseded.jsonl b1c/$p/tools.jsonl "; done) 2>/dev/null | xargs sha256sum" > $T/cl 2>/dev/null; [ -s $T/cl ]; then
    while read -r h f; do
      [ -f "$R/$f" ] && [ "$(sha256sum < "$R/$f" | cut -d' ' -f1)" = "$h" ] || echo "$f"
    done < $T/cl > $T/need
    mkdir -p $T/in
    [ -s $T/need ] && rsync -az --files-from=$T/need cloud:$CR/ $T/in/
    while read -r f; do
      # such a file is taken in the next round
      if [ "$(sha256sum < "$T/in/$f" | cut -d' ' -f1)" = "$(grep -F "  $f" $T/cl | cut -d' ' -f1)" ]; then
        mkdir -p "$(dirname "$R/$f")"; cp "$T/in/$f" "$R/$f.new" && mv "$R/$f.new" "$R/$f"
        (cd $D && git add -- "research/v2/results/$f" && $G commit -q -m "$f: pulled from the cloud, sha256 equal" -- "research/v2/results/$f") && n=$((n + 1))
      else bad=$((bad + 1)); fi
    done < $T/need
    for p in $P; do mkdir -p $W/$p/b1c; rsync -az cloud:proviso-work/v2/$p/b1c/ $W/$p/b1c/ 2>/dev/null; done
    (cd $D && timeout 200 git push -q origin eval-pc 2>/dev/null || timeout 200 git push -q origin eval-pc 2>/dev/null)
    log "$n files pulled and committed, $bad changed while copying (next round); unpushed $(cd $D && git log origin/eval-pc..eval-pc --oneline | wc -l)"
  else log "ALERT cloud not reachable"; fi
  rm -rf $T; sleep 1200
done
