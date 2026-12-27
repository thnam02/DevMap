"""(user, 2026-12-09) Read-only: which changes touch import-time code, by the rule in results/b1/IMPORT_TIME_RULE.md
(committed before this script classified anything), and each tool on the two groups.

  python research/v2/import_split.py      # results/b1/IMPORT_TIME_SPLIT.md, import_time_split.json, IMPORT_TIME_SAMPLE.csv

No tool and no test is run, and src/ is not changed. Repository objects are read with `git show` (GIT_NO_LAZY_FETCH=1:
a missing object makes the change "undecided", it is never fetched). A patch is applied with `git apply` in a temporary
folder that is not a repository. Rows are loaded and scored as common_set.py does (the visible rule; ValueRTS v2.5.1
where there is a v2.5.1 result)."""
from __future__ import annotations

import ast
import collections
import copy
import csv
import difflib
import glob
import json
import os
import random
import re
import statistics
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common_set as CS  # noqa: E402
import pipeline as PL  # noqa: E402
from dc_engine import impact as I  # noqa: E402

RES = os.path.join(HERE, "results")
OUT_MD = os.path.join(RES, "b1", "IMPORT_TIME_SPLIT.md")
OUT_JSON = os.path.join(RES, "b1", "import_time_split.json")
OUT_CSV = os.path.join(RES, "b1", "IMPORT_TIME_SAMPLE.csv")
SEED = 20261212
TOOLS = CS.TOOLS                       # proviso, traditional, testmon, namerts, ekstap, tdad
NAME = {**CS.NAME, "traditional": "traditional rule"}
ATTR_TOOLS = ["testmon", "namerts", "ekstap"]
KINDS = ["module-level table or constant", "class attribute", "decorator or default", "signature", "import",
         "removed or added name", "other"]
CLASSES = ["import-time only", "both", "function body only", "docstring/formatting only", "no package source file",
           "undecided"]
YES = {"import-time only", "both"}
NO = {"function body only", "docstring/formatting only", "no package source file"}
GENV = {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"}


class Missing(Exception):
    pass


# ============================================================================================ repository access

def git(repo, *a, inp=None):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, env=GENV, input=inp)


def show(repo, rev, path):
    """The file at rev, or None when rev has no such path; Missing when the object is not in the clone."""
    ls = git(repo, "ls-tree", rev, "--", path)
    if ls.returncode:
        raise Missing(f"{rev[:12]}: {ls.stderr.decode(errors='replace')[:120]}")
    if not ls.stdout.strip():
        return None
    r = git(repo, "cat-file", "-p", ls.stdout.split()[2].decode())
    if r.returncode:
        raise Missing(f"{rev[:12]}:{path}: object not in the clone")
    return r.stdout.decode("utf-8", errors="surrogateescape")


def apply_in_tmp(files: dict, patch: str, reverse=False):
    """{path: text or None} -> {path: text or None} after `git apply` in a temporary folder (not a repository)."""
    with tempfile.TemporaryDirectory(prefix="impsplit-") as d:
        for p, t in files.items():
            if t is not None:
                os.makedirs(os.path.dirname(os.path.join(d, p)) or d, exist_ok=True)
                open(os.path.join(d, p), "w", encoding="utf-8", errors="surrogateescape").write(t)
        cmd = ["git", "apply", *(["-R"] if reverse else []), "--whitespace=nowarn", "-"]
        r = subprocess.run(cmd, cwd=d, input=(patch if patch.endswith("\n") else patch + "\n").encode(
            "utf-8", errors="surrogateescape"), capture_output=True,
            env={**GENV, "GIT_CEILING_DIRECTORIES": os.path.dirname(d)})
        if r.returncode:
            raise Missing("the patch does not apply outside the repository: " + r.stderr.decode(errors="replace")[-160:])
        out = {}
        for p in files:
            f = os.path.join(d, p)
            out[p] = open(f, encoding="utf-8", errors="surrogateescape").read() if os.path.isfile(f) else None
        return out


def patch_paths(patch):
    out = []
    for m in re.finditer(r"(?m)^diff --git a/(\S+) b/(\S+)", patch):
        out += [m.group(1), m.group(2)]
    return sorted(set(out))


def in_pkg(path, pkg):
    pkg = pkg.rstrip("/") + "/"
    return path.startswith(pkg) and path.endswith(".py") and not I._is_test_path(path)


# ============================================================================================ the syntax-tree rule

def _doc(body):
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) \
            and isinstance(body[0].value.value, str):
        return body[1:]
    return body


def _dump(x):
    if isinstance(x, list):
        return ast.dump(ast.Module(body=x, type_ignores=[]))
    return ast.dump(x) if x is not None else ""


class _Skel(ast.NodeTransformer):
    """The import-time part: docstrings removed, every function body replaced by a placeholder."""

    def visit_Module(self, n):
        n.body = _doc(n.body)
        self.generic_visit(n)
        return n

    def visit_ClassDef(self, n):
        n.body = _doc(n.body) or [ast.Pass()]
        self.generic_visit(n)
        return n

    def _fn(self, n):
        for d in n.decorator_list:
            self.visit(d)
        n.body = [ast.Pass()]
        return n

    visit_FunctionDef = visit_AsyncFunctionDef = _fn


def _bound(t):
    """Names a target binds (Name, Tuple/List/Starred of names)."""
    if isinstance(t, ast.Name):
        return [t.id]
    if isinstance(t, (ast.Tuple, ast.List)):
        return [x for e in t.elts for x in _bound(e)]
    if isinstance(t, ast.Starred):
        return _bound(t.value)
    return []


def _defaults(a: ast.arguments):
    return _dump(ast.Tuple(elts=[*a.defaults, *[d for d in a.kw_defaults if d is not None]], ctx=ast.Load())) + \
        str([d is None for d in a.kw_defaults])


