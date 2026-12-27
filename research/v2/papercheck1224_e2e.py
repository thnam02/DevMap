"""papercheck1224_e2e.py (user, 24 Dec; PAPER_CHECKS_1224 follow-up 1): the first selection after a recording by the
final tool (proviso-v2.6.2, 47a42433, worktree ~/devmap-v262, its src imported first), for the 608 B1 S items of Track F
(trackf.items(), bench b1, scenario S). PLAN.md's end-to-end share ("Cost": cold incl. base) applied to the final tool.

Per item, as a v2.6.2 recording followed by the developer's change and the first selection:
  1. the item's tree at the pair's parent P (harness steps: --shared clone, plain_checkout, b1.to_parent, the
     project's sync, b1.use_targets), its .dc-engine removed;
  2. the warming step alone, in a new process: impact.warm_base(tree, stored map, the project's interpreter), the call
     a v2.6.2 recording makes at its end (record._warm_base: tree at the recorded commit, nothing edited); it writes
     the per-base caches (base snapshot, import-only pass, computed-lookup patterns, name index) under .dc-engine;
     timed apart (not part of the share);
  3. the scenario's change applied (b1.apply_source: HEAD stays at P, .dc-engine kept);
  4. one cold selection in a new process with those caches present (no .dc-engine removal), Track F's child rules
     otherwise: the stored map loaded and timed apart, the call timed whole (`first_s`) with its parts (trackf.Phases:
     base snapshot, import-only pass, per-base analyses, changed snapshot, rest), both clocks.
The selection is compared with Track F's stored v2.6.2 selection for the item (<work>/trackf/v262/b1/<p>/<id>/S/
v2.6.2.selection.json; tree paths renamed to <tree> on both sides) and with the stored v2.6.0 selection (trackf
stored_files; Track E's side file).
Interpreters as Track F (trackf.setup): the project's; pylint's environment is a copy (/dev/shm/pc1224/venv-pylint,
via trackf's PROVISO_PY_PYLINT) because its sync installs the commit's pinned astroid. Trees in /dev/shm/pc1224/e2e
(never on C:), one project at a time, removed after the project. Environment of both children: trackf.env_for("v2.6.2").

Block rules: the driver runs in a systemd scope named pc1224-timing-e2e-* (other jobs' gates read it as a timing
block); it starts after 300 s with 1-minute load under 1.0 and no other unit using CPU (over 0.5 s in 10 s; a job
waiting at its gate is idle), records load and units at the start, before every item and at the end, samples other units every 30 s,
and waits between items while C: has less than 12.5 GiB free (C_MIN; logged).

  papercheck1224_e2e.py test            the first item only; prints its comparison (the full run refuses unless
                                        the test row exists and equals Track F's v2.6.2 selection)
  papercheck1224_e2e.py run [P ...]     every item (or the projects'), rows to results/papercheck1224/e2e_final_rows.jsonl
  papercheck1224_e2e.py report          results/TRACKF_E2E_FINAL.md + results/trackf_e2e_final.json
  papercheck1224_e2e.py child KIND JOB  internal (warm | select)
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WT262 = os.path.expanduser("~/devmap-v262")
C262 = "47a4243395ab19f62e881fe64fb1a26951486ca3"
RES = os.path.join(HERE, "results")
OUTD = os.path.join(RES, "papercheck1224")
ROWS = os.path.join(OUTD, "e2e_final_rows.jsonl")
TESTROW = os.path.join(OUTD, "e2e_final_test.json")
SHM = "/dev/shm/pc1224"
E2E = os.path.join(SHM, "e2e")
PYLINT_COPY = os.path.join(SHM, "venv-pylint")
C_MIN = 12.5
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
V262_LOG = os.path.expanduser("~/proviso-logs/v262.log")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(*a):
    print(now(), *a, flush=True)


def c_free():
    s = os.statvfs("/mnt/c")
    return round(s.f_bavail * s.f_frsize / 2 ** 30, 2)


# ------------------------------------------------------------------------------------------------ child

def child(kind, job):
    sys.path[:0] = [os.path.join(WT262, "src"), HERE]
    from dc_engine import impact as I, importstate as IS
    assert os.path.realpath(I.__file__).startswith(os.path.realpath(WT262) + os.sep), I.__file__
    assert os.path.realpath(IS.__file__).startswith(os.path.realpath(WT262) + os.sep), IS.__file__
    import trackf as T
    j = json.load(open(job))
    b1m, PL, py = T.setup("b1", j["project"])
    PL.PY = py
    tree = j["tree"]
    sd = os.path.join(tree, I.STATE_DIR)
    out = {"kind": kind, "pid": os.getpid(), "python": sys.executable, "fix": os.environ.get("PROVISO_FIX"),
           "impact": I.__file__, "caches_before": sorted(os.listdir(sd)) if os.path.isdir(sd) else []}
    t, tm = time.time(), time.monotonic()
    cov = PL.jload(j["map"])
    out["map_load_s"], out["map_load_mono_s"] = round(time.time() - t, 3), round(time.monotonic() - tm, 3)
    if kind == "warm":
        t, tm = time.time(), time.monotonic()
        snap = I.warm_base(tree, cov, PL.PY)
        out.update({"warm_s": round(time.time() - t, 3), "warm_mono_s": round(time.monotonic() - tm, 3),
                    "base_snapshot": snap is not None})
    else:
        ph = T.Phases(I, IS)
        try:
            t, tm = time.time(), time.monotonic()
            sel, why = I.selection(tree, cov, PL.PY)
            first, first_m = time.time() - t, time.monotonic() - tm
            parts, parts_m = ph.take(first, first_m)
        finally:
            ph.close()
        pb = sum(parts[k] for k in T.PER_BASE)
        out.update({"first_s": round(first, 3), "first_mono_s": round(first_m, 3),
                    "per_base_parts_s": round(pb, 3), "parts": parts, "parts_mono": parts_m, "full": sel is None,
                    "reason": why.get("reason"), "selected_raw": None if sel is None else len(sel)})
        json.dump(None if sel is None else sorted(sel), open(j["sel_out"], "w"))
    out["caches_after"] = sorted(os.listdir(sd)) if os.path.isdir(sd) else []
    json.dump(out, open(j["out"][kind] + ".new", "w"))
    os.replace(j["out"][kind] + ".new", j["out"][kind])


# ------------------------------------------------------------------------------------------------ driver

def units():
    import trackf as T
    return T.others()


def v262_waiting():
    try:
        last = [ln for ln in open(V262_LOG).read().splitlines() if ln.strip()][-1]
    except (OSError, IndexError):
        return False
    return " WAIT before " in last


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


def busy():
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


def state():
    r = subprocess.run(["ps", "-eo", "pid,pcpu,etimes,comm", "--sort=-pcpu"], capture_output=True, text=True)
    return {"at": now(), "loadavg": [round(x, 2) for x in os.getloadavg()], "units": units(),
            "v262_waiting": v262_waiting(), "c_free_gib": c_free(), "top": r.stdout.splitlines()[1:6]}


def quiet(settle_s=300):
    since = None
    while True:
        la, o = os.getloadavg()[0], busy()
        if la >= 1.0 or o:
            if since is not None:
                log("quiet: not quiet:", o or f"load {la:.2f}")
            since = None
        elif since is None:
            since = time.monotonic()
        elif time.monotonic() - since >= settle_s:
            return state()
        time.sleep(10)


class Watch:
    """Units that used CPU (busy()) while the block ran, sampled every 30 s (busy() compares with its last reading)."""

    def __init__(self):
        self.seen, self.stop = {}, threading.Event()
        self.t = threading.Thread(target=self.loop, daemon=True)
        self.t.start()

    def loop(self):
        while not self.stop.wait(30):
            for u in busy():
                self.seen.setdefault(u, now())

    def end(self):
        self.stop.set()
        self.t.join(5)
        return self.seen


def c_gate():
    said = False
    while c_free() < C_MIN:
        if not said:
            log(f"C: {c_free()} GiB free, under {C_MIN}: waiting")
            said = True
        time.sleep(60)


def b1_items():
    import trackf as T
    return [(k, x) for k, x in enumerate(T.items()) if x[0] == "b1" and x[3] == "S"]


def retree(ids, tree):
    if ids is None:
        return None
    rx = re.compile(re.escape(tree.rstrip("/")) + r"(?=/|$)")
    return sorted({rx.sub("<tree>", n) for n in ids})


def track_f_tree(PL):
    return os.path.join(PL.WORK, "trees", "trackf")


def cmp(mine, ref):
    if mine is None or ref is None:
        return {"equal": mine is None and ref is None, "full_suite": [mine is None, ref is None]}
    a, b = set(mine), set(ref)
    return {"equal": a == b, "more": len(a - b), "fewer": len(b - a), "examples_more": sorted(a - b)[:5],
            "examples_fewer": sorted(b - a)[:5]}


def run_item(k, item, rel, block):
    import trackf as T
    bench, p, i, sc, r, st = item
    b1m, PL, py = T.setup(bench, p)
    PL.PY = py
    tree = os.path.join(E2E, p, "tree")
    if not os.path.isdir(os.path.join(tree, ".git")):
        os.makedirs(os.path.dirname(tree), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", PL.src_repo(), tree], check=True)
    PL.plain_checkout(tree, r["parent"])
    PL.git(tree, "checkout", "-q", "-f", r["parent"], check=True)
    b1m.use_targets(tree)
    if PL.CFG.get("sync"):
        PL.CFG["sync"](tree, py)
    b1m.to_parent(tree, r["parent"])
    shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
    d = os.path.join(SHM, "e2ejobs", p, re.sub(r"[^A-Za-z0-9_.-]+", "_", i))
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    job = os.path.join(d, "job.json")
    json.dump({"project": p, "id": i, "tree": tree, "map": T.map_of(bench, p, r, PL),
               "sel_out": os.path.join(d, "selection.json"),
               "out": {"warm": os.path.join(d, "warm.json"), "select": os.path.join(d, "select.json")}}, open(job, "w"))
    env = T.env_for("v2.6.2", rel)
    rec = {"k": k, "key": f"{bench}/{p}/{i}/{sc}", "project": p, "id": i, "parent": r["parent"], "block": block,
           "at": now(), "state": state(), "tool_commit": C262}
    for kind in ("warm", "apply", "select"):
        if kind == "apply":
            t = time.time()
            b1m.apply_source(tree, r["parent"], i)
            rec["apply_s"] = round(time.time() - t, 3)
            continue
        t, tm = time.time(), time.monotonic()
        c = subprocess.run([py, os.path.abspath(__file__), "child", kind, job], cwd=HERE, env=env, capture_output=True,
                           text=True)
        rec[kind] = {"rc": c.returncode, "process_s": round(time.time() - t, 3),
                     "process_mono_s": round(time.monotonic() - tm, 3),
                     "stderr": c.stderr[-1500:] if c.returncode else None,
                     **(json.load(open(json.load(open(job))["out"][kind])) if c.returncode == 0 else {})}
    mine = json.load(open(os.path.join(d, "selection.json"))) if rec["select"].get("rc") == 0 else "error"
    if mine != "error":
        m = retree(mine, tree)
        ref_f = os.path.join(W, "trackf", "v262", bench, p, re.sub(r"[^A-Za-z0-9_.-]+", "_", i), sc,
                             "v2.6.2.selection.json")
        if os.path.exists(ref_f):
            rec["vs_trackf_v262"] = cmp(m, retree(json.load(open(ref_f)), track_f_tree(PL)))
        else:
            rec["vs_trackf_v262"] = {"stored": "missing", "file": ref_f}
        sf = T.stored_files(bench, p, r, st, sc, PL)["v2.6.0"]
        rec["vs_stored_v260"] = _cmp_side(m, sf, PL)
    b1m.to_parent(tree, r["parent"])
    shutil.rmtree(d, ignore_errors=True)
    return rec


def _cmp_side(m, sf, PL):
    f, key = sf
    stj = (json.load(open(os.path.join(PL.BASE_WORK, f))) if f and os.path.exists(os.path.join(PL.BASE_WORK, f))
           else {})
    if key not in stj:
        return {"stored": "missing", "file": f}
    ref = stj[key]
    rx = re.compile(re.escape(os.path.abspath(PL.BASE_WORK)) + r"/[^/\s\[\]]+/trees/[^/\s\[\]]+")
    return cmp(m, None if ref is None else sorted({rx.sub("<tree>", n) for n in ref}))


def prepare_pylint_env():
    src = os.path.join(W, "nrbench-venvs", "pylint")
    if not os.path.exists(os.path.join(PYLINT_COPY, "bin", "python")):
        os.makedirs(SHM, exist_ok=True)
        subprocess.run(["cp", "-a", src, PYLINT_COPY + ".new"], check=True)
        os.replace(PYLINT_COPY + ".new", PYLINT_COPY)
    os.environ["PROVISO_PY_PYLINT"] = os.path.join(PYLINT_COPY, "bin", "python")


def release():
    import trackf as T
    return T.release()


def drive(which, projects=None):
    os.makedirs(OUTD, exist_ok=True)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.path.insert(0, HERE)
    import trackf as T
    if T.git(WT262, "rev-parse", "HEAD") != C262 or T.git(WT262, "status", "--porcelain", "--", "src"):
        sys.exit(f"{WT262} is not a clean proviso-v2.6.2")
    prepare_pylint_env()
    rel = release()
    its = b1_items()
    if which == "test":
        its = its[:1]
    else:
        t = json.load(open(TESTROW)) if os.path.exists(TESTROW) else {}
        if not (t.get("vs_trackf_v262") or {}).get("equal"):
            sys.exit("run refused: no test row equal to Track F's v2.6.2 selection (papercheck1224_e2e.py test)")
        done = set()
        if os.path.exists(ROWS):
            for ln in open(ROWS):
                x = json.loads(ln)
                if x.get("select", {}).get("rc") == 0 and x.get("warm", {}).get("rc") == 0:
                    done.add(x["key"])
        its = [(k, x) for k, x in its if (not projects or x[1] in projects) and f"b1/{x[1]}/{x[2]}/S" not in done]
    c_gate()
    block = time.strftime("E%Y%m%dT%H%M%SZ", time.gmtime())
    log("block", block, which, len(its), "items: settling")
    q0 = quiet()
    meta = {"block": block, "which": which, "start": q0, "cpus": sorted(os.sched_getaffinity(0)),
            "kernel": os.uname().release, "items": len(its)}
    w = Watch()
    cur = None
    try:
        for k, x in its:
            c_gate()
            p = x[1]
            if cur and p != cur:
                shutil.rmtree(os.path.join(E2E, cur), ignore_errors=True)
            cur = p
            rec = run_item(k, x, rel, block)
            if which == "test":
                json.dump(rec, open(TESTROW, "w"), indent=1)
            else:
                with open(ROWS, "a") as fh:
                    fh.write(json.dumps(rec) + "\n")
            log(f"[{k}] {rec['key']} warm {rec['warm'].get('warm_s')} first {rec['select'].get('first_s')} "
                f"per-base {rec['select'].get('per_base_parts_s')} vs TrackF {(rec.get('vs_trackf_v262') or {}).get('equal')}")
    finally:
        if cur:
            shutil.rmtree(os.path.join(E2E, cur), ignore_errors=True)
        seen = w.end()
        meta.update({"end": state(), "others_seen": seen, "discarded": bool(seen)})
        with open(os.path.join(OUTD, "e2e_final_blocks.jsonl"), "a") as fh:
            fh.write(json.dumps(meta) + "\n")
        log("block", block, "end", "DISCARDED: " + ", ".join(seen) if seen else "kept")


# ------------------------------------------------------------------------------------------------ report

def report():
    import statistics as st
    sys.path.insert(0, HERE)
    blocks = [json.loads(ln) for ln in open(os.path.join(OUTD, "e2e_final_blocks.jsonl"))]
    disc = {b["block"] for b in blocks if b.get("discarded")}
    rows = {}
    for ln in open(ROWS):
        x = json.loads(ln)
        if x["block"] not in disc and x["select"].get("rc") == 0 and x["warm"].get("rc") == 0:
            rows[x["key"]] = x
    prev = json.load(open(os.path.join(RES, "trackf_e2e.json")))
    import trackf_e2e as TE   # noqa: F401  (the same case set: re-derived below as trackf_e2e does)
    import paper_checks as PC
    import stats_ab as SA
    PC.with_rowset("v2.6.0")
    c26 = {f"b1/{c['project']}/{c['id']}/S": c for c in SA.load("v2.6.0")[0] if c["bench"] == "B1"}
    c25 = {f"b1/{c['project']}/{c['id']}/S": c for c in PC._LOAD("v2.5.1")[0] if c["bench"] == "B1"}
    tf = TE.last_ok(["rows.jsonl", "rows_makeup.jsonl"])
    v262 = TE.last_ok(["rows_v262.jsonl"])

    def ent(c, t):
        return (((c or {}).get("row") or {}).get("S") or {}).get("tools", {}).get(t)
    items, miss = [], []
    for k, d in sorted(tf.items()):
        c6, c5 = c26.get(k), c25.get(k)
        p6, tm = ent(c6, "proviso"), ent(c5, "testmon")
        u6, u5 = (c6 or {}).get("row", {}).get("universe_s"), (c5 or {}).get("row", {}).get("universe_s")
        e6, e62, et, mine = d.get("v2.6.0"), (v262.get(k) or {}).get("v2.6.2"), d.get("testmon"), rows.get(k)
        if not (p6 and tm and u6 and u5 and e6 and et and mine and p6.get("test_s") is not None
                and tm.get("test_s") is not None):
            miss.append(k)
            continue
        items.append({"key": k, "project": k.split("/")[1], "universe_s": u6, "universe_s_v251_row": u5,
                      "vr_test_s": p6["test_s"], "tm_test_s": tm["test_s"], "tm_selection_s": et["selection_s"],
                      "vr_per_change_s": e6["per_change_s"], "vr_incl_base_s": e6["incl_base_s"],
                      "vr262_per_change_s": (e62 or {}).get("per_change_s"),
                      "vr262_incl_base_s": (e62 or {}).get("incl_base_s"),
                      "first_s": mine["select"]["first_s"], "first_per_base_s": mine["select"]["per_base_parts_s"],
                      "warm_s": mine["warm"]["warm_s"], "equal_trackf": (mine.get("vs_trackf_v262") or {}).get("equal")})
    SEL = {"ValueRTS v2.6.0, per change (TRACKF_E2E)": "vr_per_change_s",
           "ValueRTS v2.6.0, cold incl. base (TRACKF_E2E)": "vr_incl_base_s",
           "ValueRTS v2.6.2, per change (TRACKF_E2E)": "vr262_per_change_s",
           "ValueRTS v2.6.2, cold incl. base (TRACKF_E2E)": "vr262_incl_base_s",
           "ValueRTS v2.6.2, first selection after recording (this run)": "first_s", "testmon": "tm_selection_s"}

    def share(x, n):
        s = x[SEL[n]]
        if s is None:
            return None
        if n == "testmon":
            return (s + x["tm_test_s"]) / x["universe_s_v251_row"]
        return (s + x["vr_test_s"]) / x["universe_s"]

    def summ(xs, n):
        v = [a for a in (share(x, n) for x in xs) if a is not None]
        s = [x[SEL[n]] for x in xs if x[SEL[n]] is not None]
        return {"n": len(v), "median": st.median(v) if v else None, "mean": st.mean(v) if v else None,
                "over_100": sum(a > 1 for a in v), "sel_median_s": st.median(s) if s else None,
                "sel_mean_s": st.mean(s) if s else None}
    us = sorted(x["universe_s"] for x in items)
    t1, t2 = us[len(us) // 3], us[2 * len(us) // 3]
    bands = {f"small (universe_s < {t1:.1f} s)": [x for x in items if x["universe_s"] < t1],
             f"middle ({t1:.1f} to {t2:.1f} s)": [x for x in items if t1 <= x["universe_s"] < t2],
             f"large (>= {t2:.1f} s)": [x for x in items if x["universe_s"] >= t2]}
    res = {"items": len(items), "missing": miss, "all": {n: summ(items, n) for n in SEL},
           "bands": {b: {n: summ(xs, n) for n in SEL} | {"items": len(xs)} for b, xs in bands.items()},
           "faster_slower": {}, "projects": {},
           "selection_equal_trackf_v262": sum(1 for x in items if x["equal_trackf"]),
           "selection_differs": [x["key"] for x in items if not x["equal_trackf"]],
           "warm_s_median": st.median(x["warm_s"] for x in items) if items else None,
           "first_per_base_s_median": st.median(x["first_per_base_s"] for x in items) if items else None,
           "blocks": blocks, "trackf_e2e_check": {n: prev["all"].get(n.replace(" (TRACKF_E2E)", ""), {}).get("median")
                                                 for n in SEL if "TRACKF_E2E" in n}}
    for n in [n for n in SEL if n != "testmon"]:
        pr = [(share(x, n), share(x, "testmon")) for x in items if share(x, n) is not None]
        res["faster_slower"][n] = {"n": len(pr), "faster": sum(a < b for a, b in pr), "slower": sum(a > b for a, b in pr),
                                   "equal": sum(a == b for a, b in pr)}
    for p in sorted({x["project"] for x in items}):
        xs = [x for x in items if x["project"] == p]
        res["projects"][p] = {"items": len(xs), "universe_s_median": st.median(x["universe_s"] for x in xs),
                              **{n: summ(xs, n) for n in SEL}}
    pct = lambda v: "-" if v is None else f"{100 * v:.1f}%"  # noqa: E731
    f3 = lambda v: "-" if v is None else f"{v:.3f}"  # noqa: E731
    NEW = "ValueRTS v2.6.2, first selection after recording (this run)"
    L = ["# End-to-end share with the final tool: the first selection after a recording (B1 scenario S)", "",
         "Generated by `research/v2/papercheck1224_e2e.py report` (user, 24 Dec; PAPER_CHECKS_1224 follow-up 1). "
         "PLAN.md's measure (\"Cost\": end-to-end share = (selection time + `test_s`) / `universe_s`, ValueRTS's cold "
         "time incl. the base) applied to the final tool as it is used: a v2.6.2 recording warms the per-base caches "
         "at its end (impact.warm_base), so the first selection after it is a cold process that finds those caches. "
         "Per item: tree at the parent, the warming step alone in a new process (stored map), the change applied, one "
         "cold selection in a new process with the caches present, timed whole (map load apart, as Track F). `test_s` "
         "and `universe_s` and testmon's figures are TRACKF_E2E.md's (same case set and sources).", "",
         f"Items: {len(items)} (missing: {len(miss)}). Selection equal to Track F's stored v2.6.2 selection: "
         f"{res['selection_equal_trackf_v262']} of {len(items)}"
         + (f"; differs: {', '.join(res['selection_differs'])}" if res["selection_differs"] else "") + ".",
         f"Warming step alone, median {f3(res['warm_s_median'])} s (not in the share); per-base parts inside the "
         f"first selection (cache reads), median {f3(res['first_per_base_s_median'])} s.", "",
         "| Setting | Items | Median share | Mean share | Over 100% | Selection median s | Selection mean s |",
         "|---|---|---|---|---|---|---|"]
    for n, s in res["all"].items():
        L.append(f"| {'**' + n + '**' if n == NEW else n} | {s['n']} | {pct(s['median'])} | {pct(s['mean'])} | "
                 f"{s['over_100']} | {f3(s['sel_median_s'])} | {f3(s['sel_mean_s'])} |")
    L += ["", "Faster / slower than testmon on the same item (end-to-end time):", "",
          "| ValueRTS setting | Items | Faster | Slower | Equal |", "|---|---|---|---|---|"]
    for n, s in res["faster_slower"].items():
        L.append(f"| {n} | {s['n']} | {s['faster']} | {s['slower']} | {s['equal']} |")
    L += ["", "By suite size (terciles of `universe_s`, as TRACKF_E2E.md):", "",
          "| Band | Items | Setting | Median share | Mean share | Over 100% | Selection median s |",
          "|---|---|---|---|---|---|---|"]
    for b, d in res["bands"].items():
        for n in SEL:
            s = d[n]
            L.append(f"| {b} | {d['items']} | {n} | {pct(s['median'])} | {pct(s['mean'])} | {s['over_100']} | "
                     f"{f3(s['sel_median_s'])} |")
    L += ["", "Per project, median / mean share:", "",
          "| Project | Items | v2.6.0 per change | v2.6.0 cold incl. base | v2.6.2 first after recording | testmon |",
          "|---|---|---|---|---|---|"]
    for p, d in res["projects"].items():
        a, b, c, t = (d["ValueRTS v2.6.0, per change (TRACKF_E2E)"], d["ValueRTS v2.6.0, cold incl. base (TRACKF_E2E)"],
                      d[NEW], d["testmon"])
        L.append(f"| {p} | {d['items']} | {pct(a['median'])} / {pct(a['mean'])} | {pct(b['median'])} / "
                 f"{pct(b['mean'])} | {pct(c['median'])} / {pct(c['mean'])} | {pct(t['median'])} / {pct(t['mean'])} |")
    L += ["", "Conditions: " + "; ".join(
        f"block {b['block']} ({b['which']}, {b['items']} items): start load {b['start']['loadavg']}, C: "
        f"{b['start']['c_free_gib']} GiB, end load {b['end']['loadavg']}, other units seen: "
        f"{', '.join(b['others_seen']) or 'none'}{' (DISCARDED)' if b.get('discarded') else ''}" for b in blocks) + ".",
        "", "Rows: results/papercheck1224/e2e_final_rows.jsonl; JSON: results/trackf_e2e_final.json."]
    open(os.path.join(RES, "TRACKF_E2E_FINAL.md"), "w").write("\n".join(L) + "\n")
    json.dump(res, open(os.path.join(RES, "trackf_e2e_final.json"), "w"), indent=1)
    print("\n".join(L))


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "child":
        child(a[1], a[2])
    elif a[0] in ("test", "run"):
        drive(a[0], a[1:])
    elif a[0] == "report":
        report()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
