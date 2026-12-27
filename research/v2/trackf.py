"""trackf.py (user, 2026-12-17; results/V26_ROUND.md, "Track F, changed plan", final scope): selection timed natively for
every counted row. Written 2026-12-18 before the tag; it does not run before the tag (preflight below), and each block
starts only on the user's go (the file <PROVISO_WORK>/overnight/trackf.go, made by hand).

Items, in a fixed order (benchmark, project, row id, scenario): the counted B1 rows (end_to_end.sets()["B1"], the 608
the reports use), scenario S; the held-out rows (sets()["held-out"], 300), scenarios S and F. One item = one row and
scenario; k = its place in that order (0-based), kept across blocks. B1 scenario F is not measured (its tables keep
their stored times, marked as such).

Per item, on one tree (the pair's parent with the scenario's change applied, as B1 builds it), 4 timed selections back
to back, each in a new process, in the order SETTINGS rotated by k mod 4:
  v2.5.1        ValueRTS from the worktree at proviso-v2.5.1, every switch off
  v2.6.0        ValueRTS from the worktree at proviso-v2.6.0, the default set (results/v26/release.json)
  v2.6.0+order  the same with F2's order-in-file mode (release.json)
  testmon       testmon's collect-only selection on a copy of the pair's stored database (pipeline.testmon_select,
                which copies it into the tree and removes it after), run with the eval-pc harness
Each ValueRTS selection is one cold call including the base: the tree's .dc-engine is removed first, the map's load is
timed apart, and the call's parts are timed inside it (as end_to_end.measure's gap run: base snapshot, import-only
pass at the base, per-base analyses, the changed tree's snapshot, the rest). From that one call:
  incl_base_s   the whole call
  per_change_s  the call without its per-base parts (base snapshot, import-only pass, per-base analyses)
  warm_s        = per_change_s (a warm call would load the per-base caches instead; that load is not in this figure)
Every duration on both clocks (wall *_s, monotonic *_mono_s). Each selection is compared with the stored selection for
that row and setting (v2.5.1: the row's stored selection file; v2.6.0 settings: Track E's side file; testmon: the
stored testmon selection), raw and after the tree-path rename (test ids holding a tree path; valuerts_only._retree);
any difference is kept in the row. Interpreters: B1 the project's (b1run.sh's, as the gap run), held-out the
project's b1-venv; held-out projects but networkx select inside the network namespace their rows ran in.

Recording, once per project, inside its block before its rows: the project's first item in the order (its recording
pair). ValueRTS's recording (B1's 4 processes) once if src/dc_engine/record.py is the same at both tags, otherwise once
per version; testmon's recording once. Same conditions, both clocks; a column of its own.

Blocks: one or more whole projects (never split a project). A block starts when no other job's unit runs and the
machine has been quiet for 5 minutes (load average under 1.0 and no other unit, throughout); it records free memory and
swap at its start, the units running at start and end, both clocks, the kernel and boot id; other units are sampled
every 30 s while it runs, and a block in which any other job ran is marked discarded (its rows stay in the file,
marked with the block, and are not counted; the block is run again whole).

(user, 2026-12-22) final: one more quiet block after the B1c walks, so that the overhead table comes from the final
tool: setting "v2.6.2" (ValueRTS from the worktree at proviso-v2.6.2, ~/devmap-v262, with v2.6.0's default set from
release.json, as the round-2 replay), timed on every item of the projects, by the same rules as the other settings (one
cold call in a new process, .dc-engine removed first, map load apart, parts timed inside, both clocks) and compared with
the stored v2.6.0 selection (Track E's side file). Selections only: no recording, no testmon. The block rules are
block's (5 quiet minutes first, discarded if another unit ran); the block's CPU set is recorded. Rows:
results/trackf/rows_v262.jsonl, one per item; rows.jsonl is not touched.

Outputs: results/trackf/rows.jsonl (one line per item), recordings.jsonl, blocks.jsonl; raw selections under
<PROVISO_WORK>/trackf/sel/. Nothing else is written; no limit is changed.

  trackf.py plan [--write]       the items and recording pairs (counts only; --write: results/trackf/plan.json)
  trackf.py block P [P ...]      run whole projects (main slice, lanes/trackf_block.sh); refuses before the tag
  trackf.py status               items measured (in kept blocks) against the plan
  trackf.py final P [P ...]      (user, 2026-12-22) the final tool's selection on every item of the projects: below
  trackf.py select SETTING JOB   internal: one selection in a fresh process (JOB: a json file the driver writes)
  trackf.py record VERSION JOB   internal: one recording in a fresh process
"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# (2026-12-20) a selection child run from the v2.6.0 worktree (~/devmap-v26d), whose results folder is a copy without
# results/heldout: it reads this checkout's results, as the v2.5.1 worktree (a link) and the testmon child already do
_DEVR = os.path.expanduser("~/proviso-dev/research/v2")
if "RESCORE_RESULTS" not in os.environ and os.path.realpath(HERE) != os.path.realpath(_DEVR) and \
        not os.path.exists(os.path.join(HERE, "results", "heldout", "selection.json")):
    os.environ["RESCORE_RESULTS"] = os.path.join(_DEVR, "results")
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
OUTD = os.path.join(RES, "trackf")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
WORKD = os.path.join(W, "trackf")
GO = os.path.join(W, "overnight", "trackf.go")
SETTINGS = ["v2.5.1", "v2.6.0", "v2.6.0+order", "testmon"]
# (user, 2026-12-19) testmon's databases for these projects predate httpcore/httpx in the shared venv they use (audit
# 364e8a2d), so its selection is not valid there: the setting is not timed in the main blocks (no time, not a zero) and
# a row counts as complete on the three ValueRTS settings. Rows stored before this change keep their failed testmon
# entry; every report reads testmon on these projects as not timed (testmon_timed). A make-up block comes later.
TM_NOT_TIMED = {p: "not timed: package list differs (audit 364e8a2d)" for p in ("pygments", "sqlglot")}


# (user, 2026-12-19, night watch) a project whose testmon pre-check fails gets its three ValueRTS settings timed and
# testmon "not timed" with the reason; the gate adds it here, and the make-up block times it later.
TM_EXTRA = os.path.join(W, "overnight", "trackf_tm_not_timed.json")


def tm_not_timed():
    extra = {}
    if os.path.exists(TM_EXTRA):
        try:
            extra = json.load(open(TM_EXTRA))
        except ValueError:
            extra = {}
    return {**extra, **TM_NOT_TIMED}


def testmon_timed(row):
    return row.get("project") not in tm_not_timed()
TAG25, TAG26 = "proviso-v2.5.1", "proviso-v2.6.0"
DEV = os.path.expanduser("~/proviso-dev")
WT25 = os.environ.get("TRACKF_WT_V251") or os.path.expanduser("~/devmap-v251-6de5486")
WT26 = os.environ.get("TRACKF_WT_V260") or os.path.expanduser("~/devmap-v26d")   # the worktree at the tag (checked)
TAG262, C262 = "proviso-v2.6.2", "47a4243395ab19f62e881fe64fb1a26951486ca3"   # (user, 2026-12-22) the final tool
WT262 = os.environ.get("TRACKF_WT_V262") or os.path.expanduser("~/devmap-v262")
SQ = os.path.expanduser("~/proviso-work/venv/bin/python")
SETTLE_S, SAMPLE_S, LOAD_MAX = 300, 30, 1.0
RECORD_PROCS = 4
DATASETTE_TMP = "/dev/shm/proviso-tmp-datasette"   # B1's (b1run.sh, lane251.sh, miss_causes_run.sh)
PER_BASE = ("a_base_snapshot", "a_import_funcs", "a_base_analyses")
HARNESS = ("b1.py", "pipeline.py", "heldout_b1.py", "abl251.py", "recwatch.py")   # imported by the steps


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def jl(p, d=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return d


def append(name, rec):
    os.makedirs(OUTD, exist_ok=True)
    with open(os.path.join(OUTD, name), "a") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")


def lines(name):
    out = []
    for ln in (open(os.path.join(OUTD, name)) if os.path.exists(os.path.join(OUTD, name)) else []):
        try:
            out.append(json.loads(ln))
        except ValueError:
            pass
    return out


# ------------------------------------------------------------------------------------------------ the plan

def items():
    """[(bench, project, id, sc, row, stored row or None)] in the fixed order."""
    import end_to_end as E
    s = E.sets()
    out = []
    for bench, key, scs in (("b1", "B1", ("S",)), ("heldout", "held-out", ("S", "F"))):
        for p, kind, rows, stored in sorted(s[key], key=lambda x: x[0]):
            for i in sorted(rows):
                r = rows[i]
                for sc in scs:
                    if isinstance(r.get(sc), dict) and "proviso" in (r[sc].get("tools") or {}) \
                            and not r[sc].get("timeout"):
                        out.append((bench, p, i, sc, r, (stored or {}).get(i)))
    return out


def plan(write=False):
    its = items()
    rec_pairs, per = {}, collections.Counter()
    for k, (b, p, i, sc, r, st) in enumerate(its):
        rec_pairs.setdefault((b, p), i)
        per[(b, sc)] += 1
    doc = {"written": now(), "rule": "items: benchmark (b1, heldout), project, row id, scenario; k = place in that "
                                    "order; recording pair = the project's first item",
           "counts": {f"{b} {sc}": n for (b, sc), n in sorted(per.items())},
           "items": [{"k": k, "bench": b, "project": p, "id": i, "sc": sc} for k, (b, p, i, sc, _, _) in enumerate(its)],
           "recording_pairs": {f"{b} {p}": i for (b, p), i in rec_pairs.items()}}
    print(json.dumps(doc["counts"]), len(doc["items"]), "items,", len(rec_pairs), "projects")
    if write:
        pth = os.path.join(OUTD, "plan.json")
        if os.path.exists(pth) and lines("rows.jsonl"):
            sys.exit("plan.json exists and rows are measured: the plan is not written again")
        os.makedirs(OUTD, exist_ok=True)
        json.dump(doc, open(pth + ".new", "w"), indent=1)
        os.replace(pth + ".new", pth)
    return doc


# ------------------------------------------------------------------------------------------------ checks

def git(cwd, *a):
    return subprocess.run(["git", "-C", cwd, *a], capture_output=True, text=True).stdout.strip()


def release():
    import v26_rerun as E
    return E.load_release()


def preflight():
    """Refuses before the tag and without the user's go; returns what each block records about the code."""
    errs = []
    c26 = git(DEV, "rev-parse", "-q", "--verify", TAG26 + "^{commit}")
    if not c26:
        errs.append(f"no tag {TAG26}")
    if not os.path.exists(GO):
        errs.append(f"no go file {GO} (made by hand on the user's go)")
    rel = None
    try:
        rel = release()
    except SystemExit as e:
        errs.append(f"release.json: {e}")
    c25 = git(DEV, "rev-parse", TAG25 + "^{commit}")
    for wt, c, t in ((WT25, c25, TAG25), (WT26, c26, TAG26)):
        if c and git(wt, "rev-parse", "HEAD") != c:
            errs.append(f"{wt} is not at {t}")
        if git(wt, "status", "--porcelain", "--", "src"):
            errs.append(f"{wt}: src not clean")
        lack = [f for f in HARNESS if not os.path.exists(os.path.join(wt, "research", "v2", f))]
        if lack:
            errs.append(f"{wt}: harness files missing ({', '.join(lack)}); the steps import them from there")
    if errs:
        sys.exit("trackf: not started: " + "; ".join(errs))
    same = subprocess.run(["git", "-C", DEV, "diff", "--quiet", TAG25, TAG26, "--", "src/dc_engine/record.py"]).returncode == 0
    return {"v2.5.1": c25[:12], "v2.6.0": c26[:12], "record_py_same": same, "release": rel}


