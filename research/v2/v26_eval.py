"""v26_eval.py (user, 2026-12-16): Track C of the v2.6 fix round (results/V26_ROUND.md). Each fix alone, the default
set and the default set with F2's order-in-file mode, measured with the real code (the v26-round checkout's src) on
the stored maps, selection only: no test is run, no environment is touched (no install, no sync).

Configurations (PROVISO_FIX):
  off         ""                    must give the stored v2.5.1 selection exactly (the identity check)
  F1 F3 F5    one fix alone
  F6          one fix alone (the compact map loader: the map is read with impact.load_map under F6)
  F2          F2's order-in-file mode alone (optional mode, off by default; user 2026-12-16)
  default     F1,F3,F5,F6           the set that ships (user 2026-12-16)
  default+F2  F1,F3,F5,F6,F2        the second configuration reported beside it
F4 is dropped (user 2026-12-16) and not measured.

Items:
  b1   the B1 development projects' v2.5.1 rows (abl251.v251_rows: the ValueRTS-only redo rows, or the project's own
       rows where it ran in full on v2.5.1), scenarios S and F, on the map abl251.map_of names; universe and missing
       tests as abl251 (b1.universe_at with the row's universe_def).
  b1b  results/b1b/valuerts-v2.5.1/rows.jsonl (counted instances only), scenario R, the map beside the stored R selection; the tree is the map's
       fixed commit (rescore_v232._fetch_commit) with the fix's source part reversed (b1b.reverse).
  b3   the sample (`b3sample`): every counted B3 case whose stored ValueRTS entry misses a visible failure (24), plus
       60 counted complete cases drawn with random.Random(20261216) from the sorted ids. The tree is the stored base
       commit (base_commit_tree, from the B3 worker trees' object stores) with the agent patch as B3 applied it
       (b3_missdiag.agent_patch, b3.apply_forward); universe plain.

Scoring (in the same process, while the map is loaded): the selection cut to the universe, plus the universe tests
the map lacks, plus the tests of edited test files (b1.score), gives the share of test time (plain run times at the
parent); a confirmed failure is missed by the visible rule (visible.py) unless the test itself is selected, or, for a
file-level entry (no "::"), unless some raw selected test id is of that file (the full suite catches everything). For
"off" the selection, time share and visible misses are checked against the stored v2.5.1 entry.

Per item and configuration one I.selection call in the same tree; each configuration keeps its own import-time cache
files (the base snapshot cache holds one key at a time), so a snapshot taken for one configuration is never reused by
another with other snapshot fixes. Raw selections (before the cut to the universe) are stored, with the time and the
fix-specific parts of `why` (F2: order_in_file; F3: dunders_untracked and the dunder keys that changed).

  v26_eval.py b3sample                  -> results/v26/b3_sample.json
  v26_eval.py select b1 PROJECT         -> <PROVISO_WORK>/v26eval/b1/<project>/<id12>.json
  v26_eval.py select b1b [REPO]         -> <PROVISO_WORK>/v26eval/b1b/<instance>.json
  v26_eval.py select b3 [REPO]          -> <PROVISO_WORK>/v26eval/b3/<case id>.json
  v26_eval.py write                     -> results/V26_GATE.md and results/v26/gate.json
Run from the v26 worktree (~/devmap-v26/research/v2), whose src is the v26-round branch."""
from __future__ import annotations

import contextlib
import glob
import json
import os
import random
import re
import shutil
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
OUTR = os.path.join(RES, "v26")
SEED = 20261216
CONFIGS = [("off", ""), ("F5", "F5"), ("F2", "F2"), ("F1", "F1"), ("F3", "F3"),
           ("F6", "F6"), ("default", "F1,F3,F5,F6"), ("default+F2", "F1,F3,F5,F6,F2")]
SNAPKEY = {"off": "", "F5": "", "F2": "", "F6": "", "F1": "F1", "F3": "F3", "default": "F1F3", "default+F2": "F1F3"}
CACHE_FILES = ("importstate_base.json", "import_funcs.json")
B1_DEV = ["pvlib", "pygments", "loguru", "datasette", "sqlglot", "pylint", "seaborn", "sympy", "sphinx", "xarray",
          "dask", "sqlalchemy"]


