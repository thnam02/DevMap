#!/bin/bash
# v26e_main.sh: Track E's main-slice items, one at a time under the approved 6 GB cap, started when the main slice is
# free of benchmark jobs (they go first); then the report (v26_report.py).
E=~/proviso-logs/bin/v26e.sh; L=~/proviso-logs/v26rerun.log
cd $HOME/devmap-v26/research/v2 || exit 1
$HOME/proviso-work/venv-v26/bin/python v26_rerun.py preflight >> $L 2>&1 || { echo "$(date -u +%FT%TZ) v26e_main: preflight failed, nothing run" >> $L; exit 1; }
echo "$(date -u +%FT%TZ) v26e_main start" >> $L
$E main b1 sympy
$E main b1 sqlalchemy
$E main b3 sympy__sympy
$E main b1b sympy__sympy
$HOME/proviso-work/venv-v26/bin/python v26_report.py >> $L 2>&1
echo "$(date -u +%FT%TZ) v26e_main done" >> $L