def _own_cgroup():
    for ln in open("/proc/self/cgroup"):
        return ln.strip().split(":", 2)[-1]
    return ""


def others():
    """Other units with processes under the user's app slices (this unit and its children excluded)."""
    uid = os.getuid()
    root = f"/sys/fs/cgroup/user.slice/user-{uid}.slice/user@{uid}.service"
    own = _own_cgroup()
    out = []
    for d, subdirs, files in os.walk(root):
        name = os.path.basename(d)
        if not name.endswith((".service", ".scope")) or "app" not in d:
            continue
        rel = d[len("/sys/fs/cgroup"):]
        if own.startswith(rel) or rel.startswith(own):
            continue
        if name.startswith(("tmux-spawn-", "session-")) or name in ("init.scope", "dbus.service"):
            continue
        # (2026-12-19) always present, never a job: the WSL keep-alive, and the tmux server's own scope (since the
        # 12-16 resume it runs in app-tmux.slice/run-*.scope; its panes hold only waiting lane scripts, whose work
        # runs as units of its own). Heavy work in a pane would still show in the load average check.
        if name == "wsl-keepalive.service" or "/app-tmux.slice/" in d:
            continue
        try:
            if open(os.path.join(d, "cgroup.procs")).read().strip():
                out.append(name)
        except OSError:
            pass
    return sorted(set(out))


