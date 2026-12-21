"""cloud/wr2_sched.py (user, 2026-12-21, warm base round 2, evidence c): the full replay of the four benchmarks on the
cloud, only on cores B1c's plain runs leave free: a replay unit (2 CPUs) starts when the B1c runs in flight plus the
replay units' CPUs, the new one included, are at most CORES, seen at two rounds in a row. B1c is not told of it and never
waits. If B1c grows again, the newest replay units are frozen until there is room (B1c first). It must be done before
step 4. Units: results/warm_base2/units.json (`python wr2_sched.py units` on the PC, from round 1's rows: long projects in
chunks). B1 pylint starts only when B1c's pylint walk is complete: its runs install each commit's astroid into the
environment both use. Each unit once; a failed one is tried a second time, then left and logged.
Keys wr2-*; output results/cloud/warm_base2/<key>/results; log ~/cloud-logs/wr2.log."""
import glob
import json
import math
import os
import subprocess
import sys
import time

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = "/home/thnam"
UNITS = os.path.join(V, "results", "warm_base2", "units.json")
CORES, CPUS = 16, 2
CHUNKS = {("b1", "sympy"): 4, ("b1", "sqlalchemy"): 2, ("b1", "dask"): 2, ("b1b", "sympy__sympy"): 2, ("b3", "sympy__sympy"): 5,
          ("b3", "pydata__xarray"): 2}
BIG = ("sympy", "xarray", "dask", "sqlalchemy", "sympy__sympy", "pydata__xarray")


def units():
    ids = {}
    for f in sorted(glob.glob(f"{V}/results/warm_base/replay-*.jsonl") + glob.glob(f"{V}/results/cloud/warm_base/*/results/replay-*.jsonl")):
        for r in map(json.loads, open(f)):
            ids.setdefault((r["bench"], r["project"]), {})[r["id"]] = 1
    out = []
    for (b, p), i in ids.items():
        i, n = list(i), CHUNKS.get((b, p), 1)
        size = math.ceil(len(i) / n)
        for k in range(n):
            part = i[k * size:(k + 1) * size]
            out.append({"key": f"wr2-{b}-{p}" + (f"-c{k}" if n > 1 else ""), "bench": b, "project": p, "n": len(part),
                        "ids": [x[:12] if b in ("b1", "heldout") else x for x in part] if n > 1 else None})
    out.sort(key=lambda u: (0 if "sympy" in u["project"] else 1 if u["project"] in BIG else 2, u["key"]))
    os.makedirs(os.path.dirname(UNITS), exist_ok=True)
    json.dump(out, open(UNITS, "w"), indent=1)
    print(len(out), "units,", sum(u["n"] for u in out), "items")


def log(*a):
    with open(f"{H}/cloud-logs/wr2.log", "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + " ".join(map(str, a)) + "\n")


def running(prefix):
    r = subprocess.run(["pgrep", "-af", f"cloud/cjob.sh {prefix}"], capture_output=True, text=True).stdout
    return [f[3] for f in (l.split() for l in r.splitlines()) if len(f) > 3 and f[2].endswith("cloud/cjob.sh")]


def code(key):
    try:
        return json.load(open(f"{V}/results/cloud/jobs/{key}.json")).get("exit")
    except (OSError, ValueError):
        return None


def pylint_free():
    try:
        d = json.load(open(f"{V}/results/b1c/progress-cloud.json"))["projects"]["pylint"]["done"]
    except (OSError, ValueError, KeyError):
        d = False
    return d and not running("b1c-pylint")


def launch(u, src):
    out = f"{V}/results/cloud/warm_base2/{u['key']}"
    os.makedirs(out, exist_ok=True)
    env = ["WB_ROUND=2", f"WB_OUT={out}", f"WB_TREE={u['key']}", f"WARM_SRC={H}/proviso-warm2/src", f"WARM_SRC_COMMIT={src}",
           f"V26E_TEST_OUT={H}/proviso-work/v2/warm_base2/{u['key']}", f"RESCORE_RESULTS={V}/results"] + \
        ([f"WB_IDS={','.join(u['ids'])}"] if u["ids"] else [])
    subprocess.Popen(["bash", f"{V}/cloud/cjob.sh", u["key"], "8" if u["project"] in BIG else "4", str(CPUS), "audit", "/usr/bin/env", *env,
                      f"{H}/proviso-work/venv-v26/bin/python", "-u", f"{V}/warm_replay.py", u["bench"], u["project"]],
                     stdout=open(f"{H}/cloud-logs/wr2-cjob.log", "a"), stderr=subprocess.STDOUT, start_new_session=True)


def main():
    src = open(f"{H}/proviso-warm2/COMMIT").read().strip()[:12]
    us, tries, frozen, calm = json.load(open(UNITS)), {}, [], 0
    log("start", len(us), "units, src", src)
    while True:
        b, mine = len(running("b1c-")), running("wr2-")
        active = [k for k in mine if k not in frozen]
        over = b + CPUS * len(active) - CORES
        if over > 0 and active:
            for k in active[-math.ceil(over / CPUS):]:
                subprocess.run(["systemctl", "--user", "freeze", f"cj-{k}.service"], capture_output=True)
                frozen.append(k)
                log("freeze", k, "- B1c runs:", b)
        left = []
        for u in us:
            k, c = u["key"], code(u["key"])
            if k in mine or c == 0:
                continue
            if c is not None and tries.get(k, 1) >= 2:
                continue
            left.append(u)
        if not left and not mine:
            bad = [u["key"] for u in us if code(u["key"]) != 0]
            log("REPORT replay units finished;", "all exit 0" if not bad else f"FAILED {bad}")
            break
        room = CORES - b - CPUS * len(active)
        # for cloud/nr_fill.py: NameRTS is handed over only when no replay unit is left to start
        open(f"{H}/cloud-queue/wr2.state", "w").write(f"{len(left)} units {'waiting' if left else 'left'}\n")
        calm = calm + 1 if room >= CPUS else 0
        if calm >= 2:
            if frozen:
                k = frozen.pop(0)
                subprocess.run(["systemctl", "--user", "thaw", f"cj-{k}.service"], capture_output=True)
                log("thaw", k)
            else:
                for u in left:
                    if u["bench"] == "b1" and u["project"] == "pylint" and not pylint_free():
                        continue
                    tries[u["key"]] = tries.get(u["key"], 0) + 1
                    log("start", u["key"], f"(try {tries[u['key']]}; B1c runs {b}, replay units {len(active)})")
                    launch(u, src)
                    break
        time.sleep(30)


if __name__ == "__main__":
    units() if sys.argv[1:] == ["units"] else main()
