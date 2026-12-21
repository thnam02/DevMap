"""trace10.py (user, 2026-12-19; PLAN.md sections 10, 10b, 10c, 10d; shared with section 9 Part A): the traced re-run
of v2.6.0 default's selection on every Track E row of the development benchmarks (B1 S and F, B1b R, B3 A; held-out
excluded), with the tag's src and the tag's harness (v26_rerun.py, test mode: nothing of Track E is written), and the
two simulations of section 10 computed in the same process from the traced values. No change under src, no test run,
no environment changed.

Per scenario (v26_rerun.redo replaced by `traced_redo`; the tree, the map, the universe and the scoring are Track E's):
  - v2.6.0 default's selection (impact.selection) with impact._selection's locals taken at its return (sys.settrace,
    that frame only); the raw selection is compared with Track E's stored one (<sc>.selections_rerun): a row that
    differs does not reproduce (10c point 1) and is left out of both simulations;
  - the selection rebuilt from those locals (every test's reasons), checked equal to the raw selection (`recon_equal`);
  - reasons per selected test (10b): func (its record holds a changed function), import (package-side reader, class
    change, test-side read), data (files read as data), always, shared (shared test code, module finders, docstring
    readers, test-support names), agent (edited/added tests, data whole files); full suite = the row's reason;
  - section 10's variants (10c points 2-5): package-side readers of each changed import-time key found by what the
    base source's compiled code loads instead of every identifier it mentions:
      main    aliases kept (v2.6.0's `assign:` walk, three steps) and callers kept (v2.6.0's `call:NAME`)
      strict  aliases kept, callers dropped
    A function (v2.6.0's key: file, first line incl. decorators; nested code counted in the enclosing function, as
    v2.6.0's index does) reads module key M:NAME when its code loads NAME as a global and its module is M or binds the
    same object under that name (a static `from M import NAME`, followed through re-exports, or object identity in the
    base package's import), or loads NAME as an attribute anywhere (also getattr(x, "NAME") with a constant name). A
    class key C.attr: attribute loads of attr (the test's recorded classes, as v2.6.0). An import binding keeps
    v2.6.0's own-module restriction. Fallback to v2.6.0's rule (readers_of, callers included, in both variants), each
    counted: a dunder key (F3), the module's base source does not compile, or the module's own source uses getattr
    with a non-constant name, globals(), vars() or __dict__ (10.1, read as: the changed key's module file). Computed
    docstrings, test-side reads, function selection, data files, always-selected tests, the 90% shortcut and the
    200-name cap stay as v2.6.0 decided them in the row.
    Each variant's selection is scored as Track E scored the row (b1.score, visible.annotate_sc, B3's session rule).
Kept per scenario in results/trace10/rows-<bench>.jsonl (one line): reproduction, counts, changed keys (section 9),
fallbacks, the variants' entries and dropped tests; the per-test reasons and the func-only tests (10b) in
$PROVISO_WORK/trace10/<bench>/<project>/<id>_<sc>.json.

  python trace10.py b1 PROJECT | b1b [REPO] | b3 [REPO]     (run as v26_rerun.py would be: 2G side / 6G main)
  python trace10.py units side|main                          the units the lane runs, one per line
  python trace10.py status                                   scenarios traced per bench, reproduced or not
"""
from __future__ import annotations

import ast
import collections
import dis
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TAG = os.path.expanduser("~/devmap-v26")
TAGR = os.path.join(TAG, "research", "v2")
# the tag's harness first (its b1.py, pipeline.py, v26_rerun.py), not this checkout's
sys.path = [TAGR, os.path.join(TAG, "src")] + [p for p in sys.path if os.path.abspath(p or ".") != HERE]
os.environ.setdefault("V26E_TEST_OUT", os.path.join(os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2")),
                                                   "trace10", "te-test-out"))
os.environ.setdefault("V26E_TEST_RELEASE", os.path.join(HERE, "results", "v26", "release.json"))
os.chdir(TAGR)
import v26_rerun as R  # noqa: E402
import v26_eval as V  # noqa: E402

