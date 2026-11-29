"""v2.5-dev 28cdcbe (shared worker groups) on saved B1 data, three ways from the same parents. Run from a checkout whose
src/ is v2.5-dev 28cdcbe (or later) with eval-pc's research scripts. B1 and B1b are not touched (own trees).

  python research/v2/mpshare_eval.py complete            # sqlglot, parent aa64321744: 5 TestOptimizer tests in-process
  python research/v2/mpshare_eval.py pairs PROJECT       # every ok B1 pair (part B, whole-file variant), three maps
  python research/v2/mpshare_eval.py write               # results/v25/mpshare_eval.md

Per pair (parent P), as mprecord_eval part B whole-file: the test files that start worker processes and hold an always
test in the stored map are recorded whole at P twice with this checkout's recorder, PROVISO_OFF=mpshare (the previous
v2.5: a worker that outlives its test makes every later test always) and the default (such workers become a shared
group, a fixture-like record `<workers>@<test>` listed by every test they overlap). In copies of the stored map the
records of those files' tests (and their fixture and group records) are replaced. Three maps: stored (v2.3.2), mpshare
off, default. For each: always-selected tests (within the universe) and their share of suite time; the groups; the
selection for S and F (this checkout's selection code, the same for the three maps) scored against the row's confirmed
failures (b1.score). A confirmed failing test that a v2.5 map misses and the stored map does not is a blocker: the run
stops and the pair's file says which test and whether it lists a group."""
from __future__ import annotations

import ast
import glob
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import mprecord_eval as ME  # noqa: E402
from dc_engine import impact as I  # noqa: E402
from dc_engine import record as REC  # noqa: E402

GROUP = "<workers>@"
VARIANTS = (("stored", "v2.3.2 map as stored"), ("off", "v2.5, PROVISO_OFF=mpshare"), ("default", "v2.5 default (28cdcbe)"))
COMPLETE_PARENT = "aa64321744"


def recorder_has_groups():
    src = open(os.path.join(os.path.dirname(I.__file__), "covplugin.py")).read()
    return "_mp_share" in src


def record_files(tree, out, files, off):
    e = PL.env(tree, [PL.PLUG])
    e.pop("PROVISO_OFF", None)
    if off:
        e["PROVISO_OFF"] = off
    if os.path.exists(out):
        os.remove(out)
    t = time.time()
    REC.record(tree, PL.CFG["pkg"], out, PL.PY, files, 1, PL.CFG["before_test"],
               ["-p", "no:randomly", *PL.CFG["pytest_args"]], e)
    return PL.jload(out, {}), round(time.time() - t, 1)


def groups_of(cov):
    """{group key: {"tests": n listing it, "funcs": n, "always": bool}} of a map."""
    fx = cov.get("__fixtures__") or {}
    out = {k: {"tests": 0, "funcs": len(v.get("funcs", [])), "always": bool(v.get("always"))}
           for k, v in fx.items() if k.startswith(GROUP)}
    for n, v in I.tests_of(cov).items():
        for k in v.get("fx", ()):
            if k in out:
                out[k]["tests"] += 1
    return out


def lists_group(cov, n):
    return [k for k in (cov.get(n) or {}).get("fx", ()) if k.startswith(GROUP)]


