"""fix_estimate.py (user, 2026-12-16): the numbers behind results/FIX_ESTIMATE.md, to decide whether a fix round is worth
it. Read-only: stored rows, maps, selections, testmon databases and git objects. No test or tool run, nothing stored
changed, the tool not touched (frozen at v2.5.1). Run as a side job (side slice, CPU 5, idle scheduling, MemoryMax 2G),
pausing at the memory guard (sidegate) between items.

  fix_estimate.py sympy            Part 1: B3 sympy, ValueRTS's / traditional's / testmon's incomplete cases
                                   -> results/fix_estimate/sympy_diag.json
  fix_estimate.py whatif BENCH     Part 3: what three selection-only rules would have done, simulated on the stored
                                   maps and selections; BENCH = b1 | heldout | b1b | b3
                                   -> results/fix_estimate/whatif_<bench>.json
  fix_estimate.py cost             Part 4: stored selection times per benchmark -> results/fix_estimate/cost.json
  fix_estimate.py whatif26 BENCH   (v2.6 round, Track A, user 2026-12-16) the narrow rules F2 and F4 as written in
                                   results/V26_ROUND.md, beside R2 and R4; BENCH = b1 | b1b | b3 (held-out is not used)
                                   -> results/fix_estimate/whatif26_<bench>.json
  fix_estimate.py summary26        -> results/fix_estimate/summary26.json

Simulated rules (each adds tests to ValueRTS's stored selection; none removes any, so no case can become incomplete):
  R2  a changed package file whose change is not only inside function bodies (signature, function or method added or
      removed, class attribute, module fails on later import, other: testmon_why.kinds_of_change) adds every test
      whose recording ran code of that file (its own record or its fixtures'). Upper bound of the proposed rule: the
      condition "cannot be tied to a compared value" is not applied (it needs the tool), so this adds at least as many
      tests as the rule would.
  R4  (sympy only) a test file in which any test's recording ran a changed function adds all its tests (sympy's cache
      is cleared once per test file: a later test of the file can reuse a result and not run the function).
  R6  (sphinx only) a selected test adds every test that builds in the same shared directory (shared_result key,
      else test root: b3_missdiag.group_of).
Changed functions: base functions (decorator line to end, as the map records them) that overlap a changed line of the
base file (difflib). Universe and test times: the scenario's plain run, as the rows (b1.universe_at); each row's
recomputed universe and selection size are checked against the stored ones.
"""
from __future__ import annotations

import ast
import collections
import difflib
import glob
import json
import os
import random
import re
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
W = os.environ["PROVISO_WORK"]
RES = os.path.join(HERE, "results")
OUT = os.path.join(RES, "fix_estimate")
MAX_MAP = 400 * 1024 * 1024   # a larger map (sqlalchemy, ~0.8 GB) needs ~5 GB to load: over the 2 GB side limit
SEED = 20261216


def gate(what):
    try:
        import sidegate
        sidegate.gate(f"fix_estimate {what}")
    except ImportError:
        pass


def jload(p, d=None):
    try:
        with open(p) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return d


