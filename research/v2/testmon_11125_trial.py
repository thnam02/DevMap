"""testmon_11125_trial.py (user, 2026-12-27): a trial of pytest-testmon 2.2.0 on one reversed fix whose stored testmon
entry is "not installed": pytest-dev__pytest-11125 (B1b, scenario R). The steps of testmon_pytest_rerecord.py, on a
COPY of the environment (swe/envcopies/pytest-dev__pytest__7.4.tm11125); the original environment, src and every stored
row, table and statistic stay as they are.

  prep   copy the environment; ask uv (dry run) why testmon could not be installed; F (the stored map's own commit) in
         the tree trees/tm-11125-trial, installed in the copy (editable, --no-deps, as B1b does per instance);
         pytest-testmon 2.2.0 and coverage 7.17.5 (the version beside testmon in the 8.0 environment) added --no-deps
  run    testmon's database recorded at F (pipeline.testmon, limit 7200 s), then the fix reversed (R) and testmon's own
         selection run; completeness against the stored base run; scored with b1.score and visible.annotate_new

Everything goes to results/b1b/testmon-11125-trial-20261227/ (result.json, the full output of both runs, gzip)."""
import collections
import gzip
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import b1b  # noqa: E402
import pipeline as PL  # noqa: E402
import visible  # noqa: E402

W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
REPO, ID = "pytest-dev__pytest", "pytest-dev__pytest-11125"
ORIG = os.path.join(W, "swe", "envs", f"{REPO}__7.4")
COPY = os.path.join(W, "swe", "envcopies", f"{REPO}__7.4.tm11125")
TREE = os.path.join(W, "trees", "tm-11125-trial")
OUT = os.path.join(HERE, "results", "b1b", "testmon-11125-trial-20261227")
PDIR = os.path.join(W, f"b1b-{REPO}", "b1b", ID)
DB = os.path.join(W, "tm-11125-trial", "testmondata")
RESULT = os.path.join(OUT, "result.json")
PY = os.path.join(COPY, "bin", "python")
VERSION = "7.4.0.dev149+g8e6bd9b02"   # the stored row's env_deps.excluded
os.environ["UV_CACHE_DIR"] = os.path.join(W, "tm-11125-trial", "uv-cache")   # uv's own cache is left as it is


def uv(*a):
    return subprocess.run(["uv", "pip", *a], capture_output=True, text=True, timeout=1800)


def must(r, what):
    if r.returncode:
        raise RuntimeError(f"{what}: {r.stderr[-1500:]}")


def freeze(d):
    r = subprocess.run([os.path.join(d, "bin", "python"), "-c", "import importlib.metadata as m; print('\\n'.join("
                        "sorted(f\"{x.metadata['Name']}=={x.version}\" for x in m.distributions())))"],
                       capture_output=True, text=True)
    return r.stdout.split()


def listing(d):
    """Path, size, mtime of everything in the environment: equal before and after when nothing touched it."""
    out = []
    for r, _, fs in os.walk(d):
        for f in fs:
            s = os.lstat(os.path.join(r, f))
            out.append((os.path.relpath(os.path.join(r, f), d), s.st_size, s.st_mtime_ns))
    return sorted(out)


def save(res):
    os.makedirs(OUT, exist_ok=True)
    with open(RESULT + ".tmp", "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    os.replace(RESULT + ".tmp", RESULT)


def instance():
    for line in open(os.path.join(W, "swe", "instances.jsonl")):
        if f'"{ID}"' in line:
            x = json.loads(line)
            if x["instance_id"] == ID:
                return x


def stored_row():
    f = os.path.join(HERE, "results", "b1b", "rows.w0.jsonl")
    return [r for r in map(json.loads, open(f)) if r["id"] == ID][-1]


def build_f(want):
    src = b1b.P.repo_clone(REPO)
    if not os.path.isdir(os.path.join(TREE, ".git")):
        os.makedirs(os.path.dirname(TREE), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, TREE], check=True)
    b1b.git(TREE, "fetch", "-q", os.path.join(W, f"b1b-{REPO}", "trees", "w0"), want)
    PL.plain_checkout(TREE, want)
    b1b.git(TREE, "checkout", "-q", "-f", want)
    b1b.git(TREE, "clean", "-q", "-fdx")


