"""(user, 2026-12-08) sympy's suite without its slow-marked tests, in B3 and B1b, as B1 runs sympy.

Why: sympy 1.8-1.13's plain run of the whole suite exceeds the 3600 s suite limit on this machine (1.8, 1.9, 1.11 and
1.12 measured, results/b3/measure_sympy/plain.jsonl), while B1's sympy (1.14-dev) runs without the tests marked slow or
tooslow: its pyproject.toml has `addopts = "-m 'not slow and not tooslow'"`, and B1's harness runs pass
`-o addopts= -p noslow` (plug/noslow.py: the same tests deselected at collection, so testmon's selection stays on).
SWE-bench's own sympy command, `bin/test -C --verbose` on the instance's test files, skips @slow tests by default too.
sympy 1.8-1.13 have no such addopts, so the setting is given here, before any tool ran on a sympy instance of B3 or B1b:
  - every harness pytest run (plain run, ValueRTS's and testmon's recordings and selections, ground truth, confirmation
    reruns): the project's pytest options, PL.CFG["pytest_args"] = ARGS;
  - NameRTS's and EkstaP's own pytest runs (they call bare `pytest`, i.e. nrts-bin/pytest, which adds
    $NRTS_PYTEST_ARGS): `-p noslow`.
TDAD runs no tests. Measured per version (results/b3/measure_sympy/noslow_check.json): noslow deselects exactly the
slow-marked tests, 158 (1.8) to 193 (1.13), and nothing else.

Tool check (user, 2026-12-08): on the first sympy instance a lane runs (B3; B1b), every tool's own record of its set-up
is read after the set-up: the plain run's outcomes, ValueRTS's map, testmon's database, and NameRTS's and EkstaP's own
pytest processes (plug/runlist.py through NRTS_PYTEST_ARGS, that instance only). No slow-marked test may appear in any
of them (the slow-marked set is collected at the same tree with `-m "slow or tooslow"`), and each tool's test count
must equal the plain run's within the number of test files that fail to collect at the base. Otherwise the lane stops.
testmon's database also lists the slow-marked tests -p noslow deselected, with no duration, failure or result; those
count as deselected and must all be slow-marked (user, 2026-12-08, after sympy-22005's first check).
"""
import json
import os
import sqlite3
import subprocess
import time

import pipeline as PL

REPOS = {"sympy__sympy"}
ARGS = ["-o", "addopts=", "-p", "noslow"]
NRTS = "-p noslow"
_NRTS0 = os.environ.get("NRTS_PYTEST_ARGS", "")


_ON = [False]
NOT_RUNNABLE_WHY = ("not runnable within the suite limit: the plain run at the base, without the slow-marked tests, "
                    "exceeds {limit} s (user, 2026-12-08)")


def apply(repo):
    """Called by b3.configure and b1b.configure after PL.use(): sets the setting for sympy; for any other repository
    nothing changes (only NRTS_PYTEST_ARGS is put back if a sympy instance of this process had set it)."""
    on = repo in REPOS
    PL.CFG["noslow"] = on
    if on:
        PL.CFG["pytest_args"] = list(ARGS)
        os.environ["NRTS_PYTEST_ARGS"] = " ".join(x for x in (_NRTS0, NRTS) if x)
    elif _ON[0]:
        if _NRTS0:
            os.environ["NRTS_PYTEST_ARGS"] = _NRTS0
        else:
            os.environ.pop("NRTS_PYTEST_ARGS", None)
    _ON[0] = on
    return on


def check_file(out_dir):
    return os.path.join(out_dir, "noslow_toolcheck.json")


def check_due(repo, out_dir):
    """True for a sympy instance while the lane's tool check has not passed (no check file, or a failed one: a lane
    resumed after a failed check checks again on its next sympy instance)."""
    if repo not in REPOS:
        return False
    try:
        return not json.load(open(check_file(out_dir))).get("ok")
    except (OSError, ValueError):
        return True


def begin(d):
    """Before the instance's set-up: NameRTS's and EkstaP's pytest processes also write what they collected and ran."""
    import shutil
    for c in ("nr-cache", "ek-cache"):   # NameRTS's and EkstaP's set-up runs afresh here, so their own runs are recorded
        shutil.rmtree(os.path.join(d, c), ignore_errors=True)
    rl = os.path.join(d, "runlists")
    if os.path.isdir(rl):
        for f in os.listdir(rl):
            os.remove(os.path.join(rl, f))
    os.environ["RUNLIST_DIR"] = rl
    os.environ["NRTS_PYTEST_ARGS"] = " ".join(x for x in (os.environ.get("NRTS_PYTEST_ARGS", ""), "-p runlist") if x)
    return rl


