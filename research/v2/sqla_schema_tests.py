#!/usr/bin/env python3
"""List the sqlalchemy tests that use the attached SQLite test schema, from the test SOURCE.

Why: lib/sqlalchemy/dialects/sqlite/provision.py (_sqlite_post_configure_engine) ATTACHes
"<driver>_test_schema.db" AS test_schema on every connection, by a path relative to the cwd, and
removes the file on engine dispose.  Recording test files in parallel in one directory makes
processes share and delete that file.  B1C_PREREG.md (23 Dec) exempts "tests that use sqlalchemy's
attached SQLite schema (defined from the test source by the schema they use, not by observed failure;
listed once, with the script that lists them)".  This script is that list.  stdlib + ast only.

Definition (DEFINITION below is written into the output):
A collected test (test_* method of a fixtures.TestBase subclass) is in the set when the
source that runs for it references the test schema, where
  "references" = (A) an attribute or name `test_schema` / `test_schema_2` (config.test_schema,
                 testing.config.test_schema, cfg.test_schema, ...), or
                 (S) a string constant (not a docstring) containing the word test_schema or
                 test_schema_2 (e.g. "test_schema", "test_schema.created", 'ATTACH ... AS test_schema'), or
                 (R) the requirement `schemas` / `schema_reflection` (requires.schemas decorator,
                 testing.combinations((True, testing.requires.schemas), ...), "schemas" in __requires__);
                 its docstring says it requires a schema named 'test_schema'.
  "the source that runs for it" = the test function (decorators and body), the fixtures named in
                 its arguments (transitively), the methods/functions it calls as self.X / cls.X /
                 module-level name (transitively), and its class's set-up: class decorators,
                 class-level assignments (__requires__ ...), set-up hooks (define_tables, insert_data,
                 setup_classes, setup_test, ...) and autouse fixtures, over the class's bases
                 (resolved by name; sqlalchemy.testing.suite classes star-imported by
                 test/dialect/test_suite.py are collected there).
Excluded: classes whose __only_on__ (own or inherited) names no sqlite backend, and test functions
decorated only_on(...) naming no sqlite backend (never run on the SQLite runs).
Granularity: file::Class::test_name, every parameter variant of the test (the [..] part is not
resolved), class name matched with or without sqlalchemy's generated suffix (_sqlite+pysqlite_...,
class-level parametrization).

Usage:
  sqla_schema_tests.py --repo DIR --commit SHA [--commit SHA ...] [--ids IDS.json ...] [--out OUT.json]
  sqla_schema_tests.py --tree DIR [--ids ...] [--out ...]
IDS.json: a JSON object whose keys are test ids (e.g. a stored base_outcomes.json); the script reports
how many ids the patterns match.

Importable:  from sqla_schema_tests import in_set, load_patterns
"""
import argparse
import ast
import json
import os
import re
import subprocess
import sys

DEFINITION = (
    "A collected sqlalchemy test is in the set when the source that runs for it references the "
    "attached SQLite test schema: (A) an attribute or name test_schema / test_schema_2 "
    "(config.test_schema, testing.config.test_schema, ...), (S) a non-docstring string constant "
    "containing the word test_schema or test_schema_2, or (R) the requirement schemas / "
    "schema_reflection (decorator, combinations entry or __requires__). 'Source that runs for it' "
    "is the test function (decorators and body), the fixtures named in its arguments and the "
    "methods/functions it calls (self.X, cls.X, module-level names), transitively, and its class's "
    "set-up (class decorators, class-level assignments, define_tables/insert_data/setup_classes/"
    "setup_test and other set-up hooks, autouse fixtures), over its bases resolved by name; "
    "sqlalchemy.testing.suite classes collected in test/dialect/test_suite.py by star import. "
    "Excluded: classes or tests restricted by __only_on__ / only_on(...) to non-sqlite backends. "
    "Granularity file::Class::test_name: all parameter variants; class name with or without the "
    "generated suffix (_sqlite+pysqlite_..., class parametrization)."
)

SCOPE = ("test", "lib/sqlalchemy/testing")
HOOKS = {
    "define_tables", "define_temp_tables", "define_views", "define_reflected_tables",
    "insert_data", "setup_classes", "setup_mappers", "fixtures", "setup_test", "teardown_test",
    "setup_test_class", "teardown_test_class", "setup_class", "teardown_class", "setup_method",
    "teardown_method", "setUp", "tearDown", "setup_bind", "_setup_once_tables",
}
RE_WORD = re.compile(r"\btest_schema(_2)?\b")
SCHEMA_REQS = {"schemas", "schema_reflection"}


