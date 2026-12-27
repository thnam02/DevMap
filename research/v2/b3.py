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
  - collection failures (user, 2026-12-06), as B1 and B1b: a test file that fails to import or collect after the patch
    counts as failing (file-level); when the whole session fails to collect, every universe test counts as failing;
    the case is reproduced with collect_failure "files" or "session" -- only when the causal test holds (CAUSAL_RULE:
    the same collection succeeds at the base in the same environment, and the patched tree's collection fails again on
    a second attempt; if it passes on the second attempt the case is run again); a patched run with no outcomes that
    is not a collection failure is status "harness", with its last 50 lines, not a result (this replaced the earlier
    traceback/compile safeguard; `b3.py collect-reclassify` applies it to the rows written before);
  - session-level cases are scored by whether a tool's own run shows the error: it selected a test, or its own
    selection run crashed on the error (testmon); a tool that selects nothing misses every test;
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
    in the sympy phase (user, 2026-12-08) such a kill (a step over the unit's 4 GB cap) stops that worker instead: no
    retry, the cap is not raised, its claim on the instance is kept; a failed sympy tool check stops every worker;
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
import noslow  # noqa: E402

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


def _mem_events(cg):
    """The unit's memory.events counters (max: times at MemoryMax; oom: OOM events; oom_kill: processes killed)."""
    try:
        return "memory.events " + ", ".join(l.strip() for l in open(os.path.join(cg, "memory.events")) if l.strip())
    except (OSError, TypeError):
        return "memory.events not readable"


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

    def worker_pause(self, i):
        """(user, 2026-12-09) overnight/b3.pause.w<i> pauses this worker alone, at its instance boundary in the sympy
        phase (no environment lock and no claim held, so the other workers go on in the fixed order). The 6 GB guard
        (b3_newest_guard.sh) writes it, newest worker first, when MemAvailable falls under 6 GB. While the worker
        waits, overnight/b3.paused.w<i> says so. False when overnight/b3.stop comes meanwhile."""
        f, mark = os.path.join(OV, f"b3.pause.w{i}"), os.path.join(OV, f"b3.paused.w{i}")
        if not os.path.exists(f):
            return True
        t = time.time()
        say(f"B3 WORKER PAUSE: worker {i} paused at its instance boundary (overnight/b3.pause.w{i}; MemAvailable "
            f"{mem_available_mb()} MB)")
        with open(mark, "w") as fh:
            fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n")
        try:
            while os.path.exists(f):
                if os.path.exists(os.path.join(OV, "b3.stop")):
                    say(f"B3: overnight/b3.stop found while worker {i} was paused; the run ends")
                    return False
                time.sleep(20)
        finally:
            if os.path.exists(mark):
                os.remove(mark)
        say(f"B3 WORKER PAUSE: worker {i} resumed after {round(time.time() - t)} s (MemAvailable {mem_available_mb()} MB)")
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
    # (user, 2026-12-08) B1's TDAD skip (pipeline.TDAD_SKIP, keyed on B1's project name, e.g. "sympy") applies under B3's
    # project name too, so TDAD's index is not attempted where B1 recorded it as not completing (sympy: its test linking
    # ran out of memory, over 23 GB); b1.prepare_assets then records B1's reason as TDAD's error
    short = repo.split("__", 1)[1]
    if short in PL.TDAD_SKIP:
        PL.TDAD_SKIP[name] = PL.TDAD_SKIP[short]
    noslow.apply(repo)   # (user, 2026-12-08) sympy: its suite without the slow-marked tests, for every run (noslow.py)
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
    try:
        with STEPS.step("plain run (base)"):
            base = PL.run_tests(tree, os.path.join(d, "base_outcomes.json"))
    except subprocess.TimeoutExpired:
        if not PL.CFG.get("noslow"):
            raise
        # (user, 2026-12-08) sympy: an instance whose plain run (without its slow-marked tests) still exceeds the suite
        # limit is recorded as not runnable within the suite limit, counted in the report's "not runnable" line
        return {"status": "not_runnable", "why": noslow.NOT_RUNNABLE_WHY.format(limit=PL.run_tests.__defaults__[-1]),
                **inst}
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
    repo_ = x["instance_id"].rsplit("-", 1)[0]
    ns_check = noslow.check_due(repo_, OUT)   # (user, 2026-12-08) the first sympy instance: each tool's own record
    rl = noslow.begin(d) if ns_check else None
    try:
        assets, asset_s = b1.prepare_assets(tree, f, i, d, avail, b1b.side_tree(tree, f))
    finally:
        if ns_check:
            noslow.end()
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
    if PL.CFG.get("noslow"):
        row["suite_excludes"] = "tests marked slow or tooslow (noslow.py, user 2026-12-08)"
    if ns_check:
        ok_, res = noslow.check(tree, base, PL.jload(os.path.join(d, "base_outcomes.json.skips"), {}), cov, assets,
                                rl, repo_, x["version"], x["instance_id"], OUT)
        row["noslow_toolcheck"] = noslow.summary(res)
        if not ok_:
            return {"status": "stop", "why": "B3 SYMPY NOSLOW CHECK failed on " + x["instance_id"] + ": " +
                    (res.get("why") or "")}
        noslow.say(f"B3 SYMPY NOSLOW CHECK: {x['instance_id']} passed: {noslow.summary(res)['tests']}")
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


# (user, 2026-12-06) collection failures after the patch are scored as B1 and B1b score them: a test file that fails to
# import or collect counts as failing (a file-level entry, caught by a tool that selected at least one test of the file;
# missed_visible: the tool's own run would show the error); when the whole session fails to collect (the run and its
# retry give no outcomes, e.g. a conftest import error), every test of the universe counts as failing, and a tool's own
# run of any selected test shows the error (missed_visible is empty when it selected at least one test). Such a case is
# reproduced, with collect_failure "files" or "session". Safeguard: counted so only when the collection error's
# traceback names a file the agent's patch changed, or a patched .py file fails to compile; otherwise the case is
# status "harness" ("harness: patched run produced no outcomes", or the file-level equivalent) with the last 50 lines,
# and is not a result.
SESSION_VISIBLE = ("the whole session fails to collect: a tool's own run of any selected test shows the error "
                   "(missed_visible is empty when the tool selected at least one test); a tool whose own selection run "
                   "crashed on the same error (testmon: 'no collection output') shows it too; a tool that selects "
                   "nothing misses every test")
CAUSAL_RULE = ("causal (user, 2026-12-06): a collection failure counts as caused by the patch when (a) the same "
               "collection succeeds at the base in the same environment (the instance's base run) and (b) the patched "
               "tree's collection fails again on a second attempt; if it passes on the second attempt the case is run "
               "again; a patched run with no outcomes that is not a collection failure is status harness")


def collect_stage(rc, tail):
    """For a pytest run that gave no outcomes: the stage of its collection failure ('conftest', 'collection', or
    'start-up': pytest stopped on an exception raised before collecting, a traceback whose last line is the
    exception), or None when it is not a collection failure (killed by a signal, out of memory, no tests, other)."""
    lines = [l_ for l_ in (tail or []) if l_.strip()]
    text = "\n".join(lines)
    if rc is None or rc < 0 or rc == 5 or "MemoryError" in text or not lines:
        return None
    if "while loading conftest" in text:
        return "conftest"
    if re.search(r"ERROR collecting|errors? during collection|Interrupted: \d+ errors?", text):
        return "collection"
    # (user, 2026-12-14) a traceback is known by its header or, when the kept last 50 lines start below the header,
    # by its frame lines (  File "...", line N)
    if ("Traceback (most recent call last)" in text or re.search(r'(?m)^\s*File "[^"]+", line \d+', text)) and \
            re.match(r"[A-Za-z_][\w.]*(Error|Exception|Warning)\b", lines[-1].strip()):
        return "start-up"
    return None


def session_cause(base_n, attempts):
    """(caused, record) for a patched run with no outcomes, under CAUSAL_RULE: attempts are run_tests' two attempts."""
    st = [collect_stage(a_.get("rc"), a_.get("tail")) for a_ in attempts]
    rec = {"rule": CAUSAL_RULE, "base_outcomes": base_n,
           "attempts": [{"attempt": a_.get("attempt"), "exit": a_.get("rc"), "collection_failure": s_}
                        for a_, s_ in zip(attempts, st)]}
    if not base_n:
        rec["why"] = "the instance's base run gave no outcomes either"
    elif not st or not st[0]:
        rec["why"] = "the patched run gave no outcomes and is not a collection failure"
    elif len(st) < 2 or not st[1]:
        rec["why"] = "the second attempt gave no outcomes but is not a collection failure"
    else:
        return True, rec
    return False, rec


def collect_errored(lines, files):
    """The given test files that pytest --collect-only reports as failing to collect."""
    text = "\n".join(lines or [])
    return [f_ for f_ in files if re.search(r"ERROR collecting " + re.escape(f_) + r"(\s|$)", text) or
            re.search(r"(?m)^ERROR " + re.escape(f_) + r"(\s|$)", text)]
_COMPILE = ("import sys\nfor f in sys.argv[1:]:\n    try:\n        compile(open(f, 'rb').read(), f, 'exec')\n"
            "    except (SyntaxError, ValueError) as e:\n        print(f + ': ' + type(e).__name__ + ': ' + str(e)[:200])\n")


def traceback_names(changed, lines, roots=()):
    """The patched .py files the collection output names: relative to the tree, or under one of its roots (absolute);
    never as the tail of another path (pkg/mod.py does not name mod.py)."""
    text = "\n".join(lines or [])
    pre = r"(^|[\s\"'(])(" + "|".join(re.escape(r_.rstrip("/") + "/") for r_ in roots) + r")?" if roots else \
        r"(^|[\s\"'(])"
    return [p_ for p_ in changed if p_.endswith(".py") and
            re.search(pre + re.escape(p_) + r"($|[\s\"':,)])", text, re.M)]


def py_compile_failures(root, paths, py=None):
    """The patched .py files under root that do not compile with the environment's Python (nothing is written)."""
    fs = [p_ for p_ in paths if p_.endswith(".py") and os.path.isfile(os.path.join(root, p_))]
    if not fs:
        return []
    r = subprocess.run([py or PL.PY, "-c", _COMPILE, *fs], cwd=root, capture_output=True, text=True, timeout=300)
    return [l for l in r.stdout.splitlines() if l.strip()]


def collect_check(root, changed, lines, py=None):
    """(traced, record): the safeguard for counting a collection failure."""
    named, bad = traceback_names(changed, lines, [root]), py_compile_failures(root, changed, py)
    return bool(named or bad), {"traceback_names": named, "py_compile_failures": bad}


def collect_text(tree, files):
    """pytest's collection of the given test files in the patched tree (its errors with their tracebacks). (user,
    2026-12-14) With the plugin folder on its path, as every test run has it: without it sympy's `-p noslow` (noslow.py,
    2026-12-08) stopped pytest at start-up and the files were read as collected. (user, 2026-12-14) A run that ends
    before collecting (no collection summary, or exit 3 or 4: a start-up, plugin, usage or internal error) raises, so it
    is never read as "collected"; the case's row is then status "error" with the reason."""
    r = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "no:randomly", "--collect-only", "-q",
                        *PL.CFG["pytest_args"], *files], cwd=tree, env=PL.env(tree, [PL.PLUG]), capture_output=True,
                       timeout=900)
    lines = ((r.stdout or b"") + (r.stderr or b"")).decode(errors="replace").splitlines()
    text = "\n".join(lines)
    if r.returncode not in (0, 1, 2, 5) or not re.search(
            r"\b(no tests|\d+ tests?) collected\b|\b\d+ errors? in [\d.]+s\b|errors? during collection", text):
        last = next((l_.strip() for l_ in reversed(lines) if l_.strip()), "(no output)")
        log(f"collect-only check: pytest ended before collecting (exit {r.returncode}): {last[:200]}")
        raise RuntimeError(f"collect-only check: pytest ended before collecting (exit {r.returncode}): {last[:300]}")
    return lines


