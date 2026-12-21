"""cloud/b1c_sched.py (user, 2026-12-21; results/B1C_PREREG.md): B1c's plain runs on the cloud. No tool runs.

  up to MAXRUN (10) pair units at once (waiting for a slot included), each its own cloud job (cloud/cjob.sh, unit
  cj-b1c-<project>-r<rank>, kind "audit": cloud/slot.sh keeps 15 GiB free, NameRTS waits and memguard/loadguard pause
  or requeue NameRTS units for it, the warm-base replays keep their slots), each pair in its own tree (b1c.py);
  order: the cores of all 12 projects first; an extension unit starts only when no core unit is waiting to start;
  among projects, the one with the most suite time left per unit in flight goes first (the longest suites are
  spread across the slots from the start, so sqlalchemy does not run last and alone);
  a unit that ends with an error row (harness fault) is retried once, then left out and listed (the walk then
  stops at that rank: it is reported, not skipped).
Writes ~/cloud-logs/b1c_sched.log and results/b1c/progress.json (per project: candidates examined, eligible pairs,
breaking pairs; no tool has run). Stops when every project's walk is complete."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, V)
import b1c as C  # noqa: E402

H = "/home/thnam"
W = f"{H}/proviso-work"
MAXRUN = int(os.environ.get("B1C_MAXRUN", "10"))
# the interpreter per project: B1's environment (package-set hash checked by b1c.py at every pair)
PY = {p: f"{W}/v2/nrbench-venvs/{p}/bin/python" for p in
      ("loguru", "pvlib", "pylint", "seaborn", "sympy", "xarray", "dask", "sqlalchemy", "sphinx")}
PY["datasette"] = f"{W}/venv-pcpy-datasette/bin/python"     # the PC's Python build (SQLite), as the cloud's B1 checks
PY["pygments"] = PY["sqlglot"] = f"{W}/venv-b1c-86/bin/python"   # B1's 86 packages: without httpx, httpcore
# memory reserve (GiB) for slot.sh, from the suite's size
RES = {"sympy": 3, "dask": 4, "xarray": 4, "sqlalchemy": 3, "seaborn": 3}
LIMIT = {"sqlalchemy": 3600}       # suite limit (s), as B1; others 1800
# B1's mean plain-run time at P (s), for the order only
SUITE = {"datasette": 149, "loguru": 81, "pvlib": 60, "pygments": 20, "pylint": 154, "seaborn": 282, "sqlglot": 77,
         "sympy": 1154, "xarray": 556, "dask": 970, "sqlalchemy": 1284, "sphinx": 102}
LOG = f"{H}/cloud-logs/b1c_sched.log"


def log(*a):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + " ".join(str(x) for x in a) + "\n")


def errors(p):
    n = {}
    f = os.path.join(C.OUT, p, "plain.jsonl")
    if os.path.exists(f):
        for line in open(f):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("status") == "error":
                n[r["rank"]] = n.get(r["rank"], 0) + 1
    return n


def progress(projects):
    out = {}
    for p in projects:
        s = C.state(p)
        rs = C.rows(p)
        n = s["examined"] if s["done"] else s["next"]
        out[p] = {"examined": s["examined"], "eligible": sum(1 for k in range(n) if rs[k]["status"] == "ok"),
                  "core": len(s["core"]), "breaking": s["breaking"], "extension_breaking": len(s["extension"]),
                  "done": s["done"], "stop": s["stop"]}
    json.dump({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "projects": out,
               "note": "plain runs only; no tool has run"}, open(os.path.join(C.OUT, "progress.json"), "w"), indent=1)
    return out


def main():
    projects = list(C.START)
    procs = {}    # key -> (Popen, project, rank)
    given_up = set()
    log("start", MAXRUN, "units at most")
    while True:
        for k, (pr, p, r) in list(procs.items()):
            if pr.poll() is not None:
                del procs[k]
                e = errors(p).get(r, 0)
                if r not in C.rows(p) and e >= 2:
                    given_up.add((p, r))
                    log(f"FAULT {p} rank {r}: two error rows; left out (listed)")
                log(f"end {k} rc {pr.returncode}")
        prog = progress(projects)
        if all(prog[p]["done"] for p in projects) and not procs:
            log("all walks complete")
            break
        running = {}
        for _, p, r in procs.values():
            running.setdefault(p, []).append(r)
        # what each project could start now, core or extension
        want = {}
        for p in projects:
            ks = [k for k in C.to_run(p, running.get(p, [])) if (p, k) not in given_up]
            if ks:
                want[p] = (ks, prog[p]["core"] < C.CORE)
        core_waiting = any(c for _, c in want.values())
        free = MAXRUN - len(procs)
        while free > 0 and want:
            cand = [(p, ks, c) for p, (ks, c) in want.items() if c or not core_waiting]
            if not cand:
                break
            # the most suite time left per unit in flight
            def left(x):
                p, ks, _ = x
                return SUITE[p] * len(ks) / (1 + len(running.get(p, [])))
            p, ks, c = max(cand, key=left)
            r = ks.pop(0)
            if not ks:
                del want[p]
            key = f"b1c-{p}-r{r}-a{errors(p).get(r, 0) + 1}"   # a new key per attempt (cjob.sh runs a key once)
            cmd = ["bash", f"{V}/cloud/cjob.sh", key, str(RES.get(p, 2)), "1", "audit", "/usr/bin/env",
                   "B1C_MACHINE=cloud", f"PROVISO_TEST_TIMEOUT={LIMIT.get(p, 1800)}", PY[p], "-u", f"{V}/b1c.py",
                   "pair", p, str(r)]
            procs[key] = (subprocess.Popen(cmd, stdout=open(f"{H}/cloud-logs/b1c-cjob.log", "a"),
                                           stderr=subprocess.STDOUT), p, r)
            running.setdefault(p, []).append(r)
            free -= 1
            log(f"start {key} ({'core' if c else 'extension'})")
        time.sleep(30)


if __name__ == "__main__":
    main()
