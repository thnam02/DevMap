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
    # (DIAG_ROWS: a redo's rows file, e.g. valuerts-v2.5.1/rows.jsonl, with DIAG_MAP its map, for a miss in a redo row)
    for f in ([os.environ["DIAG_ROWS"]] if os.environ.get("DIAG_ROWS") else glob.glob(os.path.join(b1.res(), "rows.w*.jsonl"))):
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
            # sphinx passes it as @pytest.mark.test_params(shared_result=...) (or inside @pytest.mark.sphinx)
            return any(isinstance(d, ast.Call) and any(k.arg == "shared_result" for k in d.keywords) for d in decos)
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
    mp = os.environ.get("DIAG_MAP") or os.path.join(d, "covmap.json")
    cov, base = PL.jload(mp), PL.jload(os.path.join(d, "base_outcomes.json"))
    universe, missing = b1.universe_at(cov, base, PL.failing(base), r.get("universe_def", "map"))
    plain = {k: tt for k, (ok_, tt) in base.items()}
    res = {"project": name, "pair": c, "parent": p, "scenario": sc, "test": test, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "map": os.path.relpath(mp, PL.BASE_WORK),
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
    cov = PL.jload(os.environ.get("DIAG_MAP") or os.path.join(d, "covmap.json"))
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


def _msg(run_out):
    rc, text = run_out
    lines = [l for l in text.splitlines() if l.strip()]
    keep = [l for l in lines if l.startswith(("E ", "FAILED", "ERROR")) or "Error" in l][:12]
    return rc, "\n".join(keep or lines[-8:])


def write(name):
    """results/b1/MISS_DIAGNOSIS_<PROJECT>.md from every diagnosis record of the project."""
    b1.use(name)
    recs = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(PL.WORK, "diag-miss", "*.json")))]
    recs = [r for r in recs if r.get("project") == name and "fresh" in r]
    L = [f"# ValueRTS misses in B1 {name}: diagnosis", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/diag_miss.py` (read-only; the tool "
         "is not changed). One section per missed failing test: the failure, what the change touches, the test's record "
         "in the saved map and why it does not link to the change, the test under the recorder, a fresh recording, each "
         "switch off on the saved map, and v2.3.2's selection on the same map.", ""]
    summ = os.path.join(PL.WORK, "diag-miss", "SUMMARY.md")   # the findings, written by hand after reading the records
    if os.path.exists(summ):
        L += [open(summ).read().strip(), ""]
    for r in recs:
        t = r["test"]
        rec = r.get("record") or {}
        L += [f"## {r['pair'][:12]} {r['scenario']}: `{t}`", "",
              f"Pair {r['pair'][:12]} (parent {r['parent'][:10]}), scenario {r['scenario']}; Proviso "
              f"{(r.get('proviso') or {}).get('tag') or (r.get('proviso') or {}).get('version')}.", "",
              "### 1. Failing tests and who misses them", "",
              f"Failing (confirmed) in the scenario: {len(r['failing'])} entries: " +
              ", ".join(f"`{x}`" for x in r["failing"][:15]) + ("" if len(r["failing"]) <= 15 else " ..."), ""]
        for tool in ("proviso", "namerts", "testmon", "ekstap", "tdad", "traditional"):
            if tool in r["missed"]:
                m = r["missed"][tool]
                L.append(f"- {tool}: selected {r['selected'].get(tool)}, missed "
                         f"{'-' if m is None else len(m)}" + ("" if not m else ": " + ", ".join(f"`{x}`" for x in m[:6]) +
                                                              (" ..." if len(m) > 6 else "")))
        rc, msg = _msg(r["scenario_run"])
        L += ["", f"The test run again in the scenario (exit {rc}):", "", "```", msg, "```", "",
              "### 2. What the commit changes", "",
              "```", r.get("diff_stat", "").strip()[-1500:], "```", "",
              f"Changed functions: {', '.join(f'`{f}:{n}`' for f, n in r['why'].get('changed_functions', [])[:20]) or 'none'}.",
              f"Changed import-time values: {', '.join(f'`{k}`' for k in r['why'].get('import_state_changed', [])[:20]) or 'none'}.",
              f"Selection reason: {r['why'].get('reason')}. Selected now on the saved map: {r['selected_now']}.", "",
              "### 3. The test's record in the saved map", "",
              f"In the plain run at P: {r.get('plain_at_P')}. Record: ok {rec.get('ok')}, always {rec.get('always')}, "
              f"{len(rec.get('funcs', []))} functions " +
              (f"({', '.join(f'`{f}:{n}`' for f, n in rec.get('funcs', [])[:8])})" if rec.get('funcs') else "") +
              f", classes {len(rec.get('classes', []))}, fixtures {len(rec.get('fx', []))}.",
              f"Changed functions in its own record: {r['link']['changed_in_record'] or 'none'}; in its fixtures' records: "
              f"{r['link']['changed_in_fixtures'] or 'none'}. Files in its record and fixtures: "
              f"{', '.join(f'`{f}`' for f in r['link']['record_files'][:10])}.", "", "Fixtures:", ""]
        for k, v in (r.get("record_fixtures") or {}).items():
            L.append(f"- `{k}`: {len(v.get('funcs', []))} functions, always {v.get('always')}")
        rc1, m1 = _msg(r["plain_run_at_P"])
        rc2, m2 = _msg(r["under_recorder_at_P"])
        L += ["", f"At P, the test alone: plain exit {rc1}; under the recorder (`-p dc_engine.covplugin`) exit {rc2}:", "",
              "```", m2, "```", "", "### 4. Shared build", ""]
        sb = r.get("shared_build") or {}
        shared_fx = [k for k in rec.get("fx", []) if "shared_result" in k]
        L += [f"The test's fixtures that come from sphinx's shared-result machinery: "
              f"{', '.join(f'`{k}`' for k in shared_fx) or 'none'}.", "",
              "### 5. A fresh recording", ""]
        for label, f in (r.get("fresh") or {}).items():
            fr = f.get("record") or {}
            L.append(f"- {label} ({f.get('secs')} s): ok {fr.get('ok')}, always {fr.get('always')}, {f.get('funcs')} functions"
                     + (f"; selected on it: {f.get('selected_test')}" if "selected_test" in f else ""))
        L += ["", "### 6. Each switch off on the saved map; v2.3.2", "",
              "| Off | Test selected | Selected (cut to the universe) |", "|---|---|---|"]
        for nm, x in (r.get("switch_off") or {}).items():
            L.append(f"| {nm} | {x['selected_test']} | {x['n']} |")
        v = r.get("v232_on_saved_map")
        L += ["", f"v2.3.2 on the same map: " + (f"selects the test: {v['selected_test']} (reason {v['reason']})" if v else "not run yet"),
              "", "### 7. Tests using a shared build in this project (at P)", "",
              f"{sb.get('functions')} test functions mark a shared build (`shared_result`), {sb.get('test_ids')} test ids of "
              f"{sb.get('universe')} ({100 * (sb.get('share_tests') or 0):.1f}% of the tests, "
              f"{100 * (sb.get('share_time') or 0):.1f}% of the suite's time).", ""]
    # (2026-12-01) test independence: the missed test alone (plain pytest) at the parent and the commit, and which
    # earlier test of the full plain run makes it pass (orderdep.py bisect)
    alone_f = os.path.join(PL.WORK, "diag-miss-alone.jsonl")
    alone = [json.loads(l) for l in open(alone_f)] if os.path.exists(alone_f) else []
    bis = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(os.path.dirname(PL.WORK), "orderdep", "bisect-*.json")))]
    bis = [b for b in bis if b.get("project") == name]
    if alone or bis:
        L += ["## Test independence", "",
              "Each missed test run alone with plain pytest (no recorder, no xdist), in a tree of its own, at the pair's "
              "parent and at its commit:", "", "| Commit | Exit | Result | Message |", "|---|---|---|---|"]
        for x in alone:
            L.append(f"| {x['commit']} | {x['rc']} | {x['summary']} | {x['message'].splitlines()[-2] if x['message'].count(chr(10)) else x['message']} |")
        for b in bis:
            L += ["", f"Which earlier test makes `{b['test']}` pass in the full plain run at {b['commit'][:10]} (one "
                  f"process, collection order; {b['tests_before']} tests in {b['files_before']} files run before it): "
                  f"alone it {'passes' if b['alone'] else 'fails'}; after every earlier file it "
                  f"{'passes' if b['full_prefix'] else 'fails'}."]
            if b.get("enabler_file"):
                L.append(f"Bisected: the first earlier file after which it passes is `{b['enabler_file']}` (that file "
                         f"followed by the test: {'passes' if b['enabler_file_alone_passes'] else 'fails'}); within it, "
                         f"`{b.get('enabler_test')}` (that test followed by the missed test: "
                         f"{'passes' if b.get('enabler_test_alone_passes') else 'fails'}).")
            ens = b.get("enabler_test")
            if ens:
                L += ["", f"`{ens}` in each pair's scenario (its outcome in the scenario's full run; selected by ValueRTS "
                      "or not):", ""]
                for r in recs:
                    d = os.path.join(PL.WORK, "b1", r["pair"][:12])
                    oc = (PL.jload(os.path.join(d, f"{r['scenario']}_outcomes.json")) or {}).get(ens)
                    sel = (PL.jload(os.path.join(d, f"{r['scenario']}_selections.json")) or {}).get("proviso")
                    outs = PL.jload(os.path.join(d, f"{r['scenario']}_outcomes.json")) or {}
                    fe = outs.get(ens.split("::", 1)[0])
                    what = (f"not run: its file `{ens.split('::', 1)[0]}` failed as a whole (did not collect)"
                            if oc is None and fe is not None and not fe[0] else f"outcome {oc}")
                    L.append(f"- {r['pair'][:12]} {r['scenario']}: {what}; ValueRTS selects it: "
                             f"{'full suite' if sel is None else ens in set(sel)}")
        L.append("")
    out = os.path.join(RES_DIR(), f"MISS_DIAGNOSIS_{name.upper()}.md")
    open(out, "w").write("\n".join(L) + "\n")
    print(out)


def RES_DIR():
    return os.path.join(os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results"), "b1")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "write":
        write(a[1])
    else:
        {"run": run, "v232": v232}[a[0]](*a[1:5])
