"""B1: real, consecutive commit history (evaluation plan: RQ1 effectiveness, RQ2 import-time changes, RQ4 ablation,
RQ7 overhead). Every tool runs on the same commit pairs, in the same environment, with Proviso frozen (v2.3.1).

Commit pairs (parent P, commit C):
  history  projects: the most recent commits on the main branch (first parent) up to a fixed point, newest first, that
           change at least one non-test Python file of the package (not docs/conf.py, scripts, ...); a pair counts only if the suite runs at P ("builds": outcomes for
           at least half of the test files). The first N pairs that build are kept; skipped ones are reported.
  namerts  NameRTS's ten projects: its own published commit pairs (true_parent, current), not reselected, plus its
           ground truth (tests_to_run) and published selection, so its four metrics can be computed side by side.

Per pair, at P: a plain run of the suite (outcomes, per-test times), Proviso's dependency map, and the other tools'
data (testmon database, NameRTS cache, TDAD index), each timed (RQ7). Then two scenarios, each selected by every tool
and run in full:
  S  "behaviour change": the commit's non-test changes applied to P, with P's tests (old tests see new behaviour);
  F  "full commit": the whole commit, its own tests included (B1_FULL=0 leaves it out).
Ground truth, reported separately:
  affected   tests that run changed code, from the recording at P: "exec" (code that runs at import counts as run
             by every test; Proviso's traditional variant, Ekstazi's rule) and "func" (tests that ran a modified
             function: NameRTS's SafeR reference); per test and per test file
  failures   tests failing after the change that passed at P, confirmed: fail in all 3 re-runs of the scenario and
             pass in all 3 re-runs at P (otherwise flaky: excluded and counted). Tests new in the scenario cannot be
             selected from P's data by any tool and are excluded (counted).
Tools: run_all, proviso, traditional (Proviso's variant), testmon, namerts, tdad, ekstap (when installed), and Proviso
with one part off per ablation part (selection-only parts, on the same map; B1_ABLATE=part,part or "all", default
none). A tool that is not installed or fails on a pair gets {"error": ...} in the row, not a guess. In scenario F the
tests of test files the commit adds or edits are counted as selected for every tool (a changed test file runs anyway).

Usage:
  python research/v2/b1.py PROJECT [N] [--workers W]       # resumable; rows in results/b1/<PROJECT>/rows.w*.jsonl
  python research/v2/b1.py PROJECT --list [N]              # the candidate pairs only
  python research/v2/b1.py report [PROJECT ...]            # results/b1/report.md
Env: PROVISO_WORK, PROVISO_WORKERS (cores for one map recording), PROVISO_TEST_TIMEOUT (seconds per suite run,
default 1800 here), B1_FULL (1), B1_ABLATE, B1_RERUNS (3), NAMERTS_HOME, TDAD_SRC, EKSTAP_HOME."""
from __future__ import annotations

import collections
import glob
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("PROVISO_TEST_TIMEOUT", "1800")
import pipeline as PL  # noqa: E402
import rts as SEL  # noqa: E402
import nrbench as NB  # noqa: E402
from dc_engine import impact as I  # noqa: E402

FULL = os.environ.get("B1_FULL", "1") != "0"
RERUNS = int(os.environ.get("B1_RERUNS", "3"))
SELECTION_PARTS = ["snapshot", "docs", "hints", "callers", "bindings", "newfiles", "conftest", "byname", "config",
                   "data", "syntax", "files"]
_ab = os.environ.get("B1_ABLATE", "")
ABLATE = SELECTION_PARTS if _ab == "all" else [p for p in _ab.split(",") if p]
OUT = os.environ.get("B1_OUT") or os.path.join(HERE, "results", "b1")   # dry runs: B1_OUT=results_smoke/b1

# --------------------------------------------------------------------------------------------- projects
# History projects: the full suite of each (targets as the project runs its own tests). until = the newest commit
# considered (a hash, or a date resolved on the main branch's first-parent history). For our four projects the pinned
# commits of the main benchmark; new held-out projects get a date fixed before their first run.
_D = dict(mutate=None, pythonpath=[], pytest_args=[], before_test="", pip=[])
PROJECTS = {
    "sqlglot": {**PL.REPOS["sqlglot"], "source": "history", "until": PL.REPOS["sqlglot"]["commit"]},
    "pygments": {**PL.REPOS["pygments"], "source": "history", "until": PL.REPOS["pygments"]["commit"]},
    "datasette": {**PL.REPOS["datasette"], "source": "history", "until": PL.REPOS["datasette"]["commit"]},
    # the whole suite (the main benchmark measured test/base and test/sql only)
    "sqlalchemy": {**PL.REPOS["sqlalchemy"], "targets": ["test"], "source": "history",
                   "until": PL.REPOS["sqlalchemy"]["commit"]},
}
for _name, _c in NB.PROJECTS.items():   # NameRTS's projects: its commit pairs, its targets
    PROJECTS[_name] = {**_D, "url": _c["url"], "commit": None, "pkg": _c["pkg"], "targets": _c["targets"],
                       "test_dirs": "tests", "nr_repo": _name, "source": "namerts", "sync": _c.get("sync")}
PROJECTS["sympy"]["pytest_args"] = ["-o", "addopts=", "-p", "noslow"]
PROJECTS["sympy"]["before_test"] = "sympy.core.cache:clear_cache"


def use(name):
    PL.REPOS.setdefault(name, PROJECTS[name])
    PL.REPOS[name] = {**PL.REPOS[name], **PROJECTS[name]}
    PL.use(name)
    os.makedirs(res(), exist_ok=True)


def res():
    return os.path.join(OUT, PL.REPO)


def log(*a):
    print(time.strftime("%H:%M:%S"), PL.REPO, *a, flush=True)


# --------------------------------------------------------------------------------------------- commit pairs

def _resolve_until(src, until):
    if re.fullmatch(r"[0-9a-f]{7,40}", until or ""):
        return until
    head = PL.git(src, "symbolic-ref", "--short", "refs/remotes/origin/HEAD").strip() or "HEAD"
    got = PL.git(src, "rev-list", "-1", "--first-parent", f"--before={until}", head).strip()
    if not got:
        raise RuntimeError(f"no commit on {head} before {until}")
    return got


def candidates(limit):
    """[(P, C, info)] newest first."""
    C = PL.CFG
    if C["source"] == "namerts":
        got = [(p["true_parent"], p["current"], {"namerts_gt": p["gt"], "namerts_total": p["total_tests"],
                                                  "namerts_published": p["namerts"]}) for p in NB.pairs(PL.REPO)][:limit]
        # pairs can name commits outside the clone's branches (merged PR heads): fetch them by hash, as nrbench does,
        # into the source clone the trees are cloned from
        NB.ensure_commits(PL.src_repo(), *[x for p, c, _ in got for x in (p, c)])
        return got
    src = PL.src_repo()
    until = _resolve_until(src, C["until"])
    out = []
    for line in PL.git(src, "log", "--first-parent", "--format=%H %P", until).splitlines():
        h, *parents = line.split()
        if not parents:
            break
        names = PL.git(src, "diff", "--name-only", "--no-renames", parents[0], h).split()
        pkg = C["pkg"].rstrip("/") + "/"
        if any(f.startswith(pkg) and f.endswith(".py") and not I._is_test_path(f) for f in names):
            out.append((parents[0], h, {"merge": len(parents) > 1, "files": len(names)}))
        if len(out) >= limit:
            break
    return out


def _changed(tree, p, c):
    """[(status, path)] of P..C, renames as delete + add."""
    out = []
    for line in PL.git(tree, "diff", "--name-status", "--no-renames", p, c).splitlines():
        st, f = line.split("\t", 1)
        out.append((st[0], f))
    return out


def apply_source(tree, p, c):
    """Scenario S: the commit's non-test changes on P (test files stay as at P). Returns the changed paths."""
    PL.reset(tree)
    PL.git(tree, "checkout", "-q", "-f", p, check=True)
    done = []
    for st, f in _changed(tree, p, c):
        if I._is_test_path(f):
            continue
        path = os.path.join(tree, f)
        if st == "D":
            if os.path.exists(path):
                os.remove(path)
        else:
            blob = subprocess.run(["git", "show", f"{c}:{f}"], cwd=tree, capture_output=True)
            if blob.returncode == 0:
                os.makedirs(os.path.dirname(path) or tree, exist_ok=True)
                open(path, "wb").write(blob.stdout)
        done.append(f)
    return done