W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
# TRACE10_OUT (the lane's smoke test): rows and side files under that folder instead
OUTR = os.path.join(os.environ["TRACE10_OUT"], "results") if os.environ.get("TRACE10_OUT") else os.path.join(HERE, "results", "trace10")
OUTW = os.path.join(os.environ["TRACE10_OUT"], "work") if os.environ.get("TRACE10_OUT") else os.path.join(W, "trace10")
IDS = [x for x in os.environ.get("TRACE10_IDS", "").split(",") if x] or None   # row-id prefixes (smoke test)
RES = R.RES
R.TREE = os.environ.get("TRACE10_TREE") or "tr10"   # (2026-12-20) a tree per process when rows run side by side
MAIN_SLICE = {("b1", "sympy"), ("b1", "sqlalchemy"), ("b1", "dask"), ("b1", "xarray"), ("b1b", "sympy__sympy"),
              ("b3", "sympy__sympy")}
CUR = {"bench": None, "proj": None}


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ------------------------------------------------------------------------------------------- compiled loads index
_LOADS: dict = {}


def loads_index(I, root, base, files):
    """{(file, first line): (global loads, attribute loads)} of every function and lambda of the base source;
    {file: why} for files that do not compile; {file: dynamic access found}."""
    key = (root, base)
    if key in _LOADS:
        return _LOADS[key]
    gl, at, bad, dyn = {}, {}, {}, {}
    for f in files:
        if not f.endswith(".py"):
            continue
        src = I._git(root, "show", f"{base}:{f}")
        try:
            tree = ast.parse(src)
            co = compile(src, f, "exec")
        except (SyntaxError, ValueError) as e:
            bad[f] = repr(e)[:120]
            continue
        d = []
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
                if n.func.id == "getattr" and len(n.args) >= 2 and not (
                        isinstance(n.args[1], ast.Constant) and isinstance(n.args[1].value, str)):
                    d.append("getattr")
                elif n.func.id in ("globals", "vars"):
                    d.append(n.func.id)
            elif isinstance(n, ast.Attribute) and n.attr == "__dict__":
                d.append("__dict__")
        if d:
            dyn[f] = sorted(set(d))
        consts = {}
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
                start = min([x.lineno for x in getattr(n, "decorator_list", [])] + [n.lineno])
                consts[(f, start)] = {c.args[1].value for c in ast.walk(n) if isinstance(c, ast.Call)
                                      and isinstance(c.func, ast.Name) and c.func.id == "getattr" and len(c.args) >= 2
                                      and isinstance(c.args[1], ast.Constant) and isinstance(c.args[1].value, str)}

        def own(c):
            g, a = set(), set()
            for ins in dis.get_instructions(c):
                if ins.opname in ("LOAD_GLOBAL", "LOAD_NAME"):
                    g.add(ins.argval)
                elif ins.opname in ("LOAD_ATTR", "LOAD_METHOD", "LOAD_SUPER_ATTR"):
                    a.add(ins.argval)
            for k in c.co_consts:
                if hasattr(k, "co_code"):
                    g2, a2 = own(k)
                    g |= g2
                    a |= a2
            return g, a

        def walk(c, is_func):
            for k in c.co_consts:
                if not hasattr(k, "co_code"):
                    continue
                fn = bool(k.co_flags & 0x01)   # CO_OPTIMIZED: functions, lambdas, generator expressions; not class bodies
                if fn:
                    g, a = own(k)
                    kk = (f, k.co_firstlineno)
                    gl.setdefault(kk, set()).update(g)
                    at.setdefault(kk, set()).update(a | consts.get(kk, set()))
                walk(k, fn)
        walk(co, False)
    _LOADS.clear()
    _LOADS[key] = (gl, at, bad, dyn)
    return _LOADS[key]