def _sig(n):
    a = copy.deepcopy(n.args)
    a.defaults, a.kw_defaults = [], [None] * len(a.kw_defaults)
    return _dump(a) + "->" + _dump(n.returns) + ("async" if isinstance(n, ast.AsyncFunctionDef) else "")


def _argnames(a: ast.arguments):
    return {x.arg for x in [*a.posonlyargs, *a.args, *a.kwonlyargs, *([a.vararg] if a.vararg else []),
                            *([a.kwarg] if a.kwarg else [])]}


_BLOCKS = (ast.If, ast.Try, ast.With, ast.AsyncWith, ast.For, ast.AsyncFor, ast.While) + \
    ((ast.TryStar,) if hasattr(ast, "TryStar") else ())


def analyse(src: str):
    try:
        tree = ast.parse(src)
    except (SyntaxError, ValueError, RecursionError):
        return None
    skel = _dump(_Skel().visit(copy.deepcopy(tree)))
    A = {"skel": skel, "bodies": {}, "deflines": {}, "scopes": collections.defaultdict(lambda: {
        "imports": collections.Counter(), "defs": {}, "classes": {}, "stmts": collections.defaultdict(list),
        "names": set(), "stmt_names": {}})}

    def walk(stmts, scope, qual, seen):
        S = A["scopes"][scope]
        for s in stmts:
            if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef)):
                k = (qual + s.name, seen[s.name])
                seen[s.name] += 1
                A["bodies"][k] = _dump(_doc(s.body))
                A["deflines"][k] = {s.lineno, *(d.lineno for d in s.decorator_list)}
                S["defs"][k] = {"deco": _dump(s.decorator_list), "defaults": _defaults(s.args), "sig": _sig(s),
                                "args": _argnames(s.args)}
                S["names"].add(s.name)
            elif isinstance(s, ast.ClassDef):
                k = (qual + s.name, seen[s.name])
                seen[s.name] += 1
                S["classes"][k] = {"deco": _dump(s.decorator_list),
                                   "head": _dump(ast.Tuple(elts=s.bases, ctx=ast.Load())) + _dump(s.keywords)}
                S["names"].add(s.name)
                walk(_doc(s.body), k, qual + s.name + ".", collections.Counter())
            elif isinstance(s, (ast.Import, ast.ImportFrom)):
                S["imports"][_dump(s)] += 1
            elif isinstance(s, _BLOCKS):
                h = copy.copy(s)
                for f in ("body", "orelse", "finalbody", "handlers"):
                    if hasattr(h, f):
                        setattr(h, f, [])
                hd = _dump(h)
                if isinstance(s, (ast.Try,) + ((ast.TryStar,) if hasattr(ast, "TryStar") else ())):
                    hd += "|" + "|".join(_dump(x.type) + str(x.name) for x in s.handlers)
                    for x in s.handlers:
                        if x.name:
                            S["names"].add(x.name)
                if isinstance(s, (ast.For, ast.AsyncFor)):
                    S["names"].update(_bound(s.target))
                if isinstance(s, (ast.With, ast.AsyncWith)):
                    for it in s.items:
                        if it.optional_vars is not None:
                            S["names"].update(_bound(it.optional_vars))
                S["stmts"][("<block>",)].append(hd)
                inner = list(s.body) + list(getattr(s, "orelse", [])) + list(getattr(s, "finalbody", []))
                for x in getattr(s, "handlers", []):
                    inner += x.body
                walk(inner, scope, qual, seen)
            else:
                names = []
                if isinstance(s, ast.Assign):
                    names = [n for t in s.targets for n in _bound(t)]
                elif isinstance(s, (ast.AnnAssign, ast.AugAssign)):
                    names = _bound(s.target)
                elif isinstance(s, ast.Delete):
                    names = [n for t in s.targets for n in _bound(t)]
                elif hasattr(ast, "TypeAlias") and isinstance(s, ast.TypeAlias):
                    names = _bound(s.name)
                key = tuple(sorted(set(names))) or ("<expr>",)
                S["stmts"][key].append(_dump(s))
                S["names"].update(names)
                for n in names:
                    S["stmt_names"].setdefault(n, []).append(_dump(s))
    walk(_doc(tree.body), "<module>", "", collections.Counter())
    A["scopes"] = dict(A["scopes"])
    return A


