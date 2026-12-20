#!/bin/bash
# nriso_ctl.sh (user, 2026-12-20): after the datasette re-recording block, NameRTS isolation under the disk rule.
#  1. Wait for the datasette block (overnight/trackf_rerec.last newer than this script's start) and for no nrisof*
#     unit (the seaborn case that started 09:09Z ends; nriso_full.sh commits and pushes its rows).
#  2. Compression pass: nrlog_compress.py run b1 (finished B1 logs; pygments' isolation logs, its rows pushed) and the
#     seaborn case's own logs (nrlog_compress.py case). Side slice, idle priority, as nrlog_sweep.sh. The 9 sympy logs
#     no finished instance owns are left (nrlog_compress.py never takes them).
#  3. Priority: the trace before NameRTS isolation. When the trace's side part is done (nq.trace.side.done), this script
#     stops night_queue.sh (asleep in its wait for nriso_full.done, never mid-step) and runs the trace's main part, then
#     both simulations, then marks what night_queue.sh would have marked and makes after_tag.done, as it would have.
#  4. Then NameRTS isolation ONE case at a time: main.window (the hold nriso_full.sh waits at) is removed until the next
#     nrisof* unit starts and set again at once. After each case: its rows committed and pushed by nriso_full.sh (waited
#     for), its own logs compressed, then C: free and the virtual disk's free space (df) recorded. Hold and report if
#     C: is under 12.5 GB, or if C: fell by more than 0.5 GB during the case. A hold waits for overnight/nriso_ctl.go.
#  The 12 GB rule is unchanged. No compaction, no WSL shutdown.
W=$HOME/proviso-work/v2; DEV=$HOME/proviso-dev; V=$DEV/research/v2; OV=$W/overnight; B=$HOME/proviso-logs
LOG=$B/nriso_ctl.log; NW="bash $V/lanes/nw_note.sh"; SQ=$HOME/proviso-work/venv/bin/python
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
T0=$(date +%s)
log() { echo "$(date -u +%FT%TZ) nriso_ctl: $*" | tee -a $LOG >> $B/overnight.log; }
cgb() { df -B1 --output=avail /mnt/c | tail -1 | awk '{printf "%.2f", $1/1073741824}'; }
vgb() { df -B1 --output=avail / | tail -1 | awk '{printf "%.1f", $1/1073741824}'; }
nrunit() { systemctl --user list-units --type=service --state=active --no-legend 'nrisof*' | awk '{print $1}' | head -1; }
compress() {   # compress ARGS...: one nrlog_compress.py run on the side slice
  systemctl --user reset-failed nrlog-ctl 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=nrlog-ctl --slice=app-side.slice -p Nice=19 -p CPUWeight=1 \
    -p IOWeight=1 -p CPUSchedulingPolicy=idle -p IOSchedulingClass=idle -p AllowedCPUs=5 -p MemoryMax=2G \
    -p MemorySwapMax=0 -p WorkingDirectory=$V -p StandardOutput=append:$B/nrlog.log -p StandardError=append:$B/nrlog.log \
    -E PROVISO_WORK=$W -E HOME=$HOME -E PATH=$PATH $SQ -u nrlog_compress.py "$@"
  local rc=$?
  cd $DEV; f=research/v2/results/nrlog_manifest.jsonl
  git add -- $f; git diff --cached --quiet -- $f || \
    git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com commit -q -m "nrlog_manifest.jsonl: NameRTS logs compressed ($*), each verified by sha256 and size" -- $f
  GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'; cd $V
  return $rc
}
hold() { log "HOLD: $*"; $NW "NameRTS isolation HELD: $* (waits for overnight/nriso_ctl.go)"; rm -f $OV/nriso_ctl.go
         until [ -e $OV/nriso_ctl.go ]; do sleep 60; done; log "hold lifted"; }
pushed() {   # the isolation results file has no change left uncommitted or unpushed
  cd $DEV; local f=research/v2/results/namerts_isolation_full.json
  git fetch -q origin eval-pc 2>/dev/null
  [ -z "$(git status --porcelain -- $f)" ] && [ -z "$(git rev-list origin/eval-pc..HEAD -- $f)" ]; local r=$?; cd $V; return $r
}
waitpushed() { local i; for i in $(seq 1 60); do pushed && return 0; sleep 30; done; return 1; }
ep() { date -d "$1" +%s; }

# 1
log "waiting for the datasette block and the running NameRTS case"
until [ -e $OV/trackf_rerec.last ] && [ $(stat -c %Y $OV/trackf_rerec.last) -gt $T0 ]; do
  u=$(nrunit); [ -n "$u" ] && [ -z "${S1:-}" ] && { S1=$(ep "$(systemctl --user show $u -p ExecMainStartTimestamp --value)"); U1=$u; }
  sleep 60
