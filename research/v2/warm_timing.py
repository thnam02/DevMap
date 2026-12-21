"""warm_timing.py (user, 2026-12-21): ValueRTS's recording and first-selection times with the tagged tool
(proviso-v2.6.1: base snapshot warmed at the end of recording), one quiet block on the PC, all 18 projects, Track F's
block rules (trackf.settle: 5 quiet minutes first; trackf.Watch: discarded if another unit ran) and settings
(trackf.setup: interpreter, datasette's tmpfs; 4 recording processes; held-out in their network namespace).

Per project, on Track F's recording pair (the project's first recordings.jsonl row), each step in a fresh process:
  record     one recording at the pair's parent, warming on; the warming (impact.warm_base) is timed inside it, so
             record_s = with warming, warm_s = the added seconds, record_s - warm_s = without warming (warming runs
             after the map is written and changes nothing before it). Both clocks.
  selection  the pair's change (scenario S) applied, then 3 x 2 selections, alternating:
             warm  .dc-engine as the recording left it (the first selection a user makes);
             cold  .dc-engine removed first (Track F's definition: the selection takes the base snapshot itself).
             All six selections must be equal; needs_base says whether this change reads the base snapshot at all.
testmon's times are not touched. Rows: results/warm_base/timing.jsonl; blocks: timing_blocks.jsonl. Written before its
numbers.
  warm_timing.py block [--dry DIR PROJECT...]   (dry: no settling, rows to DIR; to test the script, never reported)
  warm_timing.py report                         results/warm_base/TIMING.md
  warm_timing.py step record|select JOB         internal
"""
from __future__ import annotations

import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import trackf as T  # noqa: E402

TAG = "proviso-v2.6.1"
WT = os.path.expanduser("~/devmap-v261")   # the worktree at the tag (checked)
OUT = os.path.join(HERE, "results", "warm_base")
WORKD = os.path.join(T.W, "warm_timing")
B1 = "pvlib loguru datasette pygments sqlglot seaborn sphinx pylint xarray dask sqlalchemy sympy".split()
HO = "networkx boto3 fsspec packaging s3transfer urllib3".split()
REPS = 3


def tagged():
    """The tool's modules from the tag's worktree, in place of the harness checkout's."""
    import pipeline as PL
    import b1
    src = os.path.join(WT, "src")
    for m in [m for m in sys.modules if m.split(".")[0] == "dc_engine"]:
        del sys.modules[m]
    sys.path.insert(0, src)
    from dc_engine import impact as I
    from dc_engine import importstate as IS
    from dc_engine import record as REC
    assert all(os.path.realpath(m.__file__).startswith(os.path.realpath(src)) for m in (I, IS, REC))
    PL.I, PL.IS, PL.REC, b1.I = I, IS, REC, I
    return I, IS


def step(kind, job):
    j = json.load(open(job))
    b1m, PL, py = T.setup(j["bench"], j["project"])
    I, IS = tagged()
    PL.PY = py
    tree = j["tree"]
    out = {"python": py, "tmpdir": os.environ.get("TMPDIR"), "warm_base_env": os.environ.get("PROVISO_WARM_BASE")}
    import resource
    out["nofile"] = list(resource.getrlimit(resource.RLIMIT_NOFILE))
    if kind == "record":
        b1m.use_targets(tree)
        import recwatch as RW
        RW.begin = lambda o, attempt: f"warmtiming-{os.getpid()}"
        w, orig = {}, I.warm_base

        def timed(*a, **k):
            t, tm = time.time(), time.monotonic()
            r = None
            try:
                r = orig(*a, **k)
                return r
            finally:
                w.update({"warm_s": round(time.time() - t, 3), "warm_mono_s": round(time.monotonic() - tm, 3),
                          "warm_ok": r is not None})
        I.warm_base = timed
        t, tm = time.time(), time.monotonic()
        cov = b1m.covmap_at(tree, j["map"], j["parent"], T.RECORD_PROCS)
        out.update({"record_s": round(time.time() - t, 3), "record_mono_s": round(time.monotonic() - tm, 3), **w,
                    "map_tests": sum(1 for k in cov if not k.startswith("__")), "stalls": PL.LAST_STALLS[0]})
    else:
        t, tm = time.time(), time.monotonic()
        cov = PL.jload(j["map"])
        out["map_load_s"] = round(time.time() - t, 3)
        ph = T.Phases(I, IS)
        try:
            t, tm = time.time(), time.monotonic()
            sel, why = I.selection(tree, cov, PL.PY)
            s, m = time.time() - t, time.monotonic() - tm
            parts, _ = ph.take(s, m)
        finally:
            ph.close()
        out.update({"selection_s": round(s, 3), "selection_mono_s": round(m, 3), "parts": parts, "full": sel is None,
                    "selected": None if sel is None else sorted(sel), "reason": why.get("reason")})
    json.dump(out, open(j["result"], "w"))