def meminfo():
    m = {}
    for ln in open("/proc/meminfo"):
        k, v = ln.split(":", 1)
        m[k] = int(v.split()[0]) // 1024
    return {"mem_available_mb": m.get("MemAvailable"), "swap_used_mb": m.get("SwapTotal", 0) - m.get("SwapFree", 0)}


def clocks():
    return {"wall": time.time(), "mono": time.monotonic(), "at": now()}


def settle():
    """Wait until no other unit runs and the load average stays under LOAD_MAX for SETTLE_S seconds."""
    quiet_since = None
    while True:
        o, la = others(), os.getloadavg()[0]
        if o or la >= LOAD_MAX:
            if quiet_since is not None:
                log("settle: not quiet:", o or f"load {la:.2f}")
            quiet_since = None
        elif quiet_since is None:
            quiet_since = time.monotonic()
        elif time.monotonic() - quiet_since >= SETTLE_S:
            return
        time.sleep(10)


class Watch:
    """Samples other units every SAMPLE_S seconds while a block runs."""

    def __init__(self):
        self.seen, self.stop = {}, threading.Event()
        self.t = threading.Thread(target=self.loop, daemon=True)
        self.t.start()

    def loop(self):
        while not self.stop.wait(SAMPLE_S):
            for u in others():
                self.seen.setdefault(u, now())

    def end(self):
        self.stop.set()
        self.t.join(5)
        return self.seen


# ------------------------------------------------------------------------------------------------ setting up a project

def setup(bench, project):
    """(b1 module, pipeline, project python) for the bench's project, as B1 / the held-out run configured it."""
    import b1
    import pipeline as PL
    if bench == "heldout":
        import heldout_b1 as H
        b1m = H.register()
        b1m.use(project)
        return b1m, PL, os.path.join(H.HW, project, "b1-venv", "bin", "python")
    b1.use(project)
    if project == "datasette":   # (user, 2026-12-20) as B1 (b1run.sh) for every tool on datasette: temporary files on
        # tmpfs (per-test SQLite fixture databases; fsync on WSL2's virtual disk is slow). Track F had not set it.
        os.environ["TMPDIR"] = DATASETTE_TMP
        os.makedirs(DATASETTE_TMP, exist_ok=True)
    py = SQ if project in ("sqlglot", "pygments", "datasette") else os.path.join(W, "nrbench-venvs", project, "bin", "python")
    if os.environ.get("TRACKF_TM_PY"):   # (user, 2026-12-19) the make-up block: testmon in a copy of the environment
        py = os.environ["TRACKF_TM_PY"]
    # (user, 2026-12-21) cloud only: a project's environment on the PC's exact Python build, in a copy of the shared
    # venv (datasette: SQLite 3.54.1 as the PC). Unset on the PC.
    if os.environ.get("PROVISO_PY_" + project.upper()):
        py = os.environ["PROVISO_PY_" + project.upper()]
    return b1, PL, py


def netns_prefix(bench, project):
    if bench != "heldout":
        return []
    import heldout_b1 as H
    if project in H.ONLINE:
        return []
    ns = H.netns(project)
    if ns is H.NETNS2:
        H.netns_hosts()
    return list(ns)


def map_of(bench, project, r, PL):
    if bench == "heldout":
        return os.path.join(PL.WORK, "b1", r["id"][:12], "covmap.json")
    import abl251 as A
    return A.map_of(PL.WORK, project, r)[0]


def stored_files(bench, project, r, st, sc, PL):
    """{setting: (selection file, key)} of the stored selections compared with."""
    f = ((r.get(sc) or {}).get("selections") or {}).get("file")
    out = {"v2.5.1": (f, "proviso")}
    tf = f if f and "testmon" in (jl(os.path.join(PL.BASE_WORK, f), {}) or {}) else \
        (((st or {}).get(sc) or {}).get("selections") or {}).get("file")
    out["testmon"] = (tf, "testmon")
    side = os.path.join(PL.BASE_WORK, "v26rerun", bench, project, re.sub(r"[^A-Za-z0-9_.-]+", "_", r["id"]),
                        f"{sc}_selections.json")
    rel = os.path.relpath(side, PL.BASE_WORK)
    out["v2.6.0"], out["v2.6.0+order"] = (rel, "v2.6.0"), (rel, "v2.6.0+order")
    out["v2.6.2"] = (rel, "v2.6.0")     # (2026-12-22) the final tool against v2.6.0's stored selection
    return out


# ------------------------------------------------------------------------------------------------ one selection (child)

class Phases:
    """end_to_end._Phases (the gap run's), copied so the step runs from either worktree: src functions timed from
    outside, only the outermost timed call counted."""

    def __init__(self, I, IS):
        self.acc, self.acc_m, self.depth, self.orig = collections.defaultdict(float), collections.defaultdict(float), 0, []
        for mod, name, key in ((IS, "base_snapshot", "a_base_snapshot"), (IS, "import_funcs_of", "a_import_funcs"),
                               (I, "_head_cached", "a_base_analyses"), (IS, "snapshot", "b_snapshot"),
                               (IS, "keep_clean_snapshot", "b_snapshot")):
            f = getattr(mod, name)
            self.orig.append((mod, name, f))
            setattr(mod, name, self._wrap(f, key))

    def _wrap(self, f, key):
        def w(*a, **k):
            self.depth += 1
            t, tm = time.time(), time.monotonic()
            try:
                return f(*a, **k)
            finally:
                self.depth -= 1
                if self.depth == 0:
                    self.acc[key] += time.time() - t
                    self.acc_m[key] += time.monotonic() - tm
        return w

    def take(self, total, total_m):
        d, m = {}, {}
        for src, dst, tot in ((self.acc, d, total), (self.acc_m, m, total_m)):
            for k in ("a_base_snapshot", "a_import_funcs", "a_base_analyses", "b_snapshot"):
                dst[k] = round(src.get(k, 0.0), 3)
            dst["c_rest"] = round(max(0.0, tot - sum(dst.values())), 3)
        return d, m

    def close(self):
        for mod, name, f in self.orig:
            setattr(mod, name, f)


