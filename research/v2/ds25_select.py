"""Datasette v2.5 diagnosis (read-only; 2026-11-30): ValueRTS v2.5's selection (this checkout's src) on the stored
v2.3.2 map and on the v2.5 redo map, and on the v2.5 map with each v2.5-only selection rule switched off
(PROVISO_OFF, evaluation switches), for the given pairs; the tree prepared as valuerts_only.py prepares it.
Run from ~/devmap-tag-v2.5.  Usage: python dsel.py OUTDIR ID12 [ID12 ...]"""
import json, os, sys, shutil, time
sys.path.insert(0, os.path.join(os.getcwd(), "research", "v2"))
import b1, pipeline as PL  # noqa: E402
I = b1.I
out = sys.argv[1]
VARIANTS = [("new", ""), ("stored", ""), ("new", "testimports"), ("new", "clsnames"), ("new", "volatile"),
            ("new", "dyndoc"), ("new", "testimports,clsnames,volatile,dyndoc"),
            ("stored", "testimports,clsnames,volatile,dyndoc")]
b1.use("datasette")
rows = {r["id"][:12]: r for r in b1.rows("datasette", any_version=True).values()}
for c12 in sys.argv[2:]:
    f = os.path.join(out, f"{c12}.json")
    if os.path.exists(f):
        continue
    r = rows[c12]
    p, c = r["parent"], r["id"]
    d = os.path.join(PL.WORK, "b1", c12)
    maps = {"stored": PL.jload(os.path.join(d, "covmap.json")), "new": PL.jload(os.path.join(d, "valuerts-v2.5", "covmap.json"))}
    base = PL.jload(os.path.join(d, "base_outcomes.json"))
    u, _ = b1.universe_at(maps["stored"], base, PL.failing(base), "plain")
    tree = PL.make_tree("diag-v25", p)
    b1.use_targets(tree)
    if PL.CFG.get("sync"):
        PL.CFG["sync"](tree, PL.PY)
    shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
    res = {"id": c, "universe": len(u)}
    for sc in ("S", "F"):
        b1.to_parent(tree, p)
        if sc == "S":
            b1.apply_source(tree, p, c)
        else:
            b1.apply_full(tree, p, c)
        res[sc] = {}
        for m, off in VARIANTS:
            t = time.time()
            s, why, cold, warm = b1._proviso(tree, maps[m], set(u), off or None)
            raw = b1._LAST_RAW[0]
            res[sc][f"{m}|{off}"] = {"raw": raw, "n": None if s is None else len(s), "reason": why.get("reason"),
                                    "changed_functions": why.get("changed_functions", []),
                                    "import_state_changed": why.get("import_state_changed", []),
                                    "shared_test_code": why.get("shared_test_code", []),
                                    "agent_tests": why.get("agent_tests", []),
                                    "why_keys": sorted(why), "secs": round(time.time() - t, 1)}
            print(time.strftime("%H:%M:%S"), c12, sc, m, off or "-", res[sc][f"{m}|{off}"]["n"], why.get("reason"), flush=True)
    b1.to_parent(tree, p)
    json.dump(res, open(f + ".tmp", "w"))
    os.replace(f + ".tmp", f)
