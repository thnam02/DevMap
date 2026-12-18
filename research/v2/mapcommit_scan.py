"""mapcommit_scan.py (user, 2026-12-18): read-only. Does any stored B1, B1b or held-out row have a map from another commit
in the way 31 B3 rows do (the map on disk recorded at a commit other than the one the row was selected at)?
Per v2.5.1 row (status ok, ValueRTS entry; the rows Track E reads): the commit in its map's __base__ against the row's
base (B1 and held-out: the pair's parent; B1b: the instance's base commit), and, where they differ, how (git: same
parent and only .dc-engine/ files, or other). Also every stored ValueRTS entry, in every rows file of every benchmark,
whose reason says the map's commit is not in the current history.
  mapcommit_scan.py -> results/audit/mapcommit_scan.json and .md
"""
import glob
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
NIH = "which is not in the current history"
B1 = "pvlib pygments loguru datasette sqlglot pylint seaborn sympy sphinx xarray dask sqlalchemy".split()
HO = "boto3 fsspec networkx packaging s3transfer urllib3".split()
RX = re.compile(rb'"__base__"\s*:\s*\{[^}]*?"commit"\s*:\s*"([0-9a-f]{7,40})"')


def map_commit(p):
    """The __base__ commit, read in chunks (sympy's maps do not fit the side slice's memory as JSON)."""
    if not os.path.exists(p):
        return None
    tail = b""
    with open(p, "rb") as fh:
        while True:
            b = fh.read(8 << 20)
            if not b:
                return "unreadable"
            m = RX.search(tail + b)
            if m:
                return m.group(1).decode()
            tail = b[-4096:]


def git(d, *a):
    return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True).stdout.strip()


def relation(tree, base, mc):
    if not tree or not os.path.isdir(tree):
        return "no tree to check"
    if git(tree, "cat-file", "-t", mc) != "commit" or git(tree, "cat-file", "-t", base) != "commit":
        return "a commit not in the tree's object store"
    files = git(tree, "diff", "--name-only", base, mc).splitlines()
    other = [f for f in files if not f.startswith(".dc-engine/")]
    par = git(tree, "rev-parse", mc + "^@").split()
    anc = subprocess.run(["git", "-C", tree, "merge-base", "--is-ancestor", base, mc]).returncode == 0
    return (("child of the base" if base in par else "descendant of the base" if anc else "not a descendant of the base")
            + (", only .dc-engine/ files differ" if not other else f", {len(other)} other files differ"))


def rows_of(paths):
    out = {}
    for p in paths:
        if os.path.exists(p):
            for l in open(p):
                if l.strip():
                    r = json.loads(l)
                    out[r["id"]] = (p, r)
    return out


def main():
    import abl251 as A
    out = {"rows": [], "nih_entries": []}
    # B1 (abl251.v251_rows, the rows Track E reads) and held-out
    for bench, names in (("b1", B1), ("heldout", HO)):
        for name in names:
            if bench == "b1":
                rows = {i: r for i, r in A.v251_rows(name).items()}
                mp = lambda r: A.map_of(os.path.join(W, name), name, r)[0]   # noqa: E731
                tree = os.path.join(W, name, "trees", "w0")
            else:
                rr = rows_of(sorted(glob.glob(os.path.join(RES, "heldout", "b1", name, "rows.w*.jsonl"))))
                rows = {i: r for i, (_, r) in rr.items() if r.get("status") == "ok"}
                mp = lambda r: os.path.join(W, name, "b1", r["id"][:12], "covmap.json")   # noqa: E731
                tree = next(iter(sorted(glob.glob(os.path.join(W, name, "trees", "*")))), None)
            for i, r in rows.items():
                p = mp(r)
                mc = map_commit(p)
                base = r.get("parent")
                rec = {"bench": bench, "project": name, "id": i, "map": os.path.relpath(p, W), "map_commit": mc,
                       "base": base}
                if mc and mc not in ("unreadable",) and base and not (base.startswith(mc) or mc.startswith(base)):
                    rec["relation"] = relation(tree, base, mc)
                out["rows"].append(rec)
    # B1b: the redo rows (map beside the saved selections) and B1b sympy's own v2.5.1 rows
    import v26_eval as V
    import swe_probe as P
    inst = P.load_instances()
    for r in V.b1b_rows():
        sel = (r["R"].get("selections") or {}).get("file")
        p = (os.path.join(os.path.dirname(os.path.join(W, sel)), "covmap.json") if sel
             else os.path.join(W, f"b1b-{r['repo']}", "b1b", r["id"], "covmap.json"))
        mc = map_commit(p)
        base = (inst.get(r["id"]) or {}).get("base_commit")
        rec = {"bench": "b1b", "project": r["repo"], "id": r["id"], "map": os.path.relpath(p, W), "map_commit": mc,
               "base": base}
        if mc and mc != "unreadable" and base and not (base.startswith(mc) or mc.startswith(base)):
            rec["relation"] = relation(next(iter(sorted(glob.glob(os.path.join(W, f"b1b-{r['repo']}", "trees", "*")))), None), base, mc)
        out["rows"].append(rec)
    # the not-in-history reason in any stored ValueRTS entry
    for p in sorted(glob.glob(os.path.join(RES, "**", "*.jsonl"), recursive=True)):
        if "/audit/" in p:
            continue
        for k, l in enumerate(open(p, errors="replace")):
            if NIH in l:
                r = json.loads(l)
                for sc in ("S", "F", "R", "A"):
                    e = ((r.get(sc) or {}).get("tools") or {}).get("proviso") or {}
                    if NIH in str(e.get("reason") or ""):
                        out["nih_entries"].append({"file": os.path.relpath(p, RES), "line": k + 1, "id": r.get("id"),
                                                   "scenario": sc, "status": r.get("status"), "reason": e.get("reason")})
    json.dump(out, open(os.path.join(RES, "audit", "mapcommit_scan.json"), "w"), indent=1)
    from collections import Counter
    c = Counter()
    for x in out["rows"]:
        k = ("no map file" if x["map_commit"] is None else "map unreadable" if x["map_commit"] == "unreadable"
             else "no base recorded" if not x["base"] else x.get("relation", "same commit"))
        c[(x["bench"], k)] += 1
    L = ["# Stored rows whose map is from another commit (B1, B1b, held-out)", "",
         "Written by `research/v2/mapcommit_scan.py` (read-only): the v2.5.1 rows Track E reads; each map's __base__ "
         "commit against the row's base (B1, held-out: the pair's parent; B1b: the instance's base commit).", "",
         "| Benchmark | Map commit against the row's base | Rows |", "|---|---|---|"]
    L += [f"| {b} | {k} | {n} |" for (b, k), n in sorted(c.items())]
    odd = [x for x in out["rows"] if "relation" in x]
    if odd:
        L += ["", "Rows whose map commit is not the base:", ""]
        L += [f"- {x['bench']} {x['project']} {x['id'][:40]}: map {x['map_commit'][:10]}, base {x['base'][:10]}: "
              f"{x['relation']}" for x in odd[:200]]
    L += ["", f"Stored ValueRTS entries whose reason is a map from a commit not in the current history: "
              f"{len(out['nih_entries'])}."]
    L += [f"- {x['file']}:{x['line']} {x['id']} {x['scenario']} ({x['status']})" for x in out["nih_entries"][:100]]
    open(os.path.join(RES, "audit", "mapcommit_scan.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
