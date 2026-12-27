"""statedeps_variants.py (user, 2026-12-21; PLAN.md 12a): diagnostic and variants V1-V4 of the shared-state closure on
the smoke cases that have recordings (1-2), from the recordings already made: no test is run. The harness walk
(v26_rerun.redo, as statedeps_run.py walks a case) is redone only to score each selection as section 12 scores it.

  python statedeps_variants.py      -> results/statedeps/variants.json (one entry per case and scope)

Run as the smoke cases ran (side slice; lanes/statedeps_loop.sh's gate). Not for any timing table.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile

import statedeps_run as SR   # sets sys.path and cwd as the smoke runs had them

R, SD = SR.R, SR.SD
CASES = SR.SMOKE[:2]   # case 3 (sympy-23950) left no recording (OOM at 2G, 2026-12-21 02:39Z)
STATIC = os.path.join(SR.HERE, "statedeps_static.py")
OUT = os.path.join(SR.RES, "variants.json")
TMPROOT = tempfile.gettempdir()
TMPPARTS = {"tmp", "temp", "_build", "build"}
RESULTS: list = []


def tmpish(path):
    parts = path.split(os.sep)
    return (path.startswith(TMPROOT + os.sep) or any(p in TMPPARTS or p.startswith("pytest-of-") for p in parts))


def kind(cell):
    return cell.split(":", 1)[0]


def graph(data):
    """Per test (recorded order): written cells (names) and read keys (indices)."""
    names = data["names"]
    index = {k: i for i, k in enumerate(names)}
    rk = {}   # cell index -> read-key indices it matches (statedeps.read_keys)

    def keys(ci):
        got = rk.get(ci)
        if got is None:
            got = rk[ci] = {index[k] for k in SD.read_keys(names[ci]) if k in index}
        return got
    return names, index, keys


def walk(data, changed, seed_filter=None, one_hop=False, drop=None):
    """The closure with a variant's rules. seed_filter(cell name) -> keep a seed's written cell; drop(cell name) -> the
    cell never spreads (V4); one_hop: added tests do not spread. Returns seeds, added, hop and chain per test."""
    names, index, keys = graph(data)
    changed = {tuple(c) for c in changed}
    best: dict[int, tuple] = {}   # read key -> (hops of writer, writer test, cell name)
    seeds, added, hop, chain = [], [], {}, {}
    for node in data["order"]:
        rec = data["tests"][node]
        seed = any(tuple(f) in changed for f in rec["f"])
        h = None
        if not seed:
            cand = [best[k] for k in rec["r"] if k in best]
            if cand:
                h = min(cand, key=lambda x: x[0])
        if seed:
            seeds.append(node)
            hop[node], chain[node] = 0, []
        elif h:
            added.append(node)
            hop[node] = h[0] + 1
            chain[node] = chain[h[1]] + [h[2]]
        else:
            continue
        if not seed and one_hop:
            continue
        for ci in rec["w"]:
            c = names[ci]
            if drop and drop(c):
                continue
            if seed and seed_filter and not seed_filter(c):
                continue
            for k in keys(ci):
                if k not in best or best[k][0] > hop[node]:
                    best[k] = (hop[node], node, c)
    return {"seeds": seeds, "added": added, "hop": hop, "chain": chain}


def static_targets(PL, tree, changed):
    p = subprocess.run([PL.PY, "-I", STATIC, tree, PL.CFG["pkg"], *[f"{f}:{l}" for f, l in changed]],
                       capture_output=True, text=True, timeout=600)
    if p.returncode:
        raise RuntimeError(p.stderr[-500:])
    return json.loads(p.stdout)


def can_write(st):
    G = {(m, n) for m, n in st["globals"]}
    A = set(st["attrs"])
    C = set(st["caches"])

    def ok(cell):
        k = kind(cell)
        if k == "g":
            _, m, n = cell.split(":", 2)
            return (m, n) in G or n in A
        if k == "c":
            return cell.rsplit(".", 1)[1] in A
        if k == "cache":
            return cell in C
        if k == "file":
            return st["files"]
        return False
    return ok


def diagnostic(data, cl, failing):
    names, index, keys = graph(data)
    seeds = set(cl["seeds"])
    seed_cells = sorted({names[ci] for n in seeds for ci in data["tests"][n]["w"]})
    by_kind = {}
    for c in seed_cells:
        by_kind[kind(c)] = by_kind.get(kind(c), 0) + 1
    readers_of_key = {}
    for n in data["order"]:
        for k in data["tests"][n]["r"]:
            readers_of_key.setdefault(k, set()).add(n)
    written = {ci for n in data["order"] for ci in data["tests"][n]["w"]}
    added = set(cl["added"])
    hubs = []
    for ci in written:
        rd = set().union(*[readers_of_key.get(k, set()) for k in keys(ci)]) if keys(ci) else set()
        hubs.append((len(rd), names[ci], len(rd & added)))
    hubs.sort(key=lambda x: (-x[0], x[1]))
    chains = {}
    for t in sorted(failing):
        if t in seeds:
            chains[t] = {"hops": 0, "cells": []}
        elif t in cl["hop"]:
            chains[t] = {"hops": cl["hop"][t], "cells": cl["chain"][t]}
        else:
            chains[t] = {"hops": None, "cells": "none" if t in data["tests"] else "not recorded"}
    hist = {}
    for v in chains.values():
        hist[str(v["hops"])] = hist.get(str(v["hops"]), 0) + 1
    return {"seed_tests": len(seeds), "seed_cells": len(seed_cells), "seed_cells_by_kind": by_kind,
            "hubs": [{"cell": c, "readers": r, "added_readers": a} for r, c, a in hubs[:10]],
            "failing_chains": chains, "hops_histogram": hist}


def hook(tree, cov, ctx, caches, rel):
    import pipeline as PL
    sc = SR.CUR.setdefault("scens", []).pop(0) if SR.CUR.get("scens") else SR.CUR["case"]["sc"]
    out, check = SR.ORIG_REDO(tree, cov, ctx, caches, rel)
    if sc != SR.CUR["case"]["sc"]:
        return out, check
    c = SR.CUR["case"]
    row = next(r for r in map(json.loads, open(os.path.join(SR.RES, "rows.jsonl")))
               if r["id"] == c["id"] and r["sc"] == c["sc"] and r.get("stage") == "smoke")
    res = {"id": c["id"], "sc": c["sc"], "reproduced": check["equal"], "at": SR.now(), "machine": "pc",
           "label": "exploratory (PLAN.md 12a)"}
    if not check["equal"]:
        RESULTS.append(res)
        return out, check
    default = out["v2.6.0"]["raw"]
    changed = {tuple(x) for x in row["changed_functions"]}
    failing = set(row["failing"])
    res["default"] = out["v2.6.0"]["entry"]
    res["order_in_file"] = out["v2.6.0+order"]["entry"]
    res["default_same_as_row"] = out["v2.6.0"]["entry"]["selected"] == row["default"]["selected"]
    st = static_targets(PL, tree, changed)
    res["static"] = {k: (v if k in ("files", "functions", "unresolved_changed") else len(v)) for k, v in st.items()}
    res["static_targets"] = st
    ok = can_write(st)
    case_dir = os.path.join(SR.WORK, c["bench"].lower(), c["project"],
                            c["id"].replace("/", "_").replace(":", "_") + "_" + c["sc"])
    for scope in ("touched", "all"):
        data = json.load(open(os.path.join(case_dir, f"{scope}.json")))
        base = walk(data, changed)
        ent = {"diagnostic": diagnostic(data, base, failing)}
        names = data["names"]
        seed_w = {names[ci] for n in base["seeds"] for ci in data["tests"][n]["w"]}
        ent["v2_seed_cells"] = sorted(x for x in seed_w if ok(x))
        variants = {
            "closure": base,
            "V1": walk(data, changed, one_hop=True),
            "V2": walk(data, changed, seed_filter=ok),
            "V3": walk(data, changed, seed_filter=ok, one_hop=True),
            "V4": walk(data, changed, seed_filter=ok, drop=lambda x: kind(x) == "file" and tmpish(x[5:])),
        }
        for v, w in variants.items():
            e = SR.score(ctx, tree, cov, rel, set(default) | set(w["added"]))
            ent[v] = {"added": len(w["added"]), "added_beyond_default": len(set(w["added"]) - set(default)),
                      "selected": e.get("selected"), "time_share": e.get("time_share"),
                      "missed_visible": e.get("missed_visible"), "missed": e.get("missed"),
                      "complete_visible": not e.get("missed_visible"), "complete": not e.get("missed"),
                      "less_time_than_order": (e.get("time_share") is not None
                                               and e["time_share"] < res["order_in_file"]["time_share"])}
        ent["closure_same_as_row"] = (ent["closure"]["added_beyond_default"]
                                      == len(row["closure"][scope]["added_beyond_default"]))
        res[scope] = ent
    RESULTS.append(res)
    SR.log("variants", c["id"][:60], {s: {v: (res[s][v]["complete_visible"], res[s][v]["time_share"])
                                          for v in ("closure", "V1", "V2", "V3", "V4")} for s in ("touched", "all")})
    return out, check


def main():
    SR.install("variants")
    for cid in CASES:
        c = next(x for x in SR.cases() if x["id"] == cid)
        SR.log("variants case", c["bench"], c["id"][:70], c["sc"])
        SR.run_case(c)

    with open(OUT + ".new", "w") as f:
        json.dump({"plan": "PLAN.md 12a", "cases": RESULTS}, f, indent=1, default=str)
    os.replace(OUT + ".new", OUT)
    SR.log("variants written", OUT, len(RESULTS))


_orig_run_case = SR.run_case


def _run_case(c):
    R.redo = hook
    return _orig_run_case(c)


SR.run_case = _run_case

if __name__ == "__main__":
    main()
