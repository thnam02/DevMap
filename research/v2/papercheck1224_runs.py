"""papercheck1224_runs.py (user, 24 Dec; follow-ups to PAPER_CHECKS_1224, items 1 and 2). PC only, no B1c row read.

  ds-testmon LABEL [--deselect NODEID ...]
      Item 2: one complete testmon recording of B1's datasette recording pair (the Track F recording pair: parent
      8614bb77 of 05ca128c), timed, with the harness's command (pipeline.testmon: pytest --testmon -p no:randomly
      --tb=no -q --continue-on-collection-errors, B1's targets, env(tree, [plug])), tmpfs TMPDIR and open-file limit
      65,536 (checked here; set by the launcher). Copies only: the shared venv (~/proviso-work/venv, testmon 2.2.0) is
      copied to /dev/shm/pc1224/venv and the tree is a --shared clone in /dev/shm/pc1224/ds/tree; TMPDIR is
      /dev/shm/pc1224/ds/tmp (this run's own). Output kept: results/papercheck1224/ds_testmon_LABEL.txt.gz; result:
      results/papercheck1224/ds_testmon_LABEL.json (time on both clocks, exit code, counts from pytest's summary and
      from the database: test_execution rows, distinct tests, failed). --deselect: the same run with those tests
      deselected (labelled as such in the json).
  ds-cwdwatch LABEL [--restore] [--timed] [--deselect NODEID ...]
      The same command with one extra plugin (pc1224_cwdwatch, written to /dev/shm) that checks after every test phase
      whether the process's working directory still exists, and writes the first test phase after which it does not
      (and every test that changes the working directory) to results/papercheck1224/ds_cwdwatch_LABEL.json. Not timed
      unless --timed (then after quiet(), output kept as for ds-testmon). --restore: the plugin changes back to the
      tree whenever the directory is gone, so the run goes on (every removal recorded); labelled as such.
  tm-check
      Item 2, stored data only: every stored testmon database used for counted rows on B1, B1b, B3 and held-out
      (read only, opened read-only): distinct tests recorded against the tests in the pair's plain run (its
      base_outcomes.json), per pair and per project; results/papercheck1224/tm_recordings.json.

Every timing step first waits for a quiet PC (quiet()): 1-minute load under 1.0 for 300 s and no other user unit
using CPU (more than 0.5 s in a 10 s interval; a job waiting at its own gate, e.g. for this timing block, is idle); the load,
units and top processes at the start and end are written into the result.
"""
from __future__ import annotations

import glob
import gzip
import json
import os
import re
import resource
import shutil
import sqlite3
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
OUT = os.path.join(RES, "papercheck1224")
SHM = "/dev/shm/pc1224"
VENV_SRC = os.path.expanduser("~/proviso-work/venv")
VENV = os.path.join(SHM, "venv")
DS_ID, DS_PARENT = "05ca128c028627c2c43261832377b14ed2b23898", "8614bb7779924d41148a676ea8f71ac77f3e72fc"
V262_LOG = os.path.expanduser("~/proviso-logs/v262.log")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(*a):
    print(now(), *a, flush=True)


# ------------------------------------------------------------------------------------------------ quiet PC

def units():
    import trackf
    return trackf.others()


def v262_waiting():
    try:
        last = [ln for ln in open(V262_LOG).read().splitlines() if ln.strip()][-1]
    except (OSError, IndexError):
        return False
    return " WAIT before " in last


def top():
    r = subprocess.run(["ps", "-eo", "pid,pcpu,etimes,comm", "--sort=-pcpu"], capture_output=True, text=True)
    return r.stdout.splitlines()[1:7]


def state():
    return {"at": now(), "loadavg": [round(x, 2) for x in os.getloadavg()], "units": units(),
            "v262_waiting": v262_waiting(), "top": top(),
            "c_free_gib": round(os.statvfs("/mnt/c").f_bavail * os.statvfs("/mnt/c").f_frsize / 2 ** 30, 2)}


_CPU = {}


def _unit_cpu(u):
    """CPU seconds used so far by the user unit u (its cgroup's cpu.stat), or None."""
    import glob as _g
    uid = os.getuid()
    for d in _g.glob(f"/sys/fs/cgroup/user.slice/user-{uid}.slice/user@{uid}.service/**/{u}", recursive=True):
        try:
            for ln in open(os.path.join(d, "cpu.stat")):
                if ln.startswith("usage_usec"):
                    return int(ln.split()[1]) / 1e6
        except OSError:
            pass
    return None


def others_busy():
    """Other units that used more than 0.5 s of CPU since the previous call (about 10 s apart): a job waiting at its
    own gate (e.g. one that waits while this timing block runs) is idle, not busy. Every unit is recorded in state()."""
    out = []
    for u in units():
        c = _unit_cpu(u)
        prev = _CPU.get(u)
        _CPU[u] = c
        if c is None or prev is None or c - prev > 0.5:
            out.append(u)
    return out


