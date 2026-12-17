"""B1b: real bugs from reversed SWE-bench fixes (evaluation plan, RQ1 and RQ2).

A SWE-bench task comes with a real developer fix and the tests that catch the bug (FAIL_TO_PASS). Start from the fixed
version with its tests (F = base commit + test patch + reference fix, committed), then reverse the fix's source
changes: the change reintroduces a real developer's bug whose failing tests are known (RTSCheck built DefectsEP the same
way from Defects4J). Every tool's data is collected at F; every tool selects for the reversal.

Ground truth: tests that fail after the reversal and passed at F, confirmed as in b1.py (fail in all 3 re-runs of the
reversal, pass in all 3 at F); FAIL_TO_PASS tests are part of it by construction, and whether each failed here is
recorded (a task whose FAIL_TO_PASS tests do not fail here is kept and flagged: the environment differs).
Tools, metrics and the affected-tests references are b1.py's (same functions).

Instances: SWE-bench's full test split ($PROVISO_WORK/swe/instances.jsonl, written by swe_regressions.py, with
patches) for the repositories with a working environment (results/swe/envs.jsonl, built by swe_probe.py), sampled by
repository with a fixed seed, round robin over repositories, at most N.

Usage (PC, after swe_probe.py has built the environments):
  python research/v2/b1b.py [N] [--repos a,b] [--workers W]     # resumable; results/b1b/rows.w*.jsonl
  python research/v2/b1b.py --list [N]                          # the sampled instances
  python research/v2/b1b.py report                              # results/b1b/report.md
Instances that share an environment run one after another (each is installed into it, editable); environments run in
parallel (--workers)."""
from __future__ import annotations

import collections
import glob
import hashlib
import json
import os
import random
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import swe_eval as E  # noqa: E402
import swe_probe as P  # noqa: E402
from dc_engine import impact as I  # noqa: E402
import noslow  # noqa: E402

OUT = os.path.join(HERE, "results", "b1b")
SEED = "b1b-2026-11-24"
SRC_LAYOUT = {"pytest-dev__pytest": ["src"], "pallets__flask": ["src"]}   # src layout: import paths
# (2026-11-29) universe definition (b1.universe_at): the repositories started before the switch to P's plain run keep
# the map's universe until the ValueRTS-only redo (all seven had rows when the switch was decided: instances are taken
# round-robin over the repositories, so no repository boundary was left); any other repository: "plain"
MAP_UNIVERSE = set()   # (2026-11-30, user) B1b on P's plain run, as B1: every instance run from now on; stored rows
# keep their definition (map) until the ValueRTS-only redo, which scores them on the plain run
MAP_UNIVERSE_BEFORE = {"mwaskom__seaborn", "pallets__flask", "pydata__xarray", "pylint-dev__pylint", "pytest-dev__pytest",
                "sphinx-doc__sphinx", "sympy__sympy"}


def envs_ok() -> dict:
    out = {}
    path = os.path.join(P.OUT, "envs.jsonl")
    for line in open(path) if os.path.exists(path) else []:
        r = json.loads(line)
        if r.get("ok"):
            out[(r["repo"], r["version"])] = os.path.join(P.WORK, "envs", r["env"], "bin", "python")
    return out


def sample(n: int, repos: set | None = None) -> list[dict]:
    meta = P.load_instances()
    envs = envs_ok()
    by_repo: dict = {}
    for iid, x in sorted(meta.items()):
        repo = iid.rsplit("-", 1)[0]
        if repo not in E.LAYOUT or (repos and repo not in repos):
            continue
        if (repo, x.get("version")) not in envs or not x.get("patch") or not x.get("FAIL_TO_PASS"):
            continue
        by_repo.setdefault(repo, []).append(x)
    rnd = random.Random(SEED)
    for v in by_repo.values():
        rnd.shuffle(v)
    out, k = [], 0
    while len(out) < n and any(k < len(v) for v in by_repo.values()):
        for repo in sorted(by_repo):
            if k < len(by_repo[repo]) and len(out) < n:
                out.append(by_repo[repo][k])
        k += 1
    return out


def source_part(patch: str) -> str:
    """The patch's changes to non-test files (the reference fix sometimes touches a test helper too)."""
    keep = []
    for part in re.split(r"(?m)^(?=diff --git )", patch):
        m = re.match(r"diff --git a/(\S+) b/(\S+)", part)
        if m and (I._is_test_path(m.group(1)) or I._is_test_path(m.group(2))):
            continue
        keep.append(part)
    return "".join(keep)


def configure(repo: str, py: str):
    """pipeline's project settings for this repository, under its own work folder (b1b-<repo>)."""
    pkg, targets = E.LAYOUT[repo]
    name = f"b1b-{repo}"
    PL.REPOS[name] = {"url": P.repo_clone(repo), "commit": None, "pkg": pkg, "targets": targets, "mutate": None,
                      "test_dirs": targets[0], "pythonpath": SRC_LAYOUT.get(repo, []), "pytest_args": [],
                      "before_test": "", "nr_repo": repo.split("__", 1)[1], "pip": []}
    PL.use(name)
    # (user, 2026-12-08) B1's TDAD skip (pipeline.TDAD_SKIP, keyed on B1's project name, e.g. "sympy") applies under
    # B1b's project name too, so TDAD's index is not attempted where B1 recorded it as not completing (sympy: its test
    # linking ran out of memory, over 23 GB); b1.prepare_assets then records B1's reason as TDAD's error
    short = repo.split("__", 1)[1]
    if short in PL.TDAD_SKIP:
        PL.TDAD_SKIP[name] = PL.TDAD_SKIP[short]
    noslow.apply(repo)   # (user, 2026-12-08) sympy: its suite without the slow-marked tests, for every run (noslow.py)
    PL.PY = py
    b1._FP = None   # the environment fingerprint is per interpreter
    # (2026-12-06, user) one lock per SWE environment, shared with B3 and the side lane (swe_envlock.py): this process
    # uses the environment only while it holds its lock (waits while B3 or another job holds it)
    import swe_envlock
    swe_envlock.hold(py)


