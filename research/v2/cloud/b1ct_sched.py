"""cloud/b1ct_sched.py (user, 2026-12-22; results/B1C_PREREG.md, step 4): the tool runs of B1c's frozen cloud projects.

  - A project is in step 4 when its pair list is frozen (results/b1c/PROJECT/pairs.json) and its go file
    (overnight/b1c-tools.go.d/PROJECT, holding that file's sha256) exists: the go file is written per project, only for
    a frozen list. dask and sympy (the PC's) join when the PC freezes their lists.
  - Round "vt": ValueRTS (proviso-v2.6.2) and testmon (B1C_TOOLS=testmon), through b1c_tools.py, one cloud job per pair
    (cloud/cjob.sh, unit cj-b1ct-PROJECT-rRANK-aN, kind "audit"). First the first two pairs of each project, in the
    list's order (the step-3 estimate; those rows are real step-4 rows); the rest only once ~/cloud-queue/b1ct.all
    exists (made after the estimate: ValueRTS + testmon within 5 days and everything within 10, else the user decides).
  - Placement as the plain runs (cloud/b1c_sched.py's zones): sqlalchemy and xarray on a physical core of their own
    (xarray pinned to one CPU), the others on the shared CPUs, at most ~/cloud-queue/b1c.cap runs (slot.sh reads the
    same file), pylint one at a time; the CPU set is
    given once at the start (B1C_CPU / B1C_CPUS) and never changed while the run runs (b1c_sched.enforce leaves b1ct-
    units alone).
  - A pair is done when tools.jsonl holds a row for it with the round's tools and no error. A run that ends with an
    error row runs once more, then is left out and reported (FAULT line).
  - Writes ~/cloud-queue/b1c.state as the plain scheduler did, so cloud/memguard.sh, slot.sh and nr_fill.py treat the
    tool runs as B1c: NameRTS on the old benchmarks gets only the cores and memory step 4 leaves free (user, 2026-12-22).
  - Progress (results/b1c/progress-tools.json, the log): pairs done per tool, faults, hours. No selection, no comparison
    between tools, no score (B1C_PREREG.md: none until every pair has rows for every tool that runs on it).
  - (user, 2026-12-23; B1C_PREREG.md, amendment of 23 December 2026) dask and sympy (b1c.MOVED) moved here from the PC.
    Before their tools, the plain runs of exactly their listed pairs are redone (b1c.py pair, keys
    b1ct-PROJECT-rRANK-plain-aN; B1's settings: the 1,800 s limit, 12 visible CPUs); these, then their ValueRTS +
    testmon, go before everything else (later rounds included); sqlalchemy and xarray keep their cores. Their tools
    start only with the go file, written once all their plain runs are done and the pairs whose status differs from
    the PC walk are listed in B1C_PREREG.md (b1c.py compare). The PC's tool rows of these projects are superseded
    (tools_superseded.jsonl: machine changed) and never counted.
Log ~/cloud-logs/b1ct_sched.log."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [V, os.path.join(V, "cloud")]
import b1c as C  # noqa: E402
import b1c_sched as S  # noqa: E402

H = "/home/thnam"
GO_DIR = os.path.join(os.environ.get("PROVISO_WORK") or f"{H}/proviso-work/v2", "overnight", "b1c-tools.go.d")
ALL = f"{H}/cloud-queue/b1ct.all"
LOG = f"{H}/cloud-logs/b1ct_sched.log"
KEY = re.compile(r"^b1ct-(\w+)-r(\d+)(?:-(nrek|more|plain))?-a(\d+)$")
# (2026-12-22, user 12:25Z item B) later rounds on pairs whose ValueRTS + testmon row is good, each switched on by a line
# in ~/cloud-queue/b1ct.rounds once its smoke test on a B1 pair has passed: "more" (b1c_more.py: order-in-file and
# pytest-impacted), "nrek" (b1c_tools.py, B1C_ROUND=nrek: NameRTS single-process and EkstaP). A project's later rounds
# start once all its ValueRTS + testmon pairs have been launched; same cap, places and fault rules.
RFILE = f"{H}/cloud-queue/b1ct.rounds"
XR = ("more", "nrek")
NR_NODEPS = {"sqlalchemy", "datasette", "sqlglot", "pygments"}   # as cloud/nriso_cloud.sh: NAMERTS_DEPS unset


def imp_waiting():
    """(user, 2026-12-23 tiers) pytest-impacted jobs (keys imp_*, tier 2) waiting in cloud/slot.sh for a place."""
    import subprocess
    try:
        out = subprocess.run(["pgrep", "-af", "cloud/slot.sh"], capture_output=True, text=True).stdout
    except OSError:
        return 0
    return len({l.split()[-1] for l in out.splitlines() if l.split() and l.split()[-1].startswith("imp_")})


def rounds():
    try:
        return [x for x in open(RFILE).read().split() if x in XR]
    except OSError:
        return []


def init_failed(r):
    """(2026-12-23) a "nrek" row with status ok in which NameRTS or EkstaP did not start ("... init failed"): the
    datasette rows of 22 Dec 20:25Z had it from shared side trees (fixed in b1c_tools.py). Such a row counts as an error
    run: the pair runs once more, and after two it is left out and reported (FAULT line); the row is kept."""
    for sc in ("S", "F"):
        t = (r.get(sc) or {}).get("tools") or {}
        for k in ("namerts", "ekstap"):
            v = t.get(k)
            if isinstance(v, dict) and "init failed" in str(v.get("error") or ""):
                return True
    return False


def x_status(p, vt_start):
    """{round: (done ranks, {rank: error count})} from tools-nrek.jsonl and more.jsonl, rows after the pair's vt row."""
    out = {}
    f = os.path.join(C.OUT, p, "tools-nrek.jsonl")
    d, e = set(), {}
    for r in (map(json.loads, open(f)) if os.path.exists(f) else []):
        if r.get("start", "") < vt_start.get(r.get("rank"), "9"):
            continue
        if r.get("status") == "error" or r.get("error") or init_failed(r):
            e[r["rank"]] = e.get(r["rank"], 0) + 1
        else:
            d.add(r["rank"])
    out["nrek"] = (d, e)
    f = os.path.join(C.OUT, p, "more.jsonl")
    got, e = {}, {}
    # rows before MORE_FIX_T (one shared tree per project, 22 Dec 20:22-20:26Z) are superseded and never count;
    # errors count per run (a run writes up to three rows), so "two error rows" means two runs with an error
    for r in (map(json.loads, open(f)) if os.path.exists(f) else []):
        if r.get("start", "") < max(vt_start.get(r.get("rank"), "9"), MORE_FIX_T):
            continue
        if r.get("error"):
            e.setdefault(r["rank"], set()).add(r.get("run") or r.get("start"))
        else:
            got.setdefault(r["rank"], set()).add((r["tool"], r.get("config")))
    out["more"] = ({k for k, v in got.items() if {("order", None), ("impacted", "default"), ("impacted", "no-dep-files")} <= v},
                   {k: len(v) for k, v in e.items()})
    return out