def apply_full(tree, p, c):
    """Scenario F: the whole commit on P (HEAD stays at P). Returns paths restored by NameRTS's put_current."""
    return NB.put_current(tree, p, c)


# (2026-12-03, user) files an install generates into the tree that the package needs at import, kept by to_parent's
# clean: pytest's src/_pytest/_version.py (setuptools_scm). Before, the clean before B1b's scenario R removed it and
# pytest no longer imported there (all 7 B1b pytest rows had R with 0 outcomes). A path that does not exist is a no-op.
KEEP_ON_CLEAN = ["src/_pytest/_version.py"]


def to_parent(tree, p):
    PL.reset(tree)
    PL.git(tree, "checkout", "-q", "-f", p, check=True)
    PL.git(tree, "clean", "-fdqx", "-e", ".dc-engine", "-e", ".tdad", *sum((["-e", k] for k in KEEP_ON_CLEAN), []))


# --------------------------------------------------------------------------------------------- environment

_FP = None


def fingerprint():
    """The interpreter and every installed distribution (name==version), hashed: rows of one project must share it."""
    global _FP
    if _FP is None:
        r = subprocess.run([PL.PY, "-c", "import sys,importlib.metadata as m;print(sys.version.split()[0]);"
                            "print('\\n'.join(sorted(f'{d.metadata[\"Name\"]}=={d.version}' for d in m.distributions()"
                            " if d.metadata['Name'])))"], capture_output=True, text=True)
        lines = r.stdout.splitlines()
        _FP = {"python": lines[0] if lines else "?", "packages": len(lines) - 1,
               "hash": hashlib.sha256(r.stdout.encode()).hexdigest()[:16]}
    return _FP


_PV = None


def proviso_version():
    """The Proviso code the rows come from: impact's VERSION, the commit of src/ and whether src/ had local edits
    (rows of one benchmark must all come from the frozen version)."""
    global _PV
    if _PV is None:
        root = os.path.dirname(os.path.dirname(HERE))
        # the frozen version's tagged commit when src/ is identical to it, else the last commit that changed src/
        # (not HEAD: results commits move HEAD between and during benchmark runs)
        # (2026-11-28) the frozen versions in order, newest first: v2.3.2 (fingerprint fix) took over from v2.3.1
        tags = [os.environ["PROVISO_TAG"]] if os.environ.get("PROVISO_TAG") else ["proviso-v2.3.2", "proviso-v2.3.1"]
        commit, tag = "", None
        for t in tags:
            tagged = PL.git(root, "rev-parse", "-q", "--verify", f"refs/tags/{t}^{{commit}}").strip()
            if tagged and subprocess.run(["git", "diff", "--quiet", tagged, "HEAD", "--", "src"], cwd=root).returncode == 0:
                commit, tag = tagged, t
                break
        commit = commit or PL.git(root, "log", "-1", "--format=%H", "--", "src").strip()
        _PV = {"version": I.VERSION, "commit": commit[:12], "tag": tag,
               "src_dirty": bool(PL.git(root, "status", "--porcelain", "--", "src").strip())}
    return _PV


_EK = None


def ekstap_on():
    """EkstaP (NameRTS's file-level baseline, EkstaziP) runs when NameRTS is installed and it is switched on for the run:
    B1_EKSTAP=1, or the file $PROVISO_WORK/ekstap.on. Read once per process, so every row of one project agrees."""
    global _EK
    if _EK is None:
        _EK = PL.nr_available() and (os.environ.get("B1_EKSTAP") == "1" or
                                     os.path.exists(os.path.join(PL.BASE_WORK, "ekstap.on")))
    return _EK


def ekstap(action, tree, cache):
    """EkstaP through research/v2/ekstap_driver.py, in the environment NameRTS runs in (pipeline.namerts)."""
    e = {**os.environ, **PL.nr_env(), "PROVISO_PY": PL.PY,
         "PATH": os.path.dirname(PL.PY) + os.pathsep + os.environ.get("PATH", ""),
         "NAMERTS_EXTRA_PATH": os.pathsep.join([os.path.join(tree, p) for p in PL.CFG["pythonpath"]] + [PL.PLUG] +
                                               [x for x in os.environ.get("PROVISO_EXTRA_PATH", "").split(os.pathsep)
                                                if x])}
    if action == "init" and os.path.isfile(os.path.join(cache, "dependencies.json")):
        return cache   # recorded at this parent by an earlier, interrupted run of the pair
    r = subprocess.run([PL.PY, os.path.join(HERE, "ekstap_driver.py"), action, tree, cache, PL.CFG["nr_repo"]],
                       capture_output=True, text=True, env=e, timeout=14400)
    if action == "select":
        for line in r.stdout.splitlines():
            if line.startswith("EKSTAP_SELECTED "):
                return json.loads(line[len("EKSTAP_SELECTED "):])
        raise RuntimeError("EkstaP selection failed: " + (r.stdout + r.stderr)[-600:])
    if not os.path.isfile(os.path.join(cache, "dependencies.json")):
        raise RuntimeError("EkstaP init failed: " + (r.stdout + r.stderr)[-600:])
    return cache


def tools_available():
    return {"testmon": subprocess.run([PL.PY, "-c", "import testmon"], capture_output=True).returncode == 0,
            "namerts": PL.nr_available(),
            "tdad": os.path.isdir(os.environ.get("TDAD_SRC", os.path.expanduser("~/proviso-work/v2/TDAD/tdad/src"))),
            "ekstap": ekstap_on()}


# --------------------------------------------------------------------------------------------- one pair

def covmap_at(tree, out, commit, workers=None):
    """Proviso's map of tree at commit; a map left from an earlier run is reused only if it was recorded at that
    commit (else it is recorded again)."""
    old = PL.jload(out, None)
    if old is not None and (old.get("__base__") or {}).get("commit") != commit:
        os.remove(out)
    return PL.covmap(tree, out, workers)


def _files(ns):
    return {n.split("::", 1)[0] for n in ns}


def skip_alarm(name, files, kind="B1", key=lambda r: True):
    """(2026-12-02) A project (B1b: a repository) whose first 3 finished pairs of this run are all unusable (skip or
    error) stops: a GUARD EVENT goes to overnight.log and a stop file makes the workers leave the project, so 50
    skipped pairs cannot pass silently again (B1 xarray, 2026-12-01). Returns True when the project is stopped."""
    stop = os.path.join(PL.WORK, f"{kind.lower()}-stop-{name}")
    if os.path.exists(stop):
        return True
    fmt = PL.ROW_FORMAT
    rs = []
    for f in files:
        for line in open(f) if os.path.exists(f) else []:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("format") == fmt and key(r):
                rs.append(r)
    if len(rs) >= 3 and not any(r.get("status") == "ok" for r in rs):
        why = sorted({(r.get("why") or r.get("error") or "")[:120] for r in rs})
        with open(stop, "w") as fh:
            fh.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows": len(rs), "why": why}) + "\n")
        with open(os.path.expanduser("~/proviso-logs/overnight.log"), "a") as fh:
            fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + f" GUARD EVENT: {kind} {name}: its first "
                     f"{len(rs)} pairs are all unusable ({'; '.join(why)[:300]}); the project is stopped ({stop})\n")
        return True
    return False


def _od_cell(name, bb, sc, t, kind="b1"):
    """(2026-12-01) Missed pairs / missed tests with the pair's order-dependent failing tests left out (orderdep.py);
    the existing counts are not changed."""
    try:
        import orderdep as OD
    except ImportError:
        return "-"
    w = [OD.missed_wo(kind, name, r["id"], r[sc]["tools"][t].get("missed")) for r in bb]
    return f"{sum(bool(x) for x in w)} / {sum(len(x) for x in w)}"