def end():
    os.environ.pop("RUNLIST_DIR", None)
    os.environ["NRTS_PYTEST_ARGS"] = " ".join(x for x in (_NRTS0, NRTS) if x)


def _slow_ids(tree):
    out = os.path.join(tree, ".noslow-check-slow.json")
    e = PL.env(tree, [PL.PLUG])
    e["COLLECTED_OUT"] = out
    r = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "no:randomly", "-p", "collected",
                        "--collect-only", "-q", "--continue-on-collection-errors", "-o", "addopts=",
                        "-m", "slow or tooslow", *PL.CFG["targets"]], cwd=tree, env=e, capture_output=True, text=True,
                       timeout=1800)
    ids = set(json.load(open(out))) if os.path.exists(out) else None
    if os.path.exists(out):
        os.remove(out)
    return ids, r.returncode


def _runs(rl, tree):
    """The runlist records of the pytest processes that ran in this tree."""
    out = []
    for f in sorted(os.listdir(rl)) if rl and os.path.isdir(rl) else []:
        try:
            q = json.load(open(os.path.join(rl, f)))
        except ValueError:
            continue
        if tree and os.path.realpath(q.get("cwd", "")).startswith(os.path.realpath(tree)):
            out.append(q)
    return out


def check(tree, base, skips, cov, assets, rl, repo, version, instance, out_dir):
    """The tool check; returns (ok, result) and writes the lane's check file (a failed check too; the lane stops and
    waits for the user). Each tool is compared with the plain run's matching set: ValueRTS's map holds the tests that
    ran (the plain run's outcomes); testmon's database and NameRTS's and EkstaP's own processes hold every collected test,
    including those skipped at set-up (the outcomes plus base_outcomes.json.skips; on B3 xarray-4759 testmon's 10,495 =
    9,974 outcomes + 521 skipped at set-up, exactly)."""
    t0 = time.time()
    slow, rc = _slow_ids(tree)
    plain = {n for n in base if "::" in n}
    collected = plain | set(skips or {})
    excl = sorted(n for n, (ok_, _) in base.items() if "::" not in n and not ok_)
    tol = len(excl)
    res = {"instance": instance, "repo": repo, "version": version, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "slow_marked": None if slow is None else len(slow), "slow_collect_rc": rc,
           "plain": len(plain), "plain_collected": len(collected), "files_failing_to_collect": tol, "tolerance": tol, "tools": {}}
    if slow is None:
        res.update(ok=False, why="the slow-marked tests could not be collected")
        return _done(res, out_dir, t0)

    def entry(name, ids, how, extra=None, ref="ran"):
        ids = set(ids)
        want = plain if ref == "ran" else collected
        e = {"tests": len(ids), "compared_with": f"plain run, tests {ref} ({len(want)})",
             "diff_vs_plain": len(ids) - len(want), "not_in_plain": len(ids - want), "plain_not_in_tool": len(want - ids),
             "slow_found": len(ids & slow), "slow_examples": sorted(ids & slow)[:5], "source": how, **(extra or {})}
        e["ok"] = not e["slow_found"] and abs(e["diff_vs_plain"]) <= tol
        res["tools"][name] = e

    entry("plain run", plain, "base_outcomes.json (outcomes plugin)")
    entry("plain run, collected", collected, "base_outcomes.json + .skips (skipped at set-up)", ref="collected")
    entry("ValueRTS", [k for k in cov if not k.startswith("__")], "covmap.json (the map's test entries)")
    if assets.get("testmon"):
        con = sqlite3.connect(assets["testmon"])
        try:
            rows = con.execute("select test_name, duration, failed, forced from test_execution").fetchall()
        finally:
            con.close()
        # (user, 2026-12-08) testmon writes every test pytest collected into its database before -p noslow deselects
        # the slow-marked ones (testmon_core.sync_db_fs_tests, a placeholder dependency on the test's file); a test it
        # never ran has no duration, no failure and no result (forced is NULL: testmon sets it for every test that ran)
        # and counts as deselected. A deselected test that is not slow-marked fails the check, and a slow-marked test
        # with a duration, a failure or a result is one testmon ran: it stays in the tool's set and fails the check.
        desel = {n for n, du, fa, fo in rows if not du and not fa and fo is None}
        entry("testmon", {n for n, *_ in rows} - desel, "testmondata (test_execution.test_name, less the tests it "
              "lists without a duration, a failure or a result: deselected)",
              {"deselected": len(desel), "deselected_not_slow": len(desel - slow),
               "deselected_examples": sorted(desel)[:5]}, ref="collected")
        e = res["tools"]["testmon"]
        e["ok"] = e["ok"] and not e["deselected_not_slow"]
    else:
        res["tools"]["testmon"] = {"ok": False, "why": assets.get("testmon_error") or "no database"}
    for name, tk, ek in (("NameRTS", "nr_tree", "nr_error"), ("EkstaP", "ek_tree", "ek_error")):
        runs = _runs(rl, assets.get(tk))
        ran = [q for q in runs if not q.get("collect_only")]
        if not ran:
            res["tools"][name] = {"ok": False, "why": assets.get(ek) or "no pytest process of its own was recorded "
                                  "(runlist): its run could not be checked", "processes": len(runs)}
            continue
        ids = set().union(*[q["items"] for q in ran])
        desel = set().union(*[q["deselected"] for q in ran])
        co = [q for q in runs if q.get("collect_only")]
        co_ids = set().union(*[q["items"] for q in co]) if co else set()
        entry(name, ids, "its own pytest processes (plug/runlist.py)",
              {"processes": len(ran), "deselected": len(desel), "deselected_not_slow": len(desel - slow),
               "collect_only_processes": len(co), "collect_only_tests": len(co_ids),
               "collect_only_slow_found": len(co_ids & slow)}, ref="collected")
        e = res["tools"][name]
        e["ok"] = e["ok"] and not e["collect_only_slow_found"] and not e["deselected_not_slow"]
    res["tools"]["TDAD"] = {"ok": True, "note": "runs no tests (static index)"}
    bad = {k: v for k, v in res["tools"].items() if not v.get("ok")}
    res["ok"] = not bad
    if bad:
        res["why"] = "; ".join(f"{k}: " + (v.get("why") or f"{v.get('tests')} tests ({v.get('diff_vs_plain'):+d} vs the "
                                                            f"{v.get('compared_with')}, tolerance {tol}), "
                                                            f"{v.get('slow_found')} slow-marked")
                               for k, v in bad.items())
    return _done(res, out_dir, t0)


