"""Datasette v2.5 diagnosis, Q7 (read-only for the tool; 2026-11-30): re-record the map at P with v2.5 (this
checkout's src), normally (a control for recording noise), with PROVISO_OFF=mpshare and with PROVISO_OFF=mprecord at
recording time only; then v2.5's selection (no switch) on each map, scenarios S and F. Maps and selections go to
OUTDIR/<id12>/. Run from ~/devmap-tag-v2.5.  Usage: python drec.py OUTDIR ID12 [ID12 ...]"""
import json, os, sys, shutil, time
sys.path.insert(0, os.path.join(os.getcwd(), "research", "v2"))
import b1, pipeline as PL  # noqa: E402
out = sys.argv[1]
b1.use("datasette")
rows = {r["id"][:12]: r for r in b1.rows("datasette", any_version=True).values()}
os.environ.pop("PROVISO_OFF", None)
for c12 in sys.argv[2:]:
    r = rows[c12]
    p, c = r["parent"], r["id"]
    d = os.path.join(PL.WORK, "b1", c12)
    od = os.path.join(out, c12)
    os.makedirs(od, exist_ok=True)
    base = PL.jload(os.path.join(d, "base_outcomes.json"))
    u, _ = b1.universe_at(PL.jload(os.path.join(d, "covmap.json")), base, PL.failing(base), "plain")
    tree = PL.make_tree("diag-v25-rec", p)
    b1.use_targets(tree)
    if PL.CFG.get("sync"):
        PL.CFG["sync"](tree, PL.PY)
    for off in ("", "mpshare", "mprecord"):
        f = os.path.join(od, f"sel-{off or 'normal'}.json")
        if os.path.exists(f):
            continue
        mp = os.path.join(od, f"covmap-{off or 'normal'}.json")
        b1.to_parent(tree, p)
        shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
        if off:
            os.environ["PROVISO_OFF"] = off
        t = time.time()
        try:
            cov = b1.covmap_at(tree, mp, p, 4)
        finally:
            os.environ.pop("PROVISO_OFF", None)
        rec_s = round(time.time() - t, 1)
        res = {"id": c, "recording_off": off, "record_s": rec_s}
        for sc in ("S", "F"):
            b1.to_parent(tree, p)
            if sc == "S":
                b1.apply_source(tree, p, c)
            else:
                b1.apply_full(tree, p, c)
            s, why, cold, warm = b1._proviso(tree, cov, set(u))
            res[sc] = {"raw": b1._LAST_RAW[0], "n": None if s is None else len(s), "reason": why.get("reason")}
            print(time.strftime("%H:%M:%S"), c12, off or "normal", sc, res[sc]["n"], f"record {rec_s} s", flush=True)
        b1.to_parent(tree, p)
        json.dump(res, open(f, "w"))