# ---------------------------------------------------------------- source access
def read_tree(path):
    files = {}
    for top in SCOPE:
        for dp, dn, fn in os.walk(os.path.join(path, top)):
            dn[:] = [d for d in dn if d != "__pycache__"]
            for f in fn:
                if f.endswith(".py"):
                    full = os.path.join(dp, f)
                    rel = os.path.relpath(full, path).replace(os.sep, "/")
                    with open(full, "rb") as fh:
                        files[rel] = fh.read()
    return files


def read_commit(repo, commit):
    names = subprocess.run(
        ["git", "-C", repo, "ls-tree", "-r", "--name-only", commit, "--", *SCOPE],
        check=True, capture_output=True, text=True).stdout.split("\n")
    names = [n for n in names if n.endswith(".py")]
    inp = "".join(f"{commit}:{n}\n" for n in names).encode()
    out = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input=inp,
                         check=True, capture_output=True).stdout
    files, pos = {}, 0
    for n in names:
        nl = out.index(b"\n", pos)
        header = out[pos:nl].split()
        size = int(header[2])
        files[n] = out[nl + 1: nl + 1 + size]
        pos = nl + 1 + size + 1
    return files


# ---------------------------------------------------------------- module index
def modname(path):
    p = path[:-3]
    if p.startswith("lib/"):
        p = p[4:]
    if p.endswith("/__init__"):
        p = p[: -len("/__init__")]
    return p.replace("/", ".")


class Mod:
    def __init__(self, path, src):
        self.path = path
        self.name = modname(path)
        self.is_pkg = path.endswith("__init__.py")
        try:
            self.tree = ast.parse(src)
        except SyntaxError:
            self.tree = ast.Module(body=[], type_ignores=[])
        self.classes, self.funcs, self.imports = {}, {}, []
        for node in self.tree.body:
            if isinstance(node, ast.ClassDef):
                self.classes[node.name] = node
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.funcs[node.name] = node
            elif isinstance(node, ast.ImportFrom):
                self.imports.append(node)

    def resolve_from(self, node):
        if node.level == 0:
            return node.module or ""
        base = self.name.split(".")
        if not self.is_pkg:
            base = base[:-1]
        if node.level > 1:
            base = base[: len(base) - (node.level - 1)]
        return ".".join(base + ([node.module] if node.module else []))


class Index:
    def __init__(self, files):
        self.mods = {}
        for p, s in files.items():
            m = Mod(p, s)
            self.mods[m.name] = m
        self.by_path = {m.path: m for m in self.mods.values()}
        self.global_classes = {}
        for m in self.mods.values():
            for c in m.classes:
                self.global_classes.setdefault(c, []).append(m)
        self._ns = {}

    def namespace(self, mod, _stack=()):
        """name -> (Mod, ClassDef) for classes visible at module level (defined or imported)."""
        if mod.name in self._ns:
            return self._ns[mod.name]
        if mod.name in _stack:
            return {}
        ns = {}
        for node in mod.imports:
            target = self.mods.get(mod.resolve_from(node))
            for a in node.names:
                if a.name == "*":
                    if target is not None:
                        for k, v in self.namespace(target, _stack + (mod.name,)).items():
                            if not k.startswith("_"):
                                ns.setdefault(k, v)
                elif target is not None:
                    tns = self.namespace(target, _stack + (mod.name,))
                    if a.name in tns:
                        ns[a.asname or a.name] = tns[a.name]
        for c, node in mod.classes.items():
            ns[c] = (mod, node)
        self._ns[mod.name] = ns
        return ns

    def resolve_base(self, mod, expr):
        name = None
        if isinstance(expr, ast.Name):
            name = expr.id
        elif isinstance(expr, ast.Attribute):
            name = expr.attr
        elif isinstance(expr, ast.Call):
            return []
        if name is None:
            return []
        ns = self.namespace(mod)
        if isinstance(expr, ast.Name) and name in ns:
            return [ns[name]]
        return [(m, m.classes[name]) for m in self.global_classes.get(name, [])]

    def mro(self, mod, cls):
        out, seen = [], set()

        def walk(m, c, depth):
            key = (m.path, c.name, c.lineno)
            if key in seen or depth > 40:
                return
            seen.add(key)
            out.append((m, c))
            for b in c.bases:
                for bm, bc in self.resolve_base(m, b):
                    walk(bm, bc, depth + 1)

        walk(mod, cls, 0)
        return out


# ---------------------------------------------------------------- hit detection
def _docstring_nodes(tree):
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            b = getattr(node, "body", None)
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) \
                    and isinstance(b[0].value.value, str):
                ids.add(id(b[0].value))
    return ids


_DOC_CACHE = {}