# ------------------------------------------------------------------------------------------- bindings of a name
def static_bindings(I, root, base, files, prefix):
    """{(module, NAME): {files binding NAME from that module under the same name}}, re-exports followed."""
    mod_of = {f: I._module_of(f, prefix) for f in files if f.endswith(".py")}
    direct = collections.defaultdict(set)   # (src module, name) -> {file}
    for f, m in mod_of.items():
        if not m:
            continue
        try:
            tree = ast.parse(I._git(root, "show", f"{base}:{f}"))
        except SyntaxError:
            continue
        pkg = m if f.endswith("__init__.py") else m.rsplit(".", 1)[0] if "." in m else ""
        for n in ast.walk(tree):
            if isinstance(n, ast.ImportFrom):
                if n.level:
                    parts = pkg.split(".") if pkg else []
                    parts = parts[:len(parts) - (n.level - 1)] if n.level > 1 else parts
                    src = ".".join(parts + ([n.module] if n.module else []))
                else:
                    src = n.module or ""
                for a in n.names:
                    if a.name != "*" and (a.asname or a.name) == a.name:
                        direct[(src, a.name)].add(f)
    file_of = {m: f for f, m in mod_of.items() if m}
    out = {}
    for (src, name), fs in direct.items():
        seen, todo = set(), set(fs)
        while todo:
            g = todo.pop()
            if g in seen:
                continue
            seen.add(g)
            todo |= direct.get((mod_of.get(g), name), set())
        out[(src, name)] = seen
    return out, mod_of, file_of


_IDENT = os.path.join(HERE, "trace10_ident.py")


def identity_bindings(I, root, base, files, prefix, python):
    """{module: {name: object id}} of the base package's modules after import (a git export of the base commit, the
    row's interpreter), None/bools/numbers left out as importstate leaves them out; None when the import fails."""
    cache = os.path.join(OUTW, "ident", re.sub(r"[^A-Za-z0-9_.-]+", "_", root.strip("/")) + f"_{base[:12]}.json")
    if os.path.exists(cache):
        return json.load(open(cache)).get("mods")
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    d = tempfile.mkdtemp(prefix="tr10-exp-")
    try:
        subprocess.run(f"git -C {root} archive {base} | tar -x -C {d}", shell=True, check=True, timeout=600)
        mods = sorted({I._module_of(f, prefix) for f in files if f.endswith(".py") and not I._is_test_path(f)} - {None, ""})
        r = subprocess.run([python, "-I", _IDENT, os.path.join(d, prefix.rstrip("/")) if prefix else d, *mods],
                           capture_output=True, text=True, timeout=900)
        res = json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else {"mods": None,
                                                                                    "error": r.stderr[-600:]}
    except Exception as e:  # noqa: BLE001
        res = {"mods": None, "error": repr(e)[:300]}
    finally:
        subprocess.run(["rm", "-rf", d])
    json.dump(res, open(cache, "w"))
    return res.get("mods")


# ------------------------------------------------------------------------------------------- the traced selection
def traced_selection(I, tree, cov, py):
    cap = {}
    target = I._selection.__code__

    def gtrace(frame, event, arg):
        if frame.f_code is target:
            frame.f_trace_lines = False

            def lt(fr, ev, a):
                if ev == "return":
                    cap.update(fr.f_locals)
                    cap["__ret__"] = a
                return lt
            return lt
        return None
    sys.settrace(gtrace)
    try:
        sel, why = I.selection(tree, cov, py)
    finally:
        sys.settrace(None)
    return sel, why, cap