def detree(ids, PL):
    rx = re.compile(re.escape(os.path.abspath(PL.BASE_WORK)) + r"/[^/\s\[\]]+/trees/[^/\s\[\]]+")
    return sorted({rx.sub("<tree>", n) for n in ids})


def compare(raw, ref, PL):
    """raw: this selection (None = whole suite); ref: (file, key) of the stored one."""
    f, key = ref
    st = (jl(os.path.join(PL.BASE_WORK, f)) or {}) if f else {}
    if not f or key not in st:
        return {"stored": "missing", "file": f}
    s = st[key]
    if raw is None or s is None:
        return {"equal": raw is None and s is None, "full_suite": [raw is None, s is None]}
    a, b = set(raw), set(s)
    da, db = set(detree(raw, PL)), set(detree(s, PL))
    return {"equal": a == b, "equal_after_rename": da == db, "more": len(da - db), "fewer": len(db - da),
            "examples_more": sorted(da - db)[:5], "examples_fewer": sorted(db - da)[:5]}


def step_select(setting, job):
    j = jl(job)
    b1m, PL, py = setup(j["bench"], j["project"])
    PL.PY = py
    tree = j["tree"]
    out = {"setting": setting, "pid": os.getpid(), "python": sys.executable, "fix": os.environ.get("PROVISO_FIX"),
           "checkout": os.path.dirname(os.path.dirname(HERE))}
    if setting == "testmon":
        db = os.path.join(PL.WORK, "b1", j["id"][:12], "testmondata")
        t, tm = time.time(), time.monotonic()
        got = PL.testmon_select(tree, db)
        out.update({"selection_s": round(time.time() - t, 3), "selection_mono_s": round(time.monotonic() - tm, 3),
                    "selected": len(got), "status": (PL.TESTMON_LAST or {}).get("status")})
        raw = sorted(got)
    else:
        from dc_engine import impact as I
        from dc_engine import importstate as IS
        shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
        t, tm = time.time(), time.monotonic()
        cov = PL.jload(j["map"])
        out["map_load_s"], out["map_load_mono_s"] = round(time.time() - t, 3), round(time.monotonic() - tm, 3)
        ph = Phases(I, IS)
        try:
            t, tm = time.time(), time.monotonic()
            sel, why = I.selection(tree, cov, PL.PY)
            cold, cold_m = time.time() - t, time.monotonic() - tm
            parts, parts_m = ph.take(cold, cold_m)
        finally:
            ph.close()
        pb, pb_m = sum(parts[k] for k in PER_BASE), sum(parts_m[k] for k in PER_BASE)
        out.update({"incl_base_s": round(cold, 3), "incl_base_mono_s": round(cold_m, 3),
                    "per_change_s": round(cold - pb, 3), "per_change_mono_s": round(cold_m - pb_m, 3),
                    "warm_s": round(cold - pb, 3), "warm_mono_s": round(cold_m - pb_m, 3),
                    "parts": parts, "parts_mono": parts_m, "full": sel is None, "reason": why.get("reason"),
                    "selected_raw": None if sel is None else len(sel)})
        raw = None if sel is None else sorted(sel)
    sd = os.path.dirname(j["out"][setting])
    os.makedirs(sd, exist_ok=True)
    json.dump(raw, open(os.path.join(sd, f"{setting}.selection.json"), "w"))
    out["compare"] = compare(raw, tuple(j["stored"][setting]), PL)
    json.dump(out, open(j["out"][setting] + ".new", "w"))
    os.replace(j["out"][setting] + ".new", j["out"][setting])


def step_record(version, job):
    j = jl(job)
    b1m, PL, py = setup(j["bench"], j["project"])
    PL.PY = py
    tree, d = j["tree"], j["dir"]
    os.makedirs(d, exist_ok=True)
    # (2026-12-20) the targets that exist in this tree, as the parent's record_project chose them: without it the child
    # named pvlib's old pvlib/tests (moved to tests) and pytest stopped at once (pvlib's two failed recordings)
    b1m.use_targets(tree)
    import recwatch as RW   # not reported to the stall watchdog (nothing goes to results/stalls), as TOOL_COST
    RW.begin = lambda o, attempt: f"trackf-{os.getpid()}"
    t, tm = time.time(), time.monotonic()
    if version == "suite":   # (user, 2026-12-20) the full suite at the parent, one process, as B1's plain run
        got = PL.run_tests(tree, os.path.join(d, "outcomes.json"))
        info = {"tests": len(got), "failing": len(PL.failing(got)),
                "test_time_sum_s": round(sum(tt for ok_, tt in got.values()), 1)}
    elif version == "testmon":
        db = PL.testmon(tree, os.path.join(d, "testmondata"))
        info = {"recorded": bool(db)}
    else:
        cov = b1m.covmap_at(tree, os.path.join(d, "covmap.json"), j["parent"], RECORD_PROCS)
        info = {"processes": RECORD_PROCS, "map_tests": sum(1 for k in cov if not k.startswith("__"))}
        tf = os.path.join(tree, ".dc-engine", "record_times.json")
        if os.path.exists(tf):   # (2026-12-20) kept beside the result, the 15 longest files in it
            shutil.copy(tf, os.path.join(d, "record_times.json"))
            took = jl(tf) or {}
            info["files"] = len(took)
            info["file_seconds_sum"] = round(sum(took.values()), 1)
            info["longest_files"] = sorted(took.items(), key=lambda kv: -kv[1])[:15]
    info.update({"record_s": round(time.time() - t, 3), "record_mono_s": round(time.monotonic() - tm, 3),
                 "tmpdir": os.environ.get("TMPDIR")})
    # (user, 2026-12-21) every recording keeps its pytest run's exit code and whole output (the datasette suite of
    # block R20261220T115631Z was short and nothing of its run was kept) and the open-file limit it ran under. The
    # folder is outside the block's work folder (which is removed after the block). v2.5.1/v2.6.0 maps are recorded by
    # the tool's own recorder: their pytest output is not reachable here (their test count is in map_tests).
    import resource
    info["nofile"] = list(resource.getrlimit(resource.RLIMIT_NOFILE))
    lp = getattr(PL, "LAST_PYTEST", [None])[0]
    if lp and version in ("suite", "testmon"):
        keep = os.path.join(WORKD, "pytest-out", j["bench"], j["project"])
        os.makedirs(keep, exist_ok=True)
        f = os.path.join(keep, f"{version}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.txt")
        with open(f, "w") as fh:
            fh.write(f"exit {lp['rc']} ({lp['what']})\n== stdout\n{lp['stdout'] or ''}\n== stderr\n{lp['stderr'] or ''}\n")
        info.update({"pytest_rc": lp["rc"], "pytest_out": f})
    json.dump(info, open(j["result"], "w"))


