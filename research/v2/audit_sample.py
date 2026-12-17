"""(user, 2026-12-17) Audit part 2: the fresh-run sample, drawn before any part 2 run and before looking at any result
of the sampled cases.

20 cases per benchmark (B1, B1-H, B1b, B3), at random from the counted cases, seed 20261217; for B1b and B3, sympy cases
added at random up to 3 if the sample has fewer. Counted cases (as audit_part1.py buckets them):
  B1    pairs whose last row in results/b1/<p>/rows.w*.jsonl has status ok (the 12 B1 projects)
  B1-H  pairs whose last row in results/heldout/b1/<p>/rows.w*.jsonl has status ok
  B1b   instances whose last row in results/b1b/rows.w*.jsonl has status ok, R with tools, inclusion.included
        (sympy limited to its fixed first 25, as b1b.SUBSET)
  B3    cases whose last b3_format 2 row in results/b3/rows.w*.jsonl has status ok, reproduced, inclusion.included
Procedure: one random.Random(20261217); per benchmark in the order above, the sorted counted ids, rng.sample(ids, 20);
then, for B1b and B3, rng.sample of the sympy counted ids not drawn, as many as needed to reach 3.

  python3 research/v2/audit_sample.py [OUT_JSON]   (default results/audit/sample.json)
"""
import glob
import json
import os
import random
import re
import sys

V = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(V, "results")
SEED = 20261217
B1_PROJECTS = "pvlib pygments loguru datasette sqlglot pylint seaborn sympy sphinx xarray dask sqlalchemy".split()
NOT_RUNNABLE = {"pylint-dev__pylint-8683", "pylint-dev__pylint-8757", "pylint-dev__pylint-8799",
                "pylint-dev__pylint-8819", "pytest-dev__pytest-8250"}


def rows_files(d):
    return sorted(glob.glob(os.path.join(d, "rows.w*.jsonl")), key=lambda f: int(re.search(r"w(\d+)", os.path.basename(f)).group(1)))


def last(paths, keep=lambda r: True):
    out = {}
    for p in paths:
        for l in open(p):
            if l.strip():
                r = json.loads(l)
                if keep(r):
                    out[r["id"]] = r
    return out


def counted():
    b1 = sorted(f"{p}/{i}" for p in B1_PROJECTS for i, r in last(rows_files(os.path.join(RES, "b1", p))).items()
                if r.get("status") == "ok")
    hd = os.path.join(RES, "heldout", "b1")
    b1h = sorted(f"{p}/{i}" for p in sorted(os.listdir(hd)) if os.path.isdir(os.path.join(hd, p))
                 for i, r in last(rows_files(os.path.join(hd, p))).items() if r.get("status") == "ok")
    planned = [l.split()[0] for l in open(os.path.join(RES, "b1b", "sample_list.txt")) if l.strip()]
    sym = [x for x in planned if x.startswith("sympy__sympy-")]
    allowed = set(x for x in planned if not x.startswith("sympy__sympy-")) | set(sym[:25])
    b1b = sorted(i for i, r in last(rows_files(os.path.join(RES, "b1b"))).items()
                 if i in allowed and i not in NOT_RUNNABLE and r.get("status") == "ok"
                 and "tools" in (r.get("R") or {}) and (r.get("inclusion") or {}).get("included"))
    b3 = sorted(i for i, r in last(rows_files(os.path.join(RES, "b3")), lambda r: r.get("b3_format") == 2).items()
                if r.get("status") == "ok" and r.get("reproduced") and (r.get("inclusion") or {}).get("included"))
    return {"B1": b1, "B1-H": b1h, "B1b": b1b, "B3": b3}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, "audit", "sample.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    C = counted()
    rng = random.Random(SEED)
    res = {"seed": SEED, "population": {k: len(v) for k, v in C.items()}, "sample": {}, "sympy_added": {}}
    for b in ("B1", "B1-H", "B1b", "B3"):
        s = rng.sample(C[b], 20)
        add = []
        if b in ("B1b", "B3"):
            is_sym = (lambda x: x.startswith("sympy__sympy-"))
            k = sum(map(is_sym, s))
            if k < 3:
                pool = [x for x in C[b] if is_sym(x) and x not in s]
                add = rng.sample(pool, min(3 - k, len(pool)))
        res["sample"][b] = s + add
        res["sympy_added"][b] = add
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({"population": res["population"], "sympy_added": res["sympy_added"]}))
    for b, ids in res["sample"].items():
        print(b, len(ids))
        for x in ids:
            print("  ", x)


if __name__ == "__main__":
    main()