def analyse(I, root, cov, L, python):
    """Reasons per test and the two variants' raw selections, from _selection's locals L (inside the v2.6.0 env)."""
    ret = L.get("__ret__")
    if not isinstance(ret, tuple) or ret[0] is None or "dep" not in L:
        return {"full": True}
    dep = L["dep"]
    funcs = L.get("funcs") or set()
    module_level = L.get("module_level") or set()
    class_names = L.get("class_names") or set()
    ra0, rc0 = L.get("readers_any") or set(), L.get("readers_cls") or {}
    taa, tac = L.get("test_attrs_any") or set(), L.get("test_attrs_cls") or {}
    shared, extra = set(L.get("shared") or set()), list(L.get("extra") or [])
    data_sel = set(L.get("data_sel") or set()) if L.get("data_notes") else set()
    data_whole = set(L.get("data_whole") or set())
    any_change = bool(funcs or module_level)
    tfn = L.get("test_file_names") if isinstance(L.get("test_file_names"), dict) else {}
    own_names = L.get("own_names") if isinstance(L.get("own_names"), dict) else {}
    pk = {"tops": L.get("pkg_tops")}

    def tnames(tfile):
        if tfile in tfn:
            return tfn[tfile]
        names_all = set(I._file_names(os.path.join(root, tfile)))
        if I._fix("F5"):
            if pk["tops"] is None:
                pf = I._layout_prefix(I.map_files(cov))
                pk["tops"] = {(I._module_of(f, pf) or "").split(".")[0] for f in I.map_files(cov)
                              if not I._is_test_path(f)} - {""}
            names_all -= I._foreign_names(root, tfile, pk["tops"])
        if not I._off("testimports"):
            for g in I._test_side_imports(root, tfile):
                if g not in own_names:
                    own_names[g] = I._helper_names(os.path.join(root, g))
                    if I._fix("F5"):
                        own_names[g] = own_names[g] - I._foreign_names(root, g, pk["tops"])
                names_all |= own_names[g]
        tfn[tfile] = names_all
        return names_all

    def testside(node, used):
        if not (taa or tac):
            return False
        here = tnames(node.split("::", 1)[0])
        named = set() if I._off("clsnames") else {c for c in tac if c.rsplit(":", 1)[-1].rsplit(".", 1)[-1] in here}
        return bool(here & taa or any(here & tac[c] for c in (used & tac.keys()) | named))

    base_r = {}
    for node in dep.tests:
        r = set()
        used = dep.classes(node)
        if any_change and dep.always(node):
            r.add("always")
        if class_names and class_names & used:
            r.add("import")
        if dep.reaches(node, funcs, "funcs"):
            r.add("func")
        if testside(node, used):
            r.add("import")
        base_r[node] = r

    def pkg_side(ra, rc, tag):
        hit = set()
        for node in dep.tests:
            if dep.reaches(node, ra, tag) or (rc and any(dep.reaches(node, rc[c], (tag + "cls", c))
                                                        for c in dep.classes(node) & rc.keys())):
                hit.add(node)
        return hit

    def assemble(pkg):
        sel = [n for n in dep.tests if base_r[n] or n in pkg]
        if data_whole:
            sel = [n for n in sel if n.split("::", 1)[0] not in data_whole]
        return sorted(set(sel) | shared) + extra

    pkg0 = pkg_side(ra0, rc0, "readers")
    recon = assemble(pkg0)
    reasons = {}
    for n in set(recon):
        r = set(base_r.get(n, set()))
        if n in pkg0:
            r.add("import")
        if n in data_sel:
            r.add("data")
        elif n in shared:
            r.add("shared")
        if n in extra:
            r.add("agent")
        reasons[n] = sorted(r)
    out = {"full": False, "recon_equal": recon == ret[0], "reasons": reasons,
           "only_func": sorted(n for n, r in reasons.items() if r == ["func"]),
           "keys": sorted(L.get("read_names") or [])}
    read_names = L.get("read_names") or set()
    if not read_names:
        out["variants"] = {"main": recon, "strict": recon}
        out["fallbacks"] = {}
        return out
    # ---- section 10's variants
    idx, by_name, def_name = L["idx"], L["by_name"], L["def_name"]
    readers_of = L["readers_of"]
    prefix, bindings = L["prefix"], L.get("bindings") or {}
    base = I.map_base(root, cov)[0]
    files = sorted(I.map_files(cov))
    gl, at, bad, dyn = loads_index(I, root, base, files)
    stat, mod_of, file_of = static_bindings(I, root, base, files, prefix)
    ident = identity_bindings(I, root, base, files, prefix, python) if read_names else None
    fb = collections.Counter()

    def binders(mf, name):
        m = mod_of.get(mf)
        b = {mf} | stat.get((m, name), set())
        if ident and m in ident and name in ident[m]:
            oid = ident[m][name]
            b |= {file_of[m2] for m2, d in ident.items() if d.get(name) == oid and m2 in file_of}
        return b

    def users(name, files_b, here):
        return {fl for fl in set(gl) | set(at) if here(fl) and
                ((fl[0] in files_b and name in gl.get(fl, ())) or name in at.get(fl, ()))}

    def R(attr, key, mf, only_file=None, cls=False, callers=True):
        if re.search(r":__\w+__$", key) or (attr.startswith("__") and attr.endswith("__")):
            fb["dunder (F3)"] += 1
            return readers_of(attr, only_file=only_file) if only_file else readers_of(attr)
        if mf is None:
            fb["no module file"] += 1
            return readers_of(attr, only_file=only_file) if only_file else readers_of(attr)
        if mf in bad:
            fb["does not compile"] += 1
            return readers_of(attr, only_file=only_file) if only_file else readers_of(attr)
        if mf in dyn:
            fb["dynamic access (" + ",".join(dyn[mf]) + ")"] += 1
            return readers_of(attr, only_file=only_file) if only_file else readers_of(attr)
        here = (lambda fl: fl[0] == only_file) if only_file is not None else (lambda fl: True)
        if cls:
            direct = {fl for fl in at if attr in at[fl] and here(fl)}
        elif only_file is not None:
            direct = {fl for fl in set(gl) | set(at) if fl[0] == only_file and
                      (attr in gl.get(fl, ()) or attr in at.get(fl, ()))}
        else:
            direct = users(attr, binders(mf, attr), here)
        seen_alias, frontier = set(), {attr}
        for _ in range(3):   # v2.6.0's alias walk, unchanged; the aliases' users by compiled loads
            new = {}
            for name in frontier:
                for fl in by_name.get(name, ()):
                    if here(fl):
                        for n in idx.get(fl, ()):
                            if n.startswith("assign:") and n[7:] not in seen_alias and n[7:] != attr:
                                new.setdefault(n[7:], set()).add(fl[0])
            if not new:
                break
            seen_alias |= set(new)
            for t, tf in new.items():
                b = set().union(*(binders(x, t) for x in tf))
                direct |= users(t, b, here)
            frontier = set(new)
        if not callers:
            return direct
        calls = {"call:" + def_name[fl] for fl in direct if fl in def_name
                 and (I._off("callers") or not (def_name[fl].startswith("__") and def_name[fl].endswith("__")))}
        return direct | {fl for c in calls for fl in by_name.get(c, set())}

    res = {}
    for var, callers in (("main", True), ("strict", False)):
        ra, rc = set(), {}
        for key in read_names:
            if key.endswith(".__doc__") and not I._off("dyndoc"):
                for n in ("__doc__", "getdoc", "doctest"):
                    ra |= set(by_name.get(n, set()))
                continue
            cls = I._key_class(key, prefix)
            attr = key.rsplit(":", 1)[1].rsplit(".", 1)[-1]
            if cls is None:
                kf = I._key_module_file(key, prefix, set(bindings))
                if kf is not None and attr in bindings[kf] and not I._off("bindings"):
                    ra |= R(attr, key, kf, only_file=kf, callers=callers)
                    continue
                mf = I._key_module_file(key, prefix, set(files))
                ra |= R(attr, key, mf, callers=callers)
            else:
                fl = R(attr, key, cls.split(":", 1)[0], cls=True, callers=callers)
                for c in {cls, cls.replace("/__init__.py:", ".py:")}:
                    rc.setdefault(c, set()).update(fl)
        res[var] = assemble(pkg_side(ra, rc, "tr10" + var))
    out["variants"] = res
    out["fallbacks"] = dict(fb)
    out["identity"] = ident is not None
    out["not_compiled"] = sorted(bad)[:20]
    return out


