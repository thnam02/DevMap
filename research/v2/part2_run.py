"""part2_run.py (user, 2026-12-18): the audit's Part 2 run (results/AUDIT.md "Part 2 run plan", results/audit/sample_plan.json:
76 kept cases, B1 20, B1-H 20, B1b 21, B3 15), with phase timing on, three cases at a time (not serial).

Per case, one pass:
  1. v2.5.1 step: the benchmark's own harness, from a checkout of tag proviso-v2.5.1, runs the case as it ran before
     (the baseline tools, run-all and ValueRTS v2.5.1, each with its own recording), PROVISO_PHASES=1 (plug/phases.py:
     pytest's set-up, call and teardown per test beside the plain runs' outcomes). Selections are stored by the harness
     (b1.save_selections, the side file per scenario).
  2. v2.6.0 step, from a checkout of tag proviso-v2.6.0, on the same checkout and the same plain runs:
     - B1 and B1b: valuerts_only.py (ValueRTS v2.6.0's own recording and selection);
     - B1-H and B3: v26_rerun.py (v2.6.0's selection on the map step 1 recorded). No ValueRTS-only mode exists for B3,
       and the held-out harness's offline set-up has none either; record.py is the same file at both tags (Track D),
       so this map is the one v2.6.0 would record. Each such entry is marked map_from "v2.5.1 step (record.py equal)".
  An entry whose reason says the map's commit "is not in the current history" is refused (not_valid), never counted
  as a full-suite selection (as v26_rerun.py and regen_run.py).

Separate from every stored result: its own work folder (<PROVISO_WORK>/part2/work: maps, outcomes, testmon databases,
NameRTS caches are recorded fresh, never taken from the stored runs), its own results folder (<PROVISO_WORK>/part2/results:
the inputs linked, rows and claims real), its own checkouts (<PROVISO_WORK>/part2/root-v251, root-v260: git worktrees
at the tags, with this harness copied in; root-v251h for the held-out projects, with the held-out lane's frozen harness
copy, ~/devmap-v251-heldout, as heldout_lane.sh runs them, plus B1_IDS added to its b1.py exactly as committed in
768fe16b). networkx and boto3 ran from ~/devmap-v251-6de5486's copy; here they use the held-out copy as well (one
held-out harness). The SWE environments and their locks, the project clones, the held-out
environments and generated files, overnight/ and the tool installs are shared (links).
(user, 2026-12-18: work on copies, no live environment is changed) The SWE environments are not shared: before a B1b
or B3 case, the instance's environment is copied (cp -a, taken under the live environment's lock, waiting while a job
uses it, as regen_run._swe_copy) to <work>/swe/envs/<env>, a fresh copy per case; the case installs into the copy and
takes the copy's own lock. The SWE clones (swe/repos/<repo>) are copied once. In smoke mode each project clone is
copied as well. B1 and held-out runs change neither their venv nor their clone (checked 2026-12-18 after the loguru
smoke case: no file newer than the run in either).

Launch settings: each benchmark's own (b1run_v25.sh / capped.sh, heldout_lane.sh, b1b_run_v25.sh, b3_unit.sh): memory
caps 24G (B1, B1b), 5120M (B1-H), 4G (B3); suite limits 1800 s, sympy 3600 s in B1b and B3; recording processes 4 per
case (12 in B1's own runs: three cases share the machine). Three workers take the longest case first; a case waits
while another case of the same project or SWE repository runs (shared trees and environment locks), while
MemAvailable is under 8000 MB, while overnight/part2.pause exists, and while a Track F block is open.
A step that ends in error or is killed is recorded and not retried; its case's v2.6.0 step is skipped.

  python part2_run.py setup      worktrees, folders, links (idempotent)
  python part2_run.py plan       the cases, their order and estimate
  python part2_run.py run        the three workers (resumable: steps/finished.jsonl)
  python part2_run.py collect    rows, selections and phases into results/audit/part2/, summary.json, PART2.md
  python part2_run.py status
  PART2_HOME=<throwaway dir> python part2_run.py smoke BENCH ID
                                 (user, 2026-12-18) one case NOT in the sample through every step, on the side slice
                                 (2G, CPU 5, idle; one recording process), in a throwaway folder (work, results, roots,
                                 collect and the phases report all under PART2_HOME); its output is discarded
Log ~/proviso-logs/part2.log; alerts "PART 2:" in ~/proviso-logs/nightwatch.alerts (the file the night watch reads)."""
from __future__ import annotations

