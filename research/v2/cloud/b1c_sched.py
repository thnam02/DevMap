"""cloud/b1c_sched.py (user, 2026-12-21; results/B1C_PREREG.md): B1c's plain runs on the cloud. No tool runs.

  (user, 2026-12-21 ~13:00Z) the cloud projects only (dask, sympy run on the PC: lanes/b1c_pc.py; sqlalchemy moved here ~17:45Z);
  replays plus B1c runs together use at most 16 busy cores (c2d-standard-32's physical cores; the replays' CPUs
  measured from their cgroups, each B1c run counted as one), the replays first (no B1c run starts while a replay
  waits); xarray runs pinned to one CPU each; the others see 12 CPUs, as on B1's PC;
  up to that many pair runs at once (waiting for a slot included), each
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
# (user, 2026-12-21 ~16:35Z) c2d-standard-32: replays plus B1c runs together use at most 16 busy cores (the physical
# cores; 8 on the earlier n2d machine)
CORES = int(os.environ.get("B1C_CORES", "16"))


def physical():
    """One CPU number per physical core, and each core's CPUs."""
    seen = {}
    for c in range(os.cpu_count()):
        s = open(f"/sys/devices/system/cpu/cpu{c}/topology/thread_siblings_list").read().strip()
        seen.setdefault(s, []).append(c)
    return sorted(seen.values())


PHYS = physical()
CORES = min(CORES, len(PHYS))
CG = f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service/app.slice"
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


_last = {}


def replay_cpus():
    """CPUs the warm-base replays (cj-wb-*) used since the last call (cgroup cpu.stat), rounded up."""
    import glob
    import math
    now, tot = time.time(), 0.0
    for d in glob.glob(f"{CG}/cj-wb-*.service"):
        try:
            u = int(next(l.split()[1] for l in open(f"{d}/cpu.stat") if l.startswith("usage_usec")))
        except (OSError, StopIteration):
            continue
        if d in _last:
            t0, u0 = _last[d]
            tot += (u - u0) / 1e6 / max(1.0, now - t0)
        _last[d] = (now, u)
    return math.ceil(tot - 0.2)


def replay_waiting():
    r = subprocess.run(["pgrep", "-af", "cloud/slot.sh [0-9]+ [0-9]+ [a-z]+ wb-"], capture_output=True, text=True)
    return any(len(l.split()) > 2 and l.split()[2].endswith("cloud/slot.sh") for l in r.stdout.splitlines())


# (user, 2026-12-21 ~18:52Z) placement. Each sqlalchemy and xarray run has a physical core to itself, both threads
# reserved (sqlalchemy may use both, xarray one, as B1's setting); at most LONG_MAX of them, so that with 24 runs the
# 16 short ones have one logical processor each of the other 8 cores. Four cores are reserved for the warm-base round-2
# work (units cj-wr2-*, cj-wp2-*) while ~/cloud-queue/wr2.reserve exists, taken from the short runs' share. Everything
# else of this user (short runs, NameRTS, the schedulers) is kept off the long runs' cores. No cpuset controller is
# delegated here, so the placement is by affinity, applied to every process of a unit in every round (30 s) and to the
# runs in flight when it began (listed in results/b1c/repinned.jsonl). While more than LONG_MAX long runs from before
# are in flight, the reserve and the short runs share what is left (at least one core for the short runs).
LONG_MAX, RESERVE = 8, 4
PINF, RESF, WRC = f"{H}/cloud-queue/pins.json", f"{H}/cloud-queue/wr2.reserve", f"{H}/cloud-queue/wr2.cpus"


def zones(fl):
    """({long key: core index}, short runs' CPUs, reserve's CPUs)"""
    try:
        old = json.load(open(PINF))
    except (OSError, ValueError):
        old = {}
    pins = {k: c for k, c in old.items() if k in fl}
    # (user, 22 Dec 04:45Z) a timeout's second run also gets a physical core of its own, both threads reserved
    for k in sorted(k for k, v in fl.items() if (v[0] in LONG or v[2] == "t") and k not in pins):
        r = subprocess.run(["pgrep", "-af", f"cloud/cjob.sh {k} "], capture_output=True, text=True).stdout
        m = re.search(r"B1C_CPU=(\d+)", r)
        want = next((i for i, c in enumerate(PHYS) if m and int(m.group(1)) in c), None)
        free = [i for i in range(len(PHYS)) if i not in pins.values()]
        if free:
            pins[k] = want if want in free else free[0]
    json.dump(pins, open(PINF + ".new", "w"))
    os.replace(PINF + ".new", PINF)
    free = [i for i in range(len(PHYS)) if i not in pins.values()]
    n = max(0, min(RESERVE, len(free) - 1)) if os.path.exists(RESF) else 0
    res, short = free[len(free) - n:], free[:len(free) - n]
    if len(pins) < LONG_MAX:      # the next long run's core is kept free only for the moment it starts
        short = short or free
    cpus = lambda ix: sorted(c for i in ix for c in PHYS[i])  # noqa: E731
    open(WRC + ".new", "w").write(",".join(map(str, cpus(res))) + "\n")
    os.replace(WRC + ".new", WRC)
    return pins, cpus(short), cpus(res)


