#!/bin/bash
# cloud/envcopy.sh ROOT REPO... (cloud, user 2026-12-21 ~03:50Z: "where two jobs of the same repository wait for one
# environment (B1b and B3 ...), make a copy of the environment so both can run at once. Copies are allowed; list them
# in TOOL_ADJUSTMENTS.md"). Builds a second work root ROOT beside $PROVISO_WORK (/home/thnam/proviso-work/v2): every
# entry a symlink to the first root, except swe/, whose entries are symlinks too except
#   envs/      a copy (cp -a, taken under the environment's lock with no process running from it) of each environment
#              of the given repositories; the other environments are symlinks
#   repos/     a copy of the given repositories' clones (a job fetches into them); the others symlinks
#   envlocks/, trees/, envcopies/   empty, private to this root
# Then cloud/envcopy_check.py compares the test ids both roots' environments collect on one pair per repository.
# A job runs in the copy with PROVISO_WORK=ROOT. Nothing in the first root is changed.
set -e
A=/home/thnam/proviso-work/v2; R=$1; shift
V=/home/thnam/proviso-dev/research/v2; PY=/home/thnam/proviso-work/venv-v26/bin/python
mkdir -p $R/swe
for e in $A/* $A/.[!.]*; do [ -e "$e" ] || continue; n=$(basename $e); [ $n = swe ] && continue
  [ -e $R/$n ] || ln -s $e $R/$n; done
for e in $A/swe/*; do n=$(basename $e)
  case $n in envs|repos|envlocks|trees|envcopies) mkdir -p $R/swe/$n ;; *) [ -e $R/swe/$n ] || ln -s $e $R/swe/$n ;; esac; done
pat=$(printf '%s|' "$@"); pat=${pat%|}
for e in $A/swe/envs/*; do n=$(basename $e); [ -e $R/swe/envs/$n ] && continue
  if echo $n | grep -qE "^($pat)__"; then
    PROVISO_WORK=$A $PY -c "
import sys, subprocess; sys.path.insert(0, '$V'); import swe_envlock as L
L.hold('$e/bin/python', wait_busy=True); subprocess.run(['cp', '-a', '$e', '$R/swe/envs/$n'], check=True); L.release()"
    echo "copied env $n"
  else ln -s $e $R/swe/envs/$n; fi
done
for e in $A/swe/repos/*; do n=$(basename $e); [ -e $R/swe/repos/$n ] && continue
  if echo $n | grep -qxE "($pat)"; then cp -a $e $R/swe/repos/$n; echo "copied repo $n"; else ln -s $e $R/swe/repos/$n; fi
done
$PY $V/cloud/envcopy_check.py $A $R "$@"
