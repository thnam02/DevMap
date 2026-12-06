"""B3 (user, 2026-12-06): agent regressions. SWE-bench leaderboard patches that broke tests passing before them; every
tool selects for the agent's patch, scored as B1b scores the reversed fix.

Template: b1b.run_instance, with the agent's patch as the change in place of the reversed fix. Same tools (ValueRTS at
proviso-v2.5.1 from the worktree, traditional, testmon, NameRTS, EkstaP, TDAD), same scoring code (b1.selections,
b1.score, b1.confirm, visible.annotate_new), same harness rules (pipeline.run_tests' retry-once rule, memory-kill
detection, collection errors for testmon, stored full selections).

Sample: results/swe/sample.json (181 instances, 449 cases), in its stored order: the non-sympy instances first, sympy
last (its suite limit 3600 s; every other repository 1800 s, as B1b). Each case's patch is read from
$PROVISO_WORK/swe/patches/<split>/<submission>/<instance>.diff (b3_patches.py; sample.json's own paths name the machine
that made the sample), and its sha256 checked against results/swe/b3_patches.json before use. No replacement cases
are drawn (user, 2026-12-06): the 449 stay as sampled; SWE-bench log artifacts are run and recorded as not reproduced
with that sub-reason (the one patch made only of install-step hunks is recorded without a run).

Per instance (the cases of one instance share all of this):
  - its SWE environment (shared with B1b), held under that environment's lock (swe_envlock.py) and only when no other
    process runs from it; the instance's base tree installed into it (editable, no dependencies), as B1b does;
  - the base tree: the base commit with SWE-bench's reference tests, committed with the base commit's date;
  - one plain run there, which defines the universe (b1.universe_at, "plain"); one map recording; one set-up per tool
    (testmon's recording, NameRTS's and EkstaP's set-up, TDAD's index; b1.prepare_assets).
Per case:
  - the agent's patch applied forward only (user, 2026-12-06): its edits to the reference test files are dropped, as
    SWE-bench resets those files before applying it; its hunks that are SWE-bench's own install-step edits of
    setup.py, tox.ini, setup.cfg or pyproject.toml for the repository and version (swe_install_edits.py, from
    SWE-bench's published specs) are removed; the row lists both; the rest is applied with `git apply`, then
    `git apply --3way` (a clean forward merge), never with `patch` and never in reverse; if it does not apply, the case
    is "patch does not apply" with the reason;
  - every tool selects; the whole suite runs once; a broken test is one in the universe that fails after the patch,
    confirmed by b1.confirm (3 reruns after the patch, 3 at the base; flaky ones removed and counted);
  - tests in test files the patch edits count as selected by every tool (as B1's scenario F);
  - a case whose patch does not apply, or that breaks no test here, stays a row with "reproduced": false and the
    reason, never dropped; one that breaks no test here gets a sub-reason: "SWE-bench log artifact" when the sample's
    broken tests are explained by a reversed install-step hunk (results/swe/install_edits.json: SWE-bench's apply
    chain reverses a hunk that takes -rA out of tox.ini, and every pass-to-pass test of each sample-broken test's file
    failed), otherwise "other".
Adjustments for other tools as B1b (results/TOOL_ADJUSTMENTS.md):
  - testmon on pylint 2.8 to 2.11: `-m ""` after setup.cfg's `-m "not acceptance"` (testmon deactivates its selection
    whenever -m is used); the selection is cut to the universe, as every tool's;
  - testmon's database is recorded at the instance's base with that base installed, and selects with the same install
    (B1b's pytest re-record rule holds by construction);
  - NameRTS and EkstaP: their test-file lists leave out files that fail to collect at the base and files the project's
    own configuration excludes (b1.py, cfg_excluded.py);
  - pylint 3.0 instances: not runnable on Python 3.12 here (b1b._PYLINT30); rows marked, no run.
The inclusion rule is B1b's (b1b.inclusion, per instance).

Lane rules (user, 2026-12-06), applied between cases:
  - pause between cases while MemAvailable is below 5 GB; resume when it is above 7 GB (user, 2026-12-06: MemAvailable,
    as the side lanes' guard, so reclaimable page cache does not count as used); a pause of more than 30 minutes stops
    B3 (overnight/b3.stopped, with the reason);
  - a kill for memory in another lane (memory.events oom_kill of b1, b1x, b1h, b1h-chk or a side unit) stops B3;
  - a case during which the kernel killed a process of B3's own unit for memory is never recorded as a result: it is
    logged in killed.jsonl and retried once, after the other cases; killed twice, it stays in killed.jsonl only;
  - overnight/b3.pause pauses between cases while it exists; overnight/b3.stop ends the run between cases.
Lane rules (user, 2026-12-06, the lane's go):
  - order: every non-sympy case first, in the sample's stored order, grouped by instance (one set-up per instance);
    sympy last, as a fixed-order subset: its instances in the sample's stored (seeded) order (SYMPY_ORDER.json, written
    by `b3.py sympy-order` before any sympy case ran), run until B3_DEADLINE (2026-12-18T00:00:00Z), then stopped at an
    instance boundary (no new instance starts after the deadline; the one in progress finishes); no instance skipped
    or reordered by result; $B3_OUT/cutoff.json records the cut-off; the report gives how many sympy cases ran;
  - workers: `b3.py run I` is worker I (rows.wI.jsonl). A worker takes an instance only when no other live worker
    claims it ($B3_OUT/claims/) and it can take that instance's SWE environment lock at once: a second worker always
    works on a different SWE environment from the first; an instance whose environment is busy is taken later in the
    same pass (non-sympy) or waited for (sympy, so the order holds).

Usage (from the v2.5.1 worktree, with the lane's environment; see ~/proviso-logs/bin/b3_run.sh):
  python research/v2/b3.py run                  # rows in $B3_OUT/rows.w0.jsonl (default results/b3)
  python research/v2/b3.py list                 # the cases in run order
  python research/v2/b3.py selftest INSTANCE    # a B1b instance with its reversed fix as the patch, against B1b's row
  python research/v2/b3.py report               # $B3_OUT/report.md
Env: B3_OUT, B3_ONLY (case ids, comma-separated), B3_TIMING_NOTE, PROVISO_TEST_TIMEOUT (a run takes only the cases of
the repositories whose limit is the run's), PROVISO_WORKERS (recording processes)."""
from __future__ import annotations

import collections
import fcntl
import glob
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import b1b  # noqa: E402
import pipeline as PL  # noqa: E402
import swe_eval as E  # noqa: E402
import swe_probe as P  # noqa: E402
import swe_envlock  # noqa: E402
import swe_install_edits as IE  # noqa: E402

RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
OUT = os.environ.get("B3_OUT") or os.path.join(RES, "b3")
SAMPLE = os.path.join(RES, "swe", "sample.json")
MANIFEST = os.path.join(RES, "swe", "b3_patches.json")
OV = os.path.join(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"), "overnight")
B3_FORMAT = 2   # 2: forward-only patch rule, install-step hunks removed, not_reproduced_sub
SUITE_LIMIT = {"sympy__sympy": 3600}
DEFAULT_LIMIT = 1800
NOT_RUNNABLE = {("pylint-dev__pylint", "3.0"): b1b._PYLINT30}
TESTMON_M = {("pylint-dev__pylint", v) for v in ("2.8", "2.9", "2.10", "2.11")}
PAUSE_BELOW_AVAIL_MB, RESUME_ABOVE_AVAIL_MB, PAUSE_LIMIT_S = 5 * 1024, 7 * 1024, 1800   # MemAvailable (user, 2026-12-06)
OTHER_UNITS = ["b1", "b1x", "b1h", "b1h-chk"]
TOOLS = ["run_all", "proviso", "traditional", "testmon", "namerts", "ekstap", "tdad"]


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def say(msg):   # a line in overnight.log, as the other lanes write theirs
    log(msg)
    try:
        with open(os.path.expanduser("~/proviso-logs/overnight.log"), "a") as fh:
            fh.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}\n")
    except OSError:
        pass