def session_visible(A):
    for e in (A.get("tools") or {}).values():
        if not isinstance(e, dict):
            continue
        if "missed" in e and "error" not in e:
            e["missed_visible"] = [] if e.get("selected") else list(e["missed"])
        elif "error" in e and "no collection output" in str(e["error"]):
            e["run_shows_error"] = True   # its own run crashed on the session's collection error: it shows it
            e["missed_visible"] = []
    vr = A.get("visible_rule") if isinstance(A.get("visible_rule"), dict) else {}
    A["visible_rule"] = {**vr, "session": SESSION_VISIBLE}


def run_case(ctx, x, c, patch):
    """run_case_once; a case whose first collection failure did not hold on its second attempt is run once more
    (CAUSAL_RULE); twice so, it is status harness."""
    r = run_case_once(ctx, x, c, patch)
    t1 = r.pop("_transient", None)
    if not t1:
        return r
    log(c["id"], "collection failure did not hold on its second attempt: the case is run again")
    r = run_case_once(ctx, x, c, patch)
    t2 = r.pop("_transient", None)
    if t2:
        return {**r,   # r holds only what preceded the full run (the transient return carries nothing else)
            "status": "harness", "reproduced": False, "harness": "collection failure transient twice",
            "harness_why": "on both runs of the case a collection failure did not hold on its second attempt: not "
                           "counted as a result (user, 2026-12-06)", "transient": [t1, t2]}
    r["transient_collect_rerun"] = t1
    return r


