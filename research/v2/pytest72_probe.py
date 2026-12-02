"""pytest72_probe.py (user, 2026-12-02): read-only for the real environments. B1b's pytest 7.2 group gave no outcomes
because its SWE environment lacks `py` (ENV_NOTES.md). In a scratch copy of that environment with py 1.11.0 added (as
the 7.0 and 7.1 environments have), one instance's plain suite as B1b runs it (b1b.fixed_tree, pipeline.run_tests, the
repository's suite limit): does it collect, the failing share at base, the suite's seconds, and whether it meets B1b's
inclusion rule. No tool runs.

  pytest72_probe.py SCRATCH_PYTHON INSTANCE_ID   -> <PROVISO_WORK>/pytest72/<instance>.json"""
from __future__ import annotations

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipeline as PL  # noqa: E402


def main(py, iid):
    import b1b as B
    import swe_probe as P
    meta = P.load_instances()
    x = meta[iid]
    repo = iid.rsplit("-", 1)[0]
    B.configure(repo, py)   # the scratch copy, not the real environment
    tree, f, inst = B.fixed_tree(x, 7)
    d = os.path.join(os.environ["PROVISO_WORK"], "pytest72")
    os.makedirs(d, exist_ok=True)
    t = time.time()
    base = PL.run_tests(tree, os.path.join(d, f"{iid}-base.json"), timeout=B.run_limit())
    secs = round(time.time() - t, 1)
    plain = {k: tt for k, (ok_, tt) in base.items()}
    fail = PL.failing(base)
    universe = [n for n in base if n not in fail]
    r = {"status": "ok" if base else "skip", "base_tests": len(base), "base_failing": len(fail),
         "universe_s": round(sum(plain.get(n, 0) for n in universe), 2)}
    inc = B.inclusion(r)
    f2p = json.loads(x["FAIL_TO_PASS"]) if isinstance(x["FAIL_TO_PASS"], str) else x["FAIL_TO_PASS"]
    res = {"instance": iid, "python": py, "installed": not inst, "collects": bool(base), "tests": len(base),
           "failing": len(fail), "failing_share": round(len(fail) / max(1, len(base)), 4), "suite_s": secs,
           "universe_s": r["universe_s"], "inclusion": inc,
           "fail_to_pass_at_fixed": {"n": len(f2p), "collected": sum(1 for t_ in f2p if t_ in base),
                                     "failing": sorted(t_ for t_ in f2p if t_ in fail)[:10]},
           "no_outcomes": PL.LAST_NO_OUTCOMES[0]}
    json.dump(res, open(os.path.join(d, f"{iid}.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "no_outcomes"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
