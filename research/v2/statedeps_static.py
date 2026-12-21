"""statedeps_static.py (PLAN.md 12a, V2): what the changed functions, and the package functions they call, can write,
read from byte-code at the base commit. Runs under the project's own Python (the one the recording ran, 3.12+), stdlib
only, without importing the package:

  python statedeps_static.py TREE PKG FILE:FIRSTLINE [...]   -> JSON on stdout

Output: {"globals": [[MOD, NAME]], "attrs": [NAME], "caches": [CACHE_KEY], "files": bool, "functions": N,
         "unresolved_changed": [...]}
Rules (PLAN.md 12a): calls followed when they name a package function or class directly (a global of the same module,
a name imported from a package module, `module.name` on an imported package module) or a method of the same class
(`self.name`); a class stands for its __init__/__new__/__call__. Targets: STORE_GLOBAL/DELETE_GLOBAL, STORE_ATTR/
DELETE_ATTR, item stores/deletes and mutating method calls on an object reached from a global or attribute, lru_cache'd
functions of the closure, and a flag for file-writing calls.
"""
import ast
import dis
import json
import os
import sys
import types

MUT = {"append", "extend", "insert", "add", "update", "setdefault", "pop", "popitem", "remove", "discard", "clear",
       "register", "__setitem__"}
FILEW = {"open", "write", "write_text", "write_bytes", "dump", "mkdir", "makedirs", "copy", "copyfile", "copy2",
         "copytree", "move", "rename", "replace", "save"}
BOUNDARY = {"POP_TOP", "RETURN_VALUE", "RETURN_CONST", "STORE_FAST", "STORE_NAME", "STORE_GLOBAL", "STORE_ATTR",
            "STORE_SUBSCR", "DELETE_SUBSCR", "STORE_DEREF", "JUMP_FORWARD", "JUMP_BACKWARD", "POP_JUMP_IF_FALSE",
            "POP_JUMP_IF_TRUE"}


def modname(rel):
    m = rel[:-3].replace(os.sep, ".")
    return m[:-9] if m.endswith(".__init__") else m


def codes_of(code, out, qual_cls=None):
    out.append(code)
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            codes_of(c, out)