# (user, 2026-12-09) the reports' main scoring is the visible rule; the original rule is shown beside it
SCORING_LINE = ("**Scoring:** the visible rule is the main scoring (`missed_visible`: a test file that fails to import or "
                "collect counts as caught when the tool's own run of its selection shows the error; "
                "results/SCORING_VISIBLE.md); the original rule (`missed`: caught only when a test of that file in the "
                "universe is selected) is shown beside it. An entry without `missed_visible` is scored by `missed` and "
                "marked \"not yet re-scored\".")


def _vis_main(bb, sc, t):
    """(pairs with a miss, tests missed, entries without missed_visible) under the visible rule"""
    vm = [(r[sc]["tools"][t].get("missed_visible", r[sc]["tools"][t].get("missed")) or []) for r in bb]
    return sum(bool(x) for x in vm), sum(map(len, vm)), sum(1 for r in bb if "missed_visible" not in r[sc]["tools"][t])


def _vis_cells(bb, sc, t, name, kind="b1"):
    """(2026-12-03, user) The visible rule's cells beside the original (visible.py)."""
    try:
        import visible
        return visible.report_cells(bb, sc, t, kind, name)
    except Exception as e:  # noqa: BLE001
        return (f"n/a: {repr(e)[:40]}", "")


def _stall_line(name, rs):
    """(2026-12-01) The project's recorder stalls (recwatch) and its pairs marked "recorder stalled"."""
    try:
        import recwatch
        n = recwatch.counts().get(name, 0)
    except Exception:  # noqa: BLE001
        n = 0
    marked = sum(r.get("status") == "recorder stalled" for r in rs)
    retried = sum(bool(r.get("recorder_stalls")) for r in rs if r.get("status") == "ok")
    return (f"Recorder stalls (recwatch): {n}; pairs marked recorder stalled: {marked}; pairs whose recording was "
            f"retried after a stall: {retried} (their timing is not used for overhead).")


def _timed(fn, *a):
    t = time.time()
    v = fn(*a)
    return v, round(time.time() - t, 2)


_LAST_RAW = [None]   # (2026-11-28) _proviso's last selection before the cut to the universe (None: the full suite)


def save_selections(d, which, raw):
    """(2026-11-28) Every tool's full selection for one scenario (as the tool returned it, before the cut to the
    universe: test ids for ValueRTS, its traditional variant and testmon, test files for NameRTS and EkstaP, TDAD's
    node-id bases; None = the full suite) in a side file of the pair, so that re-scoring never needs a tool rerun.
    Returns the reference stored in the row."""
    path = os.path.join(d, f"{which}_selections.json")
    PL.jdump(raw, path)
    return {"file": os.path.relpath(path, PL.BASE_WORK),
            "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()[:16],
            "tools": sorted(raw)}


def _proviso(tree, cov, universe, off=None):
    """(selected set or None for the full suite, why, cold seconds, warm seconds). Cold includes taking the new
    commit's import-time snapshot (the first selection after a change); warm is a second call (the cache in use)."""
    old = os.environ.get("PROVISO_OFF")
    if off:
        os.environ["PROVISO_OFF"] = off
    try:
        t = time.time()
        I.selection(tree, cov, PL.PY)
        cold = time.time() - t
        t = time.time()
        sel, why = I.selection(tree, cov, PL.PY)
        warm = time.time() - t
        _LAST_RAW[0] = None if sel is None else sorted(sel)   # the full selection, before the cut to the universe
    finally:
        if off:
            if old is None:
                os.environ.pop("PROVISO_OFF", None)
            else:
                os.environ["PROVISO_OFF"] = old
    return (None if sel is None else PL.within(sel, universe)), why, round(cold, 2), round(warm, 2)


def selections(tree, cov, universe, assets, p, apply_to, changed_src, rename=None):
    """{tool: set of selected tests (within universe) | {"error": ...}} and per-tool extras (times, reasons).
    apply_to(t) puts another tree at P (NameRTS's) into the same changed state as `tree`. rename (2026-12-03, the
    ValueRTS-only redo): a test id from a tool run in another tree than the universe's is renamed to the universe's
    tree path before the cut (testmon's ids; the map's are renamed by the caller)."""
    sets, extra = {"run_all": set(universe)}, {}
    raw = {}   # (2026-11-28) each tool's full selection before the cut to the universe (save_selections)
    s, why, cold, warm = _proviso(tree, cov, universe)
    raw["proviso"] = _LAST_RAW[0]
    sets["proviso"] = set(universe) if s is None else s
    extra["proviso"] = {"full": s is None, "reason": why.get("reason"), "selection_cold_s": cold,
                        "selection_s": warm, "changed_functions": len(why.get("changed_functions", [])),
                        "import_state_changed": len(why.get("import_state_changed", []))}
    tsel, twhy = PL._traditional_selection(tree, cov)
    raw["traditional"] = None if tsel is None else sorted(tsel)
    sets["traditional"] = set(universe) if tsel is None else PL.within(tsel, universe)
    extra["traditional"] = {"full": tsel is None, "reason": twhy.get("reason")}
    for part in ABLATE:
        s, why, _, warm = _proviso(tree, cov, universe, part)
        raw[f"proviso-{part}"] = _LAST_RAW[0]
        sets[f"proviso-{part}"] = set(universe) if s is None else s
        extra[f"proviso-{part}"] = {"full": s is None, "selection_s": warm}
    always = {n for n in universe if n.split("::", 1)[0] in set(PL._noext_test_files(tree))}
    extra["_raw"] = raw
    if assets.get("testmon"):
        try:
            got, secs = _timed(PL.testmon_select, tree, assets["testmon"])
            raw["testmon"] = sorted(got)
            errs = getattr(PL, "TESTMON_LAST", {}).get("collect_errors")   # (2026-12-03, user) its run's collection errors
            raw["testmon_collect_errors"] = errs
            if rename:
                got = [rename(n) for n in got]
            raw["testmon_always_added"] = sorted(always)
            sets["testmon"] = (set(got) & universe) | always
            extra["testmon"] = {"selection_s": secs, "collect_errors": errs,
                                # (2026-12-05, user) testmon's own status: its message says when its selection was
                                # deactivated (by -m, -k, --lf), in which case it keeps every collected test
                                "status": getattr(PL, "TESTMON_LAST", {}).get("status")}
        except Exception as e:  # noqa: BLE001
            sets["testmon"] = {"error": repr(e)[:300]}
    elif "testmon_error" in assets:
        sets["testmon"] = {"error": assets["testmon_error"]}
    if assets.get("nr_cache"):
        try:
            apply_to(assets["nr_tree"])
            got, secs = _timed(PL.namerts, "select", assets["nr_tree"], assets["nr_cache"])
            raw["namerts"] = sorted(got)
            sets["namerts"] = {n for n in universe if n.split("::", 1)[0] in set(got)}
            extra["namerts"] = {"selection_s": secs, "files": len(set(got))}
            if assets.get("nr_did_not_run"):   # kept for the record, never counted (reports leave it out)
                extra["namerts"]["did_not_run"] = assets["nr_did_not_run"]
        except Exception as e:  # noqa: BLE001
            sets["namerts"] = {"error": repr(e)[:300]}
        finally:
            to_parent(assets["nr_tree"], p)
    elif "nr_error" in assets:
        sets["namerts"] = {"error": assets["nr_error"]}
    if assets.get("tdad_tree"):
        try:
            import tdad_select as T
            got, secs = _timed(T.select, assets["tdad_tree"], changed_src, 50)
            raw["tdad"] = sorted(got)
            sets["tdad"] = T.expand(got, universe)
            extra["tdad"] = {"selection_s": secs}
        except Exception as e:  # noqa: BLE001
            sets["tdad"] = {"error": repr(e)[:300]}
    elif "tdad_error" in assets:
        sets["tdad"] = {"error": assets["tdad_error"]}
    if assets.get("ek_cache"):
        try:
            apply_to(assets["ek_tree"])
            got, secs = _timed(ekstap, "select", assets["ek_tree"], assets["ek_cache"])
            raw["ekstap"] = sorted(got)
            sets["ekstap"] = {n for n in universe if n.split("::", 1)[0] in set(got)}
            extra["ekstap"] = {"selection_s": secs, "files": len(set(got))}
            if assets.get("ek_did_not_run"):
                extra["ekstap"]["did_not_run"] = assets["ek_did_not_run"]
        except Exception as e:  # noqa: BLE001
            sets["ekstap"] = {"error": repr(e)[:300]}
        finally:
            to_parent(assets["ek_tree"], p)
    elif "ek_error" in assets:
        sets["ekstap"] = {"error": assets["ek_error"]}
    return sets, extra


