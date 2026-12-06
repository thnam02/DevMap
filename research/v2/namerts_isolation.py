"""(2026-12-06, user) NameRTS isolation pilot: NameRTS only, its set-up and selection rerun in its own isolation mode,
scored against the stored outcomes. Stored rows are NOT replaced; results go to results/namerts_isolation.json and
results/NAMERTS_ISOLATION.md.

How NameRTS's set-up ran (results/NAMERTS_ISOLATION.md, "How the set-up ran"): every run script sets NAMERTS_WORKERS=1
and NameRTS isolates only when its pool is not 1 (src/framework.py), so every stored set-up was one plain process:
    xargs -a tests_to_run.txt pytest
NameRTS's own evaluation (src/evaluate.py test_all, n = ISOLATION_MULTIPROC_N[repo]) runs
    xargs -a tests_to_run.txt pytest -n <n> --dist=isolation
(its pytest-xdist-isolation: each test file in a worker process of its own, shut down after that file; n workers are
pre-started so that the next file's worker is ready). Here n = NRISO_POOL (default 2, the smallest pool that isolates):
the side lane has 1 CPU and 2 GB, and n only sets how many workers are pre-started, not which process runs a file.

Everything else is as the stored run had it (the entry's own `setting`, e.g. dask's registry keywords if re-scored;
B1b: the stored NAMERTS_EXCLUDE list where the entry was a re-run). The first pair of each project (and the first B1b
instance) is also run as it ran (one process), on the same lane, as a reproduction check and a same-lane time.

Pairs: every B1 pair where NameRTS has a miss under the visible rule (S or F), the first 2 ok pairs (by rank) of each
B1 project, and every counted B1b instance (inclusion rule) where it has one.

  python namerts_isolation.py b1 PROJECT      (with the project's Python, as b1run_v25.sh / b1run.sh choose it)
  python namerts_isolation.py b1b             (with ~/proviso-work/venv/bin/python)
  python namerts_isolation.py report          (-> results/NAMERTS_ISOLATION.md)
(2026-12-06, user) The side-lane pilot (1 CPU, 2 GB) was killed for memory; it runs again on the main slice (16 GB),
NRISO_OUT / NRISO_MD naming its own result files. Before it, a measurement of the isolated set-up alone:
  python namerts_isolation.py measure PROJECT N   (one pair: the project's first ok pair; N = 1 is one process, the
                                                   time base; -> results/namerts_isomeasure.json)
  python namerts_isolation.py measure-report      (-> results/NAMERTS_ISOMEASURE.md)
  python namerts_isolation.py chosen-n PROJECT    (the pool for the pilot: the largest measured N whose set-up ran to
                                                   the end with no kill for memory; 0 if none)
"""
import glob
import json
import os
import statistics
import sys
import threading
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import visible  # noqa: E402
import namerts_setting_rerun as NS  # noqa: E402

RES = os.path.join(HERE, "results")
OUT = os.environ.get("NRISO_OUT") or os.path.join(RES, "namerts_isolation.json")
MD = os.environ.get("NRISO_MD") or os.path.join(RES, "NAMERTS_ISOLATION.md")
MEAS = os.path.join(RES, "namerts_isomeasure.json")
MEAS_MD = os.path.join(RES, "NAMERTS_ISOMEASURE.md")
POOL = os.environ.get("NRISO_POOL", "2")
KEEP = ("selected", "files", "time_share", "test_s", "missed", "missed_visible", "did_not_run")


def load():
    return json.load(open(OUT)) if os.path.exists(OUT) else {"pool": POOL, "pairs": {}}


def save(res):
    tmp = OUT + ".tmp"
    json.dump(res, open(tmp, "w"), indent=1, default=str)
    os.replace(tmp, OUT)


def oom_kills():
    try:
        cg = open("/proc/self/cgroup").read().strip().split("::", 1)[1]
        for line in open(f"/sys/fs/cgroup{cg}/memory.events"):
            if line.startswith("oom_kill "):
                return int(line.split()[1])
    except Exception:  # noqa: BLE001
        return None


