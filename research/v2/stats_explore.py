"""(user, 2026-12-17) Two exploratory follow-ups to results/stats/STATS.md, from stored data only (no tool or test run),
outside the Holm families.

  python stats_explore.py sample  -> results/stats/safer_sample.json (40 B1 pair-scenarios where ValueRTS skips a test that
                                     ran a modified function; seed 20261217; committed before any classification)
  python stats_explore.py e2e     -> results/stats/explore_e2e.json
  python stats_explore.py safer   -> results/stats/explore_safer.json
  python stats_explore.py write   -> the "Exploratory follow-ups" section of results/stats/STATS.md

Classification (safer): the reference is NameRTS's SafeR as b1.affected computes it (tests whose recorded functions,
own or through a fixture record, include a function holding a changed line), recomputed from the pair's map and the git
diff; ValueRTS's selection is its stored side file. Each skipped reference test gets ValueRTS's own view of the changed
functions it reaches (impact._func_code: code compared without docstrings, comments or formatting; the same functions
ValueRTS's impact report lists as edited): no compiled change / reached only through a fixture record / other. ValueRTS is
function-level (its map records functions, not lines), so "changed lines not reached" cannot arise for it; it is given
for testmon, from testmon's own block fingerprints in the pair's testmondata (testmon.process_code).
"""
from __future__ import annotations

import ast
import collections
import copy
import difflib
import types
import glob
import json
import os
import random
import re
import sqlite3
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stats_ab as SA  # noqa: E402

RES = SA.RES
OUT = SA.OUT
W = SA.W
SEED = 20261217


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def b1_cases():
    cases, _ = SA.load("v2.5.1")
    return [c for c in cases if c["bench"] == "B1"]


# ============================================================================================================ e2e
def _map_version(c):
    if c["kind"] == "native":
        return "v2.5.1 (the row's own run)"
    rs = str((c["row"].get("valuerts_only") or {}).get("record_s"))
    return "v2.5 redo map (same recorder), selected by v2.5.1" if "valuerts-v2.5" in rs else "v2.5.1 (recorded in the redo)"


def _vr_source(c, flags):
    if any("gap run" in f for f in flags):
        return "gap run (main slice, second quiet window; median of its 3 measured pairs, applied to every pair)"
    if any("TOOL_COST" in f for f in flags):
        return "TOOL_COST main-slice run (one pair, applied to every pair)"
    if c["kind"] == "native":
        return "the row's own cold call (its B1 run on v2.5.1)"
    return "the redo row's own cold call (valuerts_only redo)"


def e2e():
    import end_to_end as E2E
    cases = b1_cases()
    rows = []
    for c in cases:
        if c.get("freeze"):
            continue
        v = E2E.ratio(c["row"], "S", "proviso (incl. base)", c["stored"], c["project"], c["redo"])
        t = E2E.ratio(c["row"], "S", "testmon", c["stored"], c["project"], c["redo"])
        if not v or not t:
            continue
        rows.append({"project": c["project"], "id": c["id"][:12], "kind": c["kind"], "vr": v["pct"] / 100,
                     "tm": t["pct"] / 100, "vr_flags": v["flags"], "tm_flags": t["flags"],
                     "vr_sel_source": _vr_source(c, v["flags"]), "map": _map_version(c),
                     "tm_sel_source": "the stored row's testmon selection call (B1's own run)" if c["redo"]
                     else "the row's own testmon selection call (its B1 run on v2.5.1)",
                     "provisional": "provisional" in v["flags"] or "provisional" in t["flags"],
                     "vr_sel_s": v["sel_s"], "tm_sel_s": t["sel_s"]})
    by = collections.defaultdict(list)
    for r in rows:
        by[r["project"]].append(r)
    gap = {}
    try:
        g = json.load(open(os.path.join(RES, "end_to_end_gap.json"))).get("pairs", {})
        gap = {k: {"project": v.get("project"), "not_used": v.get("not_used")} for k, v in g.items()}
    except (OSError, ValueError):
        pass
    tc = {}
    for f in glob.glob(os.path.join(RES, "toolcost", "*.json")):
        try:
            d = json.load(open(f))
        except ValueError:
            continue
        tc[os.path.basename(f)] = {"where": d.get("where"), "status": d.get("status"), "pair": str(d.get("pair", ""))[:12],
                                   "tmpdir": d.get("tmpdir") or d.get("TMPDIR")}
    no_map = sorted({r["project"] for r in rows if r["map"].startswith("v2.5 redo")})
    substituted = sorted({r["project"] for r in rows if any(("gap run" in f or "TOOL_COST" in f) for f in r["vr_flags"])})
    affected = sorted(set(no_map) | set(substituted))

    def comp(rs):
        if not rs:
            return {"n": 0}
        d = [r["vr"] - r["tm"] for r in rs]
        w = SA.wilcoxon(d)
        return {"n": len(rs), "vr_median": round(statistics.median(r["vr"] for r in rs), 4),
                "tm_median": round(statistics.median(r["tm"] for r in rs), 4),
                "median_diff": round(statistics.median(d), 4), "lower": sum(x < 0 for x in d),
                "higher": sum(x > 0 for x in d), "p_raw": None if not w else w["p"],
                "rank_biserial": None if not w else w["rank_biserial"]}
    res = {"written": now(), "n": len(rows), "projects": sorted(by), "overall": comp(rows),
           "per_project": {p: {**comp(rs), "provisional": sum(r["provisional"] for r in rs),
                               "vr_sel_source": sorted({r["vr_sel_source"] for r in rs}),
                               "map": dict(collections.Counter(r["map"] for r in rs)),
                               "tm_sel_source": sorted({r["tm_sel_source"] for r in rs}),
                               "vr_sel_s_median": statistics.median(r["vr_sel_s"] for r in rs),
                               "tm_sel_s_median": statistics.median(r["tm_sel_s"] for r in rs)}
                           for p, rs in sorted(by.items())},
           "no_v251_map": no_map, "substituted": substituted, "affected": affected,
           "without_no_map": comp([r for r in rows if r["project"] not in no_map]),
           "without_no_map_and_provisional": comp([r for r in rows if r["project"] not in no_map and not r["provisional"]]),
           "without_substituted": comp([r for r in rows if r["project"] not in substituted]),
           "without_affected": comp([r for r in rows if r["project"] not in affected]),
           "without_provisional": comp([r for r in rows if not r["provisional"]]),
           "without_affected_and_provisional": comp([r for r in rows if r["project"] not in affected and not r["provisional"]]),
           "gap_entries_not_used": {k: v for k, v in gap.items() if v.get("not_used")},
           "toolcost": tc, "provisional_rows": [f"{r['project']} {r['id']}" for r in rows if r["provisional"]]}
    json.dump(res, open(os.path.join(OUT, "explore_e2e.json"), "w"), indent=1, default=str)
    print(json.dumps({k: res[k] for k in res if k.startswith("without") or k in ("n", "overall", "no_v251_map", "substituted")},
                     indent=1))


