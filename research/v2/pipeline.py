"""Proviso v2 evaluation: the same protocol on every repository (fresh samples; v2 frozen before this runs).

Repositories: sqlglot, sympy, sqlalchemy (development/pilot repositories, fresh random samples) and pygments
(held out: chosen and pinned before any run, never used while developing Proviso; no fixes after its results).

Per repository (results in research/v2/results/<repo>/, scratch in $PROVISO_WORK/<repo>):
  prepare   clone at the pinned commit
  baseline  plain run of the targets: outcomes and per-test times (no tracing)
  covmap    Proviso v2 coverage map (python -m dc_engine.record: one process per test file, fixture records)
  testmon   pytest-testmon database
  nrinit    NameRTS initialised (its own instrumented run must record data, else the stage fails)
  bugs      planted single-line bugs (function / class / module), sampled per kind with a fresh seed
  truth     each bug: the targets on the bugged tree (ground truth)
  select    every selector per bug + Proviso's warm selection time
  mine      recent commits touching the package: source changes applied to the parent; which break tests
  realeval  every selector on the breaking commits (+ a sample of non-breaking), each with its own maps
  report    tables (report.md)
Usage: python pipeline.py REPO all | REPO STAGE [STAGE ...] | report-all
Env: PROVISO_WORK, PROVISO_WORKERS, PROVISO_NR_WORKERS, V2_SMOKE=1 (a few bugs/commits, to test the set-up)."""
from __future__ import annotations

import glob
import sqlite3
import json
import os
import random
import re
import shutil
import statistics as st
st_mean = st.mean
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, HERE)   # rts.py (selectors), mutants.py (planted bugs), namerts_driver.py live here
from dc_engine import impact as I  # noqa: E402
from dc_engine import importstate as IS  # noqa: E402
from dc_engine import record as REC  # noqa: E402

# a results row counts as current only for the maps' format AND the Proviso version that computed it: a selection-only
# change (v2 -> v2.2) keeps the maps (IS.FORMAT) but must recompute every row
ROW_FORMAT = f"{IS.FORMAT}/{I.VERSION}"
import mutants as M  # noqa: E402
import rts as SEL  # noqa: E402

SMOKE = os.environ.get("V2_SMOKE") == "1"
SEED = 2029  # fresh: the earlier studies used 0-2028

REPOS = {
    "sqlglot": dict(url="https://github.com/tobymao/sqlglot.git", commit="7f1cf60c884868a295f76dfd42745b931dd9cfbb",
                    pkg="sqlglot", targets=["tests"], mutate=None, test_dirs="tests", pythonpath=[],
                    pytest_args=[], before_test="", nr_repo="sqlglot", pip=[]),
    # a real upstream commit (the base of one of the earlier sympy fix tasks); the hash used before named a local
    # snapshot that never existed on GitHub
    "sympy": dict(url="https://github.com/sympy/sympy.git", commit="01c75e920fe969c9cbc4e2723ae7ceef89394a7f",
                  pkg="sympy", targets=["sympy/functions"], mutate=["functions", "core"], test_dirs="tests",
                  pythonpath=[], pytest_args=["-o", "addopts=", "-p", "noslow"],
                  before_test="sympy.core.cache:clear_cache", nr_repo="sympy", pip=["mpmath"]),
    "sqlalchemy": dict(url="https://github.com/sqlalchemy/sqlalchemy.git",
                       commit="10f4d1e2d706a7722ca78e79ce05b00333a7aa5b", pkg="lib/sqlalchemy",
                       targets=["test/base", "test/sql"], mutate=["sql", "engine"], test_dirs="test",
                       pythonpath=["lib"], pytest_args=[], before_test="", nr_repo="sqlalchemy",
                       pip=["greenlet", "typing-extensions"]),
    # held out: pinned before any run (2026-10-25); nothing about it was inspected while building v2
    "pygments": dict(url="https://github.com/pygments/pygments.git", commit="156d85fdd18d34427fe893527e71da91dcfb0eb5",
                     pkg="pygments", targets=["tests"], mutate=None, test_dirs="tests", pythonpath=[],
                     pytest_args=[], before_test="", nr_repo="pygments", pip=[],
                     # pytest-testmon 2.2.0 crashes (INTERNALERROR, IndexError in source_tree.get_file) on a collected
                     # test file without an extension (33 example files, 33 of 5,339 tests): those files are left out
                     # of testmon's runs and their tests count as always selected by testmon and file_coverage
                     testmon_ignore_noext=True),
    # held out (an application, not a library): pinned 2026-10-26 before any run; only its packaging file was read
    "datasette": dict(url="https://github.com/simonw/datasette.git", commit="a8e13cc489b41f2f9a5aa691f5eb1bedf99a0e0b",
                      pkg="datasette", targets=["tests"], mutate=None, test_dirs="tests", pythonpath=[],
                      pytest_args=[], before_test="", nr_repo="datasette", pip=[],
                      # its tests hang under an address-space cap (async server, threads reserve address space):
                      # no cap for this repository; the per-run timeout still guards against runaway bugs
                      mem_limit_gb=0,
                      # testmon's per-test records attribute project code to only ~250 of 2,939 tests here (the most
                      # recorded file is linked to 248 tests); testmon itself compensates by re-running most tests,
                      # but file_coverage, which reads those records directly, is not meaningful
                      file_coverage_na="testmon's per-test coverage records link project code to only about 250 of "
                                       "2,939 tests on datasette, so file-level selection from them is not meaningful"),
}
PER_KIND = {"function": 2, "class": 2, "module": 2} if SMOKE else {"function": 40, "class": 30, "module": 25}
SCAN_COMMITS = 6 if SMOKE else 250
REAL_BREAKING_MAX = 2 if SMOKE else 40
REAL_NONBREAKING = 2 if SMOKE else 20
SELECTORS = ["retest_all", "name_match", "static_imports", "file_coverage", "testmon", "func_only", "func_file", "proviso"]
PYTEST = ["-p", "no:randomly", "--maxfail=1000000", "--tb=no", "-q", "--continue-on-collection-errors"]
PY = sys.executable
BASE_WORK = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
WORKERS = int(os.environ.get("PROVISO_WORKERS", max(1, (os.cpu_count() or 2) - 1)))


def _mem_gb():
    try:
        return int(next(l for l in open("/proc/meminfo") if l.startswith("MemTotal")).split()[1]) / 2 ** 20
    except (OSError, StopIteration, ValueError):
        return 8.0