# ------------------------------------------------------------------------------------------------ the driver

def child(cmd_kind, setting, job, bench, project, env):
    wt = {"v2.5.1": WT25, "v2.6.0": WT26, "v2.6.0+order": WT26, "v2.6.2": WT262}.get(setting, DEV)
    script = os.path.join(wt, "research", "v2", "trackf.py")
    if wt != DEV:   # the step runs from the version's worktree (its src first), as the gap run did
        mine = os.path.join(HERE, "trackf.py")
        if not os.path.exists(script) or open(script, "rb").read() != open(mine, "rb").read():
            shutil.copy(mine, script + ".new")
            os.replace(script + ".new", script)
    _, _, py = setup(bench, project)
    cmd = netns_prefix(bench, project) + [py, script, cmd_kind, setting, job]
    t, tm = time.time(), time.monotonic()
    r = subprocess.run(cmd, cwd=os.path.dirname(script), env=env, capture_output=True, text=True)
    return {"rc": r.returncode, "process_s": round(time.time() - t, 3), "process_mono_s": round(time.monotonic() - tm, 3),
            "stderr": r.stderr[-1500:] if r.returncode else None}


def env_for(setting, rel):
    e = dict(os.environ)
    e.pop("PROVISO_FIX", None)
    if setting in ("v2.6.0", "v2.6.0+order", "v2.6.2"):
        v = ((rel or {}).get("env") or {}).get("v2.6.0" if setting == "v2.6.2" else setting)
        v = v.get("PROVISO_FIX") if isinstance(v, dict) else v
        if v is not None and v != "unset":
            e["PROVISO_FIX"] = v
    elif setting == "v2.5.1":
        pass   # v2.5.1 has no switches
    return e


def record_project(bench, project, rid, block, pre, versions=None, extra=None):
    b1m, PL, py = setup(bench, project)
    rows = {i: r for b, p, i, sc, r, st in items() if b == bench and p == project}
    r = rows[rid]
    versions = versions or ["v2.5.1"] + ([] if pre["record_py_same"] else ["v2.6.0"]) + ["testmon"]
    for v in versions:
        tree = PL.make_tree("trackf-rec", r["parent"])
        b1m.use_targets(tree)
        if PL.CFG.get("sync"):
            PL.CFG["sync"](tree, py)
        b1m.to_parent(tree, r["parent"])
        shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
        d = os.path.join(WORKD, "rec", bench, project, v)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        job = os.path.join(d, "job.json")
        json.dump({"bench": bench, "project": project, "tree": tree, "dir": d, "parent": r["parent"],
                   "result": os.path.join(d, "result.json")}, open(job, "w"))
        c = child("record", v, job, bench, project, env_for(v, pre["release"]))
        rec = {"block": block, "bench": bench, "project": project, "id": rid, "version": v, "at": now(), **c,
               "result": jl(os.path.join(d, "result.json")),
               "covers": "both versions (record.py the same at both tags)" if v == "v2.5.1" and pre["record_py_same"]
               else v, **(extra or {}).get(v, {})}
        append("recordings.jsonl", rec)
        log("record", bench, project, v, c["rc"], (rec["result"] or {}).get("record_s"))
        shutil.rmtree(d, ignore_errors=True)   # the maps and databases are not kept: only the times
        b1m.to_parent(tree, r["parent"])


def run_item(k, bench, project, r, st, sc, block, pre):
    b1m, PL, py = setup(bench, project)
    p, c = r["parent"], r["id"]
    key = f"{bench}/{project}/{c}/{sc}"
    order = SETTINGS[k % 4:] + SETTINGS[:k % 4]
    rec = {"k": k, "key": key, "bench": bench, "project": project, "id": c, "sc": sc, "block": block, "at": now(),
           "order": order, "settings": {}}
    tree = PL.make_tree("trackf", p)
    b1m.use_targets(tree)
    if PL.CFG.get("sync"):
        PL.CFG["sync"](tree, py)
    t, tm = time.time(), time.monotonic()
    b1m.to_parent(tree, p)
    if sc == "S":
        b1m.apply_source(tree, p, c)
    else:
        b1m.apply_full(tree, p, c)
    rec["tree_prep_s"], rec["tree_prep_mono_s"] = round(time.time() - t, 3), round(time.monotonic() - tm, 3)
    d = os.path.join(WORKD, "sel", bench, project, re.sub(r"[^A-Za-z0-9_.-]+", "_", c), sc)
    os.makedirs(d, exist_ok=True)
    job = os.path.join(d, "job.json")
    json.dump({"bench": bench, "project": project, "id": c, "sc": sc, "tree": tree,
               "map": map_of(bench, project, r, PL),
               "stored": stored_files(bench, project, r, st, sc, PL),
               "out": {s: os.path.join(d, f"{s}.json") for s in SETTINGS}}, open(job, "w"))
    for s in order:
        if s == "testmon" and project in tm_not_timed():
            rec["settings"][s] = {"not_timed": tm_not_timed()[project]}
            continue
        cr = child("select", s, job, bench, project, env_for(s, pre["release"]))
        rec["settings"][s] = {**cr, **(jl(os.path.join(d, f"{s}.json")) or {"error": "no result"})}
    b1m.to_parent(tree, p)
    rec["differs"] = sorted(s for s, v in rec["settings"].items() if (v.get("compare") or {}).get("equal") is False)
    append("rows.jsonl", rec)
    log(f"[k {k}] {key}", " ".join(f"{s} {v.get('incl_base_s', v.get('selection_s'))}" for s, v in rec["settings"].items()),
        "differs: " + ",".join(rec["differs"]) if rec["differs"] else "")