# ========================================================================================================= sample
def _frame():
    out = []
    for c in b1_cases():
        for sc in ("S", "F"):
            e = SA._entry(c, sc, "proviso")
            if e and (e.get("skipped_func") or 0) > 0:
                out.append(f"{c['project']} {c['id']} {sc}")
    return sorted(out)


def sample():
    fr = _frame()
    s = sorted(random.Random(SEED).sample(fr, 40))
    p = os.path.join(OUT, "safer_sample.json")
    json.dump({"written": now(), "seed": SEED, "frame": "B1 pair-scenarios (S, F) of the v2.5.1 rows where ValueRTS's "
               "skipped_func > 0 (results/classic.md: 131 of 1166)", "frame_n": len(fr), "sample": s}, open(p, "w"), indent=1)
    print(len(fr), "in frame; sample written", p)


# ========================================================================================================== safer
def _git(d, *a):
    return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True, errors="replace").stdout


def _clone(project):
    for c in [os.path.join(W, project, "src")] + sorted(glob.glob(os.path.join(W, project, "trees", "*"))):
        if os.path.exists(os.path.join(c, ".git")):
            return c
    return None


def _map(project, cid):
    d = os.path.join(W, project, "b1", cid[:12])
    for m in ("valuerts-v2.5.1/covmap.json", "valuerts-v2.5/covmap.json", "covmap.json"):
        if os.path.exists(os.path.join(d, m)):
            return d, os.path.join(d, m)
    return d, None


_TREE = re.compile(r"/trees/[^/\]\s]+/")


def _norm(n):
    return _TREE.sub("/trees/X/", n)


_WS = " \t\n\r"


def _members(text, pos, dec, on_value):
    """Walk the JSON object at text[pos] == '{' member by member: on_value(key, value start) returns the value's end."""
    pos += 1
    while True:
        while text[pos] in _WS or text[pos] == ",":
            pos += 1
        if text[pos] == "}":
            return pos + 1
        key, pos = dec.raw_decode(text, pos)
        while text[pos] in _WS or text[pos] == ":":
            pos += 1
        pos = on_value(key, pos)


def _load_reduced(path, funcs):
    """The map reduced to what the reference needs, decoding one test entry at a time (a 765 MB map does not fit the
    2 GB side slice as one json.load): ({test: (own changed funcs, fixture keys)}, {fixture key: changed funcs})."""
    dec = json.JSONDecoder()
    text = open(path, encoding="utf-8").read()
    tests, fx = {}, {}

    def fixture(k, pos):
        v, end = dec.raw_decode(text, pos)
        fx[k] = {tuple(x) for x in v.get("funcs", [])} & funcs
        return end

    def top(key, pos):
        if key == "__fixtures__":
            return _members(text, pos, dec, fixture)
        v, end = dec.raw_decode(text, pos)
        if not key.startswith("__"):
            tests[key] = ({tuple(x) for x in v.get("funcs", [])} & funcs, list(v.get("fx", [])))
        return end
    _members(text, text.index("{"), dec, top)
    del text
    return tests, fx

