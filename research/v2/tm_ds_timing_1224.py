"""tm_ds_timing_1224.py (user, 24 Dec 2026 ~18:20Z, item 1): testmon's complete recording on B1 datasette, timed.

"testmon on datasette, complete recording with the plugin: time the recording and the selections for B1's 52 pairs in
a quiet block; then regenerate TRACKF_E2E_FINAL.md's testmon row and the recording table's datasette cell."

The recording is the 24 Dec re-recording's, unchanged: tm_cwdguard_1224.record (pipeline.testmon with the harness
plugin plug/cwdguard.py, PROVISO_TESTMON_CWDGUARD=1), the shared venv (fingerprint checked against the rows' env), the
pair's tree at P built as tm_cwdguard_1224.b1_case builds it (--shared clone, plain_checkout, b1.to_parent,
b1.use_targets), TMPDIR on tmpfs (tm_cwdguard_1224.set_tmp), open-file limit 65536. The selection is Track F's testmon
step on the new database: scenario S applied (b1.apply_source), tm_cwdguard_1224.select (pipeline.testmon_select).
Each timed step runs in a new process (Track F's rule), timed inside on both clocks (wall *_s, monotonic *_mono_s) and
as a whole process. The new database is checked against the plain run (tm_cwdguard_1224.db_check: complete = no plain
test without a record) and deleted after the item (the re-recording's database is the one kept). The selection is
compared (tree paths renamed) with the re-recording's stored S selection (testmon-cwdguard-20261224/S_selections.json).
Items: the 52 B1 datasette pairs of the re-recording (tm_cwdguard_1224.all_cases), in Track F's order (trackf.items()).

Block rules as papercheck1224_e2e (its quiet(), busy(), state(), Watch, c_gate): the driver runs in a systemd scope named
pc1224-timing-tmds-* inside a tmux session named pc1224-timing-tmds (other jobs' gates read either as a timing block);
it starts after 300 s with 1-minute load under 1.0 and no other unit using CPU, records load and units at the start,
before every item and at the end, samples other units every 30 s (a block in which another unit used CPU is marked
discarded), waits between items while C: has less than 12.5 GiB free.

Outputs: results/papercheck1224/tm_ds_timing_rows.jsonl (one line per item), tm_ds_timing_blocks.jsonl,
tm_ds_timing_test.json (the test item). Reports (`report`): results/TRACKF_E2E_FINAL.md and results/trackf_e2e_final.json
regenerated (papercheck1224_e2e.report's tables, testmon twice: the 24 Dec re-recorded rows with these selection times
for datasette, and the old row beside, labelled), and results/TRACKF_RECORDINGS.md (Track F's recording per project,
results/trackf/recordings.jsonl, last kept recording per project and tool; datasette's testmon cell from this block,
the old cell beside). Nothing stored is changed; the old reports are kept under dated names by the caller.

  tm_ds_timing_1224.py plan                 the items (no tree, no run)
  tm_ds_timing_1224.py test                 the first item only, in a block, to tm_ds_timing_test.json
  tm_ds_timing_1224.py run                  every item not yet done in a kept block
  tm_ds_timing_1224.py report               the reports
  tm_ds_timing_1224.py child KIND JOB       internal (record | select)
"""
from __future__ import annotations

import json
import os
import re
import resource
import shutil
import statistics as st
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
OUTD = os.path.join(RES, "papercheck1224")
ROWS = os.path.join(OUTD, "tm_ds_timing_rows.jsonl")
BLOCKS = os.path.join(OUTD, "tm_ds_timing_blocks.jsonl")
TESTROW = os.path.join(OUTD, "tm_ds_timing_test.json")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
WI = 9   # tm_cwdguard_1224's worker folder /dev/shm/pc1224tm/w9 (its own run used w0-w3)
PROJ = "datasette"
NEWSEL = "testmon-cwdguard-20261224"


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(*a):
    print(now(), *a, flush=True)


def jl(p):
    return [json.loads(x) for x in open(p) if x.strip()] if os.path.exists(p) else []


# ------------------------------------------------------------------------------------------------ child