NR_WORKERS = int(os.environ.get("PROVISO_NR_WORKERS", max(1, min(WORKERS, int(_mem_gb() // 5)))))
REPO = CFG = WORK = RES = None


def use(repo):
    global REPO, CFG, WORK, RES
    REPO, CFG = repo, REPOS[repo]
    WORK = os.path.join(BASE_WORK, repo)
    RES = os.path.join(HERE, "results" + ("_smoke" if SMOKE else ""), repo)
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(RES, exist_ok=True)


def log(*a):
    print(time.strftime("%H:%M:%S"), REPO, *a, flush=True)


def git(cwd, *a, check=False):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(a)}: {r.stderr[-400:]}")
    return r.stdout


def env(tree, extra=(), **kw):
    paths = [os.path.join(tree, p) for p in CFG["pythonpath"]] + [tree, os.path.join(ROOT, "src"), *extra]
    paths += [x for x in os.environ.get("PROVISO_EXTRA_PATH", "").split(os.pathsep) if x]
    e = {"PATH": os.path.dirname(PY) + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin"),
         "HOME": os.environ.get("HOME", "/tmp"), "PYTHONDONTWRITEBYTECODE": "1", "PROVISO_PY": PY,
         "PYTHONPATH": os.pathsep.join(paths)}
    for k in ("PROVISO_OFF", "PROVISO_MODE"):   # ablation switches reach the recorder (covplugin)
        if os.environ.get(k):
            e[k] = os.environ[k]
    if os.environ.get("TMPDIR"):   # where test runs put temporary files (e.g. tmpfs, when fsync is slow), if set
        e["TMPDIR"] = os.environ["TMPDIR"]
    e.update(kw)
    return e


def jload(p, default=None):
    try:
        return json.load(open(p))
    except (OSError, ValueError):
        return default


def jdump(x, p):
    tmp = p + ".tmp"
    json.dump(x, open(tmp, "w"), indent=1)
    os.replace(tmp, p)


# ---------------------------------------------------------------------------------------------------- trees and runs

def within(sel, universe):
    """(2026-11-30) A ValueRTS-family selection (ValueRTS, its variants, its traditional mode) cut to the evaluation
    universe with whole-file entries kept: an entry without "::" is a test file the tool runs whole (e.g. one whose
    collection reads a changed file: new cases have no id yet) and stands for every universe test of that file. The
    plain `set(sel) & universe` dropped such entries (results/b1/MISS_DIAGNOSIS_B1.md, pylint b0c50ba7bc)."""
    u = universe if isinstance(universe, (set, frozenset)) else set(universe)
    out = set(sel) & u
    whole = {s for s in sel if "::" not in s}
    if whole:
        out |= {n for n in u if n.split("::", 1)[0] in whole}
    return out


def src_repo():
    d = os.path.join(WORK, "src")
    if not os.path.isdir(os.path.join(d, ".git")):
        subprocess.run(["git", "clone", "-q", CFG["url"], d], check=True)
    return d


def unconvertible_files(tree, commit):
    """Files of `commit` with a working-tree-encoding attribute that git cannot apply: git keeps the stored bytes as
    UTF-8 and converts them on checkout, so a file whose stored bytes are not valid UTF-8 is written unchanged
    (`failed to encode ... from UTF-8 to ...`) and `git status`, which converts the file back to compare it, can then
    show it as modified."""
    if "working-tree-encoding" not in git(tree, "show", f"{commit}:.gitattributes"):
        return []
    paths = git(tree, "ls-tree", "-r", "--name-only", "-z", commit).split("\0")
    r = subprocess.run(["git", "-C", tree, "check-attr", f"--source={commit}", "-z", "--stdin", "working-tree-encoding"],
                       input="\0".join(p for p in paths if p) + "\0", capture_output=True, text=True)
    f = r.stdout.split("\0")
    out = []
    for path, _, val in zip(f[0::3], f[1::3], f[2::3]):
        if path and val not in ("unspecified", "unset", "set", ""):
            blob = subprocess.run(["git", "-C", tree, "cat-file", "blob", f"{commit}:{path}"], capture_output=True).stdout
            try:
                blob.decode("utf-8")
            except UnicodeDecodeError:
                out.append(path)
    return out


def plain_checkout(tree, commit):
    """(2026-11-28) Before checking out `commit` in a harness tree: no working-tree-encoding for the files git cannot
    convert (unconvertible_files), set in the tree's own .git/info/attributes (rewritten for each commit; the project's
    files unchanged). sphinx gives two test data files `working-tree-encoding=latin-1` whose stored bytes already are
    latin-1; git writes them unchanged and, depending on its cached file state, `git status` then shows them as
    modified, a data change in every pair. Off for those two, they are written as before (byte for byte as stored) and
    compared as stored; every other file, e.g. sphinx's windows-1251 test file (valid UTF-8 when stored), is still
    converted as the project asks."""
    p = os.path.join(tree, ".git", "info", "attributes")
    try:   # the project's own attributes only (check-attr also reads this file: lines from a previous commit hide them)
        cur = open(p).read()
        os.remove(p)
    except OSError:
        cur = None
    bad = unconvertible_files(tree, commit)
    def pattern(path):   # the one path, anchored at the top (leading /), glob characters escaped, quoted if it has spaces
        s = "/" + re.sub(r"([\\*?\[])", r"\\\1", path)
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"' if re.search(r'[\s"]', s) else s
    want = "".join(f"{pattern(b)} -working-tree-encoding\n" for b in bad)
    if want or cur:
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w") as fh:
            fh.write(want)
    return bad


def make_tree(name, commit):
    d = os.path.join(WORK, "trees", name)
    if not os.path.isdir(os.path.join(d, ".git")):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src_repo(), d], check=True)
    plain_checkout(d, commit)
    git(d, "checkout", "-q", "-f", commit, check=True)
    git(d, "clean", "-fdqx", "-e", ".dc-engine", "-e", ".tdad")
    return d


def reset(tree):
    git(tree, "checkout", "-q", "--", ".")
    git(tree, "clean", "-fdq", "-e", ".dc-engine", "-e", ".tdad")


PLUG = os.path.join(HERE, "plug")


def mem_limit_gb():
    """Address-space cap per test run, GB (0 = none): PROVISO_MEM_LIMIT_GB if set, else the repository's
    mem_limit_gb, else 10."""
    v = os.environ.get("PROVISO_MEM_LIMIT_GB")
    return float(v) if v not in (None, "") else float(CFG.get("mem_limit_gb", 10))


def _limit_memory():
    # a planted bug can make a test allocate without bound (one pygments bug reached 23 GB): cap the address space
    # of each test run, so such a run fails (and its tests count as failing) instead of exhausting the machine
    import resource
    lim = int(mem_limit_gb() * 2 ** 30)
    resource.setrlimit(resource.RLIMIT_AS, (lim, lim))


def run_tests(tree, out, targets=None, timeout=int(os.environ.get("PROVISO_TEST_TIMEOUT", "900"))):
    e = env(tree, [PLUG])
    e["OUTCOMES_OUT"] = out
    # (user, 2026-12-17) audit Part 2: pytest's own set-up, call and teardown durations per test, beside the outcomes
    # (plug/phases.py observes only), when the runner asks for them; without PROVISO_PHASES=1 the run is unchanged
    phases = ["-p", "phases"] if os.environ.get("PROVISO_PHASES") == "1" else []
    if phases:
        e["PHASES_OUT"] = out + ".phases"
    LAST_NO_OUTCOMES[0] = None
    LAST_RETRY[0] = None
    attempts = []
    # (2026-12-03, user) a run that ends with no outcomes is retried once; both attempts are logged with their last 50
    # lines (<out>.no-outcomes.txt and <work>/no_outcomes.jsonl). A hang raises TimeoutExpired: the caller leaves that
    # change out (its ground truth is unknown), as before (no retry).
    for k in (1, 2):
        if os.path.exists(out):
            os.remove(out)
        t0 = time.time()
        r = subprocess.run([PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "outcomes", *phases, *PYTEST, *CFG["pytest_args"],
                            *(targets or CFG["targets"])], cwd=tree, env=e, capture_output=True, timeout=timeout,
                           preexec_fn=_limit_memory if mem_limit_gb() > 0 else None)
        LAST_PYTEST[0] = {"what": "run_tests", "rc": r.returncode, "stdout": r.stdout, "stderr": r.stderr}
        got = jload(out, {})
        if got:
            break
        text = (r.stdout or b"").decode(errors="replace") + (r.stderr or b"").decode(errors="replace")
        attempts.append({"attempt": k, "rc": r.returncode, "secs": round(time.time() - t0, 1),
                         "tail": text.splitlines()[-50:]})
    if attempts:
        try:
            with open(out + ".no-outcomes.txt", "w") as fh:
                for a in attempts:
                    fh.write(f"attempt {a['attempt']}: exit {a['rc']} after {a['secs']} s\n" + "\n".join(a["tail"]) + "\n")
                fh.write(f"retry gave {len(got)} outcomes\n" if got else "retry gave no outcomes either\n")
            with open(os.path.join(BASE_WORK, "no_outcomes.jsonl"), "a") as fh:
                fh.write(json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "out": out,
                                     "retry_outcomes": len(got), "attempts": attempts}) + "\n")
        except OSError:
            pass
        if got:
            LAST_RETRY[0] = {"first": attempts[0], "retry_outcomes": len(got)}
        else:
            LAST_NO_OUTCOMES[0] = {"rc": attempts[-1]["rc"], "tail": attempts[-1]["tail"], "attempts": attempts}
    return got


LAST_PYTEST = [None]   # (user, 2026-12-21) the last pytest run of run_tests / testmon: {"what", "rc", "stdout", "stderr"}
LAST_NO_OUTCOMES = [None]   # the last run_tests that gave no outcomes: {"rc", "tail"} (its last 50 lines), "attempts"
LAST_RETRY = [None]   # (2026-12-03) the last run_tests whose first attempt gave no outcomes and whose retry did


def failing(outcomes):
    return {n for n, (ok, _) in outcomes.items() if not ok}


def ok_filter(base_fail):
    bad = {k for k in base_fail if "::" not in k}
    return lambda n: n not in base_fail and n.split("::", 1)[0] not in bad


# ---------------------------------------------------------------------------------------------------- base assets

def prepare():
    tree = make_tree("base", CFG["commit"])
    log("base tree", git(tree, "log", "-1", "--format=%h %cd").strip())


def baseline(tree=None, out=None):
    out = out or os.path.join(RES, "base_outcomes.json")
    if not jload(out):
        tree = tree or make_tree("base", CFG["commit"])
        t = time.time()
        r = run_tests(tree, out + ".run")
        if not r:   # e.g. a missing test dependency makes the conftest fail: stop instead of saving an empty baseline
            raise RuntimeError(f"baseline found no tests in {tree} (missing test dependency?); nothing saved")
        jdump(r, out)
        log("baseline", len(r), "tests,", len(failing(r)), "failing,", round(time.time() - t), "s")
    return jload(out)


LAST_STALLS = [0]


def covmap(tree=None, out=None, workers=None):
    out = out or os.path.join(WORK, "covmap.json")
    LAST_STALLS[0] = 0
    if not jload(out):
        tree = tree or make_tree("base", CFG["commit"])
        reset(tree)
        t = time.time()
        e = env(tree, [PLUG])
        # (2026-12-01) recwatch: a recording that stalls is killed by the watchdog; retried once here, and a second
        # stall raises recwatch.RecorderStalled (the lane marks the pair "recorder stalled"). LAST_STALLS[0]: how many
        # attempts of this map stalled (its timing is then not used for overhead).
        import recwatch as RW
        while True:
            reg = RW.begin(out, LAST_STALLS[0] + 1)
            try:
                REC.record(tree, CFG["pkg"], out, PY, CFG["targets"], workers or WORKERS, CFG["before_test"],
                           ["-p", "no:randomly", *CFG["pytest_args"]], e)
            finally:
                verdict = RW.end(reg)
            if not verdict:
                break
            LAST_STALLS[0] += 1
            if os.path.exists(out):
                os.remove(out)
            log(f"recording stalled ({verdict.get('stall_id')}; in flight: {verdict.get('test_files_in_flight')}), "
                f"attempt {LAST_STALLS[0]}")
            if LAST_STALLS[0] >= 2:
                raise RW.RecorderStalled(f"recorder stalled twice ({verdict.get('stall_id')}; in flight: "
                                         f"{', '.join(verdict.get('test_files_in_flight') or [])[:300]})")
            reset(tree)
        m = jload(out, {})
        n_tests = sum(1 for k in m if not k.startswith("__"))
        if not n_tests:   # never keep an empty map: a re-run would reuse it
            if os.path.exists(out):
                os.remove(out)
            raise RuntimeError(f"coverage map recorded no tests in {tree} (missing test dependency?); nothing saved")
        log("covmap v2:", n_tests, "tests,", len(m.get("__fixtures__", {})), "fixture records,",
            round(time.time() - t), "s")
    return jload(out)


def _noext_test_files(tree):
    """Test files testmon runs without, their tests counted as always selected: files without an extension under the
    test targets (see testmon_ignore_noext) and, where set, the test files in testmon_ignore_files (user, 2026-12-24:
    a test there makes testmon's recording stop; TOOL_ADJUSTMENTS.md)."""
    extra = [f for f in CFG.get("testmon_ignore_files", ()) if os.path.exists(os.path.join(tree, f))]
    if not CFG.get("testmon_ignore_noext"):
        return sorted(extra)
    out = list(extra)
    for t in CFG["targets"]:
        for d, _, fs in os.walk(os.path.join(tree, t)):
            out += [os.path.relpath(os.path.join(d, f), tree) for f in fs if "." not in f]
    return sorted(set(out))


def _testmon_args(tree):
    return [f"--ignore={f}" for f in _noext_test_files(tree)]


def _testmon_ok(db):
    """A usable testmon database: it has recorded test executions (an interrupted or failed run leaves an empty
    file, which was then reused)."""
    try:
        c = sqlite3.connect(db)
        n = c.execute("select count(*) from test_execution").fetchone()[0]
        c.close()
        return n > 0
    except (sqlite3.Error, OSError):
        return False


def oom_kills(since):
    """(2026-12-06, user) The kernel's kills for memory of processes in this process's own cgroup (its systemd unit)
    since `since` (epoch s): [{"t", "task", "pid", "memcg"}]. Read from the kernel log (journalctl -k); [] when there is
    none or the log cannot be read. A tool run in which one of these falls is recorded as "did not run (killed for
    memory)", never scored."""
    try:
        cg = open("/proc/self/cgroup").read().strip().splitlines()[-1].split("::", 1)[-1].strip()
        out = subprocess.run(["journalctl", "-k", "-o", "short-unix", "--no-pager", "--since", f"@{int(since) - 1}"],
                             capture_output=True, text=True, timeout=120).stdout
    except Exception:  # noqa: BLE001
        return []
    kills = []
    for line in out.splitlines():
        if "oom-kill:" not in line:
            continue
        m = re.search(r"task_memcg=([^,\s]+)", line)
        # the kernel names the cgroup from the host's root (WSL: /wsl-user/distro-N/...); a process sees it from the
        # distro's root, so the kernel's path ends with ours (or a sub-cgroup of ours)
        if not m or cg in ("", "/") or not (m.group(1).endswith(cg) or (cg.rstrip("/") + "/") in m.group(1)):
            continue
        task, pid = re.search(r"task=([^,]+)", line), re.search(r"\bpid=(\d+)", line)
        try:
            t = float(line.split()[0])
        except ValueError:
            t = None
        kills.append({"t": t, "task": task.group(1) if task else "?", "pid": int(pid.group(1)) if pid else None,
                      "memcg": m.group(1)})
    return kills