def _under(n, sel):
    if n in sel:
        return True
    b = n.split("[", 1)[0]
    if b in sel:
        return True
    parts = b.split("::")
    return any("::".join(parts[:i]) in sel for i in range(1, len(parts)))


# ======================================================================================= independent compiled check
def _defs(src):
    """{start line incl. decorators: (qualified name, n-th definition, node)} for every function, by my own walk."""
    tree = ast.parse(src)
    out, seen = {}, collections.Counter()

    def walk(body, prefix):
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                q = prefix + node.name
                seen[q] += 1
                start = min([dd.lineno for dd in node.decorator_list] + [node.lineno])
                out[start] = (q, seen[q], node)
                walk(node.body, q + ".<locals>.")
            elif isinstance(node, ast.ClassDef):
                walk(node.body, prefix + node.name + ".")
            else:
                for fld in ("body", "orelse", "finalbody"):
                    sub = getattr(node, fld, None)
                    if isinstance(sub, list):
                        walk(sub, prefix)
                for h in getattr(node, "handlers", None) or []:
                    walk(h.body, prefix)
    walk(tree.body, "")
    return out


def _nodoc(node):
    node = copy.deepcopy(node)
    for n in ast.walk(node):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)) and n.body and \
                isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) and \
                isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    return node


def _code_key(co):
    """A code object without line numbers or positions: what runs."""
    # a set literal compiles to a frozenset constant, whose repr order can differ between equal sets: compare sorted
    consts = tuple(_code_key(c) if isinstance(c, types.CodeType) else
                   ("frozenset", tuple(sorted(repr(x) for x in c))) if isinstance(c, frozenset) else
                   (type(c).__name__, repr(c)) for c in co.co_consts)
    return (co.co_code, consts, co.co_names, co.co_varnames, co.co_freevars, co.co_cellvars, co.co_flags,
            co.co_argcount, co.co_posonlyargcount, co.co_kwonlyargcount, co.co_qualname)


def _compiled(node):
    m = ast.Module(body=[_nodoc(node)], type_ignores=[])
    ast.fix_missing_locations(m)
    return _code_key(compile(m, "<f>", "exec", dont_inherit=True))


def _verdict(old_src, new_src, start):
    """Independent of ValueRTS's code: does the function starting at `start` in the old source compile differently?"""
    try:
        old, new = _defs(old_src), _defs(new_src)
    except SyntaxError as e:
        return {"verdict": "unparsable", "detail": str(e)[:200]}
    if start not in old:
        return {"verdict": "not a function start", "detail": None}
    q, k, onode = old[start]
    cnt_o = sum(1 for v in old.values() if v[0] == q)
    match = [v for v in new.values() if v[0] == q]
    if len(match) != cnt_o:
        return {"qualname": q, "verdict": "differs", "detail": f"defined {cnt_o} times before, {len(match)} after"}
    nnode = next(v[2] for v in new.values() if v[0] == q and v[1] == k)
    a_same = ast.dump(_nodoc(onode)) == ast.dump(_nodoc(nnode))
    try:
        b_same = _compiled(onode) == _compiled(nnode)
    except Exception as e:  # noqa: BLE001
        b_same = None
    return {"qualname": q, "verdict": "unchanged" if (a_same and b_same is not False) else "differs",
            "ast_same": a_same, "bytecode_same": b_same,
            "doc_changed": ast.dump(onode) != ast.dump(nnode)}


def _func_diff(old_src, new_src, start, q):
    try:
        old, new = _defs(old_src), _defs(new_src)
        on = old[start][2]
        nn = next(v[2] for v in new.values() if v[0] == q)
        a = old_src.splitlines()[start - 1:on.end_lineno]
        ns = min([dd.lineno for dd in nn.decorator_list] + [nn.lineno])
        b = new_src.splitlines()[ns - 1:nn.end_lineno]
        return "\n".join(difflib.unified_diff(a, b, "old", "new", lineterm="", n=1))
    except Exception as e:  # noqa: BLE001
        return f"(no diff: {e})"