def git(tree, *a, check=True, inp=None):
    r = subprocess.run(["git", "-c", "user.email=b1b@proviso", "-c", "user.name=proviso-b1b", "-C", tree, *a],
                       capture_output=True, text=True, input=inp)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(a[:2])}: {r.stderr[-300:]}")
    return r.stdout


def fixed_tree(x: dict, i: int) -> tuple[str, str]:
    """(tree, F): the base commit + test patch + reference fix, committed in a worker tree, installed (editable)."""
    repo = x["instance_id"].rsplit("-", 1)[0]
    src = P.repo_clone(repo)
    P.ensure_commit(src, x["base_commit"])
    tree = os.path.join(PL.WORK, "trees", f"w{i}")
    if not os.path.isdir(os.path.join(tree, ".git")):
        os.makedirs(os.path.dirname(tree), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, tree], check=True)
    git(tree, "fetch", "-q", src, x["base_commit"], check=False)
    PL.plain_checkout(tree, x["base_commit"])   # files git cannot convert (working-tree-encoding): see pipeline
    git(tree, "checkout", "-q", "-f", x["base_commit"])
    git(tree, "clean", "-q", "-fdx", "-e", ".dc-engine")
    for what in ("test_patch", "patch"):
        if x.get(what):
            git(tree, "apply", "-", inp=x[what] if x[what].endswith("\n") else x[what] + "\n")
    git(tree, "add", "-A")
    # a fixed commit date makes F's hash the same in every run, so data recorded at F stays valid on a re-run
    when = git(tree, "log", "-1", "--format=%cI", x["base_commit"]).strip()
    os.environ.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    try:
        git(tree, "commit", "-q", "--allow-empty", "-m", f"{x['instance_id']}: fixed version with its tests")
    finally:
        os.environ.pop("GIT_AUTHOR_DATE", None)
        os.environ.pop("GIT_COMMITTER_DATE", None)
    f = git(tree, "rev-parse", "HEAD").strip()
    r = P.run(["uv", "pip", "install", "-q", "--python", PL.PY, "--no-deps", "-e", tree], timeout=1800)
    keep_generated(tree)
    if r.returncode:
        if OLD_BUILD in r.stderr:
            # old versioneer build scripts (xarray 0.12-0.14) use configparser.SafeConfigParser, removed in Python
            # 3.12, which Proviso needs (sys.monitoring): no install; the tree is first on PYTHONPATH (pipeline.env)
            return tree, f, {"install": "skipped", "install_why": OLD_BUILD_WHY}
        raise RuntimeError("install: " + r.stderr[-300:])
    return tree, f, {}


OLD_BUILD = "SafeConfigParser"
OLD_BUILD_WHY = "old build script not runnable on Python 3.12"


def collection(tree: str, base: dict, f2p: list, test_patch: str) -> dict:
    """What collected at the fixed version (no install): test files with collected tests, out of the test files on disk
    in the targets (pytest's default names test_*.py, *_test.py); and the FAIL_TO_PASS tests with no collected node."""
    nodes = sorted(n for n in base if "::" in n)
    broken = {n for n in base if "::" not in n and not base[n][0]}
    collected = b1._files(nodes) - broken
    on_disk = set()
    for t in PL.CFG["targets"]:
        for root, dirs, fs in os.walk(os.path.join(tree, t)):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            on_disk |= {os.path.relpath(os.path.join(root, f), tree) for f in fs
                        if f.endswith(".py") and (f.startswith("test_") or f.endswith("_test.py"))}
    total = len(on_disk | collected | broken)
    tp_files = re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", test_patch)
    missing = [t for t in f2p if not E.resolve(t, nodes, tp_files)]
    return {"collected_test_files": len(collected), "test_files_total": total,
            "collected_share": round(len(collected) / max(1, total), 3), "collect_error_files": len(broken),
            "collect_error_file_names": sorted(broken)[:20], "test_files_seen": len(collected | broken),
            "f2p": len(f2p), "f2p_not_collected": missing[:20], "f2p_not_collected_n": len(missing)}


def importable(tree: str, pkg: str) -> str:
    """'' if the package imports from the tree (the tree's own copy, not an installed one), else the error's tail."""
    code = (f"import {pkg}, os, sys; f = os.path.realpath({pkg}.__file__); "
            f"sys.exit(0 if f.startswith(os.path.realpath(sys.argv[1]) + os.sep) else 'imported from ' + f)")
    r = subprocess.run([PL.PY, "-c", code, tree], cwd=tree, env=PL.env(tree), capture_output=True, text=True,
                       timeout=600)
    return "" if r.returncode == 0 else (r.stderr.strip().splitlines() or ["exit %d" % r.returncode])[-1][:300]


_GENERATED = {}   # tree -> {path: content}: what the install generated there (b1.KEEP_ON_CLEAN)


def keep_generated(tree: str):
    """(2026-12-03, user) Remember the files the install generated in the tree (b1.KEEP_ON_CLEAN, e.g. pytest's
    src/_pytest/_version.py), so the trees made from it for the other tools get them too (side_tree); b1.to_parent
    keeps them in the tree itself through scenario R."""
    _GENERATED[tree] = {k: open(os.path.join(tree, k)).read() for k in b1.KEEP_ON_CLEAN
                        if os.path.isfile(os.path.join(tree, k))}


