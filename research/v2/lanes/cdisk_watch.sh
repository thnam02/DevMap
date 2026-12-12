#!/bin/bash
# cdisk_watch.sh (user, 2026-12-11): drive C: holds WSL's virtual disk (ext4.vhdx); while the user frees space on the
# Windows side, C:'s free space as seen from WSL (/mnt/c) is read every 5 minutes (~/proviso-logs/cdisk.log).
#   under 6 GB: alert (nightwatch.alerts, overnight.log) on crossing and every hour while under.
#   under 4 GB: side jobs held at their gates (overnight/side.hold) and B3 workers paused between cases
#               (overnight/b3.pause); each flag this script made is listed in overnight/cdisk.made.
#   under 2 GB: so that no job writes into a full disk, running units of app-side.slice and app.slice other than B3 are
#               frozen (systemctl --user freeze: paused, never killed); under 1 GB B3's units (b3, b3-w1, b3-w2) too.
#               A B3 case frozen past its monotonic 3,600 s limit times out and is then not a result. Frozen units
#               are listed in overnight/cdisk.frozen.
#   back at 4 GB or more: the units it froze are thawed. Back at 6 GB or more: the flags it made are removed, unless the
#               second quiet window is open (overnight/main.window), whose close removes them.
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
last6=0; last4=0; last2=0
while true; do
  f=$(df -B1 --output=avail /mnt/c | tail -1); g=$(echo "scale=2; $f/$GiB" | bc); now=$(date +%s)
  pf=$(timeout 60 $PS -NoProfile -Command '(Get-CimInstance Win32_PageFileUsage).AllocatedBaseSize' 2>/dev/null | tr -d '\r' | head -1)
  vm=$(stat -c %s $CVM 2>/dev/null || echo 0)
  echo "$(date -u +%FT%TZ) C: free $g GB; pagefile.sys ${pf:-?} MB allocated; Claude app VM disk $(echo "scale=2; $vm/$GiB" | bc) GB" >> $LOG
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
  if [ $f -lt $((4 * GiB)) ]; then
    for x in side.hold b3.pause; do [ -e $OV/$x ] || { touch $OV/$x; echo $x >> $OV/cdisk.made; }; done
    [ $((now - last4)) -ge 3600 ] && { say "free $g GB, under 4 GB: side jobs held (side.hold), B3 pauses between cases (b3.pause)"; last4=$now; }
  elif [ $f -lt $((6 * GiB)) ]; then
    [ $((now - last6)) -ge 3600 ] && { say "free $g GB, under 6 GB"; last6=$now; }
  elif [ -s $OV/cdisk.made ] && [ ! -e $OV/main.window ]; then
    for x in $(sort -u $OV/cdisk.made); do rm -f $OV/$x; done
    say "free $g GB (6 GB or more): removed $(sort -u $OV/cdisk.made | paste -sd' '); side jobs and B3 go on"; : > $OV/cdisk.made
    last6=0; last4=0
  fi
  [ $f -ge $((6 * GiB)) ] && { last6=0; last4=0; }
  sleep 300
done
