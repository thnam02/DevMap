"""statedeps_profile.py (user, 2026-12-21; PLAN.md 12a D): one profiling run of smoke case 2 (sphinx-9591) at its
base: the recorder alone once, then the recorder with the plugin in touched mode and the timing plugin sdprof.py.
Walks the case as statedeps_run.py does (the same harness, tree, base, command); nothing of it is used for any selection.

  python statedeps_profile.py      -> results/statedeps/profile.json

Run as the smoke cases ran (side slice; lanes/statedeps_loop.sh's gate). Indicative only; not for any timing table.
"""
from __future__ import annotations

import json
import os

import statedeps_run as SR

R = SR.R
CASE = SR.SMOKE[1]
OUT = os.path.join(SR.RES, "profile.json")
GOT: dict = {}


def hook(tree, cov, ctx, caches, rel):
    import pipeline as PL
    sc = SR.CUR.setdefault("scens", []).pop(0) if SR.CUR.get("scens") else SR.CUR["case"]["sc"]
    out, check = SR.ORIG_REDO(tree, cov, ctx, caches, rel)
    if sc != SR.CUR["case"]["sc"] or GOT:
        return out, check
    base = SR.git(tree, "rev-parse", "HEAD").stdout.strip()
    d = os.path.join(SR.WORK, "profile", "sphinx-9591")
    os.makedirs(d, exist_ok=True)
    prof = os.path.join(d, "sdprof.json")
    GOT["alone"] = {k: v for k, v in SR.record(PL, tree, base, d, "alone").items() if k not in ("failing", "record")}
    args = list(PL.CFG["pytest_args"])
    sd_path = SR.SD_PATH
    PL.CFG["pytest_args"] = ["-p", "sdprof", *args]
    SR.SD_PATH = sd_path + os.pathsep + SR.HERE
    os.environ["SDPROF_OUT"] = prof
    try:
        rr = SR.record(PL, tree, base, d, "touched")
    finally:
        PL.CFG["pytest_args"] = args
        SR.SD_PATH = sd_path
        os.environ.pop("SDPROF_OUT", None)
    GOT["touched"] = {k: v for k, v in rr.items() if k not in ("failing", "record")}
    prof2 = (rr.get("record") or "") + ".sdprof.json"   # the harness builds the test env: SDPROF_OUT does not reach it
    GOT["profile"] = next((json.load(open(x)) for x in (prof, prof2) if x and os.path.exists(x)), None)
    try:
        rec = json.load(open(rr["record"]))
        GOT["record_scan_seconds"] = rec.get("scan_seconds")
    except Exception as e:  # noqa: BLE001
        GOT["record_fault"] = repr(e)[:300]
    GOT.update({"case": CASE, "base_commit": base, "at": SR.now(), "machine": "pc",
                "note": "indicative only; not for any timing table (PLAN.md 12a D)"})
    return out, check


def main():
    SR.install("profile")
    c = next(x for x in SR.cases() if x["id"] == CASE)
    orig = SR.run_case

    def run(c):
        R.redo = hook
        return orig(c)
    SR.log("profile case", c["bench"], c["id"][:70], c["sc"])
    run(c)
    with open(OUT + ".new", "w") as f:
        json.dump(GOT, f, indent=1, default=str)
    os.replace(OUT + ".new", OUT)
    SR.log("profile written", OUT, {k: (v.get("rc"), v.get("secs")) for k, v in GOT.items() if isinstance(v, dict) and "rc" in v})


if __name__ == "__main__":
    main()