def compare(old: str | None, new: str | None):
    """One file's classification: import_time, body_changed (keys with the old side's def lines), kinds, the names
    removed / added / changed at import time, removed argument names; 'unparsable' when a side does not parse."""
    if old is None and new is None:
        return {"status": "absent"}
    a = analyse(old) if old is not None else None
    b = analyse(new) if new is not None else None
    if (old is not None and a is None) or (new is not None and b is None):
        return {"status": "unparsable", "side": "old" if (old is not None and a is None) else "new"}
    if a is None or b is None:   # added or deleted file
        x = a or b
        names = set().union(*(s["names"] for s in x["scopes"].values())) if x["scopes"] else set()
        has_code = x["skel"] != _dump([])
        return {"status": "deleted" if b is None else "added", "import_time": has_code,
                "body_changed": [], "kinds": ["removed or added name"] if has_code else [],
                "removed": sorted(names) if b is None else [], "added": sorted(names) if a is None else [],
                "changed_names": [], "removed_args": [], "body_lines": []}
    body = sorted(k for k in a["bodies"] if k in b["bodies"] and a["bodies"][k] != b["bodies"][k])
    out = {"status": "modified", "import_time": a["skel"] != b["skel"], "body_changed": [f"{q}#{i}" for q, i in body],
           "body_lines": sorted({ln for k in body for ln in a["deflines"][k]}), "kinds": [], "removed": [],
           "added": [], "changed_names": [], "removed_args": []}
    if not out["import_time"]:
        return out
    kinds, removed, added, changed, rargs = set(), set(), set(), set(), set()
    for sc in set(a["scopes"]) | set(b["scopes"]):
        sa, sb = a["scopes"].get(sc), b["scopes"].get(sc)
        if sa is None or sb is None:
            continue   # a class on one side only: its parent scope has the added or removed name
        cls = sc != "<module>"
        removed |= {f"{n}" for n in sa["names"] - sb["names"]}
        added |= {f"{n}" for n in sb["names"] - sa["names"]}
        if sa["names"] != sb["names"]:
            kinds.add("removed or added name")
        if sa["imports"] != sb["imports"]:
            kinds.add("import")
            for d in (sa["imports"] - sb["imports"]) + (sb["imports"] - sa["imports"]):
                changed |= set(re.findall(r"(?:name|asname)='([^']+)'", d))
        for k in set(sa["defs"]) | set(sb["defs"]):
            x, y = sa["defs"].get(k), sb["defs"].get(k)
            if x is None or y is None:
                kinds.add("removed or added name")
                continue
            if x["deco"] != y["deco"] or x["defaults"] != y["defaults"]:
                kinds.add("decorator or default")
                changed.add(k[0].rsplit(".", 1)[-1])
            if x["sig"] != y["sig"]:
                kinds.add("signature")
                changed.add(k[0].rsplit(".", 1)[-1])
                rargs |= x["args"] - y["args"]
        for k in set(sa["classes"]) | set(sb["classes"]):
            x, y = sa["classes"].get(k), sb["classes"].get(k)
            if x is None or y is None:
                kinds.add("removed or added name")
                continue
            if x["deco"] != y["deco"]:
                kinds.add("decorator or default")
                changed.add(k[0].rsplit(".", 1)[-1])
            if x["head"] != y["head"]:
                kinds.add("other")
                changed.add(k[0].rsplit(".", 1)[-1])
        for k in set(sa["stmts"]) | set(sb["stmts"]):
            x, y = sorted(sa["stmts"].get(k, [])), sorted(sb["stmts"].get(k, []))
            if x != y:
                nm = [n for n in k if not n.startswith("<")]
                if nm and (not x or not y) and (set(nm) - sa["names"] or set(nm) - sb["names"]):
                    kinds.add("removed or added name")
                else:
                    kinds.add("class attribute" if cls else "module-level table or constant")
                changed |= set(nm)
    if not kinds:
        kinds.add("other")   # e.g. the same statements in another order
    out.update(kinds=sorted(kinds, key=KINDS.index), removed=sorted(removed), added=sorted(added),
               changed_names=sorted(changed - removed - added), removed_args=sorted(rargs))
    return out


def classify(files: dict, pkg: str):
    """files: {path: (old text or None, new text or None)} of the change's paths; only package source files count."""
    per = {}
    for p, (o, n) in sorted(files.items()):
        if in_pkg(p, pkg) and (o is not None or n is not None) and o != n:
            per[p] = compare(o, n)
    if not per:
        cls = "no package source file"
    elif any(v["status"] == "unparsable" for v in per.values()):
        cls = "undecided"
    else:
        it = any(v["import_time"] for v in per.values())
        body = any(v["body_changed"] for v in per.values())
        cls = ("both" if body else "import-time only") if it else ("function body only" if body
                                                                   else "docstring/formatting only")
    kinds = sorted({k for v in per.values() for k in v.get("kinds", [])}, key=KINDS.index)
    return {"class": cls, "kinds": kinds, "files": per,
            "removed": sorted({x for v in per.values() for x in v.get("removed", [])}),
            "removed_args": sorted({x for v in per.values() for x in v.get("removed_args", [])}),
            "changed_names": sorted({x for v in per.values() for x in v.get("changed_names", []) + v.get("added", [])})}


def diff_excerpt(files: dict, pkg: str, limit=2500):
    out = []
    for p, (o, n) in sorted(files.items()):
        if not in_pkg(p, pkg) or o == n:
            continue
        d = difflib.unified_diff((o or "").splitlines(), (n or "").splitlines(), f"a/{p}", f"b/{p}", n=1, lineterm="")
        out.append("\n".join(d))
    s = "\n".join(out)
    return s if len(s) <= limit else s[:limit] + f"\n[... {len(s) - limit} more characters of diff left out ...]"


# ============================================================================================ the changes

def b1_changes():
    """[(project, row, files {path: (old, new)}, pkg)] for every ok pair of every B1 project."""
    out = []
    for d in sorted(glob.glob(os.path.join(RES, "b1", "*", ""))):
        p = os.path.basename(d.rstrip("/"))
        rs = CS.latest(glob.glob(d + "rows.w*.jsonl"), CS.fmt23)
        rs = {k: r for k, r in rs.items() if r.get("status") == "ok"}
        if not rs:
            continue
        import b1
        b1.use(p)   # B1's project settings (NameRTS's projects are registered there)
        repo, pkg = os.path.join(PL.WORK, "src"), PL.CFG["pkg"]
        for r in rs.values():
            par, c = r["parent"], r["id"]
            try:
                names = git(repo, "diff", "--name-only", "--no-renames", par, c)
                if names.returncode:
                    raise Missing("diff: " + names.stderr.decode(errors="replace")[:120])
                files = {}
                for f in names.stdout.decode().split():
                    if in_pkg(f, pkg):
                        files[f] = (show(repo, par, f), show(repo, c, f))
                out.append((p, r, files, pkg, None))
            except Missing as e:
                out.append((p, r, {}, pkg, str(e)))
        print("b1", p, len(rs), flush=True)
    return out