def run_case_once(ctx, x, c, patch):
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
        collect = {}
        first = (PL.LAST_RETRY[0] or {}).get("first")
        if outc and first and collect_stage(first.get("rc"), first.get("tail")):   # (b) failed: transient
            return {**out, "_transient": {"level": "session", "first_attempt": {
                "exit": first.get("rc"), "collection_failure": collect_stage(first.get("rc"), first.get("tail")),
                "tail": (first.get("tail") or [])[-50:]}, "second_attempt_outcomes": len(outc)}}
        if not outc:   # (user, 2026-12-06) the whole session fails to collect: counted when the causal test holds
            no_out = PL.LAST_NO_OUTCOMES[0] or {}
            atts = no_out.get("attempts") or []
            caused, check = session_cause(ctx["row"].get("base_tests") or 0, atts)
            check.update(collect_check(tree, changed, [l_ for a_ in atts for l_ in (a_.get("tail") or [])])[1])
            if not caused:
                return {**out, "status": "harness", "reproduced": False,
                        "harness": "patched run produced no outcomes",
                        "harness_why": check["why"] + ": not counted as a result (user, 2026-12-06)",
                        "A": {"changed": changed, "run_s": run_s, "outcomes": 0, "exit": no_out.get("rc"),
                              "collect_check": check},
                        "no_outcomes_tail": (no_out.get("tail") or [])[-50:]}
            collect = {"collect_failure": "session", "collect_check": check,
                       "collect_tail": (no_out.get("tail") or [])[-50:]}
            conf, flaky_a, flaky_b, new = sorted(universe), [], [], []
        else:
            ok = PL.ok_filter(ctx["base_fail"])
            fails = sorted(n for n in PL.failing(outc) if ok(n))
            new = [n for n in fails if n not in universe and not ("::" not in n and n in b1._files(universe))]
            fails = [n for n in fails if n not in new]
            file_fails = [n for n in fails if "::" not in n]
            if file_fails:   # (user, 2026-12-06) test files that fail to collect: the causal test
                # (a) holds by construction: each file kept has universe tests, collected and passing at the base
                with STEPS.step("collection check (file-level failures)"):
                    lines = collect_text(tree, file_fails)   # (b) the second attempt
                    still = collect_errored(lines, file_fails)
                    gone = [f_ for f_ in file_fails if f_ not in still]
                    if gone:
                        return {**out, "_transient": {"level": "files", "collected_on_second_attempt": gone[:50],
                                                      "tail": lines[-50:]}}
                    check = {"rule": CAUSAL_RULE, "base": "each file's tests collect and pass at the base (universe)",
                             "second_attempt": f"{len(still)} file(s) fail to collect again (pytest --collect-only)",
                             **collect_check(tree, changed, lines)[1]}
                collect = {"collect_failure": "files", "collect_check": check, "collect_tail": lines[-50:]}
            with STEPS.step("reruns (confirm, 3 after the patch and 3 at the base)"):
                conf, flaky_a, flaky_b = b1.confirm(tree, fails, f, None, "A", d)
            if collect and not any("::" not in n for n in conf):   # the file-level failures did not hold up
                collect = {"collect_check_unconfirmed": collect["collect_check"]}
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
        if collect.get("collect_failure") == "session":
            session_visible(A)
        for k_ in ("collect_check", "collect_tail", "collect_check_unconfirmed"):
            if k_ in collect:
                A[k_] = collect[k_]
        if collect.get("collect_failure"):
            out["collect_failure"] = collect["collect_failure"]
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
    sess = "session" in (A.get("visible_rule") if isinstance(A.get("visible_rule"), dict) else {})
    out = {}
    for t, v in (A.get("tools") or {}).items():
        if sess and isinstance(v, dict) and v.get("run_shows_error"):   # (user, 2026-12-06) its run shows the error
            out[t] = {"pct_tests": None, "pct_time": None, "e2e_pct": None, "all_broken_selected": True,
                      "any_broken_selected": True, "none_broken_selected": False,
                      "shows_error": "its own selection run crashed on the session's collection error"}
            continue
        if not isinstance(v, dict) or "selected" not in v or "error" in v or v.get("did_not_run"):
            continue
        missed = set(v.get("missed") or [])
        r = {"pct_tests": round(100 * v["selected"] / max(1, universe_n), 2),
             "pct_time": round(100 * v.get("time_share", 0), 2)}
        if truth and sess:   # (user, 2026-12-06) the tool's own run shows the error, or it selected nothing: misses
            shows = bool(v["selected"])
            r.update(all_broken_selected=shows, any_broken_selected=shows, none_broken_selected=not shows)
        elif truth:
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


CLAIM_POLL_S = 15


def _hold_unless_claimed(py, inst, i, poll=CLAIM_POLL_S):
    """(user, 2026-12-09) The sympy phase's lock wait: swe_envlock.hold(py, wait_busy=True), except that the lock is
    tried every `poll` s instead of blocking, and between tries the claim on `inst` is read again. None when another
    live worker claimed `inst` meanwhile (the caller moves on to the next instance in order). Before this, a worker that
    found `inst` unclaimed blocked on its environment's lock while the other worker, which had just taken that lock for
    the same instance, ran it: the waiting worker sat idle for the whole instance (2026-12-09: worker 0 from 04:34:49Z,
    behind sympy-21055 on 1.8, then sympy-21627 on 1.9)."""
    d = swe_envlock.env_of(py)
    if not d:
        return {}
    name = os.path.basename(d)
    if name in swe_envlock._held:
        return {"env": name, "lock_wait_s": 0.0}
    swe_envlock.release()
    os.makedirs(swe_envlock.LOCKS, exist_ok=True)
    fh = open(os.path.join(swe_envlock.LOCKS, name + ".lock"), "a")
    t, said = time.time(), False
    while True:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            break
        except OSError:
            pass
        if _claimed_by_other(inst, i):
            fh.close()
            say(f"B3: worker {i} waited {round(time.time() - t)} s for environment {name}'s lock; {inst} was claimed "
                f"by the other worker meanwhile, so worker {i} goes on to the next unclaimed instance in SYMPY_ORDER")
            return None
        if not said:
            log(f"swe_envlock: waiting for the lock of environment {name} ({inst}; its claim read again every {poll} s)")
            said = True
        time.sleep(poll)
    swe_envlock._held[name] = fh
    out = {"env": name, "lock_wait_s": round(time.time() - t, 1)}
    t, said = time.time(), False
    while True:   # as swe_envlock.hold's wait_busy: another process running from the environment without its lock
        b = swe_envlock.busy(py)
        if not b:
            break
        if not said:
            log(f"swe_envlock: environment {name} is in use by {len(b)} other process(es) (first: pid {b[0][0]} "
                f"{b[0][1][:120]}); waiting")
            said = True
        time.sleep(30)
    out["busy_wait_s"] = round(time.time() - t, 1)
    return out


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
            if strict and not guard.worker_pause(i):
                return 3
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
                # (user, 2026-12-09) the lock is waited for with the instance's claim checked between tries: an instance
                # the other worker claims meanwhile is its, and this worker goes on to the next unclaimed instance in
                # SYMPY_ORDER. An instance that is only waiting for a locked environment is never skipped: it is waited for.
                lk = _hold_unless_claimed(py, x["instance"], i)
                if lk is None:
                    continue
                if time.time() >= deadline:
                    swe_envlock.release()
                    return _cutoff(x, i)
                # (user, 2026-12-08) the lock may come after a long wait: the lane rules again before the set-up (a
                # quiet-window pause, overnight/b3.stop or the memory guard that came meanwhile)
                if not guard.between_cases():
                    swe_envlock.release()
                    return 3
                if time.time() >= deadline:
                    swe_envlock.release()
                    return _cutoff(x, i)
                # (2026-12-08) the cases left are read again after the wait: the instance may have been run meanwhile
                # by the other worker (its rows written and its claim gone), so it is never run twice
                done, ks = rows(), killed()
                cs = [c for c in cs if c["id"] not in done and ks[c["id"]] < attempt and ks[c["id"]] < 2]
                if not cs:
                    swe_envlock.release()
                    continue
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
                if strict:   # (user, 2026-12-08) sympy: a step over the 4 GB cap stops this worker; the cap is not raised
                    guard.stop(f"worker {i}: {x['instance']} went over the 4 GB cap (MemoryMax) during its set-up; "
                               f"{_mem_events(cg)}; this worker stops (no retry; its claim on the instance is kept)")
                    os.remove(inprog)
                    swe_envlock.release()
                    return 3
                say(f"B3: {x['instance']} killed for memory during its set-up (attempt {attempt}); retried once later")
                retry.append((x, cs))
                os.remove(inprog)
                swe_envlock.release()
                _unclaim(x["instance"])
                continue
            if ctx.get("status") == "stop":   # (user, 2026-12-08) sympy's noslow tool check failed: no row, the lane stops
                guard.stop(ctx["why"])
                open(os.path.join(OV, "b3.stop"), "a").close()   # every worker, at its next case boundary
                os.remove(inprog)
                swe_envlock.release()
                _unclaim(x["instance"])
                return 3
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
                    if strict:   # (user, 2026-12-08) sympy: a step over the 4 GB cap stops this worker; cap not raised
                        guard.stop(f"worker {i}: case {c['id']} went over the 4 GB cap (MemoryMax); {_mem_events(cg)}; "
                                   f"this worker stops (no retry; its claim on the instance is kept)")
                        os.remove(inprog)
                        swe_envlock.release()
                        return 3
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
            if not strict:   # (2026-12-08) sympy: the claim stays while this worker lives, so a worker that waited for
                _unclaim(x["instance"])   # this environment with an older case list skips the instance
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
         "skip/error/harness/killed | not yet run | reproduced / sampled | share of sample | share of reproduced |",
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