ROUND = {"name": "vt", "tools": ["testmon"]}
MORE_FIX_T = "2026-12-22T20:35:00Z"   # b1c_more.py: one tree per pair from here; earlier "more" rows superseded
FIRST = 2
MOK = f"{H}/cloud-queue/moved.ok"
# the moved projects' runs share one set of 12 CPUs (cpus_for: 8 physical cores, 4 of them with both threads): at most
# one run per physical core, so that the 1,800 s limit is not met for load
MOVED_MAX = 8
# (user, 2026-12-23 ~11:50Z: load 525 on 32 CPUs is too high for tool runs) at most 4 runs per set, 8 in total; the
# other projects' runs are kept off both sets while a moved project has a run in flight or queued (aim: load under ~64)
MOVED_MAX = 4
# (user, 2026-12-23 ~13:50Z) load above ~80 for 15 minutes -> 6 dask/sympy recordings at once instead of 8:
# cloud/loadwatch.sh writes 3 to this file; the file, when present, sets the per-set limit (running ones are not stopped)
MOVED_MAX_F = f"{H}/cloud-queue/b1c.moved_max"


def moved_max():
    try:
        return max(1, min(MOVED_MAX, int(open(MOVED_MAX_F).read().split()[0])))
    except (OSError, ValueError, IndexError):
        return MOVED_MAX
# (2026-12-23 ~04:2xZ) two such sets: A = physical cores 8-15 (first threads, and the siblings of 8-11), as dask's check;
# B = cores 0-7 the same way, used only while no long run (sqlalchemy, xarray) holds a core of 0-7 and none is queued,
# so that the long suites keep their own cores. Each set takes at most MOVED_MAX runs (one per physical core).
GROUPS = {"A": sorted([S.PHYS[i][0] for i in range(8, 16)] + [S.PHYS[i][1] for i in range(8, 12)]),
          "B": sorted([S.PHYS[i][0] for i in range(0, 8)] + [S.PHYS[i][1] for i in range(0, 4)])}


def group_of(key):
    """the set a moved project's run in flight was given (from its cjob.sh command line)"""
    r = subprocess.run(["pgrep", "-af", f"cloud/cjob.sh {key} "], capture_output=True, text=True).stdout
    m = re.search(r"B1C_CPUS=([0-9,]+)", r)
    cs = set(map(int, m.group(1).split(","))) if m else set()
    return "B" if cs & set(GROUPS["B"]) else "A"