def prep():
    if os.path.exists(COPY) or os.path.exists(TREE):
        raise SystemExit("the copy or the tree exists already")
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    row = stored_row()
    before = listing(ORIG)
    res = {"id": ID, "scenario": "R", "started": time.strftime("%FT%TZ", time.gmtime()), "original_env": ORIG,
           "env_copy": COPY, "tree": TREE}
    want = PL.jload(os.path.join(PDIR, "covmap.json"))["__base__"]["commit"]
    deps = b1b.deps_fingerprint(os.path.join(ORIG, "bin", "python"), REPO)
    res["rebuild"] = {"fixed_commit": want, "stored_env_deps": row["env_deps"], "env_deps_now": deps,
                      "deps_equal": deps["hash"] == row["env_deps"]["hash"]}
    shutil.copytree(ORIG, COPY, symlinks=True)
    res["packages_original"] = freeze(COPY)
    r = uv("install", "--dry-run", "--python", PY, "pytest-testmon==2.2.0")
    res["why_not_installed"] = {"command": "uv pip install --dry-run pytest-testmon==2.2.0 (in the copy, before any change)",
                                "rc": r.returncode, "output": (r.stdout + r.stderr)[-3000:]}
    r = uv("install", "--dry-run", "--python", PY, "pytest-testmon==2.2.0", f"pytest=={VERSION}")
    res["why_not_installed_pinned"] = {"command": f"the same with the installed pytest kept (pytest=={VERSION})",
                                       "rc": r.returncode, "output": (r.stdout + r.stderr)[-3000:]}
    save(res)
    b1b.configure(REPO, PY)
    build_f(want)
    must(uv("install", "-q", "--python", PY, "--no-deps", "-e", TREE), "install F")
    must(uv("install", "-q", "--python", PY, "--no-deps", "pytest-testmon==2.2.0", "coverage==7.17.5"), "install testmon")
    res["packages_copy"] = freeze(COPY)
    res["rebuild"]["pytest_in_copy"] = next(p for p in res["packages_copy"] if p.lower().startswith("pytest=="))
    res["rebuild"]["pytest_equal"] = res["rebuild"]["pytest_in_copy"] == f"pytest=={VERSION}"
    res["original_env_unchanged"] = listing(ORIG) == before
    save(res)
    print(json.dumps(res, indent=1))


_RUNS = []


def capture_testmon_runs():
    """Keep the full output and exit code of testmon's two pytest runs (pipeline runs them)."""
    real = subprocess.run

    def run(args, *a, **kw):
        t = time.time()
        r = real(args, *a, **kw)
        if isinstance(args, list) and "--testmon" in args:
            name = "selection" if "--co" in args else "recording"
            for k in ("stdout", "stderr"):
                with gzip.open(os.path.join(OUT, f"{name}.{k}.txt.gz"), "wt") as fh:
                    fh.write(getattr(r, k) or "")
            _RUNS.append({"run": name, "command": args, "rc": r.returncode, "s": round(time.time() - t, 1),
                          "limit_s": kw.get("timeout"), "last_lines": (r.stdout or "").splitlines()[-6:]})
        return r
    PL.subprocess.run = run


