"""(2026-12-05, user) Read-only: why pylint.config:PYLINTRC and pylint.lint.pylinter:MANAGER differ between the base
snapshot and the tree on a change that does not touch them, and how many pylint selections are full or over half the
tests because of these two values alone. ValueRTS v2.5.1 (the frozen worktree's src) on the stored v2.5.1 maps, scratch
trees only; the tool is not changed (the "without" selection filters the two keys out of importstate.diff's result in
this process only).

  python pylint_rc_probe.py values INSTANCE...   # both values in each snapshot -> results/v25/pylint_rc_values.json
  python pylint_rc_probe.py count                # candidates: selection with and without the two keys
                                                 # -> results/v25/pylint_rc_count.json
"""
import json
import os
import subprocess
import sys
import tempfile
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dunder_gap as DG  # noqa: E402

sys.path.insert(0, DG.WT)
import b1  # noqa: E402
import b1b  # noqa: E402
import pipeline as PL  # noqa: E402
from dc_engine import importstate as IS  # noqa: E402

I = b1.I
assert os.path.realpath(I.__file__).startswith(os.path.realpath(os.path.join(DG.WT, "..", ".."))), I.__file__
W, RES = DG.W, DG.RES
OUT = os.path.join(RES, "v25")


def is_target(k):
    mod, name = k.split(":", 1)
    return mod.startswith("pylint") and name in ("PYLINTRC", "MANAGER")


def inst_of(i):
    for l in open(os.path.join(W, "swe", "instances.jsonl")):
        x = json.loads(l)
        if x["instance_id"] == i:
            return x


def b1b_setup(i):
    row, redo = DG.v251_row("b1b", "pylint-dev__pylint", i)
    x = inst_of(i)
    py = os.path.join(W, "swe", "envs", f"pylint-dev__pylint__{row['version']}", "bin", "python")
    b1b.configure("pylint-dev__pylint", py)
    PL.PY = py
    pdir = os.path.join(W, "b1b-pylint-dev__pylint", "b1b", i)
    cov = PL.jload(os.path.join(pdir, "valuerts-v2.5.1", "covmap.json"))
    tree, f, fix = DG.b1b_tree(b1b, b1, PL, x, cov)
    if tree is None:
        raise RuntimeError(f)
    return row, x, cov, tree, f, fix, py


def leaves(t, path="", out=None):
    """A value tree (importstate: s/l/b/m) flattened to {path: leaf text}; sets by sorted content."""
    out = {} if out is None else out
    k = t[0]
    if k in ("s", "w", "*"):
        out[path or "."] = json.dumps(t[1:])
    elif k in ("l", "b"):
        ch = t[2] if k == "l" else sorted(t[2], key=lambda c: json.dumps(c))
        out[path + f"<{k}:{t[1]} n={len(ch)}>"] = ""
        for j, c in enumerate(ch):
            leaves(c, f"{path}[{j}]", out)
    else:
        out[path + f"<m:{t[1]}>"] = ""
        for a, v in t[2]:
            name = a[2] if a[0] == "s" else json.dumps(a)[:60]
            leaves(v, f"{path}.{name}", out)
    return out


def tree_diff(a, b, limit=40):
    la, lb = leaves(a), leaves(b)
    ks = sorted(set(la) | set(lb))
    d = [{"path": k, "base": la.get(k), "tree": lb.get(k)} for k in ks if la.get(k) != lb.get(k)]
    return {"leaves_base": len(la), "leaves_tree": len(lb), "differ": len(d), "first": d[:limit]}


def direct(loc, py):
    """The two values as pylint computes them, imported from loc with cwd loc (as the snapshot process runs)."""
    code = ("import os, pylint.config as c, pylint.lint.pylinter as p\n"
            "m = p.MANAGER\n"
            "print(repr(getattr(c, 'PYLINTRC', None)))\n"
            "print(type(m).__module__ + '.' + type(m).__name__, hex(id(m)))\n"
            "for k, v in sorted(vars(m).items()):\n"
            "    r = repr(v)\n"
            "    print('  ', k, type(v).__name__, (len(v) if hasattr(v, '__len__') else ''), r[:300])\n")
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "PYTHONPATH": loc, "HOME": os.environ.get("HOME", "/tmp"),
           "PYTHONDONTWRITEBYTECODE": "1"}
    r = subprocess.run([py, "-c", code], cwd=loc, env=env, capture_output=True, text=True, timeout=600)
    return (r.stdout + r.stderr)[-6000:].splitlines()


