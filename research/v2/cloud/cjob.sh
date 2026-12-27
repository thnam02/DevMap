#!/bin/bash
# cloud/cjob.sh KEY RESERVE_GIB CPUS KIND CMD... (cloud, user 2026-12-20): one cloud job as a user unit cj-KEY, started
# when cloud/slot.sh gives it room (16 CPUs, 15 GiB kept free, the trace first). No memory limit (the job takes what
# it needs); its peak memory is read from the unit's cgroup (memory.peak) while it runs. Every job runs with
# PROVISO_MACHINE=cloud. At the end: results/cloud/jobs/KEY.json (exit, start, end, hours, peak GiB); log
# ~/cloud-logs/KEY.log. A job recorded with exit 0 is not run again.
key=$1; res=$2; cpus=$3; kind=$4; shift 4
H=/home/thnam; V=$H/proviso-dev/research/v2; L=$H/cloud-logs; J=$V/results/cloud/jobs
export HOME=$H PATH=$H/.local/bin:/usr/local/bin:/usr/bin:/bin XDG_RUNTIME_DIR=/run/user/$(id -u)
mkdir -p $L $J
u=cj-$key
if [ -f $J/$key.json ] && grep -q '"exit": 0,' $J/$key.json; then echo "$key: done before"; exit 0; fi
bash $V/cloud/slot.sh $res $cpus $kind $key
trap 'rm -f /tmp/cloudjobs/'$key EXIT
systemctl --user reset-failed $u 2>/dev/null
start=$(date -u +%FT%TZ); s0=$(date +%s)
# (user, 2026-12-21) per-project Python overrides (PROVISO_PY_<PROJECT>: the PC's build in a copy of a shared venv)
[ -f /home/thnam/cloud-queue/py_override.env ] && set -a && . /home/thnam/cloud-queue/py_override.env && set +a
PYX=(); for v in $(compgen -e | grep "^PROVISO_PY_"); do PYX+=(-E "$v=${!v}"); done
# (2026-12-20 night watch) per-project unit properties (~/cloud-queue/unit_props/<project>: e.g. sqlglot gets the PC's CPU
# count and memory, which DuckDB sizes itself from); applied to jobs whose key names the project
for f in /home/thnam/cloud-queue/unit_props/*; do [ -e "$f" ] || continue; pr=$(basename $f)
  case $key in *-$pr|*-$pr-*) PYX=($(cat $f) "${PYX[@]}") ;; esac; done
# (2026-12-22 night watch) a NameRTS isolation job (nriso-*) does not take a project file's MemoryMax: that is the PC's
# memory, set for the project's check; it capped B1 dask's isolation chunks at 24.26 GiB (oom-kills of c0-c3, 12-21/22).
# Its other properties (CPU quota, affinity, malloc arenas) stay. Peak memory is recorded as before; memguard guards.
case $key in nriso-*) q=(); for x in "${PYX[@]}"; do case $x in MemoryMax=*) [ "${q[-1]}" = -p ] && unset 'q[-1]' ;; *) q+=("$x") ;; esac; done
                      PYX=("${q[@]}") ;; esac
systemd-run --user --unit=$u -p MemorySwapMax=0 -p LimitNOFILE=65536 -p WorkingDirectory=$V -p StandardOutput=append:$L/$key.log \
  -p StandardError=append:$L/$key.log -E HOME=$H -E PATH=$PATH -E PROVISO_WORK=$H/proviso-work/v2 \
  -E PROVISO_MACHINE=cloud "${PYX[@]}" "$@"
cg=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice/$u.service
peak=0
while systemctl --user is-active -q $u; do
  p=$(cat $cg/memory.peak 2>/dev/null || echo 0); [ "$p" -gt "$peak" ] && peak=$p
  sleep 15
done
rc=$(systemctl --user show -p ExecMainStatus --value $u); result=$(systemctl --user show -p Result --value $u)
# (2026-12-21 08:50Z) a unit stopped by memguard's deadlock rule ends "exit 0, success" (systemctl stop): say so
if [ -e $H/cloud-queue/stopped/$key ]; then result="stopped by memguard (deadlock rule) at $(cat $H/cloud-queue/stopped/$key); requeued"; rc=-2; rm -f $H/cloud-queue/stopped/$key; fi
systemctl --user reset-failed $u 2>/dev/null; systemctl --user stop $u 2>/dev/null
python3 - "$J/$key.json" "$key" "$rc" "$result" "$start" "$s0" "$peak" "$*" <<'X'
import json, sys, time
f, key, rc, result, start, s0, peak, cmd = sys.argv[1:]
json.dump({"key": key, "machine": "cloud", "exit": int(rc or -1), "result": result, "start": start,
           "end": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "hours": round((time.time() - int(s0)) / 3600, 2),
           "peak_gib": round(int(peak) / 2 ** 30, 2), "cmd": cmd,
           "note": "hours and peak are cloud figures: for the user's report only, not for any timing table"},
          open(f, "w"), indent=1)
X
echo "$key: exit $rc ($result), peak $(( peak / 1048576 )) MiB"