def _wilson(k, n, z=1.96):
    if not n:
        return 0.0, 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return p, max(0.0, c - h), min(1.0, c + h)


def inclusion_breakdown(rs):
    """(user, 2026-12-06) Per repository: cases that ran (rows), reproduced, reproduced but excluded by the inclusion
    rule (split: more than 10% failing at base; universe under 5 s; a case failing both is in both columns), counted;
    and a forecast of counted cases for the whole sample. Returns (report lines, one compact text for the daily line).
    Forecast: counted so far, plus each sample case not yet run whose instance is predicted included, times the
    reproduction rate so far (reproduced / rows that ran; Wilson 95% interval). Predicted inclusion: B3's own base data
    for an instance already set up, else B1b's verdict on the same instance (its base is the fixed version; it agrees
    with B3 on 12 of the first 13 instances, pylint-4398 being 9.3% in B1b against 10.04% here). sympy has no B1b row,
    so its 140 cases are given apart, with no inclusion forecast."""
    mb, mu = b1b.MAX_BASE_FAILING, b1b.MIN_UNIVERSE_S
    sampled, by, inst = collections.Counter(), collections.defaultdict(collections.Counter), {}
    for r in rs:
        repo = r.get("repo") or r["id"].split("::")[0].rsplit("-", 1)[0]
        c = by[repo]
        c["ran"] += 1
        if r.get("base_tests"):
            inst[r["instance"]] = r
        if r.get("status") == "ok" and r.get("reproduced"):
            c["reproduced"] += 1
            sh = (r.get("base_failing") or 0) / max(1, r.get("base_tests") or 1)
            c["base"] += sh > mb
            c["fast"] += (r.get("universe_s") or 0) < mu
            c["counted"] += bool((r.get("inclusion") or {}).get("included"))
    b1rows = {}
    for f_ in sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))):
        for line in open(f_):
            if line.strip():
                r_ = json.loads(line)
                b1rows[r_["id"]] = r_
    done = set(r["id"] for r in rs)
    pend_inc, pend_unknown = collections.Counter(), collections.Counter()
    for x, cs in cases():
        sampled[x["repo"]] += len(cs)
        left = [c_ for c_ in cs if c_["id"] not in done]
        if not left or (x["repo"], x["version"]) in NOT_RUNNABLE:
            continue
        r_ = inst.get(x["instance"])
        r_ = {**r_, "status": "ok"} if r_ else b1rows.get(x["instance"])
        if not r_ or r_.get("status") != "ok":
            pend_unknown[x["repo"]] += len(left)
        elif b1b.inclusion(r_)["included"]:
            pend_inc[x["repo"]] += len(left)
    ran = sum(c["ran"] for c in by.values())
    nrep = sum(c["reproduced"] for c in by.values())
    cnt = sum(c["counted"] for c in by.values())
    p, lo, hi = _wilson(nrep, ran)
    L = ["", "## Inclusion per repository", "",
         "Cases that ran (rows, any status), reproduced, reproduced but excluded by the inclusion rule (more than 10% "
         "of tests failing at base; universe under 5 s; a case failing both is in both columns), and counted.", "",
         "| repository | sampled | ran | reproduced | excluded: >10% failing at base | excluded: universe < 5 s | "
         "counted | not yet run, instance predicted included | forecast counted (95% interval) |",
         "|---|---|---|---|---|---|---|---|---|"]
    tot_f = [0.0, 0.0, 0.0]
    for repo in sorted(sampled, key=lambda k: -sampled[k]):
        c, k = by[repo], pend_inc[repo]
        f = (c["counted"] + k * p, c["counted"] + k * lo, c["counted"] + k * hi)
        if pend_unknown[repo]:
            fs = f"not forecast ({pend_unknown[repo]} cases with no base data yet)"
        else:
            fs = f"{f[0]:.0f} ({f[1]:.0f}-{f[2]:.0f})"
            tot_f = [a + b for a, b in zip(tot_f, f)]
        L.append(f"| {repo} | {sampled[repo]} | {c['ran']} | {c['reproduced']} | {c['base']} | {c['fast']} | "
                 f"{c['counted']} | {k} | {fs} |")
    tot = collections.Counter()
    for c in by.values():
        tot.update(c)
    unk = sum(pend_unknown.values())
    L.append(f"| **all** | {sum(sampled.values())} | {tot['ran']} | {tot['reproduced']} | {tot['base']} | "
             f"{tot['fast']} | {tot['counted']} | {sum(pend_inc.values())} | {tot_f[0]:.0f} ({tot_f[1]:.0f}-"
             f"{tot_f[2]:.0f}) without the {unk} unforecast |")
    naive = cnt / ran if ran else 0.0
    L += ["", f"Reproduction rate so far: {nrep} of {ran} cases that ran ({100 * p:.0f}%, 95% interval "
              f"{100 * lo:.0f}-{100 * hi:.0f}%). **Caveat:** {ran} cases from "
              f"{len(inst)} instances of {sum(1 for c in by.values() if c['ran'])} repositories; cases of one instance "
              "share its environment and inclusion, so the effective sample is nearer the number of instances, and the "
              "interval above is too narrow. sympy (140 cases) has no base data yet: if every sympy case were included "
              f"it would add about {140 * p:.0f} ({140 * lo:.0f}-{140 * hi:.0f}); if none, 0. A plain check, counted per "
              f"case so far times the whole sample: {naive:.2f} x 449 = {449 * naive:.0f}."]
    short = (f"inclusion: " + "; ".join(
        f"{repo.split('__')[1]} ran {by[repo]['ran']}, rep {by[repo]['reproduced']}, excl >10% {by[repo]['base']} "
        f"/ <5 s {by[repo]['fast']}, counted {by[repo]['counted']}" for repo in sorted(by, key=lambda k: -sampled[k]))
        + f"; forecast counted {tot_f[0]:.0f} ({tot_f[1]:.0f}-{tot_f[2]:.0f}) outside the {unk} unforecast cases "
          f"(rate {nrep}/{ran}; small sample, cases cluster by instance)")
    return L, short


