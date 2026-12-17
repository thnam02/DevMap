#!/bin/bash
# nightguard.sh (user, night watch 2026-12-18): the two guard rules the existing guards do not cover. Tmux nightguard.
#   C: free under 8 GB  -> side jobs held at their gates (overnight/side.hold, made by this script, listed in
#                          overnight/nightguard.made); released at 10 GB, unless cdisk_watch also made side.hold
#                          (its list overnight/cdisk.made). Under 6 GB the log-producing jobs pause at their next
#                          boundary as before (cdisk_watch: b1b.pause, b3.pause; the regen lane checks it itself).
#   swap grows steadily -> side.hold as above: swap use read every 5 minutes; 6 rises in a row adding 256 MB or more.
#                          Released after 6 readings without a rise and MemAvailable above 4 GB. If swap keeps rising
#                          for 6 more readings while side jobs are held, an alert asks for the main-slice step: the
#                          most recently started main item is Track C's, whose own guard freezes it below 2.5 GB
#                          available (v26c_main.sh); B1b sympy has no pause point inside an instance.
# MemAvailable under 2 GB is the existing guards' (sidewatch2: side paused under 4 GB, frozen under 2 GB; v26c: frozen
# under 2.5 GB). Nothing here kills, deletes or changes a limit.
W=$HOME/proviso-work/v2; OV=$W/overnight; L=$HOME/proviso-logs/nightguard.log; A=$HOME/proviso-logs/nightwatch.alerts
O=$HOME/proviso-logs/overnight.log; GiB=1073741824
say() { echo "$(date -u +%FT%TZ) NIGHTGUARD: $*" | tee -a $L >> $O; }
alert() { say "$*"; echo "$(date -u +%FT%TZ) NIGHTGUARD: $*" >> $A; }
made() { grep -qx "$1" $OV/nightguard.made 2>/dev/null; }
hold() {   # $1 = reason
  made disk || made swap || { [ -e $OV/side.hold ] || { touch $OV/side.hold; say "side.hold made"; }; }
  made "$1" || { echo "$1" >> $OV/nightguard.made; alert "side jobs held: $2"; }
}
release() {   # $1 = reason
  made "$1" || return
  grep -vx "$1" $OV/nightguard.made > $OV/nightguard.made.new; mv $OV/nightguard.made.new $OV/nightguard.made
  say "reason $1 cleared: $2"
  if [ ! -s $OV/nightguard.made ] && ! grep -qx side.hold $OV/cdisk.made 2>/dev/null; then
    rm -f $OV/side.hold; say "side.hold removed (no guard holds it)"
  fi
}
n=0; rises=0; flat=0; base=0; last=; held_rises=0
say "start"
while true; do
  f=$(df -B1 --output=avail /mnt/c | tail -1 | tr -d ' ')
  if [ "$f" -lt $((8 * GiB)) ]; then hold disk "C: free $((f / 1048576)) MB, under 8 GB"
  elif [ "$f" -ge $((10 * GiB)) ]; then release disk "C: free $((f / 1048576)) MB"; fi
  if [ $((n % 5)) = 0 ]; then
    s=$(awk '/SwapTotal/{t=$2} /SwapFree/{f=$2} END{print int((t-f)/1024)}' /proc/meminfo)
    m=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
    if [ -n "$last" ] && [ "$s" -gt "$last" ]; then
      [ $rises = 0 ] && base=$last; rises=$((rises + 1)); flat=0
    else rises=0; flat=$((flat + 1)); fi
    if [ $rises -ge 6 ] && [ $((s - base)) -ge 256 ]; then
      if made swap; then held_rises=$((held_rises + 1))
        [ $held_rises = 6 ] && alert "swap still rising with side jobs held ($base -> $s MB, MemAvailable $m MB): main-slice step needed"
      else hold swap "swap grew $base -> $s MB over $rises readings (MemAvailable $m MB)"; held_rises=0; fi
    fi
    if made swap && [ $flat -ge 6 ] && [ "$m" -gt 4096 ]; then release swap "swap steady at $s MB, MemAvailable $m MB"; held_rises=0; fi
    last=$s
  fi
  n=$((n + 1)); sleep 60
done
