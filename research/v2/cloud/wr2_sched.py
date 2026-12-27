"""cloud/wr2_sched.py (user, 2026-12-21, warm base round 2, evidence c): the full replay of the four benchmarks on the
cloud, on four cores reserved for it (see main). Units: results/warm_base2/units.json (`python wr2_sched.py units` on
the PC, from round 1's rows: long projects in chunks). B1 pylint runs on the PC (its commits' astroid goes into the
environment B1c's pylint runs use here). It must be done before B1c's plain runs are. Each unit once; a failed one is
tried a second time, then left and logged.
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
CPUS = 2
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
        if (b, p) == ("b1", "pylint"):      # on the PC: B1c's pylint runs change the shared environment here
            continue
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


def launch(u, src):
    out = f"{V}/results/cloud/warm_base2/{u['key']}"
    os.makedirs(out, exist_ok=True)
    env = ["WB_ROUND=2", f"WB_OUT={out}", f"WB_TREE={u['key']}", f"WARM_SRC={H}/proviso-warm2/src", f"WARM_SRC_COMMIT={src}",
           f"V26E_TEST_OUT={H}/proviso-work/v2/warm_base2/{u['key']}", f"RESCORE_RESULTS={V}/results"] + \
        ([f"WB_IDS={','.join(u['ids'])}"] if u["ids"] else [])
    subprocess.Popen(["bash", f"{V}/cloud/cjob.sh", u["key"], "8" if u["project"] in BIG else "4", str(CPUS), "audit", "/usr/bin/taskset", "-c", ",".join(cpus()), "/usr/bin/env", *env,
                      f"{H}/proviso-work/venv-v26/bin/python", "-u", f"{V}/warm_replay.py", u["bench"], u["project"]],
                     stdout=open(f"{H}/cloud-logs/wr2-cjob.log", "a"), stderr=subprocess.STDOUT, start_new_session=True)


def cpus():
    """The CPUs reserved for this work (cloud/b1c_sched.py writes them each round)."""
    try:
        return [c for c in open(f"{H}/cloud-queue/wr2.cpus").read().strip().split(",") if c]
    except OSError:
        return []


def main():
    """(user, 2026-12-21 ~18:52Z) four physical cores reserved for this work (~/cloud-queue/wr2.reserve): as many units
    at once as cores reserved. The 18-pair cache check comes first: no unit starts before ~/cloud-queue/wr2.go."""
    src = open(f"{H}/proviso-warm2/COMMIT").read().strip()[:12]
    us, tries, said = json.load(open(UNITS)), {}, None
    log("start", len(us), "units, src", src)
    while True:
        mine = running("wr2-")
        left = [u for u in us if u["key"] not in mine and code(u["key"]) != 0
                and not (code(u["key"]) is not None and tries.get(u["key"], 1) >= 2)]
        done = sum(code(u["key"]) == 0 for u in us)
        with open(f"{H}/cloud-queue/wr2.state", "w") as fh:
            fh.write(f"{len(left)} units {'waiting' if left else 'left'}, {len(mine)} running, {done} of {len(us)} done\n")
        if not left and not mine:
            bad = [u["key"] for u in us if code(u["key"]) != 0]
            if os.path.exists(f"{H}/cloud-queue/wr2.reserve"):
                os.remove(f"{H}/cloud-queue/wr2.reserve")
            log("REPORT replay units finished;", "all exit 0" if not bad else f"FAILED {bad}", "- the four cores go back to B1c")
            break
        if not os.path.exists(f"{H}/cloud-queue/wr2.go"):
            if said is None:
                said = log("waits for the 18-pair cache check (wr2.go)") or 1
        elif left and len(mine) < len(cpus()) // 2:
            u = left[0]
            tries[u["key"]] = tries.get(u["key"], 0) + 1
            log("start", u["key"], f"(try {tries[u['key']]}; {len(mine)} running on {len(cpus()) // 2} reserved cores)")
            launch(u, src)
        time.sleep(30)


if __name__ == "__main__":
    units() if sys.argv[1:] == ["units"] else main()
