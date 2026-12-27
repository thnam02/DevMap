"""(user, 2026-12-08) Before sympy's B3/B1b set-up correction: does B1's noslow plugin (plug/noslow.py, run with
`-o addopts= -p noslow`) work on each sympy version of the B3 set under its SWE environment (Python 3.12)?

Per version, the first instance of that version in SYMPY_ORDER.json: a tree of its own (b3-sympy__sympy/trees/nscheck-
<version>, a shared clone) at the base commit with the reference tests applied, as the lane's base tree, but not
installed (`python -m pytest` from the tree imports the tree's sympy first). Collection only, no test runs:
  - how `slow` is defined in sympy/testing/pytest.py and whether `tooslow` exists (text of the file);
  - collect-only as B3 runs it today (no pytest options), with noslow, and with `-m "slow or tooslow"` (the marked set);
  - the noslow plugin's own count (it deselects through pytest_deselected, so pytest prints "(K deselected)").
The environment's lock is held while its version is checked (one lock per SWE environment).
Writes results/b3/measure_sympy/noslow_check.json.

  python sympy_noslow_check.py [VERSION ...]
"""
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1b  # noqa: E402
import b3  # noqa: E402
import b3_plain_measure as M  # noqa: E402
import pipeline as PL  # noqa: E402
import swe_envlock  # noqa: E402

OUT = os.path.join(b3.RES, "b3", "measure_sympy", "noslow_check.json")
PLUG = os.path.join(HERE, "plug")
BASE = ["-p", "no:cacheprovider", "-p", "no:randomly", "--collect-only", "-q", "--continue-on-collection-errors"]
MODES = {"as B3 today (no options)": [],
         "noslow (B1's setting)": ["-o", "addopts=", "-p", "noslow"],
         "marked slow or tooslow": ["-o", "addopts=", "-m", "slow or tooslow"]}


def tree_at(x, v):
    src = b3.P.repo_clone(M.REPO)
    b3.P.ensure_commit(src, x["base_commit"])
    t = os.path.join(PL.BASE_WORK, f"b3-{M.REPO}", "trees", f"nscheck-{v}")
    if not os.path.isdir(os.path.join(t, ".git")):
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, t], check=True)
    b1b.git(t, "fetch", "-q", src, x["base_commit"], check=False)
    b1b.git(t, "checkout", "-q", "-f", x["base_commit"])
    b1b.git(t, "clean", "-q", "-fdx")
    if x.get("test_patch"):
        tp = x["test_patch"]
        b1b.git(t, "apply", "-", inp=tp if tp.endswith("\n") else tp + "\n")
    return t


def summary(text):
    """pytest -q --collect-only's last line -> {collected, selected, deselected, errors}."""
    last = [l for l in text.splitlines() if re.search(r"\d+ (tests? )?(collected|deselected|selected)|error", l)]
    line = last[-1] if last else ""
    m = re.search(r"(\d+)/(\d+) tests? collected \((\d+) deselected\)", line)
    if m:
        out = {"selected": int(m[1]), "collected": int(m[2]), "deselected": int(m[3])}
    else:
        m = re.search(r"(\d+) tests? collected", line)
        out = {"selected": int(m[1]) if m else None, "collected": int(m[1]) if m else None, "deselected": 0}
    e = re.search(r"(\d+) errors?", line)
    out["errors"] = int(e[1]) if e else 0
    out["line"] = line.strip()[:300]
    return out


def check(v, inst):
    x = b3.P.load_instances()[inst]
    py = b1b.envs_ok()[(M.REPO, v)]
    res = {"instance": inst, "base_commit": x["base_commit"]}
    t0 = time.monotonic()
    swe_envlock.hold(py, wait_busy=True, log=b3.log)
    try:
        res["env_lock_wait_s"] = round(time.monotonic() - t0, 1)
        res["python"] = subprocess.run([py, "-V"], capture_output=True, text=True).stdout.strip()
        res["pytest"] = subprocess.run([py, "-m", "pytest", "--version"], capture_output=True, text=True).stdout.strip()
        t = tree_at(x, v)
        pt = os.path.join(t, "sympy", "testing", "pytest.py")
        if not os.path.exists(pt):
            pt = os.path.join(t, "sympy", "utilities", "pytest.py")
        src = open(pt).read() if os.path.exists(pt) else ""
        res["slow_def"] = [l.strip() for l in src.splitlines() if re.match(r"\s*(slow|tooslow)\s*=", l)
                           or re.match(r"\s*def (slow|tooslow)\b", l)]
        res["tooslow_defined"] = bool(re.search(r"\btooslow\b", src))
        res["running_pytest_flag"] = "_running_pytest" in open(os.path.join(t, "conftest.py")).read() + src \
            if os.path.exists(os.path.join(t, "conftest.py")) else None
        env = dict(os.environ, PYTHONPATH=PLUG, PYTHONDONTWRITEBYTECODE="1")
        for name, args in MODES.items():
            s = time.monotonic()
            r = subprocess.run([py, "-m", "pytest", *BASE, *args, "sympy"], cwd=t, env=env, capture_output=True,
                               text=True, timeout=1800)
            res[name] = {**summary(r.stdout + r.stderr), "rc": r.returncode, "s": round(time.monotonic() - s, 1)}
        a, n, k = res["as B3 today (no options)"], res["noslow (B1's setting)"], res["marked slow or tooslow"]
        res["works"] = bool(n["deselected"]) and n["deselected"] == k["selected"] and \
            n["collected"] == a["collected"] and n["selected"] == a["selected"] - n["deselected"]
    finally:
        swe_envlock.release()
    return res


def main(vs):
    out = json.load(open(OUT)) if os.path.exists(OUT) else {"why": __doc__.split("\n\n")[0], "versions": {}}
    for v, inst, *_ in M.versions():
        if vs and v not in vs:
            continue
        try:
            out["versions"][v] = check(v, inst)
        except Exception as e:  # noqa: BLE001
            out["versions"][v] = {"instance": inst, "error": repr(e)[:400]}
        q = out["versions"][v]
        print(v, inst, "works" if q.get("works") else "NOT CONFIRMED", {k: (q[k].get("collected"), q[k].get(
            "selected"), q[k].get("deselected"), q[k].get("errors")) for k in MODES if k in q}, q.get("error", ""),
              flush=True)
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        json.dump(out, open(OUT + ".tmp", "w"), indent=1)
        os.replace(OUT + ".tmp", OUT)


if __name__ == "__main__":
    main(sys.argv[1:])