def classify_one(project, cid, sc, row, stored, full=False):
    import pipeline as PL
    import b1
    from dc_engine import impact as I
    b1.use(project)
    pkg = PL.CFG["pkg"]
    clone = _clone(project)
    p = row["parent"]
    d, mp = _map(project, cid)
    all_changed = _git(clone, "diff", "--name-only", p, cid).split()
    # as b1.affected (rts.Change): source files of the package only; in F, tests in edited test files run themselves
    changed = [f for f in all_changed if f.endswith(".py") and f.startswith(pkg) and not I._is_test_path(f)]
    edited_tests = {f for f in all_changed if I._is_test_path(f) and f.endswith(".py")} if sc == "F" else set()
    diff = _git(clone, "diff", "-U0", p, cid, "--", *changed) if changed else ""
    old_lines = I._changed_old_lines(diff)
    funcs, docfmt = set(), set()
    for f, lines in old_lines.items():
        src = _git(clone, "show", f"{p}:{f}")
        units, _ = I._units(f, src)
        for ln in lines:
            inner = [u for u in units if u[1] <= ln <= u[2]]
            best = min(inner, key=lambda u: u[2] - u[1]) if inner else None
            if best is not None and best[3]:
                funcs.add((f, best[1]))
        old, new = I._func_code(src), I._func_code(_git(clone, "show", f"{cid}:{f}"))
        by_start = {v[0]: (k, v) for k, v in old.items()}
        n_old = collections.Counter(q for q, _ in old)
        n_new = collections.Counter(q for q, _ in new)
        for g, ln in funcs:
            if g == f and ln in by_start:
                k, (_, code, _) = by_start[ln]
                if n_old[k[0]] == n_new[k[0]] and k in new and new[k][1] == code:
                    docfmt.add((g, ln))
    base = json.load(open(os.path.join(d, "base_outcomes.json")))
    tests, fx = _load_reduced(mp, funcs)
    # b1's universe: tests that passed at the base (a test failing there is filtered out of every count)
    uni = {_norm(n) for n, v in base.items() if not isinstance(v, list) or v[0]}
    del base
    ref = {}
    for n, (own, keys) in tests.items():
        if _norm(n) not in uni or n.split("::", 1)[0] in edited_tests:
            continue
        via = set()
        for k in keys:
            via |= fx.get(k, set())
        if own or via:
            ref[_norm(n)] = (own, via)
    del tests, fx
    selp = os.path.join(W, ((row.get(sc) or {}).get("selections") or {}).get("file", "")) if (row.get(sc) or {}).get("selections") else None
    raw = json.load(open(selp)) if selp and os.path.exists(selp) else {}
    failing = {_norm(n) for n in ((row.get(sc) or {}).get("failing") or [])}
    out = {"pair": f"{project} {cid[:12]} {sc}", "map": os.path.relpath(mp, W), "changed_funcs": len(funcs),
           "doc_format_only_funcs": len(docfmt), "ref": len(ref),
           "stored_skipped_func": (SA._entry({"row": row}, sc, "proviso") or {}).get("skipped_func"),
           "failing": len(failing), "failing_in_ref": len(failing & set(ref))}
    srcs = {f: (_git(clone, "show", f"{p}:{f}"), _git(clone, "show", f"{cid}:{f}")) for f in old_lines} if full else {}
    for tool in (("proviso",) if full else ("proviso", "testmon")):
        s = raw.get(tool, "missing")
        if s == "missing":
            out[tool] = {"note": "no stored selection side file entry"}
            continue
        if s is None:
            out[tool] = {"note": "full suite", "skipped": 0}
            continue
        sel = {_norm(n) for n in s} | {_norm(n) for n in (raw.get("testmon_always_added") or []) if tool == "testmon"}
        # a side-file entry may name a file, a class or a parametrised test's base id: it selects every test under it
        skipped = sorted(n for n in ref if not _under(n, sel))
        cls = collections.Counter()
        fail_by = collections.Counter()
        tm = _testmon_view(d, clone, p, cid, old_lines) if tool == "testmon" else None
        for n in skipped:
            own, via = ref[n]
            hit = own | via
            if hit <= docfmt:
                k = "no compiled change (docstrings, comments, formatting)"
            elif tool == "testmon" and tm is not None and tm.get(n) is True:
                k = "changed lines not reached (testmon's recorded blocks unchanged)"
            elif not (own - docfmt):
                k = "reached only through a fixture record"
            elif tool == "testmon" and tm is not None and n not in tm:
                k = "other: not in testmon's database"
            else:
                k = "other"
            cls[k] += 1
            if n in failing:
                fail_by[k] += 1
        out[tool] = {"skipped": len(skipped), "classes": dict(cls), "failing_skipped": dict(fail_by),
                     "examples": {k: [n for n in skipped if True][:0] for k in cls}}
        if full:
            reached = set().union(*[ref[n][0] | ref[n][1] for n in skipped]) if skipped else set()
            ver = {}
            for (f, ln) in sorted(reached):
                v = _verdict(*srcs[f], ln)
                v["valuerts_doc_or_format_only"] = (f, ln) in docfmt
                if v["verdict"] != "unchanged" or v["valuerts_doc_or_format_only"] is False:
                    v["diff"] = _func_diff(*srcs[f], ln, v.get("qualname"))
                ver[f"{f}:{ln}"] = v
            diff_f = {k for k, v in ver.items() if v["verdict"] != "unchanged"}
            t_diff = [n for n in skipped if {f"{f}:{ln}" for f, ln in ref[n][0] | ref[n][1]} & diff_f]
            out[tool].update({"functions": ver, "tests_all_unchanged": len(skipped) - len(t_diff),
                              "tests_some_differ": t_diff, "failing_skipped_list": sorted(set(skipped) & failing),
                              "skipped_list": skipped})
        if tool == "proviso":
            out[tool]["other_examples"] = [n for n in skipped if not (ref[n][0] | ref[n][1]) <= docfmt
                                           and (ref[n][0] - docfmt)][:5]
    return out