def _nr(r, sc):
    e = (((r.get(sc) or {}).get("tools") or {}).get("namerts"))
    return e if isinstance(e, dict) else None


def _rank(r):
    return r["rank"] if r.get("rank") is not None else 10 ** 9   # sqlalchemy's ranks start at 0


def b1_pairs(project):
    rows = [(f, r) for f, r in NS._rows(project)]
    out = {}
    for f, r in rows:
        # a miss counts only where NameRTS's run was scored (an interrupted run is never counted, as in the reports)
        if any((_nr(r, sc) or {}).get("missed_visible") and not _nr(r, sc).get("did_not_run") for sc in ("S", "F")):
            out.setdefault(r["id"], [f, r, []])[2].append("visible-rule miss")
    # the first 2 ok rows with a NameRTS entry, also where its stored run was interrupted (sqlalchemy: all 14 rows)
    ran = [(f, r) for f, r in rows if any(_nr(r, sc) for sc in ("S", "F"))]
    for f, r in sorted(ran, key=lambda x: _rank(x[1]))[:2]:
        out.setdefault(r["id"], [f, r, []])[2].append("first 2 ok pairs")
    return sorted(out.values(), key=lambda x: _rank(x[1]))


def summary(o):
    s = {"init_s": o.get("init_s"), "did_not_run": o.get("did_not_run"), "universe": o.get("universe")}
    for sc in ("S", "F", "R"):
        if sc in o:
            e = o[sc]["entry"]
            s[sc] = {k: e.get(k) for k in KEEP if k in e}
            s[sc]["missed_visible"] = e.get("missed_visible")
    return s


# NameRTS's own pool per project (src/config.py ISOLATION_MULTIPROC_N); 1 = NameRTS itself runs it without isolation
OWN_N = {"sympy": 50, "dask": 40, "xarray": 40, "loguru": 40, "sphinx": 30, "seaborn": 30, "pvlib": 30, "pylint": 1}


def run_b1(project):
    b1.use(project)
    res = load()
    if OWN_N.get(project) == 1:
        res.setdefault("skipped", {})[project] = ("NameRTS's own configuration runs it without isolation "
                                                  "(ISOLATION_MULTIPROC_N = 1), as the stored runs did")
        save(res)
        print(project, "skipped:", res["skipped"][project], flush=True)
        return
    pairs = b1_pairs(project)
    first = True
    for rf, row, groups in pairs:
        c, p = row["id"], row["parent"]
        key = f"B1/{project}/{c[:12]}"
        if key in res["pairs"] and "error" not in res["pairs"][key]:
            first = False
            continue
        d = os.path.join(PL.WORK, "b1", c[:12])
        base_setting = next((_nr(row, sc).get("setting") for sc in ("S", "F") if _nr(row, sc) and
                             _nr(row, sc).get("setting")), None) or {}
        rec = {"bench": "B1", "project": project, "id": c, "rank": row.get("rank"), "groups": groups,
               "rows_file": os.path.relpath(rf, b1.OUT), "setting": {**base_setting, "NAMERTS_WORKERS": POOL},
               "before": {"init_s": row.get("namerts_init_s"), "universe": row.get("universe"),
                          **{sc: {k: _nr(row, sc).get(k) for k in KEEP if k in _nr(row, sc)}
                             for sc in ("S", "F") if _nr(row, sc)}}}
        k0, t0 = oom_kills(), time.time()
        try:
            tree = PL.make_tree("nriso-w0", p)
            b1.use_targets(tree)
            if first:
                rec["as_is_check"] = summary(NS.one(tree, p, c, d, row, os.path.join(d, "nr-cache-isocheck"),
                                                    base_setting))
            rec["isolated"] = summary(NS.one(tree, p, c, d, row, os.path.join(d, "nr-cache-iso"), rec["setting"]))
        except Exception:  # noqa: BLE001
            rec["error"] = traceback.format_exc()[-1500:]
        first = False
        k1 = oom_kills()
        rec["oom_kills"] = None if k0 is None or k1 is None else k1 - k0
        rec["wall_s"] = round(time.time() - t0, 1)
        rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if os.environ.get("NRISO_TIMING_NOTE"):   # (user, 2026-12-07) run beside other lanes: its times are marked
            rec["timing_note"] = os.environ["NRISO_TIMING_NOTE"]
        res["pairs"][key] = rec
        save(res)
        iso = rec.get("isolated") or {}
        print(time.strftime("%H:%M:%S"), key, groups, (rec.get("error") or "")[-300:] or
              {sc: ((rec["before"].get(sc) or {}).get("selected"), (iso.get(sc) or {}).get("selected"),
                    len((rec["before"].get(sc) or {}).get("missed_visible") or []),
                    len((iso.get(sc) or {}).get("missed_visible") or [])) for sc in ("S", "F")},
              "init", rec["before"]["init_s"], "->", iso.get("init_s"), "oom", rec["oom_kills"], flush=True)


