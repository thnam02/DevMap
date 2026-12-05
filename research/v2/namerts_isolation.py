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
"""
import glob
import json
import os
import statistics
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import visible  # noqa: E402
import namerts_setting_rerun as NS  # noqa: E402

RES = os.path.join(HERE, "results")
OUT = os.path.join(RES, "namerts_isolation.json")
MD = os.path.join(RES, "NAMERTS_ISOLATION.md")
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


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "b1":
        run_b1(a[1])
    elif a[0] == "b1b":
        run_b1b()
    else:
        report()
