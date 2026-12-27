#!/bin/bash
# second_window.sh (user, 2026-12-11: approved as proposed, right after B3 sympy ends and before B1b sympy). The second
# quiet window, in this order:
#  0. wait until B3 sympy has ended: tmux b3, b3-w1 and b3-w2 all gone. after_sqla4.sh (whose step 6 starts B1b sympy
#     once b3 and b3-w1 are gone) stays frozen in scope tcfix-hold-aftersqla4 from the moment this script is armed until
#     the window closes, so B1b sympy cannot start first.
#  1. open: main.window, b3.pause, side.hold; active side units frozen once idle at their gate (never forced); the
#     NameRTS isolation measurement, held since 18:13Z by nriso_defer.sh (main_rerun.lock), is released only now that
#     main.window exists, so its gate goes on waiting for the window by itself.
#  2. quiet check: no unit but frozen ones at 2 s of CPU or more over 60 s (listing kept).
#  3. maps (maps_v251.py, from the worktree at proviso-v2.5.1): pygments pvlib loguru sqlglot pylint, the 3 end-to-end
#     pairs each, map recorded with v2.5.1 and each selection compared with the stored v2.5.1 one. A project with any
#     difference (exit 3) is left out of the end-to-end step and reported (overnight.log, nightwatch.alerts).
#  4. TOOL_COST (toolcost_main.sh, TC_LIST): sqlglot, sympy, datasette (tmpfs, tool_cost.py), xarray again on one CPU
#     (its 11 Dec file, plain step crashed, kept beside as xarray.multicpu-crashed.json).
#  5. end-to-end (e2e_main.sh, E2E_PROJECTS), smallest first: pygments pvlib loguru sqlglot datasette sphinx pylint
#     seaborn xarray sqlalchemy dask, less the projects stopped at 3; datasette on tmpfs, xarray on one CPU.
#  6. close: main.window, b3.pause, side.hold removed, frozen side units thawed, after_sqla4.sh thawed (B1b sympy next).
#  (user, 2026-12-11) before 1, drive C: (WSL's virtual disk) must have 20 GB free; under that the window waits and
#     says so (overnight.log, nightwatch.alerts) until 20 GB are free or the user's go (overnight/second_window.disk_go).
#     At 6, side.hold and b3.pause stay if cdisk_watch.sh made them (overnight/cdisk.made); overnight/second_window.closed
#     is touched (the after-window queues wait for it).
# Each step's start and end go to overnight.log ("SECOND WINDOW") and overnight/second_window.json. Tmux secondwin.
set -u
W=$HOME/proviso-work/v2; OV=$W/overnight; DEV=$HOME/proviso-dev; V=$DEV/research/v2; RES=$V/results
WT=$HOME/devmap-v251-6de5486; B=$HOME/proviso-logs/bin; L=$HOME/proviso-logs/resume.log; O=$HOME/proviso-logs/overnight.log
A=$HOME/proviso-logs/nightwatch.alerts; LOG=$HOME/proviso-logs/second_window.log
SQ=$HOME/proviso-work/venv/bin/python; NB=$W/nrbench-venvs; S=tcfix-hold-aftersqla4.scope
CG=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
export PATH=$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin
log() { echo "$(date -u +%FT%TZ) second_window: $*" >> $L; }
say() { echo "$(date -u +%FT%TZ) SECOND WINDOW: $*" >> $O; log "$*"; }
mark() {   # mark STEP start|end [NOTE]
  python3 - "$@" <<'EOF'
import json, os, sys, time
p = os.path.expanduser("~/proviso-work/v2/overnight/second_window.json")
d = json.load(open(p)) if os.path.exists(p) else {"steps": []}
now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
if sys.argv[2] == "start":
    d["steps"].append({"step": sys.argv[1], "start": now, "end": None, "note": sys.argv[3] if len(sys.argv) > 3 else None})
else:
    for s in reversed(d["steps"]):
        if s["step"] == sys.argv[1] and s["end"] is None:
            s["end"] = now
            if len(sys.argv) > 3:
                s["note"] = sys.argv[3]
            break
json.dump(d, open(p + ".new", "w"), indent=1)
os.replace(p + ".new", p)
EOF
}
commit() { cd $DEV && git add -- "$1" && { git diff --cached --quiet -- "$1" || $G commit -q -m "$2" -- "$1"; }
           GIT_TERMINAL_PROMPT=0 git push -q origin eval-pc 2>&1 | grep -vE 'moved|new location|DevMap'; cd $V; }