def b1b_one(B, P, r, x, setting, cache_sub, excl):
    """As namerts_rerun.one (B1b): NameRTS init at the map's F in a tree of its own, the fix reversed, selection."""
    import rescore_v232 as RS
    d = os.path.join(PL.WORK, "b1b", r["id"])
    cov, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
    universe = set(PL.universe_of(cov, PL.failing(base)))
    plain = {k: tt for k, (ok_, tt) in base.items()}
    truth = set(r["R"].get("failing") or [])
    tree = os.path.join(PL.WORK, "trees", "nriso")
    want = (cov.get("__base__") or {}).get("commit", "")
    fc = RS._fetch_commit(tree, P.repo_clone(r["repo"]), want) or RS._fixed_commit(tree, P.repo_clone(r["repo"]), x)
    if fc != want:
        raise RuntimeError(f"fixed commit {fc[:10]} is not the map's {want[:10]}")
    keep = {k: os.environ.get(k) for k in list(setting) + ["NAMERTS_EXCLUDE"]}
    os.environ.update(setting)
    if excl:
        os.environ["NAMERTS_EXCLUDE"] = ",".join(excl)
    else:
        os.environ.pop("NAMERTS_EXCLUDE", None)
    try:
        cache = os.path.join(d, cache_sub)
        import shutil
        shutil.rmtree(cache, ignore_errors=True)
        t = time.time()
        PL.nrinit(tree, cache)
        init_s = round(time.time() - t, 1)
        dnr = b1.tool_run_interrupted(tree, t)
        B.reverse(tree, fc, B.source_part(x["patch"]))
        try:
            t = time.time()
            got = PL.namerts("select", tree, cache)
            secs = round(time.time() - t, 1)
        finally:
            b1.to_parent(tree, fc)
        sel = {n for n in universe if n.split("::", 1)[0] in set(got)}
        extra = {"files": len(set(got)), "selection_s": secs}
        if dnr:
            extra["did_not_run"] = dnr
        e = b1.score({"namerts": sel}, {"namerts": extra}, universe, plain, truth, {})["namerts"]
        fake = {"tools": {"namerts": e}}
        visible.annotate_sc(fake, lambda t_: {"namerts": sorted(got)})
        return {"init_s": init_s, "did_not_run": dnr, "universe": len(universe), "R": {"entry": e}}
    finally:
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def b1b_ids(rows):
    return sorted(i for i, r in rows.items() if r.get("status") == "ok" and (r.get("inclusion") or {}).get("included")
                  and (_nr(r, "R") or {}).get("missed_visible") and not (_nr(r, "R") or {}).get("did_not_run"))