def affected(tree, cov, universe):
    """The 'affected tests' references for the current change (see the module docstring)."""
    ch = SEL.Change(tree, [PL.CFG["pkg"]])
    tsel, _ = PL._traditional_selection(tree, cov)
    ref = {"exec": set(universe) if tsel is None else PL.within(tsel, universe)}
    if ch.new_files:   # a new source file: no recorded test can have run it; "func" is undefined
        ref["func"] = None
    else:
        funcs, _ = ch.units()
        ref["func"] = {n for n in universe if I.test_funcs(cov, n) & funcs}
    return ref, ch


def confirm(tree, failing_now, p, c, scenario, d):
    """(confirmed, flaky_in_scenario, flaky_at_parent): re-run the failing tests' files RERUNS times in the scenario
    and RERUNS times at P."""
    if not failing_now:
        return [], [], []
    targets = PL._rerun_targets(failing_now)
    still = set(failing_now)
    for k in range(RERUNS):
        out = PL.run_tests(tree, os.path.join(d, f"rerun_{scenario}{k}.json"), targets)
        still &= set(PL._still_failing(sorted(still), out)) if out else still
    flaky_s = sorted(set(failing_now) - still)
    to_parent(tree, p)
    at_parent = set()
    for k in range(RERUNS):
        out = PL.run_tests(tree, os.path.join(d, f"rerun_P{scenario}{k}.json"), targets)
        at_parent |= {t for t in still if t in out and not out[t][0]}
    return sorted(still - at_parent), flaky_s, sorted(at_parent)


def score(sets, extra, universe, plain, truth, ref, edited_tests=()):
    T = lambda ns: sum(plain.get(n, 0) for n in ns)
    tot = T(universe) or 1e-9
    files_all = _files(universe)
    edited = {n for n in universe if n.split("::", 1)[0] in set(edited_tests)}
    out = {}
    for name, s in sets.items():
        if isinstance(s, dict):
            out[name] = s
            continue
        s = s | edited
        f = _files(s)
        r = {"selected": len(s), "files": len(f), "testr": round(1 - len(f) / max(1, len(files_all)), 4),
             "time_share": round(T(s) / tot, 4), "test_s": round(T(s), 2),
             "missed": SEL.missed(truth, s)}
        for k, v in ref.items():
            if v is None:
                continue
            r[f"skipped_{k}"] = len(v - s)
            r[f"skipped_{k}_files"] = len(_files(v) - f)
        r.update(extra.get(name, {}))
        out[name] = r
    return out


def add_missing(sets, missing):
    """Universe tests the map lacks count as selected by ValueRTS, its traditional variant and its ablation variants."""
    for t in ("proviso", "traditional", *(f"proviso-{part}" for part in ABLATE)):
        if missing and isinstance(sets.get(t), set):
            sets[t] = sets[t] | set(missing)


def scenario(tree, cov, universe, plain, base_fail, assets, p, c, which, d, missing=()):
    if which == "S":
        changed = apply_source(tree, p, c)
        restored = []
    else:
        restored = apply_full(tree, p, c)
        changed = [f for _, f in _changed(tree, p, c)]
    ref, ch = affected(tree, cov, universe)
    apply_to = (lambda t: apply_source(t, p, c)) if which == "S" else (lambda t: apply_full(t, p, c))
    sets, extra = selections(tree, cov, universe, assets, p, apply_to, ch.files or changed)
    add_missing(sets, missing)
    raw = extra.pop("_raw", {})
    sel_ref = save_selections(d, which, raw)
    t = time.time()
    try:
        outc = PL.run_tests(tree, os.path.join(d, f"{which}_outcomes.json"))
    except subprocess.TimeoutExpired:
        return {"timeout": True, "changed": len(changed)}
    run_s = round(time.time() - t, 1)
    ok = PL.ok_filter(base_fail)
    fails = sorted(n for n in PL.failing(outc) if ok(n))
    new = sorted(n for n in fails if n not in universe and not ("::" not in n and n in _files(universe)))
    fails = [n for n in fails if n not in new]
    conf, flaky_s, flaky_p = confirm(tree, fails, p, c, which, d)
    edited_tests = [f for f in changed if I._is_test_path(f) and f.endswith(".py")] if which == "F" else []
    out = {"changed": len(changed), "changed_src_py": len(ch.files), "new_source_files": len(ch.new_files),
           "run_s": run_s, "outcomes": len(outc), "failing": conf, "flaky": flaky_s, "flaky_at_parent": flaky_p,
           "new_tests_failing": len(new), "ref": {k: (None if v is None else len(v)) for k, v in ref.items()},
           "ref_files": {k: (None if v is None else len(_files(v))) for k, v in ref.items()},
           "tree_repaired": restored[:20], "selections": sel_ref,
           "tools": score(sets, extra, universe, plain, conf, ref, edited_tests)}
    try:   # (2026-12-03, user) the visible rule beside the original: missed_visible, visible_rule (never fails a pair)
        import visible
        visible.annotate_new(out, raw)
    except Exception as e:  # noqa: BLE001
        out["visible_rule"] = {"error": repr(e)[:300]}
    return out


def prepare_assets(tree, p, i, d, avail, side_tree=None):
    """The other tools' data at P, each timed; errors are kept for the rows. side_tree(name) makes another tree at P
    (default: a clone of the project at P; B1b passes clones of its own tree, whose P exists only there)."""
    side_tree = side_tree or (lambda name: PL.make_tree(name, p))
    a, secs = {}, {}
    if avail["testmon"]:
        try:
            t = time.time()
            db = PL.testmon(tree, os.path.join(d, "testmondata"))
            secs["testmon_record_s"] = round(time.time() - t, 1)
            if db:
                a["testmon"] = db
            else:
                a["testmon_error"] = "testmon recorded no executions"
        except Exception as e:  # noqa: BLE001
            a["testmon_error"] = repr(e)[:300]
    else:
        a["testmon_error"] = "not installed"
    if avail["namerts"]:
        try:
            nr_tree = side_tree(f"b1-nr-w{i}")
            t = time.time()
            a["nr_cache"] = PL.nrinit(nr_tree, os.path.join(d, "nr-cache"))
            secs["namerts_init_s"] = round(time.time() - t, 1)
            a["nr_tree"] = nr_tree
            dnr = tool_run_interrupted(nr_tree, t)
            if dnr:
                a["nr_did_not_run"] = dnr
        except Exception as e:  # noqa: BLE001
            a["nr_error"] = repr(e)[:300]
    else:
        a["nr_error"] = "not installed"
    if avail.get("ekstap"):   # its own tree: EkstaziP writes its logger into the tree's conftest.py
        try:
            ek_tree = side_tree(f"b1-ek-w{i}")
            t = time.time()
            a["ek_cache"] = ekstap("init", ek_tree, os.path.join(d, "ek-cache"))
            secs["ekstap_init_s"] = round(time.time() - t, 1)
            a["ek_tree"] = ek_tree
            dnr = tool_run_interrupted(ek_tree, t)
            if dnr:
                a["ek_did_not_run"] = dnr
        except Exception as e:  # noqa: BLE001
            a["ek_error"] = repr(e)[:300]
    if avail["tdad"] and PL.REPO not in PL.TDAD_SKIP:
        try:
            import tdad_select as T
            tt = side_tree(f"b1-tdad-w{i}")
            import shutil
            shutil.rmtree(os.path.join(tt, ".tdad"), ignore_errors=True)
            t = time.time()
            T.index(tt)
            secs["tdad_index_s"] = round(time.time() - t, 1)
            a["tdad_tree"] = tt
        except Exception as e:  # noqa: BLE001
            a["tdad_error"] = repr(e)[:300]
    else:
        a["tdad_error"] = PL.TDAD_SKIP.get(PL.REPO, "not installed")
    return a, secs