def score_like(ctx, raw, U, missing, ref, extra):
    """Track E's scoring of a raw selection (redo())."""
    import b1
    import pipeline as PL
    import visible
    S = set(U) if raw is None else set(PL.within(raw, U)) | set(missing)
    e = b1.score({"proviso": S}, {"proviso": dict(extra)}, set(U), ctx.plain, ctx.truth, ref, ctx.edited)["proviso"]
    vs = {"tools": {"proviso": e}}
    visible.annotate_sc(vs, lambda t_, raw=raw: {"proviso": raw})
    if ctx.session:
        e["missed_visible"] = [] if e.get("selected") else list(e.get("missed") or [])
    return {k: e.get(k) for k in ("selected", "time_share", "missed", "missed_visible", "complete", "time_s",
                                   "visible_rule") if k in e}


def traced_redo(tree, cov, ctx, caches, rel):
    import b1
    import pipeline as PL
    from dc_engine import impact as I
    t0 = time.time()
    U, missing = b1.universe_at(cov, ctx.base, PL.failing(ctx.base), ctx.udef)
    cov, renamed = R.retree(cov, U, ctx.redo)
    if renamed:
        missing = sorted(set(U) - set(I.tests_of(cov)))
    caches.use("check")
    with R.env_of(rel["env"]["check"]):
        ref, _ = b1.affected(tree, cov, U)
    caches.use("v2.6.0")
    with R.env_of(rel["env"]["v2.6.0"]):
        sel, why, L = traced_selection(I, tree, cov, PL.PY)
        try:
            an = analyse(I, tree, cov, L, PL.PY)
        except Exception as e:  # noqa: BLE001
            an = {"error": repr(e)[:400]}
        del L
    caches.done()
    raw = None if sel is None else sorted(sel)
    extra = {"full": sel is None, "reason": why.get("reason")}
    rec = {"raw": raw, "why_reason": why.get("reason"), "changed_functions": len(why.get("changed_functions", [])),
           "import_state_changed": len(why.get("import_state_changed", [])), "universe": len(U),
           "failing": sorted(ctx.truth),
           "default": score_like(ctx, raw, U, missing, ref, extra), "secs": None}
    if not an.get("full") and "variants" in an:
        rec["variants"] = {}
        for v, vs in an["variants"].items():
            d = sorted(set(raw or []) - set(vs))
            rec["variants"][v] = {"dropped_raw": d, "added_raw": sorted(set(vs) - set(raw or [])),
                                  "entry": score_like(ctx, vs, U, missing, ref, extra) if d or set(vs) - set(raw or [])
                                  else rec["default"]}
    rec["an"] = {k: v for k, v in an.items() if k != "variants"}
    rec["secs"] = round(time.time() - t0, 1)
    STASH.append({"ctx": ctx, "U": U, "missing": missing, "ref": ref, "extra": extra, "raw": raw,
                  "func_tests": sorted(n for n, r in (an.get("reasons") or {}).items() if "func" in r)})
    return {"v2.6.0": rec}, {"equal": True}