RESERVED_F = f"{H}/cloud-queue/b1ct.reserved_cpus"


def reserved():
    """(user, 2026-12-23 ~15:10Z) CPUs reserved for a run outside the scheduler (the sqlalchemy trial): no run of the
    scheduler is placed on them while the file exists"""
    # (user, 2026-12-23 ~18:40Z) also one file per tier-1 lane run outside the scheduler (RESERVED_F.LANE, e.g. xarray's
    # reruns, cloud/vrlane.sh): the union of all of them
    import glob
    out = set()
    for fn in [RESERVED_F] + sorted(glob.glob(RESERVED_F + ".*")):
        try:
            out |= {int(x) for x in open(fn).read().replace(",", " ").split()}
        except (OSError, ValueError):
            pass
    return out


def lanes():
    """number of tier-1 lanes outside the scheduler that each keep one place of the cap (RESERVED_F.LANE files)"""
    import glob
    return len(glob.glob(RESERVED_F + ".*"))


def off_sets(short, fl, want=()):
    """(user, 2026-12-23) the other projects' CPUs: the shared zone without sets A and B while a moved project has a run
    in flight or queued; never the reserved CPUs"""
    rs = reserved()
    if any(v[0] in C.MOVED for v in fl.values()) or any(q in C.MOVED for q in want):
        ab = set(GROUPS["A"]) | set(GROUPS["B"])
        return [c for c in short if c not in ab and c not in rs]
    return [c for c in short if c not in rs]


def n_other_short(fl, pins):
    return sum(1 for k, v in fl.items() if k not in pins and v[0] not in C.MOVED)


def moved_active(fl, want=()):
    return any(v[0] in C.MOVED for v in fl.values()) or any(q in C.MOVED for q in want)


# (user, 2026-12-23 ~19:00Z) "When dask finishes, give its places to sympy, up to what memory allows with 15 GiB left
# free": a dask/sympy run starts only if MemAvailable less the project's measured peak (b1ct jobs: dask 5.9, sympy 5.0 GiB,
# rounded up) leaves at least 15 GiB. The places themselves are shared by the two (MOVED_MAX per set), so sympy takes
# dask's as dask's queue empties.
MOVED_PEAK_GIB = {"dask": 6, "sympy": 6}


def mem_ok(p):
    try:
        ma = int(next(l for l in open("/proc/meminfo") if l.startswith("MemAvailable")).split()[1]) / 2 ** 20
    except (OSError, StopIteration, ValueError):
        return True
    return ma - MOVED_PEAK_GIB.get(p, 6) >= 15


def moved_room(fl, pins, want=()):
    """the set the next moved project's run goes to, or None"""
    n = {"A": 0, "B": 0}
    for k, v in fl.items():
        if v[0] in C.MOVED:
            n[group_of(k)] += 1
    if n["A"] < moved_max():
        return "A"
    # (2026-12-23 ~15:20Z) a queued long run no longer keeps set B empty: it cannot start while a moved project is
    # active anyway (main), so with xarray reruns queued dask and sympy had set A only (6 runs on the machine, 105 queued)
    b_free = not any(set(S.PHYS[c]) & set(GROUPS["B"]) for c in pins.values())
    return "B" if b_free and n["B"] < moved_max() else None


def cap():
    """~/cloud-queue/b1c.cap, as for the plain runs (cloud/slot.sh reads the same file): 24, or 16 after a latch."""
    try:
        return int(open(S.CAPF).read().split()[0]) - lanes()
    except (OSError, ValueError, IndexError):
        return 16


def log(*a):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + " ".join(map(str, a)) + "\n")