_TRI_XARGS = "bash -c 'xargs -a tests_to_run.txt pytest"
_TRI_INTERRUPTED = re.compile(r"Interrupted: \d+ errors? during collection")
_TRI_ERROR = re.compile(r"ERROR (\S+) - ([^\n]{0,80})")
_TRI_ANSI = re.compile(r"\x1b\[[0-9;]*m")
_TRI_SUMMARY = re.compile(r"=+ [^=\n]*? in [\d.]+s(?: \([^)]*\))? =+")
_TRI_SUMMARY_OPEN = re.compile(r"=+ [^=\n]* in [\d.]+s \(")
_TRI_CRASH = re.compile(r"node down[^\n]{0,80}|worker '?\w+'? crashed[^\n]{0,40}|replacing crashed worker \w+|"
                        r"terminated by signal \d+")
_TRI_FOUND = re.compile(r"=+ [^=\n]*\d+ (passed|failed)")


def _scan_tool_log(f, tree):
    """(2026-12-08, user) One pass over a tool run log, line by line, with the patterns tool_run_interrupted used on the
    whole text (its earlier version read the whole log: 1.69 GB for NameRTS on B3's sympy 1.9, which took b3.py over
    its 10 GB cap). The file is opened as before (text mode, errors="replace", universal newlines), so the lines are
    the old text's lines. Each pattern that the old code anchored with "\\n" (ERROR, the summary) is matched at the
    start of a line other than the first; the summary and the crash are searched from the first
    `bash -c 'xargs -a tests_to_run.txt pytest` on, with colour codes removed, as before. The one pattern that can
    cross a line break is the summary's `\\([^)]*\\)`: a summary line whose last ` in <t>s (` has no `)` after it on
    that line matches when the first `)` on a later line is followed by ` =`, as the old regex did."""
    s = {"tree": False, "interrupted": False, "err": None, "xargs": False, "summary": False, "crash": None,
         "found": False}
    pending = False   # a summary candidate whose "(" is still open (the old regex's [^)]* runs across lines)
    with open(f, errors="replace") as fh:
        for n, line in enumerate(fh):
            if line.endswith("\n"):
                line = line[:-1]
            if not s["tree"] and tree in line:
                s["tree"] = True
            if not s["interrupted"] and _TRI_INTERRUPTED.search(line):
                s["interrupted"] = True
            if n and s["err"] is None:
                m = _TRI_ERROR.match(line)
                if m:
                    s["err"] = (m.group(1), m.group(2))
            if n and not s["found"] and _TRI_FOUND.match(line):
                s["found"] = True
            if not s["xargs"]:
                i = line.find(_TRI_XARGS)
                if i < 0:
                    continue
                s["xargs"] = True
                m = _TRI_CRASH.search(_TRI_ANSI.sub("", line[i:]))
                if m:
                    s["crash"] = m.group(0)
                continue
            seg = _TRI_ANSI.sub("", line)
            if s["crash"] is None:
                m = _TRI_CRASH.search(seg)
                if m:
                    s["crash"] = m.group(0)
            if not s["summary"]:
                if pending and ")" in seg:
                    s["summary"] = seg[seg.index(")") + 1:].startswith(" =")
                    pending = False
                if not s["summary"]:
                    if _TRI_SUMMARY.match(seg):
                        s["summary"] = True
                    else:
                        m = _TRI_SUMMARY_OPEN.match(seg)
                        if m and ")" not in seg[m.end():]:
                            pending = True
    return s


def tool_run_interrupted(tree, since):
    """(2026-11-28) NameRTS's and EkstaP's own initial pytest run stops at the first test file that fails to collect
    (they do not pass --continue-on-collection-errors): then they ran no test. Their per-run logs (nr-logs) say so;
    returns the reason, or None if their run executed tests (or no log is found).
    (2026-12-06, user) Also a run killed for memory: its pytest run ends without a pytest summary, or pytest-xdist
    reports a crashed worker (isolation mode, `-n N --dist=isolation`). The reason then says "did not run (killed for
    memory)" when the kernel log shows a kill for memory in this unit during the run (`PL.oom_kills`), else names
    what the log shows. Such an entry is kept for the record and never counted, like a collection stop.
    (2026-12-08, user) Each log is read line by line (_scan_tool_log), with the same patterns and decisions."""
    found = None
    for f in glob.glob(os.path.join(PL.WORK, "nr-logs", "NameBDP_trees", "*.log")):
        try:
            if os.path.getmtime(f) < since - 5:
                continue
            s = _scan_tool_log(f, tree)
        except OSError:
            continue
        if not s["tree"]:
            continue
        if s["interrupted"]:
            err = s["err"]
            return ("tool did not run: its pytest run was interrupted at collection"
                    + (f" ({err[0]}: {err[1]})" if err else ""))
        if s["xargs"]:
            crash = s["crash"]
            if not s["summary"] or crash:
                what = (f"pytest-xdist: {crash.strip()}" if crash else
                        "its pytest run ended without a pytest summary")
                kills = PL.oom_kills(since)
                if kills:
                    k = kills[0]
                    return (f"did not run (killed for memory): {what}; the kernel killed {len(kills)} process(es) in "
                            f"this unit's memory limit during the run (first: {k['task']}, pid {k['pid']})")
                return f"did not run: {what} (no kill for memory in the kernel log)"
        found = found or s["found"]
    return None


def use_targets(tree):
    """The project's test targets that exist in this tree (test layouts move over history, e.g. pvlib's pvlib/tests ->
    tests), as nrbench.run_pair does; pytest refuses a run naming a missing path."""
    want = PROJECTS[PL.REPO]["targets"] if PL.REPO in PROJECTS else PL.CFG["targets"]
    PL.CFG["targets"] = [t for t in want if os.path.exists(os.path.join(tree, t))] or list(want)


# (2026-11-29) The universe: tests with an outcome in P's plain run, minus tests failing (or in files failing to
# collect) at P ("plain"), for every project started after the universe audit (results/UNIVERSE_AUDIT.md: 0 ground-truth
# errors; the map only ever has extra tests). The projects started before keep the map's universe (tests in the map,
# same filter: PL.universe_of) until the ValueRTS-only redo. Universe tests the map lacks count as selected by ValueRTS
# (and its variants); the row lists them (universe_map_missing).
MAP_UNIVERSE = {"sqlglot", "pygments", "datasette", "loguru", "pvlib", "pylint", "seaborn"}


def universe_def(name):
    return "map" if name in MAP_UNIVERSE else "plain"


def universe_at(cov, base, base_fail, how):
    """(universe, universe tests the map lacks)."""
    if how == "map":
        return PL.universe_of(cov, base_fail), []
    ok = PL.ok_filter(base_fail)
    u = {n for n in base if ok(n)}
    return u, sorted(u - set(I.tests_of(cov)))


def _tree_pss_mb(pid):
    """Proportional set size (MB) of pid and every process below it (a page shared by n processes counts 1/n each,
    so forked recorders are not counted n times); from /proc/<pid>/smaps_rollup."""
    kids = {}
    for q in os.listdir("/proc"):
        if q.isdigit():
            try:
                with open(f"/proc/{q}/stat") as fh:
                    kids.setdefault(int(fh.read().rsplit(")", 1)[1].split()[1]), []).append(int(q))
            except (OSError, ValueError, IndexError):
                pass
    tot, todo = 0, [pid]
    while todo:
        q = todo.pop()
        try:
            for line in open(f"/proc/{q}/smaps_rollup"):
                if line.startswith("Pss:"):
                    tot += int(line.split()[1])
                    break
        except OSError:
            pass
        todo += kids.get(q, [])
    return tot // 1024


class _MemPeak:
    """(2026-12-03, user) Peak memory of this worker and its processes while a pair runs, sampled every 2 s; mark()
    starts a phase (the recording) whose own peak is kept apart."""

    def __init__(self):
        import threading
        self.peak, self.phase, self.on = 0, None, True
        self.t = threading.Thread(target=self._run, daemon=True)
        self.t.start()

    def _run(self):
        while self.on:
            m = _tree_pss_mb(os.getpid())
            self.peak = max(self.peak, m)
            if self.phase is not None:
                self.phase = max(self.phase, m)
            time.sleep(2)

    def mark(self):
        self.phase = _tree_pss_mb(os.getpid())

    def end_phase(self):
        p, self.phase = self.phase, None
        return max(p or 0, _tree_pss_mb(os.getpid()))

    def stop(self):
        self.on = False
        return self.peak


