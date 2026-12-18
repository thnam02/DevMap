"""treepath_tools.py (user, 2026-12-18): read-only. The symmetry check before the pylint re-score: is any tool's selection
cut to the universe with its tree-path test ids mismatched, as ValueRTS's v2.5.1 redo selections were?
For every stored row of pylint (B1: the v2.3.2 rows, whose testmon, NameRTS, EkstaP and TDAD entries the 86 v2.5.1 redo
scenario rows carry, and the v2.5.1 redo rows themselves; B1b; B3) and of flask (B1b, B3; the other project with
tree-path ids, listed apart), per scenario and tool:
  tp_universe  universe tests whose ids hold a tree path (from the pair's base_outcomes.json)
  exact        tree-path ids of the tool's raw selection that are universe ids as they are
  mismatched   tree-path ids of the raw selection that name a universe test only under another tree's path: the cut
               to the universe drops them (the test is not counted as selected)
A full-suite selection (raw None) has nothing to cut.
  treepath_tools.py -> results/audit/treepath_tools.json and .md
"""
import collections
import glob
import json
import os
import re

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
TP = re.compile(r"/[^/\s\[\]]+/trees/[^/\s\[\]]+")
TOOLS = ("proviso", "traditional", "testmon", "namerts", "ekstap", "tdad")


def det(n):
    return TP.sub("<tree>", n)


def last(paths):
    out = {}
    for f in paths:
        if os.path.exists(f):
            for l in open(f):
                if l.strip():
                    r = json.loads(l)
                    out[r["id"]] = (f, r)
    return out


def check(bench, proj, rid, r, scs, base_path):
    try:
        base = json.load(open(base_path))
    except OSError as e:
        return [{"bench": bench, "project": proj, "id": rid, "error": f"base outcomes: {str(e)[:80]}"}]
    U = set(base)
    utp = {n for n in U if "/trees/" in n}
    udet = collections.defaultdict(set)
    for n in utp:
        udet[det(n)].add(n)
    out = []
    for sc in scs:
        s = r.get(sc) or {}
        f = (s.get("selections") or {}).get("file")
        sel = {}
        if f and os.path.exists(os.path.join(W, f)):
            sel = json.load(open(os.path.join(W, f)))
        for tool in TOOLS:
            e = (s.get("tools") or {}).get(tool)
            if not isinstance(e, dict):
                continue
            rec = {"bench": bench, "project": proj, "id": rid, "sc": sc, "tool": tool, "tp_universe": len(utp)}
            if tool not in sel:
                rec["note"] = "no raw selection saved" if f else "no selections file"
            elif sel[tool] is None:
                rec["note"] = "full suite"
            elif not isinstance(sel[tool], list):
                rec["note"] = f"raw selection of type {type(sel[tool]).__name__}"
            else:
                raw = [n for n in sel[tool] if "/trees/" in n]
                rec["raw_tree_path"] = len(raw)
                rec["exact"] = sum(n in U for n in raw)
                mm = [n for n in raw if n not in U and det(n) in udet]
                rec["mismatched"] = len(mm)
                if mm:
                    rec["raw_trees"] = sorted({m.group(0) for n in mm for m in TP.finditer(n)})
                    rec["universe_trees"] = sorted({m.group(0) for n in utp for m in TP.finditer(n)})
                    rec["failing_among"] = sorted(set(det(n) for n in mm) & {det(x) for x in (s.get("failing") or [])})
            out.append(rec)
    return out


def main():
    out = []
    # B1 pylint: v2.3.2 rows (rows.w*.jsonl) and the v2.5.1 redo rows
    for label, paths in (("B1 v2.3.2", sorted(glob.glob(os.path.join(RES, "b1", "pylint", "rows.w*.jsonl")))),
                         ("B1 v2.5.1 redo", [os.path.join(RES, "b1", "pylint", "valuerts-v2.5.1", "rows.jsonl")])):
        for rid, (f, r) in last(paths).items():
            if r.get("status") != "ok":
                continue
            out += check(label, "pylint", rid, r, ("S", "F"), os.path.join(W, "pylint", "b1", rid[:12], "base_outcomes.json"))
    # B1b and B3: pylint and flask, every rows file (v2.3.2 and later), latest row per id, and the B1b v2.5.1 redo
    for label, paths, sc, bp in (
            ("B1b", sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))), "R",
             lambda r: os.path.join(W, f"b1b-{r['repo']}", "b1b", r["id"], "base_outcomes.json")),
            ("B1b v2.5.1 redo", [os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")], "R",
             lambda r: os.path.join(W, f"b1b-{r['repo']}", "b1b", r["id"], "base_outcomes.json")),
            ("B3", sorted(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl"))), "A",
             lambda r: os.path.join(W, f"b3-{r['repo']}", "b3", r["instance"], "base_outcomes.json"))):
        for rid, (f, r) in last(paths).items():
            if r.get("status") != "ok" or r.get("repo") not in ("pylint-dev__pylint", "pallets__flask"):
                continue
            out += check(label, r["repo"].split("__")[1], rid, r, (sc,), bp(r))
    json.dump(out, open(os.path.join(RES, "audit", "treepath_tools.json"), "w"), indent=1)
    c = collections.defaultdict(lambda: [0, 0, 0, 0])   # rows checked, rows with tree-path raw ids, rows mismatched, ids
    for x in out:
        if "error" in x:
            continue
        k = (x["bench"], x["project"], x["tool"])
        c[k][0] += 1
        c[k][1] += bool(x.get("raw_tree_path"))
        c[k][2] += bool(x.get("mismatched"))
        c[k][3] += x.get("mismatched", 0)
    L = ["# Tree-path test ids cut to the universe, per tool (symmetry check)", "",
         "Written by `research/v2/treepath_tools.py` (read-only). Per stored scenario row and tool: tree-path ids in the "
         "tool's raw selection that name a universe test only under another tree's path (dropped by the cut).", "",
         "| Rows | Project | Tool | Scenario rows | With tree-path ids selected | Mismatched rows | Mismatched ids |",
         "|---|---|---|---|---|---|---|"]
    L += [f"| {b} | {p} | {t} | {v[0]} | {v[1]} | {v[2]} | {v[3]} |" for (b, p, t), v in sorted(c.items())]
    notes = collections.Counter((x["bench"], x["project"], x["tool"], x["note"]) for x in out if "note" in x)
    if notes:
        L += ["", "Entries with nothing to check:", ""] + [f"- {b} {p} {t}: {n} ({k})" for (b, p, t, n), k in sorted(notes.items())]
    errs = [x for x in out if "error" in x]
    if errs:
        L += ["", f"Rows not checked: {len(errs)}", ""] + [f"- {x['bench']} {x['id'][:40]}: {x['error']}" for x in errs[:40]]
    open(os.path.join(RES, "audit", "treepath_tools.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
