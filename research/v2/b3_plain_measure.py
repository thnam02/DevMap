"""(user, 2026-12-08) B3 sympy: a plain-run-only measurement, one instance per sympy version, the first instance of each
version in SYMPY_ORDER.json's fixed order. Per instance, exactly as the lane's set-up does it (b3.base_tree, then the
target and import checks and the plain run of b3.setup_instance): the base commit plus the reference tests, installed
editable without dependencies, then the plain run at the base under the suite limit (PROVISO_TEST_TIMEOUT, 3600 s for
sympy). Nothing else: no recording, no tool, no case.

These are measurements, not results: one line per instance in results/b3/measure_sympy/plain.jsonl, which b3.py's
report does not read (it reads results/b3/rows.w*.jsonl only). The work folder is b3-sympy__sympy/measure-plain/<id>
and the tree trees/wm<CPU>, so the lane's own instance folders and worker trees are not touched. The SWE environment's
lock is held for the whole run (one lock per environment); the memory guard (b3.Guard) is checked before the start.
Times are taken on the monotonic clock (WSL's wall clock was stepped back ~160 s during the first measurement).

  python b3_plain_measure.py versions                 # the instance list (first per version)
  python b3_plain_measure.py run INSTANCE CPU [noslow]   # one instance (the CPU only labels the tree and the row)

Setting "noslow" (user, 2026-12-08): the plain run with B1's sympy setting, `-o addopts= -p noslow` (plug/noslow.py
deselects tests marked slow or tooslow at collection), everything else as above. The row's "setting" says which.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1b  # noqa: E402
import b3  # noqa: E402
import pipeline as PL  # noqa: E402
import swe_envlock  # noqa: E402

REPO = "sympy__sympy"
OUT = os.path.join(b3.RES, "b3", "measure_sympy", "plain.jsonl")
WHY = ("(user, 2026-12-08) plain-run-only measurement before the sympy decision: install plus the plain run at the "
       "base, suite limit as the lane's, nothing else; a measurement, not a result (kept out of the report's tables)")


def order():
    return json.load(open(os.path.join(b3.RES, "b3", "SYMPY_ORDER.json")))["order"]


def versions():
    """[(version, first instance of that version in the fixed order, its rank, instances, cases of that version)]."""
    out, seen = [], {}
    for x in order():
        v = x["version"]
        if v not in seen:
            seen[v] = [x["instance"], x["rank"], 0, 0]
        seen[v][2] += 1
        seen[v][3] += len(x["cases"])
    for v, (inst, rank, n_i, n_c) in seen.items():
        out.append((v, inst, rank, n_i, n_c))
    return out


NOSLOW = ["-o", "addopts=", "-p", "noslow"]   # B1's sympy setting (b1.py)


def run(inst, cpu, setting="full"):
    limit = b3.SUITE_LIMIT[REPO]
    if int(os.environ.get("PROVISO_TEST_TIMEOUT", "0")) != limit:   # run_tests's default is read at import
        sys.exit(f"PROVISO_TEST_TIMEOUT must be {limit} (the lane's sympy suite limit)")
    ent = next(x for x in order() if x["instance"] == inst)
    ver = ent["version"]
    x = b3.P.load_instances()[inst]
    envs = b1b.envs_ok()
    py = envs.get((REPO, ver))
    row = {"id": inst, "repo": REPO, "version": ver, "rank": ent["rank"], "cases": len(ent["cases"]),
           "measurement": WHY, "setting": setting, "suite_limit_s": limit, "cpu": int(cpu),
           "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if not py:
        row.update(status="no environment", why="no working SWE environment for this version")
        return _write(row)
    row["python"] = subprocess.run([py, "-V"], capture_output=True, text=True).stdout.strip()
    guard = b3.Guard()
    if not guard.between_cases():
        row.update(status="not started", why="the memory guard or a stop file held the start")
        return _write(row)
    t_lock = time.monotonic()
    swe_envlock.hold(py, wait_busy=True, log=b3.log)
    row["env_lock_wait_s"] = round(time.monotonic() - t_lock, 1)
    try:
        b3.STEPS = b3.STEPS or b3.Steps()
        b3.configure(REPO, ver, py)
        # b3.configure sets sympy's noslow setting since 2026-12-08 (noslow.py); "full" is the whole suite, as measured
        PL.CFG["pytest_args"] = list(NOSLOW) if setting == "noslow" else []
        t0 = time.monotonic()
        tree, _, inst_info = b3.base_tree(x, f"m{cpu}")
        row["setup_s"] = round(time.monotonic() - t0, 1)
        if inst_info:
            row["install_note"] = inst_info
        if not any(os.path.exists(os.path.join(tree, t_)) for t_ in PL.CFG["targets"]):
            alt = os.path.join(PL.CFG["pkg"], "tests")
            if os.path.isdir(os.path.join(tree, alt)):
                PL.CFG["targets"] = [alt]
        row["targets"], row["pytest_args"] = list(PL.CFG["targets"]), list(PL.CFG["pytest_args"])
        if inst_info:
            err = b1b.importable(tree, PL.CFG["pkg"])
            if err:
                row.update(status="skip", why=f"{b1b.OLD_BUILD_WHY}; without install: {err}")
                return _write(row)
        d = os.path.join(PL.WORK, "measure-plain", inst + ("" if setting == "full" else "-" + setting))
        os.makedirs(d, exist_ok=True)
        t = time.monotonic()
        try:
            with b3.STEPS.step("plain run (base)"):
                base = PL.run_tests(tree, os.path.join(d, "base_outcomes.json"))
            row["status"] = "ok" if base else "no outcomes"
            row["tests"] = len(base or {})
            row["failing"] = len(PL.failing(base)) if base else None
        except subprocess.TimeoutExpired:
            row["status"] = f"over {limit} s"
        row["plain_s"] = round(time.monotonic() - t, 1)
        if PL.LAST_RETRY[0]:
            row["retried"] = {"first_s": PL.LAST_RETRY[0]["first"]["secs"]}
        row["steps"] = b3.STEPS.take()
    except Exception as e:  # noqa: BLE001
        row.update(status="error", error=repr(e)[:500])
    finally:
        swe_envlock.release()
    return _write(row)


def _write(row):
    row["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "a") as fh:
        fh.write(json.dumps(row) + "\n")
    b3.say(f"B3 SYMPY PLAIN: {row['id']} ({row['version']}, {row.get('setting', 'full')}) on CPU {row['cpu']}: "
           f"{row['status']}"
           + (f", plain run {row['plain_s']} s" if "plain_s" in row else "")
           + (f", {row['tests']} tests" if row.get("tests") else ""))
    print(json.dumps(row)[:600], flush=True)
    return 0


if __name__ == "__main__":
    if sys.argv[1] == "versions":
        for v in versions():
            print(*v)
    else:
        sys.exit(run(sys.argv[2], sys.argv[3], *(sys.argv[4:5] or ["full"])))