def main():
    tree, pkg, changed = sys.argv[1], sys.argv[2], sys.argv[3:]
    root = os.path.join(tree, pkg)
    by_loc, by_mod_name, mods, imports, cached = {}, {}, {}, {}, {}
    pkg_top = pkg.split(os.sep)[-1] if pkg else ""
    for d, _, fs in os.walk(root):
        for f in fs:
            if not f.endswith(".py"):
                continue
            p = os.path.join(d, f)
            rel = os.path.relpath(p, tree)
            mod = modname(rel)
            try:
                src = open(p, encoding="utf-8", errors="replace").read()
                top = compile(src, p, "exec")
                tr = ast.parse(src)
            except Exception:  # noqa: BLE001  (a file that does not compile under this Python)
                continue
            mods[mod] = rel
            allc = []
            codes_of(top, allc)
            for c in allc:
                if c is top:
                    continue
                by_loc[(rel, c.co_firstlineno)] = (mod, c)
                by_mod_name.setdefault((mod, c.co_qualname), []).append(c)
            imp = imports.setdefault(mod, {})
            pkgparts = mod.split(".") if rel.endswith("__init__.py") else mod.split(".")[:-1]
            for node in ast.walk(tr):
                if isinstance(node, ast.ImportFrom):
                    if node.level:
                        base = ".".join(pkgparts[:len(pkgparts) - node.level + 1])
                        src_mod = base + ("." + node.module if node.module else "")
                    else:
                        src_mod = node.module or ""
                    for a in node.names:
                        imp[a.asname or a.name] = ("from", src_mod, a.name)
                elif isinstance(node, ast.Import):
                    for a in node.names:
                        if a.asname:
                            imp[a.asname] = ("mod", a.name)
                        else:
                            imp[a.name.split(".")[0]] = ("mod", a.name.split(".")[0])
                elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for dec in node.decorator_list:
                        x = dec.func if isinstance(dec, ast.Call) else dec
                        nm = x.attr if isinstance(x, ast.Attribute) else getattr(x, "id", "")
                        if nm in ("lru_cache", "cache"):
                            cached[(rel, node.lineno if not node.decorator_list else node.decorator_list[0].lineno)] = True
                            cached[(rel, node.lineno)] = True

    def resolve(mod, name):
        """Code objects for a package function or class named `name` in module `mod` (following one re-export)."""
        quals = lambda n: (n, n + ".__init__", n + ".__new__", n + ".__call__")
        got = [(mod, c) for q in quals(name) for c in by_mod_name.get((mod, q), [])]
        if not got:
            x = imports.get(mod, {}).get(name)
            if x and x[0] == "from" and x[1] in mods and x[1] != mod:
                got = [(x[1], c) for q in quals(x[2]) for c in by_mod_name.get((x[1], q), [])]
        return got

    work, seen, unresolved = [], set(), []
    for c in changed:
        f, line = c.rsplit(":", 1)
        got = by_loc.get((f, int(line)))
        if got is None:
            unresolved.append(c)
        else:
            work.append(got)
    G, A, C, files = set(), set(), set(), False
    while work:
        mod, code = work.pop()
        if id(code) in seen:
            continue
        seen.add(id(code))
        rel = mods.get(mod)
        if rel and cached.get((rel, code.co_firstlineno)):
            C.add(f"cache:{mod}:{code.co_qualname}")
        for c in code.co_consts:
            if isinstance(c, types.CodeType):
                work.append((mod, c))
        cls = code.co_qualname.rsplit(".", 1)[0] if "." in code.co_qualname else None
        ins = list(dis.get_instructions(code))
        stmt = []   # (kind, name) of global / attribute loads since the last statement boundary
        for i, x in enumerate(ins):
            op, arg = x.opname, x.argval
            prev = ins[i - 1] if i else None
            if op in ("LOAD_GLOBAL", "LOAD_NAME"):
                stmt.append(("g", arg))
                if arg in FILEW:
                    files = True
                work += resolve(mod, arg)
            elif op == "LOAD_ATTR":
                if arg in FILEW:
                    files = True
                if arg in MUT and prev is not None:
                    if prev.opname in ("LOAD_GLOBAL", "LOAD_NAME"):
                        G.add((mod, prev.argval))
                    elif prev.opname == "LOAD_ATTR":
                        A.add(prev.argval)
                if prev is not None and prev.opname in ("LOAD_GLOBAL", "LOAD_NAME"):
                    imp = imports.get(mod, {}).get(prev.argval)
                    if imp:
                        target = imp[1] if imp[0] == "mod" else (imp[1] + "." + imp[2])
                        if target in mods:
                            work += resolve(target, arg)
                if prev is not None and prev.opname in ("LOAD_FAST", "LOAD_DEREF") and prev.argval == "self" and cls:
                    for q in (f"{cls}.{arg}",):
                        work += [(mod, c) for c in by_mod_name.get((mod, q), [])]
                stmt.append(("a", arg))
            elif op in ("STORE_GLOBAL", "DELETE_GLOBAL"):
                G.add((mod, arg))
            elif op in ("STORE_ATTR", "DELETE_ATTR"):
                A.add(arg)
            elif op in ("STORE_SUBSCR", "DELETE_SUBSCR"):
                for k, n in stmt:
                    (G.add((mod, n)) if k == "g" else A.add(n))
            if op in BOUNDARY:
                stmt = []
    json.dump({"globals": sorted(G), "attrs": sorted(A), "caches": sorted(C), "files": files, "functions": len(seen),
               "unresolved_changed": unresolved}, sys.stdout)


if __name__ == "__main__":
    main()