def run_pair(p, c, info, i):
    mp = _MemPeak()
    try:
        row = _run_pair(p, c, info, i, mp)
    finally:
        peak = mp.stop()
    if isinstance(row, dict) and row.get("status") == "ok":
        import resource
        row["mem"] = {**row.get("mem", {}), "pair_peak_mb": peak,
                      "worker_maxrss_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024}
    return row


def _run_pair(p, c, info, i, mp):
    d = os.path.join(PL.WORK, "b1", c[:12])
    os.makedirs(d, exist_ok=True)
    tree = PL.make_tree(f"b1-w{i}", p)
    use_targets(tree)
    if PL.CFG.get("sync"):
        PL.CFG["sync"](tree, PL.PY)
    t = time.time()
    try:
        base = PL.run_tests(tree, os.path.join(d, "base_outcomes.json"))
    except subprocess.TimeoutExpired:
        return {"status": "skip", "why": "the suite timed out at the parent"}
    base_s = round(time.time() - t, 1)
    retried = PL.LAST_RETRY[0]
    if retried:   # (2026-12-03) the first attempt gave no outcomes and the retry did: base_s is the retry's alone
        base_s = round(base_s - retried["first"]["secs"], 1)
    test_files = {n for n in base if "::" not in n} | _files(n for n in base if "::" in n)
    broken = {n for n in base if "::" not in n and not base[n][0]}
    if not base and PL.LAST_NO_OUTCOMES[0]:   # (2026-12-02) why: the plain run's exit status and last 50 lines
        return {"status": "skip", "why": f"does not build here: the plain run at the parent gave no outcomes, twice "
                                         f"(exit {PL.LAST_NO_OUTCOMES[0]['rc']})",
                "plain_run_tail": PL.LAST_NO_OUTCOMES[0]["tail"],
                "plain_run_attempts": PL.LAST_NO_OUTCOMES[0].get("attempts")}
    if not base or len(broken) * 2 > len(test_files):
        return {"status": "skip", "why": f"does not build here: {len(broken)} of {len(test_files)} test files fail to "
                                         f"collect at the parent", "outcomes": len(base)}
    plain = {k: tt for k, (ok_, tt) in base.items()}
    base_fail = PL.failing(base)
    t = time.time()
    workers = max(1, PL.WORKERS // max(1, int(os.environ.get("B1_PAIR_WORKERS", "1"))))
    mp.mark()
    cov = covmap_at(tree, os.path.join(d, "covmap.json"), p, workers)
    record_s = round(time.time() - t, 1)
    mem = {"record_peak_mb": mp.end_phase(), "record_processes": workers,   # (2026-12-03, user) the recording's cost
           "map_mb": round(os.path.getsize(os.path.join(d, "covmap.json")) / 1048576, 1)
           if os.path.exists(os.path.join(d, "covmap.json")) else None}
    how = universe_def(PL.REPO)
    universe, missing = universe_at(cov, base, base_fail, how)
    avail = tools_available()
    assets, asset_s = prepare_assets(tree, p, i, d, avail)
    row = {"status": "ok", "base_s": base_s, "base_tests": len(base), "base_failing": len(base_fail),
           "universe_def": how, "universe_map_missing": len(missing), "universe_map_missing_ids": missing[:20],
           "test_files": len(test_files), "collect_errors": len(broken), "collect_error_files": sorted(broken)[:20], "universe": len(universe), "universe_s": round(sum(plain.get(n, 0)
                                                                                           for n in universe), 2),
           "record_s": record_s, **asset_s, "tools_available": avail, "mem": mem}
    if PL.LAST_STALLS[0]:   # (2026-12-01) recwatch: the recording stalled once and was retried
        row["recorder_stalls"] = PL.LAST_STALLS[0]
        row["timing_unusable"] = "the recording stalled and was retried (recwatch): record_s not used for overhead"
    if retried:   # (2026-12-03) the plain run at the parent was retried once (its first attempt gave no outcomes)
        row["plain_run_retried"] = retried
    try:
        row["S"] = scenario(tree, cov, universe, plain, base_fail, assets, p, c, "S", d, missing)
        if FULL:
            to_parent(tree, p)
            row["F"] = scenario(tree, cov, universe, plain, base_fail, assets, p, c, "F", d, missing)
    finally:
        to_parent(tree, p)
    if info.get("namerts_gt") is not None:   # NameRTS's own ground truth and published selection for this pair
        gt, pub = set(info["namerts_gt"]), set(info["namerts_published"])
        prov = row.get("F", row["S"]).get("tools", {}).get("proviso", {})
        row["namerts_metric"] = {"gt_files": len(gt), "total_tests": info["namerts_total"],
                                 "published_files": len(pub), "published_safe": gt <= pub,
                                 "gt_not_recorded": sorted(gt - _files(universe))[:20],
                                 "proviso_files": prov.get("files")}
    return row


# --------------------------------------------------------------------------------------------- driver

def rows(name=None, any_version=False):
    """The project's rows of this checkout's ROW_FORMAT (maps format / Proviso version; a run recomputes others).
    any_version (2026-11-30, the report): rows of this maps format whatever Proviso version wrote them, since the
    projects run on v2.3.2 and on v2.5 share the report."""
    out = {}
    fmt = PL.ROW_FORMAT.split("/")[0]
    for path in sorted(glob.glob(os.path.join(OUT, name or PL.REPO, "rows.w*.jsonl"))):
        for line in open(path):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("format") == PL.ROW_FORMAT or (any_version and str(r.get("format", "")).split("/")[0] == fmt):
                out[r["id"]] = r
    return out


def _worker_tmpdir(i):
    """A dedicated TMPDIR (a 'proviso-tmp*' folder, e.g. on tmpfs for datasette) gets one subfolder per worker, so a
    worker can empty its own after each pair without touching the files of the pairs running beside it."""
    base = os.environ.get("TMPDIR", "")
    if not os.path.basename(base.rstrip("/")).startswith("proviso-tmp"):
        # (2026-12-01) every project gets one: a folder of the worker's own under /tmp, emptied after each pair
        base = os.path.join(base or "/tmp", f"proviso-tmp-b1-{PL.REPO}")
    d = os.path.join(base, f"w{i}")
    os.makedirs(d, exist_ok=True)
    os.environ["TMPDIR"] = d   # pipeline.env passes it to every test run
    return d


def cleanup_after_pair(i, tmp):
    """What a pair's test runs leave behind: processes a test started and did not stop (e.g. a server reparented to
    init, still holding its port and memory), and temporary files (on tmpfs they stay in memory). Processes are
    recognised by pipeline.env's PROVISO_PY in their environment and a working directory in this worker's trees or
    temporary folder; nothing of this worker runs tests between pairs, and other workers use other trees."""
    import shutil
    import signal
    mine = re.compile(re.escape(os.path.join(PL.WORK, "trees")) + rf"/[^/]*-w{i}(/|$)")
    me, ancestors = os.getpid(), set()
    p = os.getpid()
    while p > 1:
        ancestors.add(p)
        try:
            p = int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
    killed = []
    for pid in (int(x) for x in os.listdir("/proc") if x.isdigit()):
        if pid == me or pid in ancestors:
            continue
        try:
            if b"PROVISO_PY=" not in open(f"/proc/{pid}/environ", "rb").read():
                continue
            cwd = os.readlink(f"/proc/{pid}/cwd")
        except OSError:
            continue
        if mine.match(cwd) or (tmp and (cwd + "/").startswith(tmp + "/")):
            try:
                cmd = open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace")[:120]
                os.kill(pid, signal.SIGKILL)
                killed.append(cmd.strip())
            except OSError:
                pass
    tmp_mb = 0
    if tmp and os.path.isdir(tmp):
        for root, _, files in os.walk(tmp):
            for f in files:
                try:
                    tmp_mb += os.lstat(os.path.join(root, f)).st_size
                except OSError:
                    pass
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp, exist_ok=True)
    return {"killed": killed[:10], "killed_n": len(killed), "tmp_mb": round(tmp_mb / 1048576, 1)}


def worker(i, n, limit, want):
    if os.environ.get("B1_BIND_CORE"):   # (2026-12-03, user: xarray) this worker and every process it starts (plain
        cores = sorted(os.sched_getaffinity(0))   # runs, recording, every tool) allowed one CPU, its own
        os.sched_setaffinity(0, {cores[i % len(cores)]})
        log(f"worker {i} bound to CPU {cores[i % len(cores)]} (B1_BIND_CORE)")
    done = rows()
    # (user, 2026-12-18) B1_IDS: only these pairs (commit hashes or prefixes, comma-separated), for the audit's Part 2,
    # which runs chosen pairs; the candidates are read far enough to reach them (B1_IDS_SCAN, default 1000) and each
    # pair keeps its rank in the full list. Unset (every other run): unchanged.
    ids = [x for x in os.environ.get("B1_IDS", "").split(",") if x]
    cands = candidates(max(limit, int(os.environ.get("B1_IDS_SCAN", "1000"))) if ids else limit)
    if ids:
        picked = [(k, x) for k, x in enumerate(cands) if any(x[1].startswith(y) for y in ids)]
        todo = [kx for j, kx in enumerate(picked) if j % n == i]
        log(f"worker {i}: B1_IDS {len(ids)} asked, {len(picked)} found, {len(todo)} here")
    else:
        todo = [(k, x) for k, x in enumerate(cands) if k % n == i]
    tmp = _worker_tmpdir(i)
    for k, (p, c, info) in todo:
        if c in done:
            continue
        if skip_alarm(PL.REPO, sorted(glob.glob(os.path.join(res(), "rows.w*.jsonl")))):
            log(f"stopped: the project's first pairs are all unusable (skip alarm)")
            break
        ok_ = sum(r.get("status") == "ok" for r in rows().values())
        if ok_ >= want:
            break
        try:   # (2026-12-01) the guard's disk rule: wait between pairs while /dev/shm, /tmp or the results disk is above 80%
            import pairclean
            pairclean.wait_disk()
        except ImportError:
            pass
        # (2026-12-03, user) overnight/b1-pause-<project>: this project's workers wait between pairs while it exists
        # (the guard for a second main-slice project beside another: the one beside waits, the first never does)
        pause = os.path.join(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"), "overnight",
                             f"b1-pause-{PL.REPO}")
        if os.path.exists(pause):
            log(f"worker {i} paused between pairs: {pause} exists")
            while os.path.exists(pause):
                time.sleep(30)
            log(f"worker {i} resumes")
        t = time.time()
        try:
            r = run_pair(p, c, info, i)
        except Exception as e:  # noqa: BLE001
            r = {"status": "recorder stalled", "why": str(e)[:500]} if type(e).__name__ == "RecorderStalled" else \
                {"status": "error", "error": repr(e)[:500]}
        secs = round(time.time() - t, 1)
        r["cleanup"] = cleanup_after_pair(i, tmp)
        r = {"id": c, "parent": p, "rank": k, **{kk: v for kk, v in info.items() if not kk.startswith("namerts_")},
             **r, "secs": secs, "format": PL.ROW_FORMAT, "env": fingerprint(),
             "proviso": proviso_version(),
             # (user, 2026-12-07, sqlalchemy only) the suite limit the row ran under, where the lane sets it
             **({"suite_limit_s": int(os.environ["PROVISO_TEST_TIMEOUT"])} if os.environ.get("B1_MARK_SUITE_LIMIT") else {})}
        with open(os.path.join(res(), f"rows.w{i}.jsonl"), "a") as fh:
            fh.write(json.dumps(r) + "\n")
        s = r.get("S", {}).get("tools", {}).get("proviso", {})
        log(f"[{k}] {c[:10]} {r['status']}", r.get("why") or r.get("error") or
            f"S fails {len(r.get('S', {}).get('failing', []))} proviso {s.get('selected')}/{r.get('universe')} "
            f"missed {len(s.get('missed', []))} ({r['secs']} s)")


def main_project(name, want, workers):
    use(name)
    # (2026-12-02, user) overnight/b1.hold: a project waits here before it starts (no pair in flight), e.g. while a
    # diagnosis needs the main slice to itself between two projects
    hold = os.path.join(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"), "overnight", "b1.hold")
    if os.path.exists(hold):
        log(f"held before {name}: {hold} exists")
        while os.path.exists(hold):
            time.sleep(60)
        log(f"hold lifted: {name} starts")
    import fcntl
    lock = open(os.path.join(PL.WORK, "b1.lock"), "w")
    try:   # two runs on one project would share its trees (b1-w<i>) and break each other's checkouts
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit(f"another b1.py run on {name} is active (lock {lock.name})")
    PL.require_importable() if PL.CFG.get("commit") else None
    limit = want * 3 if PL.CFG["source"] == "history" else want
    candidates(limit)   # fail early (and clone) before starting workers
    if workers <= 1:
        worker(0, 1, limit, want)
        return
    procs = [subprocess.Popen([PL.PY, os.path.abspath(__file__), name, "--worker", str(i), str(workers), str(limit),
                               str(want)], stdout=open(os.path.join(PL.WORK, f"b1.w{i}.log"), "a"),
                              stderr=subprocess.STDOUT) for i in range(workers)]
    for pr in procs:
        pr.wait()


# --------------------------------------------------------------------------------------------- report

def _med(xs, nd=1):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), nd) if xs else "n/a"


