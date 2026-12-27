#!/bin/bash
# tcfix_run.sh (user, 2026-12-11): the quiet window's TOOL_COST step run again with the fix, in the order the user set
# (TOOL_COST, then the end-to-end timing, then the window closes).
# From 00:50Z the window's own side.hold held toolcost_main.sh's unit at tool_cost.py's first sidegate.gate (nothing
# measured). At 03:30Z the old launcher and its unit were stopped; after_sqla4.sh's SIGSTOP did not hold (tmux continues
# a stopped pane process), so it went on to e2e_main.sh at 03:30:42Z. e2e_main.sh (pid E) was then stopped (SIGSTOP; its
# parent is after_sqla4.sh) and after_sqla4.sh (pid 1042) frozen in scope tcfix-hold-aftersqla4.
# 1. datasette's e2e unit ends with its pairs whole; the stopped e2e_main.sh is ended at that project boundary and its
#    main_overlap.json entry closed (its EXIT trap does not run on SIGKILL); END_TO_END runs again in step 4.
# 2. toolcost_main.done (touched by after_sqla4.sh after the killed launcher) moved aside, so a restarted queue runs
#    TOOL_COST again. The machine is checked quiet (every unit's CPU over 60 s) before the first measurement.
# 3. the fixed toolcost_main.sh (SIDE_HOLD_EXEMPT=1 on its unit only) to its end.
# 4. unless overnight/tcfix.e2e.hold exists (then it waits while it does): e2e_main.sh, then after_sqla4.sh is thawed;
#    it finds e2e_main.done's step over, closes the window as planned and touches quiet.done.
# After a restart of the machine resume_all.sh runs the queue afresh (TOOL_COST, then e2e); this script is not restarted.
set -u
B=$HOME/proviso-logs/bin; L=$HOME/proviso-logs/resume.log; O=$B/overnight.log; OV=$HOME/proviso-work/v2/overnight
A=/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service
Q=1042; E=946575; S=tcfix-hold-aftersqla4.scope; QC=$OV/tcfix.quietcheck.txt
log() { echo "$(date -u +%FT%TZ) tcfix: $*" >> $L; }
# 1.
while systemctl --user is-active -q e2e-datasette; do sleep 30; done
log "e2e-datasette unit ended"
if tr '\0' ' ' < /proc/$E/cmdline 2>/dev/null | grep -q e2e_main.sh; then
  kill -KILL $E && log "e2e_main.sh (pid $E, stopped) ended at datasette's project boundary, no pair cut; the end-to-end timing runs again after TOOL_COST"
fi
python3 - <<'EOF'
import json, os, time
p = os.path.expanduser("~/proviso-work/v2/overnight/main_overlap.json")
d = json.load(open(p)); now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()); n = 0
for w in d:
    if w[1] is None and w[2].startswith("end-to-end gap measurement (e2e_main.sh"):
        w[1] = now; n += 1
json.dump(d, open(p + ".new", "w"), indent=1); os.replace(p + ".new", p)
print(n)
EOF
log "e2e_main.sh's main_overlap.json entry closed"
# 2.
[ -f $OV/toolcost_main.done ] && mv $OV/toolcost_main.done $OV/toolcost_main.done.20261211T0330Z-launcher-killed && \
  log "toolcost_main.done (touched after the killed launcher, nothing measured) moved aside"
quiet() {   # 0 when no unit but frozen ones used 2 s of CPU or more over 60 s; listing in $QC
  local c b fz n busy=0; declare -A a
  mapfile -t CG < <(find $A -mindepth 1 -maxdepth 3 -type d \( -name '*.service' -o -name '*.scope' \) | sort)
  for c in "${CG[@]}"; do a[$c]=$(awk '/^usage_usec/{print $2}' $c/cpu.stat 2>/dev/null || echo 0); done
  sleep 60
  { echo "quiet check $(date -u +%FT%TZ): CPU seconds per unit over 60 s (units with processes)"
    for c in "${CG[@]}"; do
      n=$(cat $c/cgroup.procs 2>/dev/null | wc -l); [ "$n" -gt 0 ] || continue
      b=$(awk '/^usage_usec/{print $2}' $c/cpu.stat 2>/dev/null || echo 0)
      fz=$(grep -q '^frozen 1' $c/cgroup.events 2>/dev/null && echo " FROZEN" || echo "")
      printf "%8.2f s %4d procs  %s%s\n" $(echo "(${b:-0}-${a[$c]:-0})/1000000" | bc -l) $n "${c#$A/}" "$fz"
    done | sort -rn
    echo "load: $(cat /proc/loadavg); MemAvailable: $(awk '/MemAvailable/{print int($2/1048576)" GB"}' /proc/meminfo)"; } > $QC.new
  mv $QC.new $QC
  busy=$(awk '/ s / && $1+0 >= 2 && $0 !~ /FROZEN/' $QC | wc -l)
  [ "$busy" = 0 ]
}
k=0
until quiet; do k=$((k + 1)); log "quiet check $k: busy units: $(awk '/ s / && $1+0 >= 2 && $0 !~ /FROZEN/{print $5"("$1"s)"}' $QC | paste -sd' '); again in 5 min"; sleep 240; done
cp $QC $OV/tcfix.quietcheck.before-toolcost.txt
log "quiet check passed: no unit used 2 s of CPU in 60 s (overnight/tcfix.quietcheck.before-toolcost.txt); TOOL_COST starts"
echo "$(date -u +%FT%TZ) TOOL_COST: main-slice memory runs start again, the window's own unit exempt from side.hold (held at its first step 00:50Z-03:30Z, nothing measured)" >> $O
# 3.
bash $B/toolcost_main.sh
log "toolcost_main.sh exit $?"
# 4.
[ -f $OV/tcfix.e2e.hold ] && log "overnight/tcfix.e2e.hold exists: the end-to-end timing waits while it does"
while [ -f $OV/tcfix.e2e.hold ]; do sleep 60; done
log "the end-to-end timing (e2e_main.sh) starts"
bash $B/e2e_main.sh
log "e2e_main.sh exit $?"
if tr '\0' ' ' < /proc/$Q/cmdline 2>/dev/null | grep -q after_sqla4.sh; then
  log "after_sqla4.sh (pid $Q) thawed: it logs its old e2e_main.sh child's exit (killed at 1.), closes the window and touches quiet.done"
  systemctl --user thaw $S
else
  log "pid $Q is no longer after_sqla4.sh: nothing thawed (a restarted queue runs on by itself)"
fi
