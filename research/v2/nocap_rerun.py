"""nocap_rerun.py (user, 2026-12-02): read-only. Plain runs only, with no address-space cap (PROVISO_MEM_LIMIT_GB=0), of
pairs and instances that were skipped because the plain run gave no outcomes: does the suite give outcomes without the
cap? No tool runs; no row is written.

  nocap_rerun.py b1 PROJECT PAIR12           the plain run at the pair's parent (B1's way: tree at P, pipeline.run_tests)
  nocap_rerun.py b1b INSTANCE_ID             the plain run at the instance's fixed version (B1b's way: b1b.fixed_tree)
-> <PROVISO_WORK>/nocap/<id>.json: outcomes count, failing count, seconds"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ["PROVISO_MEM_LIMIT_GB"] = "0"   # no address-space cap
import b1  # noqa: E402
import pipeline as PL  # noqa: E402


def _save(rec):
    d = os.path.join(os.environ["PROVISO_WORK"], "nocap")
    os.makedirs(d, exist_ok=True)
    json.dump(rec, open(os.path.join(d, f"{rec['id']}.json"), "w"), indent=1)
    print(json.dumps(rec), flush=True)


def _run(tree, out):
    t = time.time()
    try:
        o = PL.run_tests(tree, out, timeout=int(os.environ.get("PROVISO_TEST_TIMEOUT", "3600")))
        timeout = False
    except subprocess.TimeoutExpired:
        o, timeout = {}, True
    return {"cap": "none", "mem_limit_gb": PL.mem_limit_gb(), "outcomes": len(o or {}),
            "failing": len(PL.failing(o or {})), "timeout": timeout, "secs": round(time.time() - t)}


def b1_pair(name, pair):
    b1.use(name)
    r = next(r for r in b1.rows(name, any_version=True).values() if r["id"].startswith(pair))
    tree = PL.make_tree("nocap", r["parent"])
    b1.use_targets(tree)
    b1.to_parent(tree, r["parent"])
    out = os.path.join(os.environ["PROVISO_WORK"], "nocap", f"{pair}-outcomes.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    _save({"id": pair, "set": "b1", "project": name, "parent": r["parent"], "row_why": r.get("why"), **_run(tree, out)})


def b1b_instance(iid):
    import b1b as B
    import swe_probe as P
    meta, envs = P.load_instances(), B.envs_ok()
    x = meta[iid]
    repo = iid.rsplit("-", 1)[0]
    B.configure(repo, envs[(repo, x["version"])])
    tree, f, inst = B.fixed_tree(x, 9)
    if not any(os.path.exists(os.path.join(tree, t_)) for t_ in PL.CFG["targets"]):
        alt = os.path.join(PL.CFG["pkg"], "tests")
        if os.path.isdir(os.path.join(tree, alt)):
            PL.CFG["targets"] = [alt]
    out = os.path.join(os.environ["PROVISO_WORK"], "nocap", f"{iid}-outcomes.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    _save({"id": iid, "set": "b1b", "repo": repo, "version": x["version"], "installed": not inst, **_run(tree, out)})


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "b1":
        b1_pair(a[1], a[2])
    elif a[0] == "b1b":
        b1b_instance(a[1])
    else:
        sys.exit(__doc__)