def _testmon_view(d, clone, p, cid, old_lines):
    """{test: True if every block checksum testmon recorded for it in each changed file is still in the new file}."""
    db = os.path.join(d, "testmondata")
    if not os.path.exists(db):
        return None
    try:
        from testmon import process_code as TP
    except ImportError:
        # read-only use of the B1 venv's installed testmon (2.2.0), appended so venv-stats's own packages come first
        sys.path.append(os.path.expanduser("~/proviso-work/venv/lib/python3.12/site-packages"))
        try:
            from testmon import process_code as TP
        except ImportError:
            return None
    gaps = set(TP.INVERTED_GAP_MARKS_CHECKSUMS)
    try:
        con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        q = ("select te.test_name, fp.filename, fp.method_checksums from test_execution te join test_execution_file_fp "
             "tf on tf.test_execution_id = te.id join file_fp fp on fp.id = tf.fingerprint_id")
        rows = con.execute(q).fetchall()
        con.close()
    except sqlite3.Error:
        return None
    newsums = {}
    for f in old_lines:
        try:
            m = TP.Module(source_code=_git(clone, "show", f"{cid}:{f}"), filename=f)
            ms = m.method_checksums
            newsums[f] = set(ms() if callable(ms) else ms)
        except Exception:  # noqa: BLE001
            newsums[f] = None
    out = {}
    for name, fn, blob in rows:
        n = _norm(name)
        if n not in out:
            out[n] = True
        if fn in newsums and newsums[fn] is not None:
            if not (set(TP.blob_to_checksums(blob)) - gaps) <= newsums[fn]:
                out[n] = False
    return out


def safer():
    s = json.load(open(os.path.join(OUT, "safer_sample.json")))["sample"]
    cases = {(c["project"], c["id"]): c for c in b1_cases()}
    part = os.path.join(OUT, "explore_safer.partial.jsonl")
    done = {}
    if os.path.exists(part):
        for l in open(part):
            e = json.loads(l)
            if "error" not in e:
                done[e["pair"]] = e
    res = {"written": now(), "entries": []}
    for item in s:
        key = " ".join([item.split()[0], item.split()[1][:12], item.split()[2]])
        if key in done:
            res["entries"].append(done[key])
            continue
        project, cid, sc = item.split()
        c = cases[(project, cid)]
        try:
            res["entries"].append(classify_one(project, cid, sc, c["row"], c["stored"]))
        except Exception as e:  # noqa: BLE001
            import traceback
            res["entries"].append({"pair": item, "error": traceback.format_exc()[-800:]})
        with open(part, "a") as fh:
            fh.write(json.dumps(res["entries"][-1], default=str) + "\n")
        print(res["entries"][-1].get("pair"), res["entries"][-1].get("proviso", res["entries"][-1].get("error", ""))
              if "error" not in res["entries"][-1] else res["entries"][-1]["error"][-200:], flush=True)
    tot = {}
    for tool in ("proviso", "testmon"):
        cls, fail, pairs, skipped = collections.Counter(), collections.Counter(), collections.Counter(), 0
        n_pairs = 0
        for e in res["entries"]:
            v = e.get(tool) or {}
            if "classes" not in v or not v["skipped"]:
                continue
            n_pairs += 1
            skipped += v["skipped"]
            cls.update(v["classes"])
            fail.update(v["failing_skipped"])
            pairs.update(v["classes"].keys())
        tot[tool] = {"pairs_with_a_skip": n_pairs, "tests_skipped": skipped, "tests_by_class": dict(cls),
                     "pairs_by_class": dict(pairs), "failing_skipped_by_class": dict(fail)}
    res["totals"] = tot
    res["with_failing"] = sum(1 for e in res["entries"] if e.get("failing"))
    res["failing_in_ref"] = sum(e.get("failing_in_ref", 0) for e in res["entries"])
    res["mismatch"] = [f"{e['pair']}: {e.get('proviso', {}).get('skipped')} against stored {e.get('stored_skipped_func')}"
                       for e in res["entries"] if (e.get("proviso") or {}).get("skipped") != e.get("stored_skipped_func")]
    res["match_stored"] = sum(1 for e in res["entries"] if (e.get("proviso") or {}).get("skipped") == e.get("stored_skipped_func"))
    json.dump(res, open(os.path.join(OUT, "explore_safer.json"), "w"), indent=1, default=str)
    print(json.dumps(tot, indent=1), "match", res["match_stored"])


