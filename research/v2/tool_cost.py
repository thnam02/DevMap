"""TOOL_COST (user, 2026-12-03): what each tool costs per B1 project, in time and in memory.

Times are not measured again: medians per project over the B1 rows (status ok, scenario S), from the fields the rows
already have. A row with a timing note (timing_note: run beside diagnostics; timing_unusable: side slice or a stalled
recording) is left out of every median and counted. NameRTS's and EkstaP's set-up and selection times also leave out
the rows where that tool's own pytest run was interrupted at collection (did_not_run: it ran no test), counted apart.

Memory is measured once per project, on its first ok B1 pair (lowest rank), scenario S, with Proviso v2.5.1 (run from
the worktree at proviso-v2.5.1). Each step runs in a fresh process (`step`), started by the driver (`measure`), which
runs inside a systemd unit of its own and samples the unit's processes (cgroup.procs, every 0.5 s) while the step
runs. Peak = the sum of their proportional set size (PSS: a page shared by n processes counts 1/n each), or the
largest single process's own peak resident memory if higher (the step's getrusage maxima, self and children, and the
sampled maximum). Kept beside it: the unit's memory without page cache (cgroup anon + shmem, the driver's own taken
off), the unit's exact peak with page cache (cgroup memory.peak, reset per step), and the RSS sum (which counts a page
shared by n forked processes n times: loguru's plain run, 103 processes, had an RSS sum of 7,547 MB and a PSS sum of
344 MB, so the RSS sum is not reported). Steps, in order (trees and work folder of their own, so no map, database or cache of B1 is
reused):
  plain        the plain suite run at P (the baseline)
  vr_record    ValueRTS's recording at P, B1's 4 recording processes (TOOL_COST_RECORD_PROCS)
  tm_record    testmon's recording at P
  vr_select    ValueRTS's selection in S, one call (cold: it takes the new commit's import-time snapshot); the map is
               loaded in the step (memory before and after the load is kept)
  tm_select    testmon's selection in S
  nr_init / nr_select    NameRTS's set-up at P and selection in S (its own tree, as B1)
  ek_init / ek_select    EkstaP's, the same
  tdad_index / tdad_select    TDAD's index at P and selection (its tree stays at P; it gets S's changed files, as B1)
The recording is not registered with the stall watchdog (recwatch), so it writes nothing to results/stalls. Temporary
files go to a folder under /tmp (datasette's B1 runs used /dev/shm, whose pages would count against the unit's limit).
A tool B1 does not run on a project (TDAD on sympy) is not run here either; the reason is kept.

A step killed at the unit's memory limit (the side lane's 2 GB) is not retried there: the project stops and is marked
for the main slice (status "killed"), where it is measured again with no limit below the guard.

Usage:
  python research/v2/tool_cost.py measure PROJECT [--where TEXT]   # in a unit of its own; results/toolcost/PROJECT.json
  python research/v2/tool_cost.py step PROJECT STEP OUT            # internal: one step in a fresh process
  python research/v2/tool_cost.py write                            # results/TOOL_COST.md
  python research/v2/tool_cost.py status                           # one line per project"""
from __future__ import annotations

import glob
import json
import os
import resource
import shutil
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
B1RES = os.path.join(RES, "b1")
OUTD = os.path.join(RES, "toolcost")
DOC = os.path.join(RES, "TOOL_COST.md")
LOG = os.path.expanduser("~/proviso-logs/toolcost.log")
RECORD_PROCS = int(os.environ.get("TOOL_COST_RECORD_PROCS", "4"))
SIDE = ["sqlglot", "pygments", "datasette", "loguru", "pvlib", "seaborn", "pylint", "sphinx"]
MAIN = ["sqlalchemy", "xarray", "dask", "sympy"]
STEPS = [   # (step, tree, state of that tree when the step starts)
    ("plain", "main", "P"), ("vr_record", "main", "P"), ("tm_record", "main", "P"),
    ("vr_select", "main", "S"), ("tm_select", "main", "S"),
    ("nr_init", "nr", "P"), ("nr_select", "nr", "S"),
    ("ek_init", "ek", "P"), ("ek_select", "ek", "S"),
    ("tdad_index", "tdad", "P"), ("tdad_select", "tdad", "P"),
]
SETUP_OF = {"vr_select": "vr_record", "tm_select": "tm_record", "nr_select": "nr_init", "ek_select": "ek_init",
            "tdad_select": "tdad_index"}