# --------------------------------------------------------------------------------------------- cases

def cases(limit=None):
    """[(instance dict, [case dicts])] in run order: non-sympy instances in the sample's stored order, then sympy."""
    s = json.load(open(SAMPLE))["instances"]
    man = {(r["instance"], r["split"], r["submission"]): r for r in json.load(open(MANIFEST))["rows"]}
    out = []
    for x in [x for x in s if x["repo"] != "sympy__sympy"] + [x for x in s if x["repo"] == "sympy__sympy"]:
        lim = SUITE_LIMIT.get(x["repo"], DEFAULT_LIMIT)
        if limit is not None and lim != limit:
            continue
        cs = []
        for k, c in enumerate(x["cases"]):
            m = man.get((x["instance"], c["split"], c["submission"])) or {}
            cs.append({**c, "id": f"{x['instance']}::{c['split']}/{c['submission']}", "k": k,
                       "path": os.path.join(P.WORK, "patches", c["split"], c["submission"], x["instance"] + ".diff"),
                       "sha256": m.get("sha256"), "manifest_status": m.get("status")})
        out.append((x, cs))
    return out


def patch_text(c):
    if not c.get("sha256"):
        raise RuntimeError(f"no sha256 for this case in b3_patches.json (status {c.get('manifest_status')})")
    data = open(c["path"], "rb").read()
    h = hashlib.sha256(data).hexdigest()
    if h != c["sha256"]:
        raise RuntimeError(f"patch sha256 {h[:16]} differs from b3_patches.json's {c['sha256'][:16]}")
    return data.decode("utf-8", errors="surrogateescape")


# --------------------------------------------------------------------------------------------- memory and steps

def _own_cgroup():
    try:
        rel = [l.split("::", 1)[1].strip() for l in open("/proc/self/cgroup") if l.startswith("0::")][0]
        return "/sys/fs/cgroup" + rel
    except (OSError, IndexError):
        return None


def _read_int(path, default=0):
    try:
        return int(open(path).read().split()[0])
    except (OSError, ValueError, IndexError):
        return default


def _mem_counters(cg):
    """(user, 2026-12-06) this unit's swap-ins, major faults and memory stall totals (memory.stat, memory.pressure)."""
    out = {"pswpin": 0, "pgmajfault": 0, "some_us": 0, "full_us": 0}
    try:
        for line in open(os.path.join(cg, "memory.stat")):
            k, v = line.split()
            if k in ("pswpin", "pgmajfault"):
                out[k] = int(v)
        for line in open(os.path.join(cg, "memory.pressure")):
            k, *kv = line.split()
            out[k + "_us"] = int(dict(x.split("=") for x in kv)["total"])
    except (OSError, TypeError, ValueError, KeyError):
        return None
    return out


def _mem_delta(a, b):
    return {k: b[k] - a[k] for k in a} if a and b else None


def _oom_count(cg):
    try:
        for line in open(os.path.join(cg, "memory.events")):
            if line.startswith("oom_kill "):
                return int(line.split()[1])
    except (OSError, TypeError):
        pass
    return 0


class Steps:
    """Wall time and peak memory per step, sampled every second: PSS of this process and every process below it
    (b1._tree_pss_mb) and the unit's cgroup memory.current (page cache included, what MemoryMax counts)."""

    def __init__(self):
        self.cg = _own_cgroup()
        self.active, self.data, self.on = {}, {}, True
        self.lock = threading.Lock()
        threading.Thread(target=self._run, daemon=True).start()

    def _sample(self):
        pss = b1._tree_pss_mb(os.getpid())
        cgm = _read_int(os.path.join(self.cg, "memory.current")) // 1048576 if self.cg else 0
        return pss, cgm

    def _run(self):
        while self.on:
            if self.active:
                pss, cgm = self._sample()
                with self.lock:
                    for k in self.active:
                        d = self.data[k]
                        d["pss_peak_mb"] = max(d["pss_peak_mb"], pss)
                        d["cgroup_peak_mb"] = max(d["cgroup_peak_mb"], cgm)
            time.sleep(1)

    def begin(self, name):
        pss, cgm = self._sample()
        with self.lock:
            d = self.data.setdefault(name, {"s": 0.0, "calls": 0, "pss_peak_mb": 0, "cgroup_peak_mb": 0})
            d["pss_peak_mb"], d["cgroup_peak_mb"] = max(d["pss_peak_mb"], pss), max(d["cgroup_peak_mb"], cgm)
            self.active[name] = self.active.get(name, 0) + 1
        return time.time()

    def end(self, name, t0):
        with self.lock:
            d = self.data[name]
            d["s"] = round(d["s"] + time.time() - t0, 1)
            d["calls"] += 1
            self.active[name] -= 1
            if not self.active[name]:
                del self.active[name]

    def take(self):
        with self.lock:
            out, self.data = self.data, {}
        return out

    def step(self, name):
        st = self

        class _C:
            def __enter__(self):
                self.t = st.begin(name)

            def __exit__(self, *a):
                st.end(name, self.t)
        return _C()


STEPS = None
META = {}


def _wrap(mod, attr, label):
    f = getattr(mod, attr)
    if getattr(f, "_b3", False):
        return

    def g(*a, **kw):
        name = label(*a) if callable(label) else label
        t = STEPS.begin(name)
        try:
            return f(*a, **kw)
        finally:
            STEPS.end(name, t)
    g._b3 = True
    setattr(mod, attr, g)


def instrument():
    """Per-step timing and memory around each tool's set-up and selection (the functions b1 calls)."""
    global STEPS
    STEPS = STEPS or Steps()
    _wrap(PL, "testmon", "testmon set-up (recording)")
    _wrap(PL, "nrinit", "NameRTS set-up")
    _wrap(b1, "ekstap", lambda action, *a: "EkstaP set-up" if action == "init" else f"EkstaP {action}")
    _wrap(b1, "_proviso", lambda *a: "ValueRTS select" if len(a) < 4 or a[3] is None else "ValueRTS ablation select")
    _wrap(PL, "_traditional_selection", "traditional select")
    _wrap(PL, "testmon_select", "testmon select")
    _wrap(PL, "namerts", lambda action, *a: "NameRTS select" if action == "select" else f"NameRTS {action}")
    try:
        import tdad_select as T
        _wrap(T, "index", "TDAD index")
        _wrap(T, "select", "TDAD select")
    except ImportError:
        pass


# --------------------------------------------------------------------------------------------- guard

def mem_available_mb():
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) // 1024
    return 0


def lanes_mb():
    base = f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service"
    return sum(_read_int(os.path.join(base, s, "memory.current")) for s in ("app.slice", "app-side.slice")) // 1048576


def _unit_cg(u):
    return f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service/app.slice/{u}.service"


def other_ooms():
    """{unit: (invocation id, oom_kill count)} for the other lanes' units and the side units."""
    out = {}
    units = list(OTHER_UNITS)
    side = f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service/app-side.slice"
    units += [("side", os.path.join(side, d)) for d in (os.listdir(side) if os.path.isdir(side) else [])
              if d.endswith(".service")]
    for u in units:
        name, cg = (u if isinstance(u, tuple) else (u, _unit_cg(u)))
        if not os.path.isdir(cg):
            continue
        uname = os.path.basename(cg)[:-8]
        inv = subprocess.run(["systemctl", "--user", "show", uname, "-p", "InvocationID", "--value"],
                             capture_output=True, text=True).stdout.strip()
        out[uname] = (inv, _oom_count(cg))
    return out