pyof() { case $1 in sqlglot|pygments|datasette) echo $SQ ;; *) echo $NB/$1/bin/python ;; esac; }
envof() { case $1 in sqlglot|pygments|datasette|sqlalchemy) echo "" ;; *) echo "-E NAMERTS_DEPS=$W/nr-deps-3.13" ;; esac; }
ucg() { local c; c=$(systemctl --user show $1 -p ControlGroup --value 2>/dev/null); [ -n "$c" ] && echo /sys/fs/cgroup$c; }
cpu_s() { awk '/^usage_usec/{print int($2/1000000)}' $1/cpu.stat 2>/dev/null || echo 0; }
is_frozen() { grep -q '^frozen 1' $(ucg $1)/cgroup.events 2>/dev/null; }
side_units() { systemctl --user list-units --type=service --state=active --no-legend 2>/dev/null | awk '{print $1}' | \
               while read -r u; do [[ "$(systemctl --user show $u -p Slice --value)" == app-side.slice ]] && echo ${u%.service}; done; }
quiet() {   # 0 when no unit but frozen ones used 2 s of CPU or more over 60 s; listing in $QC
  local c b fz n; declare -A a
  mapfile -t CGS < <(find $CG -mindepth 1 -maxdepth 3 -type d \( -name '*.service' -o -name '*.scope' \) | sort)
  for c in "${CGS[@]}"; do a[$c]=$(awk '/^usage_usec/{print $2}' $c/cpu.stat 2>/dev/null || echo 0); done
  sleep 60
  { echo "quiet check $(date -u +%FT%TZ): CPU seconds per unit over 60 s (units with processes)"
    for c in "${CGS[@]}"; do
      n=$(cat $c/cgroup.procs 2>/dev/null | wc -l); [ "$n" -gt 0 ] || continue
      b=$(awk '/^usage_usec/{print $2}' $c/cpu.stat 2>/dev/null || echo 0)
      fz=$(grep -q '^frozen 1' $c/cgroup.events 2>/dev/null && echo " FROZEN" || echo "")
      printf "%8.2f s %4d procs  %s%s\n" $(echo "(${b:-0}-${a[$c]:-0})/1000000" | bc -l) $n "${c#$CG/}" "$fz"
    done | sort -rn
    echo "load: $(cat /proc/loadavg); MemAvailable: $(awk '/MemAvailable/{print int($2/1048576)" GB"}' /proc/meminfo)"; } > $QC.new
  mv $QC.new $QC
  [ "$(awk '/ s / && $1+0 >= 2 && $0 !~ /FROZEN/' $QC | wc -l)" = 0 ]
}
QC=$OV/second_window.quietcheck.txt

# 0.
if systemctl --user freeze $S 2>/dev/null; then log "after_sqla4.sh frozen in $S until the window closes (B1b sympy waits)"
else say "STOP: could not freeze after_sqla4.sh ($S); nothing started"; echo "$(date -u +%FT%TZ) SECOND WINDOW: STOP, after_sqla4.sh not frozen" >> $A; exit 1; fi
log "armed: waiting for B3 sympy to end (tmux b3, b3-w1, b3-w2 gone)"
while tmux has-session -t =b3 2>/dev/null || tmux has-session -t =b3-w1 2>/dev/null || tmux has-session -t =b3-w2 2>/dev/null; do sleep 60; done
say "B3 sympy has ended (user, 2026-12-11)"
cfree() { df -B1 --output=avail /mnt/c | tail -1; }
if [ $(cfree) -lt $((20 * 1073741824)) ]; then
  m="C: free $(echo "scale=1; $(cfree)/1073741824" | bc) GB, under 20 GB: the window waits for 20 GB free or the user's go (overnight/second_window.disk_go)"
  say "$m"; echo "$(date -u +%FT%TZ) SECOND WINDOW: $m" >> $A
  until [ -e $OV/second_window.disk_go ] || [ $(cfree) -ge $((20 * 1073741824)) ]; do sleep 300; done
fi
say "the second quiet window opens: C: free $(echo "scale=1; $(cfree)/1073741824" | bc) GB"

# 1.
mark open start
echo "the second quiet window (second_window.sh, user 2026-12-11): maps, TOOL_COST, end-to-end" > $OV/main.window.tmp && mv $OV/main.window.tmp $OV/main.window
touch $OV/b3.pause $OV/side.hold
: > $OV/second_window.frozen
k=0
while true; do
  busy=""
  for u in $(side_units); do
    is_frozen $u && continue
    c=$(ucg $u); a=$(cpu_s $c); sleep 60; b=$(cpu_s $c)
    if [ $((b - a)) -lt 2 ]; then systemctl --user freeze $u && echo $u >> $OV/second_window.frozen && log "side unit $u idle at its gate: frozen for the window"
    else busy="$busy $u"; fi
  done
  [ -n "$(systemctl --user list-units --state=active --no-legend 'nrisom-*' 'nrisop-*' 'nrisok-*' 2>/dev/null)" ] && busy="$busy nriso-run"
  [ -z "$busy" ] && break
  k=$((k + 1)); [ $((k % 30)) = 1 ] && log "waiting for:$busy (never forced)"
  sleep 60
