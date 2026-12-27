"""(user, 2026-12-17, second decisions, item 2) The ValueRTS v2.5.1 widening of the regeneration: every counted entry of
ValueRTS (`proviso`) run on v2.5.1 (the row's `proviso.version`), on a breaking scenario-pair, with no miss under either
rule, in B1, the B1 v2.5.1 redo, B1b and the B1b v2.5.1 redo (included instances only, audit A4). Not a sample. Written
and committed before any run; the 259 targets of audit/regen_sample.json are unchanged.

For each entry: the map its selection was made from, and whether that map is on disk. The original run's map is the
pair's covmap.json; the ValueRTS-only redo's is its own new map, <pair>/valuerts-v2.5.1/covmap.json, which the redo
did not keep for every pair. An entry whose map is gone cannot be regenerated without recording a map again (running
tests): it is listed with that reason. Its selection is stored (side file), so it stays re-scored as it is.

Time: the stored selection seconds (cold + warm, as the harness calls ValueRTS twice) plus a tree per pair
(PAIR_SETUP_S: checkout or the fixed commit rebuilt, the scenario applied, the map loaded), at the speed of the run that
stored them; the side lane is slower (SIDE_FACTOR, from the B1b sympy side-lane checks: a range is given).

  python3 research/v2/audit_regen_v251.py [OUT_JSON]   (default results/audit/regen_v251.json)
"""
import collections
import json
import os
import sys

V = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V)
import audit_unscored as U  # noqa: E402

BENCHES = {"B1", "B1 v2.5.1 redo", "B1b", "B1b v2.5.1 redo"}
PAIR_SETUP_S = 45
SIDE_FACTOR = (1.0, 2.0)


def map_path(x):
    d = U.pair_dir(x["bench"], x["project"], x["_r"])
    return os.path.join(d, "valuerts-v2.5.1", "covmap.json") if "redo" in x["bench"] else os.path.join(d, "covmap.json")


def main():
    out_p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(U.RES, "audit", "regen_v251.json")
    targets = []
    for x in U.entries():
        if x["tool"] != "proviso" or x["bench"] not in BENCHES or not x["breaking"] or U.has_miss(x):
            continue
        if x["bench"] == "B1b v2.5.1 redo" and not x["included"]:
            continue
        r = x["_r"]
        if (r.get("proviso") or {}).get("version") != "2.5.1":
            continue
        e = (r.get(x["scenario"]) or {}).get("tools", {}).get("proviso") or {}
        mp = map_path(x)
        targets.append({"bench": x["bench"], "project": x["project"], "id": x["id"], "scenario": x["scenario"],
                        "tool": "proviso", "proviso_commit": (r.get("proviso") or {}).get("commit"),
                        "selection_s": (e.get("selection_cold_s") or 0) + (e.get("selection_s") or 0),
                        "map": os.path.relpath(mp, U.W), "map_on_disk": os.path.exists(mp),
                        "pair_dir": os.path.relpath(U.pair_dir(x["bench"], x["project"], r), U.W)})
    runnable = [t for t in targets if t["map_on_disk"]]
    pairs = {(t["bench"], t["project"], t["id"]) for t in runnable}
    est = sum(t["selection_s"] for t in runnable) + PAIR_SETUP_S * len(pairs)
    by = collections.defaultdict(lambda: [0, 0])
    for t in targets:
        by[(t["bench"], t["project"])][0 if t["map_on_disk"] else 1] += 1
    out = {"rule": "any disagreement with the stored verdict: stop and tell the user (user, 2026-12-17)",
           "entries": len(targets), "with_map": len(runnable), "without_map": len(targets) - len(runnable),
           "pairs_with_map": len(pairs),
           "estimate_h": [round(est * f / 3600, 1) for f in SIDE_FACTOR],
           "by_bench_project": [{"bench": b, "project": p, "with_map": v[0], "without_map": v[1]}
                                for (b, p), v in sorted(by.items())],
           "targets": targets}
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    json.dump(out, open(out_p, "w"), indent=1)
    print({k: out[k] for k in ("entries", "with_map", "without_map", "pairs_with_map", "estimate_h")})
    for b in out["by_bench_project"]:
        print(b)


if __name__ == "__main__":
    main()