class Guard:
    def __init__(self):
        self.pauses = 0
        self.base = other_ooms()
        self.paused_s = 0.0

    def new_kills(self):
        now, out = other_ooms(), []
        for u, (inv, n) in now.items():
            inv0, n0 = self.base.get(u, (None, 0))
            k = n - n0 if inv == inv0 else n
            if k > 0:
                out.append(f"{u}: {k} process(es) killed for memory")
        self.base.update({u: v for u, v in now.items()})
        return out

    def stop(self, why):
        with open(os.path.join(OV, "b3.stopped"), "w") as fh:
            fh.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {why}\n")
        say(f"B3 STOP: {why}; waiting for the user")

    def between_cases(self):
        """True to go on; False when B3 must stop (the reason is written)."""
        if os.path.exists(os.path.join(OV, "b3.stop")):
            say("B3: overnight/b3.stop found; the run ends between cases")
            return False
        kills = self.new_kills()
        if kills:
            self.stop("another lane lost processes to memory (" + "; ".join(kills) + ")")
            return False
        while os.path.exists(os.path.join(OV, "b3.pause")):
            time.sleep(30)
        av = mem_available_mb()
        if av < PAUSE_BELOW_AVAIL_MB:
            t = time.time()
            self.pauses += 1
            say(f"B3 GUARD: paused between cases, MemAvailable {av} MB (< {PAUSE_BELOW_AVAIL_MB} MB; the lanes' "
                f"memory.current {lanes_mb()} MB with page cache)")
            while av <= RESUME_ABOVE_AVAIL_MB:
                if time.time() - t > PAUSE_LIMIT_S:
                    self.stop(f"the memory guard paused B3 for over {PAUSE_LIMIT_S // 60} minutes "
                              f"(MemAvailable {av} MB)")
                    return False
                time.sleep(20)
                av = mem_available_mb()
            self.paused_s += time.time() - t
            say(f"B3 GUARD: resumed after {round(time.time() - t)} s (MemAvailable {av} MB > {RESUME_ABOVE_AVAIL_MB} MB)")
            kills = self.new_kills()
            if kills:
                self.stop("another lane lost processes to memory (" + "; ".join(kills) + ")")
                return False
        return True


# --------------------------------------------------------------------------------------------- per instance

def configure(repo, version, py):
    """pipeline's project settings for this repository under B3's own work folder (b3-<repo>), as b1b.configure."""
    pkg, targets = E.LAYOUT[repo]
    name = f"b3-{repo}"
    PL.REPOS[name] = {"url": P.repo_clone(repo), "commit": None, "pkg": pkg, "targets": targets, "mutate": None,
                      "test_dirs": targets[0], "pythonpath": b1b.SRC_LAYOUT.get(repo, []), "pytest_args": [],
                      "before_test": "", "nr_repo": repo.split("__", 1)[1], "pip": []}
    PL.use(name)
    PL.PY = py
    b1._FP = None
    PL.CFG["testmon_extra"] = ["-m", ""] if (repo, version) in TESTMON_M else []


_orig_tm_args = PL._testmon_args


def _testmon_args(tree):   # testmon's recording and selection runs only (as heldout_b1.py's TESTMON_EXTRA)
    return _orig_tm_args(tree) + list(PL.CFG.get("testmon_extra") or [])


PL._testmon_args = _testmon_args


def base_tree(x, i, with_fix=False):
    """(tree, B, extra): the base commit + reference tests (+ the reference fix for the self-test), committed with the
    base commit's date in worker tree w<i>, installed (editable, no dependencies), as b1b.fixed_tree."""
    if with_fix:
        return b1b.fixed_tree(x, i)
    tree, f, inst = None, None, {}
    src = P.repo_clone(x["instance_id"].rsplit("-", 1)[0])
    P.ensure_commit(src, x["base_commit"])
    tree = os.path.join(PL.WORK, "trees", f"w{i}")
    if not os.path.isdir(os.path.join(tree, ".git")):
        os.makedirs(os.path.dirname(tree), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, tree], check=True)
    b1b.git(tree, "fetch", "-q", src, x["base_commit"], check=False)
    PL.plain_checkout(tree, x["base_commit"])
    b1b.git(tree, "checkout", "-q", "-f", x["base_commit"])
    b1b.git(tree, "clean", "-q", "-fdx", "-e", ".dc-engine")
    if x.get("test_patch"):
        tp = x["test_patch"]
        b1b.git(tree, "apply", "-", inp=tp if tp.endswith("\n") else tp + "\n")
    b1b.git(tree, "add", "-A")
    when = b1b.git(tree, "log", "-1", "--format=%cI", x["base_commit"]).strip()
    os.environ.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
    try:
        b1b.git(tree, "commit", "-q", "--allow-empty", "-m", f"{x['instance_id']}: base with the reference tests")
    finally:
        os.environ.pop("GIT_AUTHOR_DATE", None)
        os.environ.pop("GIT_COMMITTER_DATE", None)
    f = b1b.git(tree, "rev-parse", "HEAD").strip()
    with STEPS.step("install"):
        r = P.run(["uv", "pip", "install", "-q", "--python", PL.PY, "--no-deps", "-e", tree], timeout=1800)
    b1b.keep_generated(tree)
    if r.returncode:
        if b1b.OLD_BUILD in r.stderr:
            return tree, f, {"install": "skipped", "install_why": b1b.OLD_BUILD_WHY}
        raise RuntimeError("install: " + r.stderr[-300:])
    return tree, f, inst


def setup_instance(x, i, with_fix=False):
    """The instance's shared state, or {"status": ..., "why": ...} when it cannot run (every case gets that row)."""
    d = os.path.join(PL.WORK, "b3", x["instance_id"])
    os.makedirs(d, exist_ok=True)
    tree, f, inst = base_tree(x, i, with_fix)
    if not any(os.path.exists(os.path.join(tree, t_)) for t_ in PL.CFG["targets"]):
        alt = os.path.join(PL.CFG["pkg"], "tests")
        if os.path.isdir(os.path.join(tree, alt)):
            PL.CFG["targets"] = [alt]
            PL.CFG["test_dirs"] = alt
    if inst:
        err = b1b.importable(tree, PL.CFG["pkg"])
        if err:
            return {"status": "skip", "why": f"{b1b.OLD_BUILD_WHY}; without install: {err}", **inst}
    t = time.time()
    with STEPS.step("plain run (base)"):
        base = PL.run_tests(tree, os.path.join(d, "base_outcomes.json"))
    base_s = round(time.time() - t, 1)
    retried = PL.LAST_RETRY[0]
    if retried:
        base_s = round(base_s - retried["first"]["secs"], 1)
    if not base:
        tail = PL.LAST_NO_OUTCOMES[0] or {}
        return {"status": "skip", "why": (f"{b1b.OLD_BUILD_WHY}; without install the tests do not collect" if inst else
                                          "the suite produced no outcomes at the base") +
                (f" (exit {tail.get('rc')})" if tail else ""), "plain_run_tail": tail.get("tail"), **inst}
    if inst:
        inst.update(b1b.collection(tree, base, [], x.get("test_patch") or ""))
        if inst["collect_error_files"] * 2 > inst["test_files_seen"]:
            return {"status": "skip", "why": f"{b1b.OLD_BUILD_WHY}; without install {inst['collect_error_files']} of "
                                             f"{inst['test_files_seen']} test files fail to collect", **inst}
    plain = {k: tt for k, (ok_, tt) in base.items()}
    base_fail = PL.failing(base)
    t = time.time()
    with STEPS.step("recording (ValueRTS map)"):
        cov = b1.covmap_at(tree, os.path.join(d, "covmap.json"), f)
    record_s = round(time.time() - t, 1)
    universe, missing = b1.universe_at(cov, base, base_fail, "plain")
    avail = b1.tools_available()
    # (2026-12-06) B1b's file-list adjustment for NameRTS and EkstaP (namerts_rerun.py, option a; TOOL_ADJUSTMENTS.md):
    # the test files that fail to collect at the base are left out of their test list (NAMERTS_EXCLUDE, read by
    # namerts_driver.py), because both run `xargs -a tests_to_run.txt pytest`, which stops the whole run at the first
    # file that fails to collect (e.g. sphinx's tests/test_util_inspect.py: `import _testcapi`, absent from this Python).
    # B1b applied it by rerunning the entries interrupted at collection; B3 applies it from the start, for the
    # instance's set-up and every case's selection. A file that collects at the base is never left out.
    excl = sorted(n for n, (ok_, _) in base.items() if "::" not in n and not ok_)
    if excl:
        os.environ["NAMERTS_EXCLUDE"] = ",".join(excl)
    else:
        os.environ.pop("NAMERTS_EXCLUDE", None)
    assets, asset_s = b1.prepare_assets(tree, f, i, d, avail, b1b.side_tree(tree, f))
    row = {**inst, "base_s": base_s, "base_tests": len(base), "base_failing": len(base_fail),
           "universe_def": "plain", "universe_map_missing": len(missing), "universe_map_missing_ids": missing[:20],
           "universe": len(universe), "universe_s": round(sum(plain.get(n, 0) for n in universe), 2),
           "record_s": record_s, **asset_s, "tools_available": avail, "base_commit_tree": f,
           "testmon_extra": PL.CFG.get("testmon_extra") or [],
           "tools_excluded_files": excl[:20], "tools_excluded_files_n": len(excl)}
    if retried:
        row["plain_run_retried"] = retried
    if PL.LAST_STALLS[0]:
        row["recorder_stalls"] = PL.LAST_STALLS[0]
        row["timing_unusable"] = "the recording stalled and was retried (recwatch): record_s not used for overhead"
    return {"status": "ok", "tree": tree, "f": f, "d": d, "cov": cov, "universe": universe, "missing": missing,
            "plain": plain, "base_fail": base_fail, "assets": assets, "row": row}


