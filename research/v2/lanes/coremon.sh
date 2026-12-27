#!/bin/bash
# coremon.sh (user, 2026-12-07): per-core busy % for CPUs 0-11, one line a minute, to ~/proviso-logs/cores.log,
# with each lane unit's CPU use over the same minute (in cores). For B3's move to the least used of sqlalchemy's cores.
A=/sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/app.slice
python3 -u - "$A" <<'PY'
import os, sys, time
A = sys.argv[1]
def cores():
    out = {}
    for l in open("/proc/stat"):
        if l.startswith("cpu") and l[3].isdigit():
            f = l.split(); v = list(map(int, f[1:]))
            out[int(f[0][3:])] = (sum(v) - v[3] - v[4], sum(v))
    return out
def units():
    out = {}
    for root, dirs, files in os.walk(A):
        n = os.path.basename(root)
        if n.endswith(".service") and "cpu.stat" in files:
            for l in open(os.path.join(root, "cpu.stat")):
                if l.startswith("usage_usec"):
                    out[n[:-8]] = int(l.split()[1])
    return out
a, ua, t0 = cores(), units(), time.time()
while True:
    time.sleep(60)
    b, ub, t1 = cores(), units(), time.time()
    busy = " ".join(f"{c}:{round(100 * (b[c][0] - a[c][0]) / max(1, b[c][1] - a[c][1]))}" for c in sorted(b))
    us = " ".join(f"{u}:{(ub[u] - ua.get(u, ub[u])) / 1e6 / (t1 - t0):.2f}" for u in sorted(ub) if u in ua and ub[u] - ua[u] > 1e6)
    print(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} cores {busy} | units {us}", flush=True)
    a, ua, t0 = b, ub, t1
PY