def testmon(tree=None, db=None):
    """The testmon database of a tree (recorded once); None if testmon records nothing there (its two selectors,
    testmon and file_coverage, are then left out for this tree and the reason is in WORK/testmon.log)."""
    db = db or os.path.join(WORK, "testmondata.base")
    if os.path.exists(db) and not _testmon_ok(db):
        log("testmon database without executions, re-recording:", db)
        os.remove(db)
    if not os.path.exists(db):
        tree = tree or make_tree("base", CFG["commit"])
        reset(tree)
        t = time.time()
        # (user, 2026-12-24; TOOL_ADJUSTMENTS.md) PROVISO_TESTMON_CWDGUARD=1: testmon's recording runs with
        # plug/cwdguard.py, which puts the process back in the tree when a test has removed or changed the working
        # directory (testmon 2.2.0 otherwise crashes at a batch close and keeps a partial database). Opt-in, so that
        # runs already under way keep their settings; the re-recordings and reruns of 24 Dec set it.
        guard = os.environ.get("PROVISO_TESTMON_CWDGUARD") == "1"
        gout = os.path.join(WORK, f"cwdguard-{os.path.basename(db)}-{time.strftime('%Y%m%dT%H%M%S')}.json")
        r = subprocess.run([PY, "-m", "pytest", "--testmon", "-p", "no:randomly", "--tb=no", "-q",
                            *(["-p", "cwdguard"] if guard else []),
                            "--continue-on-collection-errors", *_testmon_args(tree), *CFG["pytest_args"],
                            *CFG["targets"]], cwd=tree,
                           env=env(tree, [PLUG], **({"CWDGUARD_OUT": gout} if guard else {})),
                           capture_output=True, text=True, timeout=7200)
        LAST_PYTEST[0] = {"what": "testmon", "rc": r.returncode, "stdout": r.stdout, "stderr": r.stderr,
                          "cwdguard": guard, "cwdguard_out": gout if guard else None}
        shutil.rmtree(os.path.join(tree, ".pytest_cache"), ignore_errors=True)
        made = os.path.join(tree, ".testmondata")
        if r.returncode < 0:   # (2026-12-06, user) recording killed by a signal: its database is cut short, never used
            kills = oom_kills(t)
            why = (f"did not run (killed for memory): its recording pytest got signal {-r.returncode}; the kernel "
                   f"killed {len(kills)} process(es) in this unit's memory limit during it" if kills else
                   f"did not run: its recording pytest was killed by signal {-r.returncode} (no kill for memory in "
                   "the kernel log)")
            for x in (made, made + "-wal", made + "-shm"):
                if os.path.exists(x):
                    os.remove(x)
            # (2026-12-20) the whole stderr too: its last 3,000 characters held only the list of extension modules of
            # the crash report, not the thread stacks (xarray's Track F recording, signal 11)
            full = os.path.join(WORK, f"testmon.killed-{time.strftime('%Y%m%dT%H%M%S')}.stderr.txt")
            with open(full, "w") as fh:
                fh.write(r.stderr)
            with open(os.path.join(WORK, "testmon.log"), "a") as fh:
                fh.write(f"== {tree} {time.strftime('%F %T')}: testmon {why} (whole stderr: {full})\n"
                         f"{r.stdout[-3000:]}\n{r.stderr[-3000:]}\n")
            raise RuntimeError("testmon " + why)
        if not (os.path.exists(made) and _testmon_ok(made)):
            if os.path.exists(made):
                os.remove(made)
            with open(os.path.join(WORK, "testmon.log"), "a") as fh:
                fh.write(f"== {tree} {time.strftime('%F %T')}: testmon recorded no executions\n"
                         f"{r.stdout[-3000:]}\n{r.stderr[-3000:]}\n")
            log("testmon recorded nothing in", tree, "(see testmon.log); testmon and file_coverage left out")
            return None
        shutil.move(made, db)
        log("testmon db", round(time.time() - t), "s")
    return db


TESTMON_PKG_CODE = ("import sys\nfrom testmon.common import get_system_packages, drop_patch_version\n"
                    "print(drop_patch_version(get_system_packages()))\n"
                    "print(f'{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}')")


def testmon_package_check(tree, db, py=None):
    """(user, 2026-12-17) Before a testmon selection: the package list testmon will compute in this environment (its own
    get_system_packages and drop_patch_version, run as the selection runs: same interpreter, same PYTHONPATH) against
    the database's environment (the latest 'default' row, the one testmon compares with). testmon re-selects every
    test when they differ (db.fetch_or_create_environment), so a selection made then is not valid."""
    r = subprocess.run([py or PY, "-c", TESTMON_PKG_CODE], cwd=tree, env=env(tree, [PLUG]),
                       capture_output=True, text=True, timeout=600)
    lines = r.stdout.splitlines()
    if r.returncode or len(lines) < 2:
        return {"result": "not checked", "why": (r.stderr or r.stdout)[-400:]}
    now, pyv = lines[-2], lines[-1]
    try:
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        row = c.execute("select system_packages, python_version from environment where environment_name = 'default' "
                        "order by id desc").fetchone()
        c.close()
    except sqlite3.Error as e:
        return {"result": "not checked", "why": repr(e)[:400]}
    if row is None:
        return {"result": "not checked", "why": "no 'default' environment in the database"}
    a, b = set(now.split(", ")) - {""}, set((row[0] or "").split(", ")) - {""}
    out = {"result": "same" if a == b and pyv == row[1] else "differs", "packages": len(a)}
    if out["result"] == "differs":
        out.update(in_env_not_db=sorted(a - b), in_db_not_env=sorted(b - a), python=[row[1], pyv])
    return out


TESTMON_LAST = {"collect_errors": None, "status": None, "package_check": None}   # (2026-12-03, user) the last selection run's collection errors
# (node ids); (2026-12-05, user) and testmon's own status for that run (message, select, collect)


def testmon_select(tree, db):
    """pytest-testmon's own selection: the tests left after its deselection (plugin plug/collected.py writes them; no
    parsing of console output, whose verbosity a project's addopts can change). The run's collection errors (files
    testmon collected that failed to import or collect) go to TESTMON_LAST (2026-12-03: the visible scoring rule)."""
    shutil.copy(db, os.path.join(tree, ".testmondata"))
    out = os.path.join(WORK, f"collected_{os.path.basename(tree)}.json")
    err = out[:-5] + ".errors.json"
    stf = out[:-5] + ".testmon.json"
    TESTMON_LAST["collect_errors"] = None
    TESTMON_LAST["status"] = None
    # (user, 2026-12-17) the database's package list against this environment's, before selecting: a mismatch makes
    # the selection not valid (testmon would re-select everything), so none is made
    chk = TESTMON_LAST["package_check"] = testmon_package_check(tree, db)
    if chk["result"] == "differs":
        raise RuntimeError(f"testmon not valid: package list differs from its database: {json.dumps(chk)[:1500]}")
    for f in (out, err, stf):
        if os.path.exists(f):
            os.remove(f)
    r = subprocess.run([PY, "-m", "pytest", "--co", "--testmon", "-q", "-p", "no:randomly", "-p", "collected",
                        "--continue-on-collection-errors", *_testmon_args(tree), *CFG["pytest_args"],
                        *CFG["targets"]], cwd=tree,
                       env=env(tree, [PLUG], COLLECTED_OUT=out, COLLECTED_ERRORS_OUT=err, COLLECTED_TESTMON_OUT=stf),
                       capture_output=True,
                       text=True, timeout=3600)
    os.remove(os.path.join(tree, ".testmondata"))
    shutil.rmtree(os.path.join(tree, ".pytest_cache"), ignore_errors=True)
    if "deactivated" in next((l for l in r.stdout.splitlines() if l.startswith("testmon:")), ""):
        raise RuntimeError("testmon selection deactivated")
    TESTMON_LAST["collect_errors"] = jload(err)
    TESTMON_LAST["status"] = jload(stf)
    if isinstance(TESTMON_LAST["status"], dict):   # the check's result goes into the row with testmon's status
        TESTMON_LAST["status"]["package_check"] = chk
    else:
        TESTMON_LAST["status"] = {"testmon_status": TESTMON_LAST["status"], "package_check": chk}
    sel = jload(out)
    if sel is None:
        raise RuntimeError("testmon selection: no collection output: " + (r.stdout + r.stderr)[-400:])
    return sel


def nr_env():
    return {"NAMERTS_HOME": os.environ.get("NAMERTS_HOME", os.path.join(BASE_WORK, "NameRTS")),
            "NAMERTS_BIN": os.path.join(HERE, "nrts-bin"), "NAMERTS_DEPS": os.environ.get("NAMERTS_DEPS", ""),
            "NAMERTS_LOGS": os.path.join(WORK, "nr-logs"), "NAMERTS_SCOPE": ",".join(CFG["targets"]),
            "NAMERTS_WORKERS": os.environ.get("NAMERTS_WORKERS", "2"), "NAMERTS_TEST_DIRS": CFG["test_dirs"]}


def namerts(action, tree, cache):
    e = {**os.environ, **nr_env(), "PROVISO_PY": PY,
         "PATH": os.path.dirname(PY) + os.pathsep + os.environ.get("PATH", ""),
         "NAMERTS_EXTRA_PATH": os.pathsep.join([os.path.join(tree, p) for p in CFG["pythonpath"]] + [PLUG] +
                                               [x for x in os.environ.get("PROVISO_EXTRA_PATH", "").split(os.pathsep) if x])}
    r = subprocess.run([PY, os.path.join(HERE, "namerts_driver.py"), action, tree, cache,
                        CFG["nr_repo"]], capture_output=True, text=True, env=e, timeout=14400)
    if action == "select":
        for line in r.stdout.splitlines():
            if line.startswith("NAMERTS_SELECTED "):
                return json.loads(line[len("NAMERTS_SELECTED "):])
        raise RuntimeError("NameRTS selection failed: " + (r.stdout + r.stderr)[-600:])
    if not os.path.isfile(os.path.join(cache, "nbdp_cache.json")):
        raise RuntimeError("NameRTS init failed: " + (r.stdout + r.stderr)[-600:])
    if not (jload(os.path.join(cache, "dependencies.json"), {}) or {}).get("dynamic_deps"):
        shutil.rmtree(cache, ignore_errors=True)
        raise RuntimeError("NameRTS's own test run recorded nothing (dynamic_deps empty): " + r.stdout[-400:])


def nr_available():
    return os.path.isdir(nr_env()["NAMERTS_HOME"])