def long_cpus(p, core):
    return [PHYS[core][0]] if p == "xarray" else list(PHYS[core])


def enforce(fl, pins, short, res):
    """Every process of this user on its CPUs."""
    import glob
    inside = set()
    for d in glob.glob(f"{CG}/cj-*.service"):
        key = os.path.basename(d)[3:-8]
        if key.startswith("b1ct-"):
            # (user, 2026-12-22) a step-4 tool run keeps the CPU set it started with: never re-pinned while it runs
            # (recording and every selection must see the same CPUs; warm_check.py, b1c_tools.py)
            try:
                inside.update(open(f"{d}/cgroup.procs").read().split())
            except OSError:
                pass
            continue
        want = set(long_cpus(fl[key][0], pins[key])) if key in pins and key in fl else \
            set(res or short) if key.startswith(("wr2-", "wp2-")) else set(short)
        was = None
        try:
            pids = open(f"{d}/cgroup.procs").read().split()
        except OSError:
            continue
        for pid in pids:
            inside.add(pid)
            was = repin(pid, want) or was
        if was and key.startswith("b1c-"):
            with open(os.path.join(C.OUT, "repinned.jsonl"), "a") as fh:
                fh.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "key": key,
                                     "cpus_before": was, "cpus": sorted(want)}) + "\n")
    rest = set(short) | set(res)
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            if pid not in inside and os.stat(f"/proc/{pid}").st_uid == os.getuid() and "/cj-" not in open(f"/proc/{pid}/cgroup").read():
                repin(pid, rest)
        except OSError:
            pass


def repin(pid, want):
    was = None
    try:
        for t in os.listdir(f"/proc/{pid}/task"):
            now = os.sched_getaffinity(int(t))
            if now != want:
                os.sched_setaffinity(int(t), want)
                was = sorted(now)
    except OSError:
        pass
    return was


ONE_AT_A_TIME = {"pylint"}
# (user, 2026-12-21 ~18:40Z) short-suite projects (median base suite on this machine under 300 s) may bring the B1c runs
# to 24 processes machine-wide; long-suite projects (xarray, sqlalchemy, any at 300 s or more) keep to 16 processes among
# themselves. If any suite of a run that started or was in flight after the change reaches half its limit, back to 16
# for all (CAP16 file: stays until removed by hand); runs in flight finish, none is stopped.
CAP_HIGH = 24
LONG = {"xarray", "sqlalchemy"}
CAPF, CAP16 = f"{H}/cloud-queue/b1c.cap", f"{H}/cloud-queue/b1c.cap16"
CAP_SINCE = "2026-12-22T02:58"   # suites that ended after this count for the way back
# (user, 2026-12-22) "back to 24, with the long suites protected": the latch of 22:04Z (sqlglot rank 25, a hang: its second
# run took 4 minutes; rank 32 the same at 01:25Z) lifted; only suites from now on count for the way back


def is_long(p):
    return p in LONG


def line_of(p, limit):
    """(user, 2026-12-21 ~18:52Z) the suite time that brings the cap back to 16: sqlalchemy 2,700 s, others half the limit."""
    return 0.75 * limit if p == "sqlalchemy" else limit / 2


