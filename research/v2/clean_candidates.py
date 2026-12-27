"""CLEAN_CANDIDATES (user, 2026-12-10): estimate only, for a possible run "finish check on clean patches" (Part B).
Read-only: the pinned SWE-bench reports of swe_trend.py's cache, SWE-bench's test lists (results/swe/instances.jsonl),
B3's sample and stored rows, and which B3 instance folders still hold their base recordings. No tool or test is run,
nothing is downloaded, no patch is read (the patches of candidates are not on this PC).

B1. Candidates: (split, submission, instance) reports of the pinned submissions (swe_trend.population, the 42,116
    patches of the trend tables) whose patch applied, that have test results, and that fail no PASS_TO_PASS test
    (SWE-bench's lists), in the eight repositories. Counted per repository on:
      - "B3, reusable": instances of B3's sample with an ok B3 row, included by B3's inclusion rule, whose B3 folder
        still holds every base recording (ValueRTS map covmap.json, testmondata, NameRTS nr-cache, EkstaP ek-cache)
        and base_outcomes.json;
      - "B3, other": the rest of B3's sampled instances;
      - "other instances": instances B3 does not use.
B2. What B3 has seen of SWE-bench's lists: per reproduced B3 case, its broken tests (A.failing, confirmed) and how many
    of them are in the instance's FAIL_TO_PASS / PASS_TO_PASS lists (by node id; sympy's lists give bare test names,
    matched by name), and the same by test file (not for sympy). A model then estimates the share of list-clean
    candidates that a plain run would show to break tests (see estimate()).
B4. Per-case times of B3 by repository, for the cost estimate (the rows' secs, steps and instance set-up).

  python research/v2/clean_candidates.py     # results/b3/clean_candidates.json, printed summary
"""
from __future__ import annotations

import collections
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b3 as B3  # noqa: E402
import swe_trend as TR  # noqa: E402

PW = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
OUT = os.path.join(B3.OUT, "clean_candidates.json")
RECORDINGS = ["covmap.json", "testmondata", "nr-cache", "ek-cache", "base_outcomes.json"]


def lists():
    out = {}
    for line in open(os.path.join(B3.RES, "swe", "instances.jsonl")):
        x = json.loads(line)
        f2p, p2p = json.loads(x["FAIL_TO_PASS"] or "[]"), json.loads(x["PASS_TO_PASS"] or "[]")
        out[x["instance_id"]] = set(f2p) | set(p2p)
    return out


def inst_dir(repo, inst):
    return os.path.join(PW, f"b3-{repo}", "b3", inst)


def reusable(repo, inst):
    d = inst_dir(repo, inst)
    return all(os.path.exists(os.path.join(d, f)) for f in RECORDINGS)


def b2(rows, L):
    """Per reproduced case: broken tests n, in the lists k; files likewise (not sympy)."""
    out = []
    for r in rows:
        A = r.get("A") or {}
        F = list(A.get("failing") or [])
        if not F:
            continue
        lst = L.get(r["instance"], set())
        names = {x.split("::")[-1].split("[")[0] for x in lst}
        sym = r["repo"] == "sympy__sympy"

        def inl(t):
            return t in lst or (sym and t.split("::")[-1].split("[")[0] in names)
        files = {t.split("::")[0] for t in F}
        lfiles = {x.split("::")[0] for x in lst if "::" in x}
        out.append({"id": r["id"], "repo": r["repo"], "counted": bool((r.get("inclusion") or {}).get("included")),
                    "n": len(F), "k": sum(1 for t in F if inl(t)),
                    "nf": None if sym else len(files), "kf": None if sym else len(files & lfiles)})
    return out


def estimate(cs, rate):
    """Lists catch a regression when one of its broken units (tests, or test files) is in them. If each unit is in the
    lists with probability f (f = the B3 cases' pooled share), a regression with n units is missed with probability
    (1-f)^n. B3's cases were sampled from regressions the lists caught, so each stands for 1/(1-(1-f)^n) regressions
    of its kind, of which (1-f)^n/(1-(1-f)^n) were missed. Missed per caught regression: R = the mean of that over the
    cases. With a caught-regression rate `rate` among applied patches, the share of list-clean patches that break
    tests is R * rate / (1 - rate). Units of one case are not independent (tests of one file break together), so the
    test-level figure understates the miss and the file-level one is closer; both are shown."""
    res = {}
    for unit, nk in (("tests", ("n", "k")), ("files", ("nf", "kf"))):
        g = [c for c in cs if c[nk[0]]]
        if not g:
            res[unit] = None
            continue
        n_, k_ = sum(c[nk[0]] for c in g), sum(c[nk[1]] for c in g)
        f = k_ / n_
        R = statistics.mean(((1 - f) ** c[nk[0]]) / max(1e-12, 1 - (1 - f) ** c[nk[0]]) for c in g)
        res[unit] = {"cases": len(g), "f": f, "R": R, "share": R * rate / (1 - rate),
                     "any_outside": sum(1 for c in g if c[nk[1]] < c[nk[0]]) / len(g)}
    return res


