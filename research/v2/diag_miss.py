"""diag_miss.py (user, 2026-12-01): read-only diagnosis of a ValueRTS miss in a B1 row (the tool is not changed).

  diag_miss.py run PROJECT PAIR SC TEST     -> <PROVISO_WORK>/<project>/diag-miss/<pair12>-<sc>.json
  diag_miss.py v232 PROJECT PAIR SC TEST    the same pair's selection with this checkout's src (run from ~/proviso-dev:
                                            v2.3.2) on the saved map, appended to that JSON
For the pair: the failing tests and their messages (the scenario run again on a tree of its own), the change (changed
functions, import-time values, non-Python files), the test's record in the saved map and why it does not link to the
change, the test under the recorder alone (its message), a fresh recording at P (whole suite; the test's file alone; the
test alone) and the selection on it, the selection on the saved map with each PROVISO_OFF part off, and the shared-build
facts (sphinx's shared_result)."""
from __future__ import annotations

import ast
import glob
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
from dc_engine import impact as I  # noqa: E402
from dc_engine import record as REC  # noqa: E402

OFFS = [("snapshot", {"PROVISO_OFF": "snapshot"}), ("files", {"PROVISO_OFF": "files"}),
        ("nameindex", {"PROVISO_OFF": "callers,bindings"}), ("fallbacks", {"PROVISO_OFF": "config,data,syntax,newfiles"}),
        ("traditional", {"PROVISO_MODE": "traditional"}), ("testimports", {"PROVISO_OFF": "testimports"}),
        ("clsnames", {"PROVISO_OFF": "clsnames"}), ("helpernames", {"PROVISO_OFF": "helpernames"}),
        ("volatile", {"PROVISO_OFF": "volatile"}), ("dyndoc", {"PROVISO_OFF": "dyndoc"}),
        ("conftest", {"PROVISO_OFF": "conftest"}), ("hints", {"PROVISO_OFF": "hints"}), ("docs", {"PROVISO_OFF": "docs"}),
        ("byname", {"PROVISO_OFF": "byname"})]


def _row(name, pair):
    for f in glob.glob(os.path.join(b1.res(), "rows.w*.jsonl")):
        for line in open(f):
            r = json.loads(line)
            if r["id"].startswith(pair):
                return r
    raise SystemExit(f"no row {pair}")


def _scenario(tree, p, c, sc):
    b1.to_parent(tree, p)
    if sc == "S":
        return b1.apply_source(tree, p, c)
    b1.apply_full(tree, p, c)
    return [f for _, f in b1._changed(tree, p, c)]


def _pytest(tree, args, plug=False, extra_env=None):
    e = PL.env(tree, [PL.PLUG] if plug else [])
    e.update(extra_env or {})
    r = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "no:randomly", "-q", "--tb=short",
                        "-rfE", *args], cwd=tree, env=e, capture_output=True, text=True, timeout=900)
    return r.returncode, (r.stdout + r.stderr)[-4000:]


def _select(tree, cov, env=None):
    old = {k: os.environ.get(k) for k in ("PROVISO_OFF", "PROVISO_MODE")}
    for k in old:
        os.environ.pop(k, None)
    os.environ.update(env or {})
    try:
        sel, why = I.selection(tree, cov, PL.PY)
    finally:
        for k, v in old.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v
    return sel, why


def _shared_build(tree, universe, plain):
    """Tests whose sphinx marker (on the function, its class or the module) passes shared_result."""
    tests = set()
    for f in sorted(glob.glob(os.path.join(tree, "tests", "**", "test_*.py"), recursive=True)):
        rel = os.path.relpath(f, tree)
        try:
            mod = ast.parse(open(f).read())
        except SyntaxError:
            continue

        def shared(decos):
            return any(isinstance(d, ast.Call) and "sphinx" in ast.unparse(d.func) and
                       any(k.arg == "shared_result" for k in d.keywords) for d in decos)
        mod_shared = any(isinstance(n, ast.Assign) and any(getattr(t, "id", "") == "pytestmark" for t in n.targets) and
                         "shared_result" in ast.unparse(n.value) for n in mod.body)
        for n in mod.body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
                if mod_shared or shared(n.decorator_list):
                    tests.add(f"{rel}::{n.name}")
            elif isinstance(n, ast.ClassDef):
                cls_shared = mod_shared or shared(n.decorator_list)
                for m in n.body:
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name.startswith("test"):
                        if cls_shared or shared(m.decorator_list):
                            tests.add(f"{rel}::{n.name}::{m.name}")
    ids = [u for u in universe if u.split("[", 1)[0] in tests]
    tot = sum(plain.get(u, 0) for u in universe) or 1e-9
    return {"functions": len(tests), "test_ids": len(ids), "universe": len(universe),
            "share_tests": round(len(ids) / max(1, len(universe)), 4),
            "share_time": round(sum(plain.get(u, 0) for u in ids) / tot, 4)}