def values(ids):
    res = {"tool": b1.proviso_version(), "instances": {}}
    for i in ids:
        row, x, cov, tree, f, fix, py = b1b_setup(i)
        b1.to_parent(tree, f)
        # the dunder-only change of dunder_gap c (the change that touches neither value)
        sc = json.load(open(os.path.join(RES, "dunder_scan.json")))
        d = next(p for p in sc["dunder_pairs"] if p["id"] == i)
        for h in d["dunder_changes"]:
            old = DG.git(tree, "show", f"{f}:{h['file']}") or None
            new = DG.git(tree, "show", f"{x['base_commit']}:{h['file']}") or None
            src, why = DG.dunder_only(old, new)
            assert src is not None, why
            open(os.path.join(tree, h["file"]), "w").write(src)
        files = I._snapshot_files(cov)
        tops = sorted({p.split("/", 1)[0] for p in files})
        rec = {"F": f, "python": py, "snapshot_files": len(files), "tops": tops,
               "repo_root_files": sorted(p for p in os.listdir(tree) if p in ("pylintrc", ".pylintrc", "pyproject.toml",
                                                                                "setup.cfg", "tox.ini"))}
        # the base snapshot as the tool takes it (fresh: no cache), and the tree's snapshot
        cache = tempfile.mktemp(suffix=".json")
        base = IS.base_snapshot(tree, files, py, cache, rev=f)
        keys = sorted(k for k in base["state"] if is_target(k))
        cur = IS.snapshot(tree, files, py, tree_keys=keys)
        dd = IS.diff(base, cur)
        rec["keys"] = keys
        rec["diff_changed_targets"] = [k for k in dd["changed"] if is_target(k)]
        rec["diff_changed_n"] = len(dd["changed"])
        rec["diff_covered"] = dd["covered"]
        rec["unstable"] = [k for k in keys if k in set(base.get("unstable", []))]
        rec["patterns"] = {k: (base.get("patterns") or {}).get(k) for k in keys}
        rec["fingerprints"] = {k: {"base": base["state"].get(k), "tree": cur["state"].get(k)} for k in keys}
        # the values as trees: base export (as base_snapshot exports it) and the tree
        arch = subprocess.run(["git", "-C", tree, "archive", f, *tops], capture_output=True)
        ex = tempfile.mkdtemp(prefix="dc-base-")
        subprocess.run(["tar", "-x", "-C", ex], input=arch.stdout, capture_output=True)
        try:
            bt = IS.snapshot(ex, files, py, tree_keys=keys)
            rec["export_dir"] = ex
            rec["trees"] = {}
            for k in keys:
                a, b = (bt or {}).get("trees", {}).get(k), (cur or {}).get("trees", {}).get(k)
                rec["trees"][k] = {"base_export": a if a is None or len(json.dumps(a)) < 4000 else "<large>",
                                   "tree": b if b is None or len(json.dumps(b)) < 4000 else "<large>",
                                   "diff": tree_diff(a, b) if a and b else None}
            rec["direct"] = {"base_export": direct(ex, py), "tree": direct(tree, py)}
        finally:
            shutil.rmtree(ex, ignore_errors=True)
            if os.path.exists(cache):
                os.remove(cache)
        b1.to_parent(tree, f)
        res["instances"][i] = rec
        print(i, rec["diff_changed_targets"], flush=True)
        os.makedirs(OUT, exist_ok=True)
        json.dump(res, open(os.path.join(OUT, "pylint_rc_values.json"), "w"), indent=1, default=str)


def universe_of(pdir, cov, row):
    """The row's universe (b1.universe_at with the row's definition), as the rows are scored."""
    base = PL.jload(os.path.join(pdir, "base_outcomes.json"))
    u, _ = b1.universe_at(cov, base, PL.failing(base), row.get("universe_def") or "plain")
    return set(u)


