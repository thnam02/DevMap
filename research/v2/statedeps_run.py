"""statedeps_run.py (user, 2026-12-21; PLAN.md section 12): the exploratory shared-state prototype on its 40 cases.

The prototype (src/dc_engine/statedeps.py) lives only on branch redesign/state-deps, checked out at ~/statedeps-wt; it is
never merged and nothing of the frozen tool changes. Built like trace10.py: the tag's harness (v26_rerun.py at
~/devmap-v26) walks each case exactly as Track E did (the same tree, map, universe, scoring), with its `redo` wrapped:

  1. v26_rerun.redo itself: v2.6.0 default's selection, v2.6.0+order's (order in file), the check against the stored
     row (a case whose check differs is kept with "reproduced": false and not measured further);
  2. the changed functions as the tool computes them (impact.selection's why["changed_functions"], v2.6.0 default);
  3. at the case's base (the tree's HEAD: B3 the instance's base with the reference tests, B1 the pair's parent), in a
     git worktree of that tree, the tests run as the plain run ran them (pipeline.run_tests' command: one process, the
     same targets and order) with `-p dc_engine.covplugin -p statedeps` (the normal recorder beside the prototype),
     once with STATEDEPS_SCOPE=touched and once with =all; in the smoke test also the recorder alone (indicative
     overhead). Each run's pytest output, exit code and time are kept;
  4. statedeps.closure(record, changed): selected = default + closure's added tests, scored as redo scores
     (b1.score, visible.annotate_sc, B3's session rule); the order-in-file mode's additions beside.

  python statedeps_run.py smoke            the 3 smoke cases (2 B3 sphinx, 1 B3 sympy)
  python statedeps_run.py all              every case not yet in results/statedeps/rows.jsonl
  python statedeps_run.py list STAGE | one STAGE CASE_ID   (one case per unit: lanes/statedeps_loop.sh)
  python statedeps_run.py overhead PROJ    3 recordings with the recorder alone and 3 with the plugin (touched), at the
                                           project's first case base, alternating (B1 sphinx | sphinx-doc__sphinx |
                                           sympy__sympy) -> results/statedeps/overhead.jsonl
Run as the side lane runs its jobs (side slice, sidegate pauses it during timing blocks). Not for any timing table.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TAG = os.path.expanduser("~/devmap-v26")
TAGR = os.path.join(TAG, "research", "v2")
WT = os.path.expanduser("~/statedeps-wt")
SD_PATH = os.path.join(WT, "src", "dc_engine")   # `-p statedeps` imports statedeps.py from here (as the demo)
RES = os.path.join(HERE, "results", "statedeps")
WORK = os.path.join(os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2")), "statedeps")
os.environ.setdefault("V26E_TEST_OUT", os.path.join(WORK, "te-test-out"))   # nothing of Track E is written
os.environ.setdefault("V26E_TEST_RELEASE", os.path.join(HERE, "results", "v26", "release.json"))
sys.path = [TAGR, os.path.join(TAG, "src")] + [p for p in sys.path if os.path.abspath(p or ".") != HERE]
sys.path.append(SD_PATH)
os.chdir(TAGR)
import v26_rerun as R  # noqa: E402
import statedeps as SD  # noqa: E402

SMOKE = ["sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano",
         "sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16",
         "sympy__sympy-23950::verified/20240918_lingma-agent_lingma-swe-gpt-7b"]
ORIG_REDO = R.redo
CUR: dict = {}     # the case being walked: {"case", "sc", "stage"}


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(*a):
    print(now(), "statedeps_run:", *a, flush=True)


def cases():
    return json.load(open(os.path.join(RES, "cases.json")))["cases"]


def done_keys():
    p = os.path.join(RES, "rows.jsonl")
    return {(r["bench"], r["id"], r["sc"]) for r in map(json.loads, open(p))} if os.path.exists(p) else set()


def git(cwd, *a):
    return subprocess.run(["git", "-C", cwd, *a], capture_output=True, text=True)


def limit_s(PL):
    # the case row's suite limit (B3: 1800 s, sympy 3600 s); B1: 1800 s
    return int(CUR.get("limit") or 1800)


def record(PL, tree, base, case_dir, scope):
    """One run at the base, in the plain run's layout: scope "alone" (covplugin only), "touched" or "all"."""
    wt = os.path.join(PL.WORK, "trees", "sdrec")
    if os.path.exists(wt):
        git(tree, "worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
    git(tree, "worktree", "prune")
    r = git(tree, "worktree", "add", "--detach", wt, base)
    if r.returncode:
        raise RuntimeError(f"worktree at {base[:10]}: {r.stderr[-300:]}")
    try:
        os.makedirs(case_dir, exist_ok=True)
        e = PL.env(wt, [PL.PLUG])
        e["PYTHONPATH"] = SD_PATH + os.pathsep + e["PYTHONPATH"]
        e.update({"OUTCOMES_OUT": os.path.join(case_dir, f"{scope}.outcomes.json"),
                  "COVMAP_OUT": os.path.join(case_dir, f"{scope}.covmap.json"), "COVMAP_PKG": PL.CFG["pkg"]})
        plug = ["-p", "dc_engine.covplugin"]
        if scope != "alone":
            e.update({"STATEDEPS_OUT": os.path.join(case_dir, f"{scope}.json"), "STATEDEPS_SCOPE": scope})
            plug += ["-p", "statedeps"]
        cmd = [PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "outcomes", *plug, *PL.PYTEST,
               *PL.CFG["pytest_args"], *PL.CFG["targets"]]
        lim = limit_s(PL) * (2 if scope == "alone" else 4)
        t0 = time.time()
        try:
            p = subprocess.run(cmd, cwd=wt, env=e, capture_output=True, timeout=lim)
            rc, out, err = p.returncode, p.stdout, p.stderr
        except subprocess.TimeoutExpired as x:
            rc, out, err = "timeout", x.stdout or b"", x.stderr or b""
        secs = round(time.time() - t0, 1)
        dec = lambda b: b.decode("utf-8", "replace") if isinstance(b, bytes) else (b or "")
        with open(os.path.join(case_dir, f"{scope}.pytest.txt"), "w") as f:
            f.write(f"exit {rc}\ncommand {' '.join(cmd)}\n== stdout\n{dec(out)}\n== stderr\n{dec(err)}\n")
        oc = PL.jload(e["OUTCOMES_OUT"], {})
        return {"scope": scope, "rc": rc, "secs": secs, "outcomes": len(oc),
                "failing": sorted(n for n, (ok_, _) in oc.items() if not ok_),
                "record": e.get("STATEDEPS_OUT"), "tail": dec(out).strip().splitlines()[-1:] if out else []}
    finally:
        git(tree, "worktree", "remove", "--force", wt)
        git(tree, "worktree", "prune")


def score(ctx, tree, cov, rel, sel):
    """Scored as v26_rerun.redo scores a selection (sel: test ids)."""
    import b1
    import pipeline as PL
    import visible
    from dc_engine import impact as I
    U, missing = b1.universe_at(cov, ctx.base, PL.failing(ctx.base), ctx.udef)
    cov, _ = R.retree(cov, U, ctx.redo)
    with R.env_of(rel["env"]["check"]):
        ref, _ = b1.affected(tree, cov, U)
    S = set(PL.within(sel, U)) | set(missing)
    e = b1.score({"proviso": S}, {"proviso": {"full": False}}, set(U), ctx.plain, ctx.truth, ref, ctx.edited)["proviso"]
    vs = {"tools": {"proviso": e}}
    visible.annotate_sc(vs, lambda t_, raw=sorted(sel): {"proviso": raw})
    if ctx.session:
        e["missed_visible"] = [] if e.get("selected") else list(e.get("missed") or [])
    return {k: e.get(k) for k in ("selected", "missed", "missed_visible", "time_share")}


def sd_redo(tree, cov, ctx, caches, rel):
    import pipeline as PL
    from dc_engine import impact as I
    out, check = ORIG_REDO(tree, cov, ctx, caches, rel)
    c = CUR["case"]
    row = {"bench": c["bench"], "project": c["project"], "id": c["id"], "sc": c["sc"], "source": c["source"],
           "stage": CUR["stage"], "at": now(), "machine": "pc", "label": "exploratory (PLAN.md 12)",
           "prototype": git(WT, "rev-parse", "--short=12", "HEAD").stdout.strip(), "reproduced": check["equal"]}
    if not check["equal"]:
        row["check"] = check
        CUR["row"] = row
        return out, check
    with R.env_of(rel["env"]["v2.6.0"]):
        _, why = I.selection(tree, cov, PL.PY)
    changed = {tuple(x) for x in why.get("changed_functions", [])}
    default = out["v2.6.0"]["raw"]
    order = out["v2.6.0+order"]["raw"]
    row.update({"changed_functions": sorted(changed), "default_full": default is None,
                "default": out["v2.6.0"]["entry"], "order_in_file": out["v2.6.0+order"]["entry"],
                "order_added": None if default is None or order is None else sorted(set(order) - set(default)),
                "failing": sorted(ctx.truth)})
    base = git(tree, "rev-parse", "HEAD").stdout.strip()
    row["base_commit"] = base
    case_dir = os.path.join(WORK, c["bench"].lower(), c["project"], c["id"].replace("/", "_").replace(":", "_") + "_" + c["sc"])
    scopes = (["alone"] if CUR["stage"] == "smoke" else []) + ["touched", "all"]
    row["runs"], row["closure"] = {}, {}
    if default is None:
        row["note"] = "v2.6.0 default ran the full suite: nothing to add"
        CUR["row"] = row
        return out, check
    for scope in scopes:
        try:
            rr = record(PL, tree, base, case_dir, scope)
        except Exception as e:  # noqa: BLE001
            rr = {"scope": scope, "fault": repr(e)[:400]}
        rr["base_outcomes_equal_stored"] = (sorted(n for n, (ok_, _) in ctx.base.items() if not ok_) == rr.get("failing")
                                            and len(ctx.base) == rr.get("outcomes"))
        row["runs"][scope] = {k: v for k, v in rr.items() if k not in ("failing", "record")}
        if scope == "alone" or not rr.get("record") or not os.path.exists(rr["record"]):
            continue
        try:
            data = json.load(open(rr["record"]))
            cl = SD.closure(data, changed)
            added = sorted(set(cl["added"]) - set(default))
            ent = score(ctx, tree, cov, rel, set(default) | set(cl["added"]))
            row["closure"][scope] = {"seeds": len(cl["seeds"]), "added_all": len(cl["added"]), "added_beyond_default": added,
                                     "why": {k: cl["why"][k] for k in added[:20]}, "entry": ent,
                                     "complete_visible": not ent.get("missed_visible"), "complete": not ent.get("missed"),
                                     "recorded_tests": len(data.get("order", [])), "cells": data.get("cells"),
                                     "scan_seconds": data.get("scan_seconds"),
                                     "seeds_vs_default_func": len(set(cl["seeds"]) - set(default))}
        except Exception as e:  # noqa: BLE001
            row["closure"][scope] = {"fault": repr(e)[:400]}
    t, a = row["closure"].get("touched", {}), row["closure"].get("all", {})
    if "entry" in t and "entry" in a:
        row["touched_all_agree"] = (t["added_beyond_default"] == a["added_beyond_default"]
                                    and t["complete_visible"] == a["complete_visible"])
    row["default_complete_visible"] = not out["v2.6.0"]["entry"].get("missed_visible")
    row["order_complete_visible"] = not out["v2.6.0+order"]["entry"].get("missed_visible")
    CUR["row"] = row
    return out, check


def sd_new_rows(row, scens, res, checks, rel, src, meta, bench, proj, b3_universe=None):
    r = CUR.pop("row", None)
    if r is not None:
        os.makedirs(RES, exist_ok=True)
        with open(os.path.join(RES, "rows.jsonl"), "a") as fh:
            fh.write(json.dumps(r) + "\n")
        log(r["bench"], r["id"][:60], r["sc"], "reproduced" if r["reproduced"] else "NOT REPRODUCED",
            {k: (v.get("complete_visible"), len(v.get("added_beyond_default") or [])) if "entry" in v else v.get("fault")
             for k, v in r.get("closure", {}).items()},
            {k: (v.get("rc"), v.get("secs")) for k, v in r.get("runs", {}).items()})
    return {conf: {} for conf, _ in R.CONFS}


def install(stage):
    CUR["stage"] = stage
    R.redo = _redo_for_scenario
    R.new_rows = sd_new_rows
    R.append_row = lambda *a, **k: None
    R.done_ids = lambda bench, proj: set()
    R._summary = lambda *a, **k: ""


def _redo_for_scenario(tree, cov, ctx, caches, rel):
    # B1 rows walk S and F; only the case's own scenario is measured (the other one is redone as Track E did, unused)
    sc = CUR.setdefault("scens", []).pop(0) if CUR.get("scens") else CUR["case"]["sc"]
    if sc != CUR["case"]["sc"]:
        return ORIG_REDO(tree, cov, ctx, caches, rel)
    return sd_redo(tree, cov, ctx, caches, rel)


def run_case(c):
    import abl251 as A
    CUR["case"] = c
    if c["bench"] == "B3":
        CUR["scens"] = ["A"]
        import b1b
        import swe_envlock as EL
        repo = c["project"]
        rows = R.b3_rows()
        x = rows[c["id"]][1]
        CUR["limit"] = x.get("suite_limit_s")
        py = b1b.envs_ok()[(repo, x["version"])]
        EL.hold(py, wait_busy=True, log=log)
        try:
            R.rerun_b3(repo, ids={c["id"]})
        finally:
            EL.release()
    else:
        rows = A.v251_rows(c["project"])
        r = next(v for k, v in rows.items() if k.startswith(c["id"]))
        CUR["scens"] = list(A._scs(r))
        R.rerun_b1(c["project"], ids={c["id"][:12]})


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("smoke", "all", "overhead", "list", "one"):
        sys.exit(__doc__)
    if a[0] == "overhead":
        return overhead(a[1])
    if a[0] == "list":   # the cases a stage still has to do, one id per line (lanes/statedeps_loop.sh)
        done = done_keys()
        for c in cases():
            if (a[1] == "all" or c["id"] in SMOKE) and (c["bench"], c["id"], c["sc"]) not in done:
                print(c["id"])
        return
    if a[0] == "one":    # one case (its stage given): statedeps_run.py one STAGE CASE_ID
        install(a[1])
        c = next(x for x in cases() if x["id"] == a[2])
        log("case", c["bench"], c["id"][:70], c["sc"])
        return run_case(c)
    install(a[0])
    done = done_keys()
    todo = [c for c in cases() if (a[0] == "all" or c["id"] in SMOKE) and (c["bench"], c["id"], c["sc"]) not in done]
    log(a[0], len(todo), "cases to do")
    for c in todo:
        log("case", c["bench"], c["id"][:70], c["sc"])
        run_case(c)


def overhead(proj):
    """3 x recorder alone, 3 x recorder + plugin (touched), alternating, at the project's first case base."""
    install("overhead")
    c = next(x for x in cases() if x["project"] == proj or (proj == "sphinx" and x["bench"] == "B1"))
    got = []

    def hook(tree, cov, ctx, caches, rel):
        import pipeline as PL
        out, check = ORIG_REDO(tree, cov, ctx, caches, rel)
        if got:   # B1 rows walk S and F: measured once
            return out, check
        base = git(tree, "rev-parse", "HEAD").stdout.strip()
        d = os.path.join(WORK, "overhead", proj)
        for k in range(3):
            for scope in ("alone", "touched"):
                rr = record(PL, tree, base, d, scope)
                got.append({"project": proj, "case": c["id"], "base_commit": base, "repeat": k + 1, "scope": scope,
                            "rc": rr["rc"], "secs": rr["secs"], "outcomes": rr["outcomes"], "at": now(),
                            "machine": "pc", "note": "indicative only; not for any timing table"})
                log("overhead", proj, k + 1, scope, rr["rc"], rr["secs"])
        return out, check
    CUR["case"] = c
    R.redo = hook
    R.new_rows = lambda *x, **k: {conf: {} for conf, _ in R.CONFS}
    run_case(c)
    with open(os.path.join(RES, "overhead.jsonl"), "a") as fh:
        for g in got:
            fh.write(json.dumps(g) + "\n")


if __name__ == "__main__":
    main()