def inflight():
    out = {}
    r = subprocess.run(["pgrep", "-af", "cloud/cjob.sh b1ct-"], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        f = line.split()
        if len(f) < 4 or not f[2].endswith("cloud/cjob.sh"):
            continue
        m = KEY.match(f[3])
        if m:
            out[f[3]] = (m.group(1), int(m.group(2)), "a", m.group(3) or "vt")
    return out


def frozen():
    """{project: ranks in the frozen list's order} for the cloud projects with a frozen list and a valid go file."""
    out = {}
    for p in C.START:
        f = os.path.join(C.OUT, p, "pairs.json")
        go = os.path.join(GO_DIR, p)
        if C.machine_of(p) != "cloud" or not os.path.exists(f) or not os.path.exists(go):
            continue
        if open(go).read().split()[0] != hashlib.sha256(open(f, "rb").read()).hexdigest():
            log(f"FAULT {p}: pairs.json differs from its go file: no tool runs")
            continue
        out[p] = [x["rank"] for x in json.load(open(f))["pairs"]]
    return out


def tool_rows(p):
    f = os.path.join(C.OUT, p, "tools.jsonl")
    if not os.path.exists(f):
        return []
    return [json.loads(x) for x in open(f) if x.strip()]


# (2026-12-22, harness fix warm_check.py 61b3d7b6, deployed 12:46Z) before it, the per-pair check read the CPU quota as raw
# text: "no cpu.max file" and "max 100000" (both: no quota) looked different, so selections deleted their warmed base
# and took a fresh one. A row that started before the fix and whose only differences were cpu_max is superseded (kept,
# listed in results/b1c/PROJECT/tools_superseded.jsonl, which scoring skips) and its pair runs again (B1C_PREREG.md:
# a harness fix applies to all tools, is listed, and the affected rows are rerun for all).
FIX_T = "2026-12-22T12:46:00Z"


def supersede(p):
    f = os.path.join(C.OUT, p, "tools_superseded.jsonl")
    have = {(x["rank"], x["start"]) for x in map(json.loads, open(f))} if os.path.exists(f) else set()
    for r in tool_rows(p):
        w = r.get("warm_base") if isinstance(r.get("warm_base"), dict) else {}
        mm = w.get("mismatches") or []
        end_only_q = r.get("cpu_set_changed") and {k for k in r.get("cpu_set", {})
                                                    if r["cpu_set"].get(k) != (r.get("cpu_set_end") or {}).get(k)} == {"cpu_max"}
        only_q = (mm and all(m.get("differs") == ["cpu_max"] for m in mm)) or (not mm and end_only_q)
        # (2026-12-23) a moved project's rows from the PC: kept, superseded (machine changed), never counted
        if p in C.MOVED and r.get("machine") != C.machine_of(p) and (r["rank"], r["start"]) not in have:
            with open(f, "a") as fh:
                fh.write(json.dumps({"rank": r["rank"], "start": r["start"], "machine": r.get("machine"),
                                     "superseded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                     "why": f"machine changed: written on the {r.get('machine')}; {p} moved to the cloud "
                                            f"(B1C_PREREG.md, amendment of 23 December 2026); never scored"}) + "\n")
            have.add((r["rank"], r["start"]))
            log(f"{p} rank {r['rank']}: PC row of {r['start']} superseded (machine changed)")
            continue
        if r.get("start", "") < FIX_T and only_q and (r["rank"], r["start"]) not in have:
            with open(f, "a") as fh:
                fh.write(json.dumps({"rank": r["rank"], "start": r["start"], "superseded_at": time.strftime(
                    "%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "why": "per-pair check read the CPU quota as raw text (no cpu.max "
                    "file vs max 100000, both no quota); fixed in warm_check.py 61b3d7b6; the pair runs again"}) + "\n")
            have.add((r["rank"], r["start"]))
            log(f"{p} rank {r['rank']}: row of {r['start']} superseded (CPU quota read as raw text); runs again")
    return have


HOLD_F = f"{H}/cloud-queue/b1ct.rerun_hold.json"


def rerun_held(p):
    """(user, 2026-12-23 ~14:50Z) superseded pairs whose rerun waits for the user: {project: [ranks]}; not launched,
    not counted as done; runs in flight finish"""
    try:
        return set(json.load(open(HOLD_F)).get(p) or ())
    except (OSError, ValueError):
        return set()


PERTOOL_F = f"{H}/cloud-queue/b1ct.pertool.json"
NSKIP_F = f"{H}/cloud-queue/b1ct.nrek_skip"


def pertool(p):
    """(user, 2026-12-23 ~15:00Z; B1C_PREREG.md) a flagged pair is rerun only for its flagged tool: {project: {rank:
    B1C_TOOLS}}; "" = ValueRTS only (it always runs), "testmon" = the full row (its ValueRTS entries a by-product).
    The rerun's row counts as the pair's row when its tools_on matches."""
    try:
        return {int(k): v for k, v in (json.load(open(PERTOOL_F)).get(p) or {}).items()}
    except (OSError, ValueError):
        return {}


def status(p, ranks):
    """(done ranks, {rank: error rows}) for this round; superseded rows do not count."""
    done, err = set(), {}
    sup = supersede(p)
    pt = pertool(p)
    for r in tool_rows(p):
        if (r.get("rank"), r.get("start")) in sup or r.get("machine", "cloud") != C.machine_of(p):
            continue
        want_t = sorted(filter(None, pt[r.get("rank")].split(","))) if r.get("rank") in pt else ROUND["tools"]
        if r.get("rank") not in ranks or r.get("tools_on") != want_t and "tools_on" in r:
            continue
        if r.get("status") == "error" or r.get("error"):
            err[r["rank"]] = err.get(r["rank"], 0) + 1
        else:
            done.add(r["rank"])
    return done, err


def cpus_for(p, key, pins, short, grp=None):
    """B1C_CPUS / B1C_CPU for a run: xarray one CPU, sqlalchemy its core, the moved projects 12 CPUs of the shared zone
    (B1's PC: 12 visible; dask sizes its thread pools from them, TOOL_ADJUSTMENTS.md), the others the shared zone."""
    if p == "xarray":
        return f"B1C_CPU={S.long_cpus(p, pins[key])[0]}"
    cs = S.long_cpus(p, pins[key]) if p in S.LONG else (GROUPS[grp or "A"] if p in C.MOVED else short)
    return "B1C_CPUS=" + ",".join(map(str, cs))


def plain_errors(p):
    """{rank: error rows} of a moved project's redone plain runs (cloud rows after the move, not superseded)."""
    n, sup = {}, C.superseded(p)
    for r in C.all_rows(p):
        if r.get("status") == "error" and r.get("machine") == "cloud" and r.get("start", "") >= C.MOVED[p] \
                and (r["rank"], r["start"]) not in sup:
            n[r["rank"]] = n.get(r["rank"], 0) + 1
    return n


def launch_plain(p, r, n, fl):
    key = f"b1ct-{p}-r{r}-plain-a{n}"
    env = ["B1C_MACHINE=cloud", f"PROVISO_TEST_TIMEOUT={C.limit_of(p)}"]
    grp = moved_room(fl, S.zones(fl)[0])
    pins, short, res = S.zones({**fl, key: (p, r, "a")})
    env.append(cpus_for(p, key, pins, short, grp))
    # dask: MALLOC_ARENA_MAX (~/cloud-queue/unit_props/dask, the PC's arena count) reaches pytest only through envpass.py
    cmd = ["bash", f"{V}/cloud/cjob.sh", key, str(S.RES.get(p, 2)), "1", "audit", "/usr/bin/env", *env, S.PY[p], "-u",
           *([f"{V}/cloud/envpass.py"] if p in ("dask", "sqlglot") else []), f"{V}/b1c.py", "pair", p, str(r)]
    subprocess.Popen(cmd, stdout=open(f"{H}/cloud-logs/b1ct-cjob.log", "a"), stderr=subprocess.STDOUT,
                     start_new_session=True)
    log(f"start {key} (plain run redone, B1C_PREREG.md amendment of 23 December 2026)")
    return key


def used(key):
    """(2026-12-23) a key whose job record says exit 0: cloud/cjob.sh never runs it again"""
    try:
        return '"exit": 0,' in open(f"{V}/results/cloud/jobs/{key}.json").read()
    except OSError:
        return False


def launch(p, r, n, fl, x="vt"):
    key = f"b1ct-{p}-r{r}-a{n}" if x == "vt" else f"b1ct-{p}-r{r}-{x}-a{n}"
    # (2026-12-23 11:51Z) after a restart the attempt number starts again at 1; a key used by an earlier run that ended
    # with exit 0 would be skipped by cjob.sh (no row: "two runs without a good row"), so take the next unused one
    while used(key):
        n += 1
        key = f"b1ct-{p}-r{r}-a{n}" if x == "vt" else f"b1ct-{p}-r{r}-{x}-a{n}"
    tl = pertool(p).get(r, ",".join(ROUND["tools"])) if x == "vt" else ",".join(ROUND["tools"])
    env = ["B1C_MACHINE=cloud", f"PROVISO_TEST_TIMEOUT={C.LIMIT}", "B1C_TOOLS=" + tl]
    script = "b1c_tools.py"
    # (user, 2026-12-23 ~11:50Z) ValueRTS's recording starts PROVISO_WORKERS processes (pipeline.WORKERS: os.cpu_count()
    # - 1 when unset, which ignores the run's CPU set: 31 here, 11 on B1's PC with 12 CPUs). B1's value: 11, all rounds.
    wk = ["PROVISO_WORKERS=11"]
    if x == "nrek":
        wr = os.path.realpath(f"{H}/proviso-work/v2")     # NameRTS refuses paths through the /home/thnam link
        env = ["B1C_MACHINE=cloud", f"PROVISO_TEST_TIMEOUT={C.LIMIT}", "B1C_TOOLS=namerts,ekstap", "B1_EKSTAP=1",
               "B1C_ROUND=nrek", f"PROVISO_WORK={wr}", f"NAMERTS_HOME={wr}/NameRTS", "NAMERTS_WORKERS=1"]
        env = (["-u", "NAMERTS_DEPS"] + env) if p in NR_NODEPS else env + [f"NAMERTS_DEPS={wr}/nr-deps-3.13"]
    elif x == "more":
        # no-dep-files on from 22 Dec ~16:10Z (user; smoke test on 10 B1 pairs passed: results/b1c/smoke/nodep-*.json)
        env, script = ["B1C_MACHINE=cloud", "B1C_IMPACTED_CONFIGS=default,no-dep-files"], "b1c_more.py"
    env += wk
    grp = moved_room(fl, S.zones(fl)[0]) if p in C.MOVED else None
    pins, short, res = S.zones({**fl, key: (p, r, "a")})
    if p not in C.MOVED:
        short = off_sets(short, fl)
    env.append(cpus_for(p, key, pins, short, grp))
    # no cloud/envpass.py: b1c_tools.py passes MALLOC_ARENA_MAX on itself (envpass imports pipeline before the tag's src)
    cmd = ["bash", f"{V}/cloud/cjob.sh", key, str(S.RES.get(p, 2)), "1", "audit", "/usr/bin/env", *env, S.PY[p], "-u",
           f"{V}/{script}", "pair", p, str(r)]
    subprocess.Popen(cmd, stdout=open(f"{H}/cloud-logs/b1ct-cjob.log", "a"), stderr=subprocess.STDOUT,
                     start_new_session=True)
    log(f"start {key}")
    return key


def progress(fz):
    out, hours = {}, 0.0
    for p in C.MOVED:
        if os.path.exists(os.path.join(C.OUT, p, "pairs.json")) and p not in fz:
            ranks = C.listed(p)
            out[p] = {"pairs": len(ranks), "plain_redone": len(ranks) - len(C.redo_todo(p, [])),
                      "plain_error_rows": sum(plain_errors(p).values()), "done_valuerts_testmon": 0,
                      "note": "plain runs redone first (amendment of 23 December 2026); tools after the go file"}
    for p, ranks in fz.items():
        f = os.path.join(C.OUT, p, "tools_superseded.jsonl")
        sup = {(x["rank"], x["start"]) for x in map(json.loads, open(f))} if os.path.exists(f) else set()
        rows = [r for r in tool_rows(p) if r.get("rank") in ranks]
        sups = sum(1 for r in rows if (r["rank"], r.get("start")) in sup)
        rows = [r for r in rows if (r["rank"], r.get("start")) not in sup]
        ok = [r for r in rows if r.get("status") != "error" and not r.get("error")]
        h = sum(r.get("secs") or 0 for r in rows) / 3600
        hours += h
        vs = {r["rank"]: r["start"] for r in ok}
        xs = x_status(p, vs)
        out[p] = {"pairs": len(ranks), "done_valuerts_testmon": len({r["rank"] for r in ok}),
                  "error_rows": len(rows) - len(ok), "superseded_rows": sups, "hours": round(h, 2),
                  "done_namerts_ekstap": len(xs["nrek"][0] & set(ranks)), "done_order_impacted": len(xs["more"][0] & set(ranks)),
                  "later_round_error_rows": sum(xs["nrek"][1].values()) + sum(xs["more"][1].values())}
    json.dump({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "round": ROUND, "projects": out,
               "hours": round(hours, 2), "note": "pairs done per tool, faults and hours only; no comparison"},
              open(os.path.join(C.OUT, "progress-tools.json"), "w"), indent=1)
    return out


def main():
    seen = set(inflight())
    given_up = set()
    tries = {}     # (project, rank): launches by this process; two launches without a good row = FAULT (a run that
    # fails before writing any row, e.g. at import, would otherwise be launched again and again)
    log("start (adopting", len(seen), "runs in flight); round", ROUND["name"], ROUND["tools"])
    while True:
        fz = frozen()
        fl = inflight()
        for k in seen - set(fl):
            log(f"end {k}")
        seen = set(fl)
        everything = os.path.exists(ALL)
        want = {}
        running = {}
        xrun = set()
        for p, r, _, x in fl.values():
            running.setdefault(p, []).append(r)
            if x != "vt":
                xrun.add((p, r, x))
        on = rounds()
        xwant = {}
        all_done = True
        # (2026-12-23) the moved projects' redone plain runs: first of all
        pwant = {}
        for p in C.MOVED:
            # the move takes effect per project with ~/cloud-queue/moved.ok/PROJECT (user: sympy at once; dask once its
            # equivalence check on this machine type passes, else it stays on the PC)
            if not os.path.exists(os.path.join(C.OUT, p, "pairs.json")) or not os.path.exists(f"{MOK}/{p}"):
                continue
            if C.mark_superseded(p):      # the PC's plain rows: kept, listed in superseded.jsonl (machine changed)
                log(f"{p}: PC plain rows superseded (machine changed; amendment of 23 December 2026)")
            pe = plain_errors(p)
            for r in C.redo_todo(p, running.get(p, [])):
                if (p, r, "plain") in given_up:
                    continue
                all_done = False
                if pe.get(r, 0) >= 2 or tries.get((p, r, "plain"), 0) >= 2:
                    given_up.add((p, r, "plain"))
                    log(f"FAULT {p} rank {r} plain run redone: two runs without a counted row; left out (listed)")
                    continue
                pwant.setdefault(p, []).append(r)
            if any(x == "plain" for q, _, _, x in fl.values() if q == p):
                all_done = False
        for p, ranks in fz.items():
            done, err = status(p, ranks)
            for r, e in err.items():
                if e >= 2 and r not in done and (p, r) not in given_up:
                    given_up.add((p, r))
                    log(f"FAULT {p} rank {r}: two error rows; left out (listed)")
            for r in ranks:
                if r not in done and tries.get((p, r), 0) >= 2 and (p, r) not in given_up and r not in running.get(p, []):
                    given_up.add((p, r))
                    log(f"FAULT {p} rank {r}: two runs without a good row; left out (listed)")
            todo = [r for r in (ranks if everything else ranks[:FIRST]) if r not in done and (p, r) not in given_up]
            if [r for r in ranks if r not in done and (p, r) not in given_up]:
                all_done = False
            ks = [r for r in todo if r not in running.get(p, []) and r not in rerun_held(p)]
            if p in S.ONE_AT_A_TIME and running.get(p):
                ks = []
            if ks:
                want[p] = ks
            # later rounds: on pairs with a good vt row, once none of this project's vt pairs is left to launch
            # (user, 2026-12-24 ~18:20Z) sqlalchemy's NameRTS round is not run: "NameRTS not run (cost)"; projects in
            # ~/cloud-queue/b1ct.nrek_skip (one per line) get no "nrek" run (runs in flight finish)
            nskip = set(open(NSKIP_F).read().split()) if os.path.exists(NSKIP_F) else set()
            if on and everything:
                vs = {x_["rank"]: x_["start"] for x_ in tool_rows(p) if x_.get("rank") in done and x_.get("status") == "ok"
                      and not x_.get("error")}
                # (2026-12-24 ~13:20Z) held ranks rerun outside the scheduler (cloud/vrlane.sh, ValueRTS only at 11, e.g.
                # sqlalchemy's 56 and xarray's 12): their later rounds (tier 2 "more", tier 3 "nrek") run after the
                # rerun row; before this, such ranks counted as pairs still to launch, so no later round ever started
                # for sqlalchemy or xarray
                hl = rerun_held(p)
                lane = {}
                for x_ in tool_rows(p):
                    if x_.get("rank") in hl and x_.get("rank") not in done and x_.get("tools_on") == [] \
                            and x_.get("status") == "ok" and not x_.get("error"):
                        lane[x_["rank"]] = max(lane.get(x_["rank"], ""), x_["start"])
                vs.update(lane)
                xs = x_status(p, vs)
                for x in on:
                    if x == "nrek" and p in nskip:
                        continue
                    xd, xe = xs[x]
                    for r in sorted(set(done) | set(lane), key=ranks.index):
                        if r in xd or (p, r, x) in given_up:
                            continue
                        all_done = False
                        if xe.get(r, 0) >= 2 or tries.get((p, r, x), 0) >= 2 and (p, r, x) not in xrun:
                            given_up.add((p, r, x))
                            log(f"FAULT {p} rank {r} round {x}: two runs without a good row; left out (listed)")
                            continue
                        if not [q for q in todo if q not in running.get(p, []) and q not in hl]:  # no vt pair left
                            if (p, r, x) not in xrun and not (p in S.ONE_AT_A_TIME and running.get(p)):
                                xwant.setdefault(p, []).append((r, x))
        progress(fz)
        if everything and all_done and not fl and fz and not pwant:
            log("REPORT round", ROUND["name"], "complete on", sorted(fz))
            S.state("0 waiting (step 4 round done)", 0)
            if set(fz) >= {p for p in C.START if C.machine_of(p) == "cloud"}:
                break
        room = cap() - len(fl)
        while room > 0 and pwant:
            pins, short, res = S.zones(fl)
            nshort = len(fl) - len(pins)
            if moved_room(fl, pins, want) is None:
                break
            p = max(pwant, key=lambda q: S.SUITE[q] * len(pwant[q]) / (1 + len(running.get(q, []))))
            r = pwant[p].pop(0)
            if not pwant[p]:
                del pwant[p]
            n = sum(1 for x in C.all_rows(p) if x["rank"] == r and x.get("start", "") >= C.MOVED[p]) + 1
            k = launch_plain(p, r, n, fl)
            tries[(p, r, "plain")] = tries.get((p, r, "plain"), 0) + 1
            fl[k] = (p, r, "a", "plain")
            running.setdefault(p, []).append(r)
            room -= 1
        while room > 0 and want:
            pins, short, res = S.zones(fl)
            nshort = len(fl) - len(pins)
            mroom = moved_room(fl, pins, want)
            # (user, 2026-12-23) the other projects off sets A and B while a moved project has work: their short runs
            # on what is left, one per logical CPU; long runs (a physical core each) wait, every core touching A or B
            ma, so = moved_active(fl, want), off_sets(short, fl, want)
            cand = [p for p in want if ((mroom is not None and mem_ok(p)) if p in C.MOVED else
                                        (len(pins) < S.LONG_MAX and not ma) if S.is_long(p) else
                                        n_other_short(fl, pins) < len(so))]
            if not cand:
                break
            # (2026-12-23) the moved projects first: the last rows the declared test needs
            if any(q in C.MOVED for q in cand):
                cand = [q for q in cand if q in C.MOVED]
            p = max(cand, key=lambda q: S.SUITE[q] * len(want[q]) / (1 + len(running.get(q, []))))
            r = want[p].pop(0)
            if not want[p] or p in S.ONE_AT_A_TIME:
                del want[p]
            n = sum(1 for x in tool_rows(p) if x.get("rank") == r) + 1
            k = launch(p, r, n, fl)
            tries[(p, r)] = tries.get((p, r), 0) + 1
            fl[k] = (p, r, "a", "vt")
            running.setdefault(p, []).append(r)
            room -= 1
        # (user, 2026-12-23: "a lower tier never takes a core or memory a higher tier is waiting for") while a
        # pytest-impacted job (tier 2) waits for a place, no NameRTS/EkstaP run (tier 3) starts and its place is left
        # free; at 16:14Z imp_b1_sphinx_default had waited 50 min while 7 pygments nrek runs started
        iw = imp_waiting()
        if iw:
            for q in list(xwant):
                xwant[q] = [e for e in xwant[q] if e[1] != "nrek"]
                if not xwant[q]:
                    del xwant[q]
            room -= iw
        while room > 0 and xwant:      # later rounds: the places no vt pair could take
            pins, short, res = S.zones(fl)
            nshort = len(fl) - len(pins)
            ma, so = moved_active(fl, want), off_sets(short, fl, want)
            # (2026-12-24 ~09:40Z; user's tier rule of 23 Dec) a moved project's later-round run (NameRTS, tier 3) does
            # not start while a moved project's step-4 pair (tier 1, e.g. sympy's ValueRTS reruns at 11) waits for a
            # moved place: at 09:37Z 15 nrek runs held every moved place and each one ending was refilled by another
            mwait = any(q in C.MOVED and want[q] for q in want)
            cand = [p for p in xwant if not (p in C.MOVED and mwait) and
                    ((len(pins) < S.LONG_MAX and not ma) if S.is_long(p) else n_other_short(fl, pins) < len(so))]
            if not cand:
                break
            # (2026-12-24 ~14:15Z; tier rule of 23 Dec) tier 2 ("more": order-in-file, pytest-impacted) before tier 3
            # ("nrek"), across projects: at 14:14Z xarray's nrek runs held all 8 long places while sqlalchemy's "more"
            # pairs waited for one
            c2 = [q for q in cand if any(e[1] == "more" for e in xwant[q])]
            p = (c2 or cand)[0]
            r, x = xwant[p].pop(next((j for j, e in enumerate(xwant[p]) if e[1] == "more"), 0))
            if not xwant[p] or p in S.ONE_AT_A_TIME:
                del xwant[p]
            n = tries.get((p, r, x), 0) + 1
            k = launch(p, r, n, fl, x)
            tries[(p, r, x)] = n
            fl[k] = (p, r, "a", x)
            running.setdefault(p, []).append(r)
            room -= 1
        pins, short, res = S.zones(fl)
        S.enforce(fl, pins, short, res)
        nshort = len(fl) - len(pins)
        # waiting = pairs held by places (cores) or memory, not by step 4's own cap: at the cap, NameRTS may use the
        # logical CPUs and memory step 4 leaves free (user, 2026-12-22: "NameRTS on the old benchmarks gets only what
        # step 4 leaves free"); memguard stops it the moment step 4 waits or the two pass 32 logical CPUs
        # (22 Dec 21:2xZ) only pairs the place rule would let start now: with every long place taken (LONG_MAX) and
        # only sqlalchemy/xarray left, the queued pairs are held by step 4's own rule, like the cap, and the logical CPUs
        # they cannot use are left free for NameRTS (at 21:14Z 16 of 32 sat idle with "50 waiting")
        held = sum(len(v) for q, v in list(want.items()) + list(pwant.items())
                   if (len(pins) < S.LONG_MAX if S.is_long(q) else nshort < len(short))) if room > 0 else 0
        S.state(f"{held} waiting (step 4; {sum(len(v) for v in want.values())} pairs queued; "
                f"{sum(len(v) for v in pwant.values())} plain runs to redo)", 2 * len(pins) + nshort)
        seen = set(fl)
        time.sleep(30)


if __name__ == "__main__":
    main()