def near_limit(fl):
    """The first suite at or past half its limit: in a row that ended after CAP_SINCE, or running now (time since the
    run's last finished suite; the first suite's time includes making the tree)."""
    for p in {v[0] for v in fl.values()} | LONG:
        for r in C.all_rows(p):
            limit = r.get("suite_limit_s") or C.LIMIT
            half = line_of(p, limit)
            if r["status"] == "error" or time.strftime("%Y-%m-%dT%H:%M", time.gmtime(
                    time.mktime(time.strptime(r["start"], "%Y-%m-%dT%H:%M:%SZ")) - time.timezone + (r.get("secs") or 0))) < CAP_SINCE:
                continue
            for w, s in (("base", r.get("base_s")), ("S", (r.get("S") or {}).get("run_s")), ("F", (r.get("F") or {}).get("run_s"))):
                if s and s >= half:
                    return f"{p} rank {r['rank']} {w}: {s:.0f} s of {limit}"
            if C.timed_out(r):
                return f"{p} rank {r['rank']}: timed out"
    for key, (p, rank, _) in fl.items():
        r = subprocess.run(["systemctl", "--user", "show", "-p", "ActiveEnterTimestamp", "--value", f"cj-{key}.service"],
                           capture_output=True, text=True).stdout.strip()
        if not r:
            continue
        t = time.mktime(time.strptime(" ".join(r.split()[1:3]), "%Y-%m-%d %H:%M:%S"))
        cs = C.cands(p)
        d = os.path.join(W, "v2", p, "b1c", cs[rank]["id"][:12])
        done = [os.path.getmtime(os.path.join(d, f"{w}_outcomes.json")) for w in ("base", "S", "F")
                if os.path.exists(os.path.join(d, f"{w}_outcomes.json"))]
        run = time.time() - max([t] + done)
        if len(done) < 3 and run >= line_of(p, C.LIMIT):
            return f"{key}: the suite running now is at {run:.0f} s of {C.LIMIT}"
    return None


def cap(fl):
    if not os.path.exists(CAP16):
        why = near_limit(fl)
        if why:
            open(CAP16, "w").write(why + "\n")
            log("CAP 16 again (user's rule: a suite past half its limit, sqlalchemy past 2,700 s):", why)
    n = CORES if os.path.exists(CAP16) else CAP_HIGH
    open(CAPF + ".new", "w").write(f"{n}\n")
    os.replace(CAPF + ".new", CAPF)
    return n




def errors(p):
    n = {}
    sup = C.superseded(p)
    for r in C.all_rows(p):
        if r.get("status") == "error" and (r["rank"], r["start"]) not in sup:
            n[r["rank"]] = n.get(r["rank"], 0) + 1
    return n


def progress(projects, fname="progress-cloud.json"):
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
               "note": "plain runs only; no tool has run"}, open(os.path.join(C.OUT, fname), "w"), indent=1)
    return out


def launch(p, r, kind, n, fl):
    key = f"b1c-{p}-r{r}-{kind}{n}"
    env = ["B1C_MACHINE=cloud", f"PROVISO_TEST_TIMEOUT={C.LIMIT}"] + (["B1C_RETRY=1"] if kind == "t" else [])
    pins, short, res = zones({**fl, key: (p, r, kind)})
    enforce(fl, pins, short, res)      # a new long run's core is cleared first
    if p == "xarray":
        env.append(f"B1C_CPU={long_cpus(p, pins[key])[0]}")
    else:
        env.append("B1C_CPUS=" + ",".join(map(str, long_cpus(p, pins[key]) if p in LONG or kind == "t" else short)))
    cmd = ["bash", f"{V}/cloud/cjob.sh", key, str(RES.get(p, 2)), "1", "audit", "/usr/bin/env", *env, PY[p], "-u",
           # sqlglot: MALLOC_ARENA_MAX (~/cloud-queue/unit_props/sqlglot) reaches pytest only through envpass.py
           *([f"{V}/cloud/envpass.py"] if p == "sqlglot" else []), f"{V}/b1c.py", "pair", p, str(r)]
    # a new session: the run's job wrapper is not tied to this scheduler's terminal (a restart leaves it running)
    subprocess.Popen(cmd, stdout=open(f"{H}/cloud-logs/b1c-cjob.log", "a"), stderr=subprocess.STDOUT,
                     start_new_session=True)
    log(f"start {key} ({'timeout rerun' if kind == 't' else 'run'})")
    return key


def state(waiting, cpus):
    """~/cloud-queue/b1c.state: "N waiting ... cpus C" (first field: B1c candidates waiting for a place)."""
    open(f"{H}/cloud-queue/b1c.state.new", "w").write(f"{waiting} cpus {cpus}\n")
    os.replace(f"{H}/cloud-queue/b1c.state.new", f"{H}/cloud-queue/b1c.state")