def _vis_view(r):
    """(user, 2026-12-09) The row's per-tool summary under the visible rule: a test file that fails to import or collect
    counts as caught when the tool's own run of its selection shows the error (`missed_visible`, visible.py). The row's
    stored summary (`b3`, made from `missed`, the original rule) is kept as `b3_orig`. Session-level cases are scored
    the same way in both (session_visible)."""
    import visible as VIS
    A, out = r.get("A") or {}, {}
    truth = set(A.get("failing") or [])
    for t, s_ in (r.get("b3") or {}).items():
        s2 = dict(s_)
        mv = VIS.b3_missed_visible(r, t)
        if mv is not None:
            mv = set(mv)
            s2.update(all_broken_selected=not mv, any_broken_selected=len(mv) < len(truth),
                      none_broken_selected=len(mv) >= len(truth))
        out[t] = s2
    return out


SCORING_LINE = ("**Scoring:** the visible rule is the main scoring (`missed_visible`: a test file that fails to import or "
                "collect counts as caught when the tool's own run of its selection shows the error; in a session-level "
                "failure, when the tool selected at least one test or its own run crashed on the error; "
                "results/SCORING_VISIBLE.md); the original rule (`missed`: caught only when a test of that file in the "
                "universe is selected) is shown beside it as \"Every broken test selected, original rule\". An entry "
                "without `missed_visible` is scored by `missed`.")


def _all_wo_od(r, t):
    """(user, 2026-12-07) Every broken test selected with the case's order-dependent tests left out (orderdep.py run b3:
    a broken test whose file fails alone at the base); None when every broken test of the case is order-dependent."""
    s = r["b3"][t]
    v = ((r.get("A") or {}).get("tools") or {}).get(t) or {}
    if r.get("collect_failure") == "session" or "missed" not in v:
        return bool(s.get("all_broken_selected"))
    import orderdep as OD
    ex = OD.excluded("b3", r["repo"], r["id"])
    if set(r["A"].get("failing") or []) <= ex:
        return None
    return not [m for m in v.get("missed_visible", v.get("missed")) or [] if m not in ex]   # (2026-12-09) visible rule


def _od_checked():
    import orderdep as OD
    return {x["pair"] for x in OD._records() if x.get("kind") == "b3"}


def tool_table(rep, title, note):
    """One table of the tools over the reproduced cases rep."""
    checked = _od_checked()
    need = [r for r in rep if r.get("collect_failure") != "session"]
    lines = ["", f"## {title}", "", f"{note} Cases: {len(rep)}. Order-dependence (each broken test's file alone at the "
             f"base, `orderdep.py run b3`) checked for {sum(1 for r in need if r['id'] in checked)} of the {len(need)} "
             "cases it applies to (session-level collection failures are left out).", "",
             "*No failure seen by the agent*: the tool selected none of the broken tests, so the selected run passes (session-level cases: the tool's own run does not show the collection error).", "",
             "| Tool | Cases | Every broken test selected | No failure seen by the agent (none selected) | "
             "Every broken test selected, order-dependent tests excluded | At least one selected | "
             "Every broken test selected, original rule | % tests (median) | "
             "% test time (median) | End-to-end % (median) |", "|---|---|---|---|---|---|---|---|---|---|"]
    for t in TOOLS:
        ss = [r["b3"][t] for r in rep if t in (r.get("b3") or {})]
        if not ss:
            continue
        n = len(ss)
        tests = [s.get("pct_tests") for s in ss]   # None where the tool's run crashed on a session error
        pct = lambda k: f"{sum(1 for s in ss if s.get(k))} ({100 * sum(1 for s in ss if s.get(k)) / n:.0f}%)"
        med = lambda xs: f"{statistics.median([x for x in xs if x is not None]):.1f}" if any(x is not None for x in xs) else "n/a"
        wo = [_all_wo_od(r, t) for r in rep if t in (r.get("b3") or {})]
        wo_n = sum(1 for x in wo if x is not None)
        wo_s = f"{sum(1 for x in wo if x)} ({100 * sum(1 for x in wo if x) / max(1, wo_n):.0f}%)" +             (f" of {wo_n}" if wo_n != n else "")
        so = [(r.get("b3_orig") or r["b3"])[t] for r in rep if t in (r.get("b3") or {})]
        orig = f"{sum(1 for s in so if s.get('all_broken_selected'))} ({100 * sum(1 for s in so if s.get('all_broken_selected')) / n:.0f}%)"
        lines.append(f"| {t} | {n} | {pct('all_broken_selected')} | {pct('none_broken_selected')} | {wo_s} | "
                     f"{pct('any_broken_selected')} | {orig} | {med(tests)} | {med([s.get('pct_time') for s in ss])} | "
                     f"{med([s.get('e2e_pct') for s in ss])} |")
    return lines


def by_tool(views):
    """(user, 2026-12-07) Per tool, the three ways side by side: cases with every broken test selected, at least one
    selected, none selected. views: [(label, reproduced cases)]."""
    L = ["", "## Broken tests selected, per tool, three ways", "",
         "Each cell: every broken test selected / at least one selected / none selected (no failure seen by the agent), of the cases where the tool "
         "ran. " + "; ".join(f"*{lab}*: {len(rr)} cases" for lab, rr in views) + ".", "",
         "| Tool | " + " | ".join(lab for lab, _ in views) + " |", "|---|" + "---|" * len(views)]
    for t in TOOLS:
        cells = []
        for _, rr in views:
            ss = [r["b3"][t] for r in rr if t in (r.get("b3") or {})]
            c = lambda k: sum(1 for x in ss if x.get(k))
            cells.append(f"{c('all_broken_selected')} / {c('any_broken_selected')} / {c('none_broken_selected')} of {len(ss)}"
                         if ss else "n/a")
        L.append(f"| {t} | " + " | ".join(cells) + " |")
    return L