done
while [ -n "$(nrunit)" ]; do sleep 60; done
E1=$(date +%s)
waitpushed || hold "the isolation rows of ${U1:-the last case} are not committed and pushed"
# 2
c0=$(cgb); v0=$(vgb)
log "compression pass: b1 group; C: $c0 GB, virtual disk $v0 GB free"
compress run b1
[ -n "${S1:-}" ] && compress case ${U1#nrisof-} $S1 $E1
c1=$(cgb); v1=$(vgb)
$NW "compression pass done (b1 group and ${U1:-no} case logs): C: $c0 -> $c1 GB free; free inside the virtual disk $v0 -> $v1 GB; the 9 unattributed sympy logs left"
# 3
if [ ! -e $OV/nq.trace.done ]; then
  log "waiting for the trace's side part (nq.trace.side.done)"
  until [ -e $OV/nq.trace.side.done ]; do sleep 120; done
  q=$(pgrep -f "^bash $V/lanes/night_queue.sh" | head -1)
  if [ -n "$q" ]; then
    until grep -a 'trace main: waiting for nriso_full.done' $B/night_queue.log >/dev/null 2>&1; do sleep 30; done
    touch $OV/nriso_ctl.owns   # nw_resume.sh does not start night_queue.sh again
    pkill -P $q sleep; kill $q; sleep 2
    log "night_queue.sh (pid $q) stopped in its wait for nriso_full.done: the trace's main part goes first (user, 2026-12-20)"
    $NW "night_queue.sh stopped while waiting (not mid-step): the trace's main part runs before NameRTS isolation (user, 2026-12-20); nriso_ctl.sh does its last steps"
  fi
  for mode in main sim; do
    [ -e $OV/nq.trace.$mode.done ] && continue
    log "trace $mode"; bash $V/lanes/trace10_run.sh $mode; rc=$?
    $NW "trace step $mode exit $rc"; touch $OV/nq.trace.$mode.done
  done
  touch $OV/nq.trace.done
  if [ ! -e $OV/nq.rest.done ]; then
    touch $OV/after_tag.done; touch $OV/nq.rest.done
    $NW "after_tag.done made: section 8 (part8_run.sh) and the rest of the earlier queue go on their own gates"
  fi
fi
# 4
echo "nriso_ctl.sh $(date -u +%FT%TZ): NameRTS isolation one case at a time (user, 2026-12-20)" > $OV/main.window
while [ ! -e $OV/nriso_full.done ]; do
  c=$(cgb)
  if awk -v c=$c 'BEGIN {exit !(c < 12.5)}'; then hold "C: $c GB free, under 12.5 GB, before the next case"; continue; fi
  cb=$(cgb); vb=$(vgb)
  rm -f $OV/main.window; log "main.window removed for one case (C: $cb GB, virtual disk $vb GB free)"
  u=""; for i in $(seq 1 720); do u=$(nrunit); [ -n "$u" ] && break; [ -e $OV/nriso_full.done ] && break; sleep 10; done
  echo "nriso_ctl.sh $(date -u +%FT%TZ): NameRTS isolation one case at a time (user, 2026-12-20)" > $OV/main.window
  [ -n "$u" ] || { [ -e $OV/nriso_full.done ] && break; hold "no NameRTS case started within 2 h of the release"; continue; }
  s=$(ep "$(systemctl --user show $u -p ExecMainStartTimestamp --value)"); log "case $u started"
  while [ -n "$(nrunit)" ]; do sleep 60; done
  e=$(date +%s); ce=$(cgb); ve=$(vgb)
  waitpushed || hold "the rows of case $u are not committed and pushed"
  compress case ${u#nrisof} $s $e
  ca=$(cgb); va=$(vgb)
  echo "{\"case\": \"$u\", \"start\": $s, \"end\": $e, \"c_before\": $cb, \"c_end\": $ce, \"c_after_compress\": $ca, \"vdisk_before\": $vb, \"vdisk_end\": $ve, \"vdisk_after_compress\": $va}" >> $B/nriso_disk.jsonl
  $NW "NameRTS case $u done: C: $cb GB before, $ce GB at its end, $ca GB after its logs were compressed; free inside the virtual disk $vb / $ve / $va GB"
  if awk -v a=$cb -v b=$ce 'BEGIN {exit !(a - b > 0.5)}'; then hold "C: fell $cb -> $ce GB during case $u (more than 0.5 GB) with free space inside the virtual disk ($vb GB): the disk file grows instead of reusing freed space"; fi
  if awk -v c=$ca 'BEGIN {exit !(c < 12.5)}'; then hold "C: $ca GB free after case $u, under 12.5 GB"; fi
done
rm -f $OV/main.window
log "NameRTS isolation done (nriso_full.done)"; touch $OV/nriso_ctl.done
