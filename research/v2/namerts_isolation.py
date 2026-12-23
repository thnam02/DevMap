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
(user, 2026-12-17) The full rerun (lanes/nriso_full.sh), NRISO_FULL=1: every pair or instance where NameRTS's stored
entry ran, not only the pilot's; the pool is NameRTS's own n where it fits 16 GB (fit-n); the full selected sets are
stored (selected_files, every scenario) and an error's full text is kept. Stored rows are not replaced: the one-process
rows stay, and the report sets both side by side.
  python namerts_isolation.py fit-n PROJECT       (NameRTS's own n, capped by NAMERTS_ISOMEASURE.md's fit rule; 0 when
                                                   fewer than two isolated set-ups completed in the measurement)
  python namerts_isolation.py b1b                 (NRISO_REPOS: the B1b repos to run, comma-separated)
  python namerts_isolation.py b3 REPO             (B3: every stored ok case of REPO where NameRTS ran; per instance the
                                                   SWE environment is copied and the base tree installed into the copy,
                                                   as b3_testmon_rerun.py; NameRTS's set-up at the base in its own tree,
                                                   each case's patch applied there and selected, scored against the
                                                   stored row's failing tests, universe and times)
(user, 2026-12-23: "Run all six projects in NameRTS's own mode on the cloud, offline namespace as for every held-out run")
  python namerts_isolation.py heldout PROJECT     (held-out, with the project's b1-venv python: as b1 PROJECT, but the
                                                   project configured by heldout_b1.py (register + use: its 50 fixed
                                                   pairs, rows in results/heldout/b1, its generated files), records
                                                   keyed HO/PROJECT/ID12, bench "held-out". NameRTS's own mode: its
                                                   config.py has no ISOLATION_MULTIPROC_N entry for any held-out repo,
                                                   so isolation with NRISO_POOL (2) as every other project (OWN_N's
                                                   one-process skip does not apply). Every other NameRTS setting as the
                                                   stored held-out run (no entry `setting`; NAMERTS_DEPS nr-deps-3.12,
                                                   as lanes/heldout_lane.sh). Offline as every held-out run: for every
                                                   project but networkx (heldout_b1.ONLINE) the pairs' commits are
                                                   fetched online (b1.candidates), then the same command starts again
                                                   inside heldout_b1's namespace (NETNS for boto3, NETNS2 for the
                                                   others; HELDOUT_NETNS=1 / 2, as heldout_b1._offline), so the whole
                                                   process, NameRTS's test runs included, is offline)
  python namerts_isolation.py heldout-ids PROJECT (the held-out pair ids, 12 characters, as cloud/nriso_cloud.sh lists B1's)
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
FULL = os.environ.get("NRISO_FULL") == "1"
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
    if FULL:   # (user, 2026-12-17) every pair where NameRTS's stored entry ran (an interrupted run is redone too)
        for f, r in rows:
            if any(_nr(r, sc) for sc in ("S", "F")):
                out.setdefault(r["id"], [f, r, []])[2].append("full rerun")
        return sorted(out.values(), key=lambda x: _rank(x[1]))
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
    for sc in ("S", "F", "R", "A"):
        if sc in o:
            e = o[sc]["entry"]
            s[sc] = {k: e.get(k) for k in KEEP if k in e}
            s[sc]["missed_visible"] = e.get("missed_visible")
            if FULL and "selected_files" in o[sc]:   # (user, 2026-12-17) the full selected set (NameRTS selects files)
                s[sc]["selected_files"] = o[sc]["selected_files"]
    return s


# NameRTS's own pool per project (src/config.py ISOLATION_MULTIPROC_N); 1 = NameRTS itself runs it without isolation
OWN_N = {"sympy": 50, "dask": 40, "xarray": 40, "loguru": 40, "sphinx": 30, "seaborn": 30, "pvlib": 30, "pylint": 1}


def run_b1(project, bench="B1", prefix="B1", extra=None):
    # (user, 2026-12-23) bench / prefix / extra: held-out (run_heldout: configured before, no OWN_N skip, records
    # keyed HO/..., `extra` = the record's network); B1 as before
    if bench == "B1":
        b1.use(project)
    res = load()
    if bench == "B1" and OWN_N.get(project) == 1:
        res.setdefault("skipped", {})[project] = ("NameRTS's own configuration runs it without isolation "
                                                  "(ISOLATION_MULTIPROC_N = 1), as the stored runs did")
        save(res)
        print(project, "skipped:", res["skipped"][project], flush=True)
        return
    pairs = b1_pairs(project)
    # (user, 2026-12-20) pairs side by side on the cloud: NRISO_IDS (12-char pair ids) picks this process's pairs,
    # NRISO_TREE its own tree; NRISO_ASIS=0: the as-is check is done by the process holding the first pair only
    only = set(filter(None, os.environ.get("NRISO_IDS", "").split(",")))
    if only:
        pairs = [x for x in pairs if x[1]["id"][:12] in only]
    first = os.environ.get("NRISO_ASIS", "1") != "0"
    for rf, row, groups in pairs:
        c, p = row["id"], row["parent"]
        key = f"{prefix}/{project}/{c[:12]}"
        if key in res["pairs"] and "error" not in res["pairs"][key]:
            first = False
            continue
        d = os.path.join(PL.WORK, "b1", c[:12])
        base_setting = next((_nr(row, sc).get("setting") for sc in ("S", "F") if _nr(row, sc) and
                             _nr(row, sc).get("setting")), None) or {}
        rec = {"bench": bench, "project": project, "id": c, "rank": row.get("rank"), "groups": groups,
               "rows_file": os.path.relpath(rf, b1.OUT), "setting": {**base_setting, "NAMERTS_WORKERS": POOL},
               "before": {"init_s": row.get("namerts_init_s"), "universe": row.get("universe"),
                          **{sc: {k: _nr(row, sc).get(k) for k in KEEP if k in _nr(row, sc)}
                             for sc in ("S", "F") if _nr(row, sc)}}}
        if extra:
            rec.update(extra)
        k0, t0 = oom_kills(), time.time()
        try:
            tree = PL.make_tree(os.environ.get("NRISO_TREE") or "nriso-w0", p)
            b1.use_targets(tree)
            if first:
                rec["as_is_check"] = summary(NS.one(tree, p, c, d, row, os.path.join(d, "nr-cache-isocheck"),
                                                    base_setting))
            rec["isolated"] = summary(NS.one(tree, p, c, d, row, os.path.join(d, "nr-cache-iso"), rec["setting"]))
        except Exception:  # noqa: BLE001
            rec["error"] = traceback.format_exc() if FULL else traceback.format_exc()[-1500:]
        first = False
        k1 = oom_kills()
        rec["oom_kills"] = None if k0 is None or k1 is None else k1 - k0
        rec["wall_s"] = round(time.time() - t0, 1)
        rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        rec["machine"] = CM.machine()   # (user, 2026-12-20) "cloud" for every cloud row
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


def _heldout_use(project):
    """(user, 2026-12-23) a held-out project configured as its B1 run had it: heldout_b1.register() (b1.PROJECTS gains
    the six, b1.OUT = results/heldout/b1, which NS._rows reads; the fixed pairs; the generated files of PL.make_tree),
    then b1.use. Both are needed before b1_pairs: without register b1.use has no such project and _rows reads B1's."""
    import heldout_b1 as HB
    HB.register().use(project)
    return HB


def heldout_ids(project):
    """(user, 2026-12-23) the held-out project's pair ids (12 characters), in b1_pairs' order (cloud/nriso_cloud.sh)"""
    _heldout_use(project)
    return [r["id"][:12] for _, r, _ in b1_pairs(project)]


def run_heldout(project):
    """(user, 2026-12-23) held-out: as run_b1 (NRISO_IDS / NRISO_TREE / NRISO_ASIS / NRISO_FULL), configured by
    heldout_b1.py. Offline as every held-out run (heldout_b1._offline): unless networkx (heldout_b1.ONLINE, its rows ran
    online), the pairs' commits are fetched online first (b1.candidates), then this same command (interpreter options
    and cloud/envpass.py kept: sys.orig_argv) starts again inside the project's namespace (NETNS for boto3, NETNS2 for
    the others) with HELDOUT_NETNS=1 / 2, so the whole process, NameRTS's set-up and selection runs included, is
    offline. Each record carries "network", as the held-out rows do."""
    HB = _heldout_use(project)
    ns = None if project in HB.ONLINE else HB.netns(project)
    if ns is not None and os.environ.get("HELDOUT_NETNS") not in ("1", "2"):
        b1.candidates(50)
        if ns is HB.NETNS2:
            HB.netns_hosts()
        print(f"namerts_isolation: held-out {project} runs offline (network namespace, loopback only)", flush=True)
        sys.stderr.flush()
        os.environ["HELDOUT_NETNS"] = "2" if ns is HB.NETNS2 else "1"
        argv = list(getattr(sys, "orig_argv", None) or [sys.executable, os.path.abspath(__file__)] + sys.argv[1:])
        os.execvp(ns[0], ns + [sys.executable] + argv[1:])
    if ns is None:
        net = {"mode": "online", "why": "networkx: its held-out rows ran online (heldout_b1.ONLINE; user, 2026-12-06)"}
    else:
        net = {"mode": "offline", "namespace": "NETNS2" if ns is HB.NETNS2 else "NETNS",
               "command": " ".join(ns[:4]) + " '" + ns[4] + "'" + (f" sh {HB.NETNS_HOSTS}" if ns is HB.NETNS2 else ""),
               "HELDOUT_NETNS": os.environ.get("HELDOUT_NETNS"),
               "why": "as every held-out run (heldout_b1.py; user, 2026-12-06 and 2026-12-23)"}
    run_b1(project, bench="held-out", prefix="HO", extra={"network": net})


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
        return {"init_s": init_s, "did_not_run": dnr, "universe": len(universe),
                "R": {"entry": e, "selected_files": sorted(got)}}
    finally:
        for k, v in keep.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def b1b_ids(rows):
    if FULL:   # (user, 2026-12-17) every counted instance where NameRTS's stored entry exists, in NRISO_REPOS
        repos = set(filter(None, os.environ.get("NRISO_REPOS", "").split(",")))
        return sorted(i for i, r in rows.items() if r.get("status") == "ok" and (r.get("inclusion") or {}).get("included")
                      and _nr(r, "R") and (not repos or r.get("repo") in repos))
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
               "groups": ["full rerun" if FULL else "visible-rule miss"], "setting": {"NAMERTS_WORKERS": POOL}, "excluded_files": excl,
               "before": {"init_s": rr.get("init_s") if rr else r.get("namerts_init_s"), "universe": r.get("universe"),
                          "R": {k: e0.get(k) for k in KEEP if k in e0}}}
        k0, t0 = oom_kills(), time.time()
        try:
            B.configure(r["repo"], envs[(r["repo"], r["version"])])
            if first:
                rec["as_is_check"] = summary(b1b_one(B, P, r, meta[i], {}, "nr-cache-isocheck", excl))
            rec["isolated"] = summary(b1b_one(B, P, r, meta[i], {"NAMERTS_WORKERS": POOL}, "nr-cache-iso", excl))
        except Exception:  # noqa: BLE001
            rec["error"] = traceback.format_exc() if FULL else traceback.format_exc()[-1500:]
        first = False
        k1 = oom_kills()
        rec["oom_kills"] = None if k0 is None or k1 is None else k1 - k0
        rec["wall_s"] = round(time.time() - t0, 1)
        rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        rec["machine"] = CM.machine()   # (user, 2026-12-20) "cloud" for every cloud row
        if os.environ.get("NRISO_TIMING_NOTE"):   # (user, 2026-12-07) run beside other lanes: its times are marked
            rec["timing_note"] = os.environ["NRISO_TIMING_NOTE"]
        res["pairs"][key] = rec
        save(res)
        iso = rec.get("isolated") or {}
        print(time.strftime("%H:%M:%S"), key, (rec.get("error") or "")[-300:] or
              ((rec["before"]["R"]).get("selected"), (iso.get("R") or {}).get("selected"),
               len(rec["before"]["R"].get("missed_visible") or []), len((iso.get("R") or {}).get("missed_visible") or [])),
              "init", rec["before"]["init_s"], "->", iso.get("init_s"), "oom", rec["oom_kills"], flush=True)


def _listing(t, c):
    """sha256 of commit C's file list in repository T without the recorder's .dc-engine/ files (None if absent)."""
    import hashlib
    import subprocess
    r = subprocess.run(["git", "-C", t, "ls-tree", "-r", c], capture_output=True, text=True)
    if r.returncode:
        return None
    return hashlib.sha256("".join(l + "\n" for l in r.stdout.splitlines()
                                  if not l.split("\t", 1)[1].startswith(".dc-engine/")).encode()).hexdigest()


def _BASE_TREES():
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "cloud", "nriso", "base_trees.json")
    return json.load(open(f)) if os.path.exists(f) else {}