done
rm -f $OV/nriso.defer && log "overnight/nriso.defer removed: nriso_defer.sh releases main_rerun.lock; NameRTS's isolation measurement waits for main.window at its gate"
mark open end

# 2.
mark quiet start
n=0; until quiet; do n=$((n + 1)); log "quiet check $n: busy: $(awk '/ s / && $1+0 >= 2 && $0 !~ /FROZEN/{print $5"("$1"s)"}' $QC | paste -sd' '); again in 5 min"; sleep 240; done
cp $QC $OV/second_window.quietcheck.before.txt
mark quiet end "passed after $n repeat(s); overnight/second_window.quietcheck.before.txt"

# 3.
mark maps start
for f in maps_v251.py end_to_end.py; do cmp -s $V/$f $WT/research/v2/$f || cp $V/$f $WT/research/v2/$f; done
stopped=""
for p in pygments pvlib loguru sqlglot pylint; do
  u=maps-$p; systemctl --user reset-failed $u 2>/dev/null
  systemd-run --user --wait --collect --quiet --unit=$u --slice=app.slice -p MemoryMax=16G -p MemorySwapMax=0 \
    -p CPUQuota=1200% -p Nice=10 -p OOMPolicy=continue -p LimitNOFILE=65536 \
    -p StandardOutput=append:$LOG -p StandardError=append:$LOG -p WorkingDirectory=$WT \
    -E PROVISO_WORK=$W -E PROVISO_TAG=proviso-v2.5.1 -E PROVISO_WORKERS=4 -E RESCORE_RESULTS=$RES -E B1_OUT=$RES/b1 \
    -E HOME=$HOME -E PATH=$PATH $(envof $p) $(pyof $p) -u research/v2/maps_v251.py $p
  rc=$?
  commit research/v2/results/b1/$p/valuerts-v2.5.1/maps_v251.json "b1 $p maps_v251.json: v2.5.1 maps of the 3 end-to-end pairs recorded, selections compared with the stored ones"
  if [ $rc = 0 ]; then log "maps $p: recorded, every selection equal"
  else stopped="$stopped $p"; say "maps $p: exit $rc, a selection differs or the step failed: its end-to-end step is left out (results/b1/$p/valuerts-v2.5.1/maps_v251.json)"
       echo "$(date -u +%FT%TZ) SECOND WINDOW: maps $p differ or failed (exit $rc): end-to-end for $p left out, see maps_v251.json" >> $A; fi
done
mark maps end "stopped:${stopped:- none}"

# 4.
mark toolcost start
X=$RES/toolcost/xarray.json
if [ -f $X ] && [ ! -f $RES/toolcost/xarray.multicpu-crashed.json ]; then
  mv $X $RES/toolcost/xarray.multicpu-crashed.json
  commit research/v2/results/toolcost/xarray.multicpu-crashed.json "toolcost/xarray.multicpu-crashed.json: the 11 Dec main-slice run (plain step crashed, no CPU binding), kept beside the rerun on one CPU"
fi
TC_LIST="sqlglot sympy datasette xarray" bash $B/toolcost_main.sh
log "toolcost_main.sh exit $?"
mark toolcost end

# 5.
mark e2e start
list=""
for p in pygments pvlib loguru sqlglot datasette sphinx pylint seaborn xarray sqlalchemy dask; do
  [[ " $stopped " == *" $p "* ]] || list="$list $p"
done
E2E_PROJECTS="${list# }" bash $B/e2e_main.sh
log "e2e_main.sh exit $?"
mark e2e end "projects:$list"

# 6.
mark close start
rm -f $OV/main.window
for x in b3.pause side.hold; do grep -qx $x $OV/cdisk.made 2>/dev/null || rm -f $OV/$x; done   # cdisk_watch.sh's stay
for u in $(sort -u $OV/second_window.frozen 2>/dev/null); do is_frozen $u && systemctl --user thaw $u && log "side unit $u thawed"; done
systemctl --user thaw $S && log "after_sqla4.sh thawed: B1b sympy next"
mark close end
touch $OV/second_window.closed
say "closed: maps (stopped:${stopped:- none}), TOOL_COST (sqlglot sympy datasette xarray), end-to-end ($list); B1b sympy and the side lanes go on"
