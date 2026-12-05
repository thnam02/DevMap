"""(2026-12-05, user) Read-only: ValueRTS's dunder blind spot (importstate.py line 601: module-level names __x__ are not
compared) over the stored pairs of B1, B1b and the held-out projects.

  python dunder_gap.py scan      # every ok pair: the module-level dunder values its source change changes (AST, git
                                 # only), its failing tests and whether ValueRTS missed them -> results/dunder_scan.json
  python dunder_gap.py tests     # per project: test functions whose source names __version__ or __all__
                                 # -> results/dunder_tests.json
  python dunder_gap.py links [PAIR...]   # pairs with failing tests: ValueRTS v2.5.1's selection on the stored map,
                                 # full change (each part off) and dunder-only change -> results/dunder_links.json
Nothing stored is changed; no test is run (selection only, on scratch trees)."""
import ast
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
RES = os.environ.get("RESCORE_RESULTS", os.path.join(HERE, "results"))
TEST_RX = re.compile(r"(^|/)(tests?|testing)/|(^|/)test_[^/]*\.py$|_test\.py$|(^|/)conftest\.py$")
DUNDER = re.compile(r"^__\w+__$")


def git(repo, *a, inp=None):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, errors="replace", input=inp).stdout


def module_statements(body):
    """Module-level statements, including those inside module-level if/try/with blocks (not inside def/class)."""
    for n in body:
        if isinstance(n, (ast.If, ast.Try, ast.With)) or type(n).__name__ == "TryStar":
            for part in ("body", "orelse", "finalbody"):
                yield from module_statements(getattr(n, part, []) or [])
            for h in getattr(n, "handlers", []) or []:
                yield from module_statements(h.body)
        else:
            yield n


def dunder_bindings(src):
    """{dunder name: [ast.dump of every module-level statement binding or mutating it]}; None if unparsable."""
    try:
        tree = ast.parse(src)
    except (SyntaxError, ValueError):
        return None
    out = {}
    for n in module_statements(tree.body):
        for nm in binding_names(n):
            if DUNDER.match(nm):
                out.setdefault(nm, []).append(ast.dump(n))
    return out


def binding_names(n):
    """The module-level names statement n binds or mutates."""
    names = set()
    if True:
        if isinstance(n, ast.Assign):
            for t in n.targets:
                for x in ast.walk(t):
                    if isinstance(x, ast.Name):
                        names.add(x.id)
        elif isinstance(n, (ast.AnnAssign, ast.AugAssign)) and isinstance(n.target, ast.Name):
            names.add(n.target.id)
        elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute) \
                and isinstance(n.value.func.value, ast.Name):   # __all__.extend([...]) / __all__.append(...)
            names.add(n.value.func.value.id)
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(n.name)    # module-level def __getattr__ / __dir__
    return names


def changed_dunders(old, new):
    a, b = dunder_bindings(old or ""), dunder_bindings(new or "")
    if a is None or b is None:
        return None
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


def pairs():
    """(kind, project, row, repo, [(path, old_src, new_src)]) for every ok row."""
    sys.path.insert(0, HERE)
    import pipeline as PL
    for f in sorted(glob.glob(os.path.join(RES, "b1", "*", "rows.w*.jsonl"))):
        p = f.split("/")[-2]
        try:
            import b1
            b1.use(p)
            repo = PL.src_repo()
        except Exception as e:  # noqa: BLE001
            yield ("b1", p, {"error": repr(e)[:200]}, None, None)
            continue
        for l in open(f):
            r = json.loads(l)
            if r.get("status") != "ok" or not r.get("parent"):
                continue
            yield ("b1", p, r, repo, list(changes(repo, r["parent"], r["id"])))
    hb = sorted(glob.glob(os.path.join(RES, "heldout", "b1", "*", "rows.w*.jsonl")))
    for f in hb:
        p = f.split("/")[-2]
        repo = os.path.join(W, "heldout", p, "repo")
        for l in open(f):
            r = json.loads(l)
            if r.get("status") != "ok" or not r.get("parent"):
                continue
            yield ("heldout", p, r, repo, list(changes(repo, r["parent"], r["id"])))
    inst = {}
    for l in open(os.path.join(W, "swe", "instances.jsonl")):
        x = json.loads(l)
        inst[x["instance_id"]] = x
    import b1b
    for f in sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))):
        for l in open(f):
            r = json.loads(l)
            if r.get("status") != "ok":
                continue
            x = inst.get(r["id"])
            repo = os.path.join(W, "swe", "repos", r["repo"])
            yield ("b1b", r["repo"], r, repo, list(b1b_changes(repo, x, b1b.source_part(x["patch"]))))


