"""(user, 2026-12-18) Read-only check of share_scan.py's records against the stored rows: does the shortcut firing (as
recomputed) agree with the stored ValueRTS entry (full suite with the shortcut's reason)? Writes results/audit/share_check.json."""
import glob, json, os, collections
RES = os.path.expanduser("~/proviso-dev/research/v2/results"); OUT = os.path.expanduser("~/proviso-work/v2/share_scan")
def last(paths):
    d = {}
    for p in paths:
        for l in open(p):
            if l.strip():
                r = json.loads(l); d[r["id"]] = r
    return d
b1 = {}
for d in glob.glob(RES + "/b1/*/"):
    f = d + "valuerts-v2.5.1/rows.jsonl"
    if os.path.exists(f):
        b1.update(last([f]))
    else:   # projects run on v2.5.1 from the start (no redo): their own rows, v2.5.1 format only
        b1.update({k: v for k, v in last(glob.glob(d + "rows.w*.jsonl")).items()
                   if str(v.get("format", "")).endswith("2.5.1") or (v.get("proviso") or {}).get("version") == "2.5.1"})
b1b = last([RES + "/b1b/valuerts-v2.5.1/rows.jsonl"]); b1b.update({k: v for k, v in last(glob.glob(RES + "/b1b/rows.w*.jsonl")).items() if v.get("repo") == "sympy__sympy"})
b3 = last(glob.glob(RES + "/b3/rows.w*.jsonl"))
SHORT = "of the test time"
res = collections.Counter(); bad = []
def cmp(bench, rid, sc, rec, ent):
    s = ((rec.get(sc) or {}).get("off") or {}).get("share") or {}
    if not s.get("computed"):
        res[(bench, "no figure")] += 1; return
    st = (ent or {}).get("tools", {}).get("proviso") or {}
    stored_fires = bool(st.get("full")) and SHORT in str(st.get("reason") or "")
    if s["fires"] == stored_fires:
        res[(bench, "agrees")] += 1
    else:
        res[(bench, "differs")] += 1
        bad.append({"bench": bench, "row": rid, "sc": sc, "figure": s["share_pct"], "fires_now": s["fires"],
                    "stored_full": st.get("full"), "stored_reason": st.get("reason"), "stored_selected": st.get("selected")})
for f in glob.glob(OUT + "/b1/*/*.json"):
    x = json.load(open(f)); r = b1.get(x["id"])
    for sc in ("S", "F"):
        if sc in x: cmp("B1", x["id"][:12], sc, x, (r or {}).get(sc))
for f in glob.glob(OUT + "/b1b/*.json"):
    x = json.load(open(f)); cmp("B1b", x["id"], "R", x, (b1b.get(x["id"]) or {}).get("R"))
for f in glob.glob(OUT + "/b3/*.json"):
    x = json.load(open(f))
    if "id" in x: cmp("B3", x["id"], "A", x, (b3.get(x["id"]) or {}).get("A"))
json.dump({"counts": {f"{a} {b}": n for (a, b), n in sorted(res.items())}, "differs": bad},
          open(RES + "/audit/share_check.json", "w"), indent=1)
print(dict(sorted(res.items())))
for b in bad: print(b)