def notes(rs):
    """The report's notes (user, 2026-12-06): how collection failures are counted and scored, and the rows that are
    not results with their causes."""
    sess = [r for r in rs if r.get("collect_failure") == "session"]
    stages = collections.Counter(next((a_.get("collection_failure") for a_ in ((r.get("A") or {}).get("collect_check")
                                       or {}).get("attempts") or []), None) or "?" for r in sess)
    tm = [r["id"] for r in sess if ((r.get("A") or {}).get("tools") or {}).get("testmon", {}).get("run_shows_error")]
    L = ["", "## Notes", "",
         "- **Collection failures, when counted.** A test file that fails to import or collect after the patch counts "
         "as failing (file level); when the whole session fails to collect, every universe test counts as failing. "
         "Either counts as caused by the patch only when (a) the same collection succeeds at the base in the same "
         "environment (the instance's base run) and (b) the patched tree's collection fails again on a second attempt "
         "(for the session, the full run's own retry; for files, `pytest --collect-only` of those files). If it passes "
         "on the second attempt the case is run again. A patched run with no outcomes that is not a collection "
         "failure is status harness, with its last 50 lines, and not a result.",
         f"- **Session-level stage.** Of {len(sess)} session-level cases: " + ", ".join(
             f"{k} {v}" for k, v in sorted(stages.items())) + ". *start-up*: pytest stopped on an exception raised by "
         "the patched code before collecting any test (the project under test is pytest itself, or a plugin it "
         "loads); counted as a session-level collection failure.",
         "- **Scoring in session-level cases.** Every universe test counts as failing. A tool shows the error when its "
         "own run does: it selected at least one test (that run fails to collect), or its own selection run crashed "
         "on the same error. testmon's selection run collects the patched tree, so it crashes there ('no collection "
         f"output'): scored as its run showing the error ({len(tm)} case(s)); its share of tests and time is not "
         "known there and is left out of the medians. A tool that selects nothing misses every test (NameRTS in "
         "these cases)."]
    for r in rs:
        if r.get("status") == "error" and "TimeoutExpired" in str(r.get("error")):
            st = r.get("steps") or {}
            slow = max(st, key=lambda k: (st[k] or {}).get("s", 0)) if st else "?"
            full = (st.get("full run (ground truth)") or {}).get("s")
            others = [r2 for r2 in rs if r2.get("instance") == r.get("instance") and r2 is not r]
            excl = others and not any((r2.get("inclusion") or {}).get("included") for r2 in others)
            L.append(f"- **{r['id']}: a hang.** A pytest run did not end within the {r.get('suite_limit_s')} s "
                     f"limit in step '{slow}' ({(st.get(slow) or {}).get('s')} s; the full run took {full} s). "
                     "Recorded as status error and not retried (user, 2026-12-06)"
                     + ("; its instance is excluded by the inclusion rule anyway." if excl else "."))
    hs = [r for r in rs if r.get("status") == "harness"]
    for r in hs:
        L.append(f"- **{r['id']}: harness** ({r.get('harness')}): {r.get('harness_why')}")
    return L


def collect_by(rs):
    """Collection failures per repository and per agent submission (user, 2026-12-07), over every reproduced case, so
    it shows whether a few submissions produce most of them. Session-level cases carry their stage."""
    ran = [r for r in rs if r.get("status") == "ok" and r.get("reproduced")]
    repo = lambda r: r.get("repo") or r["id"].split("::")[0].rsplit("-", 1)[0]
    sub = lambda r: r["id"].split("::", 1)[1] if "::" in r["id"] else "?"
    counted = lambda r: bool((r.get("inclusion") or {}).get("included"))
    stage = lambda r: next((a_.get("collection_failure") for a_ in ((r.get("A") or {}).get("collect_check") or {})
                            .get("attempts") or []), None) or "?"
    cf = [r for r in ran if r.get("collect_failure") in ("session", "files")]
    L = ["", "## Collection failures by repository and by agent submission", "",
         f"Over every reproduced case ({len(ran)}); *counted* = of an instance included by the inclusion rule. "
         f"Collection failures: {len(cf)} (session {sum(1 for r in cf if r['collect_failure'] == 'session')}, files "
         f"{sum(1 for r in cf if r['collect_failure'] == 'files')}).", "",
         "| Repository | Reproduced | Session | Files | Collection failures, counted |", "|---|---|---|---|---|"]
    for p in sorted({repo(r) for r in ran}):
        rr = [r for r in ran if repo(r) == p]
        s = sum(1 for r in rr if r.get("collect_failure") == "session")
        f = sum(1 for r in rr if r.get("collect_failure") == "files")
        L.append(f"| {p} | {len(rr)} | {s} | {f} | {sum(1 for r in rr if r.get('collect_failure') and counted(r))} |")
    subs = collections.defaultdict(list)
    for r in ran:
        subs[sub(r)].append(r)
    hit = sorted((k for k, v in subs.items() if any(r.get("collect_failure") for r in v)),
                 key=lambda k: (-sum(1 for r in subs[k] if r.get("collect_failure")), k))
    L += ["", "| Agent submission | Reproduced | Session | Files | Cases (stage; counted) |", "|---|---|---|---|---|"]
    for k in hit:
        v = subs[k]
        cases_ = "; ".join(f"{r['instance']} ({stage(r) if r['collect_failure'] == 'session' else 'files'}"
                           f"{', counted' if counted(r) else ''})" for r in v if r.get("collect_failure"))
        L.append(f"| {k} | {len(v)} | {sum(1 for r in v if r.get('collect_failure') == 'session')} | "
                 f"{sum(1 for r in v if r.get('collect_failure') == 'files')} | {cases_} |")
    n_sub = len(subs)
    per = {k: sum(1 for r in subs[k] if r.get("collect_failure")) for k in hit}
    most = max(per.values(), default=0)
    L += ["", f"{len(hit)} of {n_sub} submissions with a reproduced case have a collection failure; the other "
              f"{n_sub - len(hit)} have none."
          + (f" The most from one submission is {most} ({', '.join(k for k in hit if per[k] == most)})." if hit else "")]
    return L