def docs_of(mod):
    if mod.path not in _DOC_CACHE:
        _DOC_CACHE[mod.path] = _docstring_nodes(mod.tree)
    return _DOC_CACHE[mod.path]


def _chain(expr):
    parts = []
    while isinstance(expr, ast.Attribute):
        parts.append(expr.attr)
        expr = expr.value
    if isinstance(expr, ast.Name):
        parts.append(expr.id)
    return list(reversed(parts))


def hits(mod, node, in_requires=False):
    """[(clause, line)] for references to the test schema inside node."""
    out, docs = [], docs_of(mod)
    for n in ast.walk(node):
        if isinstance(n, ast.Attribute):
            if n.attr in ("test_schema", "test_schema_2"):
                out.append(("A", n.lineno))
            elif n.attr in SCHEMA_REQS:
                ch = _chain(n)
                if any(p in ("requires", "requirements") for p in ch[:-1]):
                    out.append(("R", n.lineno))
        elif isinstance(n, ast.Name) and n.id in ("test_schema", "test_schema_2"):
            out.append(("A", n.lineno))
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs:
            if RE_WORD.search(n.value):
                out.append(("S", n.lineno))
            elif in_requires and n.value in SCHEMA_REQS:
                out.append(("R", n.lineno))
    return out


def _is_fixture(fn):
    for d in fn.decorator_list:
        target = d.func if isinstance(d, ast.Call) else d
        ch = _chain(target)
        if ch and ch[-1] == "fixture":
            return True, isinstance(d, ast.Call) and any(
                k.arg == "autouse" and isinstance(k.value, ast.Constant) and k.value.value
                for k in d.keywords)
    return False, False