def pairs(name):
    assert recorder_has_groups(), "run from a checkout with v2.5-dev 28cdcbe's recorder"
    b1.use(name)
    work = os.path.join(PL.WORK, "v25", "mpshare")
    os.makedirs(os.path.join(work, "maps"), exist_ok=True)
    rows = sorted((r for r in b1.rows(name).values() if r.get("status") == "ok"), key=lambda r: r["rank"])
    for k, r in enumerate(rows):
        f = os.path.join(work, f"{r['id'][:12]}.json")
        if os.path.exists(f):
            old = PL.jload(f, {})
            if old.get("blockers"):
                sys.exit(f"stopped: blocker recorded in {f}")
            continue
        ME.wait_load(r["id"])
        t0 = time.time()
        p, c = r["parent"], r["id"]
        d = os.path.join(PL.WORK, "b1", c[:12])
        cov, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
        res = {"id": c, "parent": p, "variants": {}}
        try:
            tree = PL.make_tree("v25-mps", p)
            b1.use_targets(tree)
            universe = set(PL.universe_of(cov, PL.failing(base)))
            plain = {kk: tt for kk, (ok_, tt) in base.items()}
            tot = sum(plain.get(n, 0) for n in universe) or 1e-9
            al = ME.always_tests(cov)
            files = sorted({n.split("::", 1)[0] for n in al})
            mpfiles = [x for x in files if os.path.exists(os.path.join(tree, x))
                       and ME.WORKER_USE.search(open(os.path.join(tree, x), errors="replace").read())]
            res["worker_files"] = mpfiles
            maps = {"stored": cov}
            for v, off in (("off", "mpshare"), ("default", "")):
                if not mpfiles:
                    maps[v] = cov
                    continue
                new, secs = record_files(tree, os.path.join(work, "maps", f"{c[:12]}.{v}.json"), mpfiles, off)
                replaced = sorted(n for n in I.tests_of(new) if n.split("::", 1)[0] in mpfiles)
                maps[v] = ME._replace(cov, new, replaced)
                res["variants"][v] = {"record_s": secs, "replaced": len(replaced),
                                      "not_rerecorded": len([n for n in I.tests_of(cov) if n.split("::", 1)[0] in mpfiles
                                                             and n not in new])}
            sels = {v: ME._selections(tree, p, c, r, m, universe) for v, m in maps.items()}
            res["blockers"] = []
            for v, m in maps.items():
                alv = ME.always_tests(m) & universe
                g = groups_of(m)
                vr = res["variants"].setdefault(v, {})
                vr.update({"always": len(alv), "always_time_share": round(sum(plain.get(n, 0) for n in alv) / tot, 4),
                           "groups": g, "scenarios": {}})
                for sc, s in sels[v].items():
                    truth = set(r[sc].get("failing", []))
                    chosen = set(universe) if s["sel"] is None else set(s["sel"])
                    sco = b1.score({"x": chosen}, {}, universe, plain, truth, {}, s["edited"])["x"]
                    vr["scenarios"][sc] = {"selected": sco["selected"], "pct_tests": round(100 * sco["selected"] / max(1, len(universe)), 2),
                                           "pct_time": round(100 * sco["time_share"], 2), "missed": sco["missed"],
                                           "full": s["sel"] is None, "reason": s["reason"],
                                           "row_selected_v232": (((r[sc].get("tools") or {}).get("proviso")) or {}).get("selected")}
            for v in ("off", "default"):
                for sc, x in res["variants"][v]["scenarios"].items():
                    lost = sorted(set(x["missed"]) - set(res["variants"]["stored"]["scenarios"][sc]["missed"]))
                    for t in lost:
                        res["blockers"].append({"variant": v, "scenario": sc, "test": t,
                                                "lists_group": lists_group(maps[v], t)})
            res["universe"] = len(universe)
        except Exception as e:  # noqa: BLE001
            res["error"] = repr(e)[:400]
        res["secs"] = round(time.time() - t0)
        PL.jdump(res, f)
        vs = res.get("variants", {})
        print(time.strftime("%H:%M:%S"), name, f"[{k + 1}/{len(rows)}] {c[:10]}",
              {v: (x.get("always"), len(x.get("groups") or {}),
                   {sc: (y["selected"], len(y["missed"])) for sc, y in (x.get("scenarios") or {}).items()})
               for v, x in vs.items()}, res.get("error", ""), f"({res['secs']} s)", flush=True)
        if res.get("blockers"):
            sys.exit(f"BLOCKER at {name} {c[:10]} (parent {p[:10]}): {res['blockers']}")


INPROC = '''"""(v2.5 evaluation, not part of sqlglot) TestOptimizer with its process pool replaced by in-process calls."""
from concurrent.futures import Future

from tests import test_optimizer as _to


class _InProcess:
    def submit(self, fn, *args, **kwargs):
        f = Future()
        try:
            f.set_result(fn(*args, **kwargs))
        except BaseException as e:  # noqa: BLE001
            f.set_exception(e)
        return f

    def shutdown(self, *a, **k):
        pass


class TestInProcess(_to.TestOptimizer):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()   # the class's own set-up (connection, ...); its pool has started no worker yet
        cls.pool.shutdown()
        cls.pool = _InProcess()
'''
HELPER = "tests/test_v25_inproc_optimizer.py"


def _pool_tests(tree):
    """TestOptimizer's test methods that call self.check_file (which submits to the pool), in file order."""
    src = open(os.path.join(tree, "tests", "test_optimizer.py")).read()
    out = []
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, ast.ClassDef) and node.name == "TestOptimizer":
            for fn in node.body:
                if isinstance(fn, ast.FunctionDef) and fn.name.startswith("test_") and any(
                        isinstance(x, ast.Attribute) and x.attr == "check_file" for x in ast.walk(fn)):
                    out.append(fn.name)
    return out


