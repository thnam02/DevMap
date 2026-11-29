"""Search every finished B1 pair-scenario and B1b instance for the pattern behind the pydata__xarray-4758 miss:
a test file T that does not itself name a name the change removes, but imports (explicitly, or implicitly: its
package __init__.py files and conftest.py files) a test-side module M that does. Also the pattern behind
pydata__xarray-4911: a changed module-level value that code in the changed files puts into a __doc__ at import.
Read-only: git objects through a temporary index, saved outcomes, saved selections. Output: JSON lines."""
import ast, glob, json, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.expanduser("~/proviso-dev/research/v2"))
import pipeline as PL  # noqa: E402
import b1  # noqa: E402
from dc_engine import impact as I  # noqa: E402

WORK = PL.BASE_WORK
OUT = sys.argv[1]


class Repo:
    def __init__(self, path):
        self.path = path
        self.p = subprocess.Popen(["git", "-C", path, "cat-file", "--batch"], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE)

    def blob(self, spec):
        self.p.stdin.write((spec + "\n").encode()); self.p.stdin.flush()
        head = self.p.stdout.readline().decode().split()
        if len(head) < 3 or head[1] == "missing":
            return None
        n = int(head[2]); data = self.p.stdout.read(n); self.p.stdout.read(1)
        return data.decode("utf-8", "replace")

    def git(self, *a, inp=None, env=None):
        return subprocess.run(["git", "-C", self.path, *a], input=inp, capture_output=True, text=True,
                              env={**os.environ, **(env or {})})


def tree_files(repo, rev=None, index=None):
    """{path: blob sha} of a commit, or of a temporary index."""
    if index:
        out = repo.git("ls-files", "-s", env={"GIT_INDEX_FILE": index}).stdout
        return {l.split("\t", 1)[1]: l.split()[1] for l in out.splitlines() if "\t" in l}
    out = repo.git("ls-tree", "-r", rev).stdout
    return {l.split("\t", 1)[1]: l.split()[2] for l in out.splitlines() if "\t" in l}


def parse(src):
    try:
        return ast.parse(src)
    except (SyntaxError, ValueError, TypeError):
        return None