def changes(repo, p, c):
    for path in git(repo, "diff", "--name-only", p, c).split():
        if path.endswith(".py") and not TEST_RX.search(path):
            yield path, git(repo, "show", f"{p}:{path}") or None, git(repo, "show", f"{c}:{path}") or None


def b1b_changes(repo, x, fix):
    """B1b's change is the reversal of the fix's source part on F: old = the fixed source, new = the base commit's."""
    paths = re.findall(r"^diff --git a/(\S+) b/", fix, re.M)
    for path in paths:
        if not path.endswith(".py") or TEST_RX.search(path):
            continue
        base = git(repo, "show", f"{x['base_commit']}:{path}") or None
        with tempfile.TemporaryDirectory() as t:
            fp = os.path.join(t, path)
            os.makedirs(os.path.dirname(fp), exist_ok=True)
            if base is not None:
                open(fp, "w").write(base)
            subprocess.run(["git", "apply", f"--include={path}", "-"], cwd=t, input=fix, capture_output=True, text=True)
            fixed = open(fp).read() if os.path.exists(fp) else None
        yield path, fixed, base


def scan():
    out = []
    n = {}
    for kind, p, r, repo, ch in pairs():
        if "error" in r:
            out.append({"kind": kind, "project": p, "error": r["error"]})
            continue
        n[(kind, p)] = n.get((kind, p), 0) + 1
        hits = []
        for path, old, new in ch:
            names = changed_dunders(old, new)
            if names is None:
                hits.append({"file": path, "unparsable": True})
            elif names:
                hits.append({"file": path, "names": names, "new_file": old is None, "deleted_file": new is None})
        if not any(h.get("names") for h in hits):
            continue
        scs = {}
        for sc in ("S", "F", "R"):
            s = r.get(sc)
            if not isinstance(s, dict) or "tools" not in s:
                continue
            pv = s["tools"].get("proviso") or {}
            scs[sc] = {"failing": s.get("failing") or [], "proviso_missed": pv.get("missed") or [],
                       "proviso_selected": pv.get("selected"), "import_state_changed": pv.get("import_state_changed"),
                       "changed_functions": pv.get("changed_functions"),
                       "missed_by": {t: sorted(k for k, v in s["tools"].items() if isinstance(v, dict) and t in (v.get("missed") or []))
                                     for t in (s.get("failing") or [])}}
        out.append({"kind": kind, "project": p, "id": r["id"], "rank": r.get("rank"), "parent": r.get("parent"),
                    "dunder_changes": [h for h in hits if h.get("names")], "scenarios": scs})
    json.dump({"pairs_scanned": {f"{k}:{p}": v for (k, p), v in sorted(n.items())}, "dunder_pairs": out},
              open(os.path.join(RES, "dunder_scan.json"), "w"), indent=1)
    print(len(out), "pairs with a changed module-level dunder value of", sum(n.values()), "scanned")


