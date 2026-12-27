"""cloud/cmp40_compare.py (tier 1 d; B1C_PREREG.md "Worker count on the ten finished projects" (b)): per pair of the 40
declared in results/b1c/loadcheck/kinds-20261223/cmp40.json, the stored 31-worker run (kept before the reruns in
proviso-work/v2/kept/cmp40-31w-20261223/PROJECT-rRANK-ID12) against the 11-worker re-recording (cloud/cmp40lane.sh:
PL.WORK/b1c-cmp40/b1/ID12, row in results/b1c/PROJECT/tools-cmp40.jsonl): the recorded map (tests; per test the
functions, classes, always-run flag, values; the global and fixture parts) and ValueRTS's selection in S and F.
"identical" or the differences, per pair. Test times and outcomes are not part of the map compared ("time" is a
measurement; "ok" is reported beside, as a count). Read only; nothing is scored and no tool is compared with another.

python3 cloud/cmp40_compare.py [--out FILE]   (default results/b1c/loadcheck/cmp40/compare.jsonl, one line per pair)
"""
import json
import os
import sys

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
KEPT = os.path.join(W, "kept", "cmp40-31w-20261223")
# the round writes under the project's work folder: PL.WORK/b1c-cmp40/b1/ID12 with PL.WORK = W/PROJECT (b1c_tools.py)
PAIRS = os.path.join(V, "results", "b1c", "loadcheck", "kinds-20261223", "cmp40.json")
# (user, 2026-12-24 ~05:45Z) --a-round R and --b-round R2: the same comparison between two 11-worker rounds (cmp40 against
# cmp40b, the 11-against-11 control). Default: the kept 31-worker run (a) against round cmp40 (b). Field names keep
# "_31" for side a and "_11" for side b.
A_ROUND = sys.argv[sys.argv.index("--a-round") + 1] if "--a-round" in sys.argv else None
B_ROUND = sys.argv[sys.argv.index("--b-round") + 1] if "--b-round" in sys.argv else "cmp40"
MAP_KEYS = ("funcs", "classes", "always", "fx")      # what is recorded per test; "time" and "ok" are measurements


def load(p):
    with open(p) as fh:
        return json.load(fh)


def canon(v):
    return json.dumps(v, sort_keys=True)


def newest_row(project, rank, rnd=None):
    f = os.path.join(V, "results", "b1c", project, f"tools-{rnd or B_ROUND}.jsonl")
    best = None
    for line in open(f) if os.path.exists(f) else []:
        r = json.loads(line)
        if r.get("rank") == rank and (best is None or r.get("start", "") > best.get("start", "")):
            best = r
    return best


def compare_pair(project, x):
    rank, cid = x["rank"], x["id"]
    out = {"project": project, "rank": rank, "id": cid, "breaking": x.get("breaking")}
    kd = os.path.join(KEPT, f"{project}-r{rank}-{cid[:12]}") if A_ROUND is None else \
        os.path.join(W, project, f"b1c-{A_ROUND}", "b1", cid[:12])
    nd = os.path.join(W, project, f"b1c-{B_ROUND}", "b1", cid[:12])
    out["a"], out["b"] = A_ROUND or "kept 31-worker", B_ROUND
    if A_ROUND is not None:
        ra = newest_row(project, rank, A_ROUND)
        if ra is None or ra.get("status") != "ok" or not os.path.exists(os.path.join(kd, "covmap.json")):
            out["verdict"] = "not run yet"
            return out
    row = newest_row(project, rank)
    out["row"] = None if row is None else {k: row.get(k) for k in ("start", "status", "error", "workers", "record_again")}
    if row is None or row.get("status") == "error" or not os.path.exists(os.path.join(nd, "covmap.json")):
        out["verdict"] = "not run yet" if row is None else "no 11-worker map"
        return out
    if not row.get("record_again") or str(row.get("workers")) != "11":
        out["verdict"] = "row is not an 11-worker re-recording"
        return out
    a, b = load(os.path.join(kd, "covmap.json")), load(os.path.join(nd, "covmap.json"))
    ta = {k for k in a if not k.startswith("__")}
    tb = {k for k in b if not k.startswith("__")}
    d = {"tests_31": len(ta), "tests_11": len(tb), "only_31": sorted(ta - tb)[:20], "only_31_n": len(ta - tb),
         "only_11": sorted(tb - ta)[:20], "only_11_n": len(tb - ta)}
    per_key = {}
    for k in MAP_KEYS:
        diff = sorted(t for t in ta & tb if canon(a[t].get(k)) != canon(b[t].get(k)))
        per_key[k] = {"n": len(diff), "first": diff[:10]}
    d["per_test_differences"] = per_key
    d["ok_differs_n"] = sum(1 for t in ta & tb if a[t].get("ok") != b[t].get("ok"))
    for part in ("__global__", "__fixtures__"):
        pa, pb = a.get(part) or {}, b.get(part) or {}
        if part == "__global__":
            d[part] = {k: canon(pa.get(k)) == canon(pb.get(k)) for k in sorted(set(pa) | set(pb))}
        else:
            ka, kb = set(pa), set(pb)
            d[part] = {"only_31_n": len(ka - kb), "only_11_n": len(kb - ka),
                       "differ_n": sum(1 for k in ka & kb if canon(pa[k]) != canon(pb[k]))}
    sel = {}
    for s in ("S", "F"):
        fa, fb = os.path.join(kd, f"{s}_selections.json"), os.path.join(nd, f"{s}_selections.json")
        if not (os.path.exists(fa) and os.path.exists(fb)):
            sel[s] = {"missing": [f for f in (fa, fb) if not os.path.exists(f)]}
            continue
        xa, xb = set(load(fa).get("proviso") or []), set(load(fb).get("proviso") or [])
        sel[s] = {"n_31": len(xa), "n_11": len(xb), "only_31": sorted(xa - xb)[:10], "only_31_n": len(xa - xb),
                  "only_11": sorted(xb - xa)[:10], "only_11_n": len(xb - xa)}
    d["selection"] = sel
    same_map = (not d["only_31_n"] and not d["only_11_n"] and all(v["n"] == 0 for v in per_key.values())
                and all(d["__global__"].values()) and not any(d["__fixtures__"].values()))
    same_sel = all(v.get("only_31_n") == 0 and v.get("only_11_n") == 0 for v in sel.values())
    out.update(d)
    out["verdict"] = "identical" if same_map and same_sel else (
        "map differs" if not same_map and same_sel else "selection differs" if same_map else "map and selection differ")
    return out


def main():
    dest = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(
        V, "results", "b1c", "loadcheck", "cmp40", "compare.jsonl" if A_ROUND is None and B_ROUND == "cmp40" else
        f"compare-{A_ROUND or 'kept31'}-{B_ROUND}.jsonl")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    doc = load(PAIRS)
    rows = [compare_pair(p, x) for p, xs in doc.items() for x in xs]
    with open(dest + ".new", "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    os.replace(dest + ".new", dest)
    from collections import Counter
    print(len(rows), dict(Counter(r["verdict"] for r in rows)))
    for r in rows:
        if r["verdict"] not in ("identical", "not run yet"):
            print(r["project"], r["rank"], r["verdict"])


if __name__ == "__main__":
    main()