def child(kind, doc, d):
    doc = {**doc, "result": os.path.join(d, "result.json")}
    job = os.path.join(d, "job.json")
    json.dump(doc, open(job, "w"))
    if os.path.exists(doc["result"]):
        os.remove(doc["result"])
    _, _, py = T.setup(doc["bench"], doc["project"])
    e = {k: v for k, v in os.environ.items() if k not in ("PROVISO_FIX", "PROVISO_WARM_BASE", "PROVISO_OFF", "PROVISO_MODE")}
    r = subprocess.run(T.netns_prefix(doc["bench"], doc["project"]) + [py, os.path.abspath(__file__), "step", kind, job],
                       cwd=HERE, env=e, capture_output=True, text=True)
    got = T.jl(doc["result"]) or {}
    return {"rc": r.returncode, **got, **({"stderr": r.stderr[-1500:]} if r.returncode else {})}


def project(bench, name, rid, row, bid, outdir):
    b1m, PL, py = T.setup(bench, name)
    os.environ.pop("TMPDIR", None) if name != "datasette" else None
    tree = PL.make_tree("warm-timing", row["parent"])
    b1m.use_targets(tree)
    if PL.CFG.get("sync"):
        PL.CFG["sync"](tree, py)
    b1m.to_parent(tree, row["parent"])
    state, d = os.path.join(tree, ".dc-engine"), os.path.join(WORKD, bench, name)
    shutil.rmtree(state, ignore_errors=True)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    doc = {"bench": bench, "project": name, "tree": tree, "parent": row["parent"], "map": os.path.join(d, "covmap.json")}
    rec = {"block": bid, "at": T.now(), "bench": bench, "project": name, "id": rid, "tag": TAG,
           "commit": T.git(WT, "rev-parse", "HEAD"), "record": child("record", doc, d), "selections": []}
    base = os.path.join(state, "importstate_base.json")
    rec["cache_written"] = os.path.exists(base)
    kept = os.path.join(d, "dc-engine-after-recording")
    if rec["record"]["rc"] == 0:
        shutil.copytree(state, kept)
        b1m.apply_source(tree, row["parent"], rid)
        sels = []
        for i in range(REPS):
            for how in ("warm", "cold") if i % 2 == 0 else ("cold", "warm"):
                shutil.rmtree(state, ignore_errors=True)
                if how == "warm":
                    shutil.copytree(kept, state)
                s = child("select", doc, d)
                sels.append(s.pop("selected", "none"))
                rec["selections"].append({"how": how, "rep": i, "selected": len(sels[-1]) if isinstance(sels[-1], list) else None, **s})
        rec["selections_equal"] = all(x == sels[0] for x in sels)
        rec["needs_base"] = any(s.get("parts", {}).get("a_base_snapshot", 0) > 0.0 for s in rec["selections"] if s["how"] == "cold")
        b1m.to_parent(tree, row["parent"])
    with open(os.path.join(outdir, "timing.jsonl"), "a") as fh:
        fh.write(json.dumps(rec, default=str) + "\n")
    T.log(bench, name, rec["record"].get("record_s"), rec["record"].get("warm_s"),
          [(s["how"], s.get("selection_s")) for s in rec["selections"]], "equal", rec.get("selections_equal"))
    shutil.rmtree(d, ignore_errors=True)
    PL.reset(tree)
    os.environ.pop("TMPDIR", None)