def run(name, pair, sc, test):
    b1.use(name)
    r = _row(name, pair)
    p, c = r["parent"], r["id"]
    d = os.path.join(PL.WORK, "b1", c[:12])
    out_dir = os.path.join(PL.WORK, "diag-miss")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"{c[:12]}-{sc}.json")
    cov, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
    universe, missing = b1.universe_at(cov, base, PL.failing(base), r.get("universe_def", "map"))
    plain = {k: tt for k, (ok_, tt) in base.items()}
    res = {"project": name, "pair": c, "parent": p, "scenario": sc, "test": test, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "proviso": b1.proviso_version()}
    x = r[sc]
    res["failing"] = x["failing"]
    res["missed"] = {t: (x["tools"].get(t) or {}).get("missed") for t in x["tools"]}
    res["selected"] = {t: (x["tools"].get(t) or {}).get("selected") for t in x["tools"]}
    res["plain_at_P"] = base.get(test)
    rec = cov.get(test)
    res["record"] = rec
    res["record_fixtures"] = {k: {kk: v for kk, v in (cov.get("__fixtures__") or {}).get(k, {}).items() if kk != "fx"}
                              for k in (rec or {}).get("fx", [])}
    tree = PL.make_tree("diag-miss", p)
    b1.use_targets(tree)
    # the change
    changed = _scenario(tree, p, c, sc)
    res["changed_files"] = changed
    sel, why = _select(tree, cov)
    res["why"] = {k: (sorted(v)[:200] if isinstance(v, (set, list, tuple)) else v) for k, v in why.items()
                  if isinstance(v, (set, list, tuple, str, int, float, bool, type(None)))}
    res["selected_now"] = None if sel is None else (test in set(sel))
    cf = {tuple(f) for f in why.get("changed_functions", [])}
    recf = {tuple(f) for f in (rec or {}).get("funcs", [])}
    fxf = set()
    for k in (rec or {}).get("fx", []):
        fxf |= {tuple(f) for f in ((cov.get("__fixtures__") or {}).get(k) or {}).get("funcs", [])}
    res["link"] = {"changed_in_record": sorted(cf & recf), "changed_in_fixtures": sorted(cf & fxf),
                   "record_files": sorted({f for f, _ in recf | fxf})}
    res["diff_stat"] = subprocess.run(["git", "-C", tree, "diff", "--stat", p, c, "--", "."], capture_output=True,
                                      text=True).stdout[-3000:]
    # the failure in the scenario (run again)
    res["scenario_run"] = _pytest(tree, [test])
    # each switch off, on the saved map
    res["switch_off"] = {}
    for nm, env in OFFS:
        s2, w2 = _select(tree, cov, env)
        res["switch_off"][nm] = {"selected_test": True if s2 is None else test in set(s2),
                                 "n": None if s2 is None else len(PL.within(s2, set(universe))), "reason": w2.get("reason")}
    # at P: the test plain and under the recorder
    b1.to_parent(tree, p)
    res["plain_run_at_P"] = _pytest(tree, [test])
    tmpd = os.path.join(out_dir, f"{c[:12]}-rec")
    os.makedirs(tmpd, exist_ok=True)
    res["under_recorder_at_P"] = _pytest(tree, ["-p", "dc_engine.covplugin", test], plug=True,
                                         extra_env={"COVMAP_OUT": os.path.join(tmpd, "one.json"), "COVMAP_PKG": PL.CFG["pkg"]})
    # fresh recordings at P: whole suite, the test's file alone, the test alone
    f = test.split("::", 1)[0]
    fresh = {}
    for label, targets, nodes in (("whole suite", PL.CFG["targets"], None), ("file alone", [f], None),
                                  ("test alone", [f], {f: [test]})):
        o = os.path.join(tmpd, re.sub(r"\W", "_", label) + ".json")
        if os.path.exists(o):
            os.remove(o)
        b1.to_parent(tree, p)
        t0 = time.time()
        if label == "whole suite":
            m = PL.covmap(tree, o, 4)
        else:
            REC.record(tree, PL.CFG["pkg"], o, PL.PY, targets, 1, PL.CFG["before_test"],
                       ["-p", "no:randomly", *PL.CFG["pytest_args"]], PL.env(tree, [PL.PLUG]), nodes=nodes)
            m = PL.jload(o)
        rr = (m or {}).get(test)
        fresh[label] = {"secs": round(time.time() - t0), "record": {k: v for k, v in (rr or {}).items() if k != "fx"},
                        "funcs": len((rr or {}).get("funcs", []))}
        if label == "whole suite" and m:
            _scenario(tree, p, c, sc)
            s3, _ = _select(tree, m)
            fresh[label]["selected_test"] = True if s3 is None else test in set(s3)
    res["fresh"] = fresh
    b1.to_parent(tree, p)
    res["shared_build"] = _shared_build(tree, universe, plain)
    PL.jdump(res, out)
    print(out)


def v232(name, pair, sc, test):
    b1.use(name)
    r = _row(name, pair)
    p, c = r["parent"], r["id"]
    d = os.path.join(PL.WORK, "b1", c[:12])
    cov = PL.jload(os.path.join(d, "covmap.json"))
    tree = PL.make_tree("diag-miss-v232", p)
    b1.use_targets(tree)
    _scenario(tree, p, c, sc)
    sel, why = _select(tree, cov)
    out = os.path.join(PL.WORK, "diag-miss", f"{c[:12]}-{sc}.json")
    res = PL.jload(out) or {}
    res["v232_on_saved_map"] = {"src": I.__file__, "version": getattr(I, "VERSION", None),
                                "selected_test": True if sel is None else test in set(sel), "reason": why.get("reason")}
    b1.to_parent(tree, p)
    PL.jdump(res, out)
    print(out, res["v232_on_saved_map"])


if __name__ == "__main__":
    a = sys.argv[1:]
    {"run": run, "v232": v232}[a[0]](*a[1:5])