def done_keys():
    disc = {b["block"] for b in lines("blocks.jsonl") if b.get("end") and b.get("discarded")}
    return {r["key"] for r in lines("rows.jsonl") if r.get("block") not in disc and all(
        v.get("rc") == 0 or (s == "testmon" and not testmon_timed(r)) for s, v in r["settings"].items())}


def makeup(projects, py):
    """(user, 2026-12-19, option a) the testmon make-up block: testmon's selection alone, timed on every item of the
    projects, in `py` (a copy of the environment without httpcore and httpx: regen_run.py prepare-env b1), with the
    block rules of `block` (5 quiet minutes first, discarded if another unit ran). Rows go to rows_makeup.jsonl, one
    per item, with the environment named; Track F's rows.jsonl is not touched."""
    os.environ["TRACKF_TM_PY"] = py
    pre = preflight()
    its = items()
    bid = time.strftime("M%Y%m%dT%H%M%SZ", time.gmtime())
    log("makeup", bid, projects, py, "settling")
    settle()
    append("blocks.jsonl", {"block": bid, "makeup": True, "projects": projects, "env": py, "start": clocks(),
                            "units_start": others(), **meminfo()})
    w = Watch()
    done = {r["key"] for r in lines("rows_makeup.jsonl") if (r["settings"].get("testmon") or {}).get("rc") == 0}
    try:
        for k, (bench, p, i, sc, r, st) in enumerate(its):
            if p not in projects or f"{bench}/{p}/{i}/{sc}" in done:
                continue
            b1m, PL, tpy = setup(bench, p)
            tree = PL.make_tree("trackf", r["parent"])
            b1m.use_targets(tree)
            if PL.CFG.get("sync"):   # as run_item, into the copy
                PL.CFG["sync"](tree, tpy)
            b1m.to_parent(tree, r["parent"])
            (b1m.apply_source if sc == "S" else b1m.apply_full)(tree, r["parent"], i)
            d = os.path.join(WORKD, "mk", bench, p, re.sub(r"[^A-Za-z0-9_.-]+", "_", i), sc)
            os.makedirs(d, exist_ok=True)
            job = os.path.join(d, "job.json")
            json.dump({"bench": bench, "project": p, "id": i, "sc": sc, "tree": tree, "map": map_of(bench, p, r, PL),
                       "stored": stored_files(bench, p, r, st, sc, PL),
                       "out": {s: os.path.join(d, f"{s}.json") for s in SETTINGS}}, open(job, "w"))
            cr = child("select", "testmon", job, bench, p, {**env_for("testmon", pre["release"]), "TRACKF_TM_PY": py})
            rec = {"k": k, "key": f"{bench}/{p}/{i}/{sc}", "bench": bench, "project": p, "id": i, "sc": sc,
                   "block": bid, "at": now(), "env": py, "makeup": True,
                   "settings": {"testmon": {**cr, **(jl(os.path.join(d, "testmon.json")) or {"error": "no result"})}}}
            append("rows_makeup.jsonl", rec)
            b1m.to_parent(tree, r["parent"])
            log(f"[makeup {k}] {rec['key']} testmon {rec['settings']['testmon'].get('selection_s')}")
    finally:
        seen = w.end()
        append("blocks.jsonl", {"block": bid, "makeup": True, "end": clocks(), "units_end": others(),
                                "others_seen": seen, **meminfo(), "discarded": bool(seen),
                                "why": ("other units ran: " + ", ".join(sorted(seen))) if seen else None})
        log("makeup", bid, "end", "DISCARDED" if seen else "kept")