def _only_on_non_sqlite(value):
    """True if an __only_on__ / only_on(...) argument names backends and none is sqlite."""
    strs = [n.value for n in ast.walk(value) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    if not strs:
        return False
    return not any("sqlite" in s for s in strs)


def _fn_excluded(fn):
    for d in fn.decorator_list:
        if isinstance(d, ast.Call):
            ch = _chain(d.func)
            if ch and ch[-1] == "only_on" and d.args and _only_on_non_sqlite(d.args[0]):
                return True
    return False


def _calls(fn):
    """names called as self.X / cls.X, and bare names (module-level helpers)."""
    attrs, names = set(), set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in ("self", "cls"):
            attrs.add(n.attr)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            names.add(n.func.id)
    return attrs, names


def _argnames(fn):
    a = fn.args
    return [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs if x.arg not in ("self", "cls")]


# ---------------------------------------------------------------- analysis
def analyse(files):
    idx = Index(files)
    patterns = {}  # pattern -> list of "clause file:line"
    for mod in sorted(idx.mods.values(), key=lambda m: m.path):
        p = mod.path
        if not (p.startswith("test/") and os.path.basename(p).startswith("test_")):
            continue
        ns = idx.namespace(mod)
        # module-level functions are not collected (plugin/pytestplugin.py pytest_pycollect_makeitem)
        for cname, (cmod, cls) in sorted(ns.items()):
            if cname.startswith("_"):
                continue
            mro = idx.mro(cmod, cls)
            # want_class (plugin/plugin_base.py): subclasses of fixtures.TestBase, name not "_..."
            if not any(c.name == "TestBase" for _, c in mro):
                continue
            members, class_level = {}, []
            for m, c in mro:
                for d in c.decorator_list:
                    class_level.append((m, d, False))
                for node in c.body:
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        members.setdefault(node.name, (m, node))
                    elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                        tgts = node.targets if isinstance(node, ast.Assign) else [node.target]
                        tnames = [t.id for t in tgts if isinstance(t, ast.Name)]
                        class_level.append((m, node, "__requires__" in tnames))
            # __only_on__ is resolved by the most-derived definition only
            excluded = _most_derived_only_on(mro)
            if excluded:
                continue
            setup_hits = []
            for m, node, inreq in class_level:
                setup_hits += [(c, m.path, l) for c, l in hits(m, node, in_requires=inreq)]
            setup_fns = [(n, v) for n, v in members.items()
                         if n in HOOKS or _is_fixture(v[1])[1]]
            seen = set()
            for n, (m, fn) in setup_fns:
                setup_hits += _walk_fn(idx, m, fn, members, seen)
            for tname, (m, fn) in sorted(members.items()):
                # want_method: name starts with "test_"; fixtures are not tests
                if not tname.startswith("test_") or _is_fixture(fn)[0]:
                    continue
                if _fn_excluded(fn):
                    continue
                h = list(setup_hits) + _walk_fn(idx, m, fn, members, set())
                if h:
                    patterns[f"{p}::{cname}::{tname}"] = sorted(
                        {f"{c} {fp}:{l}" for c, fp, l in h})
    return patterns


def _most_derived_only_on(mro):
    for m, c in mro:
        for node in c.body:
            if isinstance(node, ast.Assign) and any(
                    isinstance(t, ast.Name) and t.id == "__only_on__" for t in node.targets):
                return _only_on_non_sqlite(node.value)
    return False


def _walk_fn(idx, mod, fn, members, seen):
    """hits in fn plus its fixtures (by argument name) and called helpers, transitively."""
    out, stack = [], [(mod, fn)]
    while stack:
        m, f = stack.pop()
        key = (m.path, f.lineno, f.name)
        if key in seen:
            continue
        seen.add(key)
        out += [(c, m.path, l) for c, l in hits(m, f)]
        attrs, names = _calls(f)
        for a in list(attrs) + _argnames(f):
            if a in members:
                stack.append(members[a])
        for n in names | set(_argnames(f)):
            if n in m.funcs:
                stack.append((m, m.funcs[n]))
    return out


# ---------------------------------------------------------------- matching
_PARAM = re.compile(r"\[.*\]$")


def _split(test_id):
    parts = test_id.split("::")
    if parts:
        parts[-1] = _PARAM.sub("", parts[-1])
    return parts


def load_patterns(path, key="patterns"):
    with open(path) as fh:
        return json.load(fh)[key]


def compile_patterns(patterns):
    """{(file, n_parts): {...}} for fast lookup."""
    by_file = {}
    for pat in patterns:
        parts = pat.split("::")
        by_file.setdefault(parts[0], []).append(parts)
    return by_file


def in_set(test_id, patterns):
    """True if test_id is selected by patterns (a list of pattern strings or compile_patterns())."""
    by_file = patterns if isinstance(patterns, dict) else compile_patterns(patterns)
    parts = _split(test_id)
    for pat in by_file.get(parts[0], ()):
        if len(pat) != len(parts):
            continue
        if len(pat) == 2:
            if pat[1] == parts[1]:
                return True
            continue
        pc, ic = pat[1], parts[1]
        if not (ic == pc or ic.startswith(pc + "_")):
            continue
        if pat[2] == "*" or pat[2] == parts[2]:
            return True
    return False


def class_collisions(patterns, files_classes):
    """patterns whose Class prefix also prefixes another real class of the same file."""
    out = []
    for pat in patterns:
        parts = pat.split("::")
        if len(parts) != 3:
            continue
        for other in files_classes.get(parts[0], ()):
            if other != parts[1] and other.startswith(parts[1] + "_"):
                out.append((pat, other))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo")
    ap.add_argument("--commit", action="append", default=[])
    ap.add_argument("--tree")
    ap.add_argument("--ids", action="append", default=[])
    ap.add_argument("--out")
    a = ap.parse_args()
    runs = []
    if a.tree:
        runs.append(("tree:" + a.tree, read_tree(a.tree)))
    for c in a.commit:
        runs.append((c, None))
    result = {"definition": DEFINITION, "runs": []}
    union = {}
    for label, files in runs:
        if files is None:
            files = read_commit(a.repo, label)
        pats = analyse(files)
        idx = Index(files)
        fc = {}
        for m in idx.mods.values():
            if m.path.startswith("test/"):
                fc[m.path] = list(idx.namespace(m))
        coll = class_collisions(pats, fc)
        result["runs"].append({"commit": label, "n_patterns": len(pats),
                               "collisions": coll, "patterns": sorted(pats),
                               "sources": pats})
        for k, v in pats.items():
            union.setdefault(k, v)
        print(f"{label}: {len(pats)} patterns, {len(coll)} class-prefix collisions", file=sys.stderr)
    result["commit"] = result["runs"][0]["commit"]
    result["patterns"] = result["runs"][0]["patterns"]
    result["union_patterns"] = sorted(union)
    if a.ids:
        cp = compile_patterns(result["union_patterns"])
        c0 = compile_patterns(result["patterns"])
        result["id_counts"] = {}
        for f in a.ids:
            with open(f) as fh:
                keys = [k for k in json.load(fh) if not k.startswith("__")]
            result["id_counts"][f] = {"ids": len(keys),
                                      "matched_first": sum(in_set(k, c0) for k in keys),
                                      "matched_union": sum(in_set(k, cp) for k in keys)}
            print(f, result["id_counts"][f], file=sys.stderr)
    js = json.dumps(result, indent=1, sort_keys=False)
    if a.out:
        with open(a.out, "w") as fh:
            fh.write(js + "\n")
    else:
        print(js)


if __name__ == "__main__":
    main()