import glob
import json
import os
import shutil
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
DEV = os.path.abspath(os.path.join(HERE, "..", ".."))
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
OV = os.path.join(W, "overnight")
P2 = os.environ.get("PART2_HOME") or os.path.join(W, "part2")
SMOKE = False
SMOKE_PROJ: set = set()
P2W = os.path.join(P2, "work")
RP = os.path.join(P2, "results")
ROOT = {"v2.5.1": os.path.join(P2, "root-v251"), "v2.6.0": os.path.join(P2, "root-v260"),
        "v2.5.1h": os.path.join(P2, "root-v251h")}
TAG = {"v2.5.1": "proviso-v2.5.1", "v2.6.0": "proviso-v2.6.0", "v2.5.1h": "proviso-v2.5.1"}
HARNESS_FROM = {"v2.5.1": HERE, "v2.6.0": HERE, "v2.5.1h": os.path.expanduser("~/devmap-v251-heldout/research/v2")}
B1_IDS_OLD = """    done = rows()
    cands = candidates(limit)
    tmp = _worker_tmpdir(i)
    for k, (p, c, info) in enumerate(cands):
        if k % n != i or c in done:
            continue
"""
B1_IDS_NEW = """    done = rows()
    # (user, 2026-12-18) B1_IDS: only these pairs (commit hashes or prefixes, comma-separated), for the audit's Part 2,
    # which runs chosen pairs; the candidates are read far enough to reach them (B1_IDS_SCAN, default 1000) and each
    # pair keeps its rank in the full list. Unset (every other run): unchanged.
    ids = [x for x in os.environ.get("B1_IDS", "").split(",") if x]
    cands = candidates(max(limit, int(os.environ.get("B1_IDS_SCAN", "1000"))) if ids else limit)
    if ids:
        picked = [(k, x) for k, x in enumerate(cands) if any(x[1].startswith(y) for y in ids)]
        todo = [kx for j, kx in enumerate(picked) if j % n == i]
        log(f"worker {i}: B1_IDS {len(ids)} asked, {len(picked)} found, {len(todo)} here")
    else:
        todo = [(k, x) for k, x in enumerate(cands) if k % n == i]
    tmp = _worker_tmpdir(i)
    for k, (p, c, info) in todo:
        if c in done:
            continue
"""
OUTD = os.path.join(P2, "collect") if os.environ.get("PART2_HOME") else os.path.join(RES, "audit", "part2")
STATS_RES = os.path.join(P2, "statsroot") if os.environ.get("PART2_HOME") else RES   # phases.py writes <this>/stats
STEPS = os.path.join(P2, "steps")
LOG = os.path.join(P2, "part2.log") if os.environ.get("PART2_HOME") else os.path.expanduser("~/proviso-logs/part2.log")
VENV = os.path.expanduser("~/proviso-work/venv/bin/python")
VENV26 = os.path.expanduser("~/proviso-work/venv-v26/bin/python")
NOT_IN_HISTORY = "which is not in the current history"
WORKERS = 3
MEM_GATE_MB = 8000
SUITE_LIMIT = {"sympy__sympy": 3600}
# results/ entries made real in the Part 2 results folder; inside them, these stay real (outputs), the rest is linked
REAL = {"b1": None, "heldout": {"b1", "check"},
        "b1b": {"report.md", "superseded.jsonl", "killed.jsonl"},
        "b3": {"report.md", "superseded.jsonl", "killed.jsonl", "claims", "inprogress.json"},
        "audit": {"part2", "b3_mapcommit.json"}}   # b3_mapcommit: stored maps' commits, not Part 2's fresh maps
OUTPUT_PREFIX = ("rows.w", "valuerts-", "rerun-", "report.")
# work-folder entries never linked (outputs, or another run's)
WORK_REAL = {"part2", "trees", "vo", "v26rerun", "collect", "tri", "regen-root", "superseded.last.jsonl"}
SWE_REAL = {"envs", "envlocks", "repos", "trees"}   # under <work>/swe: real (copies, private locks); logs real too
_lock = threading.Lock()


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(*a):
    line = " ".join(str(x) for x in a)
    with _lock:
        with open(LOG, "a") as fh:
            fh.write(f"{now()} {line}\n")
    print(line, flush=True)


def alert(msg):
    if os.environ.get("PART2_HOME"):   # a throwaway run alerts nobody
        log("(no alert: PART2_HOME)", msg)
        return
    with open(os.path.expanduser("~/proviso-logs/nightwatch.alerts"), "a") as fh:
        fh.write(f"{now()} PART 2: {msg}\n")
    log("ALERT", msg)


