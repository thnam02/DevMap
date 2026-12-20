#!/bin/bash
# cloud/nriso_cloud.sh BENCH NAME (cloud, user 2026-12-20): NameRTS isolated on the cloud machine, as nriso_full.sh runs
# it on the PC (namerts_isolation.py, NRISO_FULL=1, the same Python and NameRTS settings per project: nriso_main.sh's
# pyenv), pool 2 (NAMERTS_FULL_RERUN_PLAN.md: n = 2 everywhere; the pool sets only how many workers are pre-started),
# no memory limit: peak memory recorded (cloud/cjob.sh). BENCH b1 (NAME a B1 project), b1b or b3 (NAME an SWE repo).
# Output per job: results/cloud/nriso/BENCH-NAME.json (+ .md), every record machine="cloud".
b=$1; n=$2; H=/home/thnam; W=$H/proviso-work/v2; V=$H/proviso-dev/research/v2; O=$V/results/cloud/nriso
mkdir -p $O
pyenv() {   # = lanes/nriso_main.sh (b3 as b1b)
  case $1 in
    sqlalchemy) echo "/usr/bin/env -u NAMERTS_DEPS NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $W/nrbench-venvs/sqlalchemy/bin/python" ;;
    datasette) mkdir -p /dev/shm/proviso-tmp-datasette
               echo "/usr/bin/env -u NAMERTS_DEPS TMPDIR=/dev/shm/proviso-tmp-datasette NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $H/proviso-work/venv/bin/python" ;;
    sqlglot|pygments) echo "/usr/bin/env -u NAMERTS_DEPS NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $H/proviso-work/venv/bin/python" ;;
    b1b|b3) echo "/usr/bin/env NAMERTS_DEPS=$W/nr-deps-3.12 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $H/proviso-work/venv/bin/python" ;;
    *) echo "/usr/bin/env NAMERTS_DEPS=$W/nr-deps-3.13 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $W/nrbench-venvs/$1/bin/python" ;;
  esac
}
E="NRISO_FULL=1 NRISO_POOL=2 NRISO_OUT=$O/$b-$n.json NRISO_MD=$O/$b-$n.md"
case $b in
  b1)  exec bash $V/cloud/cjob.sh nriso-b1-$n 16 /usr/bin/env $E $(pyenv $n) -u namerts_isolation.py b1 $n ;;
  b1b) exec bash $V/cloud/cjob.sh nriso-b1b-$n 16 /usr/bin/env $E NRISO_REPOS=$n $(pyenv b1b) -u namerts_isolation.py b1b ;;
  b3)  exec bash $V/cloud/cjob.sh nriso-b3-$n 16 /usr/bin/env $E $(pyenv b3) -u namerts_isolation.py b3 $n ;;
esac