def complete(base):
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    cols = [x[1] for x in c.execute("pragma table_info(test_execution)")]
    got = {n.replace(TREE, "<tree>"): bool(f) for n, f in c.execute("select test_name, failed from test_execution")}
    pk = c.execute("select system_packages from environment").fetchall()
    c.close()
    b = {re.sub(r"/home/[^\[\]]*?/trees/[^/\]]+", "<tree>", n): ok for n, (ok, _) in base.items()}
    return {"base_tests": len(b), "recorded_tests": len(got), "columns": cols,
            "in_base_not_recorded": sorted(set(b) - set(got)), "recorded_not_in_base": sorted(set(got) - set(b)),
            "outcome_differs": sorted(n for n in b if n in got and got[n] == b[n]),
            "recorded_failing": sorted(n for n in got if got[n]), "base_failing": sorted(n for n in b if not b[n]),
            "db_packages": [x[0] for x in pk], "complete": set(b) <= set(got)}


def run():
    res = json.load(open(RESULT))
    x, row = instance(), stored_row()
    before = listing(ORIG)
    b1b.configure(REPO, PY)
    capture_testmon_runs()
    res["run_started"] = time.strftime("%FT%TZ", time.gmtime())
    res["runs"] = _RUNS
    try:
        cov = PL.jload(os.path.join(PDIR, "covmap.json"))
        base = PL.jload(os.path.join(PDIR, "base_outcomes.json"))
        f = cov["__base__"]["commit"]
        b1b.keep_generated(TREE)
        if os.path.exists(DB):
            os.remove(DB)
        if not PL.testmon(TREE, DB):
            raise RuntimeError("testmon recorded nothing (WORK/testmon.log)")
        res["complete"] = complete(base)
        save(res)
        res["changed"] = b1b.reverse(TREE, f, b1b.source_part(x["patch"]))
        res["version_file_kept_in_R"] = os.path.isfile(os.path.join(TREE, b1.KEEP_ON_CLEAN[0]))
        plain = {k: t for k, (ok, t) in base.items()}
        got = set(PL.testmon_select(TREE, DB))
        universe = set(b1.universe_at(cov, base, PL.failing(base), row["universe_def"])[0])
        paths = {m.group(1) for n in universe for m in [re.search(r"(/home/[^\[\]]*?/trees/[^/\]]+)/", n)] if m}
        ren = {n.replace(TREE, next(iter(paths))) for n in got} if len(paths) == 1 else set(got)
        always = {n for n in universe if n.split("::", 1)[0] in set(PL._noext_test_files(TREE))}
        ref, _ = b1.affected(TREE, cov, universe)
        ce = PL.TESTMON_LAST["collect_errors"]
        s = (ren & universe) | always
        truth = row["R"]["failing"]
        sc = {"tools": b1.score({"testmon": s}, {"testmon": {"collect_errors": ce, "status": PL.TESTMON_LAST["status"]}},
                                universe, plain, truth, ref)}
        visible.annotate_new(sc, {"testmon": sorted(ren), "testmon_collect_errors": ce})
        e = sc["tools"]["testmon"]
        res["selection"] = {"raw": len(got), "outside_universe": sorted(ren - universe), "always_added": len(always),
                            "by_file": dict(collections.Counter(n.split("::", 1)[0] for n in s))}
        res["score"] = {"universe": len(universe), "universe_row": row["universe"],
                        "ref_reproduced": {k: (None if v is None else len(v)) for k, v in ref.items()} == row["R"]["ref"],
                        "failing": truth, "failing_n": len(truth),
                        "main_rule_caught": len(truth) - len(e["missed_visible"]),
                        "original_rule_caught": len(truth) - len(e["missed"]),
                        "visible_rule": sc["visible_rule"], "testmon": e}
        with gzip.open(os.path.join(OUT, "selected.json.gz"), "wt") as fh:
            json.dump(sorted(ren), fh)
    except Exception:  # noqa: BLE001
        res["error"] = traceback.format_exc()[-4000:]
    res["original_env_unchanged_after_run"] = listing(ORIG) == before
    res["ended"] = time.strftime("%FT%TZ", time.gmtime())
    save(res)
    print(json.dumps({k: res.get(k) for k in ("runs", "error", "score", "original_env_unchanged_after_run")}, indent=1)[:5000])


if __name__ == "__main__":
    {"prep": prep, "run": run}[sys.argv[1]]()