def jl(p):
    out = []
    if os.path.exists(p):
        for line in open(p):
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


# ------------------------------------------------------------------------------------------------------------ setup

def _link(src, dst):
    if not os.path.lexists(dst):
        os.symlink(src, dst)


def setup():
    os.makedirs(STEPS, exist_ok=True)
    head = subprocess.run(["git", "-C", DEV, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    for v, root in ROOT.items():
        if not os.path.isdir(root):
            subprocess.run(["git", "-C", DEV, "worktree", "add", "-q", "--detach", root, TAG[v]], check=True)
        rv = os.path.join(root, "research", "v2")
        # the harness (eval-pc's, or the held-out lane's frozen copy), copied over the tag's; src/ stays the tag's
        hf = HARNESS_FROM[v]
        for f in glob.glob(os.path.join(hf, "*.py")) + glob.glob(os.path.join(hf, "plug", "*.py")):
            d = os.path.join(rv, os.path.relpath(f, hf))
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(f, d)
        b1f = os.path.join(rv, "b1.py")
        t = open(b1f).read()
        if "B1_IDS" not in t:
            if t.count(B1_IDS_OLD) != 1:
                sys.exit(f"{b1f}: the worker loop differs; B1_IDS cannot be added as in 768fe16b")
            open(b1f, "w").write(t.replace(B1_IDS_OLD, B1_IDS_NEW))
        r = os.path.join(rv, "results")
        if os.path.isdir(r) and not os.path.islink(r):
            shutil.rmtree(r)
        _link(RP, r)
        st = subprocess.run(["git", "-C", root, "status", "--porcelain", "--", "src"], capture_output=True, text=True).stdout
        if st.strip():
            sys.exit(f"{root}: src/ is not clean:\n{st}")
        json.dump({"tag": TAG[v], "commit": subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True,
                                                            text=True).stdout.strip(),
                   "harness_from": hf if hf != HERE else f"eval-pc {head}", "at": now()},
                  open(os.path.join(P2, f"root-{v}.json"), "w"), indent=1)
    # results folder
    os.makedirs(RP, exist_ok=True)
    for e in sorted(os.listdir(RES)):
        src, dst = os.path.join(RES, e), os.path.join(RP, e)
        if e not in REAL:
            _link(src, dst)
            continue
        os.makedirs(dst, exist_ok=True)
        keep = REAL[e]
        if keep is None:
            continue
        for x in sorted(os.listdir(src)):
            if x in keep or x.startswith(OUTPUT_PREFIX):
                if x in ("b1", "check", "claims") and e != "audit":
                    os.makedirs(os.path.join(dst, x), exist_ok=True)
                continue
            _link(os.path.join(src, x), os.path.join(dst, x))
    # work folder: pair data real (fresh), the rest linked; each project keeps its clone (src) linked
    os.makedirs(P2W, exist_ok=True)
    os.makedirs(os.path.join(P2W, "trees"), exist_ok=True)
    for e in sorted(os.listdir(W)):
        src, dst = os.path.join(W, e), os.path.join(P2W, e)
        if e in WORK_REAL or e.startswith(("v26eval", "v26e-", "part2")):
            continue
        if e == "swe":
            if os.path.islink(dst):   # a folder set up before 2026-12-18 17:50Z linked the live swe/: never write into it
                os.unlink(dst)
            os.makedirs(dst, exist_ok=True)
            for x in sorted(os.listdir(src)):
                if x in SWE_REAL:
                    os.makedirs(os.path.join(dst, x), exist_ok=True)
                elif not x.endswith(".log"):
                    _link(os.path.join(src, x), os.path.join(dst, x))
            continue
        proj = os.path.isdir(src) and (e.startswith(("b1b-", "b3-")) or
                                       any(os.path.isdir(os.path.join(src, s)) for s in ("b1", "b1b", "b3")))
        if not proj:
            _link(src, dst)
            continue
        os.makedirs(dst, exist_ok=True)
        if os.path.isdir(os.path.join(src, "src")):
            if SMOKE and e in SMOKE_PROJ:   # smoke: its own copy of the clone
                if not os.path.exists(os.path.join(dst, "src")):
                    subprocess.run(["cp", "-a", os.path.join(src, "src"), os.path.join(dst, "src")], check=True)
            else:
                _link(os.path.join(src, "src"), os.path.join(dst, "src"))
    log(f"setup done: roots {ROOT}, results {RP}, work {P2W}")


# ------------------------------------------------------------------------------------------------------------ cases

def cases():
    plan = json.load(open(os.path.join(RES, "audit", "sample_plan.json")))
    est = plan["estimate"]["per_case"]
    out = []
    for bench, ids in plan["kept"].items():
        for cid in ids:
            cid = cid if isinstance(cid, str) else cid["id"]
            e = est.get(f"{bench} {cid}") or {}
            if bench in ("B1", "B1-H"):
                proj, commit = cid.split("/")
                key, repo = f"b1:{proj}", proj
            elif bench == "B1b":
                repo = cid.rsplit("-", 1)[0]
                proj, commit, key = repo, None, f"swe:{repo}"
            else:
                repo = cid.split("::")[0].rsplit("-", 1)[0]
                proj, commit, key = repo, None, f"swe:{repo}"
            out.append({"bench": bench, "id": cid, "proj": proj, "commit": commit, "repo": repo, "key": key,
                        "est_s": (e.get("baseline_s") or 0) + (e.get("v260_extra_s") or 0),
                        "sympy": bool(e.get("sympy"))})
    out.sort(key=lambda c: -c["est_s"])
    return out


def b1_python(name):
    # as v26_eval.b1_python: b1run.sh's interpreter (the shared venv for sqlglot, pygments, datasette)
    if name in ("sqlglot", "pygments", "datasette"):
        return VENV, None
    return os.path.join(W, "nrbench-venvs", name, "bin", "python"), os.path.join(W, "nr-deps-3.13")


def _common_env(v):
    return {"PROVISO_WORK": P2W, "RESCORE_RESULTS": RP, "NAMERTS_HOME": os.path.join(W, "NameRTS"),
            "TDAD_SRC": os.path.join(W, "TDAD", "tdad", "src"), "NAMERTS_WORKERS": "1", "PROVISO_WORKERS": "4",
            "PROVISO_TAG": TAG[v], "HOME": os.path.expanduser("~"),
            "PATH": os.path.expanduser("~/.local/bin") + ":/usr/local/bin:/usr/bin:/bin"}


def step_cmd(c, v, slot):
    """(unit properties, env, argv, working directory) of one step."""
    b, env = c["bench"], _common_env(v)
    wd = os.path.join(ROOT[v], "research", "v2") if v == "v2.6.0" and b in ("B1-H", "B3") else ROOT[v]
    if v == "v2.5.1" and b == "B1-H":
        wd = ROOT["v2.5.1h"]
    rel = "" if wd.endswith(os.path.join("research", "v2")) else "research/v2/"
    if v == "v2.5.1":
        env["PROVISO_PHASES"] = "1"
    if b == "B1":
        py, deps = b1_python(c["proj"])
        if deps:
            env["NAMERTS_DEPS"] = deps
        env.update({"B1_OUT": os.path.join(RP, "b1"), "PROVISO_TEST_TIMEOUT": "1800", "B1_PAIR_WORKERS": "1"})
        if c["proj"] == "datasette":
            env["TMPDIR"] = f"/dev/shm/proviso-tmp-part2-datasette"
            os.makedirs(env["TMPDIR"], exist_ok=True)
        props = ["-p", "CPUQuota=400%", "-p", "MemoryMax=24G", "-p", "Nice=10", "-p", "LimitNOFILE=65536"]
        if v == "v2.5.1":
            env["B1_IDS"] = c["commit"]
            have = sum(r.get("status") == "ok" for f in glob.glob(os.path.join(RP, "b1", c["proj"], "rows.w*.jsonl"))
                       for r in jl(f))
            argv = [py, rel + "b1.py", c["proj"], str(have + 1), "--workers", "1"]   # want: the worker stops at want ok rows
        else:
            argv = [py, rel + "valuerts_only.py", "b1", c["proj"], "--tag", "v2.6.0", "--ids", c["commit"]]
    elif b == "B1-H":
        env.update({"B1_OUT": os.path.join(RP, "heldout", "b1"), "HELDOUT_CHECK": "0", "B1_PAIR_WORKERS": "1",
                    "NAMERTS_DEPS": os.path.join(W, "nr-deps-3.12"), "HELDOUT_CAP_MB": "5120",
                    "HELDOUT_HARNESS2": ROOT["v2.5.1h"]})
        props = ["-p", "CPUQuota=500%", "-p", "MemoryMax=5120M", "-p", "OOMScoreAdjust=700", "-p", "Nice=10"]
        if v == "v2.5.1":
            env["B1_IDS"] = c["commit"]
            argv = [os.path.join(W, "heldout", c["proj"], "b1-venv", "bin", "python"), rel + "heldout_b1.py",
                    c["proj"], "50", "--workers", "1"]
        else:
            props = ["-p", "MemoryMax=6G", "-p", "CPUQuota=100%"]
            # v26_rerun matches B1 and held-out ids on their first 12 characters (smoke 2026-12-18: a full hash matched
            # nothing and the step ended 0 with no row)
            argv = [VENV26, "v26_rerun.py", "heldout", c["proj"], "--ids", c["commit"][:12]]
    elif b == "B1b":
        env.update({"NAMERTS_DEPS": os.path.join(W, "nr-deps-3.12"),
                    "PROVISO_TEST_TIMEOUT": str(SUITE_LIMIT.get(c["repo"], 1800))})
        props = ["-p", "CPUQuota=400%", "-p", "MemoryMax=24G", "-p", "Nice=10", "-p", "LimitNOFILE=65536"]
        if v == "v2.5.1":
            env["B1B_IDS"] = c["id"]
            argv = [VENV, rel + "b1b.py", "437", "--workers", "1", "--repos", c["repo"]]
        else:
            argv = [VENV, rel + "valuerts_only.py", "b1b", "--tag", "v2.6.0", "--ids", c["id"]]
    else:   # B3
        env.update({"NAMERTS_DEPS": os.path.join(W, "nr-deps-3.12"), "B3_OUT": os.path.join(RP, "b3"),
                    "PROVISO_TEST_TIMEOUT": str(SUITE_LIMIT.get(c["repo"], 1800))})
        props = ["-p", "CPUQuota=200%", "-p", "MemoryMax=4G", "-p", "OOMScoreAdjust=800", "-p", "OOMPolicy=continue",
                 "-p", "Nice=10"]
        if v == "v2.5.1":
            env["B3_ONLY"] = c["id"]
            argv = [VENV, "-u", rel + "b3.py", "run", str(10 + slot)]   # w10..w12: never the B3 lanes' marker files
        else:
            props = ["-p", "MemoryMax=6G", "-p", "CPUQuota=100%"]
            argv = [VENV26, "v26_rerun.py", "b3", c["repo"], "--ids", c["id"]]
    return props, env, argv, wd


# ------------------------------------------------------------------------------------------------------------ run

def swe_copy(c):
    """A fresh copy of the case's SWE environment (and the repository clone, once) in the Part 2 work folder."""
    iid = c["id"].split("::")[0]
    ver = next((json.loads(l).get("version") for l in open(os.path.join(W, "swe", "instances.jsonl"))
                if json.loads(l)["instance_id"] == iid), None)
    env = next((json.loads(l)["env"] for l in open(os.path.join(RES, "swe", "envs.jsonl"))
                if json.loads(l)["repo"] == c["repo"] and json.loads(l)["version"] == ver), None)
    if not env:
        raise RuntimeError(f"{iid}: no SWE environment for {c['repo']} {ver}")
    live, dst = os.path.join(W, "swe", "envs", env), os.path.join(P2W, "swe", "envs", env)
    rep = os.path.join(P2W, "swe", "repos", c["repo"])
    if not os.path.exists(rep) and os.path.isdir(os.path.join(W, "swe", "repos", c["repo"])):
        subprocess.run(["cp", "-a", os.path.join(W, "swe", "repos", c["repo"]), rep], check=True)
    import swe_envlock   # the live lock (this process runs with the live PROVISO_WORK)
    t = time.time()
    swe_envlock.hold(os.path.join(live, "bin", "python"), wait_busy=True, log=lambda *a: log(*a))
    try:
        if os.path.exists(dst):
            shutil.rmtree(dst)
        subprocess.run(["cp", "-a", live, dst], check=True)
    finally:
        swe_envlock.release()
    log(f"{c['bench']} {c['id']}: environment {env} copied ({round(time.time() - t, 1)} s incl. the lock wait)")
    return env


def finished():
    return {(x["id"], x["bench"], x["step"]): x for x in jl(os.path.join(STEPS, "finished.jsonl"))}


def run_step(c, v, slot):
    if v == "v2.5.1" and c["bench"] in ("B1b", "B3"):
        swe_copy(c)
    props, env, argv, wd = step_cmd(c, v, slot)
    unit = f"p2smoke-{slot}" if SMOKE else f"p2-{slot}"
    slice_ = "--slice=app.slice"
    if SMOKE:   # side slice as Track C and Track E's side queue; one recording process
        slice_ = "--slice=app-side.slice"
        props = ["-p", "MemoryMax=2G", "-p", "AllowedCPUs=5", "-p", "Nice=19", "-p", "CPUSchedulingPolicy=idle",
                 "-p", "IOSchedulingClass=idle", "-p", "LimitNOFILE=65536"]
        env["PROVISO_WORKERS"] = "1"
    subprocess.run(["systemctl", "--user", "reset-failed", unit], capture_output=True)
    cmd = (["systemd-run", "--user", "--wait", "--collect", f"--unit={unit}", slice_, "-p", "MemorySwapMax=0",
            *props, "-p", f"StandardOutput=append:{LOG}.{slot}", "-p", f"StandardError=append:{LOG}.{slot}",
            "-p", f"WorkingDirectory={wd}"] + [x for k, val in env.items() for x in ("-E", f"{k}={val}")] + argv)
    t0 = time.time()
    log(f"slot {slot} {c['bench']} {c['id']} {v} start ({' '.join(argv[1:])})")
    p = subprocess.run(cmd, capture_output=True, text=True)
    res = next((l.split(":", 1)[1].strip() for l in p.stderr.splitlines() if "Finished with result" in l), "")
    rec = {"bench": c["bench"], "id": c["id"], "step": v, "rc": p.returncode, "result": res,
           "killed": res in ("oom-kill", "signal") or "oom" in res, "secs": round(time.time() - t0, 1), "end": now(),
           "slot": slot, "argv": argv[1:], "wd": wd}
    # (2026-12-18, smoke) a step that ends 0 without writing the case's row is a failed step
    if not p.returncode and not rec["killed"] and v not in _rows().get((c["bench"], c["id"]), {}):
        rec["rc"], rec["result"] = 99, f"no {v} row written for the case"
    with _lock:
        with open(os.path.join(STEPS, "finished.jsonl"), "a") as fh:
            fh.write(json.dumps(rec) + "\n")
    log(f"slot {slot} {c['bench']} {c['id']} {v} exit {rec['rc']} result {rec['result'] or '-'} ({rec['secs']} s)")
    if rec["rc"] or rec["killed"]:
        alert(f"{c['bench']} {c['id']} {v} step ended rc {rec['rc']} result {rec['result'] or '-'}: recorded, not retried")
    return rec


def mem_mb():
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable"):
            return int(line.split()[1]) // 1024
    return 0


def trackf_open():
    a = subprocess.run(["pgrep", "-f", "lanes/trackf_block.sh"], capture_output=True).returncode == 0
    b = subprocess.run(["systemctl", "--user", "list-units", "--state=active", "--no-legend", "trackf-*"],
                       capture_output=True, text=True).stdout.strip()
    return a or bool(b)


def run():
    setup()
    todo = [c for c in cases()]
    busy, state = set(), {"slots": {}}
    done = finished()
    pending = [c for c in todo if (c["id"], c["bench"], "v2.6.0") not in done and
               not ((c["id"], c["bench"], "v2.5.1") in done and (done[(c["id"], c["bench"], "v2.5.1")]["rc"] or
                                                                 done[(c["id"], c["bench"], "v2.5.1")]["killed"]))]
    log(f"run: {len(pending)} of {len(todo)} cases to do, {WORKERS} workers, longest first")
    cv = threading.Condition()

    def worker(slot):
        while True:
            with cv:
                while True:
                    if not pending:
                        return
                    gate = (os.path.exists(os.path.join(OV, "part2.pause")) or mem_mb() < MEM_GATE_MB or trackf_open())
                    pick = None if gate else next((c for c in pending if c["key"] not in busy), None)
                    if pick:
                        pending.remove(pick)
                        busy.add(pick["key"])
                        break
                    cv.wait(60)
            try:
                d = finished()
                r = d.get((pick["id"], pick["bench"], "v2.5.1"))
                if r is None:
                    r = run_step(pick, "v2.5.1", slot)
                if not (r["rc"] or r["killed"]) and (pick["id"], pick["bench"], "v2.6.0") not in d:
                    run_step(pick, "v2.6.0", slot)
            finally:
                with cv:
                    busy.discard(pick["key"])
                    cv.notify_all()
            time.sleep(30)   # the next start sees this case's memory

    ts = [threading.Thread(target=worker, args=(i,)) for i in range(WORKERS)]
    for i, t in enumerate(ts):
        t.start()
        time.sleep(120 if i < WORKERS - 1 else 0)   # starts spread out: the memory gate sees each case's growth
    for t in ts:
        t.join()
    log("run: every case has been tried")


# ------------------------------------------------------------------------------------------------------------ collect

def _rows():
    """{(bench, id): {"v2.5.1": row, "v2.6.0": row}} from the Part 2 results folder."""
    got = {}

    def put(bench, rid, v, r):
        got.setdefault((bench, rid), {})[v] = r
    for f in glob.glob(os.path.join(RP, "b1", "*", "rows.w*.jsonl")):
        for r in jl(f):
            put("B1", f"{f.split(os.sep)[-2]}/{r['id']}", "v2.5.1", r)
    for f in glob.glob(os.path.join(RP, "b1", "*", "valuerts-v2.6.0", "rows.jsonl")):
        for r in jl(f):
            put("B1", f"{f.split(os.sep)[-3]}/{r['id']}", "v2.6.0", r)
    for f in glob.glob(os.path.join(RP, "heldout", "b1", "*", "rows.w*.jsonl")):
        for r in jl(f):
            put("B1-H", f"{f.split(os.sep)[-2]}/{r['id']}", "v2.5.1", r)
    for f in glob.glob(os.path.join(RP, "heldout", "b1", "*", "rerun-v2.6.0", "rows.jsonl")):
        for r in jl(f):
            put("B1-H", f"{f.split(os.sep)[-3]}/{r['id']}", "v2.6.0", r)
    for f in glob.glob(os.path.join(RP, "b1b", "rows.w*.jsonl")):
        for r in jl(f):
            put("B1b", r.get("instance_id") or r["id"], "v2.5.1", r)
    for r in jl(os.path.join(RP, "b1b", "valuerts-v2.6.0", "rows.jsonl")):
        put("B1b", r.get("instance_id") or r["id"], "v2.6.0", r)
    for f in glob.glob(os.path.join(RP, "b3", "rows.w*.jsonl")):
        for r in jl(f):
            put("B3", r["id"], "v2.5.1", r)
    for r in jl(os.path.join(RP, "b3", "rerun-v2.6.0", "rows.jsonl")):
        put("B3", r["id"], "v2.6.0", r)
    return got


def _entry(row, sc, tool):
    e = ((row or {}).get(sc) or {}).get("tools", {}).get(tool)
    if e is None:
        return None
    if NOT_IN_HISTORY in str(e.get("reason") or ""):
        return {"not_valid": f"refused: {e.get('reason')}"}
    return e


def _scs(bench):
    return {"B1": ("S", "F"), "B1-H": ("S", "F"), "B1b": ("R",), "B3": ("A",)}[bench]


def collect():
    os.makedirs(OUTD, exist_ok=True)
    plan = json.load(open(os.path.join(RES, "audit", "sample_plan.json")))
    rows, done = _rows(), finished()
    # copies of every Part 2 row file (the selections side files and phases files stay in the work folder; each row's
    # `selections` names its side file relative to it)
    for f in (glob.glob(os.path.join(RP, "b1", "**", "*.jsonl"), recursive=True) +
              glob.glob(os.path.join(RP, "heldout", "b1", "**", "*.jsonl"), recursive=True) +
              glob.glob(os.path.join(RP, "b1b", "rows.w*.jsonl")) + glob.glob(os.path.join(RP, "b1b", "valuerts-v2.6.0", "*.jsonl")) +
              glob.glob(os.path.join(RP, "b3", "rows.w*.jsonl")) + glob.glob(os.path.join(RP, "b3", "rerun-v2.6.0", "*.jsonl"))):
        d = os.path.join(OUTD, "rows", os.path.relpath(f, RP))
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(f, d)
    out = []
    for c in cases():
        k = (c["bench"], c["id"] if c["bench"] != "B1b" else c["id"])
        rr = rows.get(k, {})
        x = {"bench": c["bench"], "id": c["id"],
             "steps": {v: {kk: (done.get((c["id"], c["bench"], v)) or {}).get(kk) for kk in ("rc", "result", "secs")}
                       for v in ("v2.5.1", "v2.6.0")},
             "status": (rr.get("v2.5.1") or {}).get("status")}
        for sc in _scs(c["bench"]):
            for v in ("v2.5.1", "v2.6.0"):
                e = _entry(rr.get(v), sc, "proviso")
                if e is not None:
                    x.setdefault("proviso", {}).setdefault(sc, {})[v] = (
                        e if "not_valid" in e else {kk: e.get(kk) for kk in ("selected", "missed", "missed_visible", "full")})
        out.append(x)
    cov = []
    for e in plan["rerun_entries_covered"]:
        bench = "B1b" if e["bench"].startswith("B1b") else e["bench"]
        rr = rows.get((bench, e["id"]), {}).get("v2.5.1")
        fresh = _entry(rr, e["scenario"], e["tool"])
        cov.append({**e, "fresh": None if fresh is None else
                    {kk: fresh.get(kk) for kk in ("selected", "missed", "missed_visible", "full", "not_valid", "error")}})
    s = {"written": now(), "roots": {v: json.load(open(os.path.join(P2, f"root-{v}.json"))) for v in ROOT
                                     if os.path.exists(os.path.join(P2, f"root-{v}.json"))},
         "cases": out, "rerun_entries_covered": cov,
         "steps_failed": [x for x in done.values() if x["rc"] or x["killed"]]}
    json.dump(s, open(os.path.join(OUTD, "summary.json"), "w"), indent=1)
    n = sum(1 for x in out if x["steps"]["v2.6.0"]["rc"] == 0)
    L = ["# Audit Part 2: fresh runs", "", f"Written {s['written']} by research/v2/part2_run.py collect.", "",
         f"- Cases with both steps done: {n} of {len(out)}; failed or killed steps: {len(s['steps_failed'])}.",
         "- Phase timing: results/stats/PHASES_PART2.md (phases.py part2 on these rows).",
         "- The 7 re-run entries with no stored selection: `rerun_entries_covered` in summary.json, the fresh entry beside.", ""]
    open(os.path.join(OUTD, "PART2.md"), "w").write("\n".join(L))
    # phases report on the fresh rows
    subprocess.run([sys.executable, os.path.join(HERE, "phases.py"), "part2",
                    os.path.join(RP, "b1", "*", "rows.w*.jsonl"), os.path.join(RP, "heldout", "b1", "*", "rows.w*.jsonl"),
                    os.path.join(RP, "b1b", "rows.w*.jsonl"), os.path.join(RP, "b3", "rows.w*.jsonl")],
                   env={**os.environ, "PROVISO_WORK": P2W, "RESCORE_RESULTS": STATS_RES})
    print("\n".join(L))


def status():
    done = finished()
    cs = cases()
    for v in ("v2.5.1", "v2.6.0"):
        ok = sum(1 for c in cs if (done.get((c["id"], c["bench"], v)) or {}).get("rc") == 0)
        print(f"{v}: {ok} of {len(cs)} steps ok")
    print("failed:", [(x["bench"], x["id"], x["step"], x["result"]) for x in done.values() if x["rc"] or x["killed"]])


def smoke(bench, cid):
    global SMOKE
    if not os.environ.get("PART2_HOME"):
        sys.exit("smoke: set PART2_HOME to a throwaway folder")
    if any(c["bench"] == bench and c["id"] == cid for c in cases()):
        sys.exit("smoke: that case is in the Part 2 sample; take one outside it")
    SMOKE = True
    proj = cid.split("/")[0] if bench in ("B1", "B1-H") else cid.split("::")[0].rsplit("-", 1)[0]
    SMOKE_PROJ.update({proj, f"b1b-{proj}", f"b3-{proj}"})
    os.makedirs(os.path.join(STATS_RES, "stats"), exist_ok=True)
    setup()
    c = {"bench": bench, "id": cid, "proj": proj, "commit": cid.split("/")[1] if "/" in cid else None, "repo": proj,
         "key": proj, "est_s": 0, "sympy": False}
    def quiet():   # (user, 2026-12-18) smoke steps pause during a Track F block, as the other side jobs
        while trackf_open():
            time.sleep(60)
    quiet()
    r = run_step(c, "v2.5.1", 9)
    if not (r["rc"] or r["killed"]):
        quiet()
        run_step(c, "v2.6.0", 9)
    collect()   # the 76 cases have no rows here; this runs the collect code on the throwaway folder
    rr = _rows().get((bench, cid), {})
    for sc in _scs(bench):
        for v in ("v2.5.1", "v2.6.0"):
            e = _entry(rr.get(v), sc, "proviso")
            print(f"smoke {sc} {v}:", None if e is None else {k: e.get(k) for k in ("selected", "missed", "full", "not_valid")})
    print("smoke steps:", [x for x in finished().values()])


def plan():
    cs = cases()
    for c in cs:
        print(f"{c['bench']:5} {c['id'][:70]:70} {c['key']:28} {c['est_s'] / 3600:5.2f} h")
    print(f"{len(cs)} cases, serial {sum(c['est_s'] for c in cs) / 3600:.1f} h")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["smoke"] and len(a) == 3:
        smoke(a[1], a[2])
    else:
        {"setup": setup, "plan": plan, "run": run, "collect": collect, "status": status}.get(a[0] if a else "",
                                                                                          lambda: sys.exit(__doc__))()
