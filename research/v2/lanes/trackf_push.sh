#!/bin/bash
# trackf_push.sh (user, 2026-12-20 ~04:40Z): at the next Track F project boundary, commit and push the Track F result
# files as written (one file per commit), then let Track F go on. Uses the block script's hold (overnight/trackf.hold):
# the next block waits before it starts; nothing is read or summarised.
OV=$HOME/proviso-work/v2/overnight; DEV=$HOME/proviso-dev; V=$DEV/research/v2; B=$HOME/proviso-logs
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
say() { echo "$(date -u +%FT%TZ) trackf_push: $*" >> $B/after_tag.log; }
t0=$(date -u +%FT%TZ)
echo "user 2026-12-20: commit and push Track F rows at the boundary" > $OV/trackf.hold
say "hold set; waiting for the next boundary"
until awk -v t="$t0" '$1 >= t' $B/trackf.log | grep -q 'held before block' && \
      ! systemctl --user list-units --type=service --state=active --no-legend 'trackf-*' | grep -q .; do sleep 15; done
cd $DEV
for f in rows.jsonl blocks.jsonl tmcheck.jsonl recordings.jsonl; do
  p=research/v2/results/trackf/$f
  git add -- $p && { git diff --cached --quiet -- $p || $G commit -q -m "trackf/$f: Track F results as written, at the boundary after $(grep -o 'Track F [a-z0-9]* complete' $B/after_tag.log | tail -1 | cut -d' ' -f3)" -- $p; }
done
GIT_TERMINAL_PROMPT=0 timeout 300 git push -q origin eval-pc; rc=$?
rm -f $OV/trackf.hold
say "committed $(git log --oneline -4 | cut -c1-8 | tr '\n' ' ')push exit $rc; hold removed"
bash $V/lanes/nw_note.sh "Track F result files committed at the boundary (user request) and pushed (exit $rc); hold removed, Track F goes on"
