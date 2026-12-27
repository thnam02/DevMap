"""warm_timing.py (user, 2026-12-21; 2026-12-22: with proviso-v2.6.2, which warms the base snapshot, the import-only pass
and the two per-base analyses at the end of recording): ValueRTS's recording and first-selection times with the tagged
tool, one quiet block on the PC, all 18 projects, Track F's
block rules (trackf.settle: 5 quiet minutes first; trackf.Watch: discarded if another unit ran) and settings
(trackf.setup: interpreter, datasette's tmpfs; 4 recording processes; held-out in their network namespace).

Pair per project (user, 2026-12-21: a pair Track F timed): Track F's recording pair if its change reads the base snapshot
(Track F timed a base snapshot there), else the project's first pair in Track F's order that does; on a pair that does
not read it, warming could not show. Per pair, each step in a fresh process:
  record     one recording at the pair's parent, warming on; the warming (impact.warm_base) is timed inside it, so
             record_s = with warming, warm_s = the added seconds, record_s - warm_s = without warming (warming runs
             after the map is written and changes nothing before it). Both clocks.
  record_off (user, 2026-12-22: "recording seconds with and without warming") one more recording at the parent before
             it, in its own fresh process, with PROVISO_WARM_BASE=0: recording without warming measured, not derived.
             Its .dc-engine is removed before the warmed recording.
  selection  the pair's change (scenario S) applied, then 3 x 2 selections, alternating:
             warm  .dc-engine as the recording left it (the first selection a user makes);
             cold  .dc-engine removed first (Track F's definition: the selection takes the base snapshot itself).
             second  right after each warm one, in another fresh process, everything the first left in place: the state
                   Track F's per-change figure stands for, measured (not asked for; a control).
             All selections must be equal; needs_base says whether this change reads the base snapshot at all.
Report (rules fixed before the block, 2026-12-21): Track F's stored per_change_s of v2.6.0 for that pair ("base already
analysed": the call without the base snapshot, the import-only pass and the per-base analyses) beside the medians of warm
and cold. "Matches" = the warm median is within 10% of the stored figure or within 0.1 s of it, whichever is wider. The
same rule compares two controls: cold against Track F's whole call (does this block reproduce Track F?), and warm against
per_change_s + import-only pass + per-base analyses (warming takes the base snapshot only, so a first selection still
does those two).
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

TAG = "proviso-v2.6.2"     # (user, 2026-12-22) the final tool
WT = os.path.expanduser("~/devmap-v262")   # the worktree at the tag (checked)
OUT = os.path.join(HERE, "results", "warm_base2")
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
    if kind in ("record", "record_off"):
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


def child(kind, doc, d, extra=None):
    doc = {**doc, "result": os.path.join(d, "result.json")}
    job = os.path.join(d, "job.json")
    json.dump(doc, open(job, "w"))
    if os.path.exists(doc["result"]):
        os.remove(doc["result"])
    _, _, py = T.setup(doc["bench"], doc["project"])
    e = {k: v for k, v in os.environ.items() if k not in ("PROVISO_FIX", "PROVISO_WARM_BASE", "PROVISO_OFF", "PROVISO_MODE")}
    e.update(extra or {})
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
           "commit": T.git(WT, "rev-parse", "HEAD"), "selections": []}
    off_map = os.path.join(d, "covmap_off.json")    # a map of its own: the warmed recording must not reuse it
    rec["record_off"] = child("record_off", {**doc, "map": off_map}, d, {"PROVISO_WARM_BASE": "0"})
    rec["record_off"]["cache_written"] = os.path.exists(os.path.join(state, "importstate_base.json"))   # must be False
    shutil.rmtree(state, ignore_errors=True)
    if os.path.exists(off_map):
        os.remove(off_map)
    rec["record"] = child("record", doc, d)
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
                for h in (how, "second") if how == "warm" else (how,):
                    s = child("select", doc, d)
                    sels.append(s.pop("selected", "none"))
                    rec["selections"].append({"how": h, "rep": i, "selected": len(sels[-1]) if isinstance(sels[-1], list) else None, **s})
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


def stored():
    """{(bench, project): {id: v2.6.0's stored S selection}} of Track F, kept blocks, in its order."""
    disc = {b["block"] for b in T.lines("blocks.jsonl") if b.get("end") and b.get("discarded")}
    out = {}
    for r in sorted(T.lines("rows.jsonl"), key=lambda r: (r["k"], r["at"])):
        v = r["settings"].get("v2.6.0") or {}
        if r["block"] not in disc and r["sc"] == "S" and v.get("rc") == 0 and "per_change_s" in v:
            out.setdefault((r["bench"], r["project"]), {})[r["id"]] = {**v, "block": r["block"]}
    return out


def pick():
    """{(bench, project): (id, is it Track F's recording pair)}"""
    first, st, out = {}, stored(), {}
    for r in T.lines("recordings.jsonl"):
        first.setdefault((r["bench"], r["project"]), r["id"])
    for k, i in first.items():
        need = [x for x, v in st[k].items() if v["parts"]["a_base_snapshot"] > 0]
        out[k] = (i, True) if i in need else (need[0], False)
    return out


def block(a):
    dry = a[0] == "--dry" if a else False
    outdir = a[1] if dry else OUT
    names = a[2:] if dry else B1 + HO
    tag = T.git(T.DEV, "rev-parse", TAG + "^{commit}")
    if T.git(WT, "rev-parse", "HEAD") != tag or T.git(WT, "status", "--porcelain", "--", "src"):
        sys.exit(f"{WT} is not a clean checkout of {TAG}")
    first = {k: v[0] for k, v in pick().items()}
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
        if r["block"] in kept and r["record"]["rc"] == 0 and r.get("record_off", {}).get("rc") == 0 and \
                all(s["rc"] == 0 for s in r["selections"]):
            rows[r["project"]] = r
    old, st, pk = {}, stored(), pick()
    for r in T.lines("recordings.jsonl"):
        if r["version"] == "v2.5.1" and r["rc"] == 0 and (r.get("result") or {}).get("record_s"):
            old[r["project"]] = r["result"]["record_s"]
    ok = lambda x, ref: abs(x - ref) <= max(0.1 * ref, 0.1)  # noqa: E731
    med = lambda r, h, k="selection_s": statistics.median(s[k] for s in r["selections"] if s["how"] == h)  # noqa: E731
    yn = lambda b: "yes" if b else "NO"  # noqa: E731
    A, B_, C, n, tot = [], [], [], [0, 0, 0, 0], [0, 0]
    for p in B1 + HO:
        k = ("heldout" if p in HO else "b1", p)
        if p not in rows:
            for t, w in ((A, 9), (B_, 6), (C, 8)):
                t.append(f"| {p} | missing |" + " |" * (w - 2))
            continue
        r, v = rows[p], st[k][rows[p]["id"]]
        q = v["parts"]
        rest = v["per_change_s"] + q["a_import_funcs"] + q["a_base_analyses"]
        w, c, s2 = med(r, "warm"), med(r, "cold"), med(r, "second")
        m = [ok(w, v["per_change_s"]), ok(w, rest), ok(c, v["incl_base_s"]), ok(s2, v["per_change_s"])]
        n = [a + b for a, b in zip(n, m)]
        runs = lambda h: ", ".join(f"{s['selection_s']:.2f}" for s in r["selections"] if s["how"] == h)  # noqa: E731,B023
        A.append(f"| {p} | {r['id'][:10]} | {v['per_change_s']:.2f} | {w:.2f} ({runs('warm')}) | {c:.2f} ({runs('cold')}) | "
                 f"{'matches' if m[0] else 'DOES NOT MATCH'} | {w - v['per_change_s']:+.2f} | {yn(r['selections_equal'])} | "
                 f"{yn(all(s['parts']['a_base_snapshot'] < 0.5 * statistics.median(x['parts']['a_base_snapshot'] for x in r['selections'] if x['how'] == 'cold') for s in r['selections'] if s['how'] == 'warm') and r['cache_written'])} |")
        B_.append(f"| {p} | {rest:.2f} | {w:.2f}: {'matches' if m[1] else 'does not match'} | {v['incl_base_s']:.2f} | "
                  f"{c:.2f}: {'matches' if m[2] else 'does not match'} | {s2:.2f}: {'matches' if m[3] else 'does not match'} |")
        a, ws = r["record"]["record_s"], r["record"]["warm_s"]
        tot = [tot[0] + a - ws, tot[1] + ws]
        off = r["record_off"]["record_s"]
        C.append(f"| {p} | {off:.1f} | {a - ws:.1f} | {ws:.1f} | {a:.1f} | {a - off:+.1f} | {100 * ws / (a - ws):.1f} | " +
                 (f"{old.get(p, 0):.1f} |" if pk[k][1] else "other pair |"))
    L = [f"# Recording and first selection with `{TAG}` (warm_timing.py)", "",
         f"Quiet block on the PC ({', '.join(sorted({r['block'] for r in rows.values()}))}), Track F's rules, 4 recording processes; {len(rows)} of 18 "
         "projects, one pair each, a pair Track F timed whose change reads the base snapshot. Seconds; medians of 3, the runs in brackets. "
         "Matches: within 10% or 0.1 s of the stored figure (rule fixed before the block).", "",
         f"## 1. Does the first selection with the warmed base match Track F's stored figure? {n[0]} of {len(rows)} projects", "",
         "| project | pair | Track F, base already analysed | first selection, warmed base | first selection, no warming | warmed against stored | "
         "difference, s | selections equal | read the cached base |", "|---|---|---|---|---|---|---|---|---|", *A, "",
         f"## 2. Controls: warmed against stored + the two steps v2.6.1 did not warm {n[1]}, no warming against Track F's whole call {n[2]}, "
         f"second selection against stored {n[3]} (of {len(rows)})", "",
         "Designed for v2.6.1, which warmed the base snapshot only. v2.6.2 also warms the import-only pass and the per-base analyses, so its "
         "expectation is section 1 (stored per-change figure); the first column is kept as designed, for reference.", "",
         "| project | stored + import-only pass + base analyses | warmed | Track F, whole call | no warming | second selection, against stored per-change |",
         "|---|---|---|---|---|---|", *B_, "",
         "## 3. Recording", "", "Without warming: a recording of its own with PROVISO_WARM_BASE=0, measured. Derived: the warmed recording less the "
         "warming timed inside it (warming runs after the map is written).", "",
         "| project | without warming, measured | without warming, derived | added by warming | with warming | with less measured without | added, % | Track F recording (v2.5.1) |",
         "|---|---|---|---|---|---|---|---|", *C]
    if rows:
        offs = sum(r["record_off"]["record_s"] for r in rows.values())
        L.append(f"| sum | {offs:.1f} | {tot[0]:.1f} | {tot[1]:.1f} | {sum(tot):.1f} | {sum(tot) - offs:+.1f} | {100 * tot[1] / tot[0]:.1f} | |")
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
