"""Q2/Q4/Q6 analysis of dsel.py's output (read-only). Per pair and scenario, on the plain-run universe: v2.3.2's
selection (v232w record), v2.5's on the stored v2.3.2 map, v2.5's on the v2.5 map, and v2.5's on the v2.5 map with each
v2.5-only rule off. The tests v2.5 (new map) adds over v2.3.2, by reason: always in the v2.5 map; dropped when one
v2.5 rule is off (that rule); still there with all four off (map difference or another selection change); and, for
the testimports rule, the test-side file that supplies the changed name."""
import json, os, sys, glob, collections
sys.path.insert(0, os.path.expanduser("~/devmap-tag-v2.5/research/v2"))
import b1, pipeline as PL  # noqa: E402
I = b1.I
W = PL.WORK if False else os.path.expanduser("~/proviso-work/v2")
b1.use("datasette")
D = os.path.join(W, "diag-ds")
tree_at = {}
rows = {r["id"][:12]: r for r in b1.rows("datasette", any_version=True).values()}
q1 = {x["id"]: x for x in json.load(open(os.path.join(D, "q1.json")))}
ALL4 = "testimports,clsnames,volatile,dyndoc"
out = []
for f in sorted(glob.glob(os.path.join(D, "sel", "*.json"))):
    s = json.load(open(f))
    c12 = s["id"][:12]
    d = os.path.join(W, "datasette", "b1", c12)
    base = json.load(open(os.path.join(d, "base_outcomes.json")))
    plain = {k: tt for k, (ok_, tt) in base.items()}
    cov_new = json.load(open(os.path.join(d, "valuerts-v2.5", "covmap.json")))
    cov_old = json.load(open(os.path.join(d, "covmap.json")))
    u, _ = b1.universe_at(cov_old, base, PL.failing(base), "plain")
    u = set(u)
    tot = sum(plain.get(n, 0) for n in u) or 1e-9
    rec = json.load(open(os.path.join(W, "datasette", "rescore", "v232w", f"{c12}.json")))
    fa = {k for k, x in cov_new["__fixtures__"].items() if x.get("always")}
    always_new = {t for t, v in cov_new.items() if not t.startswith("__") and (v.get("always") or set(v.get("fx", ())) & fa)}
    row = {"id": c12, "rank": q1[c12]["rank"]}
    for sc in ("S", "F"):
        x = rec[sc]
        v232 = u if x["sel"] is None else set(PL.within(set(x["ids"]) | set(x["whole"]), u))
        cut = lambda v: u if s[sc][v]["raw"] is None else set(PL.within(set(s[sc][v]["raw"]), u))
        sets = {k: cut(k) for k in s[sc]}
        pct = lambda ss: (round(100 * len(ss) / len(u), 1), round(100 * sum(plain.get(n, 0) for n in ss) / tot, 1))
        new = sets["new|"]
        added = new - v232
        reasons = collections.Counter()
        per = {}
        for t in added:
            r = []
            if t in always_new:
                r.append("always in the v2.5 map")
            for rule in ("testimports", "clsnames", "volatile", "dyndoc"):
                if t not in sets[f"new|{rule}"]:
                    r.append(f"rule {rule}")
            if not r:
                r.append("in v2.5's selection with the four v2.5 rules off" if t in sets[f"new|{ALL4}"] else "only with several rules on")
            reasons[" + ".join(r)] += 1
            per[t] = r
        removed = v232 - new
        # testimports: the test-side files that name a changed value
        keys = s[sc]["new|"]["import_state_changed"]
        attrs = sorted({k.rsplit(":", 1)[-1].rsplit(".", 1)[-1] for k in keys})
        supply = collections.Counter()
        if any("rule testimports" in r for r in per.values()):
            if tree_at.get("c") != c12:   # the pair's parent, in a tree of its own (S changes no test file)
                tree = PL.make_tree("diag-v25-names", s["parent"] if "parent" in s else rows[c12]["parent"])
                tree_at["c"] = c12
            cache = {}
            for t in [t for t, r in per.items() if "rule testimports" in r]:
                tf = t.split("::", 1)[0]
                if tf not in cache:
                    own = set(I._file_names(os.path.join(tree, tf)))
                    src = [g for g in I._test_side_imports(tree, tf) if set(I._file_names(os.path.join(tree, g))) & set(attrs)]
                    cache[tf] = (sorted(own & set(attrs)), src)
                for g in cache[tf][1]:
                    supply[g] += 1
        row[sc] = {"v232": pct(v232), "v25_stored_map": pct(sets["stored|"]), "v25_new_map": pct(new),
                   "v25_stored_all4_off": pct(sets[f"stored|{ALL4}"]), "v25_new_all4_off": pct(sets[f"new|{ALL4}"]),
                   **{f"v25_new_{rl}_off": pct(sets[f"new|{rl}"]) for rl in ("testimports", "clsnames", "volatile", "dyndoc")},
                   "full": {k: s[sc][k]["raw"] is None for k in s[sc]}, "reasons": {k: s[sc][k]["reason"] for k in s[sc] if s[sc][k]["reason"]},
                   "v232_reason": x.get("reason"),
                   "added": len(added), "removed": len(removed), "added_by_reason": dict(reasons.most_common()),
                   "changed_functions": len(s[sc]["new|"]["changed_functions"]), "import_state_changed": keys[:20],
                   "changed_attrs": attrs[:20], "testimports_supplied_by": supply.most_common(6),
                   "new_equals_stored": sets["new|"] == sets["stored|"],
                   "new_vs_stored_diff": (len(sets["new|"] - sets["stored|"]), len(sets["stored|"] - sets["new|"]))}
    out.append(row)
    print(json.dumps(row)[:3000], flush=True)
json.dump(out, open(os.path.join(D, "q24.json"), "w"), indent=1)
