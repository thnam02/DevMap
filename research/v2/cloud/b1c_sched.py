"""cloud/b1c_sched.py (user, 2026-12-21; results/B1C_PREREG.md): B1c's plain runs on the cloud. No tool runs.

  up to MAXRUN (8: the machine's physical cores, user 2026-12-21) pair runs at once (waiting for a slot included), each
  its own cloud job (cloud/cjob.sh, unit cj-b1c-<project>-r<rank>-a<n>, kind "audit": cloud/slot.sh keeps 15 GiB free;
  NameRTS starts only after the B1c runs and the warm-base replays and memguard stops it at once for them), each pair
  in its own tree (b1c.py);
  order: the cores of all 12 projects first; an extension run starts only when no core run is waiting to start;
  among projects, the one with the most suite time left per run in flight goes first (the longest suites are spread
  across the slots from the start, so sqlalchemy does not run last and alone);
  suite limit 3,600 s for every project (user, 2026-12-21); a pair whose suite timed out at 3,600 s runs once more
  (key ...-t<n>, B1C_RETRY=1) when at most 3 B1c runs are in flight, and while it runs at most 4 are; rows that timed
  out under the earlier 1,800 s limit are listed as superseded (b1c.mark_superseded) and their pairs run again;
  a run that ends with an error row (harness fault) is retried once, then left out and listed.
The runs in flight are read from the running cloud/cjob.sh processes each round (not kept in memory), so a restart
of this scheduler adopts the runs of the one before. Writes ~/cloud-logs/b1c_sched.log and results/b1c/progress.json
(per project: candidates examined, eligible pairs, breaking pairs; no tool has run). Stops when every walk is complete."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, V)
import b1c as C  # noqa: E402

H = "/home/thnam"
W = f"{H}/proviso-work"
MAXRUN = int(os.environ.get("B1C_MAXRUN", "8"))
RETRY_MAX = 4     # (user, 2026-12-21) a timeout's second run: at most 4 plain runs active
# the interpreter per project: B1's environment (package-set hash checked by b1c.py at every pair)
PY = {p: f"{W}/v2/nrbench-venvs/{p}/bin/python" for p in
      ("loguru", "pvlib", "pylint", "seaborn", "sympy", "xarray", "dask", "sqlalchemy", "sphinx")}
PY["datasette"] = f"{W}/venv-pcpy-datasette/bin/python"     # the PC's Python build (SQLite), as the cloud's B1 checks
PY["pygments"] = PY["sqlglot"] = f"{W}/venv-b1c-86/bin/python"   # B1's 86 packages: without httpx, httpcore
RES = {"sympy": 3, "dask": 4, "xarray": 4, "sqlalchemy": 3, "seaborn": 3}   # memory reserve (GiB) for slot.sh
# B1's mean plain-run time at P (s), for the order only
SUITE = {"datasette": 149, "loguru": 81, "pvlib": 60, "pygments": 20, "pylint": 154, "seaborn": 282, "sqlglot": 77,
         "sympy": 1154, "xarray": 556, "dask": 970, "sqlalchemy": 1284, "sphinx": 102}
LOG = f"{H}/cloud-logs/b1c_sched.log"
KEY = re.compile(r"^b1c-(\w+)-r(\d+)-([at])(\d+)$")


def log(*a):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + " ".join(str(x) for x in a) + "\n")


def inflight():
    """{key: (project, rank, kind)} from the running cloud/cjob.sh processes (waiting for a slot or running)."""
    out = {}
    r = subprocess.run(["pgrep", "-af", "cloud/cjob.sh b1c-"], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        f = line.split()
        if len(f) < 4 or not f[2].endswith("cloud/cjob.sh"):
            continue
        m = KEY.match(f[3])
        if m:
            out[f[3]] = (m.group(1), int(m.group(2)), m.group(3))
    return out


def errors(p):
    n = {}
    for r in C.all_rows(p):
        if r.get("status") == "error":
            n[r["rank"]] = n.get(r["rank"], 0) + 1
    return n


def progress(projects):
    out = {}
    for p in projects:
        if C.cands(p) is None:
            out[p] = {"held": True, "done": False}
            continue
        s = C.state(p)
        rs = C.rows(p)
        n = s["examined"] if s["done"] else s["next"]
        out[p] = {"examined": s["examined"], "eligible": sum(1 for k in range(n) if rs[k]["status"] == "ok"),
                  "core": len(s["core"]), "breaking": s["breaking"], "extension_breaking": len(s["extension"]),
                  "pending_timeout_rerun": C.pending_retry(p), "done": s["done"], "stop": s["stop"]}
    json.dump({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "projects": out,
               "note": "plain runs only; no tool has run"}, open(os.path.join(C.OUT, "progress.json"), "w"), indent=1)
    return out


def launch(p, r, kind, n):
    key = f"b1c-{p}-r{r}-{kind}{n}"
    env = ["B1C_MACHINE=cloud", f"PROVISO_TEST_TIMEOUT={C.LIMIT}"] + (["B1C_RETRY=1"] if kind == "t" else [])
    cmd = ["bash", f"{V}/cloud/cjob.sh", key, str(RES.get(p, 2)), "1", "audit", "/usr/bin/env", *env, PY[p], "-u",
           f"{V}/b1c.py", "pair", p, str(r)]
    # a new session: the run's job wrapper is not tied to this scheduler's terminal (a restart leaves it running)
    subprocess.Popen(cmd, stdout=open(f"{H}/cloud-logs/b1c-cjob.log", "a"), stderr=subprocess.STDOUT,
                     start_new_session=True)
    log(f"start {key} ({'timeout rerun' if kind == 't' else 'run'})")
    return key


def main():
    projects = list(C.START)
    given_up = set()
    seen = set(inflight())
    log("start (adopting", len(seen), "runs in flight);", MAXRUN, "at most")
    while True:
        fl = inflight()
        for k in seen - set(fl):
            log(f"end {k}")
        seen = set(fl)
        for p in projects:
            if C.cands(p) is not None and C.mark_superseded(p):
                log(f"{p}: rows timed out under the earlier limit listed as superseded")
        prog = progress(projects)
        if all(prog[p].get("done") for p in projects) and not fl:
            log("all walks complete")
            break
        running = {}
        for p, r, _ in fl.values():
            running.setdefault(p, []).append(r)
        retry_on = any(k == "t" for _, _, k in fl.values())
        cap = RETRY_MAX if retry_on else MAXRUN
        # a timeout's second run first, when at most RETRY_MAX - 1 runs are in flight
        for p in projects:
            if C.cands(p) is None:
                continue
            for r in C.pending_retry(p):
                if r in running.get(p, []):
                    continue
                if len(fl) <= RETRY_MAX - 1:
                    k = launch(p, r, "t", sum(1 for x in C.all_rows(p) if x["rank"] == r and x.get("timeout_retry")) + 1)
                    fl[k] = (p, r, "t")
                    running.setdefault(p, []).append(r)
                    retry_on, cap = True, RETRY_MAX
        want = {}
        for p in projects:
            if C.cands(p) is None:
                continue
            pend = set(C.pending_retry(p))
            ks = [k for k in C.to_run(p, running.get(p, [])) if (p, k) not in given_up and k not in pend]
            if ks:
                want[p] = (ks, prog[p]["core"] < C.CORE)
        for p, rs in [(p, errors(p)) for p in projects]:
            for r, e in rs.items():
                if e >= 2 and r not in C.rows(p) and (p, r) not in given_up:
                    given_up.add((p, r))
                    log(f"FAULT {p} rank {r}: two error rows; left out (listed)")
        core_waiting = any(c for _, c in want.values())
        free = cap - len(fl)
        while free > 0 and want:
            cand = [(p, ks, c) for p, (ks, c) in want.items() if c or not core_waiting]
            if not cand:
                break

            def left(x):
                p, ks, _ = x
                return SUITE[p] * len(ks) / (1 + len(running.get(p, [])))
            p, ks, c = max(cand, key=left)
            r = ks.pop(0)
            if not ks:
                del want[p]
            # a new key per run of a rank (cloud/cjob.sh runs a key recorded with exit 0 only once)
            k = launch(p, r, "a", sum(1 for x in C.all_rows(p) if x["rank"] == r) + 1)
            fl[k] = (p, r, "a")
            running.setdefault(p, []).append(r)
            free -= 1
        seen = set(fl)
        time.sleep(30)


if __name__ == "__main__":
    main()