STASH: list = []   # per scenario, in order: what the line-level estimate is scored against
_TE: dict = {}


def te_row(bench, proj, rid):
    key = (bench, proj)
    if key not in _TE:
        p = {"b1": os.path.join(RES, "b1", proj or "-", "rerun-v2.6.0", "rows.jsonl"),
             "b1b": os.path.join(RES, "b1b", "rerun-v2.6.0", "rows.jsonl"),
             "b3": os.path.join(RES, "b3", "rerun-v2.6.0", "rows.jsonl")}[bench]
        d = {}
        for l in open(p):
            r = json.loads(l)
            d[r["id"]] = {sc: (r.get(sc) or {}).get("selections_rerun") for sc in ("S", "F", "R", "A")
                          if isinstance(r.get(sc), dict)}
        _TE.clear()
        _TE[key] = d
    return _TE[key].get(rid)


def stored_v26(bench, proj, rid, sc):
    import pipeline as PL
    rel = (te_row(bench, proj, rid) or {}).get(sc)
    rel = rel.get("file") if isinstance(rel, dict) else rel
    if not rel:
        return "missing"
    p = rel if os.path.isabs(rel) else os.path.join(PL.BASE_WORK, rel)
    if not os.path.exists(p):
        return "missing"
    v = json.load(open(p)).get("v2.6.0", "missing")
    return v if v == "missing" or v is None else sorted(v)