def side_tree(tree: str, f: str):
    def make(name):
        d = os.path.join(PL.WORK, "trees", name)
        if not os.path.isdir(os.path.join(d, ".git")):
            subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", tree, d], check=True)
        git(d, "fetch", "-q", tree, f, check=False)
        PL.plain_checkout(d, f)
        git(d, "checkout", "-q", "-f", f)
        git(d, "clean", "-q", "-fdx", "-e", ".dc-engine", "-e", ".tdad")
        for k, text in _GENERATED.get(tree, {}).items():   # (2026-12-03) as the install left them in the tree
            with open(os.path.join(d, k), "w") as fh:
                fh.write(text)
        return d
    return make


def reverse(tree: str, f: str, fix: str) -> list[str]:
    """The reference fix's source changes undone on F (HEAD stays at F). Returns the changed paths."""
    b1.to_parent(tree, f)
    git(tree, "apply", "-R", "-", inp=fix if fix.endswith("\n") else fix + "\n")
    return sorted(set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", fix)))


def run_instance(x: dict, i: int) -> dict:
    fix = source_part(x["patch"])
    if not fix.strip():
        return {"status": "skip", "why": "the reference fix changes test files only"}
    d = os.path.join(PL.WORK, "b1b", x["instance_id"])
    os.makedirs(d, exist_ok=True)
    tree, f, inst = fixed_tree(x, i)
    # (2026-11-28) the repository's test folder moved over its history (seaborn: seaborn/tests, later tests): when no
    # configured target exists at this commit, use <package>/tests if it does (as b1.use_targets does for B1)
    if not any(os.path.exists(os.path.join(tree, t_)) for t_ in PL.CFG["targets"]):
        alt = os.path.join(PL.CFG["pkg"], "tests")
        if os.path.isdir(os.path.join(tree, alt)):
            PL.CFG["targets"] = [alt]
            PL.CFG["test_dirs"] = alt
    if inst:   # not installed (old build script): run only if the package imports from the tree and its tests collect
        err = importable(tree, PL.CFG["pkg"])
        if err:
            return {"status": "skip", "why": f"{OLD_BUILD_WHY}; without install: {err}", **inst}
    t = time.time()
    try:
        base = PL.run_tests(tree, os.path.join(d, "base_outcomes.json"))
    except subprocess.TimeoutExpired:
        if not PL.CFG.get("noslow"):
            raise
        # (user, 2026-12-08) sympy: a plain run (without the slow-marked tests) over the suite limit: not runnable
        # within the suite limit; B1b counts not-runnable instances as skipped, with the cause (as NOT_RUNNABLE)
        return {"status": "skip", "why": noslow.NOT_RUNNABLE_WHY.format(limit=run_limit()),
                "not_runnable": "suite limit", **inst}
    base_s = round(time.time() - t, 1)
    if not base:
        tail = PL.LAST_NO_OUTCOMES[0] or {}   # (2026-12-02) the plain run's exit status and last 50 lines
        return {"status": "skip", "why": (f"{OLD_BUILD_WHY}; without install the tests do not collect" if inst else
                                          "the suite produced no outcomes at the fixed version")
                + (f" (exit {tail.get('rc')})" if tail else ""), "plain_run_tail": tail.get("tail"), **inst}
    f2p = json.loads(x["FAIL_TO_PASS"]) if isinstance(x["FAIL_TO_PASS"], str) else x["FAIL_TO_PASS"]
    if inst:   # how much of the suite collects without install; every FAIL_TO_PASS test must be collected
        inst.update(collection(tree, base, f2p, x.get("test_patch") or ""))
        if inst["f2p_not_collected"]:
            return {"status": "skip", "why": f"{OLD_BUILD_WHY}; without install {inst['f2p_not_collected_n']} of "
                                             f"{len(f2p)} FAIL_TO_PASS tests not collected", **inst}
        if inst["collect_error_files"] * 2 > inst["test_files_seen"]:
            return {"status": "skip", "why": f"{OLD_BUILD_WHY}; without install {inst['collect_error_files']} of "
                                             f"{inst['test_files_seen']} test files fail to collect", **inst}
    plain = {k: tt for k, (ok_, tt) in base.items()}
    base_fail = PL.failing(base)
    t = time.time()
    cov = b1.covmap_at(tree, os.path.join(d, "covmap.json"), f)
    record_s = round(time.time() - t, 1)
    how = "map" if x["instance_id"].rsplit("-", 1)[0] in MAP_UNIVERSE else "plain"
    universe, missing = b1.universe_at(cov, base, base_fail, how)
    avail = b1.tools_available()
    repo_ = x["instance_id"].rsplit("-", 1)[0]
    ns_check = noslow.check_due(repo_, OUT)   # (user, 2026-12-08) the first sympy instance: each tool's own record
    rl = noslow.begin(d) if ns_check else None
    try:
        assets, asset_s = b1.prepare_assets(tree, f, i, d, avail, side_tree(tree, f))
    finally:
        if ns_check:
            noslow.end()
    row = {"status": "ok", **inst, "base_s": base_s, "base_tests": len(base), "base_failing": len(base_fail),
           "universe_def": how, "universe_map_missing": len(missing), "universe_map_missing_ids": missing[:20],
           "universe": len(universe), "universe_s": round(sum(plain.get(n, 0) for n in universe), 2),
           "record_s": record_s, **asset_s, "tools_available": avail,
           "f2p": len(f2p), "f2p_failing_at_fixed": sorted(t_ for t_ in f2p if t_ in base_fail)[:10]}
    if PL.LAST_STALLS[0]:   # (2026-12-01) recwatch: the recording stalled once and was retried
        row["recorder_stalls"] = PL.LAST_STALLS[0]
        row["timing_unusable"] = "the recording stalled and was retried (recwatch): record_s not used for overhead"
    if PL.CFG.get("noslow"):
        row["suite_excludes"] = "tests marked slow or tooslow (noslow.py, user 2026-12-08)"
    if ns_check:
        ok_, res = noslow.check(tree, base, PL.jload(os.path.join(d, "base_outcomes.json.skips"), {}), cov, assets,
                                rl, repo_, x["version"], x["instance_id"], OUT)
        row["noslow_toolcheck"] = noslow.summary(res)
        if not ok_:
            return {"status": "stop", "why": "B1B SYMPY NOSLOW CHECK failed on " + x["instance_id"] + ": " +
                    (res.get("why") or "")}
        noslow.say(f"B1B SYMPY NOSLOW CHECK: {x['instance_id']} passed: {noslow.summary(res)['tests']}")
    try:
        changed = reverse(tree, f, fix)
        ref, ch = b1.affected(tree, cov, universe)
        sets, extra = b1.selections(tree, cov, universe, assets, f, lambda t_: reverse(t_, f, fix),
                                    ch.files or changed)
        b1.add_missing(sets, missing)
        raw = extra.pop("_raw", {})
        sel_ref = b1.save_selections(d, "R", raw)   # every tool's full selection, side file
        t = time.time()
        try:
            outc = PL.run_tests(tree, os.path.join(d, "R_outcomes.json"))
        except subprocess.TimeoutExpired:
            row["R"] = {"timeout": True}
            return row
        run_s = round(time.time() - t, 1)
        ok = PL.ok_filter(base_fail)
        fails = sorted(n for n in PL.failing(outc) if ok(n))
        new = [n for n in fails if n not in universe and not ("::" not in n and n in b1._files(universe))]
        fails = [n for n in fails if n not in new]
        conf, flaky_r, flaky_f = b1.confirm(tree, fails, f, None, "R", d)
        f2p_nodes = {n for t_ in f2p for n in E.resolve(t_, sorted(universe), [])}
        row["R"] = {"changed": changed, "changed_src_py": len(ch.files), "new_source_files": len(ch.new_files),
                    "run_s": run_s, "outcomes": len(outc), "failing": conf, "flaky": flaky_r,
                    "flaky_at_parent": flaky_f, "new_tests_failing": len(new),
                    "f2p_failing": sorted(f2p_nodes & set(conf))[:20], "f2p_resolved": len(f2p_nodes),
                    "other_failing": len(set(conf) - f2p_nodes), "selections": sel_ref,
                    "ref": {k: (None if v is None else len(v)) for k, v in ref.items()},
                    "ref_files": {k: (None if v is None else len(b1._files(v))) for k, v in ref.items()},
                    "tools": b1.score(sets, extra, universe, plain, conf, ref)}
        try:   # (2026-12-03, user) the visible rule beside the original: missed_visible, visible_rule
            import visible
            visible.annotate_new(row["R"], raw)
        except Exception as e:  # noqa: BLE001
            row["R"]["visible_rule"] = {"error": repr(e)[:300]}
    finally:
        b1.to_parent(tree, f)
    return row


MAX_BASE_FAILING = 0.10   # (2026-11-28) inclusion rule, for every tool: at most 10% of the tests fail at base ...
MIN_UNIVERSE_S = 5.0      # ... and the universe takes at least 5 s


def inclusion(r: dict) -> dict:
    """Whether an instance counts (every tool alike); excluded rows stay in the data, marked."""
    if r.get("status") != "ok":
        return {"included": False, "why": f"status {r.get('status')}"}
    sh = (r.get("base_failing") or 0) / max(1, r.get("base_tests") or 1)
    why = [w for w, c in ((f"{100 * sh:.0f}% of tests fail at base (> {100 * MAX_BASE_FAILING:.0f}%)", sh > MAX_BASE_FAILING),
                          (f"universe takes {r.get('universe_s')} s (< {MIN_UNIVERSE_S:g} s)",
                           (r.get("universe_s") or 0) < MIN_UNIVERSE_S)) if c]
    return {"included": not why, "why": "; ".join(why) if why else ""}


def _norm(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def deps_fingerprint(py: str, repo: str) -> dict:
    """b1.fingerprint() without the project under test: each instance installs its own tree (editable), which changes
    the project's version in the package list (and so the 'env' hash); every other package must stay the same within
    one SWE environment. Same format as b1.fingerprint (interpreter version, then sorted name==version lines)."""
    project = _norm(repo.split("__", 1)[1])
    r = subprocess.run([py, "-c", "import sys,importlib.metadata as m;print(sys.version.split()[0]);"
                        "print('\\n'.join(sorted(f'{d.metadata[\"Name\"]}=={d.version}' for d in m.distributions()"
                        " if d.metadata['Name'])))"], capture_output=True, text=True)
    lines = r.stdout.splitlines()
    head, pk = (lines[0] if lines else "?"), lines[1:]
    deps = [l for l in pk if _norm(l.split("==", 1)[0]) != project]
    text = "\n".join([head, *deps]) + "\n"
    return {"python": head, "packages": len(deps), "excluded": [l for l in pk if l not in deps],
            "hash": hashlib.sha256(text.encode()).hexdigest()[:16]}


def env_check(rs: list) -> list:
    """Report lines: one dependencies-only hash per SWE environment (repo, version)."""
    by: dict = {}
    for r in rs:
        h = (r.get("env_deps") or {}).get("hash")
        by.setdefault((r["repo"], r["version"]), {}).setdefault(h, []).append(r["id"])
    bad = {k: v for k, v in by.items() if len(v) > 1 or None in v}
    lines = ["## Environment check: one dependencies-only hash per SWE environment", "",
             "`env_deps.hash`: the environment's packages without the project under test (whose own editable install "
             "changes per instance, and with it `env.hash`).", "",
             f"{len(by) - len(bad)} of {len(by)} environments with rows have a single dependencies-only hash"
             + ("." if not bad else "; not single:"), ""]
    for (repo, ver), v in sorted(bad.items()):
        lines.append(f"- {repo} {ver}: " + "; ".join(f"{h or 'missing'} x {len(ids)} ({', '.join(ids[:3])})"
                                                      for h, ids in v.items()))
    if bad:
        lines.append("")
    return lines


def rows() -> dict:
    """(2026-11-30) rows of this maps format whatever Proviso version wrote them (B1b's stored rows are v2.3.2's, its new
    instances run on v2.5: a run must not redo the stored ones, and the report shows both)."""
    out = {}
    fmt = PL.ROW_FORMAT.split("/")[0]
    for path in sorted(glob.glob(os.path.join(OUT, "rows.w*.jsonl"))):
        for line in open(path):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if str(r.get("format", "")).split("/")[0] == fmt:
                out[r["id"]] = r
    return out


# (2026-11-30, user) sympy: every suite run limited at 3600 s (8 of its instances timed out at 1800 s; those rows are
# superseded by the limit, not errors); the other repositories keep 1800 s. A run's limit is PROVISO_TEST_TIMEOUT: a
# worker runs only the instances whose repository's limit is the run's, and the row records it (suite_limit_s).
SUITE_LIMIT = {"sympy__sympy": 3600}
DEFAULT_LIMIT = 1800
# (2026-11-30, user) sympy: a fixed-order subset, the first 25 of its sampled instances in the sample's own (seeded)
# order, not picked by version or result; the others stay queued and run only on the user's word. The order is the
# stored sample B1b ran (sample_list.txt, 437 instances): sample() today gives another order, since the set of working
# environments has changed since the list was written (its shuffle is per repository over the instances with one).
SUBSET = {"sympy__sympy": 25}
SAMPLE_LIST = os.path.join(OUT, "sample_list.txt")
# (2026-11-30, user) install errors left as they are (no separate environment): counted as skipped for every tool, with
# the cause found when the decided install fix was tested on copies of the environments (ENV_NOTES.md). The stored rows
# keep their status "error"; the report counts them as skipped and says why.
_PYLINT30 = ("not runnable on Python 3.12 here (ENV_NOTES.md): the isolated build fails (setuptools~=62.6 uses "
             "pkgutil.ImpImporter, removed in 3.12); without build isolation the tree installs, but pylint does not "
             "import with the environment's astroid 3.0.1 (no nodes.TryExcept), and no astroid fits the whole group")
NOT_RUNNABLE = {**{f"pylint-dev__pylint-{n}": _PYLINT30 for n in (8683, 8757, 8799, 8819)},
                "pytest-dev__pytest-8250": "not runnable on Python 3.12 here (ENV_NOTES.md): no setuptools both accepts "
                                           "the commit's setup.cfg (setup_requires >=>=42.0) and builds on 3.12; the "
                                           "other pytest 6.3 instances install but collect nothing on 3.12"}


def counted(r: dict) -> dict:
    """The row as the report counts it: a NOT_RUNNABLE install error is a skip, with its cause."""
    if r.get("id") in NOT_RUNNABLE and r.get("status") == "error":
        return {**r, "status": "skip", "why": NOT_RUNNABLE[r["id"]], "stored_status": "error"}
    return r


def fixed_order(repo: str) -> list[str]:
    return [l.split()[0] for l in open(SAMPLE_LIST) if l.strip() and l.split()[0].rsplit("-", 1)[0] == repo]


def subset(insts: list, repos=None) -> list:
    """insts without the SUBSET repositories' instances, then each SUBSET repository's first N in the stored order."""
    meta = None
    out = [x for x in insts if x["instance_id"].rsplit("-", 1)[0] not in SUBSET]
    for repo, k in SUBSET.items():
        if repos and repo not in repos:
            continue
        meta = meta or P.load_instances()
        out += [meta[i] for i in fixed_order(repo)[:k]]
    return out


def _od_b1b(brk, t):
    """(2026-12-01) Bugs / tests missed with order-dependent failing tests left out (orderdep.py)."""
    try:
        import orderdep as OD
    except ImportError:
        return "-"
    w = [OD.missed_wo("b1b", r["repo"], r["id"], r["R"]["tools"][t].get("missed")) for r in brk]
    return f"{sum(bool(x) for x in w)} / {sum(len(x) for x in w)}"


_TMP = {}


def _tmp_b1b(i):
    """(2026-12-01) The worker's own TMPDIR (pairclean), emptied after each instance."""
    if i not in _TMP:
        import pairclean
        _TMP[i] = pairclean.lane_tmpdir(f"b1b-w{i}")
    return _TMP[i]


def run_limit() -> int:
    return int(os.environ.get("PROVISO_TEST_TIMEOUT", str(DEFAULT_LIMIT)))


def worker(i: int, n: int, want: int, repos):
    os.makedirs(OUT, exist_ok=True)
    done = rows()
    envs = envs_ok()
    insts = [x for x in subset(sample(want, repos), repos)
             if SUITE_LIMIT.get(x["instance_id"].rsplit("-", 1)[0], DEFAULT_LIMIT) == run_limit()]
    # (2026-12-03, user) B1B_IDS: only these instances (a rerun of chosen ones, e.g. the 7 pytest instances whose R lost
    # pytest's version file); B1B_TIMING_NOTE: why their timings are not comparable (marked on the row)
    only = set(filter(None, os.environ.get("B1B_IDS", "").split(",")))
    if only:
        insts = [x for x in insts if x["instance_id"] in only]
    groups: dict = {}
    for x in insts:
        groups.setdefault((x["instance_id"].rsplit("-", 1)[0], x["version"]), []).append(x)
    _tmp_b1b(i)   # the worker's TMPDIR, set before any test run
    for g, key in enumerate(sorted(groups)):
        if g % n != i:
            continue
        repo, version = key
        for x in groups[key]:
            # (2026-12-16) skip_alarm keeps its stop file in PL.WORK, which configure() sets to this repository's work
            # folder only at the first instance; before it PL.WORK was None (B1b sympy v2.5.1 crashed at start-up)
            PL.WORK = os.path.join(PL.BASE_WORK, f"b1b-{repo}")
            os.makedirs(PL.WORK, exist_ok=True)
            # (B1B_IDS: a rerun of chosen instances is not a project's first pairs; the alarm does not apply)
            if not only and b1.skip_alarm(repo, sorted(glob.glob(os.path.join(OUT, "rows.w*.jsonl"))), "B1b",
                                          key=lambda r, repo=repo: r.get("repo") == repo):
                break
            if x["instance_id"] in done:
                continue
            # pause between instances while the pause file exists (another job has priority); an instance is never
            # stopped midway, so its timeouts stay valid
            pause = os.environ.get("B1B_PAUSE_FILE", os.path.join(P.WORK, "b1b.pause"))
            while os.path.exists(pause):
                time.sleep(30)
            import pairclean as PC   # (2026-12-01) per-pair cleanup and the disk pause, as B1
            PC.wait_disk()
            t = time.time()
            try:
                configure(repo, envs[key])
                r = run_instance(x, i)
            except Exception as e:  # noqa: BLE001
                r = {"status": "recorder stalled", "why": str(e)[:500]} if type(e).__name__ == "RecorderStalled" \
                    else {"status": "error", "error": repr(e)[:500]}
            if r.get("status") == "stop":   # (user, 2026-12-08) sympy's noslow tool check failed: no row; the project stops
                open(os.path.join(PL.WORK, f"b1b-stop-{repo}"), "w").write(r["why"] + "\n")
                noslow.say(r["why"] + "; B1b sympy stops (b1b-stop file), waiting for the user")
                return
            r = {"id": x["instance_id"], "repo": repo, "version": version, **r, "secs": round(time.time() - t, 1),
                 "suite_limit_s": run_limit(), "format": PL.ROW_FORMAT, "env": b1.fingerprint(), "env_deps": deps_fingerprint(PL.PY, repo),
                 "proviso": b1.proviso_version()}
            r["inclusion"] = inclusion(r)
            if os.environ.get("B1B_TIMING_NOTE"):
                r["timing_unusable"] = os.environ["B1B_TIMING_NOTE"]
            try:
                import glob as _g
                r["cleanup"] = PC.clean(_tmp_b1b(i), _g.glob(os.path.join(PL.WORK, "trees", f"*-w{i}")) if PL.WORK else [])
            except Exception as e:  # noqa: BLE001
                r["cleanup"] = {"error": repr(e)[:200]}
            with open(os.path.join(OUT, f"rows.w{i}.jsonl"), "a") as fh:
                fh.write(json.dumps(r) + "\n")
            pv = r.get("R", {}).get("tools", {}).get("proviso", {})
            print(time.strftime("%H:%M:%S"), x["instance_id"], r["status"], r.get("why") or r.get("error") or
                  f"failing {len(r.get('R', {}).get('failing', []))} (F2P {len(r.get('R', {}).get('f2p_failing', []))})"
                  f" proviso {pv.get('selected')}/{r.get('universe')} missed {len(pv.get('missed', []))}"
                  f" ({r['secs']} s)", flush=True)


def report():
    """B1b's tables with b1.py's report layout (one 'project' per repository, scenario R)."""
    rs = [counted(r) for r in rows().values()]
    by: dict = {}
    for r in rs:
        by.setdefault(r["repo"], []).append(r)
    nr = [r for r in rs if r.get("stored_status")]
    lines = ["# B1b: reversed SWE-bench fixes", "", b1.SCORING_LINE, "",
             f"**Not runnable here, counted as skipped for every tool** (user decision, 2026-11-30): {len(nr)} instances "
             "whose stored rows are install errors; no separate environment is made for them (results/b1b/ENV_NOTES.md). "
             + "; ".join(f"{k} ({', '.join(i.rsplit('-', 1)[1] for i in sorted(NOT_RUNNABLE) if NOT_RUNNABLE[i] == why)}): "
                         f"{why.split(': ', 1)[1]}"
                         for k, why in sorted({(r['repo'] + ' ' + r['version'], NOT_RUNNABLE[r['id']]) for r in nr}))
             + ".", "",
             "Counted instances: those the inclusion rule keeps (at most 10% of tests failing at base, universe at least "
             "5 s; the same for every tool; excluded rows stay in the data, marked `inclusion`). A tool whose own run "
             "did not run (its pytest run interrupted at collection: `did_not_run` on its result) is left out of that "
             "tool's numbers, never counted as a miss; its column says over how many instances it ran.", "",
             "Universe (until every instance is redone): every repository's rows use \"map\" (tests in ValueRTS's map "
             "minus tests failing, or in files failing to collect, at the fixed version); rows per definition: "
             + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(
                 r.get("universe_def", "map") for r in rs if r.get("status") == "ok").items()))
             + ". The ValueRTS-only redo re-scores them on P's plain-run universe (results/UNIVERSE_AUDIT.md).", ""]
    # (2026-11-30) the suite limit per repository, and the fixed-order subsets
    lims: dict = {}
    for r in rs:
        lims.setdefault(r["repo"], collections.Counter())[r.get("suite_limit_s", DEFAULT_LIMIT)] += 1
    lines += ["**Suite limit** (seconds per suite run; rows written before the field existed ran at 1800 s): "
              + "; ".join(f"{repo} {SUITE_LIMIT.get(repo, DEFAULT_LIMIT)} s"
                          + (" (rows: " + ", ".join(f"{k} s x {v}" for k, v in sorted(lims[repo].items())) + ")"
                             if set(lims.get(repo, {})) - {SUITE_LIMIT.get(repo, DEFAULT_LIMIT)} else "")
                          for repo in sorted(set(by) | set(SUITE_LIMIT) | set(SUBSET))) + ".", ""]
    for repo, k in SUBSET.items():
        n_all = len(fixed_order(repo))
        lines += [f"**{repo}: a fixed-order subset**, the first {k} of its {n_all} sampled instances in the sample's own "
                  "seeded order (results/b1b/sample_list.txt), not picked by version or result; the other "
                  f"{n_all - k} stay queued and are not run. {sum(r['repo'] == repo for r in rs)} of the {k} have a row "
                  "so far. Its earlier rows that timed out at the 1800 s limit are superseded by the limit "
                  "(superseded.jsonl), not counted as errors.", ""]
    lines += [noslow.header_line(os.path.dirname(OUT)), ""]   # (user, 2026-12-08) sympy without its slow-marked tests
    # (user, 2026-12-17) instances the disk freeze of 2026-12-16 ran through: selections counted, timings in no time figure
    # (a later row of such an instance, its rerun after B1b, is not one: matched by the freeze row's secs)
    try:
        frz = {k: v.get("row_secs") for k, v in json.load(open(os.path.join(os.path.dirname(OUT), "disk_freeze_20261216.json")))
               ["b1b_sympy_v251_in_flight"].items()}
    except (OSError, ValueError, KeyError, AttributeError):
        frz = {}
    frz_ids = {r["id"] for r in rs if r["id"] in frz
               and (frz[r["id"]] is None or abs((r.get("secs") or 0) - frz[r["id"]]) < 0.05)}
    frz_here = sorted(frz_ids)
    if frz_here:
        lines += [f"**Disk freeze 2026-12-16** (results/disk_freeze_20261216.json): {', '.join(frz_here)} ran through the "
                  "freeze; a tool of each hit its time limit inside it (that tool's entry is an error, left out of its "
                  "numbers), so each is run again after B1b ends, both rows kept. Their other tools' selections are "
                  "counted as stored; their timings are in no time figure (Median % time).", ""]

    def tool_table(xs_all, label):
        out = [f"{label}", "",
               "| Tool | Bugs (ran / instances) | Bugs with a missed failure | Failing tests missed | Same, order-dependent "
               "tests excluded (bugs / tests) | Original rule (bugs / tests) | Original, order-dependent excluded | "
               "Median % tests | Median % time |",
               "|---|---|---|---|---|---|---|---|---|"]
        for t in sorted({t for r in xs_all for t in r["R"]["tools"]}):
            xs = [r for r in xs_all if "error" not in r["R"]["tools"].get(t, {"error": 1})
                  and not r["R"]["tools"][t].get("did_not_run")]
            brk = [r for r in xs if r["R"]["failing"]]
            g = lambda r: r["R"]["tools"][t]
            lab = f"{t} (provisional)" if t in ("namerts", "ekstap") else t   # (2026-12-06) not verifiable: no published B1b results
            vp, vt, vpend = b1._vis_main(brk, "R", t)
            out.append(f"| {lab} | {len(xs)} / {len(xs_all)} | {vp}/{len(brk)}{f' ({vpend} not yet re-scored)' if vpend else ''} | "
                       f"{vt}/{sum(len(r['R']['failing']) for r in brk)} | "
                       f"{b1._vis_cells(brk, 'R', t, None, 'b1b')[1]} | "
                       f"{sum(bool(g(r)['missed']) for r in brk)} / {sum(len(g(r)['missed']) for r in brk)} | "
                       f"{_od_b1b(brk, t)} | "
                       f"{b1._med(100 * g(r)['selected'] / max(1, r['universe']) for r in xs)} | "
                       f"{b1._med(100 * g(r)['time_share'] for r in xs if r['id'] not in frz_ids)} |")
        return out + ["", "*(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits "
                      "(results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.", ""]

    for repo, rr in sorted(by.items()):
        ok = [r for r in rr if r.get("status") == "ok" and "tools" in r.get("R", {})]
        inc = [r for r in ok if (r.get("inclusion") or inclusion(r))["included"]]
        # (user, 2026-12-17, audit A2) a row that ran (status ok) but has no tool results is excluded, with its reason
        nt = [r for r in rr if r.get("status") == "ok" and "tools" not in r.get("R", {})]
        nt_why = lambda r: ("the fixed version's suite run hit the time limit" if (r.get("R") or {}).get("timeout")
                            else "no tool results")
        f2p_ok = sum(bool(r["R"]["f2p_failing"]) for r in inc)
        lines += [f"## {repo}: {len(inc)} bugs counted ({len(ok) - len(inc)} excluded by the inclusion rule, "
                  + (f"{len(nt)} excluded with no tool results, " if nt else "")
                  + f"{sum(r.get('status') == 'skip' for r in rr)} skipped, {sum(r.get('status') == 'error' for r in rr)} "
                  f"errors); FAIL_TO_PASS reproduced in {f2p_ok}", "", b1._stall_line(f"b1b {repo}", rr), ""]
        if nt:
            lines += ["Excluded with no tool results: " + "; ".join(f"`{r['id']}` ({nt_why(r)}; suite limit "
                                                                   f"{r.get('suite_limit_s', DEFAULT_LIMIT)} s)" for r in nt)
                      + ". Its row stays in the data; no tool was scored on it.", ""]
        if repo in SUBSET or repo in SUITE_LIMIT:
            lines += [f"Suite limit {SUITE_LIMIT.get(repo, DEFAULT_LIMIT)} s"
                      + (f"; a fixed-order subset of {SUBSET[repo]} of {len(fixed_order(repo))} sampled instances"
                         if repo in SUBSET else "") + " (above).", ""]
        lines += tool_table(inc, f"Main table: the {len(inc)} included instances.")
        # (2026-11-29) a project's "0 missed" never stands without the misses in the instances the rule excludes
        frz = glob.glob(os.path.join(PL.BASE_WORK, f"b1b-{repo}", "ekfix", "superseded", "*.json"))
        # (2026-11-30) one instance can have several kept records (frozen run, then a rerun that reused its cache)
        ids_frz = sorted({os.path.basename(f).split(".")[0] for f in frz if ".frozen-" in f})
        ids_cache = sorted({os.path.basename(f).split(".")[0] for f in frz if ".cache-" in f})
        if ids_frz:
            lines += [f"EkstaP rerun: {len(ids_frz)} instances were rerun after being frozen during run (old records kept "
                      "in ekfix/superseded/). The freezes were caused by a guard that counted page cache, not by memory "
                      "pressure." + (f" {len(ids_cache)} of them were rerun once more, with the frozen run's EkstaP cache "
                                     "moved aside: the first rerun had reused it and ran no tests." if ids_cache else ""), ""]
        exc = [r for r in ok if r not in inc]
        miss = {}
        for r in exc:
            for t in ("proviso", "proviso-v2.3.2"):
                g = r["R"]["tools"].get(t) or {}
                gm = g.get("missed_visible", g.get("missed")) if g else None   # (2026-12-09) the visible rule
                if g and "error" not in g and not g.get("did_not_run") and gm:
                    miss.setdefault(r["id"], {}).setdefault(tuple(gm), []).append(t)
        lines += ["ValueRTS misses in the instances the inclusion rule excludes "
                  f"({len(exc)} excluded): "
                  + ("; ".join(f"`{i}` (" + "; ".join(f"{', '.join(ts)}: " + ", ".join(f"`{m}`" for m in ms[:3])
                                                     + (f" and {len(ms) - 3} more" if len(ms) > 3 else "")
                                                     for ms, ts in v.items()) + ")"
                               for i, v in sorted(miss.items())) + " (results/b1b/MISS_DIAGNOSIS.md)"
                     if miss else "none") + ".", ""]
        lines += tool_table(ok, f"Beside it: every instance that ran ({len(ok)}, included or not; the inclusion rule "
                                "not applied).")
    # the inclusion rule per environment: what each criterion excludes, alone and together; share failing at base
    lines += ["## Inclusion rule per environment", "",
              f"Over the instances that ran (status ok). Criteria: A = over {100 * MAX_BASE_FAILING:.0f}% of tests fail at "
              f"base; B = universe under {MIN_UNIVERSE_S:g} s. \"A only\" / \"B only\": excluded by that criterion alone "
              "(the other one passes); \"A and B\": both fail; \"A (any)\" / \"B (any)\": excluded by that criterion "
              "whatever the other. Share failing at base = tests failing at base / tests at base, per instance.", "",
              "| Repo | Version | Ran | Included | A only | B only | A and B | A (any) | B (any) | Excluded | "
              "Share failing at base: min / median / max | Skipped or error |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    env_rows: dict = {}
    for r in rs:
        env_rows.setdefault((r["repo"], r["version"]), []).append(r)

    def crit(r):
        sh = (r.get("base_failing") or 0) / max(1, r.get("base_tests") or 1)
        return sh, sh > MAX_BASE_FAILING, (r.get("universe_s") or 0) < MIN_UNIVERSE_S

    tot = [0] * 8
    for (repo, ver), rr in sorted(env_rows.items()):
        ok = [r for r in rr if r.get("status") == "ok"]
        cs = [crit(r) for r in ok]
        n = [len(ok), sum(not a and not b for _, a, b in cs), sum(a and not b for _, a, b in cs),
             sum(b and not a for _, a, b in cs), sum(a and b for _, a, b in cs), sum(a for _, a, _ in cs),
             sum(b for _, _, b in cs), sum(a or b for _, a, b in cs)]
        tot = [x + y for x, y in zip(tot, n)]
        shares = sorted(100 * s for s, _, _ in cs)
        dist = (f"{shares[0]:.1f}% / {b1._med(shares)}% / {shares[-1]:.1f}%" if shares else "-")
        lines.append(f"| {repo} | {ver} | " + " | ".join(str(x) for x in n) + f" | {dist} | {len(rr) - len(ok)} |")
    lines.append("| **all** | | " + " | ".join(f"**{x}**" for x in tot) + " | | "
                 f"**{sum(r.get('status') != 'ok' for r in rs)}** |")
    lines.append("")
    lines += env_check(rs)
    lines += b1.adjustments_section()   # (2026-12-05, user) the same table as the B1 report's
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "report.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


def main():
    a = sys.argv[1:]
    if a and a[0] == "report":
        return report()
    repos = set(a[a.index("--repos") + 1].split(",")) if "--repos" in a else None
    if "--list" in a:
        k = a.index("--list")
        n = int(a[k + 1]) if len(a) > k + 1 and a[k + 1].isdigit() else 500
        for x in subset(sample(n, repos), repos):
            print(x["instance_id"], x["version"], f"limit {SUITE_LIMIT.get(x['instance_id'].rsplit('-', 1)[0], DEFAULT_LIMIT)} s")
        return
    if "--worker" in a:
        k = a.index("--worker")
        return worker(int(a[k + 1]), int(a[k + 2]), int(a[k + 3]), repos)
    w, n, it = 1, 500, iter(a)
    for x in it:
        if x == "--workers":
            w = int(next(it))
        elif x == "--repos":
            next(it)
        elif x.isdigit():
            n = int(x)
    if w <= 1:
        return worker(0, 1, n, repos)
    extra = ["--repos", ",".join(sorted(repos))] if repos else []
    procs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), "--worker", str(i), str(w), str(n), *extra],
                              stdout=open(os.path.join(P.WORK, f"b1b.w{i}.log"), "a"), stderr=subprocess.STDOUT)
             for i in range(w)]
    for p_ in procs:
        p_.wait()


if __name__ == "__main__":
    main()