def quiet(settle_s=300):
    since = None
    while True:
        la, o = os.getloadavg()[0], others_busy()
        if la >= 1.0 or o:
            if since is not None:
                log("quiet: not quiet:", o or f"load {la:.2f}")
            since = None
        elif since is None:
            since = time.monotonic()
        elif time.monotonic() - since >= settle_s:
            return state()
        time.sleep(10)


# ------------------------------------------------------------------------------------------------ item 2: datasette

def ds_setup():
    import b1
    import pipeline as PL
    b1.use("datasette")
    if not os.path.exists(os.path.join(VENV, "bin", "python")):
        os.makedirs(SHM, exist_ok=True)
        subprocess.run(["cp", "-a", VENV_SRC, VENV + ".new"], check=True)
        os.replace(VENV + ".new", VENV)
    PL.PY = os.path.join(VENV, "bin", "python")
    tree = os.path.join(SHM, "ds", "tree")
    if not os.path.isdir(os.path.join(tree, ".git")):
        os.makedirs(os.path.dirname(tree), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", PL.src_repo(), tree], check=True)
    PL.plain_checkout(tree, DS_PARENT)
    b1.to_parent(tree, DS_PARENT)
    b1.use_targets(tree)
    for f in (".testmondata", ".testmondata-wal", ".testmondata-shm"):
        if os.path.exists(os.path.join(tree, f)):
            os.remove(os.path.join(tree, f))
    tmp = os.path.join(SHM, "ds", "tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    os.environ["TMPDIR"] = tmp
    return b1, PL, tree


def ds_cmd(PL, tree, extra=()):
    return [PL.PY, "-m", "pytest", "--testmon", "-p", "no:randomly", "--tb=no", "-q", "--continue-on-collection-errors",
            *PL._testmon_args(tree), *PL.CFG["pytest_args"], *extra, *PL.CFG["targets"]]


def db_counts(db):
    if not os.path.exists(db):
        return None
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        cols = [r[1] for r in c.execute("pragma table_info(test_execution)")]
        n = c.execute("select count(*) from test_execution").fetchone()[0]
        d = c.execute("select count(distinct test_name) from test_execution").fetchone()[0]
        f = c.execute("select count(*) from test_execution where failed").fetchone()[0] if "failed" in cols else None
        envs = c.execute("select count(*) from environment").fetchone()[0]
    finally:
        c.close()
    return {"test_execution": n, "distinct_tests": d, "failed": f, "environments": envs}


SUMMARY = re.compile(r"(\d+) (failed|passed|skipped|xfailed|xpassed|errors?|deselected|warnings?)")


def ds_testmon(label, deselect):
    os.makedirs(OUT, exist_ok=True)
    nofile = list(resource.getrlimit(resource.RLIMIT_NOFILE))
    if nofile[0] != 65536:
        sys.exit(f"open-file limit {nofile}, not 65,536: start under prlimit --nofile=65536:65536")
    b1, PL, tree = ds_setup()
    extra = sum((["--deselect", n] for n in deselect), [])
    cmd = ds_cmd(PL, tree, extra)
    env = PL.env(tree, [PL.PLUG])
    log("ds-testmon", label, "waiting for a quiet PC")
    q0 = quiet()
    log("ds-testmon", label, "start", q0["loadavg"])
    t, tm = time.time(), time.monotonic()
    r = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, text=True, timeout=7200)
    secs, secs_m = round(time.time() - t, 3), round(time.monotonic() - tm, 3)
    q1 = state()
    txt = f"exit {r.returncode}\n== cmd\n{json.dumps(cmd)}\n== stdout\n{r.stdout}\n== stderr\n{r.stderr}\n"
    outf = os.path.join(OUT, f"ds_testmon_{label}.txt.gz")
    with gzip.open(outf, "wt") as fh:
        fh.write(txt)
    last = [ln for ln in r.stdout.splitlines() if ln.strip()][-1:] or [""]
    summ = {}
    for n, k in SUMMARY.findall(last[0]):
        summ[k.rstrip("s") if k in ("errors", "warnings") else k] = int(n)
    res = {"label": label, "what": "testmon recording, harness command" +
           (f", with {len(deselect)} test(s) deselected: {deselect}" if deselect else " (complete run, nothing deselected)"),
           "pair": DS_ID, "parent": DS_PARENT, "tree": tree, "python": PL.PY, "testmon": "pytest-testmon 2.2.0 (copy of "
           "~/proviso-work/venv)", "tmpdir": os.environ["TMPDIR"], "nofile": nofile, "cmd": cmd,
           "env_keys": sorted(env), "rc": r.returncode, "secs": secs, "secs_mono": secs_m, "summary_line": last[0],
           "summary": summ, "internalerror": "INTERNALERROR" in r.stdout, "db": db_counts(os.path.join(tree, ".testmondata")),
           "output": os.path.relpath(outf, HERE), "quiet_start": q0, "end": q1}
    json.dump(res, open(os.path.join(OUT, f"ds_testmon_{label}.json"), "w"), indent=1)
    log("ds-testmon", label, "rc", r.returncode, secs, "s", last[0], res["db"])


CWDWATCH = r'''
import json, os
OUT = os.environ["PC1224_CWDWATCH"]
state = {"first_gone_after": None, "gone": [], "chdirs": [], "phases": 0, "tests": 0}
_cwd = [os.getcwd()]
def _check(item, when):
    state["phases"] += 1
    try:
        c = os.getcwd()
    except FileNotFoundError:
        c = None
    if when == "setup":
        state["tests"] += 1
    if c is None and _cwd[0] is not None:
        ev = {"nodeid": item.nodeid, "phase": when, "cwd_before": _cwd[0], "phase_no": state["phases"],
              "test_no": state["tests"]}
        if state["first_gone_after"] is None:
            state["first_gone_after"] = ev
        state["gone"].append(ev)
        _cwd[0] = None
        if os.environ.get("PC1224_RESTORE"):   # back to the run's starting directory, so the run goes on
            os.chdir(os.environ["PC1224_RESTORE"])
            _cwd[0] = os.environ["PC1224_RESTORE"]
            ev["restored_to"] = _cwd[0]
        json.dump(state, open(OUT, "w"), indent=1)
    if c is not None and c != _cwd[0]:
        state["chdirs"].append({"nodeid": item.nodeid, "phase": when, "from": _cwd[0], "to": c, "test_no": state["tests"]})
        _cwd[0] = c
        json.dump(state, open(OUT, "w"), indent=1)
import pytest
@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_setup(item):
    yield
    _check(item, "setup")
@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_call(item):
    yield
    _check(item, "call")
@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_teardown(item):
    yield
    _check(item, "teardown")
def pytest_runtest_logreport(report):
    state["last_report"] = [report.nodeid, report.when]
def pytest_sessionfinish(session):
    json.dump(state, open(OUT, "w"), indent=1)
'''


def ds_cwdwatch(label, restore=False, timed=False, deselect=()):
    os.makedirs(OUT, exist_ok=True)
    b1, PL, tree = ds_setup()
    pd = os.path.join(SHM, "plug")
    os.makedirs(pd, exist_ok=True)
    open(os.path.join(pd, "pc1224_cwdwatch.py"), "w").write(CWDWATCH)
    outj = os.path.join(OUT, f"ds_cwdwatch_{label}.json")
    cmd = ds_cmd(PL, tree, ["-p", "pc1224_cwdwatch"] + sum((["--deselect", n] for n in deselect), []))
    env = PL.env(tree, [PL.PLUG, pd], PC1224_CWDWATCH=outj, **({"PC1224_RESTORE": tree} if restore else {}))
    q0 = quiet() if timed else state()
    t, tm = time.time(), time.monotonic()
    r = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, text=True, timeout=7200)
    secs_m = round(time.monotonic() - tm, 3)
    if timed:
        with gzip.open(os.path.join(OUT, f"ds_cwdwatch_{label}.txt.gz"), "wt") as fh:
            fh.write(f"exit {r.returncode}\n== cmd\n{json.dumps(cmd)}\n== stdout\n{r.stdout}\n== stderr\n{r.stderr}\n")
    x = json.load(open(outj)) if os.path.exists(outj) else {}
    last = [ln for ln in r.stdout.splitlines() if ln.strip()][-1:] or [""]
    x.update({"label": label, "restore": restore, "timed": timed, "deselect": list(deselect),
              "what": ("testmon recording, harness command plus the cwd-watch plugin" +
                       (", which changes back to the tree when a test has removed the working directory" if restore
                        else "") + (f", {len(deselect)} test(s) deselected" if deselect else "")),
              "db": db_counts(os.path.join(tree, ".testmondata")), "quiet_start": q0, "end": state(),
              "secs_mono": secs_m, "rc": r.returncode, "secs": round(time.time() - t, 3), "summary_line": last[0],
              "internalerror": "INTERNALERROR" in r.stdout, "nofile": list(resource.getrlimit(resource.RLIMIT_NOFILE)),
              "tmpdir": os.environ["TMPDIR"], "cmd": cmd, "stdout_tail": r.stdout[-2500:]})
    json.dump(x, open(outj, "w"), indent=1)
    log("ds-cwdwatch", label, r.returncode, last[0], x.get("first_gone_after"))


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "ds-testmon":
        des = [a[i + 1] for i, x in enumerate(a) if x == "--deselect"]
        ds_testmon(a[1], des)
    elif a[0] == "ds-cwdwatch":
        des = [a[i + 1] for i, x in enumerate(a) if x == "--deselect"]
        ds_cwdwatch(a[1], restore="--restore" in a, timed="--timed" in a, deselect=des)
    elif a[0] == "state":
        print(json.dumps(state(), indent=1))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
