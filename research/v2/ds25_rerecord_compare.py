"""Q7 analysis of drec.py's output (read-only): per pair, the map recorded normally (again), with
PROVISO_OFF=mpshare and with PROVISO_OFF=mprecord at recording time, against the redo map: always tests, worker
groups, unrecorded tests, per-test function differences, and v2.5's selection (S, F) on each."""
import json, os, glob
W = os.path.expanduser("~/proviso-work/v2")
D = f"{W}/diag-ds/rec"


def st(m):
    tests = {k: v for k, v in m.items() if not k.startswith("__")}
    fx = m.get("__fixtures__", {})
    fa = {k for k, x in fx.items() if x.get("always")}
    al = {t for t, v in tests.items() if v.get("always") or set(v.get("fx", ())) & fa}
    return tests, al, sum(k.startswith("<workers>") for k in fx), sum(bool(v.get("unrecorded")) for v in tests.values())


out = []
for d in sorted(glob.glob(f"{D}/*/")):
    c = os.path.basename(d.rstrip("/"))
    redo = json.load(open(f"{W}/datasette/b1/{c}/valuerts-v2.5/covmap.json"))
    rt, ra, rg, ru = st(redo)
    row = {"id": c, "redo": {"always": len(ra), "groups": rg, "unrecorded": ru}}
    for v in ("normal", "mpshare", "mprecord"):
        if not os.path.exists(f"{d}/sel-{v}.json"):
            continue
        m = json.load(open(f"{d}/covmap-{v}.json"))
        s = json.load(open(f"{d}/sel-{v}.json"))
        t, a, g, u = st(m)
        diff = sum({tuple(x) for x in t[k].get("funcs", [])} != {tuple(x) for x in rt[k].get("funcs", [])} for k in set(t) & set(rt))
        row[v] = {"tests": len(t), "always": len(a), "always_vs_redo": (sorted(a - ra)[:3], sorted(ra - a)[:3]), "groups": g, "unrecorded": u,
                  "tests_with_other_funcs_than_redo": diff, "record_s": s["record_s"],
                  "S": s["S"]["n"], "F": s["F"]["n"], "S_full": s["S"]["raw"] is None, "F_full": s["F"]["raw"] is None,
                  "S_reason": s["S"]["reason"], "F_reason": s["F"]["reason"]}
    out.append(row)
    print(json.dumps(row))
json.dump(out, open(f"{W}/diag-ds/q7.json", "w"), indent=1)