def _done(res, out_dir, t0):
    res["check_s"] = round(time.time() - t0, 1)
    os.makedirs(out_dir, exist_ok=True)
    json.dump(res, open(check_file(out_dir) + ".tmp", "w"), indent=1)
    os.replace(check_file(out_dir) + ".tmp", check_file(out_dir))
    return res["ok"], res


def say(msg):
    try:
        with open(os.path.expanduser("~/proviso-logs/overnight.log"), "a") as fh:
            fh.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}\n")
    except OSError:
        pass
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def header_line(res_dir):
    """The reports' header line (B3 and B1b): the setting and the slow-marked tests left out per version."""
    try:
        v = json.load(open(os.path.join(res_dir, "b3", "measure_sympy", "noslow_check.json")))["versions"]
    except (OSError, ValueError, KeyError):
        v = {}
    key = lambda k: tuple(int(x) for x in k.split("."))
    per = "; ".join(f"{k} {q['noslow (B1' + chr(39) + 's setting)']['deselected']} of "
                    f"{q['as B3 today (no options)']['collected']:,}" for k, q in sorted(v.items(), key=lambda kv: key(kv[0]))
                    if q.get("works"))
    return ("**sympy's suite excludes its slow-marked tests** (user, 2026-12-08; environment setting made before any tool "
            "ran on a sympy instance of B3 or B1b; noslow.py, ENV_NOTES.md, TOOL_ADJUSTMENTS.md): every run of every tool "
            "leaves out the tests marked slow, as B1 runs sympy and as SWE-bench's own `bin/test` does by default. Tests "
            "left out, of those collected, at the first instance of each version (results/b3/measure_sympy/"
            "noslow_check.json): " + (per or "not measured") + ".")


def summary(res):
    """{tool: tests} for the row."""
    return {"ok": res.get("ok"), "slow_marked": res.get("slow_marked"), "tolerance": res.get("tolerance"),
            "tests": {k: v.get("tests") for k, v in res.get("tools", {}).items()},
            "slow_found": {k: v.get("slow_found") for k, v in res.get("tools", {}).items() if "slow_found" in v},
            "file": "noslow_toolcheck.json (beside the rows)", **({"why": res["why"]} if res.get("why") else {})}