def report():
    rs = list(rows().values())
    for r in rs:   # (user, 2026-12-09) the visible rule as the main scoring; the stored (original-rule) summary beside
        if r.get("b3"):
            r["b3_orig"], r["b3"] = r["b3"], _vis_view(r)
    ok = [r for r in rs if r.get("status") == "ok"]
    ran = [r for r in ok if r.get("reproduced")]
    rep = [r for r in ran if (r.get("inclusion") or {}).get("included")]
    sess = lambda r: r.get("collect_failure") == "session"
    cf = collections.Counter(r.get("collect_failure") for r in ran if r.get("collect_failure"))
    lines = ["# B3: agent regressions (Proviso v2.5.1)", "", SCORING_LINE, "",
             f"Rows: {len(rs)} of 449 cases. ok {len(ok)}; reproduced {len(ran)}, of which counted (inclusion rule) "
             f"{len(rep)}; not reproduced {sum(1 for r in ok if not r.get('reproduced'))} (of which the suite timed out after "
             f"the patch: {sum(1 for r in ok if (r.get('A') or {}).get('timeout'))}, user 2026-12-09); not runnable "
             f"{sum(1 for r in rs if r.get('status') == 'not_runnable')}; skip {sum(1 for r in rs if r.get('status') == 'skip')}; "
             f"error {sum(1 for r in rs if r.get('status') == 'error')}; harness (not results) "
             f"{sum(1 for r in rs if r.get('status') == 'harness')}; killed for memory (not results) {len(killed())}. "
             f"Reproduced through a collection failure: session {cf.get('session', 0)}, files {cf.get('files', 0)}.", "",
             "Inclusion rule (B1b's, per instance): an instance with more than 10% of its tests failing at the base, or a "
             "universe under 5 s, is excluded from the counted results and kept in the data, marked (`inclusion`). "
             "*Session*: the whole session fails to collect after the patch, so every universe test counts as failing; "
             "any tool that runs one test shows those, so the counted cases are also given without them. Every tool "
             "table is given three ways: counted cases; counted cases without session-level collection failures; every "
             "reproduced case that ran."]
    lines += ["", noslow.header_line(RES)]   # (user, 2026-12-08) sympy without its slow-marked tests
    # (user, 2026-12-08) every tool on the same cases: the three tool tables keep only the cases where every tool has a
    # result; the cases left out, per tool that has none there, are listed (the per-tool table below keeps each tool's own)
    every = lambda r: all(t in (r.get("b3") or {}) for t in TOOLS)
    gone = lambda rr: "; ".join(f"{t} {n}" for t, n in ((t, sum(1 for r in rr if t not in (r.get("b3") or {})))
                                                        for t in TOOLS) if n)
    lines += ["", "**Every tool on the same cases** (user, 2026-12-08): the three tables below keep only the cases where "
              "every tool has a result. Left out, by the tool with no result there: counted " + (gone(rep) or "none") +
              f" ({len(rep) - len([r for r in rep if every(r)])} cases); counted without session failures " +
              (gone([r for r in rep if not sess(r)]) or "none") + "; all that ran " + (gone(ran) or "none") +
              f" ({len(ran) - len([r for r in ran if every(r)])} cases). The per-tool table after them gives each tool "
              "on every case where it ran."]
    lines += tool_table([r for r in rep if every(r)], "Counted cases (inclusion rule)",
                        "Reproduced cases of included instances, every tool with a result.")
    lines += tool_table([r for r in rep if not sess(r) and every(r)], "Counted cases, without session-level collection failures",
                        "As above, without the cases whose whole session fails to collect.")
    lines += tool_table([r for r in ran if every(r)], "Every reproduced case that ran",
                        "Every reproduced case, included or not, every tool with a result.")
    lines += by_tool([("Counted", rep), ("Counted, without session failures", [r for r in rep if not sess(r)]),
                      ("All that ran", ran)])
    lines += notes(rs)
    lines += collect_by(rs)
    why =collections.Counter((r.get("not_reproduced_why") or "")[:80] for r in ok if not r.get("reproduced"))
    if why:
        lines += ["", "## Not reproduced", ""] + [f"- {k or '?'}: {v}" for k, v in why.most_common()]
        sub = collections.Counter(r["not_reproduced_sub"] for r in ok if r.get("not_reproduced_sub"))
        if sub:
            lines += ["", "Of those that break no test here: " + ", ".join(f"{k} {v}" for k, v in sub.most_common()) + "."]
    lines += per_repo_table(rs)
    lines += inclusion_breakdown(rs)[0]
    sym =[r for r in rs if r.get("repo") == "sympy__sympy"]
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
            f"{sum(killed().values())}; guard pauses today {pauses}; sympy cases {sym} of 140; ok {len(ok)}; "
            f"collect_failure session {sum(1 for r in ok if r.get('collect_failure') == 'session')}, files "
            f"{sum(1 for r in ok if r.get('collect_failure') == 'files')}; " + inclusion_breakdown(rs)[1])
    if not os.path.exists(p):
        open(p, "w").write("# B3 daily lines (for the morning report)\n\n")
    open(p, "a").write(line + "\n")
    print(line)


def _lane_idle():
    for f in glob.glob(os.path.join(OV, "b3.lane*.lock")):
        fh = open(f, "a")
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(fh, fcntl.LOCK_UN)
        except OSError:
            return False
        finally:
            fh.close()
    return True