def adjustments_section():
    """(2026-12-05, user) The "adjustments made for other tools" table, kept in one file for the B1 and B1b reports
    (results/TOOL_ADJUSTMENTS.md), so that regenerating either report keeps it."""
    path = os.path.join(HERE, "results", "TOOL_ADJUSTMENTS.md")
    return ["", *open(path).read().rstrip("\n").split("\n"), ""] if os.path.exists(path) else []


def _e2e(rr, sc, t, name):
    """(2026-12-06, user) The end-to-end column: (selection_s + test_s) / universe_s per pair, median / mean and
    pairs over 100% (research/v2/end_to_end.py; results/END_TO_END.md)."""
    try:
        import end_to_end as E2E
    except ImportError:
        return "-"
    return E2E.cell([E2E.ratio(r, sc, t, None, name, redo=bool(r.get("valuerts_only"))) for r in rr])


def _e2e_note():
    try:
        import end_to_end as E2E
        return E2E.CELL_NOTE
    except ImportError:
        return "End-to-end %: research/v2/end_to_end.py not found."


def tool_label(project, tool):
    """(2026-12-06, user) NameRTS's and EkstaP's numbers are provisional until the project's set-up is verified against
    NameRTS's published results (results/NAMERTS_VERIFICATION.md; results/namerts_verify_status.json). Projects that
    are not NameRTS benchmark projects cannot be verified that way and stay provisional."""
    if tool not in ("namerts", "ekstap"):
        return tool
    try:
        st = json.load(open(os.path.join(HERE, "results", "namerts_verify_status.json")))
    except (OSError, ValueError):
        st = {}
    return tool if (st.get(project) or {}).get(tool) == "verified" else f"{tool} (provisional)"