def main():
    t0 = time.time()
    L = lists()
    sample = json.load(open(B3.SAMPLE))["instances"]
    s_inst = {x["instance"]: x for x in sample}
    rs = list(B3.rows().values())
    ok = [r for r in rs if r.get("status") == "ok"]
    incl = {r["instance"] for r in ok if (r.get("inclusion") or {}).get("included")}
    reuse = {i for i in incl if reusable(s_inst[i]["repo"], i)} if incl else set()
    patches, regrows, _ = TR.population()
    p2pfail = {(r["split"], r["submission"], r["instance"]) for r in regrows}
    cand = [p for p in patches if p["applied"] and p["has_status"] and (p["split"], p["submission"], p["instance"]) not in p2pfail]
    where = lambda i: "B3, reusable" if i in reuse else ("B3, other" if i in s_inst else "other instances")  # noqa: E731
    by = collections.defaultdict(lambda: collections.Counter())
    insts = collections.defaultdict(set)
    for p in cand:
        w = where(p["instance"])
        by[p["repo"]][w] += 1
        by[p["repo"]][w + ", resolved"] += p["resolved"]
        insts[(p["repo"], w)].add(p["instance"])
    rep_rows = [r for r in ok if r.get("reproduced")]
    cs = b2(rep_rows, L)
    # caught-regression rate among applied patches, per repository, times B3's reproduction share
    applied = collections.Counter(p["repo"] for p in patches if p["applied"] and p["has_status"])
    reg = collections.Counter(p["repo"] for p in patches if (p["split"], p["submission"], p["instance"]) in p2pfail)
    ran = [r for r in ok if r["repo"] in {x["repo"] for x in sample}]
    repro = collections.Counter(r["repo"] for r in ran if r.get("reproduced"))
    ranc = collections.Counter(r["repo"] for r in ran)
    est = {}
    for repo in sorted(set(applied) | {"all"}):
        g = cs if repo == "all" else [c for c in cs if c["repo"] == repo]
        a = sum(applied.values()) if repo == "all" else applied[repo]
        k = sum(reg.values()) if repo == "all" else reg[repo]
        rr = (sum(repro.values()) / max(1, sum(ranc.values()))) if repo == "all" else (repro[repo] / ranc[repo] if ranc[repo] else None)
        if not g or not a or rr is None:
            est[repo] = {"applied": a, "listed_p2p_fail": k, "b3_cases": len(g)}
            continue
        rate = k / a * rr
        est[repo] = {"applied": a, "listed_p2p_fail": k, "b3_reproduced_share": rr, "rate": rate, "b3_cases": len(g),
                     **{u: v for u, v in estimate(g, rate).items()}}
    # B4: per-case times by repository (counted and all ok rows)
    times = {}
    for repo in sorted({r["repo"] for r in ok}):
        g = [r for r in ok if r["repo"] == repo and r.get("secs")]
        gr = [r for r in g if r.get("reproduced")]
        nr = [r for r in g if not r.get("reproduced")]

        def conf(r):
            return sum(v.get("s", 0) for k, v in (r.get("steps") or {}).items() if "confirm" in k.lower() or "rerun" in k.lower())

        def extra_runs(r):   # each tool's selection run on its own: start-up overhead + its share of the call time
            A = r.get("A") or {}
            ov = max(0.0, (A.get("run_s") or 0) - (r.get("universe_s") or 0))
            tot = 0.0
            for t in ("proviso", "testmon", "namerts", "ekstap", "traditional", "tdad"):
                v = (A.get("tools") or {}).get(t)
                if isinstance(v, dict) and v.get("test_s") is not None and v.get("selected"):
                    tot += ov + v["test_s"]
            return tot
        setup = {}
        for r in g:
            if r.get("instance_setup_s") and r["instance"] not in setup:
                setup[r["instance"]] = r["instance_setup_s"]
        med = lambda xs: statistics.median(xs) if xs else None  # noqa: E731
        times[repo] = {"ok_rows": len(g), "case_s_median": med([r["secs"] for r in g]),
                       "case_s_not_reproduced_median": med([r["secs"] for r in nr]),
                       "case_s_reproduced_median": med([r["secs"] for r in gr]),
                       "case_s_without_confirm_median": med([r["secs"] - conf(r) for r in g]),
                       "confirm_s_median_reproduced": med([conf(r) for r in gr]),
                       "separate_tool_runs_s_median": med([extra_runs(r) for r in gr]),
                       "instance_setup_s_median": med(list(setup.values())), "instances": len(setup),
                       "steps_keys": sorted({k for r in g for k in (r.get("steps") or {})}),
                       "unit_peak_mb_max": max([r.get("unit_peak_mb") or 0 for r in g] or [0]),
                       "unit_peak_mb_median": med([r.get("unit_peak_mb") for r in g if r.get("unit_peak_mb")])}
    counted = collections.Counter(r["repo"] for r in ok if r.get("reproduced") and (r.get("inclusion") or {}).get("included"))
    out = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "b3_rows": len(rs),
           "candidates_total": len(cand), "candidates": {k: dict(v) for k, v in by.items()},
           "candidate_instances": {f"{k[0]} | {k[1]}": len(v) for k, v in insts.items()},
           "b3_included_instances": len(incl), "b3_reusable_instances": len(reuse),
           "b3_reusable_by_repo": dict(collections.Counter(s_inst[i]["repo"] for i in reuse)),
           "b3_included_by_repo": dict(collections.Counter(s_inst[i]["repo"] for i in incl)),
           "b3_counted_by_repo": dict(counted), "b2_cases": cs, "estimate": est, "times": times,
           "secs": round(time.time() - t0, 1)}
    json.dump(out, open(OUT + ".new", "w"), indent=1)
    os.replace(OUT + ".new", OUT)
    print(json.dumps({k: v for k, v in out.items() if k != "b2_cases"}, indent=1))


if __name__ == "__main__":
    main()