def nrinit(tree=None, cache=None):
    if not nr_available():
        log("NameRTS not installed; skipped")
        return None
    tree = tree or make_tree("nr-base", CFG["commit"])
    cache = cache or os.path.join(WORK, "nr-cache")
    if not os.path.isfile(os.path.join(cache, "nbdp_cache.json")):
        t = time.time()
        namerts("init", tree, cache)
        log("NameRTS init", round(time.time() - t), "s")
    return cache


# ---------------------------------------------------------------------------------------------------- planted bugs

def _string_lines(path):
    import ast
    try:
        mod = ast.parse(open(path, encoding="utf-8").read())
    except (SyntaxError, UnicodeDecodeError):
        return set()
    out = set()
    for n in ast.walk(mod):
        if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.end_lineno and n.end_lineno > n.lineno:
            out |= set(range(n.lineno, n.end_lineno + 1))
    return out


def bugs():
    out = os.path.join(RES, "bugs.json")
    if jload(out):
        return jload(out)
    tree = make_tree("base", CFG["commit"])
    cands = M.candidates(tree, CFG["pkg"], CFG["mutate"])
    skip, rnd, chosen = {}, random.Random(f"{SEED}-{REPO}"), []
    for kind, n in PER_KIND.items():
        pool = []
        for rel, ln, op in cands[kind]:
            if "/testing/" in rel or I._is_test_path(rel):
                continue
            if rel not in skip:
                skip[rel] = _string_lines(os.path.join(tree, rel))
            if ln not in skip[rel]:
                pool.append((rel, ln, op))
        rnd.shuffle(pool)
        chosen += [{"id": f"{kind}:{rel}:{ln}", "kind": kind, "file": rel, "line": ln, "op": op} for rel, ln, op in pool[:n]]
    jdump(chosen, out)
    log("bugs", {k: sum(b["kind"] == k for b in chosen) for k in PER_KIND})
    return chosen


def parallel(stage, items, workers=None):
    n = max(1, min(workers or WORKERS, len(items)))
    for i in range(n):   # logs are appended across runs: mark where this run starts
        with open(os.path.join(WORK, f"{stage}.w{i}.log"), "a") as fh:
            fh.write(f"\n===== {stage} worker {i}/{n} started {time.strftime('%F %T')} =====\n")
    procs = [subprocess.Popen([PY, os.path.abspath(__file__), REPO, "worker", stage, str(i), str(n)],
                              stdout=open(os.path.join(WORK, f"{stage}.w{i}.log"), "a"), stderr=subprocess.STDOUT)
             for i in range(n)]
    for p in procs:
        p.wait()
    log(stage, "done; worker logs in", WORK)


def merged(stage, res=None):
    rows = {}
    for p in glob.glob(os.path.join(res or RES, f"{stage}.w*.jsonl")):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            rows[r["id"]] = r
    return rows


def append(stage, i, row):
    with open(os.path.join(RES, f"{stage}.w{i}.jsonl"), "a") as fh:
        fh.write(json.dumps(row) + "\n")


def apply_bug(tree, b):
    reset(tree)
    code = M.apply(tree, b["file"], b["line"], b["op"])
    if not git(tree, "diff", "--stat").strip():
        raise RuntimeError(f"bug not applied: {b['id']}")
    return code


def truth_worker(i, n):
    done = set(merged("truth"))
    tree = make_tree(f"w{i}", CFG["commit"])
    ok = ok_filter(failing(baseline()))
    for b in [b for b in bugs()[i::n] if b["id"] not in done]:
        try:
            code = apply_bug(tree, b)
            t = time.time()
            r = run_tests(tree, os.path.join(WORK, f"truth_w{i}.json"))
            append("truth", i, {**b, "code": code, "failing": sorted(x for x in failing(r) if ok(x)),
                                "n_tests": len(r), "secs": round(time.time() - t, 1)})
        except subprocess.TimeoutExpired:
            # the suite hangs on this bug: its ground truth is unknown, so it is left out; recorded so that a re-run
            # does not spend the timeout on it again
            append("truth", i, {**b, "failing": [], "n_tests": None, "timeout": True})
            print(b["id"], "TIMEOUT (left out)", flush=True)
        except Exception as e:  # noqa: BLE001
            print(b["id"], "ERROR", repr(e)[:300], flush=True)
        finally:
            reset(tree)


# ---------------------------------------------------------------------------------------------------- selection

def truth_failing(b, universe):
    """Failing tests of a planted bug; a bug after which the suite produces no outcome at all (it cannot start, or the
    run is killed at the memory cap) breaks every test."""
    return sorted(universe) if b.get("n_tests") == 0 else b["failing"]


def drop_crash_rows():
    """Selection rows scored before truth_failing (a suite crash scored as breaking nothing) are removed, so the
    select stage scores them again."""
    tr = merged("truth")
    for p in glob.glob(os.path.join(RES, "select.w*.jsonl")):
        rows = [json.loads(l) for l in open(p) if l.strip()]
        keep = [r for r in rows if not (tr.get(r["id"], {}).get("n_tests") == 0 and r["truth"] == 0)]
        if len(keep) < len(rows):
            jdump_lines(keep, p)
            log("re-scoring", len(rows) - len(keep), "suite-crash bugs from", os.path.basename(p))


def universe_of(cov, base_fail):
    ok = ok_filter(base_fail)
    return {n for n in cov if not n.startswith("__") and ok(n)}


def score_all(tree, cov, universe, truth, plain, db, nr_cache, nr_tree):
    # a failing test that did not exist before the change (e.g. a new parameter id the change creates) cannot be
    # selected by any selector; it is not part of the ground truth. A file-level entry stays if its file has tests.
    files = {n.split("::", 1)[0] for n in universe}
    new = [t for t in truth if t not in universe and not ("::" not in t and t in files)]
    truth = [t for t in truth if t not in new]
    ch = SEL.Change(tree, [CFG["pkg"]])
    T = lambda ns: sum(plain.get(n, 0) for n in ns)
    tot = T(universe) or 1e-9
    roots = (CFG["pkg"], *sorted({t.split("/", 1)[0] for t in CFG["targets"]}))
    ctx = {"testmon_db": db, "roots": roots, "top": CFG["pkg"].rsplit("/", 1)[-1], "testmon_selected": []}
    tm_err = None
    if db:
        try:
            ctx["testmon_selected"] = testmon_select(tree, db)
        except Exception as e:  # noqa: BLE001  e.g. the change breaks collection under testmon
            tm_err = repr(e)[:300]
    I.selection(tree, cov, PY)                  # warm the per-commit caches, as after a session's first run
    t = time.time()
    psel, why = I.selection(tree, cov, PY)
    sel_s = time.time() - t
    ctx["proviso_selected"] = psel
    rows = {}
    always = {n for n in universe if n.split("::", 1)[0] in set(_noext_test_files(tree))}
    for name in SELECTORS:
        if not db and name in ("testmon", "file_coverage"):
            continue
        if name == "file_coverage" and CFG.get("file_coverage_na"):
            continue
        if name == "testmon" and tm_err:
            rows[name] = {"error": tm_err}
            continue
        s = SEL.SELECTORS[name](ch, universe, cov=cov, **ctx) & universe
        if name in ("testmon", "file_coverage"):
            s |= always
        rows[name] = {"selected": len(s), "time_share": round(T(s) / tot, 4), "missed": SEL.missed(truth, s)}
    rows["proviso"].update(selection_s=round(sel_s, 2), reason=why.get("reason"))
    if nr_cache:
        reset(nr_tree)
        diff = subprocess.run(["git", "diff", "HEAD"], cwd=tree, capture_output=True).stdout
        if diff:
            subprocess.run(["git", "apply", "--whitespace=nowarn"], cwd=nr_tree, input=diff, check=True)
        files = set(namerts("select", nr_tree, nr_cache))
        s = {n for n in universe if n.split("::", 1)[0] in files}
        rows["namerts"] = {"selected": len(s), "time_share": round(T(s) / tot, 4), "missed": SEL.missed(truth, s)}
        reset(nr_tree)
    return {"universe": len(universe), "full_s": round(tot, 2), "truth": len(truth), "selectors": rows,
            "new_tests_excluded": len(new)}


def select_worker(i, n):
    done, truth = set(merged("select")), merged("truth")
    tree = make_tree(f"w{i}", CFG["commit"])
    nr_cache = os.path.join(WORK, "nr-cache") if os.path.isfile(os.path.join(WORK, "nr-cache", "nbdp_cache.json")) else None
    nr_tree = make_tree(f"nr-w{i}", CFG["commit"]) if nr_cache else None
    cov, base, db = covmap(), baseline(), testmon()
    plain = {k: t for k, (ok, t) in base.items()}
    universe = universe_of(cov, failing(base))
    for b in [b for b in bugs()[i::n] if b["id"] not in done and b["id"] in truth and not truth[b["id"]].get("timeout")]:
        try:
            apply_bug(tree, b)
            r = score_all(tree, cov, universe, truth_failing(truth[b["id"]], universe), plain, db, nr_cache, nr_tree)
            append("select", i, {"id": b["id"], "kind": b["kind"], **r})
        except Exception as e:  # noqa: BLE001
            print(b["id"], "ERROR", repr(e)[:300], flush=True)
        finally:
            reset(tree)


# ---------------------------------------------------------------------------------------------------- real commits

def commits():
    out = os.path.join(RES, "commits.json")
    if jload(out):
        return jload(out)
    s = src_repo()
    paths = [f"{CFG['pkg']}/{d}" for d in CFG["mutate"]] if CFG["mutate"] else [CFG["pkg"]]
    hashes = git(s, "log", "--first-parent", "--no-merges", f"-n{SCAN_COMMITS * 3}", "--format=%H", CFG["commit"], "--",
                 *paths).split()
    cs = []
    for h in hashes:
        files = git(s, "diff", "--name-only", f"{h}^", h).split()
        src = [f for f in files if f.startswith(CFG["pkg"] + "/") and f.endswith(".py") and not I._is_test_path(f)
               and "/testing/" not in f]
        if src and len(src) <= 15:
            cs.append({"id": h[:10], "commit": h, "src": src})
        if len(cs) >= SCAN_COMMITS:
            break
    jdump(cs, out)
    log("commits to scan", len(cs))
    return cs


def apply_commit_src(tree, c):
    for f in c["src"]:
        blob = subprocess.run(["git", "show", f"{c['commit']}:{f}"], cwd=tree, capture_output=True)
        p = os.path.join(tree, f)
        if blob.returncode:
            if os.path.exists(p):
                os.remove(p)
        else:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, "wb").write(blob.stdout)