def main():
    projects = [p for p in C.START if C.machine_of(p) == "cloud"]
    given_up = set()
    seen = set(inflight())
    log("start (adopting", len(seen), "runs in flight); cloud projects", projects, f"; at most {CORES} busy cores with "
        "the replays, the replays first")
    replay_cpus()
    while True:
        time.sleep(30)
        fl = inflight()
        for k in seen - set(fl):
            log(f"end {k}")
        seen = set(fl)
        mine = {k: v for k, v in fl.items() if v[0] in projects}
        for p in C.START:
            if C.cands(p) is not None and C.mark_superseded(p):
                log(f"{p}: rows superseded (other machine, or timed out under the earlier limit)")
        prog = progress(projects)
        if all(prog[p].get("done") for p in projects) and not mine:
            log("all walks complete")
            break
        for p, rs in [(p, errors(p)) for p in projects]:
            for r, e in rs.items():
                if e >= 2 and r not in C.rows(p) and (p, r) not in given_up:
                    given_up.add((p, r))
                    log(f"FAULT {p} rank {r}: two error rows; left out (listed)")
        running = {}
        for p, r, _ in fl.values():
            running.setdefault(p, []).append(r)
        # room: CORES busy cores less the replays' CPUs less the B1c runs in flight (each one process, waiting included);
        # nothing starts while a replay waits for a slot (the replays first)
        rc = replay_cpus()
        top = cap(fl)
        room = top - rc - len(fl)   # every B1c run in flight, also those of the projects now on the PC
        if replay_waiting():
            room = 0
        pend = [(p, r) for p in projects if C.cands(p) is not None for r in C.pending_retry(p)
                if r not in running.get(p, [])]
        if pend:
            # (user, 22 Dec 04:45Z; B1C_PREREG.md) a timeout's second run starts at once on a physical core of its own,
            # both threads reserved, instead of waiting for the machine to be nearly idle (the rule of 21 Dec, under
            # which the earlier second runs ran). No new run starts while one waits for a core; one core stays with
            # the short runs in flight.
            pins, short, res = zones(fl)
            nshort = len(fl) - len(pins)
            free = len(PHYS) - len(pins)
            if free >= (2 if nshort else 1):
                p, r = pend[0]
                k = launch(p, r, "t", sum(1 for x in C.all_rows(p) if x["rank"] == r and x.get("timeout_retry")) + 1, fl)
                fl[k] = mine[k] = (p, r, "t")
                running.setdefault(p, []).append(r)
                room = top - rc - len(fl)
                if replay_waiting():
                    room = 0
            else:
                seen = set(fl)
                state(f"{len(pend)} waiting (a timeout's second run waits for a core of its own)", 2 * CORES)
                continue
        want = {}
        for p in projects:
            if C.cands(p) is None:
                continue
            ks = [k for k in C.to_run(p, running.get(p, [])) if (p, k) not in given_up]
            # (fix, 2026-12-21) pylint: B1's harness installs each commit's pinned astroid into the shared
            # environment, so two pylint runs at once would change the environment under each other: one at a time
            if p in ONE_AT_A_TIME and running.get(p):
                ks = []
            if ks:
                want[p] = (ks, prog[p]["core"] < C.CORE)
        while room > 0 and want:
            # the long and the short runs have places of their own; in each, the cores of the projects before extensions
            pins, short, res = zones(fl)
            nshort = len(fl) - len(pins)
            # (19:16Z) when no short run waits, a further long run may take a whole core the short runs in flight do not
            # need (one core is always left): otherwise cores stand empty while only long suites are left
            spare = not any(not is_long(q) for q in want) and len(short) - 2 >= max(nshort, 2)
            cand = [(p, ks, c) for p, (ks, c) in want.items()
                    if (c or not any(c2 for q, (_, c2) in want.items() if is_long(q) == is_long(p))) and
                    (len(pins) < LONG_MAX or spare if is_long(p) else nshort < len(short))]
            if not cand:
                break

            def left(x):
                p, ks, _ = x
                return SUITE[p] * len(ks) / (1 + len(running.get(p, [])))
            p, ks, c = max(cand, key=left)
            r = ks.pop(0)
            if not ks:
                del want[p]
            k = launch(p, r, "a", sum(1 for x in C.all_rows(p) if x["rank"] == r) + 1, fl)
            fl[k] = mine[k] = (p, r, "a")
            running.setdefault(p, []).append(r)
            room -= 1
        pins, short, res = zones(fl)
        enforce(fl, pins, short, res)
        # for cloud/slot.sh, memguard.sh, nr_fill.py (user, 2026-12-22: "idle cores go to NameRTS, stopped when B1c
        # waits"): the candidates that wait for a place (no room, or every place of their kind taken), and the logical
        # CPUs B1c's runs hold (a long run both threads of its core, a short run one); NameRTS uses the rest of the 32
        nshort = len(fl) - len(pins)
        full = {True: len(pins) >= LONG_MAX, False: nshort >= len(short)}
        state(f"{sum(len(ks) for p, (ks, _) in want.items() if room <= 0 or full[is_long(p)])} waiting "
              f"({sum(len(ks) for ks, _ in want.values())} candidates left)", 2 * len(pins) + nshort)
        seen = set(fl)


if __name__ == "__main__":
    main()