def run_b1b():
    import rescore_v232 as RS
    B = RS._b1b()
    import swe_probe as P
    meta, envs, rows = P.load_instances(), B.envs_ok(), B.rows()
    res = load()
    first = True
    for i in b1b_ids(rows):
        r = rows[i]
        key = f"B1b/{i}"
        if key in res["pairs"] and "error" not in res["pairs"][key]:
            first = False
            continue
        e0 = _nr(r, "R")
        rr = e0.get("rerun") if isinstance(e0.get("rerun"), dict) else {}
        excl = rr.get("excluded_files") or []
        rec = {"bench": "B1b", "project": r["repo"], "id": i, "version": r.get("version"),
               "groups": ["visible-rule miss"], "setting": {"NAMERTS_WORKERS": POOL}, "excluded_files": excl,
               "before": {"init_s": rr.get("init_s") if rr else r.get("namerts_init_s"), "universe": r.get("universe"),
                          "R": {k: e0.get(k) for k in KEEP if k in e0}}}
        k0, t0 = oom_kills(), time.time()
        try:
            B.configure(r["repo"], envs[(r["repo"], r["version"])])
            if first:
                rec["as_is_check"] = summary(b1b_one(B, P, r, meta[i], {}, "nr-cache-isocheck", excl))
            rec["isolated"] = summary(b1b_one(B, P, r, meta[i], {"NAMERTS_WORKERS": POOL}, "nr-cache-iso", excl))
        except Exception:  # noqa: BLE001
            rec["error"] = traceback.format_exc()[-1500:]
        first = False
        k1 = oom_kills()
        rec["oom_kills"] = None if k0 is None or k1 is None else k1 - k0
        rec["wall_s"] = round(time.time() - t0, 1)
        rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        if os.environ.get("NRISO_TIMING_NOTE"):   # (user, 2026-12-07) run beside other lanes: its times are marked
            rec["timing_note"] = os.environ["NRISO_TIMING_NOTE"]
        res["pairs"][key] = rec
        save(res)
        iso = rec.get("isolated") or {}
        print(time.strftime("%H:%M:%S"), key, (rec.get("error") or "")[-300:] or
              ((rec["before"]["R"]).get("selected"), (iso.get("R") or {}).get("selected"),
               len(rec["before"]["R"].get("missed_visible") or []), len((iso.get("R") or {}).get("missed_visible") or [])),
              "init", rec["before"]["init_s"], "->", iso.get("init_s"), "oom", rec["oom_kills"], flush=True)


def _pct(x):
    return "—" if x is None else f"{100 * x:.1f}"


def _share(e, u):
    return "—" if not e or e.get("selected") is None or not u else f"{100 * e['selected'] / u:.1f}"


def _miss(e):
    if not e:
        return "—"
    return f"{len(e.get('missed') or [])} ({len(e.get('missed_visible') or [])})"


