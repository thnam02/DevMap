"""(user, 2026-12-18) Read-only: the scope of the tree-path id artifact in stored pylint rows (B1, B1b, B3).
1. B1 pylint v2.5.1 redo rows: tests with tree-path ids counted as missing from the map (new_map_missing, added to
   ValueRTS and traditional): per row, how many the tool's own selection does not hold (after the path rename), and
   their effect on selected and on the share of test time (plain-run times; tot = test_s / time_share).
2. v2.3.2 rows (B1, B1b, B3 pylint): whether the map's test ids and the plain run's test ids name the same tree (a
   different tree would make the cut to the universe drop them).
3. B3 (all projects): rows whose stored base commit is not the commit of the instance map now on disk.
Writes results/audit/treepath_scope.json."""
import collections, glob, json, os, re, statistics as stx
RES = os.path.expanduser("~/proviso-dev/research/v2/results"); W = os.path.expanduser("~/proviso-work/v2")
TP = re.compile(r"/[^/\s\[\]]+/trees/[^/\s\[\]]+")
det = lambda n: TP.sub("<tree>", n)
def last(path):
    out = {}
    for f in sorted(glob.glob(path)):
        for l in open(f):
            if l.strip():
                r = json.loads(l); out[r["id"]] = r
    return out
def trees(ids):
    return sorted({m.group(0).split("/trees/")[1] for n in ids for m in TP.finditer(n)})
out = {"b1_v251_redo": [], "v232_tree_check": [], "b3_map_commit": []}
# 1
for rid, r in last(RES + "/b1/pylint/valuerts-v2.5.1/rows.jsonl").items():
    base = json.load(open(f"{W}/pylint/b1/{rid[:12]}/base_outcomes.json"))
    tm = {det(n): (v[1] if isinstance(v, list) else 0) or 0 for n, v in base.items()}
    for sc in ("S", "F"):
        s = r.get(sc) or {}
        tp = [n for n in s.get("new_map_missing") or [] if "/trees/" in n]
        if not tp: continue
        sel = json.load(open(os.path.join(W, s["selections"]["file"]))) if s.get("selections") else {}
        for tool in ("proviso", "traditional"):
            e = (s.get("tools") or {}).get(tool) or {}
            raw = sel.get(tool)
            if raw is None or not e.get("time_share"):
                out["b1_v251_redo"].append({"id": rid[:12], "sc": sc, "tool": tool, "tree_path_missing": len(tp), "over": 0,
                                            "note": "full suite" if raw is None else "no time share"}); continue
            rs = {det(n) for n in raw}
            over = [n for n in tp if det(n) not in rs]
            tot = e["test_s"] / e["time_share"]
            dt = sum(tm.get(det(n), 0) for n in over)
            out["b1_v251_redo"].append({"id": rid[:12], "sc": sc, "tool": tool, "tree_path_missing": len(tp), "over": len(over),
                                        "selected": e["selected"], "selected_without": e["selected"] - len(over),
                                        "time_share": e["time_share"], "time_share_without": round((e["test_s"] - dt) / tot, 4),
                                        "missed_among_over": [n for n in over if n in set(s.get("failing") or [])]})
# 2
for bench, pat, mapdir in (("B1", RES + "/b1/pylint/rows.w*.jsonl", lambda r: f"{W}/pylint/b1/{r['id'][:12]}"),
                           ("B1b", RES + "/b1b/rows.w*.jsonl", lambda r: f"{W}/b1b-{r['repo']}/b1b/{r['id']}"),
                           ("B3", RES + "/b3/rows.w*.jsonl", lambda r: f"{W}/b3-{r['repo']}/b3/{r['instance']}")):
    for rid, r in last(pat).items():
        if "pylint" not in (r.get("repo") or "pylint" if bench == "B1" else r.get("repo") or ""): continue
        d = mapdir(r)
        try:
            cov = json.load(open(d + "/covmap.json")); base = json.load(open(d + "/base_outcomes.json"))
        except OSError as e:
            out["v232_tree_check"].append({"bench": bench, "id": rid, "error": str(e)[:100]}); continue
        a, b = trees(k for k in cov if not k.startswith("__")), trees(base)
        out["v232_tree_check"].append({"bench": bench, "id": rid, "map_trees": a, "plain_trees": b, "same": a == b or not a or not b})
# 3
for rid, r in last(RES + "/b3/rows.w*.jsonl").items():
    if r.get("status") != "ok": continue
    p = f"{W}/b3-{r['repo']}/b3/{r['instance']}/covmap.json"
    try:
        with open(p) as fh:
            head = fh.read(4_000_000)
        m = re.search(r'"__base__":\s*\{[^}]*"commit":\s*"([0-9a-f]+)"', head)
        c = m.group(1) if m else json.load(open(p))["__base__"]["commit"]
    except Exception as e:  # noqa: BLE001
        c = "error " + str(e)[:60]
    if not str(r.get("base_commit_tree", "")).startswith(c[:10]):
        out["b3_map_commit"].append({"id": rid, "repo": r["repo"], "row_base": str(r.get("base_commit_tree"))[:10], "map_base": c[:10],
                                     "counted": bool(r.get("reproduced")) and (r.get("inclusion") or {}).get("included", True)})
json.dump(out, open(RES + "/audit/treepath_scope.json", "w"), indent=1)
# summary
red = out["b1_v251_redo"]
rows_hit = {(x["id"], x["sc"]) for x in red if x["over"]}
print("1. B1 pylint v2.5.1 redo: scenario rows with tree-path tests counted as missing:", len({(x['id'], x['sc']) for x in red}),
      "| with tests the tool did not select:", len(rows_hit))
for tool in ("proviso", "traditional"):
    xs = [x for x in red if x["tool"] == tool and "selected" in x]
    if not xs: continue
    print(f"   {tool}: rows {len(xs)}, over-count per row {collections.Counter(x['over'] for x in xs)}, "
          f"selected mean {stx.mean(x['selected'] for x in xs):.1f} -> {stx.mean(x['selected_without'] for x in xs):.1f}, "
          f"time share mean {100*stx.mean(x['time_share'] for x in xs):.3f}% -> {100*stx.mean(x['time_share_without'] for x in xs):.3f}%, "
          f"median {100*stx.median(x['time_share'] for x in xs):.3f}% -> {100*stx.median(x['time_share_without'] for x in xs):.3f}%, "
          f"max row change {max(100*(x['time_share']-x['time_share_without']) for x in xs):.3f} pt, "
          f"missed among them {sum(len(x['missed_among_over']) for x in xs)}")
tc = out["v232_tree_check"]
print("2. v2.3.2 pylint rows checked:", collections.Counter(x["bench"] for x in tc), "| map tree != plain tree:",
      [(x["bench"], x["id"][:12], x.get("map_trees"), x.get("plain_trees")) for x in tc if not x.get("same", True)][:8],
      "| errors:", sum(1 for x in tc if "error" in x))
bm = out["b3_map_commit"]
print("3. B3 ok rows whose base commit is not the instance map's:", len(bm), collections.Counter(x["repo"] for x in bm),
      "counted:", sum(x["counted"] for x in bm))