def jdump(obj, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p + ".tmp", "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
    os.replace(p + ".tmp", p)


def rows_of(paths):
    out = []
    for p in sorted(paths):
        for l in open(p):
            r = json.loads(l)
            if "superseded" not in r:
                out.append(r)
    return out


# ----------------------------------------------------------------------------------------------- git and source

_GIT = {}


def git_text(trees, rev, path):
    k = (tuple(trees), rev, path)
    if k not in _GIT:
        _GIT[k] = None
        for t in trees:
            p = subprocess.run(["git", "-C", t, "show", f"{rev}:{path}"], capture_output=True)
            if p.returncode == 0:
                _GIT[k] = p.stdout.decode("utf-8", errors="surrogateescape")
                break
    return _GIT[k]


def git_changed(trees, a, b):
    for t in trees:
        p = subprocess.run(["git", "-C", t, "diff", "--name-only", a, b], capture_output=True, text=True)
        if p.returncode == 0:
            return [l for l in p.stdout.splitlines() if l]
    return None


def apply_patch(before, patch):
    """{path: text after} for the patch applied to the given base texts (git apply in a scratch directory)."""
    tmp = tempfile.mkdtemp(prefix="fixest-")
    try:
        subprocess.run(["git", "init", "-q", tmp], check=True)
        for f, txt in before.items():
            if txt is not None:
                os.makedirs(os.path.dirname(os.path.join(tmp, f)) or tmp, exist_ok=True)
                with open(os.path.join(tmp, f), "w", errors="surrogateescape") as fh:
                    fh.write(txt)
        # as b3.apply_forward: a patch without a final newline gets one (git apply reads it as corrupt otherwise)
        if not patch.endswith("\n"):
            patch += "\n"
        ap = subprocess.run(["git", "-C", tmp, "apply", "--include=*.py", "--include=**/*.py", "-"],
                            input=patch.encode(), capture_output=True)
        if ap.returncode:
            raise RuntimeError("git apply: " + ap.stderr.decode()[-300:])
        out = {}
        for f in before:
            p = os.path.join(tmp, f)
            out[f] = open(p, errors="surrogateescape").read() if os.path.exists(p) else None
        return out
    finally:
        subprocess.run(["rm", "-rf", tmp])


def patch_py_files(patch):
    return sorted(set(re.findall(r"^\+\+\+ b/(\S+\.py)$", patch, re.M)) | set(re.findall(r"^--- a/(\S+\.py)$", patch, re.M)))


def func_spans(text):
    """[(first line incl. decorators, end line, qualified name)] of every function in the source."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []
    spans = []

    def walk(node, prefix):
        for n in ast.iter_child_nodes(node):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = prefix + n.name
                if not isinstance(n, ast.ClassDef):
                    spans.append((min([n.lineno] + [d.lineno for d in n.decorator_list]), n.end_lineno, q))
                walk(n, q + ".")
    walk(tree, "")
    return spans


def changed_funcs(path, before, after):
    """{(path, first line): qualified name} of base functions with a changed line (innermost function only)."""
    if before is None or after is None:
        return {}
    a, b = before.splitlines(), after.splitlines()
    lines = set()
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        lines |= set(range(i1 + 1, i2 + 1)) if i2 > i1 else {max(1, i1), i1 + 1}
    spans = func_spans(before)
    out = {}
    for ln in lines:
        hit = [s for s in spans if s[0] <= ln <= s[1]]
        if hit:
            s = min(hit, key=lambda s: s[1] - s[0])
            out[(path, s[0])] = s[2]
    return out


def kinds(before, after):
    import testmon_why as TW
    try:
        return TW.kinds_of_change(before, after)
    except SyntaxError:
        return {"other"}, ["unparsable"]


# ----------------------------------------------------------------------------------------------- maps

class Map:
    """The parts of a stored map the rules need: per test, the files and functions its recording ran (its own record
    and its fixtures'), in recording order."""

    def __init__(self, path):
        # (2026-12-16) the loaded map is queried as it is: a second per-test copy of its records passed 2 GB on sympy
        self.cov = json.load(open(path))
        self.fx = self.cov.get("__fixtures__") or {}
        self.order = [t for t in self.cov if not t.startswith("__")]
        self.pos = {t: i for i, t in enumerate(self.order)}

    def own_of(self, t):
        e = self.cov.get(t)
        return None if e is None or t.startswith("__") else {tuple(x) for x in (e.get("funcs") or [])}

    def all_of(self, t):
        e = self.cov.get(t)
        if e is None or t.startswith("__"):
            return None
        out = {tuple(x) for x in (e.get("funcs") or [])}
        for k in e.get("fx") or []:
            out |= {tuple(x) for x in ((self.fx.get(k) or {}).get("funcs") or [])}
        return out

    def ran_file(self, files):
        fxhit = {k for k, v in self.fx.items() if any(x[0] in files for x in (v.get("funcs") or []))}
        return {t for t in self.order if any(x[0] in files for x in (self.cov[t].get("funcs") or []))
                or fxhit.intersection(self.cov[t].get("fx") or [])}

    def holders(self, keys, own_only=False):
        fxhit = set() if own_only else {k for k, v in self.fx.items()
                                        if any(tuple(x) in keys for x in (v.get("funcs") or []))}
        return {t for t in self.order if any(tuple(x) in keys for x in (self.cov[t].get("funcs") or []))
                or fxhit.intersection(self.cov[t].get("fx") or [])}

    def ran_class(self, path, spans, names):
        """(v2.6 Track A) tests whose record (own or a fixture's) ran code of a class: a recorded function of `path`
        whose first line lies in one of the classes' base spans, or the class itself in the record's `classes`."""
        def hit(e):
            if any(x[0] == path and any(a <= x[1] <= b for a, b in spans) for x in (e.get("funcs") or [])):
                return True
            return any(k in names for k in (e.get("classes") or []))
        fxhit = {k for k, v in self.fx.items() if hit(v)}
        return {t for t in self.order if hit(self.cov[t]) or fxhit.intersection(self.cov[t].get("fx") or [])}


# ----------------------------------------------------------------------------------------------- v2.6 round, Track A

V26 = False   # set by `whatif26`: whatif_row adds the narrow rules F2, F4 and F2F4 (results/V26_ROUND.md)


def _spans(text):
    """{qualified name: (first line incl. decorators, end line)} of every function and class of the base source."""
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return {}
    out = {}

    def walk(node, prefix):
        for n in ast.iter_child_nodes(node):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                q = prefix + n.name
                out[q] = (min([n.lineno] + [d.lineno for d in n.decorator_list]), n.end_lineno)
                walk(n, q + ".")
    walk(tree, "")
    return out


def f4_targets(path, before, after, mp, narrow=False):
    """F4 as written (user 2026-12-16), one changed package file: (tests added, what targeted them).
    A changed signature counts as a change to that function (the tests whose record ran it). A method added or removed,
    or a class attribute changed (also: a class's bases or decorators changed, a nested class added, a class removed),
    selects the tests whose record ran code of that class. Only when no narrower target exists (module-level statements
    changed, a top-level function or class added) the tests that ran code of the file. A top-level function removed is a
    change to that function. A change inside a function (its body, or a def or class nested in it) is today's
    function-body rule: nothing added. A file that does not parse is left to today's behaviour (full suite)."""
    import testmon_why as TW
    if before is None:
        return set(), ["new file: no test ran it"]
    if after is None:
        return mp.ran_file({path}), ["file removed: tests that ran the file"]
    try:
        fb, cb, sb, _, _ = TW.outline(before)
        fa, ca, sa, _, _ = TW.outline(after)
    except SyntaxError:
        return set(), ["does not parse: today's behaviour"]
    sp = _spans(before)
    funcs, classes, file_level, why = set(), set(), False, []

    def parent(q):
        return q.rsplit(".", 1)[0] if "." in q else None

    for q in sorted(set(fb) | set(fa)):
        par = parent(q)
        if par and (par in fb or par in fa):
            continue   # nested in a function: that function's body
        if q in fb and q in fa:
            if fb[q][0] != fa[q][0]:
                funcs.add(q)
                why.append("signature " + q)
        elif par and par in cb:
            classes.add(par)
            why.append(("method removed " if q in fb else "method added ") + q)
        elif q in fb:
            funcs.add(q)
            why.append("function removed " + q)
        elif par is None:
            file_level = True
            why.append("function added " + q)
    for c in sorted(set(cb) | set(ca)):
        par = parent(c)
        if par and (par in fb or par in fa):
            continue
        if c in cb and c in ca:
            if cb[c] != ca[c]:
                classes.add(c)
                why.append("class attributes, bases or decorators " + c)
        elif c in cb:
            classes.add(c)
            why.append("class removed " + c)
        elif par and par in cb:
            classes.add(par)
            why.append("nested class added " + c)
        else:
            file_level = True
            why.append("class added " + c)
    if sorted(sb) != sorted(sa):
        # F4n (Track A adjustment, 2026-12-16): a changed module-level statement has a narrower target, the readers of
        # the values it changes (the import-time comparison, already in the stored selection): no file target
        file_level = file_level or not narrow
        why.append("module-level statements" + (" (F4n: readers only)" if narrow else ""))
    out = set()
    if funcs:
        out |= mp.holders({(path, sp[q][0]) for q in funcs if q in sp})
    if classes:
        out |= mp.ran_class(path, [sp[c] for c in classes if c in sp], {f"{path}:{c}" for c in classes})
    if file_level:
        out |= mp.ran_file({path})
    return out, why


def f2_add(mp, keys):
    """F2 as written (user 2026-12-16): in each test file, the tests that come later in recording order than the first
    test whose record (own or a fixture's) holds a changed function. The map keeps one interpreter's run order per file
    (record.py runs each test file in its own interpreter)."""
    if not keys:
        return set()
    first = {}
    for t in mp.holders(set(keys)):
        f = t.split("::", 1)[0]
        first[f] = min(first.get(f, 10 ** 9), mp.pos[t])
    return {t for t in mp.order if t.split("::", 1)[0] in first and mp.pos[t] > first[t.split("::", 1)[0]]}


def f2n_add(mp, keys):
    """F2n (Track A adjustment, 2026-12-16): F2's later tests of the file, only those whose record (own or a fixture's)
    holds code of a module that holds a changed function: a test that took a cached result still ran the cached entry
    point of that module, so a later test that ran none of its code cannot have reused the changed function's result."""
    later = f2_add(mp, keys)
    files = {k[0] for k in keys}
    return {t for t in later if any(x[0] in files for x in (mp.all_of(t) or ()))}


def universe(cov_tests, base, how):
    import pipeline as PL
    fail = PL.failing(base)
    if how == "map":
        return set(PL.universe_of({t: {} for t in cov_tests}, fail))
    ok = PL.ok_filter(fail)
    return {n for n in base if ok(n)}


def within(sel, U):
    import pipeline as PL
    return set(U) if sel is None else PL.within(sel, U)


def caught(m, S, S_base, S_files):
    """The visible rule (visible.py, visible/2026-12-03) for a ValueRTS-family selection: a test id is caught only when
    selected itself; a file-level id (a test file that fails to import or collect) when any test of the file is
    selected. (2026-12-16: a selected parameter variant no longer counts for another; S_base is unused.)"""
    if m in S:
        return True
    return "::" not in m and m in S_files


def share(S, U, T, totT):
    return len(S) / max(1, len(U)), sum(T.get(n, 0) for n in S) / max(1e-9, totT)


# ----------------------------------------------------------------------------------------------- what-if per row

def whatif_row(bench, project, rid, scen, row, mp, U, T, raw_sel, before_after, repo_kind, marks=None):
    """One scenario row: incomplete before / after each rule, shares before / after."""
    tools = row[scen]["tools"]
    P = tools.get("proviso") or {}
    missed = list(P.get("missed_visible") or [])
    S0 = within(raw_sel, U)
    totT = sum(T.get(n, 0) for n in U)
    # R2: files changed outside function bodies
    f2, kind_of = set(), {}
    keys = {}
    for f, (b, a) in before_after.items():
        k, _ = kinds(b, a)
        kind_of[f] = sorted(k)
        if k - {"function body"} and b is not None:
            f2.add(f)
        keys.update(changed_funcs(f, b, a))
    add = {"R2": (mp.ran_file(f2) & U) if f2 else set()}
    # R4: sympy, the whole test file of any test that ran a changed function
    if repo_kind == "sympy" and keys:
        hold = mp.holders(set(keys))
        files = {t.split("::", 1)[0] for t in hold}
        add["R4"] = {n for n in U if n.split("::", 1)[0] in files}
    # R6: sphinx, every test in the shared build directory of a selected test
    if repo_kind == "sphinx" and marks is not None:
        import b3_missdiag as MD
        groups = {MD.group_of(marks, t) for t in S0} - {None}
        add["R6"] = {n for n in U if MD.group_of(marks, n) in groups} if groups else set()
    add["all"] = set().union(*add.values()) if add else set()
    f4_why = {}
    if V26:   # (v2.6 Track A) the narrow rules as written, every project
        add["F2"] = f2_add(mp, keys) & U
        f4 = set()
        for f, (b, a) in before_after.items():
            got, f4_why[f] = f4_targets(f, b, a, mp)
            f4 |= got
        add["F4"] = f4 & U
        add["F2F4"] = add["F2"] | add["F4"]
        # the adjusted variants (F2n, F4n) beside the rules as written
        add["F2n"] = f2n_add(mp, keys) & U
        f4n = set()
        for f, (b, a) in before_after.items():
            f4n |= f4_targets(f, b, a, mp, narrow=True)[0]
        add["F4n"] = f4n & U
        add["F2nF4n"] = add["F2n"] | add["F4n"]
    out = {"bench": bench, "project": project, "id": rid, "scenario": scen,
           "stored": {"selected": P.get("selected"), "time_share": P.get("time_share"), "universe": row.get("universe"),
                      "missed_visible": len(missed), "full": P.get("full")},
           "recomputed": {"universe": len(U), "selected": len(S0)},
           "changed_py": {f: kind_of[f] for f in sorted(kind_of)}, "r2_files": sorted(f2),
           "changed_functions": len(keys)}
    if V26:
        out["f4_targets"] = {f: w[:20] for f, w in f4_why.items() if w}
    s0 = share(S0, U, T, totT)
    out["before"] = {"tests": round(s0[0], 4), "time": round(s0[1], 4), "incomplete": bool(missed)}
    for name, a in add.items():
        S = S0 | a
        Sb = {s.split("[", 1)[0] for s in S}
        Sf = {s.split("::", 1)[0] for s in S}
        left = [m for m in missed if not caught(m, S, Sb, Sf)]
        sh = share(S, U, T, totT)
        out[name] = {"added": len(S) - len(S0), "tests": round(sh[0], 4), "time": round(sh[1], 4),
                     "incomplete": bool(left), "missed_left": len(left)}
    return out


def _b1like(bench, project, rows, base_dir, trees):
    import b1
    import pipeline as PL
    res = []
    for r in rows:
        if r.get("status") != "ok":
            continue
        for scen in ("S", "F"):
            s = r.get(scen)
            if not isinstance(s, dict) or "tools" not in s or "proviso" not in s["tools"]:
                continue
            sf = os.path.join(W, (s.get("selections") or {}).get("file") or "-")
            d = os.path.dirname(sf)
            cp = os.path.join(d, "covmap.json")
            if not os.path.exists(cp):
                cp = os.path.join(base_dir, r["id"][:12], "covmap.json")
            item = {"bench": bench, "project": project, "id": r["id"], "scenario": scen}
            if not os.path.exists(cp) or not os.path.exists(sf):
                res.append({**item, "not_simulated": "stored map or selection file missing"})
                continue
            if os.path.getsize(cp) > MAX_MAP:
                res.append({**item, "not_simulated": f"map {os.path.getsize(cp) >> 20} MB: over the 2 GB side limit to load"})
                continue
            gate(f"{project} {r['id'][:10]} {scen}")
            base = jload(os.path.join(base_dir, r["id"][:12], "base_outcomes.json"), {})
            p, c = r["parent"], r["id"]
            ch = git_changed(trees, p, c) or []
            src = [f for f in ch if f.endswith(".py") and not b1.I._is_test_path(f)]
            ba = {f: (git_text(trees, p, f), git_text(trees, c, f)) for f in src}
            mp = Map(cp)
            U = universe(mp.order, base, r.get("universe_def") or "plain")
            T = {n: v[1] for n, v in base.items()}
            raw = jload(sf, {}).get("proviso")
            marks = None
            if project == "sphinx":
                import b3_missdiag as MD
                marks = {}
                for f in sorted({t.split("::", 1)[0] for t in U}):
                    txt = git_text(trees, p, f)
                    if txt:
                        marks.update(MD.sphinx_marks(txt, f))
            res.append(whatif_row(bench, project, r["id"], scen, r, mp, U, T, raw, ba, project, marks))
            del mp
    return res


def whatif_b1(bench):
    out = []
    if bench == "b1":
        # v2.5.1 rows: the ValueRTS-only redo's (valuerts-v2.5.1/rows.jsonl) where the project ran on v2.3, else the
        # project's own rows (dask, sphinx, sqlalchemy, xarray ran on v2.5.1)
        projs = sorted(p for p in os.listdir(os.path.join(RES, "b1")) if glob.glob(os.path.join(RES, "b1", p, "rows.w*.jsonl")))

        def src(p):
            vo = os.path.join(RES, "b1", p, "valuerts-v2.5.1", "rows.jsonl")
            if os.path.exists(vo):
                return [vo]
            main = glob.glob(os.path.join(RES, "b1", p, "rows.w*.jsonl"))
            return main if all(str(json.loads(l).get("format", "")).endswith("/2.5.1") for f in main for l in open(f)) else []
    else:
        projs = sorted(os.path.basename(p) for p in glob.glob(os.path.join(RES, "heldout", "b1", "*")) if os.path.isdir(p))
        src = lambda p: glob.glob(os.path.join(RES, "heldout", "b1", p, "rows.w*.jsonl"))
    for p in projs:
        rows = rows_of(src(p))
        trees = sorted(glob.glob(os.path.join(W, p, "trees", "*")))
        out += _b1like(bench, p, rows, os.path.join(W, p, "b1"), trees)
        print(time.strftime("%H:%M:%S"), bench, p, len(rows), "rows", flush=True)
    return out


def whatif_b1b():
    import swe_probe as SP
    meta = SP.load_instances()
    rows = rows_of([os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")])
    out = []
    for r in rows:
        if r.get("status") != "ok" or not isinstance(r.get("R"), dict) or "tools" not in r["R"]:
            continue
        repo, i = r["repo"], r["id"]
        sf = os.path.join(W, (r["R"].get("selections") or {}).get("file") or "-")
        d = os.path.dirname(sf)
        idir = os.path.join(W, f"b1b-{repo}", "b1b", i)
        cp = os.path.join(d, "covmap.json")
        item = {"bench": "b1b", "project": repo, "id": i, "scenario": "R",
                "counted": bool((r.get("inclusion") or {}).get("included"))}
        if not (os.path.exists(cp) and os.path.exists(sf)):
            out.append({**item, "not_simulated": "stored map or selection file missing"})
            continue
        if os.path.getsize(cp) > MAX_MAP:
            out.append({**item, "not_simulated": f"map {os.path.getsize(cp) >> 20} MB: over the 2 GB side limit"})
            continue
        gate(f"b1b {i}")
        trees = sorted(glob.glob(os.path.join(W, f"b1b-{repo}", "trees", "*")))
        x = meta[i]
        files = [f for f in patch_py_files(x["patch"])]
        base_txt = {f: git_text(trees, x["base_commit"], f) for f in files}
        try:
            fixed = apply_patch(base_txt, x["patch"])
        except RuntimeError as e:
            out.append({**item, "not_simulated": str(e)[:200]})
            continue
        import b1
        ba = {f: (fixed[f], base_txt[f]) for f in files if not b1.I._is_test_path(f)}   # R: the fix reversed
        base = jload(os.path.join(idir, "base_outcomes.json"), {})
        mp = Map(cp)
        U = universe(mp.order, base, r.get("universe_def") or "plain")
        T = {n: v[1] for n, v in base.items()}
        raw = jload(sf, {}).get("proviso")
        kind = "sympy" if repo.startswith("sympy") else "sphinx" if repo.startswith("sphinx") else ""
        marks = None
        if kind == "sphinx":
            import b3_missdiag as MD
            marks = {}
            for f in sorted({t.split("::", 1)[0] for t in U}):
                txt = fixed.get(f) if f in fixed else git_text(trees, x["base_commit"], f)
                if txt:
                    marks.update(MD.sphinx_marks(txt, f))
        o = whatif_row("b1b", repo, i, "R", r, mp, U, T, raw, ba, kind, marks)
        o["counted"] = item["counted"]
        out.append(o)
        del mp
    return out


def whatif_b3():
    import b3_missdiag as MD
    rows = rows_of(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl")))
    by_inst = collections.defaultdict(list)
    for r in rows:
        if r.get("status") == "ok" and isinstance(r.get("A"), dict) and "tools" in r["A"]:
            by_inst[(r["repo"], r["instance"])].append(r)
    out = []
    for (repo, inst), rs in sorted(by_inst.items()):
        idir = os.path.join(W, f"b3-{repo}", "b3", inst)
        cp = os.path.join(idir, "covmap.json")
        if not os.path.exists(cp) or os.path.getsize(cp) > MAX_MAP:
            out += [{"bench": "b3", "project": repo, "id": r["id"], "scenario": "A",
                     "not_simulated": "stored map missing or over the side limit"} for r in rs]
            continue
        gate(f"b3 {inst}")
        mp = Map(cp)
        base = jload(os.path.join(idir, "base_outcomes.json"), {})
        T = {n: v[1] for n, v in base.items()}
        kind = "sympy" if repo.startswith("sympy") else "sphinx" if repo.startswith("sphinx") else ""
        for r in rs:
            item = {"bench": "b3", "project": repo, "id": r["id"], "scenario": "A",
                    "counted": bool(r.get("reproduced")) and bool((r.get("inclusion") or {}).get("included", True))}
            try:
                x, c = MD.case_of(r["id"])
                _, agent = MD.agent_patch(r, x, c, lambda p_: MD.git_show(r, p_))
                files = patch_py_files(agent)
                base_txt = {f: MD.git_show(r, f) for f in files}
                after = apply_patch(base_txt, agent)
            except Exception as e:  # noqa: BLE001
                out.append({**item, "not_simulated": repr(e)[:200]})
                continue
            import b1
            ba = {f: (base_txt[f], after[f]) for f in files if not b1.I._is_test_path(f)}
            U = universe(mp.order, base, r.get("universe_def") or "plain")
            U -= {n for n in U if n.split("::", 1)[0] in set(r.get("tools_excluded_files") or [])}
            sf = os.path.join(MD.case_dir(r), "A_selections.json")
            raw = jload(sf, {}).get("proviso")
            marks = None
            if kind == "sphinx":
                marks = MD.marks_for(repo, r["base_commit_tree"], sorted(U))
            o = whatif_row("b3", repo, r["id"], "A", r, mp, U, T, raw, ba, kind, marks)
            o["counted"] = item["counted"]
            out.append(o)
        del mp
        print(time.strftime("%H:%M:%S"), "b3", inst, len(rs), flush=True)
    return out


# ----------------------------------------------------------------------------------------------- Part 1: sympy

def _b3_sympy_rows():
    rows = rows_of(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl")))
    return [r for r in rows if r["repo"] == "sympy__sympy" and r.get("status") == "ok" and r.get("reproduced")]


def testmon_records(db, gone):
    """{test: {file: its recorded checksums that the change removes}} for every file the test's record holds, and
    the tests' recording order. Only the changed blocks' checksums are kept (memory)."""
    import testmon_why as TW
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    rec = collections.defaultdict(dict)
    order = {}
    for tid, name, fn, blob in con.execute(
            "select te.id, te.test_name, fp.filename, fp.method_checksums from test_execution te join "
            "test_execution_file_fp x on x.test_execution_id = te.id join file_fp fp on fp.id = x.fingerprint_id"):
        g = gone.get(fn)
        rec[name][fn] = (set(TW.blob_to_checksums(blob)) & set(g)) if g else set()
        order[name] = tid
    con.close()
    return rec, order


def gone_blocks(before, after):
    import testmon_why as TW
    if before is None or after is None:
        return {}
    mb, ma = TW.Module(source_code=before), TW.Module(source_code=after)
    names = [("<module>" if blk.name == "unknown" else blk.name) for blk in mb.blocks]
    cs = TW.methods_to_checksums([blk.checksum for blk in mb.blocks])
    aft = set(ma.checksums)
    return {c: n for c, n in zip(cs, names) if c not in aft}


def sympy():
    import b3_missdiag as MD
    rows = _b3_sympy_rows()
    out = {"counted_cases": len(rows), "valuerts": [], "traditional": [], "testmon": []}
    inst_cache = {}
    for r in rows:
        A = r["A"]["tools"]
        mv = {t: list((A.get(t) or {}).get("missed_visible") or []) for t in ("proviso", "traditional", "testmon")}
        if not any(mv.values()):
            continue
        gate(f"sympy {r['id'][:40]}")
        x, c = MD.case_of(r["id"])
        _, agent = MD.agent_patch(r, x, c, lambda p_: MD.git_show(r, p_))
        files = [f for f in patch_py_files(agent)]
        base_txt = {f: MD.git_show(r, f) for f in files}
        try:
            after = apply_patch(base_txt, agent)
        except RuntimeError as e:  # recorded, not guessed
            out.setdefault("not_diagnosed", []).append({"id": r["id"], "why": str(e)[:300],
                                                        "tools": sorted(t for t, v in mv.items() if v)})
            continue
        keys = {}
        kind_of = {}
        for f in files:
            keys.update(changed_funcs(f, base_txt[f], after[f]))
            kind_of[f] = sorted(kinds(base_txt[f], after[f])[0]) if not f.startswith("reproduce") else ["outside the package"]
        idir = os.path.dirname(MD.case_dir(r))
        if r["instance"] not in inst_cache:
            inst_cache.clear()
            inst_cache[r["instance"]] = Map(os.path.join(idir, "covmap.json"))
        mp = inst_cache[r["instance"]]
        kset = set(keys)
        hold_own = mp.holders(kset, own_only=True)
        hold_any = mp.holders(kset)
        sel = jload(os.path.join(MD.case_dir(r), "A_selections.json"), {})
        case = {"case": r["id"], "patch_files": files, "kinds": kind_of,
                "changed_functions": [f"{p}:{l} {q}" for (p, l), q in sorted(keys.items())],
                "holders": len(hold_any), "broken": len(r["A"].get("failing") or []),
                "selected": {t: (A.get(t) or {}).get("selected") for t in ("proviso", "traditional", "testmon")},
                "universe": r.get("universe")}
        for tool in ("proviso", "traditional"):
            if not mv[tool]:
                continue
            per = []
            for t in mv[tool]:
                tb = t.split("[", 1)[0]
                e_own, e_any = mp.own_of(tb), mp.all_of(tb)
                tf = t.split("::", 1)[0]
                if "::" not in t:
                    cause = "test file fails to import or collect (a file-level id)"
                elif e_own is None:
                    cause = "no record in the saved map"
                elif e_own & kset:
                    cause = "its own record has a changed function"
                elif e_any & kset:
                    cause = "a changed function is in its fixtures' records only (test-module import or fixture)"
                else:
                    earlier = sorted((h for h in hold_any if h.split("::", 1)[0] == tf and mp.pos[h] < mp.pos.get(tb, 1 << 30)),
                                     key=mp.pos.get)
                    ran_file = any(f in set(files) for f, _ in e_any)
                    if earlier:
                        cause = "cache: an earlier test of the same file ran the changed function in the recording"
                    else:
                        cause = "not linked; no earlier test of its file ran the changed function"
                    cause += "; it ran other code of the changed file" if ran_file else "; it ran no code of the changed file"
                (af, an), (bf, bn) = MD.reruns(MD.case_dir(r), t)
                per.append({"test": t, "cause": cause,
                            "earlier_holder": (earlier[0] if "::" in t and e_own is not None and not (e_any & kset) and earlier else None),
                            "fails_after_patch": f"{af} of {an} reruns", "fails_at_base": f"{bf} of {bn} reruns"})
            out["valuerts" if tool == "proviso" else "traditional"].append({**case, "missed": len(per), "tests": per,
                "cause_counts": dict(collections.Counter(p["cause"] for p in per)),
                "same_tests_as_other": sorted(set(mv["proviso"]) & set(mv["traditional"]))})
        if mv["testmon"]:
            out["testmon"].append(_testmon_case(r, mv["testmon"], sel, base_txt, after, files, mp, kset))
    rnd = random.Random(SEED)
    ids = sorted(c["case"] for c in out["testmon"])
    out["testmon_sample"] = {"rule": f"random.Random({SEED}).sample(sorted case ids, 5)", "cases": rnd.sample(ids, min(5, len(ids)))}
    jdump(out, os.path.join(OUT, "sympy_diag.json"))
    print("sympy:", {k: len(v) for k, v in out.items() if isinstance(v, list)})


def _testmon_case(r, missed, sel, base_txt, after, files, mp, kset):
    import b3_missdiag as MD
    db = os.path.join(W, "b3-sympy__sympy", "b3", r["instance"], "testmondata")
    gone = {f: gone_blocks(base_txt[f], after[f]) for f in files if not f.startswith("reproduce")}
    rec, order = testmon_records(db, gone)
    tsel = set(sel.get("testmon") or []) | set(sel.get("testmon_always_added") or [])
    M = r["A"]["tools"]["testmon"]
    st = M.get("status") or {}
    crashed = (st.get("select") is False or st.get("collect") is False or "error" in str(M.get("error", "")))
    holders = {n for n, fps in rec.items() if any(f in fps and fps[f] & set(g) for f, g in gone.items())}
    per = []
    for t in missed:
        tb = t.split("[", 1)[0]
        fps = rec.get(t) or rec.get(tb)
        if crashed:
            cause = "own run crashed and showed no error"
        elif fps is None:
            cause = "no record for the test in testmon's database"
        else:
            hit = sorted({f"{g[c]}@{f}" for f, g in gone.items() if f in fps for c in fps[f] & set(g)})
            if hit:
                cause = "its record links a changed block, but testmon's selection left it out"
            elif tb.endswith("test_code_quality.py::test_files"):
                cause = "not linked: the test reads source files as text and runs none of their code"
            else:
                tf = tb.split("::", 1)[0]
                earlier = [h for h in holders if h.split("::", 1)[0] == tf and order.get(h, 0) < order.get(t, order.get(tb, 0))]
                cause = ("not linked: an earlier test of the same file ran the changed code in the recording (cache)"
                         if earlier else "not linked: no test of its file ran the changed code before it")
        e = mp.all_of(tb)
        per.append({"test": t, "cause": cause, "in_testmon_db": fps is not None,
                    "testmon_files_recorded": len(fps or {}),
                    "valuerts_record_links": bool(e is not None and e & kset),
                    "selected_by_valuerts": t in set(jload(os.path.join(MD.case_dir(r), "A_selections.json"), {}).get("proviso") or [])})
    return {"case": r["id"], "missed": len(per), "testmon_selected": M.get("selected"), "status": st,
            "collect_errors": M.get("collect_errors"), "db_tests": len(rec), "universe": r.get("universe"),
            "changed_blocks": {f: sorted(set(g.values())) for f, g in gone.items()},
            "cause_counts": dict(collections.Counter(p["cause"] for p in per)), "tests": per,
            "in_selection_not_db": len(tsel - set(rec))}


# ----------------------------------------------------------------------------------------------- Part 4: cost

def cost():
    """Stored selection times (ValueRTS, warm and cold) per benchmark: the machine time a selection-only rerun needs."""
    out = {}
    # B1: the same v2.5.1 rows as whatif_b1 (the redo's, else the project's own v2.5.1 rows)
    b1src = []
    for p_ in sorted(os.listdir(os.path.join(RES, "b1"))):
        vo = os.path.join(RES, "b1", p_, "valuerts-v2.5.1", "rows.jsonl")
        main = glob.glob(os.path.join(RES, "b1", p_, "rows.w*.jsonl"))
        if os.path.exists(vo):
            b1src.append(vo)
        elif main and all(str(json.loads(l).get("format", "")).endswith("/2.5.1") for f in main for l in open(f)):
            b1src += main
    srcs = {"b1": b1src,
            "heldout": glob.glob(os.path.join(RES, "heldout", "b1", "*", "rows.w*.jsonl")),
            "b1b": [os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")],
            "b3": glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl"))}
    for b, paths in srcs.items():
        per = collections.defaultdict(lambda: {"rows": 0, "scenarios": 0, "selection_s": 0.0, "selection_cold_s": 0.0})
        for p in paths:
            for r in rows_of([p]):
                if r.get("status") != "ok":
                    continue
                proj = r.get("repo") or p.split("/results/")[1].split("/")[1 if b == "b1" else 2]
                per[proj]["rows"] += 1
                for scen in ("S", "F", "R", "A"):
                    s = r.get(scen)
                    if isinstance(s, dict) and "proviso" in (s.get("tools") or {}):
                        P = s["tools"]["proviso"]
                        per[proj]["scenarios"] += 1
                        per[proj]["selection_s"] += float(P.get("selection_s") or 0)
                        per[proj]["selection_cold_s"] += float(P.get("selection_cold_s") or 0)
        out[b] = {k: {kk: (round(vv, 1) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in per.items()}
    jdump(out, os.path.join(OUT, "cost.json"))
    print(json.dumps({b: {"rows": sum(v["rows"] for v in d.values()), "cold_h": round(sum(v["selection_cold_s"] for v in d.values()) / 3600, 1)}
                      for b, d in out.items()}))


def summary():
    """Per benchmark and rule, over the simulated rows (all simulations): rows, incomplete before, made complete, made
    incomplete, mean share of tests and of test time before and after; per project for the union of the rules."""
    out = {}
    for b in ("b1", "heldout", "b1b", "b3"):
        d = jload(os.path.join(OUT, f"whatif_{b}.json"))
        if not d:
            continue
        rs = d["rows"]
        sim = [x for x in rs if "not_simulated" not in x]
        cnt = [x for x in sim if x.get("counted", True)]
        res = {"rows": len(rs), "not_simulated": collections.Counter(f"{x['project']}: {x['not_simulated'][:70]}"
                                                                      for x in rs if "not_simulated" in x),
               "simulated": len(sim), "counted": len(cnt),
               "recomputed_equals_stored": sum(1 for x in sim if x["recomputed"]["selected"] == x["stored"]["selected"]
                                               and x["recomputed"]["universe"] == x["stored"]["universe"]),
               "incomplete_before": sum(1 for x in cnt if x["before"]["incomplete"]), "rules": {}}
        for x in cnt:
            # (2026-12-16) the selection-only round without the sphinx rule: R2 and R4 together. R6 applies to sphinx rows
            # only and R4 to sympy rows only, so it is R2 on a sphinx row and the union of the rules elsewhere.
            if "all" in x:
                x["no_R6"] = x["R2"] if "R6" in x else x["all"]
        for rule in ("R2", "R4", "R6", "no_R6", "all"):
            on = [x for x in cnt if rule in x]
            if not on:
                continue
            m = lambda xs, k: round(statistics.mean(xs), 4) if xs else None
            res["rules"][rule] = {
                "rows": len(on), "rows_with_tests_added": sum(1 for x in on if x[rule]["added"]),
                "incomplete_before": sum(1 for x in on if x["before"]["incomplete"]),
                "made_complete": sum(1 for x in on if x["before"]["incomplete"] and not x[rule]["incomplete"]),
                "made_incomplete": sum(1 for x in on if not x["before"]["incomplete"] and x[rule]["incomplete"]),
                "missed_left": sum(x[rule]["missed_left"] for x in on),
                "missed_before": sum(x["stored"]["missed_visible"] for x in on),
                "tests_before": m([x["before"]["tests"] for x in on], 0), "tests_after": m([x[rule]["tests"] for x in on], 0),
                "time_before": m([x["before"]["time"] for x in on], 0), "time_after": m([x[rule]["time"] for x in on], 0),
                "time_median_before": round(statistics.median(x["before"]["time"] for x in on), 4),
                "time_median_after": round(statistics.median(x[rule]["time"] for x in on), 4)}
        per = collections.defaultdict(list)
        for x in cnt:
            per[x["project"]].append(x)
        res["per_project_all"] = {p_: {"rows": len(xs), "incomplete_before": sum(1 for x in xs if x["before"]["incomplete"]),
                                       "incomplete_after": sum(1 for x in xs if x["all"]["incomplete"]),
                                       "time_before": round(statistics.mean(x["before"]["time"] for x in xs), 4),
                                       "time_after": round(statistics.mean(x["all"]["time"] for x in xs), 4),
                                       "tests_before": round(statistics.mean(x["before"]["tests"] for x in xs), 4),
                                       "tests_after": round(statistics.mean(x["all"]["tests"] for x in xs), 4)}
                                  for p_, xs in sorted(per.items())}
        out[b] = res
    jdump(out, os.path.join(OUT, "summary.json"))
    print(json.dumps({b: {k: v for k, v in r.items() if k in ("rows", "simulated", "incomplete_before")} for b, r in out.items()}))


def summary26():
    """(v2.6 Track A) Per benchmark (b1, b1b, b3) and rule (F2, F4, F2F4; R2 and R4 beside): rows, incomplete before,
    made complete, made incomplete, mean and median share of tests and time before and after, per project; and the
    cases the broad rule completes that the narrow one does not (R2 vs F4, R4 vs F2, R2|R4 vs F2F4)."""
    out = {}
    for b in ("b1", "b1b", "b3"):
        d = jload(os.path.join(OUT, f"whatif26_{b}.json"))
        if not d:
            continue
        rs = d["rows"]
        sim = [x for x in rs if "not_simulated" not in x]
        cnt = [x for x in sim if x.get("counted", True)]
        for x in cnt:
            x["R2R4"] = {**x["R2"], "incomplete": x["R2"]["incomplete"] and x.get("R4", x["R2"])["incomplete"]}
        res = {"rows": len(rs), "not_simulated": collections.Counter(f"{x['project']}: {x['not_simulated'][:70]}"
                                                                      for x in rs if "not_simulated" in x),
               "simulated": len(sim), "counted": len(cnt),
               "incomplete_before": sum(1 for x in cnt if x["before"]["incomplete"]), "rules": {}, "per_project": {},
               "broad_not_narrow": {}}
        m = lambda xs: round(statistics.mean(xs), 4) if xs else None
        md = lambda xs: round(statistics.median(xs), 4) if xs else None
        for rule in ("F2", "F4", "F2F4", "F2n", "F4n", "F2nF4n", "R2", "R4"):
            on = [x for x in cnt if rule in x]
            if not on:
                continue
            res["rules"][rule] = {
                "rows": len(on), "rows_with_tests_added": sum(1 for x in on if x[rule]["added"]),
                "incomplete_before": sum(1 for x in on if x["before"]["incomplete"]),
                "made_complete": sum(1 for x in on if x["before"]["incomplete"] and not x[rule]["incomplete"]),
                "made_incomplete": sum(1 for x in on if not x["before"]["incomplete"] and x[rule]["incomplete"]),
                "tests_before": m([x["before"]["tests"] for x in on]), "tests_after": m([x[rule]["tests"] for x in on]),
                "time_before": m([x["before"]["time"] for x in on]), "time_after": m([x[rule]["time"] for x in on]),
                "time_median_before": md([x["before"]["time"] for x in on]),
                "time_median_after": md([x[rule]["time"] for x in on])}
            per = collections.defaultdict(list)
            for x in on:
                per[x["project"]].append(x)
            res["per_project"][rule] = {
                p_: {"rows": len(xs), "incomplete_before": sum(1 for x in xs if x["before"]["incomplete"]),
                     "incomplete_after": sum(1 for x in xs if x[rule]["incomplete"]),
                     "tests_before": m([x["before"]["tests"] for x in xs]), "tests_after": m([x[rule]["tests"] for x in xs]),
                     "time_before": m([x["before"]["time"] for x in xs]), "time_after": m([x[rule]["time"] for x in xs])}
                for p_, xs in sorted(per.items())}
        for broad, narrow in (("R2", "F4"), ("R4", "F2"), ("R2R4", "F2F4")):
            res["broad_not_narrow"][f"{broad} not {narrow}"] = [
                f"{x['project']} {x['id']} {x['scenario']}" for x in cnt
                if broad in x and narrow in x and x["before"]["incomplete"] and not x[broad]["incomplete"]
                and x[narrow]["incomplete"]]
        res["narrow_not_broad"] = [f"{x['project']} {x['id']} {x['scenario']}" for x in cnt
                                   if x["before"]["incomplete"] and not x["F2F4"]["incomplete"] and x["R2R4"]["incomplete"]]
        out[b] = res
    jdump(out, os.path.join(OUT, "summary26.json"))
    print(json.dumps({b: {"simulated": r["simulated"], "incomplete_before": r["incomplete_before"],
                          "made_complete": {k: v["made_complete"] for k, v in r["rules"].items()},
                          "time": {k: (v["time_before"], v["time_after"]) for k, v in r["rules"].items()}}
                      for b, r in out.items()}))


def main():
    global V26
    a = sys.argv[1:]
    if a[:1] == ["whatif26"] and len(a) == 2:
        V26 = True
        res = {"b1": lambda: whatif_b1("b1"), "b1b": whatif_b1b, "b3": whatif_b3}[a[1]]()
        jdump({"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "bench": a[1], "rows": res},
              os.path.join(OUT, f"whatif26_{a[1]}.json"))
        print(a[1], len(res), "rows")
        return
    if a[:1] == ["summary26"]:
        summary26()
        return
    if a[:1] == ["sympy"]:
        sympy()
    elif a[:1] == ["whatif"] and len(a) == 2:
        res = {"b1": lambda: whatif_b1("b1"), "heldout": lambda: whatif_b1("heldout"), "b1b": whatif_b1b, "b3": whatif_b3}[a[1]]()
        jdump({"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "bench": a[1], "rows": res},
              os.path.join(OUT, f"whatif_{a[1]}.json"))
        print(a[1], len(res), "rows")
    elif a[:1] == ["cost"]:
        cost()
    elif a[:1] == ["summary"]:
        summary()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