def complete():
    assert recorder_has_groups(), "run from a checkout with v2.5-dev 28cdcbe's recorder"
    b1.use("sqlglot")
    p = PL.git(PL.src_repo(), "rev-parse", COMPLETE_PARENT).strip()
    tree = PL.make_tree("v25-mps-c", p)
    b1.use_targets(tree)
    work = os.path.join(PL.WORK, "v25", "mpshare-complete")
    os.makedirs(work, exist_ok=True)
    ME.wait_load("complete:record")
    m, secs = record_files(tree, os.path.join(work, "file.default.json"), ["tests/test_optimizer.py"], "")
    groups = groups_of(m)
    res = {"parent": p, "record_s": secs, "groups": groups, "tests": []}
    cands = [f"tests/test_optimizer.py::TestOptimizer::{x}" for x in _pool_tests(tree)]
    chosen = [n for n in cands if lists_group(m, n)][:5]
    res["candidates_calling_check_file"] = len(cands)
    res["candidates_listing_a_group"] = len([n for n in cands if lists_group(m, n)])
    open(os.path.join(tree, HELPER), "w").write(INPROC)
    fx = m.get("__fixtures__") or {}
    try:
        for n in chosen:
            ME.wait_load(f"complete:{n}")
            key = n.rsplit("::", 1)[1]
            ni = f"{HELPER}::TestInProcess::{key}"
            mi, s2, pr = ME.run_pytest(tree, os.path.join(work, f"{key}.inproc.json"), [ni])
            ran = {f for f in I.test_funcs(mi, ni) if not f[0].startswith(HELPER)}
            own = {tuple(x) for x in (m.get(n) or {}).get("funcs", [])}
            gk = lists_group(m, n)
            grp = {tuple(x) for k in gk for x in (fx.get(k) or {}).get("funcs", [])}
            with_fx = I.test_funcs(m, n)   # own + every fixture record it lists (groups included)
            res["tests"].append({"test": n, "groups_listed": gk, "inproc_exit": pr.returncode, "inproc_s": s2,
                                 "inproc_always": (mi.get(ni) or {}).get("always"), "ran_inproc": len(ran),
                                 "own": len(own), "group": len(grp),
                                 "missing_from_own_plus_group": sorted(map(list, ran - own - grp))[:50],
                                 "missing_from_own_plus_group_n": len(ran - own - grp),
                                 "missing_from_all_records_n": len(ran - with_fx)})
            print(time.strftime("%H:%M:%S"), key, "ran", len(ran), "own", len(own), "group", len(grp),
                  "missing", len(ran - own - grp), "exit", pr.returncode, flush=True)
    finally:
        os.remove(os.path.join(tree, HELPER))
    PL.jdump(res, os.path.join(work, "complete.json"))


def _med(xs, nd=1):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), nd) if xs else "-"