def mine_worker(i, n):
    done = set(merged("mine"))
    for c in [c for c in commits()[i::n] if c["id"] not in done]:
        tree = make_tree(f"w{i}", c["commit"] + "^")
        try:
            base = run_tests(tree, os.path.join(WORK, f"mine_b{i}.json"))
            apply_commit_src(tree, c)
            ch = run_tests(tree, os.path.join(WORK, f"mine_c{i}.json"))
            ok = ok_filter(failing(base))
            append("mine", i, {"id": c["id"], "commit": c["commit"], "src": c["src"],
                               "failing": sorted(x for x in failing(ch) if ok(x)), "n_tests": len(base)})
        except subprocess.TimeoutExpired:   # left out of the real set (n_tests 0), not retried
            append("mine", i, {"id": c["id"], "commit": c["commit"], "src": c["src"], "failing": [], "n_tests": 0,
                               "timeout": True})
            print(c["id"], "TIMEOUT (left out)", flush=True)
        except Exception as e:  # noqa: BLE001
            print(c["id"], "ERROR", repr(e)[:300], flush=True)
        finally:
            reset(tree)


def real_set():
    """Sampled real commits. A commit counts only if the suite runs at its parent in this environment (at least half
    of the base commit's tests): older history stops running past some commit (Python and dependency versions), and
    such a commit's empty runs say nothing. The sample order is the same as before this filter, so repositories
    whose commits all run keep the same set."""
    m = sorted(merged("mine").values(), key=lambda r: r["id"])
    rnd = random.Random(f"{SEED}-{REPO}-real")
    brk, rest = [r for r in m if r["failing"]], [r for r in m if not r["failing"]]
    rnd.shuffle(brk)
    rnd.shuffle(rest)
    need = 0.5 * len(jload(os.path.join(RES, "base_outcomes.json"), {}) or {})
    runs = lambda r: r.get("n_tests", 0) >= need
    return [r for r in brk if runs(r)][:REAL_BREAKING_MAX] + [r for r in rest if runs(r)][:REAL_NONBREAKING]