def report(names):
    if not names:
        names = sorted(d for d in os.listdir(OUT) if os.path.isdir(os.path.join(OUT, d))) if os.path.isdir(OUT) else []
    lines = ["# B1: real consecutive history", "", SCORING_LINE, ""]
    defs = {}
    for name in names:
        for r in rows(name, any_version=True).values():
            if r.get("status") == "ok":
                defs.setdefault(name, collections.Counter())[r.get("universe_def", "map")] += 1
    lines += ["**Universe** (until every project is redone): \"map\" = tests in ValueRTS's map minus tests failing (or in "
              "files failing to collect) at P; \"plain\" = tests with an outcome in P's plain run, same filter "
              "(from sympy on; universe tests the map lacks count as selected by ValueRTS). Rows per project: "
              + "; ".join(f"{n} " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())) for n, c in defs.items())
              + ". The ValueRTS-only redo re-scores every project on the plain-run universe "
              "(results/UNIVERSE_AUDIT.md).", "",
              "**TDAD**: its selection is not deterministic at its cap of 50: indexing the same commit twice gave "
              "identical selections in 5 of 10 pair-scenarios (sqlglot, 5 pairs; results/b1/VALUERTS_ONLY_SELFTEST.md).",
              ""]
    # (2026-11-30, user decision) the suite limit and its one-time rerun, for every project and tool version
    lr = {n: [r for r in rows(n, any_version=True).values() if "limit_rerun" in r] for n in names}
    lines += ["**Suite limit**: 1800 s per suite run (the plain run at P, each scenario's runs, confirmation re-runs), for "
              "every project and tool version. A pair in which a suite run hits it is rerun once, whole, at 3600 s "
              "(research/v2/b1_limit_rerun.py); the new row replaces the old one and says so (`limit_rerun`: both "
              "limits, what hit the first one), the old row goes to the project's superseded.jsonl. The pair is neither "
              "recorded as an error nor dropped: whatever the rerun gives, a second timeout included, is its row. "
              "Pairs rerun so far: " + ("; ".join(f"{n} {len(v)} (" + ", ".join(
                  f"{r['id'][:10]}: {r['limit_rerun']['first_hit']}, then {r.get('status')}" for r in v) + ")"
                                                for n, v in lr.items() if v) or "none") + "."]
    # (user, 2026-12-07) sqlalchemy only: 3600 s from the start for its remaining pairs
    fl = {n: [r for r in rows(n, any_version=True).values() if r.get("suite_limit_s", 0) >= 3600] for n in names}
    if True:   # stated from the decision on, before its first row
        lines[-1] += (" **sqlalchemy (user, 2026-12-07)**: from the pair after b4e04dc28f8e on, every suite run of every "
                      "tool runs at 3600 s from the start, with the same outcome as the rule above (1800 s, then one whole "
                      "rerun at 3600 s) but without the wasted first attempt; such a row says so (`suite_limit_s`: 3600) "
                      "and is not rerun. The pairs whose run hit 1800 s before the change stay in the rerun queue. Rows run "
                      "at 3600 s from the start so far: " + ("; ".join(f"{n} {len(v)}" for n, v in fl.items() if v) or "none yet") + ".")
    lines += [""]
    for name in names:
        rs = list(rows(name, any_version=True).values())
        ok = [r for r in rs if r.get("status") == "ok"]
        if not rs:
            continue
        vers = collections.Counter((r.get("proviso") or {}).get("tag") or f"commit {(r.get('proviso') or {}).get('commit')}"
                                   for r in ok)
        lines += [f"## {name}", "", "Proviso: " + ", ".join(f"{k} ({v} pairs)" for k, v in sorted(vers.items())) + ".", "",
                  f"Pairs: {len(ok)} ok, {sum(r.get('status') == 'skip' for r in rs)} skipped "
                  f"(do not build here), {sum(r.get('status') == 'error' for r in rs)} errors. Environment hashes: "
                  f"{sorted({r['env']['hash'] for r in rs if 'env' in r})}.", "",
                  _stall_line(name, rs), ""]
        for sc in ("S", "F"):
            have = [r for r in ok if sc in r and not r[sc].get("timeout")]
            if not have:
                continue
            brk = [r for r in have if r[sc]["failing"]]
            tools = sorted({t for r in have for t in r[sc]["tools"]})
            lines += [f"### Scenario {sc} ({'behaviour change' if sc == 'S' else 'full commit'}): {len(have)} pairs, "
                      f"{len(brk)} break a test; flaky failures dropped {sum(len(r[sc]['flaky']) for r in have)}, "
                      f"flaky at parent {sum(len(r[sc]['flaky_at_parent']) for r in have)}", "",
                      "| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests "
                      "excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | "
                      "SafeR (func, files) | "
                      "Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | "
                      "End-to-end % (median / mean, pairs > 100%) |",
                      "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
            for t in tools:
                # (2026-12-05) An entry whose tool's own pytest run stopped at collection (`did_not_run`) has no
                # selection: it is left out of every count and median here and shown as "tool did not run".
                dnr = [r for r in have if r[sc]["tools"].get(t, {}).get("did_not_run")]
                rr = [r for r in have if "error" not in r[sc]["tools"].get(t, {"error": 1})
                      and not r[sc]["tools"][t].get("did_not_run")]
                if not rr:
                    err = (f"tool did not run on any pair ({len(dnr)}: its pytest run was interrupted at collection)"
                           if dnr else next(r[sc]["tools"][t]["error"] for r in have if t in r[sc]["tools"]))
                    lines.append(f"| {tool_label(name, t)} | 0 | n/a: {err[:100]} | | | | | | | | | | | |")
                    continue
                g = lambda r: r[sc]["tools"][t]
                bb = [r for r in rr if r[sc]["failing"]]
                safe = [r for r in rr if r[sc]["ref"].get("func") is not None]
                vp, vt, vpend = _vis_main(bb, sc, t)
                lines.append(
                    f"| {tool_label(name, t)} | {len(rr)}{f' (+{len(dnr)} tool did not run)' if dnr else ''} | "
                    f"{vp}/{len(bb)}{f' ({vpend} not yet re-scored)' if vpend else ''} | "
                    f"{vt}/{sum(len(r[sc]['failing']) for r in bb)} | "
                    f"{_vis_cells(bb, sc, t, name)[1]} | "
                    f"{sum(bool(g(r)['missed']) for r in bb)} / {sum(len(g(r)['missed']) for r in bb)} | "
                    f"{_od_cell(name, bb, sc, t)} | "
                    f"{sum(g(r).get('skipped_func_files', 0) == 0 for r in safe)}/{len(safe)} | "
                    f"{_med(g(r).get('skipped_exec') for r in rr)} | "
                    f"{_med(100 * g(r)['selected'] / max(1, r['universe']) for r in rr)} | "
                    f"{_med(100 * g(r)['time_share'] for r in rr)} | "
                    f"{round(100 * statistics.mean(g(r)['testr'] for r in rr), 1)} | "
                    f"{sum(bool(g(r).get('full')) for r in rr)} | {_e2e(rr, sc, t, name)} |")
            if any(tool_label(name, t) != t for t in tools):
                lines.append("")
                lines.append("*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against "
                             "NameRTS's published results (results/NAMERTS_VERIFICATION.md).")
            lines.append("")
        lines += ["### Overhead (seconds, median over ok pairs)", "",
                  "| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | "
                  "NameRTS init | TDAD index |", "|---|---|---|---|---|---|",
                  f"| {_med(r['base_s'] for r in ok)} | {_med(r['record_s'] for r in ok if not r.get('recorder_stalls'))} | "
                  f"{_med(r['S']['tools']['proviso'].get('selection_cold_s') for r in ok if 'tools' in r.get('S', {}))} / "
                  f"{_med(r['S']['tools']['proviso'].get('selection_s') for r in ok if 'tools' in r.get('S', {}))} | "
                  f"{_med(r.get('testmon_record_s') for r in ok)} | {_med(r.get('namerts_init_s') for r in ok if not ((r.get('S') or {}).get('tools') or {}).get('namerts', {}).get('did_not_run'))} | "
                  f"{_med(r.get('tdad_index_s') for r in ok)} |", ""]
    lines += ["## End-to-end column", "", _e2e_note(), ""]
    lines += adjustments_section()
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "report.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "report":
        report(a[1:])
    elif "--worker" in a:
        k = a.index("--worker")
        use(a[0])
        worker(int(a[k + 1]), int(a[k + 2]), int(a[k + 3]), int(a[k + 4]))
    elif "--list" in a:
        use(a[0])
        n = int(a[a.index("--list") + 1]) if len(a) > a.index("--list") + 1 else 50
        for p, c, info in candidates(n):
            print(p[:10], c[:10], json.dumps({k: v for k, v in info.items() if not k.startswith("namerts_")}))
    else:
        w, rest, it = 1, [], iter(a)
        for x in it:
            if x == "--workers":
                w = int(next(it))
            else:
                rest.append(x)
        main_project(rest[0], int(rest[1]) if len(rest) > 1 else 50, w)
