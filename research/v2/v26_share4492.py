"""Read-only: the early shortcut's figure on the 4492 map as the identity runs saw it (raw) and as the stored
12-03 redo saw it (ids renamed by valuerts_only._retree_map), with the same formula and v2.5.1's _DepView."""
import json, os, re, sys
H = os.path.expanduser("~")
sys.path.insert(0, H + "/devmap-v251-6de5486/src")
from dc_engine import impact as I
W = H + "/proviso-work/v2"
mp = W + "/b1b-pylint-dev__pylint/b1b/pylint-dev__pylint-4492/valuerts-v2.5.1/covmap.json"
cov = json.load(open(mp))
idr = json.load(open(H + "/proviso-dev/research/v2/results/v26/identity_pylint_b1b-4492_v251.json"))
funcs = {tuple(x) for x in idr["runs"][0]["early_share"]["edited"]}
print("funcs", len(funcs))
def share(c, label):
    dep = I._DepView(c)
    times = {n: (v.get("time") or 0) for n, v in dep.tests.items()}
    tot = sum(times.values()); reach = [n for n in times if dep.reaches(n, funcs, "funcs")]
    rs = sum(times[n] for n in reach)
    print(f"{label}: tests {len(times)} reaching {len(reach)} reached {rs:.4f} of {tot:.4f} s = {100*rs/tot:.3f}%")
    return set(reach)
a = share(cov, "map as stored (identity runs, Track C)")
# where tree paths occur in the map
rx = re.compile(r"/[^/\s\[\]'\"]+/trees/[^/\s\[\]'\"]+")
keys_t = [k for k in cov if not k.startswith("__") and rx.search(k)]
fx = cov.get("__fixtures__") or {}
fx_t = [k for k in fx if rx.search(k)]
print("test ids with a tree path", len(keys_t), "fixture keys with a tree path", len(fx_t))
print(" e.g.", (keys_t[:1] or fx_t[:1]))
trees = sorted({m.group(0) for k in keys_t + fx_t for m in rx.finditer(k)})
print(" trees named", trees[:5])
# the 12-03 redo: its own tree renamed to the plain run's tree (any worker tree stands in)
up = re.sub(r"/trees/[^/]+$", "/trees/w0", trees[0]) if trees else None
rt = (lambda n: rx.sub(up, n)) if up else (lambda n: n)
cov2 = {(k if k.startswith("__") else rt(k)): v for k, v in cov.items()}
if isinstance(cov.get("__fixtures__"), dict):
    cov2["__fixtures__"] = {rt(k): v for k, v in cov["__fixtures__"].items()}
b = share(cov2, "map with ids renamed (the stored redo's view)")
print("lost by the rename:", len(a) - len(b), "tests;", sorted(a - b)[:3])
# do test entries point to fixture records by key, and do those references hold tree paths?
refs = 0
for k, v in cov.items():
    if k.startswith("__"): continue
    s = json.dumps(v)
    if "/trees/" in s: refs += 1
print("test entries whose value names a tree path:", refs)