def _instances():
    import swe_probe as P
    return P, P.load_instances()


def b1b_changes():
    import b1b
    import swe_eval as E
    P, insts = _instances()
    rs = CS.latest(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl")), CS.fmt23)
    out = []
    for r in rs.values():
        if r.get("status") != "ok" or "tools" not in r.get("R", {}):
            continue
        inc = r.get("inclusion")
        if inc is None:
            sh = (r.get("base_failing") or 0) / max(1, r.get("base_tests") or 1)
            inc = {"included": sh <= CS.MAX_BASE_FAILING and (r.get("universe_s") or 0) >= CS.MIN_UNIVERSE_S}
        if not inc.get("included"):
            continue
        x = insts[r["id"]]
        repo = os.path.join(P.WORK, "repos", r["repo"])
        pkg = E.LAYOUT[r["repo"]][0]
        fix = b1b.source_part(x["patch"])
        try:
            base = {f: show(repo, x["base_commit"], f) for f in patch_paths(fix) if in_pkg(f, pkg)}
            fixed = apply_in_tmp(base, "".join(part for part in re.split(r"(?m)^(?=diff --git )", fix)
                                               if any(in_pkg(q, pkg) for q in patch_paths(part)))) if base else {}
            files = {f: (fixed[f], base[f]) for f in base}     # the change undoes the fix: old = fixed, new = base
            out.append((r["repo"], r, files, pkg, None))
        except Missing as e:
            out.append((r["repo"], r, {}, pkg, str(e)))
    print("b1b", len(out), flush=True)
    return out


def b3_changes():
    import b3
    import swe_eval as E
    import swe_install_edits as IE
    P, insts = _instances()
    rows = CS.latest(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl")), lambda r: r.get("b3_format") == 2)
    want = {i: r for i, r in rows.items() if r.get("status") == "ok" and r.get("reproduced")
            and (r.get("inclusion") or {}).get("included")}
    out = []
    for x, cs in b3.cases():
        for c in cs:
            r = want.get(c["id"])
            if r is None:
                continue
            inst = insts[x["instance"]]
            repo = os.path.join(P.WORK, "repos", r["repo"])
            pkg = E.LAYOUT[r["repo"]][0]
            try:
                patch = b3.patch_text(c)
                tp = set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", inst.get("test_patch") or ""))
                agent, _ = E.without_files(patch, tp)
                cache = {}

                def base_text(p_, _c=cache):
                    if p_ not in _c:
                        _c[p_] = show(repo, inst["base_commit"], p_)
                    return _c[p_]
                agent, _ = IE.strip(agent, r["repo"], inst.get("version") or "", base_text)
                agent, _ = IE.drop_binary(agent)
                paths = [f for f in patch_paths(agent) if in_pkg(f, pkg)]
                base = {f: base_text(f) for f in paths}
                if not base:
                    out.append((r["repo"], r, {}, pkg, None))
                    continue
                part = "".join(q for q in re.split(r"(?m)^(?=diff --git )", agent)
                               if any(in_pkg(f, pkg) for f in patch_paths(q)))
                after = apply_in_tmp(base, part)
                out.append((r["repo"], r, {f: (base[f], after[f]) for f in base}, pkg, None))
            except (Missing, RuntimeError) as e:
                out.append((r["repo"], r, {}, pkg, str(e)))
    print("b3", len(out), flush=True)
    return out


# ============================================================================================ scoring

def tool_view(g):
    """(ran, missed tests list or None, share, scored by the original rule)"""
    ok = isinstance(g, dict) and "error" not in g and not g.get("did_not_run") and "missed" in g
    if not ok:
        return False, None, None, False
    vis = "missed_visible" in g
    return True, list(g["missed_visible"] if vis else g["missed"]), g.get("time_share"), not vis


def scored(r, sc, redo):
    """Per tool view of the scenario, ValueRTS from the v2.5.1 redo where it has the same failing tests."""
    s = r[sc]
    g251 = CS.redo_entry(redo.get(r["id"]), sc, s.get("failing") or []) if redo else None
    vsrc = "redo" if g251 is not None else ("own v2.5.1" if CS.version(r) == "2.5.1" else f"stored v{CS.version(r)}")
    tv = {}
    for t in TOOLS:
        g = g251 if (t == "proviso" and g251 is not None) else s["tools"].get(t)
        ran, missed, share, asa = tool_view(g)
        tv[t] = {"ran": ran, "missed": missed, "share": share, "as_a": asa}
        if t == "proviso" and isinstance(g, dict):
            tv[t]["import_state_changed"] = g.get("import_state_changed")
    return {"failing": s.get("failing") or [], "tools": tv, "vsrc": vsrc}


# ============================================================================================ miss attribution

_MC = None


def misscause():
    global _MC
    if _MC is None:
        _MC = {}
        for f in glob.glob(os.path.join(PL.BASE_WORK, "*", "misscause", "*.json")):
            try:
                m = json.load(open(f))
            except ValueError:
                continue
            _MC[(m.get("kind"), m.get("id"))] = m
    return _MC


def message(kind, rid, test):
    m = misscause().get((kind, rid))
    if not m:
        return None
    t = ((m.get("rerun") or {}).get("tests") or {}).get(test) or {}
    msg = t.get("message") or ""
    fil = test.split("::", 1)[0]
    fr = ((m.get("rerun") or {}).get("files") or {}).get(fil) or {}
    if fr.get("failed_to_collect"):
        msg = (msg + "\n" + (fr.get("error") or "")).strip() or "collection error"
    return msg or None


_COV = {}


def record(path, test):
    """The test's functions at P (with its fixtures' and the session's), as {(file, line)}; None when no map is kept."""
    if path not in _COV:
        _COV.clear()
        try:
            _COV[path] = json.load(open(path))
        except (OSError, ValueError):
            _COV[path] = None
    c = _COV[path]
    if c is None or test not in c:
        return None
    e = c[test]
    fn = {tuple(x) for x in e.get("funcs", [])}
    for fx in e.get("fx", []):
        fn |= {tuple(x) for x in (c.get("__fixtures__", {}).get(fx) or {}).get("funcs", [])}
    return fn


_COLLECT = re.compile(r"ERROR collecting|ImportError while importing test module|collection error|"
                      r"failed to import|ModuleNotFoundError", re.I)


def attribute(ch, test, kind, rid, covpath):
    """Cause of one missed failing test: (cause, how)."""
    cls = ch["class"]
    if cls not in YES | {"function body only"}:
        return "not explained by the compared source files", cls
    msg = message(kind, rid, test)
    names = set(ch["removed"])
    if msg:
        for pat in (r"cannot import name '([^']+)'", r"has no attribute '([^']+)'", r"name '([^']+)' is not defined"):
            for n in re.findall(pat, msg):
                if n in names:
                    return "removed or renamed name", f"message names removed '{n}'"
        for n in re.findall(r"unexpected keyword argument '([^']+)'", msg):
            if n in set(ch["removed_args"]):
                return "removed or renamed name", f"message names removed argument '{n}'"
    only_names = set(ch["kinds"]) == {"removed or added name"} and bool(names)
    it_cause = "removed or renamed name" if only_names else "import-time change"
    if cls == "import-time only":
        return it_cause, "class import-time only"
    if cls == "function body only":
        return "function-body change", "class function body only"
    # both kinds
    if msg and _COLLECT.search(msg):
        return it_cause, "message: the test file fails to import or collect"
    rec = record(covpath, test) if covpath else None
    changed = {(f, ln) for f, v in ch["files"].items() for ln in v.get("body_lines", [])}
    if rec is not None and not (rec & changed):
        return it_cause, "record: the test ran no changed function at P"
    if rec is not None and msg:
        bodies = {(f, q.split("#")[0].rsplit(".", 1)[-1]) for f, v in ch["files"].items() for q in v["body_changed"]}
        frames = set(re.findall(r"([\w/.\-]+\.py):\d+: in (\w+)", msg))
        hit = {(f, fn) for f, fn in frames if any(f.endswith(bf) and fn == bn for bf, bn in bodies)}
        itn = set(ch["changed_names"]) | names
        if hit and not any(re.search(rf"\b{re.escape(n)}\b", msg) for n in itn if len(n) > 2):
            return "function-body change", "record and message: a frame in a changed function"
    return "undecided", ("no record kept" if rec is None else "ran a changed function; " +
                         ("no message kept" if not msg else "the message does not decide"))


# ============================================================================================ tables

def pct(a, b):
    return f"{a} ({100 * a / b:.1f}%)" if b else "0"


def med(xs):
    xs = [x for x in xs if x is not None]
    return f"{100 * statistics.median(xs):.1f}" if xs else "–"


def group(e):
    return "yes" if e["class"] in YES else ("no" if e["class"] in NO else None)


def share_table(es, label_of, scen_list):
    """Step 2: share of all changes and of breaking changes that touch import-time code."""
    L = ["| " + " | ".join(["Project", "Changes", "Touch import-time code", "Undecided"] +
                           [f"Breaking ({s})" for s in scen_list] +
                           [f"Breaking that touch import-time code ({s})" for s in scen_list]) + " |",
         "|" + "---|" * (4 + 2 * len(scen_list))]
    by = collections.defaultdict(list)
    for e in es:
        by[label_of(e)].append(e)
    for name, xs in sorted(by.items()) + [("**pooled**", es)]:
        dec = [e for e in xs if group(e)]
        cells = [name, str(len(xs)), pct(sum(group(e) == "yes" for e in dec), len(dec)),
                 str(len(xs) - len(dec))]
        brk = []
        for s in scen_list:
            b = [e for e in dec if s in e["sc"] and e["sc"][s]["failing"]]
            cells.append(str(len(b)))
            brk.append(pct(sum(group(e) == "yes" for e in b), len(b)))
        L.append("| " + " | ".join(cells + brk) + " |")
    return L + [""]


def common(es, sc):
    return [e for e in es if sc in e["sc"] and group(e) and all(e["sc"][sc]["tools"][t]["ran"] for t in TOOLS)]


def tool_table(es, sc, label_of):
    """Step 3: per group yes / no, pooled and per project, on the common set."""
    L = ["| Project | Touches import-time code | Changes | Breaking | " +
         " | ".join(f"{NAME[t]}: changes with a miss" for t in TOOLS) + " | " +
         " | ".join(f"{NAME[t]}: median % time" for t in TOOLS) + " |",
         "|" + "---|" * (4 + 2 * len(TOOLS))]
    by = collections.defaultdict(list)
    for e in es:
        by[label_of(e)].append(e)
    for name, xs in [("**pooled**", es)] + sorted(by.items()):
        for g in ("yes", "no"):
            gs = [e for e in xs if group(e) == g]
            b = [e for e in gs if e["sc"][sc]["failing"]]
            cells = [name, g, str(len(gs)), str(len(b))]
            for t in TOOLS:
                cells.append(str(sum(bool(e["sc"][sc]["tools"][t]["missed"]) for e in b)))
            for t in TOOLS:
                cells.append(med(e["sc"][sc]["tools"][t]["share"] for e in gs))
            L.append("| " + " | ".join(cells) + " |")
    return L + [""]


def kinds_table(es, sc):
    """Step 5: within the yes group of the common set, per kind: changes, breaking, each tool's changes with a miss."""
    ys = [e for e in es if group(e) == "yes"]
    L = ["| Kind | Changes | Breaking | " + " | ".join(NAME[t] for t in TOOLS) + " |", "|" + "---|" * (3 + len(TOOLS))]
    for k in KINDS:
        ks = [e for e in ys if k in e["kinds"]]
        b = [e for e in ks if e["sc"][sc]["failing"]]
        L.append(f"| {k} | {len(ks)} | {len(b)} | " +
                 " | ".join(str(sum(bool(e['sc'][sc]['tools'][t]['missed']) for e in b)) for t in TOOLS) + " |")
    single = collections.Counter(e["kinds"][0] for e in ys if len(e["kinds"]) == 1)
    L += ["", f"{len(ys)} changes in the group; {sum(single.values())} have a single kind (" +
          ", ".join(f"{k} {single[k]}" for k in KINDS if single[k]) + "), the others several."]
    return L + [""]


# ============================================================================================ main

def build():
    es = []
    for bench, rows in (("B1", b1_changes()), ("B1b", b1b_changes())):
        for proj, r, files, pkg, err in rows:
            if err:
                ch = {"class": "undecided", "kinds": [], "files": {}, "removed": [], "removed_args": [],
                      "changed_names": [], "why": err}
            else:
                ch = classify(files, pkg)
            e = {"bench": bench, "project": proj, "id": r["id"], **ch, "sc": {}, "_files": files, "_pkg": pkg}
            if bench == "B1":
                redo = CS.latest([os.path.join(RES, "b1", proj, "valuerts-v2.5.1", "rows.jsonl")])
                for sc in ("S", "F"):
                    if sc in r and not r[sc].get("timeout") and "tools" in r[sc]:
                        e["sc"][sc] = scored(r, sc, redo)
                e["cov"] = os.path.join(PL.BASE_WORK, proj, "b1", r["id"][:12], "covmap.json")
                e["mc_kind"] = "b1"
            else:
                redo = CS.latest([os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")])
                e["sc"]["R"] = scored(r, "R", redo)
                e["cov"] = os.path.join(PL.BASE_WORK, f"b1b-{proj}", "b1b", r["id"], "covmap.json")
                e["mc_kind"] = "b1b"
            es.append(e)
    b3 = []
    try:
        for proj, r, files, pkg, err in b3_changes():
            ch = classify(files, pkg) if not err else {"class": "undecided", "kinds": [], "files": {}, "removed": [],
                                                       "removed_args": [], "changed_names": [], "why": err}
            s = r.get("b3") or {}
            import visible as VIS   # (2026-12-09) the visible rule for B3's file-level failures too
            tv = {t: {"ran": t in s and "all_broken_selected" in s[t],
                      "missed": ([1] if (bool(VIS.b3_missed_visible(r, t)) if VIS.b3_missed_visible(r, t) is not None
                                         else (t in s and not s[t].get("all_broken_selected", True))) else []),
                      "share": (s[t].get("pct_time") / 100 if t in s and s[t].get("pct_time") is not None else None),
                      "as_a": False} for t in TOOLS}
            b3.append({"bench": "B3", "project": proj, "id": r["id"], **ch, "_files": files, "_pkg": pkg,
                       "sc": {"A": {"failing": ["(reproduced)"], "tools": tv, "vsrc": "own v2.5.1"}}})
    except Exception as ex:  # noqa: BLE001
        b3 = {"error": repr(ex)[:300]}
    return es, b3


def main():
    es, b3 = build()
    B1 = [e for e in es if e["bench"] == "B1"]
    BB = [e for e in es if e["bench"] == "B1b"]
    proj = lambda e: e["project"]   # noqa: E731
    short = lambda e: CS.short(e["project"])   # noqa: E731

    # misses (step 4)
    attr = []
    for e in es:
        for sc, s in e["sc"].items():
            for t in ATTR_TOOLS:
                for test in s["tools"][t]["missed"] or []:
                    cause, how = attribute(e, test, e["mc_kind"], e["id"], e.get("cov"))
                    attr.append({"bench": e["bench"], "project": e["project"], "id": e["id"], "scenario": sc,
                                 "tool": t, "test": test, "class": e["class"], "cause": cause, "how": how,
                                 "as_a": s["tools"][t]["as_a"]})

    L = ["# Import-time split: each tool on changes that do and do not touch import-time code", "",
         "Read-only, by the rule in `IMPORT_TIME_RULE.md` (committed before anything was classified). Script: "
         "`research/v2/import_split.py`. Data: `import_time_split.json`. A reader's sheet: `IMPORT_TIME_SAMPLE.csv`. "
         "No tool or test was run.", "",
         "Scoring: the visible rule; ValueRTS at v2.5.1 wherever there is a v2.5.1 result (else the stored row's "
         "version, counted below); the other tools from their stored rows (as COMMON_SET.md). Rows are counted as "
         "each report counts them. B1 sqlalchemy is still running: its pairs so far are included.", ""]
    # classes
    L += ["## 1. Classes", "", "| Benchmark | Changes | " + " | ".join(CLASSES) + " |", "|" + "---|" * (2 + len(CLASSES))]
    for name, xs in (("B1 pairs", B1), ("B1b instances", BB)) + ((("B3 cases", b3),) if isinstance(b3, list) else ()):
        c = collections.Counter(e["class"] for e in xs)
        L.append(f"| {name} | {len(xs)} | " + " | ".join(pct(c[k], len(xs)) for k in CLASSES) + " |")
    und = [e for e in es + (b3 if isinstance(b3, list) else []) if e["class"] == "undecided"]
    if und:
        def uwhy(e):
            if e.get("why"):
                return e["why"]
            sides = sorted({v.get("side") for v in e["files"].values() if v.get("status") == "unparsable"})
            return ("a package file does not parse after the change (" + ", ".join(sides) + " side)")
        why = collections.Counter((e["bench"], uwhy(e)) for e in und)
        L += ["", "Undecided: " + "; ".join(f"{b} {n}: {w}" for (b, w), n in why.most_common()) + ". " +
              "; ".join(f"`{CS.ident(e['id'])}` ({', '.join(f for f, v in e['files'].items() if v.get('status') == 'unparsable')})"
                        for e in und) + "."]
    nop = collections.Counter(e["project"] for e in B1 if e["class"] == "no package source file")
    if nop:
        L += ["", "B1 pairs with no package source file: " + ", ".join(f"{p} {n}" for p, n in sorted(nop.items())) +
              ". These projects' pairs are NameRTS's own published commit pairs, which are not filtered on the package "
              "(b1.py); these commits change only tests, conftest.py, docs, CI or build configuration (or a `.pyi` stub)."]
    L += ["", "S and F of a B1 pair compare the same package source files, so a pair has one class for both "
          "(IMPORT_TIME_RULE.md, section 1).", ""]

    # step 2
    L += ["## 2. Share of changes that touch import-time code", "",
          "Over the changes with a class (undecided ones left out, counted). Breaking: at least one confirmed failing "
          "test in the scenario.", "", "### B1", ""]
    L += share_table(B1, proj, ["S", "F"])
    L += ["### B1b (counted instances; scenario R, the reversed fix)", ""] + share_table(BB, short, ["R"])

    # step 3
    vs = collections.Counter()
    for e in es:
        for sc, s in e["sc"].items():
            vs[(e["bench"], sc, s["vsrc"].split(" v")[0] if s["vsrc"].startswith("stored") else s["vsrc"])] += 1
    L += ["## 3. Each tool on the two groups (common set: every tool ran)", "",
          "Per group: changes, breaking changes, and per tool the breaking changes where it missed at least one "
          "failing test (visible rule), then each tool's median share of the full suite's test time over the group's "
          "changes (row `time_share`).", ""]
    for bench, xs, sc, lab, lf in (("B1", B1, "S", "scenario S (behaviour change)", proj),
                                   ("B1", B1, "F", "scenario F (full commit)", proj),
                                   ("B1b", BB, "R", "scenario R (reversed fix)", short)):
        cs = common(xs, sc)
        allsc = [e for e in xs if sc in e["sc"] and group(e)]
        L += [f"### {bench}, {lab}", "",
              f"Common set: **{len(cs)}** of the {len(allsc)} classified changes with the scenario "
              f"({sum(1 for e in cs if e['sc'][sc]['failing'])} of "
              f"{sum(1 for e in allsc if e['sc'][sc]['failing'])} breaking ones).", ""]
        L += tool_table(cs, sc, lf)
    L += ["ValueRTS's result: " + "; ".join(f"{b} {sc} {src} {n}" for (b, sc, src), n in sorted(vs.items())) + ".", ""]
    asa = collections.Counter((e["bench"], sc, t) for e in es for sc, s in e["sc"].items() for t in TOOLS
                              if s["tools"][t]["as_a"])
    if asa:
        L += ["Entries scored by the original rule (no `missed_visible` yet): " +
              "; ".join(f"{b} {sc} {NAME[t]} {n}" for (b, sc, t), n in sorted(asa.items())) + ".", ""]

    # step 4
    L += ["## 4. Missed failing tests of testmon, NameRTS and EkstaP: which change breaks them", "",
          "Every missed failing test (visible rule) on every change the tool ran, by the order of IMPORT_TIME_RULE.md "
          "section 6. Counts are tests; the changes they fall in are in brackets.", ""]
    causes = ["import-time change", "function-body change", "removed or renamed name", "undecided",
              "not explained by the compared source files"]
    L += ["| Benchmark | Scenario | Tool | Missed tests | " + " | ".join(causes) + " |", "|" + "---|" * (4 + len(causes))]
    for b, scs in (("B1", ["S", "F"]), ("B1b", ["R"])):
        for sc in scs:
            for t in ATTR_TOOLS:
                xs = [a for a in attr if a["bench"] == b and a["scenario"] == sc and a["tool"] == t]
                cells = []
                for c in causes:
                    ys = [a for a in xs if a["cause"] == c]
                    cells.append(f"{len(ys)} ({len({a['id'] for a in ys})})" if ys else "0")
                L.append(f"| {b} | {sc} | {NAME[t]} | {len(xs)} ({len({a['id'] for a in xs})}) | " + " | ".join(cells) + " |")
    how = collections.Counter((a["cause"], a["how"]) for a in attr)
    L += ["", "How each was decided: " + "; ".join(f"{c}, {h}: {n}" for (c, h), n in sorted(how.items())) + ".", ""]
    und = [a for a in attr if a["cause"] == "undecided"]
    if und:
        L += ["Undecided (marked):", ""]
        for a in und[:80]:
            L.append(f"- {a['bench']} {a['project']} `{CS.ident(a['id'])}` {a['scenario']} {NAME[a['tool']]}: "
                     f"`{a['test']}` ({a['how']})")
        if len(und) > 80:
            L.append(f"- ... and {len(und) - 80} more (import_time_split.json).")
        L.append("")

    # step 5
    L += ["## 5. Kinds of import-time change (common set)", "",
          "A change is counted once in every kind it has. Per kind: changes, breaking changes, and each tool's breaking "
          "changes with a missed failing test.", ""]
    for bench, xs, sc, lab in (("B1", B1, "S", "scenario S"), ("B1", B1, "F", "scenario F"), ("B1b", BB, "R", "scenario R")):
        L += [f"### {bench}, {lab}", ""] + kinds_table(common(xs, sc), sc)

    # step 6
    rnd = random.Random(SEED)
    pool = sorted([e for e in es if e["class"] != "undecided"], key=lambda e: (e["bench"], e["project"], e["id"]))
    sample = rnd.sample(pool, min(20, len(pool)))
    with open(OUT_CSV + ".tmp", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["row", "benchmark", "project", "change", "class", "kinds", "files compared", "diff excerpt"])
        for i, e in enumerate(sample, 1):
            w.writerow([i, e["bench"], e["project"], e["id"], e["class"], "; ".join(e["kinds"]),
                        "; ".join(sorted(e["files"])), diff_excerpt(e["_files"], e["_pkg"])])
    os.replace(OUT_CSV + ".tmp", OUT_CSV)
    L += ["## 6. Checks", "",
          f"**A reader's sheet**: `IMPORT_TIME_SAMPLE.csv`, 20 changes drawn with seed {SEED} from the {len(pool)} "
          "classified B1 pairs and B1b instances, each with its class, its kinds and a diff excerpt of the compared files "
          "(B1b: the reversal, old = fixed). Classes in the sheet: " +
          ", ".join(f"{k} {n}" for k, n in collections.Counter(e["class"] for e in sample).most_common()) + ".", "",
          "**ValueRTS's snapshot against the rule.** A change counts as \"snapshot found a changed value\" when its "
          "ValueRTS entry (as scored above: B1 scenario S, B1b R) has `import_state_changed` > 0.", "",
          "| Benchmark | Rule: touches import-time code | Changes | Snapshot found a changed value | Snapshot found none | "
          "No snapshot field in the entry |", "|---|---|---|---|---|---|"]
    for b, sc in (("B1", "S"), ("B1b", "R")):
        for g in ("yes", "no"):
            xs = [e for e in es if e["bench"] == b and group(e) == g and sc in e["sc"]]
            v = [e["sc"][sc]["tools"]["proviso"].get("import_state_changed") for e in xs]
            L.append(f"| {b} | {g} | {len(xs)} | {sum(1 for x in v if isinstance(x, int) and x > 0)} | "
                     f"{sum(1 for x in v if x == 0)} | {sum(1 for x in v if not isinstance(x, int))} |")
    L.append("")

    def isc(e):
        s = e["sc"].get("S") or e["sc"].get("R")
        return s["tools"]["proviso"].get("import_state_changed") if s else None
    nonval = {"removed or added name", "import", "signature", "decorator or default"}
    yn = [e for e in es if group(e) == "yes" and isc(e) == 0]
    ys = [e for e in es if group(e) == "yes" and isinstance(isc(e), int) and isc(e) > 0]
    L += [f"Of the {len(yn)} changes the rule calls import-time where the snapshot found no changed value, "
          f"{sum(1 for e in yn if set(e['kinds']) <= nonval)} have only kinds that need not change a module-level value "
          "(removed or added name, import, signature, decorator or default); their kinds, a change counted once per "
          "kind: " + ", ".join(f"{k} {n}" for k, n in collections.Counter(
              k for e in yn for k in e["kinds"]).most_common()) + f". For comparison, of the {len(ys)} where it found one, "
          f"{sum(1 for e in ys if set(e['kinds']) <= nonval)} have only those kinds.", ""]
    nv = [e for e in es if group(e) == "no" and isinstance(isc(e), int) and isc(e) > 0]
    if nv:
        L += ["Changes the rule calls not import-time where the snapshot found a changed value (reported, not changed): " +
              "; ".join(f"{e['bench']} {e['project']} `{CS.ident(e['id'])}` ({e['class']}, {isc(e)} values; "
                        f"{', '.join(sorted(e['files'])[:3])}{' ...' if len(e['files']) > 3 else ''})" for e in nv) +
              ". In each, only function bodies change by the syntax trees, so the snapshot's changed values come from "
              "values built from those functions (ValueRTS's own comparison; not examined further here).", ""]

    # B3
    L += ["## 7. B3 (counted cases), the same split", ""]
    if isinstance(b3, dict):
        L += [f"Not computed: {b3['error']}", ""]
    else:
        c = collections.Counter(e["class"] for e in b3)
        L += ["Every counted case breaks a test (scenario A, reproduced). Misses from each row's `b3` summary (a tool "
              "misses when not every broken test is selected); share of time from its `pct_time`.", "",
              "Classes: " + ", ".join(f"{k} {c[k]}" for k in CLASSES if c[k]) + ".", ""]
        L += share_table(b3, short, ["A"])
        cs = common(b3, "A")
        L += [f"Common set: **{len(cs)}** of {sum(1 for e in b3 if group(e))} classified cases.", ""]
        L += tool_table(cs, "A", short) + ["Kinds:", ""] + kinds_table(cs, "A")
    open(OUT_MD + ".tmp", "w").write("\n".join(L) + "\n")
    os.replace(OUT_MD + ".tmp", OUT_MD)

    def slim(e):
        return {k: v for k, v in e.items() if not k.startswith("_") and k not in ("cov", "mc_kind")}
    data = {"rule": "results/b1/IMPORT_TIME_RULE.md", "seed": SEED, "changes": [slim(e) for e in es],
            "b3": ([slim(e) for e in b3] if isinstance(b3, list) else b3), "missed_tests": attr,
            "sample": [{"bench": e["bench"], "project": e["project"], "id": e["id"]} for e in sample]}
    open(OUT_JSON + ".tmp", "w").write(json.dumps(data, indent=0, default=sorted))
    os.replace(OUT_JSON + ".tmp", OUT_JSON)
    print("written", OUT_MD, OUT_JSON, OUT_CSV)


if __name__ == "__main__":
    main()