def line_level(row, sc, rec, an, st):
    """10b: a test selected only because its record holds a changed function is kept only if testmon's stored
    selection for the row (testmon's list and the tests it always adds, as stored beside the row) holds it."""
    import pipeline as PL
    sf = ((row.get(sc) or {}).get("selections") or {}).get("file")
    tm = V.jl(os.path.join(PL.BASE_WORK, sf)) if sf else None
    tme = (((row.get(sc) or {}).get("tools") or {}).get("testmon"))
    why = None
    if not isinstance(tme, dict):
        why = "no testmon entry"
    elif any(k in tme for k in ("error", "not_valid", "not_run", "skipped")):
        why = "testmon entry not valid: " + ",".join(k for k in ("error", "not_valid", "not_run", "skipped") if k in tme)
    elif tm is None or "testmon" not in tm:
        why = "no stored testmon selection"
    plain = st["ctx"].plain
    ft = [t for t in st["func_tests"]]
    cost = {"tests": len(ft), "secs": round(sum(plain.get(t, 0) for t in ft), 2),
            "missing_durations": sum(1 for t in ft if t not in plain)}
    if st["raw"] is None or not an.get("only_func"):
        return {"changed": False, "testmon_valid": why is None, "why": why, "rerun_cost": cost}
    if why is not None:
        return {"changed": False, "testmon_valid": False, "why": why, "rerun_cost": cost}
    if tm["testmon"] is None:   # testmon ran the full suite: it holds every test
        return {"changed": False, "testmon_valid": True, "why": "testmon full suite", "rerun_cost": cost}
    have = set(tm["testmon"]) | set(tm.get("testmon_always_added") or [])
    drop = sorted(t for t in an["only_func"] if t not in have)
    if not drop:
        return {"changed": False, "testmon_valid": True, "rerun_cost": cost}
    lraw = sorted(set(st["raw"]) - set(drop))
    e = score_like(st["ctx"], lraw, st["U"], st["missing"], st["ref"], st["extra"])
    fail = set(st["ctx"].truth)
    return {"changed": True, "testmon_valid": True, "dropped_raw": drop, "entry": e, "rerun_cost": cost,
            "dropped_failing": sorted(t for t in drop if t in fail),
            "testmon_missed_them": sorted(t for t in drop if t in fail and t in set(tme.get("missed") or []))}


def traced_new_rows(row, scens, res, checks, rel, src, meta, bench, proj, b3_universe=None):
    os.makedirs(OUTR, exist_ok=True)
    pj = proj or row.get("repo") or "-"
    done_sc = [sc for sc in scens if (res.get(sc) or {}).get("v2.6.0") is not None]
    # the last entries are this row's (a row that failed part-way left its own before them)
    stash = dict(zip(done_sc, STASH[len(STASH) - len(done_sc):])) if len(STASH) >= len(done_sc) else {}
    for sc in scens:
        rec = (res.get(sc) or {}).get("v2.6.0")
        if rec is None:
            continue
        st = stored_v26(bench, proj, row["id"], sc)
        an = rec.pop("an")
        side = os.path.join(OUTW, bench, pj, re.sub(r"[^A-Za-z0-9_.-]+", "_", row["id"]) + f"_{sc}.json")
        os.makedirs(os.path.dirname(side), exist_ok=True)
        json.dump({"reasons": an.get("reasons"), "only_func": an.get("only_func")}, open(side, "w"))
        out = {"at": now(), **({"machine": "cloud"} if os.environ.get("PROVISO_MACHINE") == "cloud" else {}),
               "bench": bench, "project": pj, "id": row["id"], "sc": sc,
               "reproduced": None if st == "missing" else st == rec["raw"],
               "stored_missing": st == "missing", "recon_equal": an.get("recon_equal"), "full": an.get("full"),
               "error": an.get("error"), "keys": an.get("keys", [])[:400], "n_keys": len(an.get("keys") or []),
               "fallbacks": an.get("fallbacks"), "identity": an.get("identity"), "not_compiled": an.get("not_compiled"),
               "reason_counts": dict(collections.Counter("+".join(r) for r in (an.get("reasons") or {}).values())),
               "only_func": len(an.get("only_func") or []), "side": os.path.relpath(side, W),
               **{k: rec[k] for k in ("why_reason", "changed_functions", "import_state_changed", "universe", "failing",
                                      "default", "secs")},
               "variants": rec.get("variants"),
               "line": line_level(row, sc, rec, an, stash[sc]) if sc in stash and not an.get("error") else None}
        with open(os.path.join(OUTR, f"rows-{bench}.jsonl"), "a") as fh:
            fh.write(json.dumps(out) + "\n")
        R._log("trace10", bench, pj, row["id"][:10], sc, "reproduced" if out["reproduced"] else
               f"NOT REPRODUCED ({'stored missing' if out['stored_missing'] else 'differs'})", f"{rec['secs']} s")
    STASH.clear()
    return collections.defaultdict(lambda: None)