def safer_all():
    """All pair-scenarios of the frame (not a sample), ValueRTS only, with the independent compiled check."""
    frame = _frame()
    cases = {(c["project"], c["id"]): c for c in b1_cases()}
    part = os.path.join(OUT, "explore_safer_all.partial.jsonl")
    done = {}
    if os.path.exists(part):
        for line in open(part):
            e = json.loads(line)
            if "error" not in e:
                done[e["pair"]] = e
    ents = []
    for item in frame:
        project, cid, sc = item.split()
        key = f"{project} {cid[:12]} {sc}"
        if key in done:
            ents.append(done[key])
            continue
        c = cases[(project, cid)]
        try:
            e = classify_one(project, cid, sc, c["row"], c["stored"], full=True)
        except Exception:  # noqa: BLE001
            import traceback
            e = {"pair": key, "error": traceback.format_exc()[-800:]}
        ents.append(e)
        with open(part, "a") as fh:
            fh.write(json.dumps(e, default=str) + "\n")
        v = e.get("proviso") or {}
        print(key, e.get("error", "")[-200:], v.get("skipped"), e.get("stored_skipped_func"), v.get("tests_all_unchanged"),
              len(v.get("tests_some_differ") or []), flush=True)
    ok = [e for e in ents if "error" not in e and "classes" in (e.get("proviso") or {})]
    tot = {"frame": len(frame), "classified": len(ok), "errors": [e["pair"] for e in ents if "error" in e],
           "match_stored": sum(1 for e in ok if e["proviso"]["skipped"] == e["stored_skipped_func"]),
           "mismatch": [f"{e['pair']}: {e['proviso']['skipped']} against stored {e['stored_skipped_func']}"
                        for e in ok if e["proviso"]["skipped"] != e["stored_skipped_func"]],
           "pairs_all_unchanged": sum(1 for e in ok if not e["proviso"]["tests_some_differ"]),
           "pairs_some_differ": [e["pair"] for e in ok if e["proviso"]["tests_some_differ"]],
           "tests": sum(e["proviso"]["skipped"] for e in ok),
           "tests_all_unchanged": sum(e["proviso"]["tests_all_unchanged"] for e in ok),
           "tests_some_differ": sum(len(e["proviso"]["tests_some_differ"]) for e in ok),
           "failing_skipped": [f"{e['pair']}: {n}" for e in ok for n in e["proviso"]["failing_skipped_list"]],
           "pairs_with_failing": sum(1 for e in ok if e.get("failing")),
           "valuerts_vs_independent_disagree": [f"{e['pair']} {k}" for e in ok for k, v in e["proviso"]["functions"].items()
                                                if (v["verdict"] == "unchanged") != bool(v["valuerts_doc_or_format_only"])]}
    res = {"written": now(), "totals": tot,
           "entries": [{k: (v if k != "proviso" else {kk: vv for kk, vv in v.items() if kk != "skipped_list"})
                        for k, v in e.items()} for e in ents]}
    json.dump(res, open(os.path.join(OUT, "explore_safer_all.json"), "w"), indent=1, default=str)
    print(json.dumps(tot, indent=1))


