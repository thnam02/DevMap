#!/bin/bash
# cloud/nriso_cloud.sh BENCH NAME (cloud, user 2026-12-20): NameRTS isolated on the cloud machine, as nriso_full.sh runs
# it on the PC (namerts_isolation.py, NRISO_FULL=1, the same Python and NameRTS settings per project: nriso_main.sh's
# pyenv), pool 2 (NAMERTS_FULL_RERUN_PLAN.md: n = 2 everywhere; the pool sets only how many workers are pre-started),
# no memory limit: peak memory recorded (cloud/cjob.sh). B1: the project's pairs in NRISO_CHUNKS (4) processes side by
# side (pairs are independent: each its own tree, cache and output file; the as-is check in the first only).
# B1b, B3: one process (they share the SWE environment copy). Jobs are KIND nriso: CPUs after the trace.
# Output: results/cloud/nriso/BENCH-NAME[-cK].json; at the end merged into results/cloud/nriso/BENCH-NAME.json and the
# job record results/cloud/jobs/nriso-BENCH-NAME.json (the PC's watcher copies both back).
b=$1; n=$2; H=/home/thnam; W=$H/proviso-work/v2; V=$H/proviso-dev/research/v2; O=$V/results/cloud/nriso
J=$V/results/cloud/jobs; C=${NRISO_CHUNKS:-4}
Q=$H/cloud-queue; P=${NRISO_PAR:-$C}   # (user, 2026-12-21) NRISO_PAR: at most this many chunks at a time
# (user, 2026-12-21) a job that cloud/memguard.sh stopped for a memory deadlock (marker ~/cloud-queue/requeue/KEY) runs
# again (its unfinished pair reruns; finished pairs are kept in its output); the stopped job's record is set aside as
# nriso-BENCH-NAME.aside-requeued-HHMM-cK.json (outside the -c* glob of the merge below)
runjob() { local key=$1; shift
  while true; do
    bash $V/cloud/cjob.sh $key 16 3 nriso "$@"
    [ -e $Q/requeue/$key ] || return 0
    rm -f $Q/requeue/$key; mv $J/$key.json $J/${key%-c*}.aside-requeued-$(date -u +%H%M)-${key##*-}.json 2>/dev/null
    sleep 120
  done; }
mkdir -p $O $J
pyenv() {   # = lanes/nriso_main.sh (b3 as b1b)
  case $1 in
    sqlalchemy) echo "/usr/bin/env -u NAMERTS_DEPS NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $W/nrbench-venvs/sqlalchemy/bin/python" ;;
    datasette) mkdir -p /dev/shm/proviso-tmp-datasette
               echo "/usr/bin/env -u NAMERTS_DEPS TMPDIR=/dev/shm/proviso-tmp-datasette NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $H/proviso-work/venv/bin/python" ;;
    sqlglot|pygments) echo "/usr/bin/env -u NAMERTS_DEPS NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $H/proviso-work/venv/bin/python" ;;
    b1b|b3) echo "/usr/bin/env NAMERTS_DEPS=$W/nr-deps-3.12 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $H/proviso-work/venv/bin/python" ;;
    # (user, 2026-12-23) held-out: the project's b1-venv (Python 3.12) and NameRTS's settings of the stored held-out runs
    # (lanes/heldout_lane.sh: NAMERTS_DEPS nr-deps-3.12, NAMERTS_HOME, NAMERTS_WORKERS=1; the isolated run sets the pool)
    heldout-*) echo "/usr/bin/env NAMERTS_DEPS=$W/nr-deps-3.12 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $W/heldout/${1#heldout-}/b1-venv/bin/python" ;;
    *) echo "/usr/bin/env NAMERTS_DEPS=$W/nr-deps-3.13 NAMERTS_WORKERS=1 NAMERTS_HOME=$W/NameRTS $W/nrbench-venvs/$1/bin/python" ;;
  esac
}
# the work folder by its real path (/home/thnam is a link to /home/cloud_valuerts on the cloud): NameRTS takes the
# project root from the working directory, which the kernel gives as the real path; trees named under the link were
# "not under project root" (2026-12-20, every pair of the first cloud jobs)
WP=$(readlink -f $W)
E="PROVISO_WORK=$WP NRISO_FULL=1 NRISO_POOL=2 NRISO_MD=$O/$b-$n.md"
sleep 90   # the queue starts the project's trace first (cloud/queue.sh polls every 30 s): it takes CPUs first
s0=$(date +%s); start=$(date -u +%FT%TZ)
case $b in
  b1)
    ids=($(cd $V && NRISO_FULL=1 PROVISO_WORK=$W $H/proviso-work/venv-v26/bin/python -c "
import b1, namerts_isolation as M
b1.use('$n')
print(' '.join(r['id'][:12] for _, r, _ in M.b1_pairs('$n')))" 2>>$H/cloud-logs/nriso-$b-$n.ids.err))
    [ ${#ids[@]} -gt 0 ] || { echo "no pairs for $n"; exit 1; }
    for k in $(seq 0 $((C - 1))); do
      sel=$(for i in "${!ids[@]}"; do [ $((i % C)) = $k ] && echo -n "${ids[$i]},"; done); [ -n "$sel" ] || continue
      [ -e $O/$b-$n-c$k.json ] || cp $O/$b-$n.json $O/$b-$n-c$k.json 2>/dev/null   # the PC's finished records
      asis=0; [ $k = 0 ] && asis=1
      case " ${NRISO_ONLY:-$k} " in *" $k "*) ;; *) continue ;; esac   # (2026-12-21) NRISO_ONLY: these chunks only
      while [ $(jobs -rp | wc -l) -ge $P ]; do wait -n; done
      runjob nriso-$b-$n-c$k /usr/bin/env $E NRISO_OUT=$O/$b-$n-c$k.json NRISO_IDS=$sel \
        NRISO_TREE=nriso-c$k NRISO_ASIS=$asis $(pyenv $n) -u cloud/envpass.py namerts_isolation.py b1 $n &
      sleep 30
    done
    wait
    parts="$O/$b-$n-c*.json" ;;
  heldout)
    # (user, 2026-12-23: "Run all six projects in NameRTS's own mode on the cloud, offline namespace as for every held-out
    # run") as b1 (chunks, NRISO_PAR, runjob, merge), configured by heldout_b1.py; namerts_isolation.py heldout re-starts
    # itself inside the project's namespace (NETNS boto3, NETNS2 the others). The namespaces are probed first, as
    # cloud/equiv_one.sh does: if either reaches the network nothing runs. networkx (heldout_b1.ONLINE: no namespace,
    # its rows ran online) is not probed: the probe tests the namespaces only.
    if [ $n != networkx ] && ! (cd $V && $H/proviso-work/venv-v26/bin/python cloud/netns_probe.py > $H/cloud-logs/netns_probe-nriso-$b-$n.log 2>&1); then
      echo "heldout $n: the offline namespace probe failed (cloud/netns_probe.py; $H/cloud-logs/netns_probe-nriso-$b-$n.log): not run"; exit 1
    fi
    ids=($(cd $V && NRISO_FULL=1 PROVISO_WORK=$W $H/proviso-work/venv-v26/bin/python -c "
import namerts_isolation as M
print(' '.join(M.heldout_ids('$n')))" 2>>$H/cloud-logs/nriso-$b-$n.ids.err))
    [ ${#ids[@]} -gt 0 ] || { echo "no pairs for $n"; exit 1; }
    for k in $(seq 0 $((C - 1))); do
      sel=$(for i in "${!ids[@]}"; do [ $((i % C)) = $k ] && echo -n "${ids[$i]},"; done); [ -n "$sel" ] || continue
      [ -e $O/$b-$n-c$k.json ] || cp $O/$b-$n.json $O/$b-$n-c$k.json 2>/dev/null
      asis=0; [ $k = 0 ] && asis=1
      case " ${NRISO_ONLY:-$k} " in *" $k "*) ;; *) continue ;; esac
      while [ $(jobs -rp | wc -l) -ge $P ]; do wait -n; done
      runjob nriso-$b-$n-c$k /usr/bin/env $E NRISO_OUT=$O/$b-$n-c$k.json NRISO_IDS=$sel \
        NRISO_TREE=nriso-c$k NRISO_ASIS=$asis $(pyenv $b-$n) -u cloud/envpass.py namerts_isolation.py heldout $n &
      sleep 30
    done
    wait
    parts="$O/$b-$n-c*.json" ;;
  b1b) runjob nriso-$b-$n-c0 /usr/bin/env $E NRISO_OUT=$O/$b-$n-c0.json NRISO_REPOS=$n $(pyenv b1b) -u cloud/envpass.py namerts_isolation.py b1b
       parts="$O/$b-$n-c0.json" ;;
  b3)  runjob nriso-$b-$n-c0 /usr/bin/env $E NRISO_OUT=$O/$b-$n-c0.json $(pyenv b3) -u cloud/envpass.py namerts_isolation.py b3 $n
       parts="$O/$b-$n-c0.json" ;;
esac
python3 - $O/$b-$n.json $J/nriso-$b-$n.json "$start" $s0 $parts <<'X'
import glob, json, os, sys, time
out, job, start, s0, *parts = sys.argv[1:]
res = json.load(open(out)) if os.path.exists(out) else {"pairs": {}}
for p in parts:
    for k, v in json.load(open(p)).get("pairs", {}).items():
        if v.get("machine") == "cloud":
            res["pairs"][k] = v
json.dump(res, open(out + ".new", "w"), indent=1, default=str); os.replace(out + ".new", out)
cj = [json.load(open(f)) for f in sorted(glob.glob(os.path.dirname(job) + "/" + os.path.basename(job)[:-5] + "-c*.json"))]
json.dump({"key": os.path.basename(job)[:-5], "machine": "cloud", "exit": max([j["exit"] for j in cj] or [-1]),
           "start": start, "end": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "hours": round((time.time() - int(s0)) / 3600, 2), "peak_gib": max([j["peak_gib"] for j in cj] or [0]),
           "chunks": cj, "note": "cloud figures: for the user's report only, not for any timing table"},
          open(job, "w"), indent=1)
X