def child(kind, job):
    resource.setrlimit(resource.RLIMIT_NOFILE, (65536, resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    import b1
    import pipeline as PL
    import tm_cwdguard_1224 as TC
    j = json.load(open(job))
    b1.use(PROJ)
    PL.PY = TC.B1_PY[PROJ]
    TC.set_tmp(WI)
    out = {"kind": kind, "pid": os.getpid(), "python": PL.PY, "harness_python": sys.executable,
           "tmpdir": os.environ.get("TMPDIR")}
    if kind == "record":
        t, tm = time.time(), time.monotonic()
        db, info = TC.record(j["tree"], WI)
        out.update({"record_s": round(time.time() - t, 3), "record_mono_s": round(time.monotonic() - tm, 3),
                    "db": db, "info": info})
    else:
        t, tm = time.time(), time.monotonic()
        sel = TC.select(j["tree"], j["db"])
        out.update({"selection_s": round(time.time() - t, 3), "selection_mono_s": round(time.monotonic() - tm, 3),
                    "inner_secs": sel.get("secs"), "status": sel.get("status"), "error": sel.get("error"),
                    "collect_errors": sel.get("errs"), "selected": None if "got" not in sel else len(sel["got"])})
        json.dump(sel.get("got"), open(j["sel_out"], "w"))
    json.dump(out, open(j["out"][kind] + ".new", "w"))
    os.replace(j["out"][kind] + ".new", j["out"][kind])


# ------------------------------------------------------------------------------------------------ items

def items():
    """[(k, case)] of the 52 B1 datasette pairs, in Track F's order (k = Track F's place)."""
    import papercheck1224_e2e as E
    import tm_cwdguard_1224 as TC
    cs = {c[2]: c for c in TC.all_cases() if c[0] == "B1" and c[1] == PROJ}
    order = [(k, x[2]) for k, x in E.b1_items() if x[1] == PROJ]
    out = [(k, cs[i]) for k, i in order if i in cs]
    missing = sorted(set(cs) - {i for _, i in order}) + [i for _, i in order if i not in cs]
    return out, missing


def stored_new_selection(d):
    """The re-recording's stored S selection (tree paths renamed), or None."""
    import tm_cwdguard_1224 as TC
    f = os.path.join(d, NEWSEL, "S_selections.json")
    x = json.load(open(f)) if os.path.exists(f) else None
    if x is None or x.get("testmon") is None:
        return None
    return sorted({TC.norm(n) for n in x["testmon"]})


def run_item(k, case, block):
    import b1
    import papercheck1224_e2e as E
    import pipeline as PL
    import tm_cwdguard_1224 as TC
    bench, proj, cid, row, stored, d, db_old = case
    b1.use(PROJ)
    PL.PY = TC.B1_PY[PROJ]
    p = row["parent"]
    tree = os.path.join(TC.wdir(WI), f"tmds-{PROJ}")
    TC.clone_tree(PL.src_repo(), tree)
    PL.plain_checkout(tree, p)
    b1.to_parent(tree, p)
    b1.use_targets(tree)
    jd = os.path.join(TC.SHM, "tmdsjobs", cid[:12])
    shutil.rmtree(jd, ignore_errors=True)
    os.makedirs(jd)
    job = os.path.join(jd, "job.json")
    spec = {"tree": tree, "db": None, "sel_out": os.path.join(jd, "selection.json"),
            "out": {"record": os.path.join(jd, "record.json"), "select": os.path.join(jd, "select.json")}}
    json.dump(spec, open(job, "w"))
    rec = {"k": k, "key": f"b1/{PROJ}/{cid}/S", "project": PROJ, "id": cid, "parent": p, "block": block, "at": now(),
           "state": E.state()}
    py = sys.executable
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for kind in ("record", "apply", "select"):
        if kind == "apply":
            t = time.time()
            b1.apply_source(tree, p, cid)
            rec["apply_s"] = round(time.time() - t, 3)
            continue
        t, tm = time.time(), time.monotonic()
        c = subprocess.run([py, os.path.abspath(__file__), "child", kind, job], cwd=HERE, env=env, capture_output=True,
                           text=True)
        rec[kind] = {"rc": c.returncode, "process_s": round(time.time() - t, 3),
                     "process_mono_s": round(time.monotonic() - tm, 3),
                     "stderr": c.stderr[-1500:] if c.returncode else None,
                     **(json.load(open(spec["out"][kind])) if c.returncode == 0 else {})}
        if kind == "record":
            db = rec["record"].get("db")
            if c.returncode != 0 or not db:
                break
            rec["database_check"], _ = TC.db_check(db, d)
            rec["complete"] = rec["database_check"].get("plain_not_recorded") == 0
            spec["db"] = db
            json.dump(spec, open(job, "w"))
    if (rec.get("select") or {}).get("rc") == 0:
        mine = json.load(open(spec["sel_out"]))
        ref = stored_new_selection(d)
        if mine is None or ref is None:
            rec["vs_rerecording"] = {"equal": mine is None and ref is None, "missing": [mine is None, ref is None]}
        else:
            a, b = {TC.norm(n) for n in mine}, set(ref)
            rec["vs_rerecording"] = {"equal": a == b, "more": len(a - b), "fewer": len(b - a),
                                     "examples": sorted(a ^ b)[:6]}
    b1.to_parent(tree, p)
    if spec.get("db"):
        for s in ("", "-wal", "-shm"):
            if os.path.exists(spec["db"] + s):
                os.remove(spec["db"] + s)
    rec["leftover_killed"] = TC.cleanup(WI)
    shutil.rmtree(jd, ignore_errors=True)
    rec["ok"] = bool((rec.get("record") or {}).get("rc") == 0 and (rec.get("select") or {}).get("rc") == 0
                     and rec.get("complete") and (rec["record"].get("info") or {}).get("exit") in (0, 1))
    return rec


def env_check():
    import b1
    import pipeline as PL
    import tm_cwdguard_1224 as TC
    b1.use(PROJ)
    PL.PY = TC.B1_PY[PROJ]
    b1._FP = None
    return b1.fingerprint()


def drive(which):
    import papercheck1224_e2e as E
    import tm_cwdguard_1224 as TC
    os.makedirs(OUTD, exist_ok=True)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    its, missing = items()
    if missing or len(its) != 52:
        sys.exit(f"items: {len(its)}, not matched: {missing}")
    fp = env_check()
    hs = {c[3].get("env", {}).get("hash") for _, c in its}
    if hs != {fp["hash"]}:
        sys.exit(f"environment fingerprint {fp['hash']} differs from the rows' {hs}")
    if which == "test":
        its = its[:1]
    else:
        t = json.load(open(TESTROW)) if os.path.exists(TESTROW) else {}
        if not (t.get("ok") and (t.get("vs_rerecording") or {}).get("equal")):
            sys.exit("run refused: no ok test row equal to the re-recording's selection (tm_ds_timing_1224.py test)")
        disc = {b["block"] for b in jl(BLOCKS) if b.get("discarded")}
        done = {x["key"] for x in jl(ROWS) if x.get("ok") and x["block"] not in disc}
        its = [(k, c) for k, c in its if f"b1/{PROJ}/{c[2]}/S" not in done]
    E.c_gate()
    block = time.strftime("M%Y%m%dT%H%M%SZ", time.gmtime())
    log("block", block, which, len(its), "items: settling")
    q0 = E.quiet()
    meta = {"block": block, "which": which, "start": q0, "cpus": sorted(os.sched_getaffinity(0)),
            "kernel": os.uname().release, "items": len(its), "env": fp}
    log("block", block, "quiet: start")
    w = E.Watch()
    try:
        for k, c in its:
            E.c_gate()
            rec = run_item(k, c, block)
            if which == "test":
                json.dump(rec, open(TESTROW, "w"), indent=1)
            else:
                with open(ROWS, "a") as fh:
                    fh.write(json.dumps(rec) + "\n")
            r, s = rec.get("record") or {}, rec.get("select") or {}
            log(f"[{k}] {c[2][:12]} record {r.get('record_s')} s (exit {(r.get('info') or {}).get('exit')}, "
                f"complete {rec.get('complete')}) select {s.get('selection_s')} s, equal "
                f"{(rec.get('vs_rerecording') or {}).get('equal')}, ok {rec['ok']}")
    finally:
        shutil.rmtree(os.path.join(TC.wdir(WI), f"tmds-{PROJ}"), ignore_errors=True)
        seen = w.end()
        meta.update({"end": E.state(), "others_seen": seen, "discarded": bool(seen)})
        with open(BLOCKS, "a") as fh:
            fh.write(json.dumps(meta) + "\n")
        log("block", block, "end", "DISCARDED: " + ", ".join(seen) if seen else "kept")


def plan():
    its, missing = items()
    print(len(its), "items; not matched:", missing)
    for k, c in its[:3] + its[-2:]:
        print(k, c[2][:12], c[3]["parent"][:12], c[5])
    print("env", env_check(), "rows' env", {c[3].get("env", {}).get("hash") for _, c in its})


# ------------------------------------------------------------------------------------------------ report

def timed():
    disc = {b["block"] for b in jl(BLOCKS) if b.get("discarded")}
    out = {}
    for x in jl(ROWS):
        if x.get("ok") and x["block"] not in disc:
            out[x["key"]] = x
    return out


def dist(v):
    v = [a for a in v if a is not None]
    return {"n": len(v), "median": round(st.median(v), 3) if v else None, "mean": round(st.mean(v), 3) if v else None,
            "total": round(sum(v), 1) if v else None, "min": min(v) if v else None, "max": max(v) if v else None}


def report():
    import papercheck1224_e2e as E
    import paper_numbers_20261224 as PN
    import trackf_e2e as TE
    T = timed()
    blocks = [b for b in jl(BLOCKS) if b.get("which") == "run"]
    if len(T) != 52:
        sys.exit(f"{len(T)} timed items, not 52")
    # the cases as PAPER_NUMBERS_20261224 reads them: testmon's re-recorded entries substituted
    cases, _ = PN.load_paper()
    c26 = {f"b1/{c['project']}/{c['id']}/S": c for c in cases if c["bench"] == "B1"}
    c25 = {f"b1/{c['project']}/{c['id']}/S": c for c in PN._ORIG_LOAD("v2.5.1")[0] if c["bench"] == "B1"}
    tf = TE.last_ok(["rows.jsonl", "rows_makeup.jsonl"])
    v262 = TE.last_ok(["rows_v262.jsonl"])
    edisc = {b["block"] for b in jl(os.path.join(OUTD, "e2e_final_blocks.jsonl")) if b.get("discarded")}
    first = {x["key"]: x for x in jl(os.path.join(OUTD, "e2e_final_rows.jsonl"))
             if x["block"] not in edisc and x["select"].get("rc") == 0 and x["warm"].get("rc") == 0}

    def ent(c, t):
        return (((c or {}).get("row") or {}).get("S") or {}).get("tools", {}).get(t)
    items_, miss = [], []
    for k, d in sorted(tf.items()):
        c6, c5 = c26.get(k), c25.get(k)
        p6, tmn, tmo = ent(c6, "proviso"), ent(c6, "testmon"), ent(c5, "testmon")
        u6, u5 = (c6 or {}).get("row", {}).get("universe_s"), (c5 or {}).get("row", {}).get("universe_s")
        e6, e62, et, mine = d.get("v2.6.0"), (v262.get(k) or {}).get("v2.6.2"), d.get("testmon"), first.get(k)
        if not (p6 and tmn and tmo and u6 and u5 and e6 and et and mine and p6.get("test_s") is not None
                and tmn.get("test_s") is not None and tmo.get("test_s") is not None):
            miss.append(k)
            continue
        q = T.get(k)
        items_.append({"key": k, "project": k.split("/")[1], "universe_s": u6, "u5": u5, "vr_test_s": p6["test_s"],
                       "tm_test_s": tmn["test_s"], "tm_test_s_old": tmo["test_s"], "rerecorded": c6["tmcg"],
                       "vr_pc": e6["per_change_s"], "vr_cold": e6["incl_base_s"],
                       "vr262_pc": (e62 or {}).get("per_change_s"), "vr262_cold": (e62 or {}).get("incl_base_s"),
                       "first_s": mine["select"]["first_s"], "tm_sel_old": et["selection_s"],
                       "tm_sel_new": q["select"]["selection_s"] if q else et["selection_s"], "timed_here": bool(q)})
    if miss:
        sys.exit(f"items missing an entry: {len(miss)} ({miss[:5]})")
    NEW = "ValueRTS v2.6.2, first selection after recording"
    TMN = "testmon (24 Dec re-recorded rows; datasette re-timed in this block)"
    TMO = "testmon (old rows; the previous TRACKF_E2E_FINAL row)"
    V = {"ValueRTS v2.6.0, per change (TRACKF_E2E)": ("vr_pc", "vr_test_s", "universe_s"),
         "ValueRTS v2.6.0, cold incl. base (TRACKF_E2E)": ("vr_cold", "vr_test_s", "universe_s"),
         "ValueRTS v2.6.2, per change (TRACKF_E2E)": ("vr262_pc", "vr_test_s", "universe_s"),
         "ValueRTS v2.6.2, cold incl. base (TRACKF_E2E)": ("vr262_cold", "vr_test_s", "universe_s"),
         NEW: ("first_s", "vr_test_s", "universe_s"),
         TMN: ("tm_sel_new", "tm_test_s", "u5"), TMO: ("tm_sel_old", "tm_test_s_old", "u5")}

    def share(x, n):
        s, t, u = V[n]
        return None if x[s] is None else (x[s] + x[t]) / x[u]

    def summ(xs, n):
        v = [a for a in (share(x, n) for x in xs) if a is not None]
        s = [x[V[n][0]] for x in xs if x[V[n][0]] is not None]
        return {"n": len(v), "median": st.median(v) if v else None, "mean": st.mean(v) if v else None,
                "over_100": sum(a > 1 for a in v), "sel_median_s": st.median(s) if s else None,
                "sel_mean_s": st.mean(s) if s else None}
    us = sorted(x["universe_s"] for x in items_)
    t1, t2 = us[len(us) // 3], us[2 * len(us) // 3]
    bands = {f"small (universe_s < {t1:.1f} s)": [x for x in items_ if x["universe_s"] < t1],
             f"middle ({t1:.1f} to {t2:.1f} s)": [x for x in items_ if t1 <= x["universe_s"] < t2],
             f"large (>= {t2:.1f} s)": [x for x in items_ if x["universe_s"] >= t2]}
    ds = [T[k] for k in sorted(T, key=lambda k: T[k]["k"])]
    old_tf_ds = [x for x in items_ if x["project"] == PROJ]
    tc = jl(os.path.join(RES, "b1", PROJ, NEWSEL, "cases.jsonl"))
    tc = {x["id"]: x for x in tc if not x.get("error")}
    timing = {"items": len(ds), "blocks": blocks,
              "record_s": dist([x["record"]["record_s"] for x in ds]),
              "record_mono_s": dist([x["record"]["record_mono_s"] for x in ds]),
              "record_process_s": dist([x["record"]["process_s"] for x in ds]),
              "selection_s": dist([x["select"]["selection_s"] for x in ds]),
              "selection_mono_s": dist([x["select"]["selection_mono_s"] for x in ds]),
              "complete": sum(1 for x in ds if x.get("complete")),
              "exit": dict(sorted({str(e): sum(1 for x in ds if (x["record"].get("info") or {}).get("exit") == e)
                                   for e in {(x["record"].get("info") or {}).get("exit") for x in ds}}.items())),
              "equal_rerecording": sum(1 for x in ds if (x.get("vs_rerecording") or {}).get("equal")),
              "differs": [x["id"][:12] for x in ds if not (x.get("vs_rerecording") or {}).get("equal")],
              "old": {"trackf_selection_s_old_db": dist([x["tm_sel_old"] for x in old_tf_ds]),
                      "rerecording_record_s_not_quiet": dist([tc[i]["recording"]["record_s"] for i in tc]),
                      "rerecording_selection_s_not_quiet": dist([(tc[i]["scenarios"]["S"]["new"] or {}).get("selection_s")
                                                                 for i in tc if "S" in (tc[i].get("scenarios") or {})]),
                      "trackf_recording": [r for r in jl(os.path.join(TE.TF, "recordings.jsonl"))
                                           if r["project"] == PROJ and r["version"] == "testmon"][-1]}}
    res = {"items": len(items_), "missing": miss, "all": {n: summ(items_, n) for n in V},
           "bands": {b: {n: summ(xs, n) for n in V} | {"items": len(xs)} for b, xs in bands.items()},
           "faster_slower": {}, "projects": {}, "testmon_datasette_timing": timing,
           "selection_equal_trackf_v262": sum(1 for k in first if (first[k].get("vs_trackf_v262") or {}).get("equal")),
           "warm_s_median": st.median(x["warm"]["warm_s"] for x in first.values()),
           "first_per_base_s_median": st.median(x["select"]["per_base_parts_s"] for x in first.values()),
           "e2e_blocks": jl(os.path.join(OUTD, "e2e_final_blocks.jsonl")),
           "check_old_row": None}
    prev = json.load(open(os.path.join(RES, "trackf_e2e_final.json")))
    pt = prev["all"]["testmon"]
    res["check_old_row"] = {"previous": {k: pt[k] for k in ("median", "mean", "over_100")},
                            "here": {k: res["all"][TMO][k] for k in ("median", "mean", "over_100")}}
    for tm in (TMN, TMO):
        for n in [n for n in V if n.startswith("ValueRTS")]:
            pr = [(share(x, n), share(x, tm)) for x in items_ if share(x, n) is not None]
            res["faster_slower"][f"{n} | {tm}"] = {"n": len(pr), "faster": sum(a < b for a, b in pr),
                                                   "slower": sum(a > b for a, b in pr),
                                                   "equal": sum(a == b for a, b in pr)}
    for p in sorted({x["project"] for x in items_}):
        xs = [x for x in items_ if x["project"] == p]
        res["projects"][p] = {"items": len(xs), **{n: summ(xs, n) for n in V}}
    pct = lambda v: "-" if v is None else f"{100 * v:.1f}%"  # noqa: E731
    f3 = lambda v: "-" if v is None else f"{v:.3f}"  # noqa: E731
    f1 = lambda v: "-" if v is None else f"{v:,.1f}"  # noqa: E731
    bl = blocks[-1] if blocks else {}
    L = ["# End-to-end share with the final tool: the first selection after a recording (B1 scenario S)", "",
         "**Scoring rule: the visible rule is the main scoring (`missed_visible`); this file reports time shares only, "
         "no completeness.**", "",
         "Generated by `research/v2/tm_ds_timing_1224.py report` (user, 24 Dec ~18:20Z, item 1), from "
         "`papercheck1224_e2e.py report`'s tables (the version of 24 Dec 13:05Z is kept as "
         "`TRACKF_E2E_FINAL.pre-tmds-20261224.md`). PLAN.md's measure (\"Cost\": end-to-end share = (selection time + "
         "`test_s`) / `universe_s`). ValueRTS's rows are unchanged. **testmon now has two rows:** the 24 Dec "
         "re-recorded rows (cwdguard-20261224: B1 datasette's 52 pairs; their `test_s` from the re-recorded entries, "
         "their selection time from this file's quiet block, on the new databases), and beside it the old row "
         "(the stored v2.5.1 rows, Track F's selection times on the old, cut-short databases), as before. On the other "
         "11 projects testmon's entries and times are the same in both rows (no re-recording on B1 outside datasette).", "",
         f"Items: {len(items_)} (missing: {len(miss)}). testmon items re-timed here: "
         f"{sum(1 for x in items_ if x['timed_here'])} (datasette).", "",
         "| Setting | Items | Median share | Mean share | Over 100% | Selection median s | Selection mean s |",
         "|---|---|---|---|---|---|---|"]
    for n, s in res["all"].items():
        L.append(f"| {'**' + n + '**' if n in (NEW, TMN) else n} | {s['n']} | {pct(s['median'])} | {pct(s['mean'])} | "
                 f"{s['over_100']} | {f3(s['sel_median_s'])} | {f3(s['sel_mean_s'])} |")
    L += ["", "Faster / slower than testmon on the same item (end-to-end time):", "",
          "| ValueRTS setting | against | Items | Faster | Slower | Equal |", "|---|---|---|---|---|---|"]
    for n, s in res["faster_slower"].items():
        a, b = n.split(" | ")
        L.append(f"| {a} | {b} | {s['n']} | {s['faster']} | {s['slower']} | {s['equal']} |")
    L += ["", "By suite size (terciles of `universe_s`, as TRACKF_E2E.md):", "",
          "| Band | Items | Setting | Median share | Mean share | Over 100% | Selection median s |",
          "|---|---|---|---|---|---|---|"]
    for b, d in res["bands"].items():
        for n in V:
            s = d[n]
            L.append(f"| {b} | {d['items']} | {n} | {pct(s['median'])} | {pct(s['mean'])} | {s['over_100']} | "
                     f"{f3(s['sel_median_s'])} |")
    L += ["", "Per project, median / mean share:", "",
          "| Project | Items | v2.6.0 per change | v2.6.0 cold incl. base | v2.6.2 first after recording | testmon (re-recorded) "
          "| testmon (old) |", "|---|---|---|---|---|---|---|"]
    for p, d in res["projects"].items():
        cols = [d["ValueRTS v2.6.0, per change (TRACKF_E2E)"], d["ValueRTS v2.6.0, cold incl. base (TRACKF_E2E)"],
                d[NEW], d[TMN], d[TMO]]
        L.append(f"| {p} | {d['items']} | " + " | ".join(f"{pct(c['median'])} / {pct(c['mean'])}" for c in cols) + " |")
    o = timing["old"]
    L += ["", "## testmon on datasette: the complete recording and its selections, timed (this block)", "",
          f"Block {bl.get('block')} ({bl.get('items')} items): start {(bl.get('start') or {}).get('at')}, load "
          f"{(bl.get('start') or {}).get('loadavg')}, C: {(bl.get('start') or {}).get('c_free_gib')} GiB; end "
          f"{(bl.get('end') or {}).get('at')}, load {(bl.get('end') or {}).get('loadavg')}; CPUs {bl.get('cpus')}; other "
          f"units seen: {', '.join(bl.get('others_seen') or []) or 'none'}"
          f"{' (DISCARDED)' if bl.get('discarded') else ''}.",
          f"Recording: tm_cwdguard_1224.record (pipeline.testmon with plug/cwdguard.py), one new process per step, "
          f"tree at P on /dev/shm, TMPDIR on tmpfs. Complete (no plain test without a record): {timing['complete']} of "
          f"{timing['items']}; pytest exit {timing['exit']}. Selection (scenario S, pipeline.testmon_select on the new "
          f"database) equal to the re-recording's stored selection: {timing['equal_rerecording']} of {timing['items']}"
          + (f" (differs: {', '.join(timing['differs'])})" if timing["differs"] else "") + ".", "",
          "| Step | n | Median s | Mean s | Total s | Min s | Max s |", "|---|---|---|---|---|---|---|"]
    for lab, dd in (("recording, this block (wall)", timing["record_s"]),
                    ("recording, this block (monotonic)", timing["record_mono_s"]),
                    ("recording, this block (whole process)", timing["record_process_s"]),
                    ("selection S, this block (wall)", timing["selection_s"]),
                    ("selection S, this block (monotonic)", timing["selection_mono_s"]),
                    ("old: recording, 24 Dec re-recording (not a quiet block)", o["rerecording_record_s_not_quiet"]),
                    ("old: selection S, 24 Dec re-recording (not a quiet block)", o["rerecording_selection_s_not_quiet"]),
                    ("old: selection S, Track F (old cut-short databases)", o["trackf_selection_s_old_db"])):
        L.append(f"| {lab} | {dd['n']} | {f3(dd['median'])} | {f3(dd['mean'])} | {f1(dd['total'])} | "
                 f"{f3(dd['min'])} | {f3(dd['max'])} |")
    tr = o["trackf_recording"]
    L += ["", f"Track F's own testmon recording of datasette (recording pair {tr['id'][:12]}, block {tr['block']}): "
          f"{tr['result'].get('record_s')} s, pytest exit {tr['result'].get('pytest_rc')} (a cut-short run: "
          "PAPER_CHECKS_1224.md item 4).", "",
          "Rows: results/papercheck1224/tm_ds_timing_rows.jsonl (this block), e2e_final_rows.jsonl (ValueRTS first "
          "selection); JSON: results/trackf_e2e_final.json. ValueRTS's conditions: block(s) " + "; ".join(
              f"{b['block']} ({b['which']}, {b['items']} items, other units seen: {', '.join(b['others_seen']) or 'none'})"
              for b in res["e2e_blocks"]) + "."]
    open(os.path.join(RES, "TRACKF_E2E_FINAL.md"), "w").write("\n".join(L) + "\n")
    json.dump(res, open(os.path.join(RES, "trackf_e2e_final.json"), "w"), indent=1, default=str)
    recordings_table(timing)
    print("\n".join(L))


def recordings_table(timing):
    import trackf_e2e as TE
    recs = jl(os.path.join(TE.TF, "recordings.jsonl"))
    last = {}
    for r in recs:   # the last recording per project and tool (rerecord rows come later in the file)
        if r.get("bench") != "b1" or r["version"] not in ("v2.5.1", "testmon"):
            continue
        last[(r["project"], r["version"])] = r
    projs = sorted({p for p, _ in last})
    f1 = lambda v: "-" if v is None else f"{v:,.1f}"  # noqa: E731
    L = ["# Recording time per project (B1, Track F)", "",
         "Generated by `research/v2/tm_ds_timing_1224.py report` (user, 24 Dec ~18:20Z, item 1). Track F's recording "
         "of each project's recording pair (results/trackf/recordings.jsonl; the last recording per project and tool, "
         "re-recordings after the first), seconds, wall clock inside the recording process. ValueRTS's recording is "
         "proviso-v2.5.1's (record.py the same at every later tag, Track F's rule). **datasette's testmon cell** is the "
         "complete recording timed in block " + str((timing["blocks"][-1] if timing["blocks"] else {}).get("block"))
         + " (median of the 52 B1 pairs; the recording pair's own beside); Track F's cut-short recording is in the "
         "last column.", "",
         "| Project | ValueRTS recording s | testmon recording s | testmon: Track F's recording (old cell) |",
         "|---|---|---|---|"]
    for p in projs:
        v, t = last.get((p, "v2.5.1")), last.get((p, "testmon"))
        vs = f1((v or {}).get("result", {}).get("record_s")) if v and v.get("rc") == 0 else "failed"
        ts = f1((t or {}).get("result", {}).get("record_s")) if t and t.get("rc") == 0 else "failed"
        old = ""
        if p == PROJ:
            old = f"{ts} (block {t['block']}, pytest exit {t['result'].get('pytest_rc')}: cut short)"
            rp = [x for x in jl(ROWS) if x["id"] == t["id"] and x.get("ok")]
            ts = (f"**{f1(timing['record_s']['median'])}** (median of {timing['record_s']['n']}; mean "
                  f"{f1(timing['record_s']['mean'])}; recording pair {f1(rp[-1]['record']['record_s']) if rp else '-'})")
        L.append(f"| {p} | {vs} | {ts} | {old} |")
    open(os.path.join(RES, "TRACKF_RECORDINGS.md"), "w").write("\n".join(L) + "\n")


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "child":
        child(a[1], a[2])
    elif a[0] in ("test", "run"):
        drive(a[0])
    elif a[0] == "plan":
        plan()
    elif a[0] == "report":
        report()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