def report():
    res = load()
    how = os.path.join(RES, "namerts_isolation_how.md")
    L = ["# NameRTS in its own isolation mode: pilot", "",
         f"Generated by `namerts_isolation.py report` from `results/namerts_isolation.json` "
         f"({time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())}). Stored rows are not replaced.", "",
         f"- Isolated runs: `pytest -n {res.get('pool')} --dist=isolation`, NameRTS's own mode. NameRTS uses a pool of "
         f"30-50; the pilot uses {res.get('pool')} because the side lane has 1 CPU and 2 GB. The pool only sets how many "
         "workers are pre-started; each test file still runs in a process of its own.",
         "- Everything else is as the stored run had it. The scores use the stored outcomes (failing tests, universe, "
         "plain-run times).",
         "- Set-up seconds: *before* is the stored run (main slice); *after* is the side lane (1 CPU, lowest priority, "
         "beside the main runs). The as-is check reruns the stored mode on the same lane for the first pair of each "
         "project, as a same-lane time and a reproduction check.",
         "- Missed: failing tests missed, with the visible rule's count in brackets.", "",
         "| Bench | Project | Pair | Why | Sc | Missed before | Missed after | % tests before → after "
         "| % time before → after | Set-up s before → after (as is, same lane) | Notes |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    changed, done = [], 0
    for key, rec in res["pairs"].items():
        iso, bef, chk = rec.get("isolated") or {}, rec.get("before") or {}, rec.get("as_is_check") or {}
        for sc in ("S", "F", "R"):
            if sc not in bef:
                continue
            b, a = bef.get(sc) or {}, iso.get(sc) or {}
            notes = []
            if rec.get("error"):
                notes.append("error: " + rec["error"].strip().splitlines()[-1][:120].replace("|", "/"))
            if iso.get("did_not_run"):
                notes.append("isolated run interrupted")
            if b.get("did_not_run"):
                notes.append("stored run interrupted")
            if rec.get("oom_kills"):
                notes.append(f"{rec['oom_kills']} process(es) killed for memory")
            if chk.get(sc):
                same = all(chk[sc].get(k) == b.get(k) for k in ("selected", "files", "missed"))
                notes.append("as is reproduced" if same else f"as is NOT reproduced ({chk[sc].get('selected')} selected)")
            if a:
                done += 1
                if sorted(a.get("missed") or []) != sorted(b.get("missed") or []):
                    changed.append(f"{key} {sc}")
            pair = rec["id"][:12] if rec["bench"] == "B1" else rec["id"]
            L.append(f"| {rec['bench']} | {rec['project']} | {pair} | {', '.join(rec.get('groups') or [])} | {sc} | "
                     f"{_miss(b)} | {_miss(a)} | {_share(b, bef.get('universe'))} → {_share(a, iso.get('universe'))} | "
                     f"{_pct(b.get('time_share'))} → {_pct(a.get('time_share')) if a else '—'} | "
                     f"{bef.get('init_s')} → {iso.get('init_s', '—')} ({chk.get('init_s', '—')}) | {'; '.join(notes)} |")
    rb = sorted(k for k, r in res["pairs"].items() if r.get("timing_note"))
    if rb:
        L += ["", f"**Ran beside other lanes** (set-up times not comparable with a run alone): {len(rb)} pair(s). "
              + res["pairs"][rb[0]]["timing_note"]]
    L += ["", f"{done} scenario results so far. Missed tests changed in {len(changed)}: "
          + (", ".join(changed) or "none") + "."]
    for p, why in (res.get("skipped") or {}).items():
        L.append(f"- {p}: not run in the pilot: {why}.")
    L += _medians(res)
    if os.path.exists(how):
        L += ["", open(how).read()]
    open(MD, "w").write("\n".join(L).rstrip() + "\n")
    print(MD)


def _medians(res):
    out = ["", "Medians over the scenarios with a result in both runs:", "",
           "| Bench | Sc | Scenarios | Median % tests before → after | Median % time before → after |",
           "|---|---|---|---|---|"]
    acc = {}
    for rec in res["pairs"].values():
        bef, iso = rec.get("before") or {}, rec.get("isolated") or {}
        for sc in ("S", "F", "R"):
            b, a = bef.get(sc), iso.get(sc)
            if b and a and b.get("time_share") is not None and a.get("time_share") is not None:
                acc.setdefault((rec["bench"], sc), []).append((b, a, bef.get("universe"), iso.get("universe")))

    def med(vals):
        vals = [v for v in vals if v is not None]
        return f"{100 * statistics.median(vals):.1f}" if vals else "—"
    for (bench, sc), xs in sorted(acc.items()):
        out.append(f"| {bench} | {sc} | {len(xs)} | "
                   f"{med([b['selected'] / ub if ub else None for b, a, ub, ua in xs])} → "
                   f"{med([a['selected'] / ua if ua else None for b, a, ub, ua in xs])} | "
                   f"{med([b['time_share'] for b, a, ub, ua in xs])} → {med([a['time_share'] for b, a, ub, ua in xs])} |")
    return out


def _cgdir():
    return "/sys/fs/cgroup" + open("/proc/self/cgroup").read().strip().splitlines()[-1].split("::", 1)[-1].strip()


def measure(project, n):
    """One pair (the project's first ok pair by rank): NameRTS's set-up with pool n (n = 1: one process, as stored;
    else `pytest -n n --dist=isolation`) and its selections, in a unit of its own (the driver gives each run its own
    unit, so memory.peak is this run's). Sampled every second: the unit's anonymous memory (anon + shmem; page cache
    left out, as the kernel reclaims it before killing). Kept: set-up time, both peaks, kills for memory, and whether
    the set-up ran to the end (b1.tool_run_interrupted, which also names a kill for memory)."""
    b1.use(project)
    res = PL.jload(MEAS) or {"runs": {}}
    key = f"B1/{project}/n{n}"
    if key in res["runs"] and "error" not in res["runs"][key]:
        print(key, "already measured", flush=True)
        return
    rf, row, groups = next(x for x in b1_pairs(project) if "first 2 ok pairs" in x[2])
    c, p = row["id"], row["parent"]
    d = os.path.join(PL.WORK, "b1", c[:12])
    base_setting = next((_nr(row, sc).get("setting") for sc in ("S", "F") if _nr(row, sc) and
                         _nr(row, sc).get("setting")), None) or {}
    setting = {**base_setting, "NAMERTS_WORKERS": str(n)}
    rec = {"project": project, "n": n, "id": c, "rank": row.get("rank"), "setting": setting,
           "command": "xargs -a tests_to_run.txt pytest" + (f" -n {n} --dist=isolation" if n != 1 else ""),
           "stored_one_process_init_s": row.get("namerts_init_s")}
    cg, peak, stop = _cgdir(), {"anon": 0}, threading.Event()

    def sample():
        while not stop.is_set():
            try:
                m = dict((k, int(v)) for k, v in (ln.split() for ln in open(os.path.join(cg, "memory.stat"))))
                peak["anon"] = max(peak["anon"], m.get("anon", 0) + m.get("shmem", 0))
            except (OSError, ValueError):
                pass
            stop.wait(1)
    th = threading.Thread(target=sample, daemon=True)
    th.start()
    k0, t0 = oom_kills(), time.time()
    try:
        tree = PL.make_tree("nriso-w0", p)
        b1.use_targets(tree)
        rec.update(summary(NS.one(tree, p, c, d, row, os.path.join(d, f"nr-cache-isomeasure-{n}"), setting)))
    except Exception:  # noqa: BLE001
        rec["error"] = traceback.format_exc()[-1500:]
    stop.set()
    th.join(3)
    k1 = oom_kills()
    try:
        rec["unit_peak_mb"] = round(int(open(os.path.join(cg, "memory.peak")).read()) / 2 ** 20)
    except (OSError, ValueError):
        rec["unit_peak_mb"] = None
    rec["anon_peak_mb"] = round(peak["anon"] / 2 ** 20)
    rec["oom_kills"] = None if k0 is None or k1 is None else k1 - k0
    rec["complete"] = not rec.get("error") and not rec.get("did_not_run") and not rec["oom_kills"]
    rec["wall_s"] = round(time.time() - t0, 1)
    rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    if os.environ.get("NRISO_TIMING_NOTE"):   # (user, 2026-12-07) run beside other lanes: its times are marked
        rec["timing_note"] = os.environ["NRISO_TIMING_NOTE"]
    res = PL.jload(MEAS) or {"runs": {}}
    res["runs"][key] = rec
    tmp = MEAS + ".tmp"
    json.dump(res, open(tmp, "w"), indent=1, default=str)
    os.replace(tmp, MEAS)
    print(time.strftime("%H:%M:%S"), key, c[:12], "complete" if rec["complete"] else "NOT complete",
          "init", rec.get("init_s"), "s; anon peak", rec["anon_peak_mb"], "MB; unit peak", rec["unit_peak_mb"], "MB;",
          "kills", rec["oom_kills"], (rec.get("did_not_run") or rec.get("error") or "")[-200:], flush=True)


def chosen_n(project):
    runs = (PL.jload(MEAS) or {}).get("runs", {})
    ok = [r["n"] for k, r in runs.items() if k.startswith(f"B1/{project}/") and r["n"] > 1 and r.get("complete")]
    return max(ok) if ok else 0


def measure_report(cap_mb=16384):
    runs = (PL.jload(MEAS) or {}).get("runs", {})
    projs = sorted({r["project"] for r in runs.values()})
    L = ["# NameRTS's isolated set-up: memory and time per pool size (user, 2026-12-06)", "",
         "Generated by `research/v2/namerts_isolation.py measure-report` from `results/namerts_isomeasure.json`. "
         f"Main slice, nothing timed beside it, one unit per run with MemoryMax {cap_mb // 1024} GB. One pair per "
         "project (its first ok pair by rank). n = 1 is one process, as every stored run (the time base on the same "
         "lane); n > 1 is NameRTS's isolation mode, `xargs -a tests_to_run.txt pytest -n <n> --dist=isolation`.", "",
         "Anon peak: the unit's anonymous memory, sampled each second (page cache left out: the kernel reclaims it "
         "before killing). Unit peak: cgroup memory.peak, page cache included. Complete: the set-up ran to the end "
         "(pytest summary, no crashed worker, no kill for memory).", "",
         "| Project | Pair | n | Set-up s | × one process | Anon peak MB | Unit peak MB | Kills | Complete |",
         "|---|---|---|---|---|---|---|---|---|"]
    est = []
    for p in projs:
        rs = sorted((r for r in runs.values() if r["project"] == p), key=lambda r: r["n"])
        one = next((r.get("init_s") for r in rs if r["n"] == 1 and r.get("complete")), None)
        for r in rs:
            k = (f"{r['init_s'] / one:.2f}" if one and r.get("init_s") and r["n"] > 1 else "—")
            L.append(f"| {p} | {r['id'][:12]} | {r['n']} | {r.get('init_s', '—')} | {k} | {r.get('anon_peak_mb')} | "
                     f"{r.get('unit_peak_mb')} | {r.get('oom_kills')} | {'yes' if r.get('complete') else '**no**'} |")
        iso = [r for r in rs if r["n"] > 1 and r.get("complete") and r.get("anon_peak_mb")]
        if len(iso) >= 2:
            a, b = iso[0], iso[-1]
            per = max(1.0, (b["anon_peak_mb"] - a["anon_peak_mb"]) / (b["n"] - a["n"]))
            base = max(0.0, a["anon_peak_mb"] - per * a["n"])
            own = OWN_N.get(p, 60)
            fit = int((cap_mb - base) // (2 * per))
            est.append(f"| {p} | {per:.0f} | {base:.0f} | {own} | {min(own, fit)} |")
    rb = sorted(k for k, r in runs.items() if r.get("timing_note"))
    if rb:
        L += ["", f"**Ran beside other lanes** (set-up times not comparable with a run alone): {len(rb)} run(s): "
              + ", ".join(rb) + ". " + runs[rb[0]]["timing_note"]]
    L += ["", "## What fits: estimated from the complete isolated runs", "",
          "Per worker: the anon peak's rise per extra pre-started worker (between the smallest and largest complete n). "
          f"Fits: the largest pool, up to NameRTS's own n for the project (60 where it has none), with a 2× margin per "
          f"worker under {cap_mb // 1024} GB: floor((cap − base) / (2 × per worker)).", "",
          "| Project | MB per worker | MB besides | NameRTS's own n | Largest n that fits |", "|---|---|---|---|---|"]
    L += est or ["| — | | | | |"]
    open(MEAS_MD, "w").write("\n".join(L) + "\n")
    print("written", MEAS_MD)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "b1":
        run_b1(a[1])
    elif a[0] == "b1b":
        run_b1b()
    elif a[0] == "measure":
        measure(a[1], int(a[2]))
    elif a[0] == "measure-report":
        measure_report()
    elif a[0] == "chosen-n":
        print(chosen_n(a[1]))
    else:
        report()