def defined(src):
    """Module-level names a module defines (def, class, assignment targets, import aliases)."""
    t = parse(src) if src is not None else None
    out = set()
    if t is None:
        return out
    for node in t.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.add(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
            for tg in (node.targets if isinstance(node, ast.Assign) else [node.target]):
                for n in ast.walk(tg):
                    if isinstance(n, ast.Name):
                        out.add(n.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                out.add((a.asname or a.name).split(".")[0])
        elif isinstance(node, (ast.If, ast.Try)):
            for sub in ast.walk(node):
                if isinstance(sub, (ast.FunctionDef, ast.ClassDef)):
                    out.add(sub.name)
                elif isinstance(sub, ast.Assign):
                    for tg in sub.targets:
                        if isinstance(tg, ast.Name):
                            out.add(tg.id)
                elif isinstance(sub, (ast.Import, ast.ImportFrom)):
                    for a in sub.names:
                        out.add((a.asname or a.name).split(".")[0])
    return out


def names_in(src):
    """The tool's test-name rule reads these (impact._file_names_uncached): identifiers, attributes, identifier strings."""
    t = parse(src) if src is not None else None
    out = set()
    if t is None:
        return out
    for sub in ast.walk(t):
        if isinstance(sub, ast.Name):
            out.add(sub.id)
        elif isinstance(sub, ast.Attribute):
            out.add(sub.attr)
        elif isinstance(sub, ast.Constant) and isinstance(sub.value, str) and sub.value.isidentifier():
            out.add(sub.value)
        elif isinstance(sub, ast.alias):
            out.add(sub.name.split(".")[-1]); out.add(sub.asname or sub.name.split(".")[0])
    return out


def module_map(files):
    m = {}
    for f in files:
        if not f.endswith(".py"):
            continue
        mod = f[:-3].replace("/", ".")
        if mod.endswith(".__init__"):
            mod = mod[:-9]
        for pre in ("src.", "lib."):
            if mod.startswith(pre):
                m.setdefault(mod[len(pre):], f)
        m.setdefault(mod, f)
    return m


def imports_of(path, src, mods):
    """Repository files a module imports at module level (resolved; relative imports too)."""
    t = parse(src) if src is not None else None
    out = set()
    if t is None:
        return out
    pkg = path[:-3].replace("/", ".").rsplit(".", 1)[0] if "/" in path else ""
    if path.endswith("__init__.py"):
        pkg = path[:-12].replace("/", ".")
    for node in ast.walk(t):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            continue
        cands = []
        if isinstance(node, ast.Import):
            cands = [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                parts = pkg.split(".") if pkg else []
                parts = parts[: len(parts) - (node.level - 1)] if node.level > 1 else parts
                base = ".".join(parts + ([base] if base else []))
            cands = [base] + [f"{base}.{a.name}" if base else a.name for a in node.names]
        for c in cands:
            while c:
                if c in mods:
                    out.add(mods[c]); break
                c = c.rsplit(".", 1)[0] if "." in c else ""
    return out


def imported_removed(path, src, mods, removed_by_file):
    """Removed names this module takes from the changed module itself: `from <mod> import <name>` (anywhere at
    module level, also inside try/if), or `<alias>.<name>` where <alias> is the changed module imported."""
    t = parse(src) if src is not None else None
    out = set()
    if t is None:
        return out
    pkg = path[:-3].replace("/", ".").rsplit(".", 1)[0] if "/" in path else ""
    if path.endswith("__init__.py"):
        pkg = path[:-12].replace("/", ".")
    aliases = {}

    def resolve(base, level):
        if level:
            parts = pkg.split(".") if pkg else []
            parts = parts[: len(parts) - (level - 1)] if level > 1 else parts
            base = ".".join(parts + ([base] if base else []))
        return base

    for node in ast.walk(t):
        if isinstance(node, ast.ImportFrom):
            base = resolve(node.module or "", node.level)
            f = mods.get(base)
            for a in node.names:
                if f in removed_by_file and a.name in removed_by_file[f]:
                    out.add((f, a.name))
                sub = mods.get(f"{base}.{a.name}" if base else a.name)
                if sub in removed_by_file:
                    aliases[a.asname or a.name] = sub
        elif isinstance(node, ast.Import):
            for a in node.names:
                f = mods.get(a.name)
                if f in removed_by_file:
                    aliases[a.asname or a.name] = f
    for node in ast.walk(t):
        if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in aliases:
            f = aliases[node.value.id]
            if node.attr in removed_by_file[f]:
                out.add((f, node.attr))
    return out


def implicit(path, files):
    """Package __init__.py files and conftest.py files pytest imports before a test file."""
    out, d = set(), os.path.dirname(path)
    while True:
        for nm in ("__init__.py", "conftest.py"):
            p = f"{d}/{nm}" if d else nm
            if p in files and p != path:
                out.add(p)
        if not d:
            break
        d = os.path.dirname(d)
    return out


def doc_pattern(old_src, changed_names):
    """Changed module-level names that code of this file puts into a __doc__ (directly or through a local)."""
    t = parse(old_src) if old_src is not None else None
    hits = set()
    if t is None:
        return hits
    for fn in ast.walk(t):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        sets_doc = any(isinstance(n, ast.Attribute) and n.attr == "__doc__" and isinstance(n.ctx, ast.Store)
                       for n in ast.walk(fn))
        if sets_doc:
            used = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)}
            hits |= used & changed_names
    return hits


def selected_of(d, which, rescore_rec):
    p = os.path.join(d, f"{which}_selections.json")
    if os.path.exists(p):
        try:
            s = json.load(open(p))
            v = s.get("proviso", s.get("tools", {}).get("proviso") if isinstance(s.get("tools"), dict) else None)
            if v is not None or "proviso" in s:
                return (None if v is None else set(v)), f"{which}_selections.json"
        except ValueError:
            pass
    if rescore_rec and which in rescore_rec and "sel" in rescore_rec[which]:
        v = rescore_rec[which]["sel"]
        return (None if v is None else set(v)), "rescore v232k (offline v2.3.2)"
    return "unknown", None


def is_sel(sel, T):
    if sel is None:
        return True   # full suite
    if sel == "unknown":
        return None
    return any(n == T or n.startswith(T + "::") for n in sel)


def check(kind, project, item, sc, repo, old_files, read_old, new_src_of, changed_src, truth, outcomes_base, sel,
          sel_src, missed, edited, out):
    removed, changed_names, removed_by_file = {}, set(), {}
    for f in changed_src:
        o = read_old(f)
        n = new_src_of(f)
        rem = defined(o) - defined(n) if o is not None else set()
        for x in rem:
            removed.setdefault(x, f)
        if rem:
            removed_by_file[f] = rem
        changed_names |= defined(o) | defined(n)
    test_files = sorted({k.split("::", 1)[0] for k in outcomes_base} - set(edited))
    mods = module_map(old_files)
    cache = {}

    def src(p):
        if p not in cache:
            cache[p] = read_old(p)
        return cache[p]

    rec = {"kind": kind, "project": project, "item": item, "scenario": sc, "removed": sorted(removed),
           "sel_source": sel_src, "hits": [], "doc": []}
    if removed:
        rem = set(removed)
        for T in test_files:
            if not T.endswith(".py") or T not in old_files:
                continue
            st = src(T)
            if names_in(st) & rem or imported_removed(T, st, mods, removed_by_file):
                continue  # the test-name rule sees it in T itself
            seen, frontier, via = set(), set(imports_of(T, st, mods)) | implicit(T, old_files), {}
            for p in frontier:
                via[p] = [T, p]
            for _ in range(4):
                nxt = set()
                for M in frontier:
                    if M in seen or not I._is_test_path(M):
                        continue
                    seen.add(M)
                    for p in imports_of(M, src(M), mods) | implicit(M, old_files):
                        if p not in seen and p not in via:
                            via[p] = via[M] + [p]
                        nxt.add(p)
                frontier = nxt - seen
            for M in sorted(seen):
                hit = {nm for _, nm in imported_removed(M, src(M), mods, removed_by_file)}
                if hit:
                    fails = T in truth or any(t.startswith(T + "::") for t in truth)
                    rec["hits"].append({"test_file": T, "via": via[M], "names": sorted(hit)[:5],
                                        "test_file_fails": fails, "selected": is_sel(sel, T),
                                        "in_missed": any(m == T or m.startswith(T + "::") for m in missed)})
                    break
    for f in changed_src:
        h = doc_pattern(read_old(f), changed_names)
        o, n = read_old(f), new_src_of(f)
        # only module-level values whose definition text changed
        ch = set()
        for x in h:
            def text(s):
                t = parse(s) if s is not None else None
                for node in (t.body if t else []):
                    if isinstance(node, ast.Assign) and any(isinstance(g, ast.Name) and g.id == x for g in node.targets):
                        return ast.dump(node.value)
                return None
            if text(o) != text(n):
                ch.add(x)
        for x in sorted(ch):
            doc_tests = [t for t in truth if t.split("::", 1)[0].endswith(".py")]
            rec["doc"].append({"file": f, "value": x, "failing_tests": len(truth),
                               "missed": [m for m in missed][:5]})
    out.write(json.dumps(rec) + "\n"); out.flush()


def jl(p):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return None


def missed_of(tools):
    t = tools or {}
    v = (t.get("proviso-v2.3.2") or t.get("proviso") or {}).get("missed") or "[]"
    try:
        return ast.literal_eval(v) if isinstance(v, str) else list(v)
    except (ValueError, SyntaxError):
        return []


def run_b1(out):
    for name in sorted(b1.PROJECTS):
        b1.use(name)
        rows = [r for r in b1.rows(name).values() if r.get("status") == "ok"]
        if not rows:
            continue
        repo = Repo(PL.src_repo())
        for r in rows:
            d = os.path.join(PL.WORK, "b1", r["id"][:12])
            base = jl(os.path.join(d, "base_outcomes.json")) or {}
            files = tree_files(repo, r["parent"])
            resc = jl(os.path.join(PL.WORK, "rescore", "v232k", f"{r['id'][:12]}.json"))
            diff_files = repo.git("diff", "--name-only", r["parent"], r["id"]).stdout.split()
            for sc in ("S", "F"):
                s = r.get(sc) or {}
                if not s or "tools" not in s:
                    continue
                changed = [f for f in diff_files if f.endswith(".py") and not I._is_test_path(f)]
                edited = [f for f in diff_files if I._is_test_path(f)]
                sel, src_ = selected_of(d, sc, resc)
                check("b1", name, r["id"][:12], sc, repo, files, lambda p, c=r["parent"]: repo.blob(f"{c}:{p}"),
                      lambda p, c=r["id"]: repo.blob(f"{c}:{p}"), changed, set(s.get("failing") or []), base, sel,
                      src_, missed_of(s.get("tools")), edited if sc == "F" else [], out)


def run_b1b(out):
    import b1b as B
    import swe_probe as P
    meta = P.load_instances()
    rows = [r for r in B.rows().values() if r.get("status") == "ok" and "tools" in (r.get("R") or {})]
    repos = {}
    for r in sorted(rows, key=lambda r: r["id"]):
        x = meta[r["id"]]
        repo = repos.setdefault(r["repo"], Repo(P.repo_clone(r["repo"])))
        d = os.path.join(WORK, f"b1b-{r['repo']}", "b1b", r["id"])
        base = jl(os.path.join(d, "base_outcomes.json")) or {}
        with tempfile.TemporaryDirectory() as td:
            idx_f, idx_r = os.path.join(td, "F"), os.path.join(td, "R")
            fix = B.source_part(x["patch"])
            for idx, parts in ((idx_f, ("test_patch", "patch")), (idx_r, ("test_patch", "patch", "-fix"))):
                repo.git("read-tree", x["base_commit"], env={"GIT_INDEX_FILE": idx})
                for what in parts:
                    if what == "-fix":
                        repo.git("apply", "--cached", "-R", "-", inp=fix if fix.endswith("\n") else fix + "\n",
                                 env={"GIT_INDEX_FILE": idx})
                    elif x.get(what):
                        repo.git("apply", "--cached", "-", inp=x[what] if x[what].endswith("\n") else x[what] + "\n",
                                 env={"GIT_INDEX_FILE": idx})
            fF, fR = tree_files(repo, index=idx_f), tree_files(repo, index=idx_r)
        changed = [f for f in (r["R"].get("changed") or []) if f.endswith(".py") and not I._is_test_path(f)]
        resc = jl(os.path.join(P.WORK, "rescore", "v232k", f"{r['id']}.json"))
        sel, src_ = selected_of(d, "R", resc)
        check("b1b", r["repo"], r["id"], "R", repo, set(fF), lambda p: repo.blob(fF[p]) if p in fF else None,
              lambda p: repo.blob(fR[p]) if p in fR else None, changed, set(r["R"].get("failing") or []), base, sel,
              src_, missed_of(r["R"].get("tools")), [], out)


with open(OUT, "a" if "--b1-only" in sys.argv else "w") as out:
    if "--b1-only" not in sys.argv:
        run_b1b(out)
    run_b1(out)
print("done", OUT)