def traced_done(bench, proj):
    p = os.path.join(OUTR, f"rows-{bench}.jsonl")
    if not os.path.exists(p):
        return set()
    return {json.loads(l)["id"] for l in open(p) if l.strip() and (proj is None or json.loads(l)["project"] in (proj,))}


def install():
    R.redo = traced_redo
    R.new_rows = traced_new_rows
    R.append_row = lambda *a, **k: None
    R.done_ids = lambda bench, proj: traced_done(bench, proj) if bench == "b1" else traced_done(bench, None)
    R._summary = lambda *a, **k: ""


def units(where):
    out = []
    for p in sorted(os.listdir(os.path.join(RES, "b1"))):
        if os.path.exists(os.path.join(RES, "b1", p, "rerun-v2.6.0", "rows.jsonl")):
            if (("b1", p) in MAIN_SLICE) == (where == "main"):
                out.append(f"b1 {p}")
    for b, rows in (("b1b", R.b1b_rows), ("b3", R.b3_rows)):
        for repo in sorted({r["repo"] for _, r in rows().values()}):
            if ((b, repo) in MAIN_SLICE) == (where == "main"):
                out.append(f"{b} {repo}")
    print("\n".join(out))


def status():
    for b in ("b1", "b1b", "b3"):
        p = os.path.join(OUTR, f"rows-{b}.jsonl")
        rs = [json.loads(l) for l in open(p)] if os.path.exists(p) else []
        c = collections.Counter("reproduced" if r["reproduced"] else "stored missing" if r["stored_missing"]
                                else "differs" for r in rs)
        print(b, len(rs), dict(c))


def main():
    a = sys.argv[1:]
    if a[:1] == ["units"]:
        return units(a[1])
    if a[:1] == ["status"]:
        return status()
    # (2026-12-20) by its path: this file's own folder is left off sys.path on purpose (line 55: the tag's modules)
    import importlib.util
    _f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cloud_moved.py")
    CM = None
    if os.path.exists(_f):
        _sp = importlib.util.spec_from_file_location("cloud_moved", _f)
        CM = importlib.util.module_from_spec(_sp)
        _sp.loader.exec_module(CM)
    # (night watch 2026-12-21) a check run (TRACE10_CHECK=1 with TRACE10_OUT, a folder apart from the rows: e.g. the
    # PC re-trace of a cloud row that did not reproduce) is not a unit of the moved project and runs here
    if CM and len(a) > 1 and CM.moved(a[1]) and not (os.environ.get("TRACE10_CHECK") and os.environ.get("TRACE10_OUT")):
        print(f"trace10 {a[0]} {a[1]}: moved to the cloud machine (overnight/cloud_moved); not run here", flush=True)
        return
    install()
    if a[0] == "b1":
        R.rerun_b1(a[1], ids=IDS)
    elif a[0] == "b1b":
        R.rerun_b1b(a[1] if len(a) > 1 else None, ids=IDS)
    elif a[0] == "b3":
        R.rerun_b3(a[1] if len(a) > 1 else None, ids=IDS)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