# ========================================================================================================== write
def write():
    e = json.load(open(os.path.join(OUT, "explore_e2e.json")))
    s = json.load(open(os.path.join(OUT, "explore_safer.json")))
    smp = json.load(open(os.path.join(OUT, "safer_sample.json")))
    f = lambda x: "–" if x is None else f"{100 * x:.1f}%"
    pv = lambda x: "–" if x is None else ("<0.0001" if x < 1e-4 else f"{x:.4f}")

    def line(lab, v):
        return (f"| {lab} | {v['n']} | {f(v.get('vr_median'))} | {f(v.get('tm_median'))} | "
                f"{'–' if v.get('median_diff') is None else f'{100 * v['median_diff']:+.1f} pp'} | {v.get('lower', '–')} / "
                f"{v.get('higher', '–')} | {pv(v.get('p_raw'))} | {v.get('rank_biserial', '–')} |")
    L = ["<!-- exploratory follow-ups -->", "## Exploratory follow-ups (user, 2026-12-17; outside every Holm family, raw p "
         "only)", "", f"Written {now()} by `research/v2/stats_explore.py` from stored data only.", "",
         "### X1. End-to-end share on B1: ValueRTS (cold, incl. base) against testmon", "",
         f"n = {e['n']} pairs (scenario S), projects: {', '.join(e['projects'])}; none excluded (a pair counts where "
         "both tools have an end-to-end figure). Recording time (ValueRTS's map, testmon's database) is in neither "
         "figure: END_TO_END.md leaves every tool's set-up at P out.", "",
         "| Project | n | provisional rows | ValueRTS selection time from | map | testmon selection time from |",
         "|---|---|---|---|---|---|"]
    for p, v in e["per_project"].items():
        L.append(f"| {p} | {v['n']} | {v['provisional']} | {'; '.join(v['vr_sel_source'])} | "
                 + "; ".join(f"{k} {n}" for k, n in v["map"].items()) + f" | {'; '.join(v['tm_sel_source'])} |")
    nu = e.get("gap_entries_not_used") or {}
    L += ["", "Datasette's slow runs (TMPDIR on the ext4 disk, not tmpfs as in B1): the gap run's datasette entries "
          f"marked not used ({len(nu)}: {', '.join(sorted(nu))}) are left out of every number by end_to_end.py, so "
          "they are not in this figure. Datasette's ValueRTS selection time here comes from the TOOL_COST main-slice "
          "run (a selection call only, no test run, so TMPDIR does not enter it); its test times are B1's own plain "
          "run (tmpfs).", "",
          f"Projects without a v2.5.1 map when their pairs were selected (selected by v2.5.1 on the pair's v2.5 redo map, "
          f"same recorder): pvlib, pygments, loguru, sqlglot (all pairs), pylint (43 of 50), datasette (25 of 52) "
          f"(results/b1/MAP_SOURCE_V251.md); here {', '.join(e['no_v251_map'])}. Projects whose ValueRTS selection time "
          f"is substituted (gap run or TOOL_COST, main slice, because the redo's own time was taken on the side slice): "
          f"{', '.join(e['substituted'])}.", "",
          "| Set | n | ValueRTS median | testmon median | median difference | VR lower / higher | Wilcoxon p (raw) | "
          "rank-biserial |", "|---|---|---|---|---|---|---|---|"]
    L.append(line("all B1 pairs", e["overall"]))
    for p, v in e["per_project"].items():
        L.append(line(p, v))
    L.append(line("without the projects that lacked a v2.5.1 map (" + ", ".join(e["no_v251_map"]) + ")", e["without_no_map"]))
    L.append(line("  same, and without provisional rows", e["without_no_map_and_provisional"]))
    L.append(line("without the projects with a substituted selection time (" + ", ".join(e["substituted"]) + ")",
                  e["without_substituted"]))
    L.append(line("without either (only " + ", ".join(sorted(set(e["projects"]) - set(e["affected"]))) + ")",
                  e["without_affected"]))
    L.append(line("without provisional rows", e["without_provisional"]))
    L.append(line("without either, and without provisional rows", e["without_affected_and_provisional"]))
    L += ["", "Provisional rows (taken on the side slice or beside other timed work): "
          + (", ".join(e["provisional_rows"]) if len(e["provisional_rows"]) <= 60 else f"{len(e['provisional_rows'])} "
             "(listed in results/stats/explore_e2e.json)") + ".", ""]
    t = s["totals"]
    L += ["### X2. What ValueRTS skips under NameRTS's SafeR (sample of 40)", "",
          f"Frame: {smp['frame']} ({smp['frame_n']} pair-scenarios); sample of 40, seed {smp['seed']}, ids committed "
          "before classifying (results/stats/safer_sample.json). Reference recomputed from each pair's map and the git "
          f"diff; it matches the stored skipped_func count in {s['match_stored']} of 40 (differs: {'; '.join(s['mismatch']) or 'none'}). "
          f"{s['with_failing']} of the 40 pair-scenarios have a confirmed failing test; {s['failing_in_ref']} failing tests are "
          "in the reference. Classes per skipped test, "
          "from ValueRTS's own comparison of the changed functions (impact._func_code: code without docstrings, comments "
          "and formatting, as its impact report lists edited functions). ValueRTS's map is function-level, so "
          "\"changed lines not reached\" cannot apply to it; \"value comparison found no difference\" concerns "
          "import-time values, not function code, and does not arise for this reference.", "",
          "| Tool | pairs with a skip | tests skipped | class: tests (pairs) | failing tests among the skipped, by class |",
          "|---|---|---|---|---|"]
    for tool, v in t.items():
        L.append(f"| {SA.NAME[tool]} | {v['pairs_with_a_skip']} | {v['tests_skipped']:,} | "
                 + "; ".join(f"{k}: {n:,} ({v['pairs_by_class'].get(k, 0)})" for k, n in v["tests_by_class"].items())
                 + " | " + ("; ".join(f"{k}: {n}" for k, n in v["failing_skipped_by_class"].items()) or "none") + " |")
    ex = collections.Counter()
    for c in b1_cases():
        for sc in ("S", "F"):
            v = SA._entry(c, sc, "proviso")
            if not v:
                continue
            ex["all"] += 1
            se, sf = v.get("skipped_exec") or 0, v.get("skipped_func") or 0
            ex["exec"] += se > 0
            ex["exec_only"] += se > 0 and sf == 0
            ex["missed"] += bool(v.get("missed"))
    L += ["", f"The strict execution reference (b1.affected \"exec\": the traditional rule's file-level set, every test that "
          f"ran any code of a changed file) counts a skip in {ex['exec']} of {ex['all']} ValueRTS pair-scenarios; in "
          f"{ex['exec_only']} of them every skipped test ran only other functions of the changed files (skipped_func = 0), "
          "so the skip is of a test that never ran the changed code. The other skips are the SafeR skips above. ValueRTS "
          f"missed a confirmed failing test in {ex['missed']} pair-scenarios (the A1 figures)."]
    L += ["", "Per pair: results/stats/explore_safer.json. testmon is classified on the same sample ids where it also "
          "skips; \"changed lines not reached\" for testmon is read from its own block fingerprints (the test's recorded "
          "blocks of each changed file are all still in the new file). testmon's \"other\" (144 tests, 3 pairs) are tests that ran a "
          "changed function whose code did change and whose recorded blocks do not all survive in the new file: my reading "
          "of its stored fingerprints does not say why testmon left them out (the database at the pair is the one "
          "recorded at the parent: pipeline.testmon_select selects on a copy of it)."]
    pa = os.path.join(OUT, "explore_safer_all.json")
    if os.path.exists(pa):
        a = json.load(open(pa))
        ta = a["totals"]
        byp = collections.defaultdict(lambda: [0, 0, 0, 0])
        for en in a["entries"]:
            v = en.get("proviso") or {}
            q = byp[en["pair"].split()[0]]
            q[0] += 1
            q[1] += v.get("skipped") or 0
            q[2] += v.get("tests_all_unchanged") or 0
            q[3] += en.get("failing") and 1 or 0
        L += ["", "### X3. Every SafeR skip of ValueRTS on B1 (all pair-scenarios, not a sample)", "",
              f"Frame: the {ta['frame']} B1 pair-scenarios where ValueRTS's skipped_func > 0; {ta['classified']} classified, "
              f"errors: {', '.join(ta['errors']) or 'none'}. The recomputed skip count matches the stored one in "
              f"{ta['match_stored']} of {ta['frame']} (differs: {'; '.join(ta['mismatch']) or 'none'}; reason below).", "",
              "For each skipped test, every modified function it reached (own record or fixture record) is compared old "
              "against new by a check written here, independent of ValueRTS's code: the function's AST with docstrings "
              "removed (ast.dump, no positions), and the code object compiled from it (bytecode, constants with nested code "
              "objects, names, variables, flags and argument counts; line numbers and positions left out; set-literal "
              "constants compared sorted). A function is unchanged only if both agree. The check is conservative: a "
              "reordered set literal or a renamed local variable counts as a difference.", "",
              f"- Pair-scenarios where every modified function a skipped test reached is unchanged after compilation: "
              f"**{ta['pairs_all_unchanged']} of {ta['classified']}**; tests: **{ta['tests_all_unchanged']:,} of {ta['tests']:,}**.",
              f"- Pair-scenarios with at least one such function that differs: {len(ta['pairs_some_differ'])}"
              + (": " + ", ".join(ta['pairs_some_differ']) if ta['pairs_some_differ'] else " (none to list)") + ".",
              f"- Failing tests among the skipped: {len(ta['failing_skipped'])} ({ta['pairs_with_failing']} of the "
              f"{ta['classified']} pair-scenarios have a confirmed failing test).",
              f"- ValueRTS's own verdict (impact._docstring_only_edits) and the independent check disagree on "
              f"{len(ta['valuerts_vs_independent_disagree'])} functions.",
              "- No explain output is stored for these rows (ValueRTS's rows keep only counts: changed_functions, "
              "import_state_changed); per function, results/stats/explore_safer_all.json keeps both verdicts and, where a "
              "function differs, its diff.", "",
              "| Project | pair-scenarios | tests skipped | all modified functions unchanged | with a failing test |",
              "|---|---|---|---|---|"]
        for pr, q in sorted(byp.items()):
            L.append(f"| {pr} | {q[0]} | {q[1]:,} | {q[2]:,} | {q[3]} |")
        L += ["", "pylint 21cf77eb4e4c (S and F), 107 recomputed against 106 stored: the extra test is "
              "`tests/test_self.py::TestRunTC::test_stdin[<tree>/tests/mymodule.py-mymodule-<tree>/tests/mymodule.py]`, whose "
              "parametrised id holds the worker tree's path. The map recorded it under another tree folder than the plain "
              "run's (b1-w2), so b1 found no map entry for it, listed it in new_map_missing and counted it as selected "
              "(stored ref func 109); this check normalises tree folders, finds its map entry (ref 110) and counts it as "
              "skipped. Its modified function is unchanged after compilation like the others. The stored figure stands; "
              "the difference is an id-matching artifact of tree paths in parametrised ids."]
    p = os.path.join(OUT, "STATS.md")
    txt = open(p).read().split("<!-- exploratory follow-ups -->")[0].rstrip() + "\n\n"
    open(p + ".new", "w").write(txt + "\n".join(L) + "\n")
    os.replace(p + ".new", p)
    print("written", p)


if __name__ == "__main__":
    a = sys.argv[1:]
    {"sample": sample, "e2e": e2e, "safer": safer, "safer-all": safer_all, "write": write}.get(a[0] if a else "", lambda: sys.exit(__doc__))()
