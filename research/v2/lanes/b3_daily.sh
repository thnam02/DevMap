#!/bin/bash
# b3_daily.sh (user, 2026-12-06): one B3 line a day for the morning report, at 23:40Z, into results/b3/DAILY.md
# (b3.py daily), committed. Runs in tmux b3-daily; stops after overnight/b3.done.
G="git -c user.name=thnam02 -c user.email=tranhainam187@gmail.com"
DEV=$HOME/proviso-dev; OV=$HOME/proviso-work/v2/overnight
while [ ! -f $OV/b3.done ]; do
  now=$(date -u +%s); next=$(date -u -d "$(date -u +%F) 23:40" +%s)
  [ $next -le $now ] && next=$((next + 86400))
  sleep $((next - now))
  cd $DEV/research/v2 && PROVISO_WORK=$HOME/proviso-work/v2 python3 b3.py daily
  cd $DEV && git add -- research/v2/results/b3/DAILY.md && $G commit -q -m "B3 DAILY.md: line for $(date -u +%F)" -- research/v2/results/b3/DAILY.md
done