def tests():
    sys.path.insert(0, HERE)
    import pipeline as PL
    import b1
    res = {}
    targets = []
    for f in sorted(glob.glob(os.path.join(RES, "b1", "*", "rows.w*.jsonl"))):
        p = f.split("/")[-2]
        b1.use(p)
        targets.append(("b1", p, PL.src_repo()))
    for r in sorted({os.path.basename(d) for d in glob.glob(os.path.join(W, "swe", "repos", "*"))}):
        if glob.glob(os.path.join(W, f"b1b-{r}")):
            targets.append(("b1b", r, os.path.join(W, "swe", "repos", r)))
    for p in ["networkx", "boto3", "packaging", "urllib3", "s3transfer", "fsspec"]:
        targets.append(("heldout", p, os.path.join(W, "heldout", p, "repo")))
    for kind, p, repo in sorted(set(targets)):
        head = git(repo, "rev-parse", "HEAD").strip()
        files = [f for f in git(repo, "ls-files", "*.py").split() if TEST_RX.search(f)]
        cnt = {"__version__": [0, 0], "__all__": [0, 0]}   # [test functions, test files]
        total = 0
        for f in files:
            src = git(repo, "show", f"HEAD:{f}")
            try:
                tree = ast.parse(src)
            except (SyntaxError, ValueError):
                continue
            lines = src.splitlines()
            seen = set()
            for n in ast.walk(tree):
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
                    total += 1
                    seg = "\n".join(lines[n.lineno - 1:n.end_lineno])
                    for k in cnt:
                        if k in seg:
                            cnt[k][0] += 1
                            seen.add(k)
            for k in cnt:
                if k in src:
                    cnt[k][1] += 1
        res[f"{kind}:{p}"] = {"head": head[:12], "test_functions": total, "test_files": len(files),
                              "__version__": {"test_functions": cnt["__version__"][0], "test_files_naming_it": cnt["__version__"][1]},
                              "__all__": {"test_functions": cnt["__all__"][0], "test_files_naming_it": cnt["__all__"][1]}}
    json.dump(res, open(os.path.join(RES, "dunder_tests.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


# ---------------------------------------------------------------------------------------------------------------------
# links: for every pair with a changed module-level dunder value and failing tests, ValueRTS v2.5.1's selection on the
# pair's stored v2.5.1 map, run with the frozen tool (the v2.5.1 worktree's src) on a scratch tree:
#   full      the pair's own change (B1: scenario S/F; B1b: R), and the same with each PROVISO_OFF part off;
#   dunder    only the module-level statements that bind the changed dunder names, every other change left out.
# Per failing test: selected on the full change? its links (changed functions in its record or its fixtures; the parts
# whose removal drops it); selected on the dunder-only change?  -> results/dunder_links.json

WT = os.environ.get("DUNDER_WT", os.path.expanduser("~/devmap-v251-6de5486/research/v2"))
OFFS = [("snapshot", {"PROVISO_OFF": "snapshot"}), ("files", {"PROVISO_OFF": "files"}),
        ("nameindex", {"PROVISO_OFF": "callers,bindings"}), ("fallbacks", {"PROVISO_OFF": "config,data,syntax,newfiles"}),
        ("traditional", {"PROVISO_MODE": "traditional"}), ("testimports", {"PROVISO_OFF": "testimports"}),
        ("clsnames", {"PROVISO_OFF": "clsnames"}), ("helpernames", {"PROVISO_OFF": "helpernames"}),
        ("volatile", {"PROVISO_OFF": "volatile"}), ("dyndoc", {"PROVISO_OFF": "dyndoc"}),
        ("conftest", {"PROVISO_OFF": "conftest"}), ("hints", {"PROVISO_OFF": "hints"}), ("docs", {"PROVISO_OFF": "docs"}),
        ("byname", {"PROVISO_OFF": "byname"})]


def dunder_only(old, new):
    """old with only its module-level statements binding a changed dunder name replaced by new's (in new's order, at
    the place of old's first such statement, or at the end); (source, None) or (None, why not separable)."""
    if old is None or new is None:
        return None, "the file is added or deleted by the change: the dunder change is not separable from it"
    names = set(changed_dunders(old, new) or [])

    def stmts(src):
        return [(k, n.lineno, n.end_lineno) for n in module_statements(ast.parse(src).body)
                for k in sorted(binding_names(n) & names)[:1]]
    ol, nl = old.splitlines(keepends=True), new.splitlines(keepends=True)
    so, sn = stmts(old), stmts(new)
    text = {k: "".join("".join(nl[a - 1:b]) for kk, a, b in sn if kk == k) for k in names}
    drop, first = set(), {}
    for k, a, b in so:
        drop |= set(range(a, b + 1))
        first.setdefault(k, a)
    res = []
    for i, line in enumerate(ol, 1):
        res += [text[k] for k, a in sorted(first.items()) if a == i]
        if i not in drop:
            res.append(line)
    for k in sorted(names - set(first)):
        if res and not res[-1].endswith("\n"):
            res.append("\n")
        res.append(text[k])
    out = "".join(res)
    if dunder_bindings(out) is None:
        return None, "the dunder-only file does not parse"
    if set(changed_dunders(old, out)) != names or changed_dunders(out, new):
        return None, "the dunder statements could not be isolated"
    return out, None


def _has(sel, t):
    if sel is None:
        return True
    if t in sel:
        return True
    return "::" not in t and any(s.startswith(t + "::") for s in sel)


def links():
    sys.path.insert(0, WT)
    import b1
    import pipeline as PL
    I = b1.I
    assert os.path.realpath(I.__file__).startswith(os.path.realpath(os.path.join(WT, "..", ".."))), I.__file__
    scan_ = json.load(open(os.path.join(RES, "dunder_scan.json")))
    inst = {json.loads(l)["instance_id"]: json.loads(l) for l in open(os.path.join(W, "swe", "instances.jsonl"))}
    only = set(sys.argv[2:])
    out = {"tool": b1.proviso_version(), "pairs": []}
    for d in scan_["dunder_pairs"]:
        kind, p, rid = d["kind"], d["project"], d["id"]
        if only and rid[:12] not in only and rid not in only:
            continue
        row, redo = v251_row(kind, p, rid)
        if row is None:
            out["pairs"].append({"kind": kind, "project": p, "id": rid, "error": "no v2.5.1 row"})
            print(kind, p, rid, "no v2.5.1 row", flush=True)
            continue
        scs = [sc for sc in ("S", "F", "R") if isinstance(row.get(sc), dict) and row[sc].get("failing")]
        if not scs:
            continue
        t0 = time.time()
        rec = {"kind": kind, "project": p, "id": rid, "rank": row.get("rank"), "row_from": redo or "result rows",
               "dunder_changes": d["dunder_changes"], "scenarios": {}}
        if kind == "b1b":
            import b1b
            x = inst[rid]
            py = os.path.join(W, "swe", "envs", f"{p}__{row['version']}", "bin", "python")
            b1b.configure(p, py)
            pdir = os.path.join(W, f"b1b-{p}", "b1b", rid)
        else:
            if kind == "heldout":
                import heldout_b1 as H
                H.register()
            b1.use(p)
            vp = os.path.join(W, "nrbench-venvs", p, "bin", "python")
            py = vp if (kind == "b1" and os.path.exists(vp)) else (PL.PY if kind == "heldout" else
                                                                    os.path.expanduser("~/proviso-work/venv/bin/python"))
            pdir = os.path.join(PL.WORK, "b1", rid[:12])
        PL.PY = py
        if redo:   # the redo's map; "map from valuerts-v2.5": v2.5.1 used the v2.5 recording (same recorder)
            vo = row.get("valuerts_only") or {}
            cands = [os.path.join(W, vo["map"])] if vo.get("map") else []
            cands.append(os.path.join(pdir, "valuerts-v2.5.1", "covmap.json"))
            if "valuerts-v2.5" in str(vo.get("record_s")):
                cands.append(os.path.join(pdir, "valuerts-v2.5", "covmap.json"))
            mp = next((c for c in cands if os.path.exists(c)), cands[0])
        else:
            mp = os.path.join(pdir, "covmap.json")
        cov = PL.jload(mp)
        if cov is None:
            rec["error"] = f"no map at {mp}"
            out["pairs"].append(rec)
            print(kind, p, rid, rec["error"], flush=True)
            continue
        rec["map"] = os.path.relpath(mp, W)
        rec["python"] = py
        try:
            if kind == "b1b":
                tree, f, fix = b1b_tree(b1b, b1, PL, x, cov)
                if tree is None:
                    raise RuntimeError(f)
                full = {"R": lambda: b1b.reverse(tree, f, fix)}
                base_rev = f
                at = lambda: b1.to_parent(tree, f)  # noqa: E731
                files = [(h["file"],) for h in d["dunder_changes"]]
                old_new = {h["file"]: (git(tree, "show", f"{f}:{h['file']}") or None,
                                       git(tree, "show", f"{x['base_commit']}:{h['file']}") or None) for h in d["dunder_changes"]}
            else:
                par = row["parent"]
                tree = PL.make_tree("dunder-gap", par)
                b1.use_targets(tree)
                full = {"S": lambda: (b1.to_parent(tree, par), b1.apply_source(tree, par, rid)),
                        "F": lambda: (b1.to_parent(tree, par), b1.apply_full(tree, par, rid))}
                at = lambda: b1.to_parent(tree, par)  # noqa: E731
                old_new = {h["file"]: (git(tree, "show", f"{par}:{h['file']}") or None,
                                       git(tree, "show", f"{rid}:{h['file']}") or None) for h in d["dunder_changes"]}
            for sc in scs:
                failing = row[sc]["failing"]
                pv = (row[sc].get("tools") or {}).get("proviso") or {}
                full[sc]()
                sel, why = _select(I, tree, cov, PL.PY)
                cf = {tuple(z) for z in why.get("changed_functions", [])}
                offs = {}
                for nm, env in OFFS:
                    s2, w2 = _select(I, tree, cov, PL.PY, env)
                    offs[nm] = None if s2 is None else set(s2)
                per = {}
                for t in failing:
                    r_ = cov.get(t) or {}
                    recf = {tuple(z) for z in r_.get("funcs", [])}
                    fxf = set()
                    for k in r_.get("fx", []):
                        fxf |= {tuple(z) for z in ((cov.get("__fixtures__") or {}).get(k) or {}).get("funcs", [])}
                    per[t] = {"selected_full": _has(None if sel is None else set(sel), t),
                              "in_map": t in cov,
                              "changed_functions_in_record": sorted(cf & recf)[:10],
                              "changed_functions_in_fixtures": sorted(cf & fxf)[:10],
                              "dropped_with_part_off": [nm for nm, s2 in offs.items() if not _has(s2, t)],
                              "row_selected": t not in (pv.get("missed") or [])}
                rec["scenarios"][sc] = {"failing": len(failing), "row_missed": pv.get("missed") or [],
                                        "full": {"n": None if sel is None else len(sel), "reason": why.get("reason"),
                                                 "import_state_changed": (why.get("import_state_changed") or [])[:50],
                                                 "changed_functions_n": len(cf)},
                                        "tests": per}
            # the dunder-only change
            at()
            sep = {}
            for fpath, (old, new) in old_new.items():
                src, whynot = dunder_only(old, new)
                sep[fpath] = whynot
                if src is not None:
                    with open(os.path.join(tree, fpath), "w") as fh:
                        fh.write(src)
            rec["dunder_only_separable"] = sep
            if all(v is None for v in sep.values()):
                rec["dunder_only_diff"] = subprocess.run(["git", "-C", tree, "diff", "--", *old_new], capture_output=True,
                                                         text=True, errors="replace").stdout[-6000:]
                sel, why = _select(I, tree, cov, PL.PY)
                rec["dunder_only"] = {"n": None if sel is None else len(sel), "reason": why.get("reason"),
                                      "import_state_changed": (why.get("import_state_changed") or [])[:50],
                                      "changed_functions": [list(z) for z in why.get("changed_functions", [])][:50]}
                for sc in rec["scenarios"]:
                    for t, v in rec["scenarios"][sc]["tests"].items():
                        v["selected_dunder_only"] = _has(None if sel is None else set(sel), t)
            at()
        except Exception as e:  # noqa: BLE001
            import traceback
            rec["error"] = traceback.format_exc()[-1500:]
        rec["secs"] = round(time.time() - t0, 1)
        out["pairs"].append(rec)
        print(kind, p, rid[:20], rec.get("secs"), rec.get("error", "")[-200:], flush=True)
        json.dump(out, open(os.path.join(RES, "dunder_links.json"), "w"), indent=1, default=list)


def _select(I, tree, cov, py, env=None):
    old = {k: os.environ.get(k) for k in ("PROVISO_OFF", "PROVISO_MODE")}
    for k in old:
        os.environ.pop(k, None)
    os.environ.update(env or {})
    try:
        return I.selection(tree, cov, py)
    finally:
        for k, v in old.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v


def v251_row(kind, p, rid):
    """The pair's ValueRTS v2.5.1 row: the v2.5.1 redo row (valuerts-v2.5.1/rows.jsonl) or a result row made with v2.5.1."""
    if kind == "b1b":
        cands = [("valuerts-v2.5.1", os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl"))]
    elif kind == "b1":
        cands = [("valuerts-v2.5.1", os.path.join(RES, "b1", p, "valuerts-v2.5.1", "rows.jsonl"))] + \
                [("", f) for f in sorted(glob.glob(os.path.join(RES, "b1", p, "rows.w*.jsonl")))]
    else:
        cands = [("", f) for f in sorted(glob.glob(os.path.join(RES, "heldout", "b1", p, "rows.w*.jsonl")))]
    for redo, f in cands:
        if not os.path.exists(f):
            continue
        for l in open(f):
            r = json.loads(l)
            if r.get("id") == rid and r.get("status") == "ok" and str((r.get("proviso") or {}).get("version")) == "2.5.1":
                return r, redo
    return None, None


def b1b_tree(b1b, b1, PL, x, cov):
    """F as B1b made it (base + test patch + fix, committed with the same identity and date, so the same hash as the
    map's base), in a scratch tree; the install-generated files copied from B1b's own tree."""
    repo = x["instance_id"].rsplit("-", 1)[0]
    src = b1b.P.repo_clone(repo)
    tree = os.path.join(PL.WORK, "trees", "dunder-gap")
    if not os.path.isdir(os.path.join(tree, ".git")):
        os.makedirs(os.path.dirname(tree), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, tree], check=True)
    g = b1b.git
    g(tree, "fetch", "-q", src, x["base_commit"], check=False)
    PL.plain_checkout(tree, x["base_commit"])
    g(tree, "checkout", "-q", "-f", x["base_commit"])
    g(tree, "clean", "-q", "-fdx", "-e", ".dc-engine")
    for what in ("test_patch", "patch"):
        if x.get(what):
            g(tree, "apply", "-", inp=x[what] if x[what].endswith("\n") else x[what] + "\n")
    g(tree, "add", "-A")
    when = g(tree, "log", "-1", "--format=%cI", x["base_commit"]).strip()
    os.environ.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    try:
        g(tree, "commit", "-q", "--allow-empty", "-m", f"{x['instance_id']}: fixed version with its tests")
    finally:
        os.environ.pop("GIT_AUTHOR_DATE", None)
        os.environ.pop("GIT_COMMITTER_DATE", None)
    f = g(tree, "rev-parse", "HEAD").strip()
    want = ((cov.get("__base__") or {}).get("commit") or "").strip()
    if want and want != f:
        # not the same hash (the recording tree's F differs, e.g. made by an earlier build): F itself, from the B1b
        # trees that have it (the v2.5.1 redo's tree first)
        have = [t for t in [os.path.join(PL.WORK, "trees", "vo-v2.5.1")] + sorted(glob.glob(os.path.join(PL.WORK, "trees", "*")))
                if os.path.isdir(os.path.join(t, ".git")) and subprocess.run(
                    ["git", "-C", t, "cat-file", "-e", f"{want}^{{commit}}"], capture_output=True).returncode == 0]
        if not have:
            return None, f"F rebuilt as {f[:10]}; the map's commit {want[:10]} is in no B1b tree", None
        g(tree, "fetch", "-q", have[0], want)
        g(tree, "checkout", "-q", "-f", want)
        g(tree, "clean", "-q", "-fdx", "-e", ".dc-engine")
        f = want
    for k in getattr(b1, "KEEP_ON_CLEAN", []):
        have = os.path.join(W, "swe", "trees", repo, k)
        if os.path.exists(have) and not os.path.exists(os.path.join(tree, k)):
            import shutil
            shutil.copy(have, os.path.join(tree, k))
    return tree, f, b1b.source_part(x["patch"])


if __name__ == "__main__":
    {"scan": scan, "tests": tests, "links": links}[sys.argv[1]]()
