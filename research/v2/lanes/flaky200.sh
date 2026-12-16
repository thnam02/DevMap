#!/bin/bash
# flaky200.sh (user, 2026-12-16 ~17:20Z): the recorder timing test only, three arms interleaved, 200 runs each:
#   off     ~/devmap-v26d (cff3f9e9), PROVISO_FIX=""   (every switch off)
#   default ~/devmap-v26d (cff3f9e9), PROVISO_FIX unset (the default set)
#   v251    ~/devmap-v251-flaky, a fresh worktree of the untouched proviso-v2.5.1 tag (base rate)
# The arm order rotates each round (off,default,v251 / default,v251,off / v251,off,default), so no arm always runs
# first. The test puts <worktree>/src first on sys.path, so each arm imports its own dc_engine; PYTHONPATH says the
# same. One line per run to ~/proviso-logs/v26-flaky200.log; the full pytest output of every failure (or unclear
# result) to ~/proviso-logs/v26-flaky200/<round>-<arm>.txt. At the end: counts per arm and Fisher's exact test,
# two-sided, default against off (rule fixed before the runs: p < 0.05 means stop and tell the user).
V=$HOME/proviso-work/venv-v26/bin/python; L=$HOME/proviso-logs/v26-flaky200.log; D=$HOME/proviso-logs/v26-flaky200
T=tests/test_record_speed.py::RecordSpeedTest::test_fork_server_handles_timeouts_like_subprocesses
N=${FLAKY_N:-200}
mkdir -p $D
wt() { case $1 in v251) echo $HOME/devmap-v251-flaky;; *) echo $HOME/devmap-v26d;; esac; }
for a in off v251; do w=$(wt $a)
  echo "== $(date -u +%FT%TZ) $a: $w head=$(git -C $w rev-parse --short HEAD) dirty=$(git -C $w status --short -- src tests | wc -l)" >> $L
done
echo "== $(date -u +%FT%TZ) start N=$N" >> $L
for k in $(seq 1 $N); do
  case $((k % 3)) in 1) order="off default v251";; 2) order="default v251 off";; 0) order="v251 off default";; esac
  for a in $order; do
    w=$(wt $a); f=$D/$k-$a.txt
    if [ $a = off ]; then out=$(cd $w && PYTHONPATH=$w/src PROVISO_FIX= $V -m pytest -q -p no:cacheprovider $T 2>&1)
    else out=$(cd $w && env -u PROVISO_FIX PYTHONPATH=$w/src $V -m pytest -q -p no:cacheprovider $T 2>&1); fi
    last=$(printf '%s\n' "$out" | tail -1)
    case "$last" in *failed*|*error*) r=FAIL;; *passed*) r=pass;; *) r="?";; esac
    [ $r = pass ] || printf '%s\n' "$out" > $f
    echo "$(date -u +%FT%TZ) $k $a $r $last" >> $L
  done
done
echo "== $(date -u +%FT%TZ) done" >> $L
$V - $L >> $L <<'PY'
import sys
from math import comb
c = {}
for line in open(sys.argv[1]):
    p = line.split()
    if len(p) >= 4 and p[2] in ("off", "default", "v251"):
        c.setdefault(p[2], {}).setdefault(p[3], 0)
        c[p[2]][p[3]] += 1
for a in ("off", "default", "v251"):
    d = c.get(a, {})
    print(f"== {a}: runs {sum(d.values())}, FAIL {d.get('FAIL', 0)}, unclear {d.get('?', 0)}")
def fisher(a, b, c_, d):            # two-sided, sum of tables no more likely than the observed one
    n1, n2, k, n = a + b, c_ + d, a + c_, a + b + c_ + d
    pr = lambda x: comb(n1, x) * comb(n2, k - x) / comb(n, k)
    po = pr(a)
    return min(1.0, sum(pr(x) for x in range(max(0, k - n2), min(k, n1) + 1) if pr(x) <= po * (1 + 1e-7)))
fd, nd = c.get("default", {}).get("FAIL", 0), sum(c.get("default", {}).values())
fo, no = c.get("off", {}).get("FAIL", 0), sum(c.get("off", {}).values())
p = fisher(fd, nd - fd, fo, no - fo)
print(f"== Fisher exact, two-sided, default {fd}/{nd} vs off {fo}/{no}: p = {p:.4g} -> "
      + ("p < 0.05: STOP, tell the user" if p < 0.05 else "p >= 0.05: record as timing-dependent, predates the round"))
PY
