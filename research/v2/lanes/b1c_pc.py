"""lanes/b1c_pc.py (user, 2026-12-21 ~13:00Z; results/B1C_PREREG.md, amendment "Machine"): B1c's plain runs on the PC
for dask and sympy (sqlalchemy moved to the cloud, 2026-12-21). No tool runs.

  B1's limits and settings: sqlalchemy 3,600 s, dask and sympy 1,800 s; a timeout is final as in B1;
  up to RUNS (6: the PC's physical cores) runs at once, each a user unit b1c-pc-<project>-r<rank>-a<n> (b1c.py pair),
  each pair in its own tree, deleted when its row is written, outputs compressed (b1c.py);
  order: the cores first; an extension run only when no core run waits; the project with the most suite time left per
  run in flight first;
  a run starts only with 4 GiB free (MemAvailable) and C: above 14 GB; under 14 GB nothing starts, the hold is written
  to ~/proviso-logs/nightwatch.alerts and the user is told;
  timing blocks (a trackf-* unit active): nothing starts and every run in flight is frozen (systemctl freeze) until
  the block ends; a run that was frozen and then timed out is superseded (reason: paused for a timing block) and run
  again (its pause is in results/b1c/pc_paused.jsonl);
  while ~/proviso-work/v2/overnight/b1c_pc.hold exists nothing starts; the runs in flight end (lanes/warm_timing.sh);
  a run that ends with an error row is retried once, then left out and listed.
The runs in flight are read from the active units each round, so a restart adopts them.
Log ~/proviso-logs/b1c_pc.log; results/b1c/progress-pc.json."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, V)
import b1c as C  # noqa: E402

H = os.path.expanduser("~")
W = f"{H}/proviso-work/v2"
RUNS = int(os.environ.get("B1C_PC_RUNS", "6"))
PY = {p: f"{W}/nrbench-venvs/{p}/bin/python" for p in ("sqlalchemy", "dask", "sympy")}
SUITE = {"sympy": 1154, "dask": 970, "sqlalchemy": 1284}
LOG = f"{H}/proviso-logs/b1c_pc.log"
ALERT = f"{H}/proviso-logs/nightwatch.alerts"
PAUSED = os.path.join(C.OUT, "pc_paused.jsonl")
CDISK_GB = 14


def log(*a):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + " ".join(str(x) for x in a) + "\n")


def sh(*a):
    return subprocess.run(list(a), capture_output=True, text=True).stdout


def inflight():
    out = {}
    for line in sh("systemctl", "--user", "list-units", "b1c-pc-*", "--state=active", "--no-legend",
                   "--plain").splitlines():
        u = line.split()[0].removesuffix(".service")
        k = u[len("b1c-pc-"):]
        p, rest = k.split("-r", 1)
        out[u] = (p, int(rest.split("-")[0]))
    return out


def timing():
    return bool(sh("systemctl", "--user", "list-units", "trackf-*", "--state=active", "--no-legend").strip())


def mem_gib():
    return int(next(l.split()[1] for l in open("/proc/meminfo") if l.startswith("MemAvailable"))) / 1048576


def c_free_gb():
    return shutil.disk_usage("/mnt/c").free / 1e9


def launch(p, r):
    n = sum(1 for x in C.all_rows(p) if x["rank"] == r) + 1
    u = f"b1c-pc-{p}-r{r}-a{n}"
    subprocess.run(["systemctl", "--user", "reset-failed", u], capture_output=True)
    subprocess.run(["systemd-run", "--user", f"--unit={u}", "-p", f"WorkingDirectory={V}",
                    "-p", f"StandardOutput=append:{H}/proviso-logs/b1c-pc-units.log",
                    "-p", f"StandardError=append:{H}/proviso-logs/b1c-pc-units.log",
                    "-E", f"HOME={H}", "-E", f"PATH={H}/.local/bin:/usr/local/bin:/usr/bin:/bin",
                    "-E", f"PROVISO_WORK={W}", "-E", "B1C_MACHINE=pc",
                    "-E", f"PROVISO_TEST_TIMEOUT={C.PC_LIMIT[p]}", PY[p], "-u", f"{V}/b1c.py", "pair", p, str(r)],
                   check=True, capture_output=True)
    log(f"start {u}")
    return u


def paused_runs():
    out = []
    if os.path.exists(PAUSED):
        out = [json.loads(l) for l in open(PAUSED)]
    return out


def supersede_paused(projects):
    """A run frozen for a timing block that then timed out: superseded, run again."""
    pz = paused_runs()
    for p in projects:
        sup = C.superseded(p)
        for r in C.all_rows(p):
            if (r["rank"], r["start"]) in sup or r.get("machine") != "pc" or not C.timed_out(r):
                continue
            if any(x["project"] == p and x["rank"] == r["rank"] and x["from"] >= r["start"] for x in pz):
                C.supersede(p, r, "paused for a timing block during the run, then timed out: run again")
                log(f"{p} rank {r['rank']}: timed out after a timing-block pause: superseded, runs again")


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
               "note": "plain runs only; no tool has run"}, open(os.path.join(C.OUT, "progress-pc.json"), "w"), indent=1)
    return out


def main():
    projects = [p for p in C.START if C.machine_of(p) == "pc"]
    given_up, frozen, held = set(), {}, False
    seen = set(inflight())
    log("start (adopting", len(seen), "runs);", RUNS, "at most; projects", projects)
    while True:
        fl = inflight()
        for u in seen - set(fl):
            log(f"end {u}")
        seen = set(fl)
        # timing block: freeze every run, start nothing; thaw after
        if timing():
            for u, (p, r) in fl.items():
                if u not in frozen:
                    subprocess.run(["systemctl", "--user", "freeze", f"{u}.service"], capture_output=True)
                    frozen[u] = (p, r, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
                    log(f"timing block: {u} frozen")
            time.sleep(20)
            continue
        for u, (p, r, t0) in list(frozen.items()):
            subprocess.run(["systemctl", "--user", "thaw", f"{u}.service"], capture_output=True)
            with open(PAUSED, "a") as fh:
                fh.write(json.dumps({"unit": u, "project": p, "rank": r, "from": t0,
                                     "to": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}) + "\n")
            log(f"timing block over: {u} thawed")
            del frozen[u]
        for p in projects:
            if C.mark_superseded(p):
                log(f"{p}: rows superseded (written on the cloud: the project runs on the PC)")
        supersede_paused(projects)
        prog = progress(projects)
        if all(prog[p]["done"] for p in projects) and not fl:
            log("all walks complete")
            break
        for p in projects:
            for r, e in {x["rank"]: sum(1 for y in C.all_rows(p) if y["rank"] == x["rank"] and y.get("status") == "error")
                         for x in C.all_rows(p)}.items():
                if e >= 2 and r not in C.rows(p) and (p, r) not in given_up:
                    given_up.add((p, r))
                    log(f"FAULT {p} rank {r}: two error rows; left out (listed)")
        if os.path.exists(f"{W}/overnight/b1c_pc.hold"):
            time.sleep(20)
            continue
        cg = c_free_gb()
        if cg < CDISK_GB:
            if not held:
                held = True
                msg = f"B1c PC runs HOLD: C: has {cg:.1f} GB free, under {CDISK_GB} GB (user rule): no new run starts"
                log(msg)
                open(ALERT, "a").write(time.strftime("%Y-%m-%dT%H:%M:%SZ ") + "NIGHT WATCH: " + msg + "\n")
            time.sleep(60)
            continue
        if held:
            held = False
            log(f"hold lifted: C: {cg:.1f} GB free")
        running = {}
        for p, r in fl.values():
            running.setdefault(p, []).append(r)
        want = {}
        for p in projects:
            ks = [k for k in C.to_run(p, running.get(p, [])) if (p, k) not in given_up]
            if ks:
                want[p] = (ks, prog[p]["core"] < C.CORE)
        core_waiting = any(c for _, c in want.values())
        room = RUNS - len(fl)
        while room > 0 and want and mem_gib() >= 4:
            cand = [(p, ks, c) for p, (ks, c) in want.items() if c or not core_waiting]
            if not cand:
                break
            p, ks, c = max(cand, key=lambda x: SUITE[x[0]] * len(x[1]) / (1 + len(running.get(x[0], []))))
            r = ks.pop(0)
            if not ks:
                del want[p]
            u = launch(p, r)
            fl[u] = (p, r)
            running.setdefault(p, []).append(r)
            room -= 1
            time.sleep(5)
        seen = set(fl)
        time.sleep(30)


if __name__ == "__main__":
    main()
