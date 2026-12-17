#!/bin/bash
# cdisk_watch.sh (user, 2026-12-11): drive C: holds WSL's virtual disk (ext4.vhdx); while the user frees space on the
# Windows side, C:'s free space as seen from WSL (/mnt/c) is read every 5 minutes (~/proviso-logs/cdisk.log).
#   under 6 GB: alert (nightwatch.alerts, overnight.log) on crossing and every hour while under.
#               (user, 2026-12-17) The workers that write NameRTS/EkstaP logs pause at their next boundary, where no
#               timing is cut: B1b between instances ($PROVISO_WORK/b1b.pause, read by b1b.py) and B3 between cases
#               (overnight/b3.pause). On 12-16 the 6 GB level only alerted, B1b had no pause before the 2 GB freeze,
#               and C: fell from 6.48 to 1.38 GB in 38 min (B1b sympy writes a ~1.6 GB log per instance).
#   under 4 GB: side jobs held at their gates (overnight/side.hold). Each flag this script made is listed in
#               overnight/cdisk.made (a bare name is in overnight/, a full path is itself).
#   under 2 GB: so that no job writes into a full disk, running units of app-side.slice and app.slice other than B3 are
#               frozen (systemctl --user freeze: paused, never killed); under 1 GB B3's units (b3, b3-w1, b3-w2) too.
#               A B3 case frozen past its monotonic 3,600 s limit times out and is then not a result. Frozen units
#               are listed in overnight/cdisk.frozen.
#   back at 4 GB or more: the units it froze are thawed. Back at 8 GB or more (2026-12-17: 6 GB before; 2 GB above the
#               pause level, so a worker that resumes does not pause again at once): the flags it made are removed,
#               unless the second quiet window is open (overnight/main.window), whose close removes them.
# (2026-12-17) C: is read every minute (every 5 minutes before); cdisk.log gets a line every 5 minutes and at each
# change of level. The page file and the Claude app's VM disk are read every 5 minutes.
# (2026-12-12) nrlog-compress (nrlog_sweep.sh) is never frozen: it frees space and waits by itself while C: would
# fall under 1.5 GB. Each reading also logs pagefile.sys's
# allocated size and the Claude app's VM disk size (user, 2026-12-12). Nothing is deleted. Tmux cdiskwatch.
OV=$HOME/proviso-work/v2/overnight; L=$HOME/proviso-logs/resume.log; O=$HOME/proviso-logs/overnight.log
A=$HOME/proviso-logs/nightwatch.alerts; LOG=$HOME/proviso-logs/cdisk.log; GiB=1073741824
CVM=/mnt/c/Users/Admin/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/vm_bundles/claudevm.bundle/rootfs.vhdx   # its size only
PS=/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe   # the page file's allocated size (read only)
say() { echo "$(date -u +%FT%TZ) C: DISK: $*" | tee -a $O $A >> $L; }
units() {   # running services in the app slices that may be frozen; $1 = with-b3 or no-b3
  systemctl --user list-units --type=service --state=active --no-legend --plain | awk '{print $1}' | while read -r u; do
    s=$(systemctl --user show $u -p Slice --value)
    case "$u" in proviso-resume.service|wsl-keepalive.service|nrlog-compress.service) continue ;; esac   # nrlog-compress frees space and keeps 1.5 GB itself
    case "$s" in app-side.slice|app.slice) ;; *) continue ;; esac
    if [[ "$u" =~ ^b3(-w[0-9]+)?\.service$ ]]; then [ "$1" = with-b3 ] && echo $u; else echo $u; fi
  done; }
frozen() { grep -q '^frozen 1' /sys/fs/cgroup$(systemctl --user show $1 -p ControlGroup --value)/cgroup.events 2>/dev/null; }
W=${PROVISO_WORK:-$HOME/proviso-work/v2}
PAUSE6="$W/b1b.pause b3.pause"   # pause at their next boundary under 6 GB
flag() { case $1 in /*) echo $1 ;; *) echo $OV/$1 ;; esac; }
last6=0; last4=0; last2=0; n=0; lvl=x; pf=; vm=0
while true; do
  f=$(df -B1 --output=avail /mnt/c | tail -1); g=$(echo "scale=2; $f/$GiB" | bc); now=$(date +%s)
  if [ $((n % 5)) = 0 ]; then
    pf=$(timeout 60 $PS -NoProfile -Command '(Get-CimInstance Win32_PageFileUsage).AllocatedBaseSize' 2>/dev/null | tr -d '\r' | head -1)
    vm=$(stat -c %s $CVM 2>/dev/null || echo 0)
  fi
  l=$(( f < 2*GiB ? 2 : f < 4*GiB ? 4 : f < 6*GiB ? 6 : f < 8*GiB ? 8 : 9 ))
  if [ $((n % 5)) = 0 ] || [ $l != $lvl ]; then
    echo "$(date -u +%FT%TZ) C: free $g GB; pagefile.sys ${pf:-?} MB allocated; Claude app VM disk $(echo "scale=2; $vm/$GiB" | bc) GB" >> $LOG
  fi
  lvl=$l; n=$((n + 1))
  if [ $f -lt $((2 * GiB)) ]; then
    which=no-b3; [ $f -lt $GiB ] && which=with-b3
    for u in $(units $which); do frozen $u && continue
      systemctl --user freeze $u && echo $u >> $OV/cdisk.frozen && log_u="$log_u $u"; done
    [ -n "${log_u:-}" ] && say "free $g GB (under 2 GB): frozen, not killed:$log_u"; log_u=""
    [ $((now - last2)) -ge 1800 ] && { say "free $g GB, under 2 GB: units frozen (overnight/cdisk.frozen)"; last2=$now; }
  elif [ -s $OV/cdisk.frozen ] && [ $f -ge $((4 * GiB)) ]; then
    for u in $(sort -u $OV/cdisk.frozen); do frozen $u && systemctl --user thaw $u; done
    say "free $g GB (4 GB or more): thawed $(sort -u $OV/cdisk.frozen | paste -sd' ')"; : > $OV/cdisk.frozen
  fi
  if [ $f -lt $((6 * GiB)) ]; then
    for x in $PAUSE6; do [ -e $(flag $x) ] || { touch $(flag $x); echo $x >> $OV/cdisk.made; }; done
  fi
  if [ $f -lt $((4 * GiB)) ]; then
    [ -e $OV/side.hold ] || { touch $OV/side.hold; echo side.hold >> $OV/cdisk.made; }
    [ $((now - last4)) -ge 3600 ] && { say "free $g GB, under 4 GB: side jobs held (side.hold); B1b pauses between instances (b1b.pause), B3 between cases (b3.pause)"; last4=$now; }
  elif [ $f -lt $((6 * GiB)) ]; then
    [ $((now - last6)) -ge 3600 ] && { say "free $g GB, under 6 GB: B1b pauses between instances (b1b.pause), B3 between cases (b3.pause); an instance in progress finishes"; last6=$now; }
  elif [ $f -ge $((8 * GiB)) ] && [ -s $OV/cdisk.made ] && [ ! -e $OV/main.window ]; then
    for x in $(sort -u $OV/cdisk.made); do rm -f $(flag $x); done
    say "free $g GB (8 GB or more): removed $(sort -u $OV/cdisk.made | paste -sd' '); B1b, B3 and side jobs go on"; : > $OV/cdisk.made
    last6=0; last4=0
  fi
  [ $f -ge $((6 * GiB)) ] && { last6=0; last4=0; }
  sleep 60
done