def block(a):
    dry = a[0] == "--dry" if a else False
    outdir = a[1] if dry else OUT
    names = a[2:] if dry else B1 + HO
    tag = T.git(T.DEV, "rev-parse", TAG + "^{commit}")
    if T.git(WT, "rev-parse", "HEAD") != tag or T.git(WT, "status", "--porcelain", "--", "src"):
        sys.exit(f"{WT} is not a clean checkout of {TAG}")
    first = {}
    for r in T.lines("recordings.jsonl"):
        first.setdefault((r["bench"], r["project"]), r["id"])
    rows = {(b, p, i): r for b, p, i, sc, r, st in T.items()}
    bid = time.strftime("W%Y%m%dT%H%M%SZ", time.gmtime())
    os.makedirs(outdir, exist_ok=True)

    def blk(doc):
        with open(os.path.join(outdir, "timing_blocks.jsonl"), "a") as fh:
            fh.write(json.dumps({"block": bid, **doc}) + "\n")
    if not dry:
        T.log("warm_timing", bid, "settling")
        T.settle()
    blk({"start": T.clocks(), "units_start": T.others(), **T.meminfo()})
    w = T.Watch()
    fail = []
    try:
        for n in names:
            b = "heldout" if n in HO else "b1"
            try:
                project(b, n, first[(b, n)], rows[(b, n, first[(b, n)])], bid, outdir)
            except Exception as e:  # noqa: BLE001
                fail.append(n)
                T.log("FAIL", n, repr(e)[:500])
    finally:
        seen = w.end()
        blk({"end": T.clocks(), "units_end": T.others(), "others_seen": seen, **T.meminfo(), "failed": fail,
             "discarded": bool(seen) and not dry})
        T.log("warm_timing", bid, "end", "DISCARDED" if seen and not dry else "kept", "failed", fail)
    sys.exit(3 if fail else 0)


def report():
    rd = lambda f: [json.loads(x) for x in open(os.path.join(OUT, f)) if x.strip()]  # noqa: E731
    bad = {b["block"] for b in rd("timing_blocks.jsonl") if b.get("end") and b["discarded"]}
    kept = {b["block"] for b in rd("timing_blocks.jsonl") if b.get("end")} - bad
    rows = {}
    for r in rd("timing.jsonl"):
        if r["block"] in kept and r["record"]["rc"] == 0 and all(s["rc"] == 0 for s in r["selections"]):
            rows[r["project"]] = r
    old = {}
    for r in T.lines("recordings.jsonl"):
        if r["version"] == "v2.5.1" and r["rc"] == 0 and (r.get("result") or {}).get("record_s"):
            old[r["project"]] = r["result"]["record_s"]
    L = [f"# Recording and first selection with `{TAG}` (warm_timing.py)", "",
         f"One quiet block on the PC ({', '.join(sorted({r['block'] for r in rows.values()}))}), Track F's rules and recording pairs, 4 recording "
         f"processes. {len(rows)} of 18 projects. The added time is measured inside the same recording (warming runs after the map is "
         "written). First selection: median of 3, one pair per project (scenario S). \"No\" under *needs base*: this pair's change does "
         "not read the base snapshot, so warming cannot shorten its selection.", "",
         "| project | recording without warming, s | added by warming, s | with warming, s | added, % | Track F recording (v2.5.1), s | "
         "first selection, warmed, s | not warmed, s | needs base | selections equal |", "|---|---|---|---|---|---|---|---|---|---|"]
    tot = [0, 0]
    for p in B1 + HO:
        if p not in rows:
            L.append(f"| {p} | missing |" + " |" * 8)
            continue
        r = rows[p]
        a, w = r["record"]["record_s"], r["record"]["warm_s"]
        m = {h: statistics.median(s["selection_s"] for s in r["selections"] if s["how"] == h) for h in ("warm", "cold")}
        tot[0] += a - w
        tot[1] += w
        L.append(f"| {p} | {a - w:.1f} | {w:.1f} | {a:.1f} | {100 * w / (a - w):.1f} | {old.get(p, 0):.1f} | {m['warm']:.2f} | "
                 f"{m['cold']:.2f} | {'yes' if r['needs_base'] else 'no'} | {'yes' if r['selections_equal'] else 'NO'} |")
    if rows:
        L.append(f"| sum | {tot[0]:.1f} | {tot[1]:.1f} | {sum(tot):.1f} | {100 * tot[1] / tot[0]:.1f} | | | | | |")
    p = os.path.join(OUT, "TIMING.md")
    open(p + ".new", "w").write("\n".join(L) + "\n")
    os.replace(p + ".new", p)
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["step"]:
        step(a[1], a[2])
    elif a[:1] == ["block"]:
        block(a[1:])
    elif a[:1] == ["report"]:
        report()
    else:
        sys.exit(__doc__)