# --------------------------------------------------------------------------------------------- per case

def _paths(patch):
    return sorted(set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", patch)))


def apply_forward(tree, patch):
    """B3's patch rule (user, 2026-12-06): forward only. `git apply`, then `git apply --3way` (exit 0 only on a clean
    merge); no `patch --fuzz` fallback, so no hunk is ever taken as "previously applied" and reversed. Binary files are
    left out, as swe_eval.apply_patch does. A failure leaves the tree at HEAD and raises RuntimeError."""
    patch, binary = IE.drop_binary(patch)
    info = {"binary_files_dropped": binary} if binary else {}
    if not patch.strip():
        raise RuntimeError("the agent patch only adds binary files")
    if not patch.endswith("\n"):
        patch += "\n"
    errs = []
    for how, cmd in (("git apply", ["git", "-C", tree, "apply", "-"]),
                     ("git apply --3way", ["git", "-C", tree, "apply", "--3way", "-"])):
        r = subprocess.run(cmd, input=patch, capture_output=True, text=True)
        if not r.returncode:
            return {**info, "applied_with": how}
        errs.append(r.stderr.strip()[-150:])
        E.git(tree, "reset", "-q", "--hard")
        E.git(tree, "clean", "-q", "-fd", "-e", ".dc-engine", "-e", "*.egg-info")
    raise RuntimeError("agent patch does not apply: " + " | ".join(errs))


_IE_ROWS = None


def not_reproduced_sub(x, c):
    """("SWE-bench log artifact" | "other", why) for a case that breaks no test here."""
    global _IE_ROWS
    if _IE_ROWS is None:
        _IE_ROWS = {r["case"]: r for r in json.load(open(os.path.join(RES, "swe", "install_edits.json")))["cases"]}
    r = _IE_ROWS.get(f"{c['split']}/{c['submission']}/{x['instance_id']}")
    if r and r.get("artifact_candidate"):
        chains = [k for k, v in r["swebench_apply"].items() if isinstance(v, dict) and v.get("rA_removed")]
        return "SWE-bench log artifact", (
            f"SWE-bench's apply chain ({', '.join(chains)}) reverses the patch's install-step hunk of tox.ini, which "
            f"takes -rA out, and the sample's {r['sample_broken']} broken test(s) are every pass-to-pass test of their "
            f"files ({r['p2p_failed']} of {r['p2p']} failed): results/swe/install_edits.json")
    if r:
        return "other", "the patch edits a config file, but the sample's broken tests do not fit missing results"
    return "other", "the patch has no SWE-bench install-step edit"


def run_case(ctx, x, c, patch):
    """The case's scenario A, scored as B1b's scenario R. The tree is back at the base afterwards."""
    tree, f, cov, universe = ctx["tree"], ctx["f"], ctx["cov"], ctx["universe"]
    d = os.path.join(ctx["d"], re.sub(r"[^A-Za-z0-9_.-]+", "_", f"{c['split']}-{c['submission']}"))
    os.makedirs(d, exist_ok=True)
    tp_files = set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", x.get("test_patch") or ""))
    agent, dropped = E.without_files(patch, tp_files)
    out = {"dropped_reference_test_edits": dropped}
    if not agent.strip():
        return {**out, "reproduced": False,
                "not_reproduced_why": "the patch changes only the reference test files (SWE-bench resets those)"}

    def base_text(p_):
        p_ = os.path.join(tree, p_)
        return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
    agent, hunks = IE.strip(agent, x["instance_id"].rsplit("-", 1)[0], x.get("version") or "", base_text)
    out["swebench_install_edits_removed"] = [h for h in hunks if h["class"] != "own"]
    if not IE.has_change(agent):
        sub, sub_why = not_reproduced_sub(x, c)
        return {**out, "reproduced": False, "not_reproduced_why": "the patch has no change of its own once SWE-bench's "
                "install-step edits are removed (the tree would be the base)",
                "not_reproduced_sub": sub, "not_reproduced_sub_why": sub_why}
    try:
        with STEPS.step("apply patch"):
            how = apply_forward(tree, agent)
    except RuntimeError as e:
        b1.to_parent(tree, f)
        return {**out, "reproduced": False, "not_reproduced_why": f"the patch does not apply here: {str(e)[:300]}"}
    out.update(how)
    try:
        changed = _paths(agent)
        ref, ch = b1.affected(tree, cov, universe)

        def apply_to(t_):
            apply_forward(t_, agent)
        sets, extra = b1.selections(tree, cov, universe, ctx["assets"], f, apply_to, ch.files or changed)
        b1.add_missing(sets, ctx["missing"])
        raw = extra.pop("_raw", {})
        sel_ref = b1.save_selections(d, "A", raw)
        t = time.time()
        try:
            with STEPS.step("full run (ground truth)"):
                outc = PL.run_tests(tree, os.path.join(d, "A_outcomes.json"))
        except subprocess.TimeoutExpired:
            return {**out, "A": {"timeout": True, "changed": changed}, "reproduced": False,
                    "not_reproduced_why": "the suite timed out after the patch"}
        run_s = round(time.time() - t, 1)
        ok = PL.ok_filter(ctx["base_fail"])
        fails = sorted(n for n in PL.failing(outc) if ok(n))
        new = [n for n in fails if n not in universe and not ("::" not in n and n in b1._files(universe))]
        fails = [n for n in fails if n not in new]
        with STEPS.step("reruns (confirm, 3 after the patch and 3 at the base)"):
            conf, flaky_a, flaky_b = b1.confirm(tree, fails, f, None, "A", d)
        edited = [p_ for p_ in changed if E.I._is_test_path(p_) and p_.endswith(".py")]
        nodes = sorted(universe)
        sample_broken = {t_: sorted(E.resolve(t_, nodes, sorted(tp_files))) for t_ in c.get("broken") or []}
        A = {"changed": changed, "changed_src_py": len(ch.files), "new_source_files": len(ch.new_files),
             "edited_test_files": edited, "run_s": run_s, "outcomes": len(outc), "failing": conf, "flaky": flaky_a,
             "flaky_at_base": flaky_b, "new_tests_failing": len(new), "selections": sel_ref,
             "sample_broken": {t_: bool(set(v) & set(conf)) for t_, v in sample_broken.items()},
             "ref": {k: (None if v is None else len(v)) for k, v in ref.items()},
             "ref_files": {k: (None if v is None else len(b1._files(v))) for k, v in ref.items()},
             "tools": b1.score(sets, extra, universe, ctx["plain"], conf, ref, edited)}
        try:
            import visible
            visible.annotate_new(A, raw)
        except Exception as e:  # noqa: BLE001
            A["visible_rule"] = {"error": repr(e)[:300]}
        out["A"] = A
        out["reproduced"] = bool(conf)
        if not conf:
            out["not_reproduced_why"] = ("the patch breaks no test here" +
                                         (f" ({len(flaky_a)} failing test(s) were flaky)" if flaky_a else "") +
                                         (f" ({len(new)} failing test(s) are new, outside the universe)" if new else ""))
            out["not_reproduced_sub"], out["not_reproduced_sub_why"] = not_reproduced_sub(x, c)
        out["b3"] = summary(A, ctx["row"]["universe_s"], len(universe))
    finally:
        b1.to_parent(tree, f)
    return out


def summary(A, universe_s, universe_n):
    """Per tool: every broken test selected; at least one (the agent would see a failure); none; % of tests and of
    test time; end-to-end (selection + selected tests' time) / universe time, warm and cold (ValueRTS)."""
    truth = set(A.get("failing") or [])
    out = {}
    for t, v in (A.get("tools") or {}).items():
        if not isinstance(v, dict) or "selected" not in v or "error" in v or v.get("did_not_run"):
            continue
        missed = set(v.get("missed") or [])
        r = {"pct_tests": round(100 * v["selected"] / max(1, universe_n), 2),
             "pct_time": round(100 * v.get("time_share", 0), 2)}
        if truth:
            r.update(all_broken_selected=not missed, any_broken_selected=len(missed) < len(truth),
                     none_broken_selected=len(missed) >= len(truth))
        sel_s = v.get("selection_s") or 0
        r["e2e_pct"] = round(100 * (sel_s + v.get("test_s", 0)) / universe_s, 2) if universe_s else None
        if v.get("selection_cold_s") is not None:
            r["e2e_cold_pct"] = round(100 * (v["selection_cold_s"] + v.get("test_s", 0)) / universe_s, 2) \
                if universe_s else None
        out[t] = r
    return out


# --------------------------------------------------------------------------------------------- the run

def rows(path=None):
    out = {}
    for f in sorted(glob.glob(os.path.join(path or OUT, "rows.w*.jsonl"))):
        for line in open(f):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("b3_format") == B3_FORMAT:
                out[r["id"]] = r
    return out


def killed():
    p = os.path.join(OUT, "killed.jsonl")
    ks = collections.Counter()
    for line in open(p) if os.path.exists(p) else []:
        try:
            ks[json.loads(line)["id"]] += 1
        except (ValueError, KeyError):
            pass
    return ks


def _active_units():
    side = subprocess.run(["systemctl", "--user", "list-units", "--type=service", "--state=active", "--no-legend",
                           "side-*", "mc-*"], capture_output=True, text=True).stdout.split()
    return [u for u in OTHER_UNITS if subprocess.run(["systemctl", "--user", "is-active", "-q", u]).returncode == 0] +         [w[:-8] for w in side if w.endswith(".service")]


def _write(path, row):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a") as fh:
        fh.write(json.dumps(row) + "\n")


def _try_env(py):
    """swe_envlock.hold without waiting: the lock record, or None while another process holds the environment's lock or
    runs from it."""
    d = swe_envlock.env_of(py)
    if not d:
        return {}
    name = os.path.basename(d)
    if name in swe_envlock._held:
        return {"env": name, "lock_wait_s": 0.0, "busy_wait_s": 0.0}
    swe_envlock.release()
    os.makedirs(swe_envlock.LOCKS, exist_ok=True)
    fh = open(os.path.join(swe_envlock.LOCKS, name + ".lock"), "a")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        return None
    if swe_envlock.busy(py):
        fcntl.flock(fh, fcntl.LOCK_UN)
        fh.close()
        return None
    swe_envlock._held[name] = fh
    return {"env": name, "lock_wait_s": 0.0, "busy_wait_s": 0.0}


def _alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _claimed_by_other(inst, i):
    p = os.path.join(OUT, "claims", inst + ".json")
    try:
        c = json.load(open(p))
    except (OSError, ValueError):
        return False
    return c.get("worker") != i and _alive(c.get("pid", -1))


def _claim(inst, i):
    os.makedirs(os.path.join(OUT, "claims"), exist_ok=True)
    p = os.path.join(OUT, "claims", inst + ".json")
    json.dump({"worker": i, "pid": os.getpid(), "since": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
              open(p + ".new", "w"))
    os.replace(p + ".new", p)


def _unclaim(inst):
    try:
        os.remove(os.path.join(OUT, "claims", inst + ".json"))
    except OSError:
        pass


def _deadline():
    v = os.environ.get("B3_DEADLINE") or ""
    if not v:
        return None
    import calendar
    return calendar.timegm(time.strptime(v, "%Y-%m-%dT%H:%M:%SZ"))


def _cutoff(x, i):
    n_done = sum(1 for r_ in rows().values() if r_.get("repo") == x["repo"])
    json.dump({"deadline": os.environ.get("B3_DEADLINE"), "stopped_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "worker": i, "next_instance": x["instance"], "repo_rows_so_far": n_done,
               "why": "cut-off by time at an instance boundary (user, 2026-12-06)"},
              open(os.path.join(OUT, f"cutoff.w{i}.json"), "w"), indent=1)
    say(f"B3: the deadline {os.environ.get('B3_DEADLINE')} has passed; worker {i} stops at an instance boundary "
        f"before {x['instance']} ({n_done} {x['repo']} rows)")
    return 0


def sympy_order():
    """SYMPY_ORDER.json: sympy's instances and cases in the order the lane runs them (the sample's stored, seeded
    order), fixed before any sympy case runs (user, 2026-12-06)."""
    xs = [(x, cs) for x, cs in cases(SUITE_LIMIT["sympy__sympy"])]
    out = {"rule": "sympy instances in the sample's stored (seeded) order; run until B3_DEADLINE 2026-12-18T00:00:00Z, "
                   "then stopped at an instance boundary; no instance skipped or reordered by result (user, 2026-12-06)",
           "deadline": "2026-12-18T00:00:00Z", "instances": len(xs), "cases": sum(len(cs) for _, cs in xs),
           "order": [{"rank": k, "instance": x["instance"], "version": x["version"], "cases": [c["id"] for c in cs]}
                     for k, (x, cs) in enumerate(xs)]}
    p = os.path.join(RES, "b3", "SYMPY_ORDER.json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(out, open(p, "w"), indent=1)
    print(p, out["instances"], "instances", out["cases"], "cases")


def run(i=0):
    instrument()
    os.makedirs(OUT, exist_ok=True)
    only = set(filter(None, os.environ.get("B3_ONLY", "").split(",")))
    limit = int(os.environ.get("PROVISO_TEST_TIMEOUT", str(DEFAULT_LIMIT)))
    envs = b1b.envs_ok()
    guard = Guard()
    note = os.environ.get("B3_TIMING_NOTE")
    inprog = os.path.join(OUT, "inprogress.json" if i == 0 else f"inprogress.w{i}.json")
    deadline = _deadline()
    strict = deadline is not None   # sympy: the order holds (wait for a busy environment, never take a later instance)
    if os.path.exists(inprog):   # the worker ended during a case (its unit was killed or stopped): not a result
        ip = json.load(open(inprog))
        _write(os.path.join(OUT, "killed.jsonl"), {**ip, "why": "the worker ended during the case (lane: "
                                                   f"{os.environ.get('B3_LAST_RESULT', '?')})", "logged": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
        os.remove(inprog)
    import pairclean as PC
    tmp = PC.lane_tmpdir(f"b3-w{i}")
    global META
    META = P.load_instances()
    plan = [(x, cs) for x, cs in cases(limit) if not only or any(c["id"] in only for c in cs)]
    retry = []
    for attempt in (1, 2):
      todo = plan   # attempt 2: every case killed once (in this run or by a worker that died) and not yet done
      while todo:
        deferred = []
        for x, cs in todo:
            done, ks = rows(), killed()
            cs = [c for c in cs if (not only or c["id"] in only) and c["id"] not in done
                  and ks[c["id"]] < attempt and ks[c["id"]] < 2]
            if not cs or _claimed_by_other(x["instance"], i):
                continue
            if deadline is not None and time.time() >= deadline:
                return _cutoff(x, i)
            if not guard.between_cases():
                return 3
            repo, ver = x["repo"], x["version"]
            meta = META[x["instance"]]
            common = {"instance": x["instance"], "repo": repo, "version": ver, "suite_limit_s": limit,
                      "format": PL.ROW_FORMAT, "b3_format": B3_FORMAT, "proviso": b1.proviso_version()}
            if (repo, ver) in NOT_RUNNABLE:
                for c in cs:
                    _write(os.path.join(OUT, f"rows.w{i}.jsonl"),
                           {"id": c["id"], **common, "split": c["split"], "submission": c["submission"],
                            "status": "not_runnable", "why": NOT_RUNNABLE[(repo, ver)], "reproduced": False})
                log(x["instance"], "not runnable:", len(cs), "case(s)")
                continue
            if (repo, ver) not in envs:
                for c in cs:
                    _write(os.path.join(OUT, f"rows.w{i}.jsonl"),
                           {"id": c["id"], **common, "split": c["split"], "submission": c["submission"],
                            "status": "skip", "why": "no working SWE environment for this version", "reproduced": False})
                continue
            py = envs[(repo, ver)]
            if strict:
                lk = swe_envlock.hold(py, wait_busy=True, log=log)
                if time.time() >= deadline:
                    swe_envlock.release()
                    return _cutoff(x, i)
            else:
                lk = _try_env(py)
                if lk is None:   # another worker or process uses this environment: take the instance later
                    log(x["instance"], "its SWE environment is busy; taken later in this pass")
                    deferred.append((x, cs))
                    continue
            if _claimed_by_other(x["instance"], i):
                swe_envlock.release()
                continue
            _claim(x["instance"], i)
            configure(repo, ver, py)
            STEPS.take()
            t_inst, at_start = time.time(), _active_units()
            cg = _own_cgroup()
            ooms0, since0 = _oom_count(cg), time.time()
            mc_inst0 = _mem_counters(cg)
            json.dump({"id": cs[0]["id"], "instance": x["instance"], "step": "instance set-up", "attempt": attempt,
                       "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(inprog, "w"))
            try:
                ctx = setup_instance(meta, i)
            except Exception as e:  # noqa: BLE001
                ctx = {"status": "error", "error": repr(e)[:500]}
            inst_steps = STEPS.take()
            inst_s = round(time.time() - t_inst, 1)
            mc_inst = _mem_delta(mc_inst0, _mem_counters(cg))
            if _oom_count(cg) > ooms0:
                for c in cs:
                    _write(os.path.join(OUT, "killed.jsonl"), {"id": c["id"], "instance": x["instance"],
                           "step": "instance set-up", "attempt": attempt, "kills": PL.oom_kills(since0)[:3],
                           "logged": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
                say(f"B3: {x['instance']} killed for memory during its set-up (attempt {attempt}); retried once later")
                retry.append((x, cs))
                os.remove(inprog)
                swe_envlock.release()
                _unclaim(x["instance"])
                continue
            if ctx.get("status") != "ok":
                for c in cs:
                    _write(os.path.join(OUT, f"rows.w{i}.jsonl"),
                           {"id": c["id"], **common, "split": c["split"], "submission": c["submission"], "reproduced": False,
                            **{k: v for k, v in ctx.items()}, "instance_steps": inst_steps, "env_lock": lk})
                log(x["instance"], ctx.get("status"), ctx.get("why") or ctx.get("error"))
                os.remove(inprog)
                swe_envlock.release()
                _unclaim(x["instance"])
                continue
            irow = ctx["row"]
            for k, c in enumerate(cs):
                if k and not guard.between_cases():
                    os.remove(inprog)
                    return 3
                json.dump({"id": c["id"], "instance": x["instance"], "step": "case", "attempt": attempt,
                           "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(inprog, "w"))
                t, ooms, since = time.time(), _oom_count(cg), time.time()
                mc_case0 = _mem_counters(cg)
                start_units = _active_units()
                try:
                    r = run_case(ctx, meta, c, patch_text(c))
                    status = "ok"
                except Exception as e:  # noqa: BLE001
                    r, status = {"error": repr(e)[:500], "reproduced": False}, "error"
                    try:
                        b1.to_parent(ctx["tree"], ctx["f"])
                    except Exception:  # noqa: BLE001
                        pass
                steps = STEPS.take()
                if _oom_count(cg) > ooms:
                    _write(os.path.join(OUT, "killed.jsonl"), {"id": c["id"], "instance": x["instance"], "step": "case",
                           "attempt": attempt, "kills": PL.oom_kills(since)[:3], "steps": steps,
                           "logged": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})
                    say(f"B3: case {c['id']} killed for memory (attempt {attempt}); "
                        + ("retried once later" if attempt == 1 else "not retried again"))
                    if attempt == 1 and (x, cs) not in retry:
                        retry.append((x, cs))
                    continue
                row = {"id": c["id"], **common, "split": c["split"], "submission": c["submission"],
                       "status": status, **irow, **r, "first_case_of_instance": k == 0,
                       "instance_steps": inst_steps, "instance_setup_s": inst_s, "steps": steps,
                       "secs": round(time.time() - t, 1), "env": b1.fingerprint(),
                       "env_deps": b1b.deps_fingerprint(PL.PY, repo), "env_lock": lk,
                       "unit_peak_mb": _read_int(os.path.join(cg, "memory.peak")) // 1048576 if cg else None,
                       "attempt": attempt}
                # (user, 2026-12-06) memory-pressure marking: this unit's change in swap-ins, major faults and stall time
                # over the case (and the instance's set-up on its first case); flagged by mempressure.flag's rule
                mc = {"case": _mem_delta(mc_case0, _mem_counters(cg))}
                if k == 0:
                    mc["instance_setup"] = mc_inst
                parts = [v for v in mc.values() if v]
                if parts:
                    import mempressure
                    tot = {kk: sum(v[kk] for v in parts) for kk in parts[0]}
                    mc["under_memory_pressure"], mc["why"] = mempressure.flag(
                        tot, row["secs"] + (inst_s if k == 0 else 0))
                row["mem_pressure"] = mc
                row["inclusion"] = b1b.inclusion(row)
                if note:
                    row["timing_note_beside"] = (f"{note}; units active at the case's start: {', '.join(start_units) or 'none'}, "
                                                 f"at its end: {', '.join(_active_units()) or 'none'}")
                _write(os.path.join(OUT, f"rows.w{i}.jsonl"), row)
                pv = ((row.get("A") or {}).get("tools") or {}).get("proviso") or {}
                log(c["id"], status, row.get("not_reproduced_why") or row.get("error") or
                    f"broken {len((row.get('A') or {}).get('failing') or [])}; ValueRTS {pv.get('selected')}/"
                    f"{row.get('universe')} missed {len(pv.get('missed') or [])}", f"({row['secs']} s)")
            os.remove(inprog) if os.path.exists(inprog) else None
            swe_envlock.release()
            _unclaim(x["instance"])
            try:
                PC.clean(tmp, glob.glob(os.path.join(PL.WORK, "trees", f"*-w{i}")) if PL.WORK else [])
            except Exception:  # noqa: BLE001
                pass
        if deferred and len(deferred) == len(todo):
            time.sleep(60)   # every instance left waits for a busy environment
        todo = deferred
    log(f"B3 run done (guard pauses {guard.pauses}, {round(guard.paused_s)} s)")
    return 0


# --------------------------------------------------------------------------------------------- self-test

def selftest(iid):
    """A B1b instance run through B3's own per-instance and per-case code, with its reversed reference fix as the
    "agent patch" on the fixed version F (B1b's base): the row must equal B1b's (universe, failing tests, selections)."""
    instrument()
    out = os.path.join(OUT, "selftest")
    os.makedirs(out, exist_ok=True)
    x = P.load_instances()[iid]
    repo = iid.rsplit("-", 1)[0]
    py = b1b.envs_ok()[(repo, x["version"])]
    lk = swe_envlock.hold(py, wait_busy=True, log=log)
    configure(repo, x["version"], py)
    t = time.time()
    ctx = setup_instance(x, 0, with_fix=True)
    if ctx.get("status") != "ok":
        sys.exit(f"self-test instance did not set up: {ctx}")
    fix = b1b.source_part(x["patch"])
    b1b.reverse(ctx["tree"], ctx["f"], fix)
    patch = b1b.git(ctx["tree"], "diff")
    b1.to_parent(ctx["tree"], ctx["f"])
    c = {"id": f"{iid}::selftest/reversed-fix", "split": "selftest", "submission": "reversed-fix", "broken": []}
    r = run_case(ctx, {**x, "test_patch": ""}, c, patch)
    row = {"id": c["id"], "instance": iid, "repo": repo, **ctx["row"], **r, "secs": round(time.time() - t, 1),
           "steps": STEPS.take(), "proviso": b1.proviso_version(), "env_lock": lk}
    json.dump(row, open(os.path.join(out, f"{iid}.json"), "w"), indent=1)
    swe_envlock.release()
    compare(iid, row, out)


def _b1b_row(iid):
    best = None
    for f in sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))):
        for line in open(f):
            if f'"{iid}"' in line:
                r = json.loads(line)
                if r.get("id") == iid:
                    best = r
    return best


def compare(iid, row, out):
    b = _b1b_row(iid) or {}
    repo = iid.rsplit("-", 1)[0]
    W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
    bsel_p = os.path.join(W, f"b1b-{repo}", "b1b", iid, "R_selections.json")
    bsel = json.load(open(bsel_p)) if os.path.exists(bsel_p) else {}
    a_sel_p = os.path.join(PL.WORK, "b3", iid, "selftest-reversed-fix", "A_selections.json")
    asel = json.load(open(a_sel_p)) if os.path.exists(a_sel_p) else {}
    v25 = {}
    for f in glob.glob(os.path.join(RES, "b1b", "valuerts-v2.5.1", "**", "*.jsonl"), recursive=True):
        for line in open(f):
            if f'"{iid}"' in line:
                try:
                    v25 = json.loads(line)
                except ValueError:
                    pass
    A, R = row.get("A") or {}, b.get("R") or {}
    lines = [f"# B3 runner self-test: {iid}", "",
             f"B3's runner (`research/v2/b3.py selftest`) on B1b instance {iid}, with its reversed reference fix as the "
             "\"agent patch\" on the fixed version F (B1b's base), against B1b's stored row "
             f"(results/b1b rows, Proviso {(b.get('proviso') or {}).get('version')} "
             f"{(b.get('proviso') or {}).get('commit', '')[:7]}, format {b.get('format')}). B3 runs Proviso "
             f"{(row.get('proviso') or {}).get('version')} {(row.get('proviso') or {}).get('commit', '')[:7]}.", "",
             "| Field | B1b | B3 runner | Equal |", "|---|---|---|---|"]

    def ln(name, x_, y_):
        lines.append(f"| {name} | {x_} | {y_} | {'yes' if x_ == y_ else '**no**'} |")
    for k in ("base_tests", "base_failing", "universe_def", "universe", "universe_map_missing"):
        ln(k, b.get(k), row.get(k))
    ln("failing after the change (confirmed)", sorted(R.get("failing") or []), sorted(A.get("failing") or []))
    ln("flaky after the change", len(R.get("flaky") or []), len(A.get("flaky") or []))
    ln("changed files", sorted(R.get("changed") or []), sorted(A.get("changed") or []))
    for t in TOOLS:
        bt, at = (R.get("tools") or {}).get(t) or {}, (A.get("tools") or {}).get(t) or {}
        bv = bt.get("selected") if "error" not in bt else "error: " + str(bt["error"])[:80]
        av = at.get("selected") if "error" not in at else "error: " + str(at["error"])[:80]
        ln(f"{t}: selected", bv, av)
        ln(f"{t}: missed", sorted(bt.get("missed") or []), sorted(at.get("missed") or []))
        if t in bsel or t in asel:
            bs, as_ = bsel.get(t), asel.get(t)
            same = (bs is None and as_ is None) or (bs is not None and as_ is not None and sorted(bs) == sorted(as_))
            diff = "" if same or bs is None or as_ is None else \
                f" ({len(set(bs) - set(as_))} only in B1b, {len(set(as_) - set(bs))} only in B3)"
            lines.append(f"| {t}: full selection (side files) | {'none' if bs is None else len(bs)} | "
                         f"{'none' if as_ is None else len(as_)}{diff} | {'yes' if same else '**no**'} |")
    if v25:
        vt = ((v25.get("R") or {}).get("tools") or {}).get("proviso") or {}
        at = (A.get("tools") or {}).get("proviso") or {}
        lines += ["", f"ValueRTS against B1b's v2.5.1 ValueRTS-only redo row: selected {vt.get('selected')} vs "
                      f"{at.get('selected')}, missed {len(vt.get('missed') or [])} vs {len(at.get('missed') or [])}."]
    else:
        lines += ["", "No B1b v2.5.1 ValueRTS-only redo row found for this instance."]
    lines += ["", "Steps (B3 runner): " + "; ".join(f"{k} {v['s']} s, PSS {v['pss_peak_mb']} MB, cgroup "
                                                   f"{v['cgroup_peak_mb']} MB" for k, v in (row.get("steps") or {}).items()), ""]
    open(os.path.join(out, f"SELFTEST_{iid}.md"), "w").write("\n".join(lines))
    print("\n".join(lines))


# --------------------------------------------------------------------------------------------- report

def per_repo_table(rs):
    """Per repository (user, 2026-12-06): sampled, SWE-bench log artifacts, not reproduced for other reasons, not
    runnable, reproduced; with each repository's share of the sample and of the reproduced cases."""
    sampled = collections.Counter()
    for x, cs in cases():
        sampled[x["repo"]] += len(cs)
    by = collections.defaultdict(collections.Counter)
    for r in rs:
        c = by[r.get("repo") or r["id"].split("::")[0].rsplit("-", 1)[0]]
        st = r.get("status")
        if st == "not_runnable":
            c["not runnable"] += 1
        elif st == "ok" and r.get("reproduced"):
            c["reproduced"] += 1
            c["included"] += bool((r.get("inclusion") or {}).get("included"))
        elif st == "ok" and r.get("not_reproduced_sub") == "SWE-bench log artifact":
            c["artifact"] += 1
        elif st == "ok":
            c["other"] += 1
        else:
            c["skip or error"] += 1
    done_ids = set(r["id"] for r in rs)
    ks = killed()
    for x, cs in cases():
        for c_ in cs:
            if c_["id"] not in done_ids and ks[c_["id"]] >= 2:
                by[x["repo"]]["killed for memory"] += 1
    n, nrep = sum(sampled.values()), sum(c["reproduced"] for c in by.values())
    pct = lambda a, b: f"{100 * a / b:.1f}%" if b else "n/a"
    L = ["", "## Per repository", "",
         "No replacement cases are drawn: the 449 stay as sampled. *Artifact*: breaks no test here, and the sample's "
         "broken tests are explained by SWE-bench reversing its own install-step hunk (results/swe/INSTALL_EDITS.md).",
         "", "| repository | sampled | artifacts | not reproduced, other | not runnable | reproduced (included) | "
         "skip/error/killed | not yet run | reproduced / sampled | share of sample | share of reproduced |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    tot = collections.Counter()
    for repo in sorted(sampled, key=lambda k: -sampled[k]):
        c = by[repo]
        other = c["skip or error"] + c["killed for memory"]
        pend = sampled[repo] - sum(c[k] for k in ("not runnable", "reproduced", "artifact", "other")) - other
        tot.update(c)
        tot["pending"] += pend
        L.append(f"| {repo} | {sampled[repo]} | {c['artifact']} | {c['other']} | {c['not runnable']} | "
                 f"{c['reproduced']} ({c['included']}) | {other} | {pend} | {pct(c['reproduced'], sampled[repo])} | "
                 f"{pct(sampled[repo], n)} | {pct(c['reproduced'], nrep)} |")
    L.append(f"| **all** | {n} | {tot['artifact']} | {tot['other']} | {tot['not runnable']} | {tot['reproduced']} "
             f"({tot['included']}) | {tot['skip or error'] + tot['killed for memory']} | {tot['pending']} | "
             f"{pct(tot['reproduced'], n)} | 100% | {'100%' if nrep else 'n/a'} |")
    return L


def report():
    rs = list(rows().values())
    ok = [r for r in rs if r.get("status") == "ok"]
    rep = [r for r in ok if r.get("reproduced") and (r.get("inclusion") or {}).get("included")]
    lines = ["# B3: agent regressions (Proviso v2.5.1)", "",
             f"Rows: {len(rs)} of 449 cases. ok {len(ok)}; reproduced and included {len(rep)}; not reproduced "
             f"{sum(1 for r in ok if not r.get('reproduced'))}; not runnable {sum(1 for r in rs if r.get('status') == 'not_runnable')}; "
             f"skip {sum(1 for r in rs if r.get('status') == 'skip')}; error {sum(1 for r in rs if r.get('status') == 'error')}; "
             f"killed for memory (not results) {len(killed())}.", "",
             "| Tool | Cases | Every broken test selected | At least one selected | None selected | % tests (median) | "
             "% test time (median) | End-to-end % (median) |", "|---|---|---|---|---|---|---|---|"]
    for t in TOOLS:
        ss = [r["b3"][t] for r in rep if t in (r.get("b3") or {})]
        if not ss:
            continue
        n = len(ss)
        tests = [100 * r["A"]["tools"][t]["selected"] / max(1, r["universe"]) for r in rep if t in (r.get("b3") or {})]
        pct = lambda k: f"{sum(1 for s in ss if s.get(k))} ({100 * sum(1 for s in ss if s.get(k)) / n:.0f}%)"
        med = lambda xs: f"{statistics.median([x for x in xs if x is not None]):.1f}" if any(x is not None for x in xs) else "n/a"
        lines.append(f"| {t} | {n} | {pct('all_broken_selected')} | {pct('any_broken_selected')} | "
                     f"{pct('none_broken_selected')} | {med(tests)} | {med([s.get('pct_time') for s in ss])} | "
                     f"{med([s.get('e2e_pct') for s in ss])} |")
    why = collections.Counter((r.get("not_reproduced_why") or "")[:80] for r in ok if not r.get("reproduced"))
    if why:
        lines += ["", "## Not reproduced", ""] + [f"- {k or '?'}: {v}" for k, v in why.most_common()]
        sub = collections.Counter(r["not_reproduced_sub"] for r in ok if r.get("not_reproduced_sub"))
        if sub:
            lines += ["", "Of those that break no test here: " + ", ".join(f"{k} {v}" for k, v in sub.most_common()) + "."]
    lines += per_repo_table(rs)
    sym = [r for r in rs if r.get("repo") == "sympy__sympy"]
    cut = [json.load(open(p_)) for p_ in sorted(glob.glob(os.path.join(OUT, "cutoff.w*.json")))]
    lines += ["", "## sympy (fixed-order subset)", "",
              f"sympy cases run: {len(sym)} of 140 ({len(set(r['instance'] for r in sym))} of 53 instances), in the "
              "fixed order of SYMPY_ORDER.json (the sample's stored, seeded order). "
              + (f"The run was cut off by time: deadline {cut[0]['deadline']}, stopped at an instance boundary at "
                 f"{max(c_['stopped_at'] for c_ in cut)}; no instance was skipped or reordered by result."
                 if cut else "No time cut-off so far.")]
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "report.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


def daily():
    """One line for the morning report (user, 2026-12-06): appended to $B3_OUT/DAILY.md."""
    rs = list(rows().values())
    ok = [r for r in rs if r.get("status") == "ok"]
    day = time.strftime("%Y-%m-%d", time.gmtime())
    p = os.path.join(OUT, "DAILY.md")
    prev = 0
    if os.path.exists(p):
        for line in open(p):
            m = re.search(r"rows (\d+) of 449", line)
            if m:
                prev = int(m.group(1))
    pauses = 0
    try:
        pauses = sum(1 for line in open(os.path.expanduser("~/proviso-logs/overnight.log"))
                     if line.startswith(day) and "B3 GUARD: paused" in line)
    except OSError:
        pass
    c = collections.Counter()
    for r in rs:
        if r.get("status") == "not_runnable":
            c["not runnable"] += 1
        elif r.get("status") == "ok" and r.get("reproduced"):
            c["reproduced"] += 1
        elif r.get("status") == "ok":
            c["not reproduced: " + (r.get("not_reproduced_sub") or "other")] += 1
        else:
            c[r.get("status") or "?"] += 1
    sym = sum(1 for r in rs if r.get("repo") == "sympy__sympy")
    line = (f"- {day} ({time.strftime('%H:%MZ', time.gmtime())}): rows {len(rs)} of 449 (+{len(rs) - prev} since the "
            f"last line); " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())) + f"; killed for memory (not results) "
            f"{sum(killed().values())}; guard pauses today {pauses}; sympy cases {sym} of 140; ok {len(ok)}")
    if not os.path.exists(p):
        open(p, "w").write("# B3 daily lines (for the morning report)\n\n")
    open(p, "a").write(line + "\n")
    print(line)


def main():
    a = sys.argv[1:]
    if not a or a[0] == "run":
        sys.exit(run(int(a[1]) if len(a) > 1 else 0))
    if a[0] == "sympy-order":
        return sympy_order()
    if a[0] == "daily":
        return daily()
    if a[0] == "list":
        for x, cs in cases():
            for c in cs:
                print(c["id"], x["version"], SUITE_LIMIT.get(x["repo"], DEFAULT_LIMIT))
        return
    if a[0] == "selftest":
        return selftest(a[1])
    if a[0] == "report":
        return report()
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
