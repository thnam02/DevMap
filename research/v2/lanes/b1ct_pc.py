"""lanes/b1ct_pc.py (user, 2026-12-22 ~12:25Z, item A; "dask and sympy join when the PC freezes their lists"): B1c step 4
on the PC for dask and sympy: ValueRTS (v2.6.2) and testmon on every pair of the frozen list (b1c_tools.py pair, the
same runner and per-pair check as the cloud's step 4; cloud/b1ct_sched.py).
  A project takes part only with a frozen list (results/b1c/PROJECT/pairs.json) and its go file
  (~/proviso-work/v2/overnight/b1c-tools.go.d/PROJECT, holding that file's sha256): b1c_tools.py checks both again.
  Order: the list's order; the first two pairs of each project first (the step-3 check), then the rest.
  Up to RUNS (default 3) runs at once, each a user unit b1ct-pc-<project>-r<rank>-a<n>; a run starts only with
  MemAvailable >= MEM_GIB (default 6) and C: above 14 GB (under 14: nothing starts, the hold goes to
  ~/proviso-logs/nightwatch.alerts); while ~/proviso-work/v2/overnight/b1c_pc.hold exists nothing starts.
  Timing blocks (a trackf-* unit active): nothing starts and every run in flight is frozen until the block ends; a run
  that was frozen keeps its row but the row is marked paused (results/b1c/pc_paused_tools.jsonl): no PC time enters a
  timing table in any case.
  A pair with two launches and no good row is left out and listed (FAULT line).
The runs in flight are read from the active units each round, so a restart adopts them.
Log ~/proviso-logs/b1ct_pc.log; results/b1c/progress-tools-pc.json (pairs done, faults, hours; no tool comparison)."""
from __future__ import annotations
import hashlib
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
RUNS = int(os.environ.get("B1CT_PC_RUNS", "3"))
MEM_GIB = float(os.environ.get("B1CT_PC_MEM_GIB", "6"))
FIRST = 2
PY = {p: f"{W}/nrbench-venvs/{p}/bin/python" for p in ("dask", "sympy")}
GO_DIR = f"{W}/overnight/b1c-tools.go.d"
LOG = f"{H}/proviso-logs/b1ct_pc.log"
ALERT = f"{H}/proviso-logs/nightwatch.alerts"
PAUSED = os.path.join(C.OUT, "pc_paused_tools.jsonl")
CDISK_GB = 14


def log(*a):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + " ".join(str(x) for x in a) + "\n")


def sh(*a):
    return subprocess.run(list(a), capture_output=True, text=True).stdout


def inflight():
    out = {}
    for line in sh("systemctl", "--user", "list-units", "b1ct-pc-*", "--state=active", "--no-legend",
                   "--plain").splitlines():
        u = line.split()[0].removesuffix(".service")
        p, rest = u[len("b1ct-pc-"):].split("-r", 1)
        out[u] = (p, int(rest.split("-")[0]))
    return out


def timing():
    return bool(sh("systemctl", "--user", "list-units", "trackf-*", "--state=active", "--no-legend").strip())


def mem_gib():
    return int(next(l.split()[1] for l in open("/proc/meminfo") if l.startswith("MemAvailable"))) / 1048576


def frozen_list(p):
    """The list's ranks in order, or None when the list is not frozen or the go file is missing or stale."""
    f = os.path.join(C.OUT, p, "pairs.json")
    go = os.path.join(GO_DIR, p)
    if not (os.path.exists(f) and os.path.exists(go)):
        return None
    if open(go).read().split()[0] != hashlib.sha256(open(f, "rb").read()).hexdigest():
        log(f"FAULT {p}: pairs.json differs from its go file: no tool runs")
        return None
    return [x["rank"] for x in json.load(open(f))["pairs"]]


def tool_rows(p):
    f = os.path.join(C.OUT, p, "tools.jsonl")
    return [json.loads(l) for l in open(f)] if os.path.exists(f) else []


def status(p):
    done, err, hours = set(), {}, 0.0
    for r in tool_rows(p):
        hours += (r.get("secs") or 0) / 3600
        if r.get("status") == "error" or r.get("error"):
            err[r["rank"]] = err.get(r["rank"], 0) + 1
        elif r.get("machine") == "pc":
            done.add(r["rank"])
    return done, err, hours