def run_b3(repo):
    """(user, 2026-12-17) B3, NameRTS isolated (NRISO_POOL), every stored ok case of `repo` where NameRTS's entry ran.
    Per instance: a copy of its SWE environment (b3_testmon_rerun.env_copy, suffix .nriso; the live one is only read),
    the base tree installed into the copy (b3.base_tree, worker tree 8) and checked against the stored base commit,
    the stored base outcomes, map and universe (checked against the row), NAMERTS_EXCLUDE from the base outcomes as
    b3.setup_instance sets it, NameRTS's set-up at the base in its own tree (b1-nr-w8); then per case the patch as
    b3.run_case_once strips it, applied to NameRTS's tree and selected, scored with b1.score against the stored row's
    failing tests, visible.annotate_new, b3.session_visible for a session failure, b3.summary. The first instance is
    also set up in one process (as stored) as the reproduction check."""
    import re
    import b1b
    import b3
    import b3_testmon_rerun as TM
    import swe_eval as E
    import swe_install_edits as IE
    import swe_probe as P
    TM.COPIES = os.path.join(TM.W, "swe", "envcopies")
    stored = TM.stored_rows()
    meta, envs = P.load_instances(), b1b.envs_ok()
    res = load()
    first = True
    for x, cs in b3.cases():
        if x["repo"] != repo:
            continue
        cs = [c for c in cs if c["id"] in stored and stored[c["id"]][1].get("status") == "ok"
              and isinstance(((stored[c["id"]][1].get("A") or {}).get("tools") or {}).get("namerts"), dict)
              and "selected" in stored[c["id"]][1]["A"]["tools"]["namerts"]]
        todo = [c for c in cs if f"B3/{c['id']}" not in res["pairs"] or "error" in res["pairs"][f"B3/{c['id']}"]]
        if not todo:
            first = False
            continue
        inst = x["instance"]
        old0 = stored[cs[0]["id"]][1]
        k0, t0 = oom_kills(), time.time()
        head = {"bench": "B3", "project": repo, "instance": inst, "groups": ["full rerun"],
                "setting": {"NAMERTS_WORKERS": POOL}}
        try:
            src_py = envs[(x["repo"], x["version"])]
            dst = os.path.join(TM.COPIES, os.path.basename(os.path.dirname(os.path.dirname(src_py))) + ".nriso")
            swe_envlock_copy(TM, src_py, dst)
            py = os.path.join(dst, "bin", "python")
            b3.configure(x["repo"], x["version"], py)
            m = meta[inst]
            b3.STEPS = b3.STEPS or b3.Steps()   # (2026-12-20) as b3's own entry points: base_tree records its steps
            tree, f, _inst = b3.base_tree(m, 8)
            if f != old0.get("base_commit_tree"):
                # (2026-12-20 night watch) a stored base commit may hold the recorder's own .dc-engine/ files (left in
                # the PC's work tree when it was committed): the same base when every other file is equal, by the
                # PC's file lists (results/cloud/nriso/base_trees.json, lanes/base_trees.py)
                if _listing(tree, f) != _BASE_TREES().get(old0.get("base_commit_tree")):
                    raise RuntimeError(f"base tree commit {f} differs from the stored {old0.get('base_commit_tree')}")
                head["base_tree_equal_but"] = ".dc-engine/ (recorder files in the stored commit)"
            if not any(os.path.exists(os.path.join(tree, t_)) for t_ in PL.CFG["targets"]):
                alt = os.path.join(PL.CFG["pkg"], "tests")
                if os.path.isdir(os.path.join(tree, alt)):
                    PL.CFG["targets"], PL.CFG["test_dirs"] = [alt], alt
            d_old = os.path.join(PL.WORK, "b3", inst)
            base = {k: tuple(v) for k, v in PL.jload(os.path.join(d_old, "base_outcomes.json")).items()}
            cov = PL.jload(os.path.join(d_old, "covmap.json"))
            universe, missing = b1.universe_at(cov, base, PL.failing(base), "plain")
            universe = set(universe)
            if len(universe) != old0.get("universe"):
                raise RuntimeError(f"universe {len(universe)} differs from the stored {old0.get('universe')}")
            plain = {k: tt for k, (ok_, tt) in base.items()}
            excl = sorted(n for n, (ok_, _) in base.items() if "::" not in n and not ok_)
            if excl:
                os.environ["NAMERTS_EXCLUDE"] = ",".join(excl)
            else:
                os.environ.pop("NAMERTS_EXCLUDE", None)
            nr_tree = b1b.side_tree(tree, f)("b1-nr-w8")
            d = os.path.join(PL.WORK, "b3nriso", inst)
            os.makedirs(d, exist_ok=True)

            def init(setting, sub):
                keep = {k: os.environ.get(k) for k in setting}
                os.environ.update(setting)
                try:
                    cache = os.path.join(d, sub)
                    import shutil
                    shutil.rmtree(cache, ignore_errors=True)
                    t = time.time()
                    PL.nrinit(nr_tree, cache)
                    return cache, round(time.time() - t, 1), b1.tool_run_interrupted(nr_tree, t)
                finally:
                    for k, v in keep.items():
                        os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
            runs = []
            if first:
                runs.append(("as_is_check", {}, "nr-cache-isocheck"))
            runs.append(("isolated", {"NAMERTS_WORKERS": POOL}, "nr-cache-iso"))
            per = {c["id"]: {} for c in todo}
            for label, setting, sub in runs:
                cache, init_s, dnr = init(setting, sub)
                tp_files = set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", m.get("test_patch") or ""))
                for c in todo:
                    fn, old = stored[c["id"]]
                    agent, _ = E.without_files(b3.patch_text(c), tp_files)

                    def base_text(p_):
                        p_ = os.path.join(nr_tree, p_)
                        return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
                    agent, _ = IE.strip(agent, inst.rsplit("-", 1)[0], m.get("version") or "", base_text)
                    b3.apply_forward(nr_tree, agent)
                    try:
                        t = time.time()
                        got = PL.namerts("select", nr_tree, cache)
                        secs = round(time.time() - t, 1)
                    finally:
                        b1.to_parent(nr_tree, f)
                    sel = {n for n in universe if n.split("::", 1)[0] in set(got)}
                    extra = {"selection_s": secs, "files": len(set(got))}
                    if dnr:
                        extra["did_not_run"] = dnr
                    oldA = old["A"]
                    e = b1.score({"namerts": sel}, {"namerts": extra}, universe, plain, oldA.get("failing") or [], {},
                                 oldA.get("edited_test_files") or [])["namerts"]
                    A = {k: v for k, v in oldA.items() if k not in ("tools", "visible_rule", "selections")}
                    A["tools"] = {"namerts": e}
                    visible.annotate_new(A, {"namerts": sorted(got)})
                    if old.get("collect_failure") == "session":
                        b3.session_visible(A)
                    per[c["id"]][label] = {"init_s": init_s, "did_not_run": dnr, "universe": len(universe),
                                           "A": {"entry": A["tools"]["namerts"], "selected_files": sorted(got)},
                                           "b3": b3.summary(A, old["universe_s"], old["universe"]).get("namerts"),
                                           "visible_rule": A.get("visible_rule")}
            for c in todo:
                fn, old = stored[c["id"]]
                e0 = old["A"]["tools"]["namerts"]
                rec = {**head, "id": c["id"], "rows_file": fn, "env_copy": os.path.relpath(dst, TM.W),
                       "excluded_files": excl,
                       "before": {"init_s": old.get("namerts_init_s"), "universe": old.get("universe"),
                                  "A": {k: e0.get(k) for k in KEEP if k in e0},
                                  "b3": (old.get("b3") or {}).get("namerts")}}
                for label in per[c["id"]]:
                    rec[label] = summary(per[c["id"]][label])
                    rec[label]["b3"] = per[c["id"]][label]["b3"]
                res["pairs"][f"B3/{c['id']}"] = rec
        except Exception:  # noqa: BLE001
            err = traceback.format_exc()
            for c in todo:
                res["pairs"][f"B3/{c['id']}"] = {**head, "id": c["id"], "error": err}
        first = False
        k1 = oom_kills()
        for c in todo:
            r_ = res["pairs"][f"B3/{c['id']}"]
            r_["oom_kills"] = None if k0 is None or k1 is None else k1 - k0
            r_["wall_s_instance"] = round(time.time() - t0, 1)
            r_["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            r_["machine"] = CM.machine()
            if os.environ.get("NRISO_TIMING_NOTE"):
                r_["timing_note"] = os.environ["NRISO_TIMING_NOTE"]
        save(res)
        print(time.strftime("%H:%M:%S"), "B3", inst, len(todo), "cases",
              [((res["pairs"][f"B3/{c['id']}"].get("before") or {}).get("A", {}).get("selected"),
                ((res["pairs"][f"B3/{c['id']}"].get("isolated") or {}).get("A") or {}).get("selected"))
               for c in todo], "oom", res["pairs"][f"B3/{todo[0]['id']}"].get("oom_kills"),
              (res["pairs"][f"B3/{todo[0]['id']}"].get("error") or "")[-300:], flush=True)


def swe_envlock_copy(TM, src_py, dst):
    """The environment copied under its lock (no process running from it), as b3_testmon_rerun.env_copy."""
    import shutil
    import subprocess
    import swe_envlock
    import b3
    src = os.path.dirname(os.path.dirname(src_py))
    swe_envlock.hold(src_py, wait_busy=True, log=b3.log)
    try:
        if os.path.exists(dst):
            shutil.rmtree(dst)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run(["cp", "-a", src, dst], check=True)
    finally:
        swe_envlock.release()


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
    if FULL:   # (user, 2026-12-17) the full rerun's report
        return report_full(res)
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
        for sc in ("S", "F", "R", "A"):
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


def report_full(res):
    """The full rerun beside the stored one-process rows (which stay; the main tables use one process for sympy, dask,
    xarray and sqlalchemy, and NameRTS's own setting elsewhere)."""
    L = ["# NameRTS in its own isolation mode: full rerun beside the stored one-process rows", "",
         f"Generated by `namerts_isolation.py report` (NRISO_FULL=1) from `results/namerts_isolation_full.json` "
         f"({time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())}); lanes/nriso_full.sh, user 2026-12-17. Stored rows are "
         "not replaced: both configurations are reported side by side.", "",
         "- Isolated: `xargs -a tests_to_run.txt pytest -n <n> --dist=isolation`, NameRTS's own mode, n = NameRTS's own "
         "pool where it fits 16 GB (NAMERTS_ISOMEASURE.md), per pair in the `setting` column of the JSON. B1b and B3 flask "
         "use n = 2 (never measured; the smallest pool that isolates).",
         "- One process: the stored rows (`xargs -a tests_to_run.txt pytest`). The as-is check reruns one process on the "
         "same lane for the first pair of each project or instance.",
         "- Scores use the stored outcomes (failing tests, universe, plain-run times). Missed: failing tests missed "
         "(visible rule in brackets); the visible rule is the main scoring.",
         "- The full selected sets (NameRTS selects files) are in the JSON (`selected_files`); errors keep their full text.", ""]
    acc = {}
    for key, rec in res["pairs"].items():
        bench, proj = rec.get("bench"), rec.get("project")
        a = acc.setdefault((bench, proj), {"pairs": 0, "errors": 0, "scen": 0, "mv_b": 0, "mv_a": 0, "changed": [],
                                           "ts_b": [], "ts_a": [], "init_b": [], "init_a": [], "asis": []})
        a["pairs"] += 1
        if rec.get("error"):
            a["errors"] += 1
            continue
        bef, iso, chk = rec.get("before") or {}, rec.get("isolated") or {}, rec.get("as_is_check") or {}
        if bef.get("init_s"):
            a["init_b"].append(bef["init_s"])
        if iso.get("init_s"):
            a["init_a"].append(iso["init_s"])
        for sc in ("S", "F", "R", "A"):
            b, n = bef.get(sc), iso.get(sc)
            if not b or not n:
                continue
            a["scen"] += 1
            a["mv_b"] += bool(b.get("missed_visible"))
            a["mv_a"] += bool(n.get("missed_visible"))
            if sorted(b.get("missed_visible") or []) != sorted(n.get("missed_visible") or []):
                a["changed"].append(f"{rec['id'][:12] if bench == 'B1' else rec['id']} {sc}")
            if b.get("time_share") is not None and n.get("time_share") is not None:
                a["ts_b"].append(b["time_share"])
                a["ts_a"].append(n["time_share"])
            if chk.get(sc):
                a["asis"].append(all(chk[sc].get(k) == b.get(k) for k in ("selected", "files", "missed")))

    def med(v, pct=True):
        return "—" if not v else (f"{100 * statistics.median(v):.1f}" if pct else f"{statistics.median(v):.0f}")
    L += ["| Bench | Project | Pairs | Errors | Scenarios | Visible misses: one process → isolated | Median % time "
          "one process → isolated | Median set-up s one process → isolated | As-is reproduced |",
          "|---|---|---|---|---|---|---|---|---|"]
    for (bench, proj), a in sorted(acc.items()):
        L.append(f"| {bench} | {proj} | {a['pairs']} | {a['errors']} | {a['scen']} | {a['mv_b']} → {a['mv_a']} | "
                 f"{med(a['ts_b'])} → {med(a['ts_a'])} | {med(a['init_b'], False)} → {med(a['init_a'], False)} | "
                 f"{sum(a['asis'])} of {len(a['asis'])} |")
    ch = [f"{b} {p}: " + ", ".join(a["changed"]) for (b, p), a in sorted(acc.items()) if a["changed"]]
    L += ["", "Scenarios whose visible misses differ between one process and isolated:", ""] + (
        [f"- {x}" for x in ch] or ["- none"])
    for p, why in (res.get("skipped") or {}).items():
        L.append(f"- {p}: not rerun: {why}.")
    rb = sorted(k for k, r in res["pairs"].items() if r.get("timing_note"))
    if rb:
        L += ["", f"Timing: {res['pairs'][rb[0]]['timing_note']}."]
    open(MD, "w").write("\n".join(L).rstrip() + "\n")
    print(MD)


def _medians(res):
    out = ["", "Medians over the scenarios with a result in both runs:", "",
           "| Bench | Sc | Scenarios | Median % tests before → after | Median % time before → after |",
           "|---|---|---|---|---|"]
    acc = {}
    for rec in res["pairs"].values():
        bef, iso = rec.get("before") or {}, rec.get("isolated") or {}
        for sc in ("S", "F", "R", "A"):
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
    # (user, 2026-12-17) NRISO_MEAS_SUFFIX: a second measurement beside the first (the xarray memory check before the
    # full rerun), kept under its own key; fit_n and the report read every complete run
    key = f"B1/{project}/n{n}" + os.environ.get("NRISO_MEAS_SUFFIX", "")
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


def fit_n(project, cap_mb=16384):
    """(user, 2026-12-17) NameRTS's own n for the project (60 where it has none), capped by the measurement's fit rule
    (measure_report: the anon peak's rise per pre-started worker, 2x margin, under cap_mb); 0 when fewer than two
    isolated set-ups completed (no isolated run fits, as for sympy, dask, xarray and sqlalchemy at n = 2)."""
    runs = (PL.jload(MEAS) or {}).get("runs", {})
    iso = sorted((r for r in runs.values() if r["project"] == project and r["n"] > 1 and r.get("complete")
                  and r.get("anon_peak_mb")), key=lambda r: r["n"])
    if len(iso) < 2:
        return 0
    a, b = iso[0], iso[-1]
    per = max(1.0, (b["anon_peak_mb"] - a["anon_peak_mb"]) / (b["n"] - a["n"]))
    base = max(0.0, a["anon_peak_mb"] - per * a["n"])
    return max(0, min(OWN_N.get(project, 60), int((cap_mb - base) // (2 * per))))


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
    import cloud_moved as CM
    _mv = CM.moved(*(a[1:2] if a[0] in ("b1", "b3", "heldout") else
                     os.environ.get("NRISO_REPOS", "").split(",") if a[0] == "b1b" else []))
    if _mv:   # (user, 2026-12-20) its remaining work runs on the cloud machine
        print(f"{a[0]} {_mv}: moved to the cloud machine (overnight/cloud_moved); not run here", flush=True)
        sys.exit(0)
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
    elif a[0] == "fit-n":
        print(fit_n(a[1]))
    elif a[0] == "b3":
        run_b3(a[1])
    elif a[0] == "heldout":   # (user, 2026-12-23)
        run_heldout(a[1])
    elif a[0] == "heldout-ids":
        print(" ".join(heldout_ids(a[1])))
    else:
        report()