PAGE = os.sysconf("SC_PAGE_SIZE")


def log(*a):
    line = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " tool_cost: " + " ".join(str(x) for x in a)
    print(line, flush=True)
    try:
        with open(LOG, "a") as fh:
            fh.write(line + "\n")
    except OSError:
        pass


def _rows(project):
    out = []
    for f in sorted(glob.glob(os.path.join(B1RES, project, "rows.w*.jsonl"))):
        for line in open(f):
            if line.strip():
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def first_ok(project):
    ok = [r for r in _rows(project) if r.get("status") == "ok"]
    return min(ok, key=lambda r: (r.get("rank", 10 ** 9), r["id"])) if ok else None


# ------------------------------------------------------------------------------------------- the step (fresh process)

def _rss_mb():
    try:
        return int(open("/proc/self/statm").read().split()[1]) * PAGE // 1048576
    except (OSError, ValueError, IndexError):
        return None


def _setup(project):
    import b1
    b1.use(project)
    return b1


def run_step(project, step, out):
    os.environ.setdefault("PROVISO_TEST_TIMEOUT", "1800")
    b1 = _setup(project)
    PL = b1.PL
    st = json.load(open(os.path.join(os.path.dirname(out), "state.json")))
    p, c, D, trees = st["parent"], st["id"], st["dir"], st["trees"]
    b1.use_targets(trees["main"])
    import recwatch as RW   # the stall watchdog is not told about this recording (nothing goes to results/stalls)
    RW.begin = lambda o, attempt: f"toolcost-{os.getpid()}"
    info = {}
    before = _rss_mb()
    if step == "plain":
        o = PL.run_tests(trees["main"], os.path.join(D, "plain_outcomes.json"))
        info = {"tests": len(o), "failing": len(PL.failing(o))}
    elif step == "vr_record":
        cov = b1.covmap_at(trees["main"], os.path.join(D, "covmap.json"), p, RECORD_PROCS)
        info = {"processes": RECORD_PROCS, "map_tests": sum(1 for k in cov if not k.startswith("__")),
                "map_mb": round(os.path.getsize(os.path.join(D, "covmap.json")) / 1048576, 1)}
    elif step == "tm_record":
        db = PL.testmon(trees["main"], os.path.join(D, "testmondata"))
        info = {"recorded": bool(db)}
    elif step == "vr_select":
        cov = PL.jload(os.path.join(D, "covmap.json"))
        info["rss_after_map_load_mb"] = _rss_mb()
        sel, why = b1.I.selection(trees["main"], cov, PL.PY)
        info.update({"full": sel is None, "selected": None if sel is None else len(sel), "reason": why.get("reason")})
    elif step == "tm_select":
        got = PL.testmon_select(trees["main"], os.path.join(D, "testmondata"))
        info = {"selected": len(got)}
    elif step == "nr_init":
        PL.nrinit(trees["nr"], os.path.join(D, "nr-cache"))
        dnr = b1.tool_run_interrupted(trees["nr"], st["started"].get(step, time.time()))
        info = {"did_not_run": dnr} if dnr else {}
    elif step == "nr_select":
        got = PL.namerts("select", trees["nr"], os.path.join(D, "nr-cache"))
        info = {"files": len(set(got))}
    elif step == "ek_init":
        b1.ekstap("init", trees["ek"], os.path.join(D, "ek-cache"))
        dnr = b1.tool_run_interrupted(trees["ek"], st["started"].get(step, time.time()))
        info = {"did_not_run": dnr} if dnr else {}
    elif step == "ek_select":
        got = b1.ekstap("select", trees["ek"], os.path.join(D, "ek-cache"))
        info = {"files": len(set(got))}
    elif step == "tdad_index":
        import tdad_select as T
        T.index(trees["tdad"])
    elif step == "tdad_select":
        import tdad_select as T
        got = T.select(trees["tdad"], st["changed_src"], 50)
        info = {"selected": len(got)}
    else:
        raise SystemExit(f"unknown step {step}")
    me = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    kids = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024
    json.dump({"ok": True, "harness_rss_mb": before, "maxrss_self_mb": me, "maxrss_children_mb": kids, **info},
              open(out, "w"))