def launch(p, r, n):
    u = f"b1ct-pc-{p}-r{r}-a{n}"
    subprocess.run(["systemctl", "--user", "reset-failed", u], capture_output=True)
    subprocess.run(["systemd-run", "--user", f"--unit={u}", "-p", f"WorkingDirectory={V}",
                    "-p", f"StandardOutput=append:{H}/proviso-logs/b1ct-pc-units.log",
                    "-p", f"StandardError=append:{H}/proviso-logs/b1ct-pc-units.log",
                    "-E", f"HOME={H}", "-E", f"PATH={H}/.local/bin:/usr/local/bin:/usr/bin:/bin",
                    "-E", f"PROVISO_WORK={W}", "-E", "B1C_MACHINE=pc", "-E", "B1C_TOOLS=testmon",
                    "-E", f"PROVISO_TEST_TIMEOUT={C.PC_LIMIT[p]}", PY[p], "-u", f"{V}/b1c_tools.py", "pair", p, str(r)],
                   check=True, capture_output=True)
    log(f"start {u}")
    return u


def main():
    projects = [p for p in C.START if C.machine_of(p) == "pc"]
    tries, given_up, frozen, held = {}, set(), {}, False
    seen = set(inflight())
    log("start (adopting", len(seen), "runs);", RUNS, "at most; projects", projects)
    while True:
        fl = inflight()
        for u in seen - set(fl):
            log(f"end {u}")
        seen = set(fl)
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
        lists = {p: frozen_list(p) for p in projects}
        running = {}
        for p, r in fl.values():
            running.setdefault(p, []).append(r)
        prog, want = {}, {}
        for p in projects:
            ranks = lists[p]
            if ranks is None:
                prog[p] = {"step4": False}
                continue
            done, err, hours = status(p)
            for r in ranks:
                if r in done or (p, r) in given_up:
                    continue
                if (err.get(r, 0) >= 2 or tries.get((p, r), 0) >= 2) and r not in running.get(p, []):
                    given_up.add((p, r))
                    log(f"FAULT {p} rank {r}: two runs without a good row; left out (listed)")
            todo = [r for r in ranks if r not in done and (p, r) not in given_up and r not in running.get(p, [])]
            first = [r for r in ranks[:FIRST] if r not in done and (p, r) not in given_up]
            # the first two pairs before the rest; the rest once the first two have a row (good or given up)
            want[p] = todo if not first else [r for r in todo if r in first]
            prog[p] = {"step4": True, "pairs": len(ranks), "done_valuerts_testmon": len(done & set(ranks)),
                       "error_rows": sum(err.values()), "left_out": sorted(r for q, r in given_up if q == p),
                       "running": sorted(running.get(p, [])), "hours": round(hours, 2)}
        json.dump({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "projects": prog,
                   "note": "pairs done per tool, faults and hours only; no tool comparison"},
                  open(os.path.join(C.OUT, "progress-tools-pc.json"), "w"), indent=1)
        if all(lists[p] is not None for p in projects) and not fl and not any(want.values()):
            log("step 4 complete on the PC")
            break
        if os.path.exists(f"{W}/overnight/b1c_pc.hold"):
            time.sleep(20)
            continue
        cg = shutil.disk_usage("/mnt/c").free / 1e9
        if cg < CDISK_GB:
            if not held:
                held = True
                msg = f"B1c PC step 4 HOLD: C: has {cg:.1f} GB free, under {CDISK_GB} GB (user rule): no new run starts"
                log(msg)
                open(ALERT, "a").write(time.strftime("%Y-%m-%dT%H:%M:%SZ ") + "NIGHT WATCH: " + msg + "\n")
            time.sleep(60)
            continue
        if held:
            held = False
            log(f"hold lifted: C: {cg:.1f} GB free")
        room = RUNS - len(fl)
        while room > 0 and mem_gib() >= MEM_GIB:
            cand = [p for p in projects if want.get(p)]
            if not cand:
                break
            p = min(cand, key=lambda q: len(running.get(q, [])))
            r = want[p].pop(0)
            tries[(p, r)] = tries.get((p, r), 0) + 1
            u = launch(p, r, tries[(p, r)] + sum(1 for x in tool_rows(p) if x["rank"] == r))
            fl[u] = (p, r)
            running.setdefault(p, []).append(r)
            room -= 1
            time.sleep(10)
        seen = set(fl)
        time.sleep(30)


if __name__ == "__main__":
    main()