def final(projects):
    """(user, 2026-12-22) setting v2.6.2 alone on every item of the projects, Track F's rules; rows_v262.jsonl."""
    pre = preflight()
    errs = []
    if git(WT262, "rev-parse", "HEAD") != C262:
        errs.append(f"{WT262} is not at {TAG262}")
    if git(WT262, "status", "--porcelain", "--", "src"):
        errs.append(f"{WT262}: src not clean")
    lack = [f for f in HARNESS if not os.path.exists(os.path.join(WT262, "research", "v2", f))]
    if lack:
        errs.append(f"{WT262}: harness files missing ({', '.join(lack)})")
    its = items()
    bad = [p for p in projects if p not in {p for _, p, *_ in its}]
    if bad:
        errs.append(f"unknown projects {bad}")
    if errs:
        sys.exit("trackf final: not started: " + "; ".join(errs))
    bid = time.strftime("V%Y%m%dT%H%M%SZ", time.gmtime())
    log("final", bid, projects, "settling")
    settle()
    aff = sorted(os.sched_getaffinity(0))
    append("blocks.jsonl", {"block": bid, "final": True, "setting": "v2.6.2", "tool_commit": C262, "projects": projects,
                            "start": clocks(), "units_start": others(), **meminfo(), "cpus": aff,
                            "kernel": os.uname().release, "boot_id": open("/proc/sys/kernel/random/boot_id").read().strip()})
    w = Watch()
    disc = {b["block"] for b in lines("blocks.jsonl") if b.get("end") and b.get("discarded")}
    done = {r["key"] for r in lines("rows_v262.jsonl") if r.get("block") not in disc and
            (r["settings"].get("v2.6.2") or {}).get("rc") == 0}
    try:
        for k, (bench, p, i, sc, r, st) in enumerate(its):
            if p not in projects or f"{bench}/{p}/{i}/{sc}" in done:
                continue
            b1m, PL, py = setup(bench, p)
            tree = PL.make_tree("trackf", r["parent"])
            b1m.use_targets(tree)
            if PL.CFG.get("sync"):
                PL.CFG["sync"](tree, py)
            t, tm = time.time(), time.monotonic()
            b1m.to_parent(tree, r["parent"])
            (b1m.apply_source if sc == "S" else b1m.apply_full)(tree, r["parent"], i)
            prep, prep_m = round(time.time() - t, 3), round(time.monotonic() - tm, 3)
            d = os.path.join(WORKD, "v262", bench, p, re.sub(r"[^A-Za-z0-9_.-]+", "_", i), sc)
            os.makedirs(d, exist_ok=True)
            job = os.path.join(d, "job.json")
            json.dump({"bench": bench, "project": p, "id": i, "sc": sc, "tree": tree, "map": map_of(bench, p, r, PL),
                       "stored": stored_files(bench, p, r, st, sc, PL),
                       "out": {"v2.6.2": os.path.join(d, "v2.6.2.json")}}, open(job, "w"))
            cr = child("select", "v2.6.2", job, bench, p, env_for("v2.6.2", pre["release"]))
            got = {**cr, **(jl(os.path.join(d, "v2.6.2.json")) or {"error": "no result"})}
            rec = {"k": k, "key": f"{bench}/{p}/{i}/{sc}", "bench": bench, "project": p, "id": i, "sc": sc,
                   "block": bid, "at": now(), "tree_prep_s": prep, "tree_prep_mono_s": prep_m, "cpus": aff,
                   "settings": {"v2.6.2": got},
                   "differs": (got.get("compare") or {}).get("equal") is False}
            append("rows_v262.jsonl", rec)
            b1m.to_parent(tree, r["parent"])
            log(f"[final {k}] {rec['key']} v2.6.2 {got.get('incl_base_s')} per change {got.get('per_change_s')}",
                "DIFFERS" if rec["differs"] else "")
    finally:
        seen = w.end()
        append("blocks.jsonl", {"block": bid, "final": True, "end": clocks(), "units_end": others(), "others_seen": seen,
                                **meminfo(), "boot_id_end": open("/proc/sys/kernel/random/boot_id").read().strip(),
                                "cpus_end": sorted(os.sched_getaffinity(0)), "discarded": bool(seen),
                                "why": ("other units ran: " + ", ".join(sorted(seen))) if seen else None})
        log("final", bid, "end", "DISCARDED" if seen else "kept")