def write():
    L = ["# v2.5-dev 28cdcbe: shared worker groups (mpshare), three ways from the same parents", "",
         "Recorder: v2.5-dev 28cdcbe (workers that outlive their test become a shared group, listed by every test they "
         "overlap; PROVISO_OFF=mpshare restores the previous v2.5, where such a worker makes every later test of the "
         "process always), run in its own worktree with eval-pc's harness; B1 and B1b stayed on the frozen tool. Per B1 "
         "pair, the test files that start worker processes and hold an always test in the stored map are recorded whole "
         "at the parent with each setting and replace those files' records in a copy of the stored map (part B, "
         "whole-file variant). The three maps are scored with the same selection code (this checkout's) against the "
         "row's confirmed failures. Selection only, no test run for scoring. `research/v2/mpshare_eval.py`.", ""]
    sup = glob.glob(os.path.join(PL.BASE_WORK, "*", "v25", "mpshare", "superseded", "*.json"))
    if sup:
        L += [f"{len(sup)} pairs were rerun after being frozen during run (old records kept in v25/mpshare/superseded/). "
              "The freezes were caused by a guard that counted page cache, not by memory pressure.", ""]
    blockers = []
    for name in ("sqlglot", "loguru"):
        b1.use(name)
        rs = [PL.jload(f) for f in sorted(glob.glob(os.path.join(PL.WORK, "v25", "mpshare", "*.json")))]
        ok = [r for r in rs if r and "error" not in r and r.get("variants")]
        n_rows = sum(1 for r in b1.rows(name).values() if r.get("status") == "ok")
        L += [f"## {name}: {len(ok)} of {n_rows} pairs ({sum(1 for r in rs if r and 'error' in r)} errors)", "",
              "| Variant | Always tests (median per pair) | Their share of suite time (median) | Groups per pair (median) | "
              "Tests listing a group (median per group) | Functions per group (median) | Groups marked always | "
              "S: median % tests / % time | F: median % tests / % time | Missed failing tests (S+F, pairs) |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for v, label in VARIANTS:
            xs = [r["variants"][v] for r in ok if v in r["variants"]]
            gs = [g for x in xs for g in (x.get("groups") or {}).values()]
            sc = lambda s, k: _med([x["scenarios"][s][k] for x in xs if s in x.get("scenarios", {})])
            missed = sum(len(x["scenarios"][s]["missed"]) for x in xs for s in x.get("scenarios", {}))
            L.append(f"| {label} | {_med([x['always'] for x in xs])} | {_med([100 * x['always_time_share'] for x in xs])}% | "
                     f"{_med([len(x.get('groups') or {}) for x in xs])} | {_med([g['tests'] for g in gs])} | "
                     f"{_med([g['funcs'] for g in gs])} | {sum(g['always'] for g in gs)} of {len(gs)} | "
                     f"{sc('S', 'pct_tests')} / {sc('S', 'pct_time')} | {sc('F', 'pct_tests')} / {sc('F', 'pct_time')} | "
                     f"{missed} |")
        al = [(r["id"][:10], k) for r in ok for k, g in (r["variants"].get("default", {}).get("groups") or {}).items()
              if g["always"]]
        L += ["", "Groups marked always (default): " + (", ".join(f"{i} `{k}`" for i, k in al[:20]) if al else "none")
              + (". The map stores no reason (worker still alive at session end, or an incomplete worker file): the "
                 "recorder deletes its worker files after recording." if al else "."), ""]
        blockers += [(name, r["id"][:10], r["parent"][:10], b) for r in ok for b in r.get("blockers", [])]
    L += [f"## Blockers: a confirmed failing test missed by a v2.5 map and not by the stored one ({len(blockers)})", ""]
    L += [f"- {n} pair {i} (parent {p}), {b['variant']} {b['scenario']}: `{b['test']}`; lists a group: "
          f"{', '.join(b['lists_group']) or 'no'}" for n, i, p, b in blockers] or ["None."]
    b1.use("sqlglot")
    c = PL.jload(os.path.join(PL.WORK, "v25", "mpshare-complete", "complete.json"))
    L += ["", f"## Completeness: sqlglot parent {COMPLETE_PARENT}, TestOptimizer tests that use the pool", ""]
    if c:
        L += [f"tests/test_optimizer.py recorded whole with the default (28cdcbe), {c['record_s']} s: "
              f"{len(c['groups'])} group(s) " + ", ".join(f"`{k}` ({g['tests']} tests, {g['funcs']} functions, "
                                                          f"always {g['always']})" for k, g in c["groups"].items())
              + f". Of {c['candidates_calling_check_file']} tests that call check_file (which submits to the pool), "
              f"{c['candidates_listing_a_group']} list a group; the first 5 were run alone in-process (the pool "
              "replaced by direct calls, a helper test file not counted) and every function each ran is looked up in "
              "its own record plus its group's record.", "",
              "| Test | Groups listed | Functions run in-process | Own record | Group record | Missing from own + group | "
              "Missing from all its records | In-process exit |", "|---|---|---|---|---|---|---|---|"]
        for t in c["tests"]:
            L.append(f"| `{t['test'].rsplit('::', 1)[1]}` | {len(t['groups_listed'])} | {t['ran_inproc']} | {t['own']} | "
                     f"{t['group']} | {t['missing_from_own_plus_group_n']} | {t['missing_from_all_records_n']} | "
                     f"{t['inproc_exit']} |")
        miss = [(t["test"].rsplit("::", 1)[1], f) for t in c["tests"] for f in t["missing_from_own_plus_group"]]
        L += ["", "Functions missing: " + ("; ".join(f"{t}: `{':'.join(map(str, f))}`" for t, f in miss[:30]) if miss
                                          else "none: complete for all 5.")]
    else:
        L.append("(not run)")
    out = os.path.join(HERE, "results", "v25", "mpshare_eval.md")
    open(out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv[1:]
    {"complete": lambda: complete(), "pairs": lambda: pairs(a[1]), "write": lambda: write()}[a[0]]()