def src_state():
    """The checkout's commit and whether its src/ has uncommitted changes (recorded with every item)."""
    import subprocess
    top = os.path.dirname(os.path.dirname(HERE))
    head = subprocess.run(["git", "-C", top, "rev-parse", "--short=10", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", top, "status", "--porcelain", "--", "src"], capture_output=True, text=True).stdout
    return {"src_head": head, "src_dirty": bool(dirty.strip())}


SRC_STATE = None


def work_out():
    import pipeline as PL
    return os.environ.get("V26_OUT") or os.path.join(PL.BASE_WORK, "v26eval")   # V26_OUT: a separate run's folder


def b1_python(name):
    """(2026-12-16) The interpreter the project's B1 rows ran with (b1run.sh): the import-time snapshot imports the
    project in it. sqlglot, pygments and datasette: the shared venv; every other project: its own nrbench venv."""
    import pipeline as PL
    if name in ("sqlglot", "pygments", "datasette"):
        py = os.path.expanduser("~/proviso-work/venv/bin/python")
    else:
        py = os.path.join(PL.BASE_WORK, "nrbench-venvs", name, "bin", "python")
    if not os.path.exists(py):
        raise RuntimeError(f"{name}: no B1 interpreter at {py}")
    return py


def jl(p, d=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return d


def rows_of(paths):
    out = {}
    for p in paths:
        for line in (open(p) if os.path.exists(p) else []):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            out[r["id"]] = r
    return list(out.values())


@contextlib.contextmanager
def fixes(value):
    old = os.environ.get("PROVISO_FIX")
    os.environ["PROVISO_FIX"] = value
    try:
        yield
    finally:
        if old is None:
            os.environ.pop("PROVISO_FIX", None)
        else:
            os.environ["PROVISO_FIX"] = old


class Caches:
    """Each snapshot key's cache files, swapped into the tree's state folder before a configuration runs."""

    def __init__(self, tree):
        from dc_engine import impact as I
        self.state = os.path.join(tree, I.STATE_DIR)
        self.keep = os.path.join(os.path.dirname(tree), "." + os.path.basename(tree) + "-v26caches")
        self.cur = None

    def use(self, key):
        if key == self.cur:
            return
        if self.cur is not None:
            self._save(self.cur)
        os.makedirs(self.state, exist_ok=True)
        for f in CACHE_FILES:
            src = os.path.join(self.keep, key or "none", f)
            dst = os.path.join(self.state, f)
            if os.path.exists(src):
                shutil.copyfile(src, dst)
            elif os.path.exists(dst):
                os.remove(dst)
        self.cur = key

    def _save(self, key):
        d = os.path.join(self.keep, key or "none")
        os.makedirs(d, exist_ok=True)
        for f in CACHE_FILES:
            if os.path.exists(os.path.join(self.state, f)):
                shutil.copyfile(os.path.join(self.state, f), os.path.join(d, f))

    def done(self):
        if self.cur is not None:
            self._save(self.cur)
        self.cur = None


class Score:
    """The scenario's universe, times, confirmed failures and edited test files, and the stored v2.5.1 entry."""

    def __init__(self, universe, missing, plain, truth, edited_files, stored_raw, stored_entry):
        self.U, self.missing, self.plain = set(universe), set(missing or ()), plain
        self.truth = list(truth or [])
        self.edited = {n for n in self.U if n.split("::", 1)[0] in set(edited_files or ())}
        self.tot = sum(plain.get(n, 0) for n in self.U) or 1e-9
        self.stored_raw, self.stored = stored_raw, stored_entry or {}

    def __call__(self, raw):
        import pipeline as PL
        S = (set(self.U) if raw is None else set(PL.within(raw, self.U))) | self.missing | self.edited
        files = None if raw is None else {t.split("::", 1)[0] for t in raw} | {t.split("::", 1)[0] for t in S}
        mv = [m for m in self.truth if not (raw is None or m in S or ("::" not in m and m in files))]
        return {"selected": len(S), "time_share": round(sum(self.plain.get(n, 0) for n in S) / self.tot, 4),
                "missed_visible": mv}

    def check(self, raw, sc):
        st = self.stored
        return {"raw_equal": (None if raw is None else sorted(raw)) == (None if self.stored_raw is None else
                                                                        sorted(self.stored_raw)),
                "selected": [sc["selected"], st.get("selected")],
                "time_share": [sc["time_share"], st.get("time_share")],
                "missed_visible_equal": sorted(sc["missed_visible"]) == sorted(st.get("missed_visible") or [])}


class MemPeak:
    """(user, 2026-12-17) Opt-in with V26_MEMPEAK=1: the peak memory of each configuration's selection step.
    cgroup_peak_mb: the unit's cgroup memory.peak, reset at the start of the step through this process's own file
    descriptor (kernel 6.12 or later), so it is exact for the step and counts what MemoryMax counts (page cache
    included); rss_tree_mb: the summed RSS of this process and its descendants, sampled every 0.2 s (shared pages
    counted in each process). Off (no variable) it records nothing and starts no thread."""

    def __init__(self):
        self.on = os.environ.get("V26_MEMPEAK") == "1"
        self.fd = None
        if self.on:
            try:
                cg = open("/proc/self/cgroup").read().strip().split("::", 1)[1]
                self.fd = open(f"/sys/fs/cgroup{cg}/memory.peak", "r+")
            except (OSError, IndexError):
                self.fd = None

    @staticmethod
    def _tree_rss():
        page, tot, todo, seen = os.sysconf("SC_PAGE_SIZE"), 0, [os.getpid()], set()
        while todo:
            p = todo.pop()
            if p in seen:
                continue
            seen.add(p)
            try:
                tot += int(open(f"/proc/{p}/statm").read().split()[1]) * page
                for t in os.listdir(f"/proc/{p}/task"):
                    todo += [int(c) for c in open(f"/proc/{p}/task/{t}/children").read().split()]
            except (OSError, ValueError):
                pass
        return tot

    def start(self):
        if not self.on:
            return
        import threading
        if self.fd:
            self.fd.seek(0)
            self.fd.write("reset\n")
            self.fd.flush()
        self.rss = self._tree_rss()
        self.ev = threading.Event()

        def loop():
            while not self.ev.wait(0.2):
                self.rss = max(self.rss, self._tree_rss())
        self.t = threading.Thread(target=loop, daemon=True)
        self.t.start()

    def stop(self, label=""):
        if not self.on:
            return None
        self.ev.set()
        self.t.join()
        out = {"rss_tree_mb": round(max(self.rss, self._tree_rss()) / 1048576, 1), "sample_s": 0.2}
        if self.fd:
            self.fd.seek(0)
            out["cgroup_peak_mb"] = round(int(self.fd.read().strip()) / 1048576, 1)
        print(time.strftime("%H:%M:%S"), "mem", label, out, flush=True)
        return out


MEM = None


def stored_raw(rel):
    import pipeline as PL
    x = jl(os.path.join(PL.BASE_WORK, rel or "-"))
    return (x or {}).get("proviso", "missing") if x is not None else "missing"


def select_all(tree, map_path, caches, python, score_of):
    """{config: {raw, n_raw, reason, secs, score, ...}} for one changed tree. score_of(cov) -> Score."""
    import pipeline as PL
    from dc_engine import impact as I
    global MEM
    if MEM is None:
        MEM = MemPeak()
    out = {}
    MEM.start()
    cov = PL.jload(map_path)
    map_mem = MEM.stop("map load")
    score = score_of(cov)
    for name, fx in CONFIGS:
        MEM.start()   # the step: F6's own map load, then the selection
        if name == "F6":
            del cov   # the plain map out of memory before the compact one is read
            with fixes("F6"):
                t = time.time()
                cov = I.load_map(map_path)
                load_s = round(time.time() - t, 2)
        caches.use(SNAPKEY[name])
        with fixes(fx):
            t = time.time()
            try:
                sel, why = I.selection(tree, cov, python)
            except Exception as e:  # noqa: BLE001
                out[name] = {"error": repr(e)[:300]}
                m = MEM.stop(name)
                if m:
                    out[name]["mem"] = m
                continue
            secs = round(time.time() - t, 2)
        mem = MEM.stop(name)
        keys = why.get("import_state_changed") or []
        rec = {"raw": None if sel is None else sorted(sel), "n_raw": None if sel is None else len(sel),
               "reason": why.get("reason"), "secs": secs,
               "dunder_keys": [k for k in keys if re.search(r":__\w+__$", k)][:50]}
        if name == "F6":
            rec["load_s"] = load_s
        if mem:
            rec["mem"] = mem
            if name == "off":
                rec["mem"]["map_load"] = map_mem   # the plain map, read once before the configurations
        rec["score"] = score(rec["raw"])
        if name == "off":
            rec["check"] = score.check(rec["raw"], rec["score"])
        for k in ("order_in_file", "dunders_untracked"):
            if k in why:
                rec[k] = why[k]
        out[name] = rec
    caches.done()
    return out


def _write(path, res):
    global SRC_STATE
    if SRC_STATE is None:
        SRC_STATE = src_state()
    res.update(SRC_STATE)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    json.dump(res, open(tmp, "w"))
    os.replace(tmp, path)


def _complete(path, scens):
    x = jl(path)
    return bool(x) and "error" not in x and all(sc in x and all("score" in (x[sc].get(c) or {}) for c, _ in CONFIGS)
                                                for sc in scens)


def gate(item):
    try:
        import sidegate
        sidegate.gate(item)
    except ImportError:
        pass


# --------------------------------------------------------------------------------------------------- B1

def select_b1(name):
    import abl251 as A
    import b1
    import pipeline as PL
    from dc_engine import impact as I
    b1.use(name)
    PL.PY = b1_python(name)   # not this process's interpreter (venv-v26): the project's, as its B1 rows ran
    rows = sorted(A.v251_rows(name).values(), key=lambda r: r.get("rank", 0))
    tree = None
    print(time.strftime("%H:%M:%S"), "b1", name, len(rows), "rows, interpreter", PL.PY, flush=True)
    for k, r in enumerate(rows):
        scens = A._scs(r)
        f = os.path.join(work_out(), "b1", name, f"{r['id'][:12]}.json")
        if not scens or _complete(f, scens):
            continue
        gate(f"v26eval b1 {name} {r['id'][:10]}")
        p, c = r["parent"], r["id"]
        mp, kind = A.map_of(PL.WORK, name, r)
        res = {"id": c, "parent": p, "map": os.path.relpath(mp, PL.BASE_WORK), "map_kind": kind, "python": PL.PY,
               "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        base = PL.jload(os.path.join(PL.WORK, "b1", c[:12], "base_outcomes.json")) or {}
        plain = {n: tt for n, (ok_, tt) in base.items()}
        tree = PL.make_tree("v26", p)
        b1.use_targets(tree)
        caches = Caches(tree)
        for sc in scens:
            b1.to_parent(tree, p)
            try:
                if sc == "S":
                    b1.apply_source(tree, p, c)
                    edited = []
                else:
                    b1.apply_full(tree, p, c)
                    edited = [g for _, g in b1._changed(tree, p, c) if I._is_test_path(g) and g.endswith(".py")]
                def score_of(cov, sc=sc, edited=edited):
                    U, missing = b1.universe_at(cov, base, PL.failing(base), r.get("universe_def", "map"))
                    return Score(U, missing, plain, r[sc].get("failing"), edited,
                                 stored_raw((r[sc].get("selections") or {}).get("file")), r[sc]["tools"]["proviso"])
                res[sc] = {**select_all(tree, mp, caches, PL.PY, score_of), "edited_test_files": edited}
            except Exception as e:  # noqa: BLE001
                res[sc] = {"error": repr(e)[:300]}
        b1.to_parent(tree, p)
        res["secs"] = round(sum(x.get("secs", 0) for sc in scens for x in res[sc].values() if isinstance(x, dict)), 1)
        _write(f, res)
        print(time.strftime("%H:%M:%S"), "b1", name, f"[{k + 1}/{len(rows)}] {c[:10]}",
              {sc: {n: (v.get("n_raw") if "error" not in v else "ERR") for n, v in res[sc].items()
                    if isinstance(v, dict)} for sc in scens}, f"{res['secs']} s", flush=True)
    if tree:
        PL.reset(tree)


# --------------------------------------------------------------------------------------------------- B1b

def b1b_rows():
    """The v2.5.1 redo rows, and (user, 2026-12-18) B1b sympy's own v2.5.1 run (results/b1b/rows.w*.jsonl, format
    .../2.5.1), which the redo file does not hold."""
    redo = [r for r in rows_of([os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")])
            if r.get("status") == "ok" and isinstance(r.get("R"), dict) and "tools" in r["R"]]
    own = [r for r in rows_of(sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))))
           if r.get("repo") == "sympy__sympy" and str(r.get("format", "")).endswith("/2.5.1") and r.get("status") == "ok"
           and isinstance(r.get("R"), dict) and "tools" in r["R"]]
    return redo + own


def b1b_pending(r):
    """(user, 2026-12-18) A B1b sympy instance that ran through the disk freeze of 2026-12-16 is pending its rerun
    while its live row is still the recorded freeze row (results/disk_freeze_20261216.json: same secs); None otherwise."""
    fz = ((jl(os.path.join(RES, "disk_freeze_20261216.json")) or {}).get("b1b_sympy_v251_in_flight") or {}).get(r["id"])
    if fz and fz.get("row_secs") is not None and r.get("secs") == fz["row_secs"]:
        return "pending its disk-freeze rerun (results/disk_freeze_20261216.json): not selected, not counted"
    return None


def select_b1b(repo=None):
    import b1
    import b1b as B
    import pipeline as PL
    import rescore_v232 as RS
    import swe_probe as P
    meta, envs = P.load_instances(), B.envs_ok()
    # only the counted instances (inclusion.included): the gate table reads no other
    rows = sorted((r for r in b1b_rows() if (repo is None or r["repo"] == repo)
                   and (r.get("inclusion") or {}).get("included")), key=lambda r: (r["repo"], r["id"]))
    print(time.strftime("%H:%M:%S"), "b1b", repo or "all", len(rows), "counted rows read", flush=True)
    for k, r in enumerate(rows):
        f = os.path.join(work_out(), "b1b", f"{r['id']}.json")
        pend = b1b_pending(r)
        if pend:   # (user, 2026-12-18) recorded as pending, no selection; selected once its rerun row is the live one
            _write(f, {"id": r["id"], "repo": r["repo"], "pending": pend, "row_secs": r.get("secs"),
                       "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
            print(time.strftime("%H:%M:%S"), "b1b", f"[{k + 1}/{len(rows)}] {r['id']}", pend, flush=True)
            continue
        if _complete(f, ["R"]):
            continue
        gate(f"v26eval b1b {r['id']}")
        x = meta[r["id"]]
        B.configure(r["repo"], envs[(r["repo"], r["version"])])
        sf = os.path.join(PL.BASE_WORK, (r["R"].get("selections") or {}).get("file") or "-")
        mp = os.path.join(os.path.dirname(sf), "covmap.json")
        res = {"id": r["id"], "repo": r["repo"], "map": os.path.relpath(mp, PL.BASE_WORK), "python": PL.PY,
               "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        tree = os.path.join(PL.WORK, "trees", "v26")
        try:
            want = ((jl(mp) or {}).get("__base__") or {}).get("commit", "")
            fc = RS._fetch_commit(tree, P.repo_clone(r["repo"]), want)
            if not fc:
                raise RuntimeError(f"the map's fixed commit {want[:10]} is in no B1b worker tree")
            import valuerts_only as VO   # the tree as the v2.5.1 redo built it: test folder, install-written files
            VO._b1b_targets(tree)
            res["install_files"] = VO._b1b_install_files(tree, r["repo"], fc)
            B.keep_generated(tree)
            B.reverse(tree, fc, B.source_part(x["patch"]))
            base = PL.jload(os.path.join(os.path.dirname(mp), "base_outcomes.json")) or \
                PL.jload(os.path.join(PL.WORK, "b1b", r["id"], "base_outcomes.json")) or {}
            plain = {n: tt for n, (ok_, tt) in base.items()}

            def score_of(cov):
                U, missing = b1.universe_at(cov, base, PL.failing(base), r.get("universe_def") or "plain")
                return Score(U, missing, plain, r["R"].get("failing"), [], stored_raw(
                    (r["R"].get("selections") or {}).get("file")), r["R"]["tools"]["proviso"])
            res["R"] = select_all(tree, mp, Caches(tree), PL.PY, score_of)
            b1.to_parent(tree, fc)
        except Exception as e:  # noqa: BLE001
            res["error"] = repr(e)[:300]
        _write(f, res)
        print(time.strftime("%H:%M:%S"), "b1b", f"[{k + 1}/{len(rows)}] {r['id']}", res.get("error") or
              {n: v.get("n_raw") for n, v in res["R"].items()}, flush=True)


# --------------------------------------------------------------------------------------------------- B3

def b3_rows():
    return [r for r in rows_of(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl")))
            if r.get("status") == "ok" and isinstance(r.get("A"), dict) and "tools" in r["A"]
            and bool(r.get("reproduced")) and bool((r.get("inclusion") or {}).get("included", True))]


def b3sample():
    rows = b3_rows()
    inc = sorted(r["id"] for r in rows if (r["A"]["tools"].get("proviso") or {}).get("missed_visible"))
    comp = sorted(r["id"] for r in rows if "proviso" in r["A"]["tools"]
                  and not r["A"]["tools"]["proviso"].get("missed_visible"))
    pick = sorted(random.Random(SEED).sample(comp, 60))
    out = {"rule": f"counted B3 cases (status ok, reproduced, included); incomplete: ValueRTS's stored entry misses a "
                   f"visible failure; complete: random.Random({SEED}).sample(sorted complete ids, 60)",
           "incomplete": inc, "complete_sample": pick, "counted": len(rows), "complete_all": len(comp)}
    os.makedirs(OUTR, exist_ok=True)
    json.dump(out, open(os.path.join(OUTR, "b3_sample.json"), "w"), indent=1)
    print(len(inc), "incomplete,", len(pick), "of", len(comp), "complete")


def b3_map_commits():
    """(user, 2026-12-18) {B3 row id: its instance map's commit} for the rows whose stored base commit differs from it
    only in tool cache files (results/audit/b3_mapcommit.json, verdict "passes"); excluded instances are not listed."""
    out = {}
    for x in jl(os.path.join(RES, "audit", "b3_mapcommit.json")) or []:
        if x.get("verdict") == "passes":
            out.update({i: x["map_base"] for i in x["rows"]})
    return out


def select_b3(repo=None):
    import b1
    import b1b
    import b3 as B3
    import b3_missdiag as MD
    import pipeline as PL
    smp = jl(os.path.join(OUTR, "b3_sample.json"))
    want = set(smp["incomplete"]) | set(smp["complete_sample"])
    rows = sorted((r for r in b3_rows() if r["id"] in want and (repo is None or r["repo"] == repo)),
                  key=lambda r: (r["repo"], r["instance"], r["id"]))
    mc = b3_map_commits()
    if os.environ.get("V26_B3_MAPCOMMIT") == "1":
        # (user, 2026-12-18, option a) every stored B3 row whose instance map is from another commit that differs only
        # in tool cache files (results/audit/b3_mapcommit.json), counted or not, sample or not; run with V26_OUT set
        allr = {r["id"]: r for r in rows_of(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl")))
                if r.get("status") == "ok" and isinstance(r.get("A"), dict) and "tools" in r["A"]}
        # (user, 2026-12-18, second answer) the rows outside Track C's sample: the sample's are in Track C's own folder
        rows = sorted((allr[i] for i in mc if i in allr and i not in want and (repo is None or allr[i]["repo"] == repo)),
                      key=lambda r: (r["repo"], r["instance"], r["id"]))
    envs = b1b.envs_ok()
    for k, r in enumerate(rows):
        f = os.path.join(work_out(), "b3", re.sub(r"[^A-Za-z0-9_.-]+", "_", r["id"]) + ".json")
        if _complete(f, ["A"]):
            continue
        gate(f"v26eval b3 {r['id'][:40]}")
        x, c = MD.case_of(r["id"])
        B3.configure(r["repo"], x["version"], envs[(r["repo"], x["version"])])
        mp = os.path.join(PL.WORK, "b3", r["instance"], "covmap.json")
        res = {"id": r["id"], "repo": r["repo"], "instance": r["instance"],
               "map": os.path.relpath(mp, PL.BASE_WORK), "python": PL.PY,
               "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        tree = os.path.join(PL.WORK, "trees", "v26")
        fc = r["base_commit_tree"]
        if r["id"] in mc:   # (user, 2026-12-18) the instance map's own commit: the stored base differs only in cache files
            res["base_commit_stored"], fc = fc, mc[r["id"]]
            res["base_note"] = ("the instance map's own commit (results/audit/b3_mapcommit.json): the stored row's base "
                                "commit differs from it only in tool cache files (.dc-engine/), same parents")
        res["base_commit_used"] = fc
        try:
            import rescore_v232 as RS
            # the B3 worker trees' object stores as alternates (as rescore_v232 does for B1b's)
            got = RS._fetch_commit(tree, PL.REPOS[PL.REPO]["url"], fc)
            if not got:
                raise RuntimeError(f"base commit {fc[:10]} is in no B3 worker tree")

            def base_text(p_):
                p_ = os.path.join(tree, p_)
                return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
            _, agent = MD.agent_patch(r, x, c, base_text)
            res["applied"] = B3.apply_forward(tree, agent)
            base = PL.jload(os.path.join(PL.WORK, "b3", r["instance"], "base_outcomes.json")) or {}
            plain = {n: tt for n, (ok_, tt) in base.items()}
            edited = [g for g in B3._paths(agent) if b1.I._is_test_path(g) and g.endswith(".py")]
            sel_file = os.path.relpath(os.path.join(MD.case_dir(r), "A_selections.json"), PL.BASE_WORK)

            def score_of(cov):
                U, missing = b1.universe_at(cov, base, PL.failing(base), r.get("universe_def") or "plain")
                return Score(U, missing, plain, r["A"].get("failing"), edited, stored_raw(sel_file),
                             r["A"]["tools"]["proviso"])
            res["A"] = select_all(tree, mp, Caches(tree), PL.PY, score_of)
        except Exception as e:  # noqa: BLE001
            res["error"] = repr(e)[:300]
        finally:
            b1.to_parent(tree, fc)
        _write(f, res)
        print(time.strftime("%H:%M:%S"), "b3", f"[{k + 1}/{len(rows)}] {r['id'][:60]}", res.get("error") or
              {n: v.get("n_raw") for n, v in res["A"].items()}, flush=True)


# --------------------------------------------------------------------------------------------------- write

def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "b3sample":
        b3sample()
    elif a[0] == "select" and a[1] == "b1":
        select_b1(a[2])
    elif a[0] == "select" and a[1] == "b1b":
        select_b1b(a[2] if len(a) > 2 else None)
    elif a[0] == "select" and a[1] == "b3":
        select_b3(a[2] if len(a) > 2 else None)
    elif a[0] == "write":
        import v26_write
        v26_write.write()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