def final_report():
    """results/trackf/V262.md from rows_v262.jsonl (kept blocks): per project, the final tool's figures beside Track F's
    v2.6.0 figures for the same items, and every row whose selection differs from the stored one."""
    import statistics as st_
    disc = {b["block"] for b in lines("blocks.jsonl") if b.get("end") and b.get("discarded")}
    rows = {}
    for r in lines("rows_v262.jsonl"):
        if r.get("block") not in disc and (r["settings"].get("v2.6.2") or {}).get("rc") == 0:
            rows[r["key"]] = r
    f26 = {r["key"]: r["settings"].get("v2.6.0") or {} for r in lines("rows.jsonl") if r.get("block") not in disc}
    plan_ = collections.Counter(f"{b}/{p}" for b, p, *_ in items())
    med = lambda xs: round(st_.median(xs), 3) if xs else None  # noqa: E731
    L = ["# Track F with the final tool (`proviso-v2.6.2`, setting v2.6.2)", "",
         "Selections only (no recording, no testmon), Track F's items and rules: one cold call per item in a new process, "
         ".dc-engine removed first; per change = the call less its per-base parts (base snapshot, import-only pass, "
         "per-base analyses). Compared with the stored v2.6.0 selection (Track E's side file). Seconds, medians over the "
         "project's items; Track F's v2.6.0 figures for the same items beside.", "",
         "| bench/project | items | timed | v2.6.2 whole call | v2.6.0 whole call (Track F) | v2.6.2 per change | v2.6.0 per change (Track F) | selection differs |",
         "|---|---|---|---|---|---|---|---|"]
    diffs = []
    for bp in sorted(plan_):
        rs = [r for k, r in rows.items() if k.startswith(bp + "/")]
        a = [r["settings"]["v2.6.2"] for r in rs]
        b = [f26.get(r["key"]) or {} for r in rs]
        nd = [r for r in rs if r["differs"]]
        diffs += nd
        L.append(f"| {bp} | {plan_[bp]} | {len(rs)} | {med([x['incl_base_s'] for x in a if x.get('incl_base_s') is not None])} | "
                 f"{med([x['incl_base_s'] for x in b if x.get('incl_base_s') is not None])} | "
                 f"{med([x['per_change_s'] for x in a if x.get('per_change_s') is not None])} | "
                 f"{med([x['per_change_s'] for x in b if x.get('per_change_s') is not None])} | {len(nd)} |")
    L += ["", f"Items timed: {len(rows)} of {sum(plan_.values())}.", "", "## Rows whose selection differs from the stored one", ""]
    if not diffs:
        L.append("None.")
    else:
        L += ["| row | scenario | more | fewer | whole suite (new, stored) | examples |", "|---|---|---|---|---|---|"]
        for r in diffs:
            c = r["settings"]["v2.6.2"].get("compare") or {}
            L.append(f"| {r['bench']}/{r['project']} {r['id'][:12]} | {r['sc']} | {c.get('more')} | {c.get('fewer')} | "
                     f"{c.get('full_suite')} | {', '.join((c.get('examples_more') or [])[:2] + (c.get('examples_fewer') or [])[:2])} |")
    open(os.path.join(OUTD, "V262.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:6]), f"... rows {len(rows)}, differ {len(diffs)}")


def rerecord(specs, reason=None):
    """(user, 2026-12-20) recordings timed again in a block of their own, with the block rules of `block` (5 quiet
    minutes first, discarded if another unit ran): specs like b1/pvlib:v2.5.1,testmon. Same pair as the recording it
    repeats (the project's first recordings.jsonl row); rows go to recordings.jsonl with rerecord and the time of the
    row they supersede (both kept)."""
    pre = preflight()
    old = lines("recordings.jsonl")
    bid = time.strftime("R%Y%m%dT%H%M%SZ", time.gmtime())
    log("rerecord", bid, specs, "settling")
    settle()
    append("blocks.jsonl", {"block": bid, "rerecord": True, "specs": specs, "start": clocks(),
                            "units_start": others(), **meminfo()})
    w = Watch()
    try:
        for spec in specs:
            bp, vs = spec.split(":", 1)
            bench, project = bp.split("/", 1)
            vs = vs.split(",")
            prior = [o for o in old if o["bench"] == bench and o["project"] == project and not o.get("rerecord")]
            rid = prior[0]["id"]
            extra = {v: {"rerecord": True, "supersedes_at": [o["at"] for o in prior if o["version"] == v],
                         **({"reason": reason} if reason else {})} for v in vs}
            record_project(bench, project, rid, bid, pre, versions=vs, extra=extra)
            log("rerecord", bid, spec, "done")
    finally:
        seen = w.end()
        append("blocks.jsonl", {"block": bid, "rerecord": True, "end": clocks(), "units_end": others(),
                                "others_seen": seen, **meminfo(), "discarded": bool(seen),
                                "why": ("other units ran: " + ", ".join(sorted(seen))) if seen else None})
        log("rerecord", bid, "end", "DISCARDED" if seen else "kept")


def tmcheck(project):
    """(user, 2026-12-19) before a project's block, outside any block: testmon's selection step on the project's first
    item, in the environment and interpreter the block uses (the same child and job as run_item). Valid when it
    returns 0; a package-list mismatch makes it fail. Nothing goes to rows.jsonl; the result goes to tmcheck.jsonl.
    Exit 0 valid, 4 not valid."""
    pre = preflight()
    its = [it for it in items() if it[1] == project]
    if not its:
        sys.exit(f"trackf: unknown project {project}")
    bench, p, c, sc, r, st = its[0]
    b1m, PL, py = setup(bench, project)
    tree = PL.make_tree("trackf-chk", r["parent"])
    b1m.use_targets(tree)
    if PL.CFG.get("sync"):
        PL.CFG["sync"](tree, py)
    b1m.to_parent(tree, r["parent"])
    (b1m.apply_source if sc == "S" else b1m.apply_full)(tree, r["parent"], c)
    d = os.path.join(WORKD, "chk", bench, project)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    job = os.path.join(d, "job.json")
    json.dump({"bench": bench, "project": project, "id": c, "sc": sc, "tree": tree,
               "map": map_of(bench, project, r, PL), "stored": stored_files(bench, project, r, st, sc, PL),
               "out": {s: os.path.join(d, f"{s}.json") for s in SETTINGS}}, open(job, "w"))
    cr = child("select", "testmon", job, bench, project, env_for("testmon", pre["release"]))
    res = jl(os.path.join(d, "testmon.json")) or {}
    why = None
    if cr["rc"]:
        m = re.search(r"RuntimeError: (.*)", cr["stderr"] or "")
        why = (m.group(1) if m else (cr["stderr"] or "")[-300:])[:600]
    out = {"at": now(), "bench": bench, "project": project, "id": c, "sc": sc, "python": py,
           "valid": cr["rc"] == 0, "status": res.get("status"), "why": why,
           "timing_planned": testmon_timed({"project": project})}
    append("tmcheck.jsonl", out)
    b1m.to_parent(tree, r["parent"])
    shutil.rmtree(d, ignore_errors=True)
    print(json.dumps(out)[:900])
    sys.exit(0 if out["valid"] else 4)


def block(projects):
    pre = preflight()
    its = items()
    known = {p for _, p, *_ in its}
    bad = [p for p in projects if p not in known]
    if bad:
        sys.exit(f"trackf: unknown projects {bad}")
    bid = time.strftime("B%Y%m%dT%H%M%SZ", time.gmtime())
    log("block", bid, projects, "settling")
    settle()
    start = {"block": bid, "projects": projects, "start": clocks(), "units_start": others(), **meminfo(),
             "kernel": os.uname().release, "boot_id": open("/proc/sys/kernel/random/boot_id").read().strip(),
             "code": {k: v for k, v in pre.items() if k != "release"}}
    append("blocks.jsonl", start)
    w = Watch()
    done = done_keys()
    try:
        for proj in projects:
            mine = [(k, it) for k, it in enumerate(its) if it[1] == proj]
            first = mine[0][1]
            record_project(first[0], proj, first[2], bid, pre)
            for k, (bench, p, i, sc, r, st) in mine:
                if f"{bench}/{p}/{i}/{sc}" in done:
                    continue
                run_item(k, bench, p, r, st, sc, bid, pre)
    finally:
        seen = w.end()
        end = {"block": bid, "end": clocks(), "units_end": others(), "others_seen": seen, **meminfo(),
               "boot_id_end": open("/proc/sys/kernel/random/boot_id").read().strip(),
               "discarded": bool(seen), "why": ("other units ran: " + ", ".join(sorted(seen))) if seen else None}
        append("blocks.jsonl", end)
        log("block", bid, "end", "DISCARDED: " + end["why"] if seen else "kept")


def status():
    d = jl(os.path.join(OUTD, "plan.json")) or plan()
    done = done_keys()
    per = collections.Counter((it["bench"], it["project"]) for it in d["items"])
    got = collections.Counter((it["bench"], it["project"]) for it in d["items"]
                              if f"{it['bench']}/{it['project']}/{it['id']}/{it['sc']}" in done)
    for k in sorted(per):
        print(f"{k[0]:8} {k[1]:20} {got[k]:4} / {per[k]}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "plan":
        plan("--write" in a)
    elif a[0] == "block" and len(a) > 1:
        block(a[1:])
    elif a[0] == "status":
        status()
    elif a[0] == "tmcheck" and len(a) == 2:
        tmcheck(a[1])
    elif a[0] == "rerecord" and len(a) > 3 and a[1] == "--reason":
        rerecord(a[3:], a[2])
    elif a[0] == "rerecord" and len(a) > 1:
        rerecord(a[1:])
    elif a[0] == "final-report":
        final_report()
    elif a[0] == "final" and len(a) > 1:
        final(a[1:])
    elif a[0] == "makeup" and len(a) > 2:
        makeup(a[2:], a[1])
    elif a[0] == "select" and len(a) == 3:
        step_select(a[1], a[2])
    elif a[0] == "record" and len(a) == 3:
        step_record(a[1], a[2])
    else:
        sys.exit(__doc__)
