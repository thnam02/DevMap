"""(user, 2026-12-17, decision 1) The entries whose selection is regenerated from stored inputs and re-scored with
audit_rescore.py's rules: the 59 counted entries with a miss that audit part 3 could not re-score, plus a random sample of
200 counted entries WITHOUT a miss from the same not-re-scorable set. Ids are written and committed before any run.

Scope of both lists (the same as the 59, audit_unscored.py's `missed_not_rescorable`): ValueRTS (proviso,
proviso-v2.3.2), testmon and NameRTS; counted entries of breaking scenario-pairs; B1, B1 v2.5.1 redo, B1b and the B1b
v2.5.1 redo (included instances only, audit A4). Only a breaking pair has a verdict that can disagree with the stored
one. Held-out and B3 are out of scope (the 59 hold none).

The sample: seed 20261217, `random.Random(SEED)`; strata (benchmark, tool) in proportion to the pool, largest remainder
rounding (ties by stratum name); within a stratum the pool is sorted by (project, id, scenario) and `rng.sample` drawn
stratum by stratum in sorted stratum order.

  python3 research/v2/audit_regen_sample.py [OUT_JSON]   (default results/audit/regen_sample.json)
"""
import collections
import json
import os
import random
import sys

V = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V)
import audit_unscored as U  # noqa: E402

SEED = 20261217
N_SAMPLE = 200
TOOLS = {"proviso", "proviso-v2.3.2", "testmon", "namerts"}
BENCHES = {"B1", "B1 v2.5.1 redo", "B1b", "B1b v2.5.1 redo"}
KEYS = ("bench", "project", "id", "scenario", "tool", "why", "miss_visible", "miss", "selection_s", "format")


def in_scope(x):
    return (x["why"] and x["tool"] in TOOLS and x["bench"] in BENCHES and x["breaking"]
            and not (x["bench"] == "B1b v2.5.1 redo" and not x["included"]))


def allocate(sizes, n):
    tot = sum(sizes.values())
    quota = {k: n * v / tot for k, v in sizes.items()}
    got = {k: int(q) for k, q in quota.items()}
    rest = n - sum(got.values())
    for k in sorted(quota, key=lambda k: (-(quota[k] - got[k]), k))[:rest]:
        got[k] += 1
    return got


def main():
    out_p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(U.RES, "audit", "regen_sample.json")
    ents = [x for x in U.entries() if in_scope(x)]
    with_miss = [x for x in ents if U.has_miss(x)]
    pool = [x for x in ents if not U.has_miss(x)]
    strata = collections.defaultdict(list)
    for x in pool:
        strata[(x["bench"], x["tool"])].append(x)
    alloc = allocate({k: len(v) for k, v in strata.items()}, N_SAMPLE)
    rng = random.Random(SEED)
    sample = []
    for k in sorted(strata):
        members = sorted(strata[k], key=lambda x: (x["project"], x["id"], x["scenario"]))
        sample += rng.sample(members, alloc[k])
    pick = lambda x: {k: x[k] for k in KEYS} | {"pair_dir": os.path.relpath(U.pair_dir(x["bench"], x["project"], x["_r"]), U.W)}
    out = {"seed": SEED, "rule": "any disagreement with the stored verdict (visible or original rule): stop and tell the "
                                 "user; nothing is corrected without the user's go (user, 2026-12-17)",
           "scope": __doc__.split("Scope of both lists ")[1].split("\n\nThe sample")[0].replace("\n", " "),
           "with_miss": [pick(x) for x in with_miss],
           "pool_without_miss": len(pool),
           "strata": [{"bench": k[0], "tool": k[1], "pool": len(strata[k]), "drawn": alloc[k]} for k in sorted(strata)],
           "sample_without_miss": [pick(x) for x in sample]}
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    json.dump(out, open(out_p, "w"), indent=1)
    print(len(with_miss), "with a miss;", len(pool), "in the pool without;", len(sample), "drawn")
    for s in out["strata"]:
        print(s)
    print(out_p)


if __name__ == "__main__":
    main()