def _stored_patched(work, repo, x, c, row, tmp, wi="w0"):
    """The case's patched .py files rebuilt in tmp from stored data: the base files (git objects of the instance's base
    tree, in the worker's tree wi) and the agent patch as run_case applied it (reference test edits dropped,
    install-step hunks removed). Returns the patched .py paths, or raises RuntimeError."""
    tree = os.path.join(work, f"b3-{repo}", "trees", wi)
    f = row["base_commit_tree"]

    def base_text(p_):
        r = subprocess.run(["git", "-C", tree, "show", f"{f}:{p_}"], capture_output=True)
        return r.stdout.decode("utf-8", errors="surrogateescape") if r.returncode == 0 else None
    tp_files = set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", x.get("test_patch") or ""))
    agent, _ = E.without_files(patch_text(c), tp_files)
    agent, _ = IE.strip(agent, repo, x.get("version") or "", base_text)
    agent, _ = IE.drop_binary(agent)
    paths = _paths(agent)
    agent, _ = E.without_files(agent, {p_ for p_ in paths if not p_.endswith(".py")})
    py = [p_ for p_ in paths if p_.endswith(".py")]
    for p_ in py:
        t_ = base_text(p_)
        if t_ is not None:
            os.makedirs(os.path.dirname(os.path.join(tmp, p_)) or tmp, exist_ok=True)
            open(os.path.join(tmp, p_), "w", errors="surrogateescape").write(t_)
    r = subprocess.run(["git", "apply", "-"], cwd=tmp, input=agent if agent.endswith("\n") else agent + "\n",
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("the patch's .py part does not apply to the stored base files: " + r.stderr[-200:])
    return py


def collect_reclassify(write=False):
    """(user, 2026-12-06) The rows written before the collection-failure rule whose patched run gave no outcomes,
    reclassified from their stored data (the run's no-outcomes log, the stored selections, the instance's base outcomes
    and map, the patch rebuilt on the stored base files for the compile check). With --write (only while no B3 worker
    runs): the old row goes to results/b3/superseded.jsonl, the new one to the end of its rows file."""
    import tempfile
    work = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
    meta = P.load_instances()
    byid = {c["id"]: (x, c) for x, cs in cases() for c in cs}
    out = []
    for rf in sorted(glob.glob(os.path.join(OUT, "rows.w*.jsonl"))):
        wi = os.path.basename(rf).split(".")[1]   # rows.w0.jsonl -> w0: the worker's tree
        for line in open(rf):
            if not line.strip():
                continue
            r = json.loads(line)
            A = r.get("A") or {}
            cand = (r.get("status") == "harness" and r.get("harness") == "patched run produced no outcomes") or \
                r.get("collect_failure") == "session" or \
                (r.get("status") == "ok" and not r.get("reproduced") and A.get("outcomes") == 0)
            if r.get("b3_format") != B3_FORMAT or not cand or \
                    (r.get("reclassified") or {}).get("rule_id") == "causal":
                if r.get("collect_failure") == "files" or str(r.get("harness")).startswith("patched run: test files"):
                    print(r["id"], "file-level collection failure: needs a second collect-only run, left as it is")
                continue
            repo, inst = r["repo"], r["instance"]
            d = os.path.join(work, f"b3-{repo}", "b3", inst,
                             re.sub(r"[^A-Za-z0-9_.-]+", "_", f"{r['split']}-{r['submission']}"))
            lines = open(os.path.join(d, "A_outcomes.json.no-outcomes.txt")).read().splitlines()
            atts = []
            for l_ in lines:
                m_ = re.match(r"attempt (\d+): exit (-?\d+) after", l_)
                if m_:
                    atts.append({"attempt": int(m_.group(1)), "rc": int(m_.group(2)), "tail": []})
                elif atts and not l_.startswith("retry gave"):
                    atts[-1]["tail"].append(l_)
            tail = [l_ for a_ in atts for l_ in a_["tail"]]
            last = atts[-1]["tail"] if atts else []
            idir = os.path.dirname(d)
            base = PL.jload(os.path.join(idir, "base_outcomes.json"), {})
            caused, cause = session_cause(len(base), atts)
            x, c = byid[r["id"]]
            x = {**meta[inst], **x}
            py = os.path.join(work, "swe", "envs", f"{repo}__{r['version']}", "bin", "python")
            with tempfile.TemporaryDirectory() as tmp:
                try:
                    pys = _stored_patched(work, repo, x, c, r, tmp, wi)
                    bad = py_compile_failures(tmp, pys, py)
                    comp = "checked on the patch rebuilt from the stored base files"
                except RuntimeError as e:
                    bad, comp = [], f"not checked: {e}"
            named = traceback_names(A.get("changed") or [], tail, [os.path.join(work, f"b3-{repo}", "trees", wi)])
            check = {**cause, "traceback_names": named, "py_compile_failures": [b_.replace(tmp, "") for b_ in bad],
                     "py_compile": comp, "from": "stored data (A_outcomes.json.no-outcomes.txt, base_outcomes.json)"}
            at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            rec = {"at": at, "by": "b3.py collect-reclassify", "rule": CAUSAL_RULE, "rule_id": "causal",
                   "old": {k: r.get(k) for k in ("status", "reproduced", "collect_failure", "harness", "harness_why",
                                                 "not_reproduced_why", "not_reproduced_sub", "not_reproduced_sub_why",
                                                 "b3")}}
            new = {k: v for k, v in r.items() if k not in ("not_reproduced_why", "not_reproduced_sub", "harness",
                                                           "harness_why", "no_outcomes_tail", "not_reproduced_sub_why",
                                                           "b3", "collect_failure", "reclassified")}
            if r.get("reclassified"):
                rec["earlier"] = r["reclassified"]
            if not caused:
                new.update(status="harness", reproduced=False, harness="patched run produced no outcomes",
                           harness_why=cause["why"] + ": not counted as a result (user, 2026-12-06)",
                           no_outcomes_tail=last[-50:], reclassified=rec)
                new["A"] = {**A, "collect_check": check}
                new["inclusion"] = b1b.inclusion(new)
                out.append((rf, r, new, "harness"))
                continue
            U, missing = b1.universe_at(PL.jload(os.path.join(idir, "covmap.json"), {}), base, PL.failing(base), "plain")
            if len(U) != r["universe"]:
                print(r["id"], f"universe rebuilt {len(U)} != stored {r['universe']}: left as it is")
                continue
            raw = PL.jload(os.path.join(work, (A.get("selections") or {}).get("file") or "-"), {})
            edited = {n for n in U if n.split("::", 1)[0] in set(A.get("edited_test_files") or [])}
            file_sel = lambda t: {n for n in U if n.split("::", 1)[0] in set(raw.get(t) or [])}
            sets = {"run_all": set(U),
                    "proviso": set(U) if raw.get("proviso") is None else PL.within(raw["proviso"], U) | set(missing),
                    "traditional": set(U) if raw.get("traditional") is None else PL.within(raw["traditional"], U) | set(missing),
                    "namerts": file_sel("namerts"), "ekstap": file_sel("ekstap")}
            if raw.get("testmon") is not None:
                sets["testmon"] = (set(raw["testmon"]) & U) | set(raw.get("testmon_always_added") or [])
            if raw.get("tdad") is not None:
                import tdad_select as T
                sets["tdad"] = T.expand(set(raw["tdad"]), U)
            tools, bad_sets = json.loads(json.dumps(A.get("tools") or {})), []
            truth = sorted(U)
            for t, e in tools.items():
                if not isinstance(e, dict) or "selected" not in e or "error" in e:
                    continue
                s = (sets.get(t) or set()) | edited if t in sets else None
                if s is None or len(s) != e["selected"]:
                    bad_sets.append(f"{t}: rebuilt {None if s is None else len(s)} != stored {e['selected']}")
                    continue
                e["missed"] = SEL_missed(truth, s)
            if bad_sets:
                print(r["id"], "selections not rebuilt exactly (" + "; ".join(bad_sets) + "): left as it is")
                continue
            A2 = {**A, "tools": tools, "failing": truth, "collect_check": check, "collect_tail": last[-50:],
                  "sample_broken": {t_: bool(E.resolve(t_, truth, sorted(set(re.findall(
                      r"(?m)^diff --git a/\S+ b/(\S+)", x.get("test_patch") or ""))))) for t_ in (c.get("broken") or [])}}
            for e in tools.values():   # scored afresh by session_visible
                if isinstance(e, dict):
                    e.pop("missed_visible", None)
                    e.pop("run_shows_error", None)
            session_visible(A2)
            new.update(A=A2, status="ok", reproduced=True, collect_failure="session", reclassified=rec)
            new["b3"] = summary(A2, r["universe_s"], len(U))
            new["inclusion"] = b1b.inclusion(new)
            out.append((rf, r, new, "session"))
    for rf, r, new, kind in out:
        A2 = new["A"]
        cc = A2["collect_check"]
        print(r["id"], ":", (r.get("status"), r.get("collect_failure") or r.get("harness")), "->", kind,
              "| base outcomes", cc.get("base_outcomes"), "| attempts",
              [(a_["exit"], a_["collection_failure"]) for a_ in cc.get("attempts") or []], "|", cc.get("why") or "",
              "| traceback names", cc["traceback_names"], "| compile failures", len(cc["py_compile_failures"]),
              "| inclusion", new["inclusion"])
        if kind == "session":
            print("    b3:", {t: ("shows" if s.get("any_broken_selected") else "misses") for t, s in new["b3"].items()},
                  "| old b3 tools:", sorted((r.get("b3") or {})))
        if kind == "session":
            print("   ", {t: (e.get("selected"), len(e.get("missed") or []), len(e.get("missed_visible") or []))
                          for t, e in A2["tools"].items() if isinstance(e, dict) and "missed" in e},
                  "sample_broken", sum(A2["sample_broken"].values()), "of", len(A2["sample_broken"]))
    if not write or not out:
        return
    if not _lane_idle():
        sys.exit("a B3 worker runs (its lane lock is held): rows not rewritten")
    ids = {r["id"] for _, r, _, _ in out}
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(os.path.join(OUT, "superseded.jsonl"), "a") as fh:
        for _, r, _, _ in out:
            fh.write(json.dumps({"superseded": f"superseded {at}: reclassified by the causal collection-failure "
                                               "rule (user, 2026-12-06)", **r}) + "\n")
    for rf in sorted({rf for rf, _, _, _ in out}):
        keep = [l_ for l_ in open(rf) if l_.strip() and json.loads(l_).get("id") not in ids]
        keep += [json.dumps(new) + "\n" for rf2, _, new, _ in out if rf2 == rf]
        open(rf + ".tmp", "w").writelines(keep)
        os.replace(rf + ".tmp", rf)
    print(len(out), "row(s) reclassified")


def SEL_missed(truth, s):
    return b1.SEL.missed(truth, s)


def main():
    a = sys.argv[1:]
    if a and a[0] == "collect-reclassify":
        return collect_reclassify("--write" in a)
    if not a or a[0] == "run":
        i = int(a[1]) if len(a) > 1 else 0
        rc = run(i)
        # (user, 2026-12-09) b3.py reached its own end: b3_run.sh reads an exit 0 as the end of a phase only with this
        # file. systemd counts a unit stopped from outside (SIGTERM) as a clean exit 0, so without it a stop looked
        # like "done" (2026-12-09 12:06Z: b3.done written while the sympy phase was running).
        with open(os.path.join(OV, f"b3.rundone.w{i}"), "w") as fh:
            json.dump({"rc": rc, "pid": os.getpid(), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, fh)
        sys.exit(rc)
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