def realeval_worker(i, n):
    done = set(merged("realeval"))
    for r in [r for r in real_set()[i::n] if r["id"] not in done]:
        parent, d = r["commit"] + "^", os.path.join(WORK, "real", r["id"])
        os.makedirs(d, exist_ok=True)
        tree = make_tree(f"w{i}", parent)
        try:
            base = baseline(tree, os.path.join(d, "base_outcomes.json"))
            cov = covmap(tree, os.path.join(d, "covmap.json"), max(1, WORKERS // NR_WORKERS))
            db = testmon(tree, os.path.join(d, "testmondata"))
            nr_cache = nr_tree = None
            if nr_available():
                nr_tree = make_tree(f"nr-w{i}", parent)
                nr_cache = nrinit(nr_tree, os.path.join(d, "nr-cache"))
            plain = {k: t for k, (ok, t) in base.items()}
            universe = universe_of(cov, failing(base))
            reset(tree)
            apply_commit_src(tree, r)
            res = score_all(tree, cov, universe, r["failing"], plain, db, nr_cache, nr_tree)
            append("realeval", i, {"id": r["id"], "breaks": bool(r["failing"]), **res})
        except Exception as e:  # noqa: BLE001
            print(r["id"], "ERROR", repr(e)[:400], flush=True)
        finally:
            reset(tree)


# ---------------------------------------------------------------------------------------------------- flaky tests

DFL = "deflake2"   # rows of the flaky-test check; "deflake" rows (first version: re-ran test ids, which pytest cannot
                   # always address, e.g. SQLAlchemy's per-backend classes, and then counted unrun tests as passing)
                   # are ignored


def _rerun_targets(names):
    """pytest targets: the files of the failing tests (test ids are not always addressable on the command line: a
    test class generated at collection, a parameter id; one unknown id makes pytest run nothing)."""
    out = []
    for n in names:
        f = n.split("::", 1)[0]
        if f not in out:
            out.append(f)
    return out


def _still_failing(names, out):
    """The failures that are not shown flaky: a test is flaky only if it ran again and passed; a test absent from the
    re-run counts as failing (unknown is not evidence of flakiness). A file-level entry (collection error) is flaky
    only if the file's tests ran and all passed."""
    conf = []
    for t in names:
        if t in out:
            if not out[t][0]:
                conf.append(t)
            continue
        f = t.split("::", 1)[0]
        ran = [ok for n, (ok, _) in out.items() if n.split("::", 1)[0] == f]
        if not ran or not all(ran):
            conf.append(t)
    return sorted(conf)


def deflake_worker(i, n):
    """Re-run each change's failing tests once more on the changed tree; a test counts as broken by the change only
    if it fails again. Tests that pass on the re-run are flaky (e.g. two parallel runs racing on a fixed /tmp path)
    and are dropped from scoring. Planted bugs: rows of 'truth'; real commits: rows of 'mine'."""
    done = set(merged(DFL))
    tree = make_tree(f"w{i}", CFG["commit"])
    jobs = [("truth", r) for r in merged("truth").values()] + [("mine", r) for r in real_set()]
    for stage, r in [j for j in jobs if j[1].get("failing") and f"{j[0]}:{j[1]['id']}" not in done][i::n]:
        key = f"{stage}:{r['id']}"
        try:
            if stage == "truth":
                apply_bug(tree, r)
            else:
                tree = make_tree(f"w{i}", r["commit"] + "^")
                apply_commit_src(tree, r)
            out = run_tests(tree, os.path.join(WORK, f"deflake_w{i}.json"), _rerun_targets(r["failing"]))
            if not out:
                raise RuntimeError("re-run produced no test outcomes")
            conf = _still_failing(r["failing"], out)
            append(DFL, i, {"id": key, "confirmed": conf, "flaky": sorted(set(r["failing"]) - set(conf))})
        except Exception as e:  # noqa: BLE001
            print(key, "ERROR", repr(e)[:300], flush=True)
        finally:
            reset(tree)


def deflake():
    jobs = [r for r in merged("truth").values() if r.get("failing")] + [r for r in real_set() if r.get("failing")]
    parallel("deflake", jobs)
    rows = merged(DFL)
    fl = sorted({t for r in rows.values() for t in r["flaky"]})
    log("deflake:", len(rows), "changes re-checked;", sum(bool(r["flaky"]) for r in rows.values()),
        "had flaky failures;", len(fl), "distinct flaky tests", fl[:10])


def _drop_new_tests(rows):
    """Rows scored before score_all excluded new tests: a failing test that the whole suite (retest_all) 'misses' was
    not in the suite before the change, so it is removed from every selector's misses and from the truth count."""
    out = []
    for r in rows:
        new = set(r["selectors"].get("retest_all", {}).get("missed", []))
        if not new:
            out.append(r)
            continue
        sels = {k: ({**v, "missed": [t for t in v["missed"] if t not in new]} if "missed" in v else v)
                for k, v in r["selectors"].items()}
        out.append({**r, "truth": r["truth"] - len(new), "selectors": sels,
                    "new_tests_excluded": r.get("new_tests_excluded", 0) + len(new)})
    return out


def _confirmed(rows, stage):
    """Score only confirmed failures: truth count and missed lists restricted to the tests that failed again."""
    rows = _drop_new_tests(rows)
    dfl = merged(DFL)
    if not dfl:
        return rows
    src = "truth" if stage == "select" else "mine"
    out = []
    for r in rows:
        d = dfl.get(f"{src}:{r['id']}")
        if d is None or not d["flaky"]:
            out.append(r)
            continue
        conf = set(d["confirmed"])
        sels = {k: ({**v, "missed": [t for t in v["missed"] if t in conf]} if "missed" in v else v)
                for k, v in r["selectors"].items()}
        out.append({**r, "truth": len(conf), "selectors": sels, "flaky_dropped": len(d["flaky"])})
    return out


# ---------------------------------------------------------------------------------------------------- repair

def _proviso_row(tree, cov, universe, truth, plain):
    """Proviso's row as score_all computes it (warm caches, then timed), except that a failing test missing from the
    map's universe counts as missed here (score_all drops such tests, created by the change, from the truth). With
    the map the row was first scored on the two agree (checked: every re-scored v1 row equals its original); with a
    re-recorded map, a test the new recording lost is not selectable and counts as missed, as it would be in use."""
    tot = sum(plain.get(n, 0) for n in universe) or 1e-9
    I.selection(tree, cov, PY)
    t = time.time()
    psel, why = I.selection(tree, cov, PY)
    sel_s = time.time() - t
    s = universe if psel is None else within(psel, universe)
    return {"selected": len(s), "time_share": round(sum(plain.get(n, 0) for n in s) / tot, 4),
            "missed": SEL.missed(truth, s), "selection_s": round(sel_s, 2), "reason": why.get("reason")}


def reproviso_worker(i, n):
    """Recompute Proviso's rows (planted and real) with the current dc_engine; rows go to reproviso.w*.jsonl as
    {"id": "<stage>:<change id>", "proviso": row}. Other selectors do not use the import-time snapshot."""
    # a row counts as done only if it was computed with the current snapshot format (a later fix re-scores again)
    done = {k for k, r in merged("reproviso").items() if r.get("format") == ROW_FORMAT}
    tr, base = merged("truth"), baseline()
    jobs = [("select", r["id"]) for r in merged("select").values()] + [("realeval", r["id"]) for r in merged("realeval").values()]
    jobs = [j for j in jobs if f"{j[0]}:{j[1]}" not in done][i::n]
    tree = make_tree(f"w{i}", CFG["commit"])
    cov0, plain0 = covmap(), {k: t for k, (ok, t) in base.items()}
    uni0 = universe_of(cov0, failing(base))
    bug_by_id = {b["id"]: b for b in bugs()}
    real = {r["id"]: r for r in merged("mine").values()}
    for stage, cid in jobs:
        try:
            if stage == "select":
                tree = make_tree(f"w{i}", CFG["commit"])
                apply_bug(tree, bug_by_id[cid])
                row = _proviso_row(tree, cov0, uni0, truth_failing(tr[cid], uni0), plain0)
            else:
                r, d = real[cid], os.path.join(WORK, "real", cid)
                tree = make_tree(f"w{i}", r["commit"] + "^")
                b0 = jload(os.path.join(d, "base_outcomes.json")) or {}
                cov = jload(os.path.join(d, "covmap.json")) or {}
                if not cov and b0 and os.environ.get("PROVISO_RERECORD") == "1":
                    cov = covmap(tree, os.path.join(d, "covmap.json"), max(1, WORKERS // NR_WORKERS))
                if not cov or not b0:
                    raise RuntimeError("no coverage map or baseline recorded for this commit")
                reset(tree)
                apply_commit_src(tree, r)
                row = _proviso_row(tree, cov, universe_of(cov, failing(b0)), r["failing"],
                                   {k: t for k, (ok, t) in b0.items()})
            append("reproviso", i, {"id": f"{stage}:{cid}", "proviso": row, "format": ROW_FORMAT})
        except Exception as e:  # noqa: BLE001
            print(stage, cid, "ERROR", repr(e)[:300], flush=True)
        finally:
            reset(tree)


def require_importable():
    """Stop unless the package imports with this interpreter at the base commit. Proviso's import-time snapshot
    imports it with PY: without the repository's dependencies both snapshots fail alike, no change is seen, and
    every class or module edit selects nothing (a samemaps run under the system python3 did exactly that)."""
    tree = make_tree("w0", CFG["commit"])
    path = os.pathsep.join([tree] + [os.path.join(tree, p) for p in CFG.get("pythonpath", [])])
    mod = os.path.basename(CFG["pkg"].rstrip("/"))   # "lib/sqlalchemy" -> sqlalchemy
    r = subprocess.run([PY, "-c", f"import {mod}"], cwd=tree, capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": path})
    if r.returncode:
        sys.exit(f"{mod} does not import with {PY} (activate the evaluation venv):\n{r.stderr[-800:]}")


def samemaps_worker(i, n):
    """The current Proviso's selection on the v1 dependency maps (covmap.v1.json), to compare selection logic alone
    with v1's on identical maps: re-recording mixes logic changes with run-to-run differences in what the recorder
    captures (caches, test order). Rows go to samemaps.w*.jsonl."""
    done = {k for k, r in merged("samemaps").items() if r.get("format") == ROW_FORMAT}
    tr, base = merged("truth"), baseline()
    jobs = [("select", r["id"]) for r in merged("select").values()] + [("realeval", r["id"]) for r in merged("realeval").values()]
    jobs = [j for j in jobs if f"{j[0]}:{j[1]}" not in done][i::n]
    cov0 = jload(os.path.join(WORK, "covmap.v1.json")) or {}
    plain0 = {k: t for k, (ok, t) in base.items()}
    uni0 = universe_of(cov0, failing(base))
    bug_by_id = {b["id"]: b for b in bugs()}
    real = {r["id"]: r for r in merged("mine").values()}
    tree = make_tree(f"w{i}", CFG["commit"])
    for stage, cid in jobs:
        try:
            if stage == "select":
                if not cov0:
                    raise RuntimeError("no covmap.v1.json")
                tree = make_tree(f"w{i}", CFG["commit"])
                apply_bug(tree, bug_by_id[cid])
                row = _proviso_row(tree, cov0, uni0, truth_failing(tr[cid], uni0), plain0)
            else:
                r, d = real[cid], os.path.join(WORK, "real", cid)
                tree = make_tree(f"w{i}", r["commit"] + "^")
                b0 = jload(os.path.join(d, "base_outcomes.json")) or {}
                cov = jload(os.path.join(d, "covmap.v1.json")) or {}
                if not cov or not b0:
                    raise RuntimeError("no v1 coverage map or baseline for this commit")
                reset(tree)
                apply_commit_src(tree, r)
                row = _proviso_row(tree, cov, universe_of(cov, failing(b0)), r["failing"],
                                   {k: t for k, (ok, t) in b0.items()})
            append("samemaps", i, {"id": f"{stage}:{cid}", "proviso": row, "format": ROW_FORMAT})
        except Exception as e:  # noqa: BLE001
            print(stage, cid, "ERROR", repr(e)[:300], flush=True)
        finally:
            reset(tree)


def ablation_name():
    """'off-docs-hints', 'traditional', ... from PROVISO_OFF / PROVISO_MODE; '' when no switch is set."""
    parts = sorted(x.strip() for x in os.environ.get("PROVISO_OFF", "").split(",") if x.strip())
    name = ("off-" + "-".join(parts)) if parts else ""
    if os.environ.get("PROVISO_MODE"):
        name = (name + "-" if name else "") + os.environ["PROVISO_MODE"]
    return name


def ablate_worker(i, n):
    """Proviso's selection with the ablation switches in the environment, on the maps the last gate recorded (selection
    switches only: recorder switches would need new recordings). Rows go to ablate-<name>.w*.jsonl."""
    name = ablation_name()
    stage = f"ablate-{name}"
    done = {k for k, r in merged(stage).items() if r.get("format") == ROW_FORMAT}
    tr, base = merged("truth"), baseline()
    jobs = [("select", r["id"]) for r in merged("select").values()] + [("realeval", r["id"]) for r in merged("realeval").values()]
    jobs = [j for j in jobs if f"{j[0]}:{j[1]}" not in done][i::n]
    cov0, plain0 = covmap(), {k: t for k, (ok, t) in base.items()}
    uni0 = universe_of(cov0, failing(base))
    bug_by_id = {b["id"]: b for b in bugs()}
    real = {r["id"]: r for r in merged("mine").values()}
    tree = make_tree(f"w{i}", CFG["commit"])
    for st, cid in jobs:
        try:
            if st == "select":
                tree = make_tree(f"w{i}", CFG["commit"])
                apply_bug(tree, bug_by_id[cid])
                row = _proviso_row(tree, cov0, uni0, truth_failing(tr[cid], uni0), plain0)
            else:
                r, d = real[cid], os.path.join(WORK, "real", cid)
                tree = make_tree(f"w{i}", r["commit"] + "^")
                b0 = jload(os.path.join(d, "base_outcomes.json")) or {}
                cov = jload(os.path.join(d, "covmap.json")) or {}
                if not cov or not b0:
                    raise RuntimeError("no coverage map or baseline recorded for this commit")
                reset(tree)
                apply_commit_src(tree, r)
                row = _proviso_row(tree, cov, universe_of(cov, failing(b0)), r["failing"],
                                   {k: t for k, (ok, t) in b0.items()})
            append(stage, i, {"id": f"{st}:{cid}", "proviso": row, "format": ROW_FORMAT, "variant": name})
        except Exception as e:  # noqa: BLE001
            print(st, cid, "ERROR", repr(e)[:300], flush=True)
        finally:
            reset(tree)


# ---------------------------------------------------------------------------------------------------- classic safety

CLASSIC_SELECTORS = [s for s in os.environ.get("CLASSIC_SELECTORS", "proviso,testmon,namerts,tdad").split(",") if s]


def _traditional_selection(tree, cov):
    """Every test that executes changed code (PROVISO_MODE=traditional: code that runs at import counts as executed by
    every test); None = the whole suite. Set only for this call, so the other selections run normally."""
    old = os.environ.get("PROVISO_MODE")
    os.environ["PROVISO_MODE"] = "traditional"
    try:
        I.selection(tree, cov, PY)              # warm, as _proviso_row does
        return I.selection(tree, cov, PY)
    finally:
        if old is None:
            os.environ.pop("PROVISO_MODE", None)
        else:
            os.environ["PROVISO_MODE"] = old


def _classic_row(tree, cov, universe, db, nr_cache, nr_tree, tdad_tree, files):
    """The classic safety measure: which tests that run changed code each selector skips. Two reference sets, both from
    Proviso's per-test recording: 'exec' = every test that executes changed code, import-time code counting as executed
    by every test (Ekstazi's rule for static initialisers; Proviso's 'traditional' variant), and 'func' = the tests
    that ran a modified function (NameRTS's SafeR reference). Counts per test and per test file (a file is covered if
    any of its tests is selected, as NameRTS's metric counts files)."""
    ch = SEL.Change(tree, [CFG["pkg"]])
    tsel, twhy = _traditional_selection(tree, cov)
    ref = {"exec": set(universe) if tsel is None else within(tsel, universe)}
    if not ch.new_files:
        funcs, _ = ch.units()
        ref["func"] = {n for n in universe if I.test_funcs(cov, n) & funcs}
    sets = {}
    if "proviso" in CLASSIC_SELECTORS:
        I.selection(tree, cov, PY)
        p, _ = I.selection(tree, cov, PY)
        sets["proviso"] = set(universe) if p is None else within(p, universe)
    always = {n for n in universe if n.split("::", 1)[0] in set(_noext_test_files(tree))}
    if "testmon" in CLASSIC_SELECTORS and db:
        try:
            sets["testmon"] = (set(testmon_select(tree, db)) & universe) | always
        except Exception as e:  # noqa: BLE001
            sets["testmon"] = repr(e)[:200]
    if "namerts" in CLASSIC_SELECTORS and nr_cache:
        try:
            reset(nr_tree)
            diff = subprocess.run(["git", "diff", "HEAD"], cwd=tree, capture_output=True).stdout
            if diff:
                subprocess.run(["git", "apply", "--whitespace=nowarn"], cwd=nr_tree, input=diff, check=True)
            nf = set(namerts("select", nr_tree, nr_cache))
            sets["namerts"] = {n for n in universe if n.split("::", 1)[0] in nf}
        except Exception as e:  # noqa: BLE001
            sets["namerts"] = repr(e)[:200]
        finally:
            reset(nr_tree)
    if "tdad" in CLASSIC_SELECTORS and tdad_tree and REPO not in TDAD_SKIP:
        import tdad_select as T
        sets["tdad"] = T.expand(T.select(tdad_tree, files, 50), universe)
    fof = lambda ns: {n.split("::", 1)[0] for n in ns}
    row = {"universe": len(universe), "ref": {k: len(v) for k, v in ref.items()},
           "ref_files": {k: len(fof(v)) for k, v in ref.items()}, "exec_reason": twhy.get("reason"),
           "exec_all": len(ref["exec"]) == len(universe), "selectors": {}}
    for name, s in sets.items():
        if isinstance(s, str):
            row["selectors"][name] = {"error": s}
            continue
        r = {"selected": len(s)}
        for k, v in ref.items():
            skipped = v - s
            r[f"skipped_{k}"] = len(skipped)
            r[f"skipped_{k}_files"] = len(fof(v) - fof(s))
            r[f"skipped_{k}_sample"] = sorted(skipped)[:5]
        row["selectors"][name] = r
    return row


def classic_worker(i, n):
    """Rows {"id": "<stage>:<change id>", ...} in classic.w*.jsonl for every scored planted bug and real commit, on
    the same maps, testmon databases and NameRTS caches the main benchmark used (nothing is re-recorded)."""
    done = set(merged("classic"))
    base = baseline()
    jobs = [("select", r["id"]) for r in merged("select").values()] + [("realeval", r["id"]) for r in real_set()
                                                                        if r["id"] in merged("realeval")]
    jobs = [j for j in jobs if f"{j[0]}:{j[1]}" not in done][i::n]
    cov0 = covmap()
    uni0 = universe_of(cov0, failing(base))
    # the base testmon database as classic() left it (workers never record: two workers would share the base tree)
    db0 = os.path.join(WORK, "testmondata.base")
    db0 = db0 if os.path.isfile(db0) and _testmon_ok(db0) else None
    nr0 = os.path.join(WORK, "nr-cache") if os.path.isfile(os.path.join(WORK, "nr-cache", "nbdp_cache.json")) else None
    bug_by_id = {b["id"]: b for b in bugs()}
    real = {r["id"]: r for r in merged("mine").values()}
    use_tdad = "tdad" in CLASSIC_SELECTORS and REPO not in TDAD_SKIP
    if use_tdad:
        import tdad_select as T
    tdad0 = None
    for st_, cid in jobs:
        tree = nr_tree = None
        try:
            if st_ == "select":
                b = bug_by_id[cid]
                if use_tdad and tdad0 is None:
                    tdad0 = make_tree(f"tdad-w{i}", CFG["commit"])
                    T.index(tdad0)
                tree = make_tree(f"w{i}", CFG["commit"])
                nr_tree = make_tree(f"nr-w{i}", CFG["commit"]) if nr0 else None
                apply_bug(tree, b)
                row = _classic_row(tree, cov0, uni0, db0, nr0, nr_tree, tdad0, [b["file"]])
            else:
                r, d = real[cid], os.path.join(WORK, "real", cid)
                parent = r["commit"] + "^"
                b0 = jload(os.path.join(d, "base_outcomes.json")) or {}
                cov = jload(os.path.join(d, "covmap.json")) or {}
                if not cov or not b0:
                    raise RuntimeError("no coverage map or baseline recorded for this commit")
                db = os.path.join(d, "testmondata") if os.path.isfile(os.path.join(d, "testmondata")) else None
                nrc = os.path.join(d, "nr-cache") if os.path.isfile(os.path.join(d, "nr-cache", "nbdp_cache.json")) else None
                tdt = None
                if use_tdad:
                    tdt = make_tree(f"tdad-real-w{i}", parent)
                    shutil.rmtree(os.path.join(tdt, ".tdad"), ignore_errors=True)
                    T.index(tdt)
                    tdad0 = None   # the planted-bug tree must be re-indexed at the base commit if needed again
                tree = make_tree(f"w{i}", parent)
                nr_tree = make_tree(f"nr-w{i}", parent) if nrc else None
                reset(tree)
                apply_commit_src(tree, r)
                row = _classic_row(tree, cov, universe_of(cov, failing(b0)), db, nrc, nr_tree, tdt, r["src"])
            append("classic", i, {"id": f"{st_}:{cid}", **row, "format": ROW_FORMAT})
        except Exception as e:  # noqa: BLE001
            print(st_, cid, "ERROR", repr(e)[:300], flush=True)
        finally:
            if tree:
                reset(tree)


def classic():
    """Classic safety measure on the main benchmark -> results/<repo>/classic.w*.jsonl (summary: classic_report.py)."""
    require_importable()
    baseline(), covmap(), testmon()   # shared base files, once, before the workers read them
    jobs = list(merged("select").values()) + [r for r in real_set() if r["id"] in merged("realeval")]
    parallel("classic", jobs, NR_WORKERS)


def ablate():
    """Run ablate_worker for the switches in the environment and compare with the current Proviso rows (same maps):
    breaking changes with a missed failure, new misses, and the time share. -> results/<repo>/ablate-<name>.md"""
    name = ablation_name()
    if not name:
        sys.exit("set PROVISO_OFF (e.g. docs,hints) or PROVISO_MODE=traditional")
    require_importable()
    jobs = list(merged("select").values()) + list(merged("realeval").values())
    parallel("ablate", jobs)
    new = {k: r for k, r in merged(f"ablate-{name}").items() if r.get("format") == ROW_FORMAT}
    lines = [f"# {REPO}: Proviso {I.VERSION} with {name} vs Proviso {I.VERSION} (maps format {IS.FORMAT}), same dependency maps", "",
             "| change set | changes | Proviso misses | ablated misses | new misses | Proviso time share | ablated time share |",
             "|---|---|---|---|---|---|---|"]
    for st in ("select", "realeval"):
        rows = [r for r in merged(st).values() if f"{st}:{r['id']}" in new]
        brk = [r for r in rows if r["truth"]]
        a = lambda r: new[f"{st}:{r['id']}"]["proviso"]
        pm = [r for r in brk if r["selectors"]["proviso"]["missed"]]
        am = [r for r in brk if a(r)["missed"]]
        nm = [r for r in brk if set(a(r)["missed"]) - set(r["selectors"]["proviso"]["missed"])]
        mean = lambda xs: 100 * st_mean(xs) if xs else 0
        lines.append(f"| {'planted' if st == 'select' else 'real'} | {len(rows)} | {len(pm)} | {len(am)} | {len(nm)} | "
                     f"{mean([r['selectors']['proviso']['time_share'] for r in rows]):.1f}% | "
                     f"{mean([a(r)['time_share'] for r in rows]):.1f}% |")
    open(os.path.join(RES, f"ablate-{name}.md"), "w").write("\n".join(lines) + "\n")
    log("ablate:", name, "; ".join(l for l in lines[4:]))


def samemaps():
    """Run samemaps_worker, then compare with v1 on the same maps: changes where the current logic misses a failing
    test that v1 caught, and the time share either way. Written to results/<repo>/samemaps.md."""
    jobs = list(merged("select").values()) + list(merged("realeval").values())
    require_importable()
    parallel("samemaps", jobs)
    new = {r["id"]: r for r in merged("samemaps").values() if r.get("format") == ROW_FORMAT}
    lines = [f"# {REPO}: Proviso {I.VERSION} (maps format {IS.FORMAT}) vs v1, both on the v1 dependency maps", "",
             "| change set | changes | v1 misses | current misses | new misses (v1 caught) | v1 time share | current time share |",
             "|---|---|---|---|---|---|---|"]
    for stage in ("select", "realeval"):
        rows = [r for r in merged(stage).values() if f"{stage}:{r['id']}" in new and "proviso_v1" in r["selectors"]]
        brk = [r for r in rows if r["truth"]]
        v1m = [r for r in brk if r["selectors"]["proviso_v1"]["missed"]]
        curm = [r for r in brk if new[f"{stage}:{r['id']}"]["proviso"]["missed"]]
        newm = [r for r in brk if new[f"{stage}:{r['id']}"]["proviso"]["missed"] and
                set(new[f"{stage}:{r['id']}"]["proviso"]["missed"]) - set(r["selectors"]["proviso_v1"]["missed"])]
        ts = lambda k, rs: 100 * st.mean(rs) if rs else 0
        lines.append(f"| {'planted' if stage == 'select' else 'real'} | {len(rows)} | {len(v1m)} | {len(curm)} | "
                     f"{len(newm)} | {ts(0, [r['selectors']['proviso_v1']['time_share'] for r in rows]):.1f}% | "
                     f"{ts(0, [new[f'{stage}:' + r['id']]['proviso']['time_share'] for r in rows]):.1f}% |")
        for r in newm:
            extra = sorted(set(new[f"{stage}:{r['id']}"]["proviso"]["missed"]) - set(r["selectors"]["proviso_v1"]["missed"]))
            lines.append(f"|  new miss: {r['id']} | | | | {len(extra)} tests, e.g. {extra[0]} | | |")
    open(os.path.join(RES, "samemaps.md"), "w").write("\n".join(lines) + "\n")
    log("samemaps:", "; ".join(l for l in lines[4:] if not l.startswith("|  new")))


def reproviso():
    """Re-score Proviso with the current dc_engine (after the latest import-time snapshot fix). The previous rows
    are kept as "proviso_v10" for the comparison the paper discloses; the report shows the current "proviso"."""
    jobs = list(merged("select").values()) + list(merged("realeval").values())
    if os.environ.get("PROVISO_RERECORD") == "1":
        # re-record the dependency maps with the current recorder (v2 changed what it records: subprocesses), once
        # per snapshot format; the old maps are kept as covmap.v1.json
        marker = os.path.join(WORK, f"rerecord.format{IS.FORMAT}")
        if not os.path.exists(marker):
            for p in [os.path.join(WORK, "covmap.json"), *glob.glob(os.path.join(WORK, "real", "*", "covmap.json"))]:
                if os.path.exists(p):
                    if os.path.exists(p[:-5] + ".v1.json"):
                        os.remove(p)   # the v1 map is already kept; never overwrite it
                    else:
                        os.replace(p, p[:-5] + ".v1.json")
            open(marker, "w").write(time.strftime("%F %T"))
            log("reproviso: dependency maps moved aside for re-recording (covmap.v1.json)")
        covmap()   # the planted bugs' base map, once, before the workers share it
    parallel("reproviso", jobs)
    new = {}   # rows of the current snapshot format win over older ones, whichever worker file they are in
    for p in glob.glob(os.path.join(RES, "reproviso.w*.jsonl")):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r["id"] not in new or r.get("format") == ROW_FORMAT:
                new[r["id"]] = r
    changed = 0
    for stage in ("select", "realeval"):
        for p in sorted(glob.glob(os.path.join(RES, f"{stage}.w*.jsonl"))):
            rows = [json.loads(l) for l in open(p) if l.strip()]
            for row in rows:
                nr = new.get(f"{stage}:{row['id']}")
                if nr is None:
                    continue
                sel = row["selectors"]
                if "proviso_v10" not in sel and "proviso" in sel:
                    sel["proviso_v10"] = sel["proviso"]
                # the v1 result (snapshot format 13, the version evaluated before v2) is kept next to the current one
                if "proviso_v1" not in sel and "proviso" in sel and IS.FORMAT > 13:
                    sel["proviso_v1"] = sel["proviso"]
                # the frozen v2 result is kept too when a later version re-scores (v2.2: same maps, new rules)
                if I.VERSION != "2" and "proviso_v2" not in sel and "proviso" in sel:
                    sel["proviso_v2"] = sel["proviso"]
                changed += sel.get("proviso", {}).get("selected") != nr["proviso"]["selected"]
                sel["proviso"] = nr["proviso"]
            jdump_lines(rows, p)
    log("reproviso:", len(new), "rows re-scored;", changed, "with a different selection than before")

def rescore():
    """Re-record the coverage maps (base and each real commit's parent) with the current recorder and recompute the
    selection rows; the ground truth (truth, mine) is kept. Used for pygments after the recorder learned to record
    tests collected from data files (its first run left 1,504 such tests out of every map). Resumable: the old maps and
    rows are deleted once (marker file), then select and realeval continue where they stop."""
    marker = os.path.join(WORK, "rescore.started")
    if not os.path.exists(marker):
        for p in [os.path.join(WORK, "covmap.json"), *glob.glob(os.path.join(WORK, "real", "*", "covmap.json")),
                  *glob.glob(os.path.join(RES, "select.w*.jsonl")), *glob.glob(os.path.join(RES, "realeval.w*.jsonl"))]:
            os.remove(p)
        open(marker, "w").write(time.strftime("%F %T"))
        log("rescore: old coverage maps and selection rows removed")
    STAGES["select"]()
    STAGES["realeval"]()

def retestmon():
    """Recompute only pytest-testmon's rows (planted and real) with the current testmon_select, from the databases
    already recorded; every other selector's numbers are kept. (The first sqlglot run parsed testmon's console output,
    which came out empty at that project's verbosity.)"""
    base = baseline()
    plain = {k: t for k, (ok, t) in base.items()}
    for stage in ("select", "realeval"):
        files = sorted(glob.glob(os.path.join(RES, f"{stage}.w*.jsonl")))
        truth = merged("truth") if stage == "select" else {r["id"]: r for r in real_set()}
        bug_by_id = {b["id"]: b for b in bugs()} if stage == "select" else {}
        for p in files:
            rows = [json.loads(l) for l in open(p) if l.strip()]
            for row in rows:
                if stage == "realeval" and row["id"] not in truth:
                    continue
                if stage == "select":
                    tree, db = make_tree("w0", CFG["commit"]), testmon()
                    universe, pl = universe_of(covmap(), failing(base)), plain
                    apply_bug(tree, bug_by_id[row["id"]])
                    fails = truth_failing(truth[row["id"]], universe)
                else:
                    r, d = truth[row["id"]], os.path.join(WORK, "real", row["id"])
                    tree = make_tree("w0", r["commit"] + "^")
                    db = testmon(tree, os.path.join(d, "testmondata"))
                    b0 = jload(os.path.join(d, "base_outcomes.json"))
                    universe, pl = universe_of(jload(os.path.join(d, "covmap.json")), failing(b0)), \
                        {k: t for k, (ok, t) in b0.items()}
                    apply_commit_src(tree, r)
                    fails = r["failing"]
                try:
                    if not db:
                        row["selectors"].pop("testmon", None)
                        row["selectors"].pop("file_coverage", None)
                        continue
                    tot = sum(pl.get(n, 0) for n in universe) or 1e-9
                    share = lambda ss: round(sum(pl.get(n, 0) for n in ss) / tot, 4)
                    always = {n for n in universe if n.split("::", 1)[0] in set(_noext_test_files(tree))}
                    try:
                        s_ = (set(testmon_select(tree, db)) & universe) | always
                        row["selectors"]["testmon"] = {"selected": len(s_), "missed": SEL.missed(fails, s_),
                                                       "time_share": share(s_)}
                    except Exception as e:  # noqa: BLE001
                        row["selectors"]["testmon"] = {"error": repr(e)[:300]}
                    if CFG.get("file_coverage_na"):
                        row["selectors"].pop("file_coverage", None)
                        continue
                    s_ = (SEL.SELECTORS["file_coverage"](SEL.Change(tree, [CFG["pkg"]]), universe, testmon_db=db)
                          & universe) | always
                    row["selectors"]["file_coverage"] = {"selected": len(s_), "missed": SEL.missed(fails, s_),
                                                         "time_share": share(s_)}
                finally:
                    reset(tree)
            jdump_lines(rows, p)
        log("testmon rows recomputed:", stage)


def jdump_lines(rows, p):
    tmp = p + ".tmp"
    with open(tmp, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    os.replace(tmp, p)


# ---------------------------------------------------------------------------------------------------- TDAD baseline

TDAD_SKIP = {
    # TDAD's link_tests adds an edge from every test to every function of every file its test file imports; on sympy
    # (13,217 tests, 36,003 functions) its memory grew past 23 GB (WSL, 2026-10-26) and ~1.2 GB per 10 s in a re-check;
    # TDAD is run unmodified, so it is reported as not completing here
    "sympy": "did not complete: TDAD's test linking ran out of memory (over 23 GB)",
}


def tdad():
    """Add TDAD's selections (as published: cap 50; and uncapped) to the planted and real rows. TDAD is static and
    needs only the base code and the changed files, so no test is run here."""
    if REPO in TDAD_SKIP:
        log("TDAD skipped:", TDAD_SKIP[REPO])
        return
    import tdad_select as T
    base = baseline()
    plain = {k: t for k, (ok, t) in base.items()}
    for stage in ("select", "realeval"):
        info = merged("truth") if stage == "select" else merged("mine")
        for p in sorted(glob.glob(os.path.join(RES, f"{stage}.w*.jsonl"))):
            rows = [json.loads(l) for l in open(p) if l.strip()]
            for row in rows:
                if "tdad" in row["selectors"]:
                    continue
                if stage == "select":
                    b = info[row["id"]]
                    universe, pl = universe_of(covmap(), failing(base)), plain
                    tree, files, fails = make_tree("tdad", CFG["commit"]), [b["file"]], truth_failing(b, universe)
                else:
                    r, d = info[row["id"]], os.path.join(WORK, "real", row["id"])
                    tree, files, fails = make_tree("tdad", r["commit"] + "^"), r["src"], r["failing"]
                    b0 = jload(os.path.join(d, "base_outcomes.json")) or {}
                    cov = jload(os.path.join(d, "covmap.json")) or {}
                    universe, pl = universe_of(cov, failing(b0)), {k: t for k, (ok, t) in b0.items()}
                shutil.rmtree(os.path.join(tree, ".tdad"), ignore_errors=True) if stage == "realeval" else None
                T.index(tree)
                tot = sum(pl.get(n, 0) for n in universe) or 1e-9
                for name, cap in (("tdad", 50), ("tdad_nocap", None)):
                    s_ = T.expand(T.select(tree, files, cap), universe)
                    row["selectors"][name] = {"selected": len(s_), "missed": SEL.missed(fails, s_),
                                              "time_share": round(sum(pl.get(n, 0) for n in s_) / tot, 4)}
            jdump_lines(rows, p)
        log("TDAD rows added:", stage)


# ---------------------------------------------------------------------------------------------------- report

def report():
    lines = [f"# {REPO} ({CFG['commit'][:10]}; targets {' '.join(CFG['targets'])})", ""]
    for stage, title in (("select", "Planted bugs"), ("realeval", "Real commits")):
        rows = list(merged(stage).values())
        if stage == "realeval":
            ids = {r["id"] for r in real_set()}
            rows = [r for r in rows if r["id"] in ids]
        rows = _confirmed(rows, stage)
        if CFG.get("file_coverage_na"):
            rows = [{**r, "selectors": {k: v for k, v in r["selectors"].items() if k != "file_coverage"}}
                    for r in rows]
        if not rows:
            continue
        brk = [r for r in rows if r["truth"]]
        order = SELECTORS + ["namerts", "tdad", "tdad_nocap"]
        for r in rows:
            r["selectors"].pop("proviso_v10", None)
            r["selectors"].pop("proviso_v1", None)   # kept in the data for the before/after comparison
        names = sorted({k for r in rows for k in r["selectors"]}, key=lambda k: order.index(k) if k in order else 99)
        nfl = sum(r.get("flaky_dropped", 0) for r in rows)
        nnew = sum(r.get("new_tests_excluded", 0) for r in rows)
        if nnew:
            lines += [f"({nnew} failing tests left out: they were created by the change, so no selector could pick "
                      "them)", ""]
        if stage == "select":
            hung = sum(1 for b in merged("truth").values() if b.get("timeout"))
            if hung:
                lines += [f"({hung} planted bugs left out: the test suite hung past the timeout on them)", ""]
        lines += [f"## {title}: {len(rows)} changes, {len(brk)} break tests ({sum(r['truth'] for r in brk)} failing tests)"
                  + (f"; {nfl} flaky failures dropped (passed when re-run)" if nfl else ""),
                  "", "| selector | changes with a missed failure | failing tests missed | test time selected, mean (median) |",
                  "|---|---|---|---|"]
        errs = {}
        for k in names:
            errs[k] = sum(1 for r in rows if "error" in r["selectors"].get(k, {}))
            have = [r for r in rows if k in r["selectors"] and "error" not in r["selectors"][k]]
            mb = [r for r in brk if k in r["selectors"] and "error" not in r["selectors"][k]]
            ts = [r["selectors"][k]["time_share"] for r in have]
            lines.append(f"| {k} | {sum(1 for r in mb if r['selectors'][k]['missed'])} of {len(mb)} | "
                         f"{sum(len(r['selectors'][k]['missed']) for r in mb)} | "
                         f"{100 * st.mean(ts):.1f}% ({100 * st.median(ts):.1f}%) |")
        for k, n in errs.items():
            if n:
                lines.append(f"\n{k}: could not run on {n} change(s) (e.g. the change breaks collection under it); "
                             "those changes are left out of its row")
        pv = [r for r in rows if "proviso" in r["selectors"]]
        tot = lambda r: r["selectors"]["proviso"]["selection_s"] + r["selectors"]["proviso"]["time_share"] * r["full_s"]
        lines += ["", f"End to end (plain s): full suite median {st.median(r['full_s'] for r in pv):.1f}; Proviso "
                  f"median {st.median(tot(r) for r in pv):.1f}, mean {st.mean(tot(r) for r in pv):.1f}; faster on "
                  f"{sum(tot(r) < r['full_s'] for r in pv)} of {len(pv)}; selection median "
                  f"{st.median(r['selectors']['proviso']['selection_s'] for r in pv):.2f} s", ""]
    if REPO in TDAD_SKIP:
        lines += [f"TDAD: {TDAD_SKIP[REPO]}", ""]
    if CFG.get("file_coverage_na"):
        lines += [f"file_coverage: not reported here: {CFG['file_coverage_na']}", ""]
    if CFG.get("testmon_ignore_files"):
        lines += [f"testmon: run without {', '.join(CFG['testmon_ignore_files'])} (a test there stops testmon's "
                  "recording); their tests count as always selected by testmon and file_coverage", ""]
    if CFG.get("testmon_ignore_noext"):
        lines += ["testmon: run without the test files that have no extension (pytest-testmon crashes on them); their "
                  "tests count as always selected by testmon and file_coverage", ""]
    open(os.path.join(RES, "report.md"), "w").write("\n".join(lines))
    print("\n".join(lines))


STAGES = {"prepare": prepare, "baseline": baseline, "covmap": covmap, "testmon": testmon, "nrinit": nrinit,
          "bugs": bugs, "truth": lambda: (baseline(), parallel("truth", bugs())),
          "select": lambda: (baseline(), covmap(), testmon(), nrinit(), drop_crash_rows(),
                             parallel("select", bugs(), NR_WORKERS)),
          "mine": lambda: parallel("mine", commits()), "realeval": lambda: parallel("realeval", real_set(), NR_WORKERS),
          "deflake": deflake, "report": report, "retestmon": retestmon, "tdad": tdad, "rescore": lambda: rescore(), "reproviso": reproviso, "classic": classic,
          "samemaps": samemaps, "ablate": ablate}
WORKER = {"truth": truth_worker, "select": select_worker, "mine": mine_worker, "realeval": realeval_worker,
          "reproviso": reproviso_worker, "classic": classic_worker, "samemaps": samemaps_worker, "ablate": ablate_worker,
          "deflake": deflake_worker}

if __name__ == "__main__":
    if sys.argv[1] == "report-all":
        for r in REPOS:
            use(r)
            if os.path.isdir(RES):
                report()
        sys.exit(0)
    use(sys.argv[1])
    if sys.argv[2] == "worker":
        WORKER[sys.argv[3]](int(sys.argv[4]), int(sys.argv[5]))
    else:
        for s in ([k for k in STAGES if k not in ("retestmon", "tdad", "rescore", "reproviso", "samemaps", "ablate", "classic")]
                  if sys.argv[2] == "all" else sys.argv[2:]):
            log("==", s)
            STAGES[s]()