def _select_both(tree, cov, py, universe=None):
    """(normal, without the two keys): selections on the same base (the second reuses the cached base snapshot)."""
    sel, why = DG._select(I, tree, cov, py)
    orig = IS.diff

    def filtered(base, cur, ignore_added=frozenset()):
        d = orig(base, cur, ignore_added)
        d["changed"] = [k for k in d["changed"] if not is_target(k)]
        return d
    IS.diff = filtered
    try:
        sel2, why2 = DG._select(I, tree, cov, py)
    finally:
        IS.diff = orig
    keys = why.get("import_state_changed") or []
    cut = lambda x: None if x is None or universe is None else len(PL.within(x, universe))  # noqa: E731
    return ({"n": None if sel is None else len(sel), "in_universe": len(universe) if sel is None and universe else cut(sel),
             "reason": why.get("reason"),
             "targets": [k for k in keys if is_target(k)], "keys_n": len(keys)},
            {"n": None if sel2 is None else len(sel2),
             "in_universe": len(universe) if sel2 is None and universe else cut(sel2), "reason": why2.get("reason"),
             "keys_n": len(why2.get("import_state_changed") or [])})


def count():
    res = {"tool": b1.proviso_version(), "b1b": {}, "b1": {}}
    rows = [json.loads(l) for l in open(os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl"))]
    rows = [r for r in rows if r.get("repo") == "pylint-dev__pylint" and r.get("status") == "ok"]
    for r in rows:
        p = r["R"]["tools"]["proviso"]
        if not (p.get("import_state_changed") and (p.get("full") or p["selected"] * 2 > r["universe"])):
            continue
        i = r["id"]
        try:
            row, x, cov, tree, f, fix, py = b1b_setup(i)
            b1b.reverse(tree, f, fix)
            uni = universe_of(os.path.join(W, "b1b-pylint-dev__pylint", "b1b", i), cov, r)
            a, b = _select_both(tree, cov, py, uni)
            res["b1b"][i] = {"universe": r["universe"], "row_selected": p["selected"], "with": a, "without": b}
            b1.to_parent(tree, f)
        except Exception as e:  # noqa: BLE001
            res["b1b"][i] = {"error": repr(e)[:500]}
        print(i, res["b1b"][i], flush=True)
        os.makedirs(OUT, exist_ok=True)
        json.dump(res, open(os.path.join(OUT, "pylint_rc_count.json"), "w"), indent=1)
    b1.use("pylint")
    vp = os.path.join(W, "nrbench-venvs", "pylint", "bin", "python")
    py = vp if os.path.exists(vp) else os.path.expanduser("~/proviso-work/venv/bin/python")
    PL.PY = py
    for l in open(os.path.join(RES, "b1", "pylint", "valuerts-v2.5.1", "rows.jsonl")):
        r = json.loads(l)
        if r.get("status") != "ok":
            continue
        scs = [sc for sc in ("S", "F") if r[sc]["tools"]["proviso"].get("import_state_changed")
               and (r[sc]["tools"]["proviso"].get("full") or r[sc]["tools"]["proviso"]["selected"] * 2 > r["universe"])]
        if not scs:
            continue
        c, par = r["id"], r["parent"]
        vo = r.get("valuerts_only") or {}
        pdir = os.path.join(PL.WORK, "b1", c[:12])
        cands = ([os.path.join(W, vo["map"])] if vo.get("map") else []) + \
            [os.path.join(pdir, "valuerts-v2.5.1", "covmap.json"), os.path.join(pdir, "valuerts-v2.5", "covmap.json")]
        mp = next((m for m in cands if os.path.exists(m)), None)
        cov = PL.jload(mp) if mp else None
        tree = PL.make_tree("pylint-rc", par)
        b1.use_targets(tree)
        for sc in scs:
            try:
                b1.to_parent(tree, par)
                (b1.apply_source if sc == "S" else b1.apply_full)(tree, par, c)
                a, b = _select_both(tree, cov, py, universe_of(pdir, cov, r))
                res["b1"][f"{c[:12]} {sc}"] = {"universe": r["universe"], "map": os.path.relpath(mp, W),
                                               "row_selected": r[sc]["tools"]["proviso"]["selected"], "with": a, "without": b}
            except Exception as e:  # noqa: BLE001
                res["b1"][f"{c[:12]} {sc}"] = {"error": repr(e)[:500]}
            print(c[:12], sc, res["b1"][f"{c[:12]} {sc}"], flush=True)
            json.dump(res, open(os.path.join(OUT, "pylint_rc_count.json"), "w"), indent=1)
        PL.reset(tree)


if __name__ == "__main__":
    {"values": lambda: values(sys.argv[2:]), "count": count}[sys.argv[1]]()