# ------------------------------------------------------------------------------------------- the driver

def _cgroup():
    for line in open("/proc/self/cgroup"):
        if line.startswith("0::"):
            return "/sys/fs/cgroup" + line.strip()[3:]
    return None


def _oom_kills(cg):
    try:
        for line in open(os.path.join(cg, "memory.events")):
            if line.startswith("oom_kill "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _limit_mb(cg):
    try:
        v = open(os.path.join(cg, "memory.max")).read().strip()
        return None if v == "max" else int(v) // 1048576
    except OSError:
        return None


def _anon_mb(cg):
    """The unit's memory without page cache (anon + shmem of its cgroup), MB."""
    try:
        v = {k: int(x) for k, x in (l.split() for l in open(os.path.join(cg, "memory.stat"))) if k in ("anon", "shmem")}
        return (v.get("anon", 0) + v.get("shmem", 0)) // 1048576
    except (OSError, ValueError):
        return 0


def _sample(cg, skip):
    """(RSS sum MB, PSS sum MB, largest single RSS MB, number of processes) of the unit's processes but skip. The RSS
    sum counts a page shared by n processes n times (forked pytest workers share most of theirs); the PSS sum does
    not (1/n each)."""
    try:
        pids = [int(x) for x in open(os.path.join(cg, "cgroup.procs")).read().split()]
    except OSError:
        return 0, 0, 0, 0
    tot = big = n = ptot = 0
    for q in pids:
        if q in skip:
            continue
        try:
            r = int(open(f"/proc/{q}/statm").read().split()[1]) * PAGE
        except (OSError, ValueError, IndexError):
            continue
        n += 1
        tot += r
        big = max(big, r)
        try:
            for line in open(f"/proc/{q}/smaps_rollup"):
                if line.startswith("Pss:"):
                    ptot += int(line.split()[1]) * 1024
                    break
        except OSError:
            pass
    return tot // 1048576, ptot // 1048576, big // 1048576, n


def _save(doc, project):
    os.makedirs(OUTD, exist_ok=True)
    path = os.path.join(OUTD, f"{project}.json")
    tmp = path + ".tmp"
    json.dump(doc, open(tmp, "w"), indent=1, sort_keys=True)
    os.replace(tmp, path)


def measure(project, where):
    b1 = _setup(project)
    PL = b1.PL
    r = first_ok(project)
    if r is None:
        raise SystemExit(f"{project}: no ok B1 row")
    p, c = r["parent"], r["id"]
    cg = _cgroup()
    limit = _limit_mb(cg) if cg else None
    D = os.path.join(PL.WORK, "toolcost", c[:12])
    shutil.rmtree(D, ignore_errors=True)
    os.makedirs(D)
    # (2026-12-11, user) datasette on the main slice: tmpfs, as B1 ran it (per-test SQLite databases; fsync on WSL's
    # virtual disk); its pages count against the unit, which on the main slice has no limit below the guard
    tmp = os.path.join("/dev/shm" if project == "datasette" and "main slice" in str(where) else "/tmp",
                       f"proviso-tmp-toolcost-{project}")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    os.environ["TMPDIR"] = tmp
    avail = b1.tools_available()
    skip_reason = {}
    if not avail["testmon"]:
        skip_reason.update(tm_record="testmon not installed", tm_select="testmon not installed")
    if not avail["namerts"]:
        skip_reason.update(nr_init="NameRTS not installed", nr_select="NameRTS not installed")
    if not avail.get("ekstap"):
        skip_reason.update(ek_init="EkstaP not switched on", ek_select="EkstaP not switched on")
    if not avail["tdad"] or PL.REPO in PL.TDAD_SKIP:
        why = PL.TDAD_SKIP.get(PL.REPO, "TDAD not installed")
        skip_reason.update(tdad_index=f"not run, as in B1: {why}", tdad_select=f"not run, as in B1: {why}")
    trees = {"main": PL.make_tree("tc-main", p)}
    b1.use_targets(trees["main"])
    if PL.CFG.get("sync"):
        PL.CFG["sync"](trees["main"], PL.PY)
    for k in ("nr", "ek", "tdad"):
        trees[k] = PL.make_tree(f"tc-{k}", p)
    shutil.rmtree(os.path.join(trees["tdad"], ".tdad"), ignore_errors=True)
    doc = {"project": project, "pair": c, "parent": p, "rank": r.get("rank"), "scenario": "S",
           "row_format": r.get("format"), "proviso": os.environ.get("PROVISO_TAG"), "where": where,
           "unit_memory_max_mb": limit, "record_processes": RECORD_PROCS, "python": PL.PY,
           "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "status": "running", "steps": {},
           "row_tests": {"base_tests": r.get("base_tests"), "universe": r.get("universe")}}
    st = {"parent": p, "id": c, "dir": D, "trees": trees, "started": {}, "changed_src": []}
    _save(doc, project)
    log(f"{project}: start, pair {c[:12]} (rank {r.get('rank')}), {where}, unit limit {limit} MB")
    me = os.getpid()
    for step, tree, state in STEPS:
        if step in skip_reason:
            doc["steps"][step] = {"skipped": skip_reason[step]}
            continue
        need = SETUP_OF.get(step)
        if need and (doc["steps"].get(need, {}).get("ok") is not True or doc["steps"][need].get("recorded") is False):
            doc["steps"][step] = {"skipped": f"its set-up step ({need}) did not complete"}
            continue
        try:
            import sidegate   # the guard's pause between steps, as every side lane
            sidegate.gate(f"toolcost {project} {step}")
        except ImportError:
            pass
        b1.to_parent(trees[tree], p)
        if state == "S":
            b1.apply_source(trees[tree], p, c)
            if step == "vr_select":
                ch = b1.SEL.Change(trees[tree], [PL.CFG["pkg"]])
                st["changed_src"] = ch.files or [f for _, f in b1._changed(trees[tree], p, c)]
        st["started"][step] = time.time()
        json.dump(st, open(os.path.join(D, "state.json"), "w"))
        out = os.path.join(D, f"step-{step}.json")
        if os.path.exists(out):
            os.remove(out)
        oom0 = _oom_kills(cg) if cg else 0
        base_anon = _anon_mb(cg) if cg else 0   # the driver's own (and anything left), taken off the step's figure
        pk = None
        try:   # cgroup v2 (kernel >= 6.12): writing to memory.peak resets the peak seen through this open file
            pk = open(os.path.join(cg, "memory.peak"), "r+")
            pk.write("reset\n")
            pk.flush()
        except OSError:
            pk = None
        t, tm = time.time(), time.monotonic()   # (2026-12-11, user) the monotonic clock beside the wall clock
        pr = subprocess.Popen([PL.PY, os.path.abspath(__file__), "step", project, step, out],
                              stdout=open(os.path.join(D, f"step-{step}.log"), "w"), stderr=subprocess.STDOUT)
        rss = pss = big = nproc = anon = 0
        while pr.poll() is None:
            if cg:
                a, b, g, n = _sample(cg, {me})
                rss, pss, big, nproc = max(rss, a), max(pss, b), max(big, g), max(nproc, n)
                anon = max(anon, _anon_mb(cg) - base_anon)
            time.sleep(0.5)
        rc = pr.returncode
        oom = (_oom_kills(cg) if cg else 0) - oom0
        cg_peak = None
        if pk:
            try:
                pk.seek(0)
                cg_peak = int(pk.read().strip()) // 1048576
            except (OSError, ValueError):
                pass
            pk.close()
        res = {"rc": rc, "wall_s_not_used": round(time.time() - t, 1), "wall_mono_s_not_used": round(time.monotonic() - tm, 1), "pss_sum_peak_mb": pss, "rss_sum_peak_mb": rss,
               "largest_sampled_mb": big, "processes_max": nproc, "unit_anon_peak_mb": anon,
               "unit_peak_with_cache_mb": cg_peak, "driver_anon_mb": base_anon}
        if os.path.exists(out):
            res.update(json.load(open(out)))
            res["largest_process_mb"] = max(big, res.get("maxrss_self_mb") or 0, res.get("maxrss_children_mb") or 0)
            res["peak_mb"] = max(pss, res["largest_process_mb"])
        else:
            res["ok"] = False
            res["error"] = open(os.path.join(D, f"step-{step}.log"), errors="replace").read()[-600:]
        if oom > 0 or rc == -9:
            res["killed"] = f"killed at the unit's memory limit ({limit} MB)" if oom > 0 else "killed (SIGKILL)"
        doc["steps"][step] = res
        _save(doc, project)
        log(f"{project} {step}: rc {rc}, peak {res.get('peak_mb')} MB (PSS sum {pss}, largest "
            f"{res.get('largest_process_mb')}, unit anon {anon}, unit with cache {cg_peak}, RSS sum {rss}, {nproc} "
            f"processes)" + (f" {res['killed']}" if "killed" in res else ""))
        if "killed" in res and oom > 0:
            doc["status"] = "killed"
            doc["killed_step"] = step
            doc["ended"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            _save(doc, project)
            log(f"{project}: {step} killed at {limit} MB: not retried here; the project goes to the main slice")
            for tr in trees.values():
                b1.to_parent(tr, p)
            return 3
    for tr in trees.values():
        b1.to_parent(tr, p)
    doc["status"] = "done"
    doc["ended"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    _save(doc, project)
    shutil.rmtree(tmp, ignore_errors=True)
    log(f"{project}: done")
    return 0


# ------------------------------------------------------------------------------------------- times from the rows

TIMES = [   # (column, where in an S row)
    ("plain", lambda r: r.get("base_s"), None),
    ("vr_record", lambda r: r.get("record_s"), None),
    ("vr_select_cold", lambda r: _tool(r, "proviso").get("selection_cold_s"), None),
    ("vr_select_warm", lambda r: _tool(r, "proviso").get("selection_s"), None),
    ("tm_record", lambda r: r.get("testmon_record_s"), None),
    ("tm_select", lambda r: _tool(r, "testmon").get("selection_s"), None),
    ("nr_init", lambda r: r.get("namerts_init_s"), "namerts"),
    ("nr_select", lambda r: _tool(r, "namerts").get("selection_s"), "namerts"),
    ("ek_init", lambda r: r.get("ekstap_init_s"), "ekstap"),
    ("ek_select", lambda r: _tool(r, "ekstap").get("selection_s"), "ekstap"),
    ("tdad_index", lambda r: r.get("tdad_index_s"), None),
    ("tdad_select", lambda r: _tool(r, "tdad").get("selection_s"), None),
]


def _tool(r, t):
    v = ((r.get("S") or {}).get("tools") or {}).get(t)
    return v if isinstance(v, dict) else {}


def _noted(r):
    return [k for k in r if k in ("timing_note", "timing_unusable")]


def times(project):
    ok = [r for r in _rows(project) if r.get("status") == "ok" and "S" in r]
    used = [r for r in ok if not _noted(r)]
    out = {"ok": len(ok), "excluded_timing_note": len(ok) - len(used), "versions": sorted({str(r.get("format", "")).split(
        "/")[-1] for r in ok})}
    for col, get, dnr_tool in TIMES:
        xs, dnr = [], 0
        for r in used:
            if dnr_tool and _tool(r, dnr_tool).get("did_not_run"):
                dnr += 1
                continue
            v = get(r)
            if isinstance(v, (int, float)):
                xs.append(v)
        out[col] = {"median": round(statistics.median(xs), 2) if xs else None, "n": len(xs), "did_not_run": dnr}
    return out


# ------------------------------------------------------------------------------------------- the report

def _load(project):
    p = os.path.join(OUTD, f"{project}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def _f(v, nd=0):
    if v is None:
        return "–"
    return f"{v:,.{nd}f}" if isinstance(v, (int, float)) else str(v)


def _mem(s):
    if not s:
        return "not yet"
    if "skipped" in s:
        return "not run"
    if "killed" in s:
        return f"killed ({_f(s.get('peak_mb'))}+)"
    if not s.get("ok"):
        return "error"
    return _f(s.get("peak_mb"))


PAIRS = [("plain run", "plain", None), ("ValueRTS", "vr_record", "vr_select"), ("testmon", "tm_record", "tm_select"),
         ("NameRTS", "nr_init", "nr_select"), ("EkstaP", "ek_init", "ek_select"),
         ("TDAD", "tdad_index", "tdad_select")]
TIMECOL = {"plain": "plain", "vr_record": "vr_record", "vr_select": "vr_select_cold", "tm_record": "tm_record",
           "tm_select": "tm_select", "nr_init": "nr_init", "nr_select": "nr_select", "ek_init": "ek_init",
           "ek_select": "ek_select", "tdad_index": "tdad_index", "tdad_select": "tdad_select"}


def write():
    projects = sorted(d for d in os.listdir(B1RES) if glob.glob(os.path.join(B1RES, d, "rows.w*.jsonl")))
    L = ["# TOOL_COST: time and memory per tool, per B1 project", "",
         "Generated by `research/v2/tool_cost.py write`. No stored row is changed.", "",
         "**Times** (seconds) are not measured again: medians per project over the B1 rows (status ok, scenario S), "
         "from the fields the rows already have. Rows with a timing note (`timing_note`: run beside diagnostics; "
         "`timing_unusable`: side slice or a stalled recording) are left out of every median (counted per project). "
         "NameRTS's and EkstaP's times also leave out rows where that tool's own pytest run was interrupted at "
         "collection (it ran no test; counted). ValueRTS's times are those of the version that wrote the rows "
         "(column \"rows on\"): the projects run on v2.3.x keep v2.3.x's times (the v2.5.1 redo ran on the side slice, "
         "whose times are not used). Selection cold includes taking the new commit's import-time snapshot; warm is a "
         "second call.", "",
         "**Memory** (MB) is measured once per project, on its first ok B1 pair, scenario S, with Proviso v2.5.1: "
         "each step in a fresh process. Peak = the sum of the proportional set size (PSS) of the step's processes, "
         "sampled every 0.5 s, or the largest single process's own peak resident memory (RSS) if higher. PSS counts a "
         "page shared by n processes 1/n to each, so forked test processes are not counted n times (the RSS sum does: "
         "loguru's plain run, 103 processes, RSS sum 7,547 MB against PSS sum 344 MB; it is kept in the JSON only). "
         "Beside it: \"Unit anon\", the unit's memory without page cache (cgroup anon + shmem, the measuring driver's "
         "own taken off), and \"Unit with cache\", the unit's exact peak including page cache (cgroup memory.peak, "
         "reset per step). ValueRTS's recording uses B1's 4 processes: the PSS sum and the largest single process. "
         "Each step's memory includes the harness "
         "process that starts it (column \"harness\" in the project tables, its RSS before the tool starts); for "
         "ValueRTS's selection and TDAD the tool runs inside that process. Where: the side lane (1 CPU, 2 GB) for the "
         "projects that fit; a step killed at 2 GB is not retried there and the project is measured on the main slice "
         "after B1 sqlalchemy and xarray end, as are sqlalchemy, xarray, dask and sympy. A side-lane run with a step "
         "that failed without a kill (datasette: its plain run timed out, see its section) is not used either and is "
         "measured again on the main slice.", ""]
    summ = ["## Summary", "",
            "Set-up = recording, index or initial run at P; selection in S. Time: median seconds from the rows; memory: "
            "peak MB measured. \"not yet\": the memory run has not reached it.", "",
            "| Project | Tests | Map MB | Plain run s / MB | ValueRTS set-up s / MB | ValueRTS sel. s (cold / warm) / MB "
            "| Sel. MB / map MB | testmon set-up s / MB | testmon sel. s / MB | NameRTS set-up s / MB | NameRTS sel. s / MB "
            "| EkstaP set-up s / MB | EkstaP sel. s / MB | TDAD index s / MB | TDAD sel. s / MB |",
            "|---|" + "---:|" * 14]
    per = []
    for proj in projects:
        tm = times(proj)
        m = _load(proj)
        S = (m or {}).get("steps", {})
        unused = _side_error(m)   # a side-lane run with a failed step: its numbers are not used (main slice instead)
        mem = (lambda s: "main slice: not yet") if unused else _mem
        T = lambda col: (tm.get(col) or {}).get("median")
        mapmb = (S.get("vr_record") or {}).get("map_mb")
        selmb = (S.get("vr_select") or {}).get("peak_mb") if (S.get("vr_select") or {}).get("ok") else None
        tests = (S.get("plain") or {}).get("tests") if "killed" not in (S.get("plain") or {}) else None
        ratio = f"{selmb / mapmb:.1f}" if selmb and mapmb else "–"
        cells = [proj, _f(None if unused else tests), _f(None if unused else mapmb, 1),
                 f"{_f(T('plain'))} / {mem(S.get('plain'))}",
                 f"{_f(T('vr_record'))} / {mem(S.get('vr_record'))}",
                 f"{_f(T('vr_select_cold'), 2)} / {_f(T('vr_select_warm'), 2)} / {mem(S.get('vr_select'))}",
                 "–" if unused else ratio]
        for _, a, b in PAIRS[2:]:
            cells += [f"{_f(T(TIMECOL[a]), 1)} / {mem(S.get(a))}", f"{_f(T(TIMECOL[b]), 2)} / {mem(S.get(b))}"]
        summ.append("| " + " | ".join(cells) + " |")
        # the project's own table
        st = "not measured yet" if m is None else {"done": "measured", "running": "running", "killed":
                                                  f"killed at {m.get('unit_memory_max_mb')} MB in {m.get('killed_step')}: "
                                                  "goes to the main slice"}.get(m.get("status"), m.get("status"))
        if unused:
            st = "side-lane run below, not used (a step failed there without a kill); measured again on the main slice"
        side_note = SIDE_NOTES.get(proj) if unused or os.path.exists(os.path.join(OUTD, f"{proj}.side-error.json")) \
            else None
        q = [f"### {proj}", ""] + ([f"**Side lane:** {side_note}", ""] if side_note else []) + [
             f"Rows: {tm['ok']} ok, {tm['excluded_timing_note']} left out of the medians (timing note); rows on "
             f"{', '.join(tm['versions'])}. Memory: {st}" + ("" if m is None else
                                                             f"; pair {m['pair'][:12]} (rank {m['rank']}), "
                                                             f"{m.get('where')}, Proviso {m.get('proviso')}, "
                                                             f"unit limit {_f(m.get('unit_memory_max_mb'))} MB") + ".",
             ""]
        if m:
            q += [f"Tests (plain run at P): {_f(tests)}; ValueRTS map on disk: {_f(mapmb, 1)} MB; ValueRTS selection "
                  f"peak / map size: {ratio}.", ""]
        q += ["| Tool step | Time median s (n) | Peak MB | PSS sum MB | Largest process MB | Unit anon MB "
              "| Unit with cache MB | Processes | Harness MB | Note |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        for label, a, b in PAIRS:
            for step in [x for x in (a, b) if x]:
                s = S.get(step) or {}
                cols = [TIMECOL[step]] + (["vr_select_warm"] if step == "vr_select" else [])
                tcell = "; ".join(f"{_f((tm.get(cc) or {}).get('median'), 2)} ({(tm.get(cc) or {}).get('n', 0)})"
                                  + (" warm" if cc.endswith("warm") else (" cold" if cc.endswith("cold") else ""))
                                  for cc in cols)
                dn = (tm.get(TIMECOL[step]) or {}).get("did_not_run")
                note = []
                if dn:
                    note.append(f"{dn} rows left out of the time: the tool ran no test")
                if s.get("skipped"):
                    note.append(s["skipped"])
                if s.get("killed"):
                    note.append(s["killed"])
                if s.get("did_not_run"):
                    note.append("measured run: " + s["did_not_run"][:80])
                if s and not s.get("ok", True) and not s.get("killed") and not s.get("skipped"):
                    note.append("error: " + " ".join((s.get("error") or "").split())[-120:])
                unsampled = s.get("ok") and not s.get("pss_sum_peak_mb")
                if unsampled:
                    note.append("ended before the first sample (0.5 s): peak from its own maxrss")
                if step == "vr_select" and s.get("rss_after_map_load_mb") is not None:
                    note.append(f"after the map's load {s['rss_after_map_load_mb']} MB")
                if step == "vr_record" and s.get("processes"):
                    note.append(f"{s['processes']} recording processes")
                q.append(f"| {label} {'' if step == 'plain' else step.split('_', 1)[1]} | {tcell} | {_mem(s)} | "
                         f"{'–' if unsampled else _f(s.get('pss_sum_peak_mb'))} | {_f(s.get('largest_process_mb'))} | "
                         f"{'–' if unsampled else _f(s.get('unit_anon_peak_mb'))} | {_f(s.get('unit_peak_with_cache_mb'))} | "
                         f"{_f(s.get('processes_max'))} | "
                         f"{_f(s.get('harness_rss_mb'))} | {'; '.join(note)} |")
        per += q + [""]
    main_list = [p for p in MAIN] + [p for p in projects if (_load(p) or {}).get("status") == "killed"
                                     or _side_error(_load(p))]
    L += summ + ["", f"Main-slice list (after B1 sqlalchemy and xarray end): {', '.join(main_list)}.", "",
                 "## Per project", ""] + per
    open(DOC, "w").write("\n".join(L) + "\n")
    print("written", DOC)


SIDE_NOTES = {   # (2026-12-03, user) why a side-lane run is not used; facts from toolcost.log and the unit's journal
    "datasette": "the plain run (pytest, one process) hit the pipeline's 1,800 s timeout; B1's median plain run here is "
                 "119 s. The side-lane unit used 16.6 min of CPU in 117 min of wall time (14%): the tests were waiting, "
                 "not computing (NameRTS's and EkstaP's initial runs, also full suites, took about 33 min each against "
                 "B1's medians of 123 s and 118 s). Its side-lane numbers are not used; datasette is measured again on "
                 "the main slice (the side-lane record is kept as toolcost/datasette.side-error.json once that runs).",
}


def _side_error(m):
    """A side-lane run that ended but has a step that failed without a kill (e.g. the pipeline's 1,800 s timeout)."""
    if not m or m.get("status") != "done" or "side lane" not in str(m.get("where")):
        return False
    return any(isinstance(s, dict) and s.get("ok") is False and s.get("error") for s in m.get("steps", {}).values())


def status():
    for proj in SIDE + MAIN:
        m = _load(proj)
        print(proj, "-" if m is None else m.get("status"), "" if m is None else len(m.get("steps", {})))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["step"]:
        run_step(a[1], a[2], a[3])
    elif a[:1] == ["measure"]:
        w = a[a.index("--where") + 1] if "--where" in a else "side lane (1 CPU, 2 GB)"
        sys.exit(measure(a[1], w))
    elif a[:1] == ["write"]:
        write()
    elif a[:1] == ["status"]:
        status()
    else:
        print(__doc__)
