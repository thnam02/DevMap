#!/bin/bash
# cloud/waittable.sh (cloud, user 2026-12-21 ~03:50Z: "Every 30-minute check, log busy CPUs, free memory and the number
# of jobs waiting, with the reason each one waits"). Prints a markdown block and appends it to
# ~/cloud-logs/waittable.log. Busy CPUs: 16 x the non-idle share of /proc/stat over 5 s. A waiting job's reason is
# cloud/slot.sh's own test, evaluated now with its numbers; jobs paused or frozen and jobs inside a run that wait for
# an environment lock are listed too.
Q=/home/thnam/cloud-queue; C=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice
read -r _ a1 b1 c1 d1 e1 f1 g1 h1 _ < /proc/stat; sleep 5; read -r _ a2 b2 c2 d2 e2 f2 g2 h2 _ < /proc/stat
tot=$(( (a2+b2+c2+d2+e2+f2+g2+h2) - (a1+b1+c1+d1+e1+f1+g1+h1) )); idle=$(( (d2+e2) - (d1+e1) ))
busy=$(awk -v t=$tot -v i=$idle 'BEGIN{printf "%.1f", 16 * (t - i) / t}')
read l1 l5 l15 _ < /proc/loadavg; m=$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)
load=$(for i in 1 2 3 4 5; do awk '/^procs_running/{print $2 - 1}' /proc/stat; sleep 0.4; done | awk '{s += $1} END {print int(s / NR + 0.999)}'); now=$(date +%s); fresh=0; young=0
for f in /tmp/cloudjobs/*; do [ -e "$f" ] || continue; read c r t < $f
  [ -n "$t" ] && [ $(( now - t )) -lt 120 ] && fresh=$(( fresh + c )); [ -n "$t" ] && [ $(( now - t )) -lt 600 ] && young=$(( young + r )); done
nrun=$(systemctl --user list-units 'cj-*' --state=running --no-legend --plain | wc -l)
tw=$(ls /tmp/cloudwait 2>/dev/null | wc -l)
# (05:50Z) waiting audit jobs counted now (prio.hold keeps the count loadguard saw when it set the hold)
aw=$(pgrep -af 'cloud/slot.sh [0-9]+ [0-9]+ (audit|order) ' | awk '$3 ~ /cloud\/slot\.sh$/ && !seen[$7]++' | wc -l); pf=$(cat $Q/nriso-first 2>/dev/null)
{
echo "### Cloud $(date -u +%FT%H:%MZ)"
echo
echo "busy CPUs $busy of 16; CPU demand (running or ready) $load; load average $l1 / $l5 / $l15; MemAvailable $m GiB (15 kept free); units running $nrun"
echo
echo "| waiting | kind | CPUs | reason |"
echo "|---|---|---|---|"
n=0
while read -r pid res cpus kind key; do
  [ -n "$key" ] || continue; n=$((n + 1)); why=
  [ $(( load + fresh + cpus )) -gt 16 ] && why="demand $load + started in 2 min $fresh + $cpus > 16"
  [ "$kind" != trace ] && [ "$kind" != equiv ] && [ $tw -gt 0 ] && why="${why:+$why; }trace jobs wait first"
  [ $(( m - young )) -lt $(( 15 + res )) ] && why="${why:+$why; }memory $m - $young reserved < 15 + $res"
  if [ "$kind" = nriso ] && [ -e $Q/prio.hold ] && ! grep -qx "${key%-c*}" $Q/nriso-first 2>/dev/null; then
    why="${why:+$why; }NameRTS hold: $aw audit jobs waiting${pf:+, $pf listed first}"; fi
  [ "$kind" = nriso ] && [ -e $Q/disk.hold ] && [ ! -e $Q/prio.hold ] && why="${why:+$why; }disk.hold"
  echo "| $key | $kind | $cpus | ${why:-room now (starts within 20 s)} |"
done < <(pgrep -af 'cloud/slot.sh' | awk '$3 ~ /cloud\/slot\.sh$/ && !seen[$7]++ {print $1, $4, $5, $6, $7}')  # one row per key (slot.sh's lock subshell has the same command line)
if [ -s $Q/nriso-first ] && ! tmux has-session -t "=$(cat $Q/nriso-first)" 2>/dev/null; then n=$((n + 1))
  w=$(pgrep -af 'cloud/slot.sh [0-9]+ [0-9]+ (audit|order) ' | grep -vc '^$')
  echo "| $(cat $Q/nriso-first) | nriso (first) | 3 | cloud/sympy_next.sh: needs no audit job waiting ($w wait) and 80 GiB available ($m) |"; fi
for f in $Q/loadpause/*; do [ -e "$f" ] || continue; n=$((n + 1))
  echo "| $(basename $f) | nriso (paused) | 3 | paused by loadguard since $(cat $f); resumes when no audit job waits and load is at most 12 |"; done
for d in $C/cj-*.service; do [ -d $d ] || continue; u=$(basename $d .service); [ -e $Q/loadpause/$u ] && continue
  [ "$(systemctl --user show -p FreezerState --value $u.service)" = frozen ] && { n=$((n + 1)); echo "| $u | (frozen) | - | frozen by memguard (memory) |"; }
  lg=/home/thnam/cloud-logs/${u#cj-}.log
  [ -f $lg ] && tail -n 1 $lg | grep -q 'swe_envlock: ' && { n=$((n + 1)); echo "| $u | (in run) | - | $(tail -n 1 $lg | cut -c1-120) |"; }
done
echo
echo "waiting or held: $n"
} | tee -a /home/thnam/cloud-logs/waittable.log
