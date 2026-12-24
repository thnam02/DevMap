"""tm_cwdguard_1224.py (user, 24 Dec 2026; TOOL_ADJUSTMENTS.md, results/PAPER_CHECKS_1224_RUNS.md): testmon's
re-recordings with the harness plugin plug/cwdguard.py (PROVISO_TESTMON_CWDGUARD=1, pipeline.testmon) and its
re-selections, for the 174 stored recordings short by more than 1% (results/papercheck1224/tm_recordings.json,
"short_over_1pct": B1 datasette 52 and dask 2; B1b sphinx 85 and pylint-4339; B3 sphinx 34 instances, 84 cases).
testmon only: no other tool is run, no test outcome is re-run. Nothing stored is changed or removed.

Counted rows: papercheck1224_tmcheck.counted() (the rows the paper counts; B1 datasette and B1b: the v2.5.1 redo rows,
B1 dask: native v2.5.1 rows, B3: b3.rows()). Per recording, through the code paths that made it:
  B1   the pair's tree at P (a --shared clone of the project's source, in /dev/shm), the project's own environment
       (the shared venv for datasette, nrbench-venvs/dask; its fingerprint must equal the row's `env`), b1.use_targets;
       recording = pipeline.testmon with the plugin; per scenario (S: b1.apply_source, F: b1.apply_full)
       pipeline.testmon_select, cut to the row's universe (b1.universe_at, the row's definition; size checked) plus the
       no-extension files, scored with b1.score against the row's failures and reference sets (b1.affected on the map
       the row was scored with, its sizes checked against the row; not reproduced -> no SafeR fields, said so),
       visible.annotate_new.
  B1b  F built as b1b.fixed_tree builds it (base + test patch + reference fix, committed with the base's date; F's hash
       must equal the stored map's base commit) in a /dev/shm tree, installed (editable, --no-deps) into a COPY of the
       instance's SWE environment in /dev/shm (taken under the environment's lock with no other process in it; the
       copy's dependency fingerprint is checked against the row's env_deps); recording at F; the fix reversed
       (b1b.reverse); selection; scored as above (scenario R). pylint-4339 (2.8): its selection with -m "" after
       setup.cfg's -m "not acceptance", as its counted row (testmon_pylint_m.py).
  B3   the instance's base tree as b3.base_tree builds it (base + reference tests, committed), installed into the
       environment copy; recording; per counted case the agent patch applied by b3's rule (swe_eval.without_files,
       swe_install_edits.strip, b3.apply_forward); selection; scored as b3 scores it (b1.score, visible.annotate_new,
       b3.session_visible, b3.summary).
Before each new selection, the stored database's own selection is made again in the same state ("as-is check") and
compared with the stored selection side file (test ids with the tree path normalised); a package-list mismatch (an SWE
environment's project carries its install date in its version) is recorded as "not checkable".

Outputs (beside the stored data; none of it is read by any statistic until the main session decides):
  results/<b1/PROJECT | b1b | b3>/testmon-cwdguard-20261224/cases.jsonl   one line per case: the recording (exit, pytest
      summary, cwdguard's restores, database counts against the plain run), per scenario the as-is check, the new
      entry and the counted row's entry (as_is_20261224)
  results/<...>/testmon-cwdguard-20261224/rows.jsonl   the counted row with testmon's entries replaced by the new ones
      (each keeping the old entry under as_is_20261224) and `testmon_cwdguard_20261224` (label: cwdguard, date, tool
      and harness commits); for B3 also b3.testmon
  <pair or instance folder>/testmondata.cwdguard-20261224.gz   the new database (the stored testmondata untouched)
  <pair or instance folder>/testmon-cwdguard-20261224/<sc>_selections.json   the new selection side files

  python tm_cwdguard_1224.py control                 item 2 controls -> results/papercheck1224/tm_cwdguard_controls.json
  python tm_cwdguard_1224.py run [--workers N] [--only b1,swe]   item 3 driver (each unit in its own niced scope)
  python tm_cwdguard_1224.py unit KEY WORKER         one unit (a B1 pair, or one SWE environment version's instances)
  python tm_cwdguard_1224.py status                  counts done / errors per group
Gate before each unit: no timing block (tmux session or user unit named *timing* / *trackf* that runs something) and
C: free >= 9.5 GiB (under 9.0: the driver stops and says so)."""
from __future__ import annotations

import collections
import fcntl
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
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import visible  # noqa: E402

TAG = "cwdguard-20261224"
# (user, 2026-12-24 ~03:55Z, B1C_PREREG.md item 3) test files testmon runs without, their tests counted as always
# selected (pipeline._noext_test_files, the pygments kind): sphinx's test_quickstart.py renders the template
# sphinx/templates/quickstart/Makefile_t, a file name without a "." that crashes testmon's get_file; pylint 2.8's
# tests/lint/unittest_lint.py fakes sys.path with ints, which crashes coverage at testmon's batch close
# (diag1224/tm_crashdiag.py, ~/proviso-work/dx1224)
TM_IGNORE = {"sphinx-doc__sphinx": ["tests/test_quickstart.py"], "pylint-dev__pylint": ["tests/lint/unittest_lint.py"]}
ASIS = "as_is_20261224"
SHM = "/dev/shm/pc1224tm"
W = PL.BASE_WORK
RES = os.path.join(HERE, "results")
LOG = os.path.expanduser("~/proviso-logs/pc1224tm.log")
SHORT = os.path.join(RES, "papercheck1224", "tm_recordings.json")
CONTROLS = os.path.join(RES, "papercheck1224", "tm_cwdguard_controls.json")
B1_PY = {"datasette": os.path.expanduser("~/proviso-work/venv/bin/python"),
         "dask": os.path.join(W, "nrbench-venvs", "dask", "bin", "python"),
         "pvlib": os.path.join(W, "nrbench-venvs", "pvlib", "bin", "python")}
C_MIN, C_PAUSE = 9.0, 9.5
os.environ["PATH"] = os.path.expanduser("~/.local/bin") + os.pathsep + os.environ.get("PATH", "/usr/bin:/bin")   # uv
SUMMARY = re.compile(r"(\d+) (failed|passed|skipped|xfailed|xpassed|errors?|deselected|warnings?)")
TREE_RE = re.compile(r"(?:/home/[^\s\]\[:]*?/trees/[^/\]\[:]+|/dev/shm/pc1224tm/w\d+/[^/\]\[:]+)/")
SWE_HOW = [None]
SELECT_M = {"pylint-dev__pylint-4339": ["-m", ""]}   # as its counted row (testmon_pylint_m.py): selection only


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(*a):
    line = " ".join(str(x) for x in (now(), *a))
    print(line, flush=True)
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a") as fh:
        fh.write(line + "\n")


def norm(n):
    return TREE_RE.sub("<tree>/", n)


def c_free():
    s = os.statvfs("/mnt/c")
    return s.f_bavail * s.f_frsize / 2 ** 30


def timing_blocks():
    out = []
    r = subprocess.run(["tmux", "list-panes", "-a", "-F", "#{session_name}\t#{pane_pid}\t#{pane_current_command}"],
                       capture_output=True, text=True)
    for line in r.stdout.splitlines():
        try:
            s, pid, cmd = line.split("\t")
        except ValueError:
            continue
        if any(w in s.lower() for w in ("timing", "trackf")) and not s.startswith("pc1224tm"):
            kids = ""
            try:
                kids = open(f"/proc/{pid}/task/{pid}/children").read().split()
            except OSError:
                pass
            if cmd not in ("bash", "sh", "zsh", "tail", "less") or kids:
                out.append(f"tmux:{s}({cmd})")
    r = subprocess.run(["systemctl", "--user", "list-units", "--state=active", "--no-legend", "--plain"],
                       capture_output=True, text=True)
    for line in r.stdout.splitlines():
        u = (line.split() or [""])[0]
        if any(w in u.lower() for w in ("timing", "trackf")):
            out.append(f"unit:{u}")
    return sorted(set(out))


def gate(who):
    said = None
    while True:
        tb, cf = timing_blocks(), c_free()
        if cf < C_MIN:
            raise SystemExit(f"C: free {cf:.2f} GiB, under {C_MIN}: stopped (item 3 has to go elsewhere)")
        if not tb and cf >= C_PAUSE:
            if said:
                log(who, "gate open")
            return
        why = f"timing block {tb}" if tb else f"C: free {cf:.2f} GiB (< {C_PAUSE})"
        if why != said:
            log(who, "WAIT:", why)
            said = why
        time.sleep(60)


def tool_label():
    head = subprocess.run(["git", "-C", HERE, "rev-parse", "--short=9", "HEAD"], capture_output=True, text=True).stdout.strip()
    return {"cwdguard": True, "date": "2026-12-24", "tag": TAG, "proviso": b1.proviso_version(), "harness_commit": head,
            "testmon": "pytest-testmon 2.2.0 (the environment's own)", "plugin": "research/v2/plug/cwdguard.py",
            "why": "testmon 2.2.0 crashes at a batch boundary when a test removes or changes the working directory and "
                   "keeps a partial database (results/PAPER_CHECKS_1224_RUNS.md; TOOL_ADJUSTMENTS.md, user 2026-12-24)"}


# ------------------------------------------------------------------------------------------------ cases

def short_keys():
    d = json.load(open(SHORT))
    return {(x["bench"], x["project"], x["id"]) for x in d["short_over_1pct"]}


def all_cases():
    """[(bench, project, case id, row, stored, folder, stored database)] of the 174 short recordings' counted rows."""
    import papercheck1224_tmcheck as T
    keys = short_keys()
    out = []
    for bench, proj, cid, row, stored in T.counted():
        d, db, how, entry = T.recording_of(bench, proj, cid, row, stored)
        key = (bench, proj, cid if bench != "B3" else row["instance"])
        if key in keys:
            out.append((bench, proj, cid, row, stored, d, db))
    return out


def units(cases):
    """{key: [cases]}: a B1 pair is a unit; the SWE cases (B1b, B3) of one environment (repo, version) are one unit."""
    out = collections.OrderedDict()
    for c in cases:
        bench, proj, cid, row = c[:4]
        if bench == "B1":
            out.setdefault(f"b1:{proj}:{cid[:12]}", []).append(c)
        else:
            out.setdefault(f"swe:{row.get('repo')}:{row.get('version')}", []).append(c)
    return out


def out_dir(bench, proj):
    return {"B1": os.path.join(RES, "b1", proj), "B1b": os.path.join(RES, "b1b"), "B3": os.path.join(RES, "b3")}[bench] \
        + f"/testmon-{TAG}"


def append(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.write(json.dumps(obj, default=str) + "\n")
        fcntl.flock(fh, fcntl.LOCK_UN)


def done_ids():
    done, err = set(), {}
    for f in glob.glob(os.path.join(RES, "b1", "*", f"testmon-{TAG}", "cases.jsonl")) + \
            [os.path.join(RES, b, f"testmon-{TAG}", "cases.jsonl") for b in ("b1b", "b3")]:
        if os.path.exists(f):
            for line in open(f):
                if line.strip():
                    r = json.loads(line)
                    if r.get("error"):
                        err[r["id"]] = r["error"][-300:]
                    else:
                        done.add(r["id"])
                        err.pop(r["id"], None)
    return done, err


# ------------------------------------------------------------------------------------------------ helpers

def wdir(wi):
    d = os.path.join(SHM, f"w{wi}")
    os.makedirs(d, exist_ok=True)
    return d


def set_tmp(wi):
    t = os.path.join(wdir(wi), "tmp")
    shutil.rmtree(t, ignore_errors=True)
    os.makedirs(t)
    os.environ["TMPDIR"] = t
    return t


def cleanup(wi):
    """Processes a test left running (PROVISO_PY in their environment, working directory under this worker's folder);
    the worker's temporary folder emptied."""
    import signal
    me, anc, p = os.getpid(), set(), os.getpid()
    while p > 1:
        anc.add(p)
        try:
            p = int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
    killed = 0
    for pid in (int(x) for x in os.listdir("/proc") if x.isdigit()):
        if pid == me or pid in anc:
            continue
        try:
            if b"PROVISO_PY=" not in open(f"/proc/{pid}/environ", "rb").read():
                continue
            cwd = os.readlink(f"/proc/{pid}/cwd")
        except OSError:
            continue
        if (cwd + "/").startswith(wdir(wi) + "/"):
            try:
                os.kill(pid, signal.SIGKILL)
                killed += 1
            except OSError:
                pass
    set_tmp(wi)
    return killed


def clone_tree(src, tree):
    if not os.path.isdir(os.path.join(tree, ".git")):
        os.makedirs(os.path.dirname(tree), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, tree], check=True)


def db_names(db):
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        rec = {r[0] for r in c.execute("SELECT test_name FROM test_execution WHERE duration IS NOT NULL")}
        listed = {r[0] for r in c.execute("SELECT test_name FROM test_execution")}
    finally:
        c.close()
    return rec, listed


def db_check(db, d):
    """The database against the plain run (base_outcomes.json; skips file where kept)."""
    rec, listed = db_names(db)
    base = PL.jload(os.path.join(d, "base_outcomes.json")) or {}
    plain = {n for n in base if "::" in n}
    sk = PL.jload(os.path.join(d, "base_outcomes.json.skips"))
    rn, pn = {norm(x) for x in rec}, {norm(x) for x in plain}
    out = {"recorded": len(rec), "listed": len(listed), "plain": len(pn), "plain_recorded": len(pn & rn),
           "plain_not_recorded": len(pn - rn), "plain_not_recorded_examples": sorted(pn - rn)[:10],
           "recorded_not_in_plain": len(rn - pn),
           "short_pct": round(100 * len(pn - rn) / len(pn), 3) if pn else None}
    if sk is not None:
        sn = {norm(x) for x in sk}
        out.update(skips=len(sn), skips_recorded=len(sn & rn), recorded_not_in_plain_or_skips=len(rn - pn - sn))
    return out, rec


def record(tree, wi):
    """pipeline.testmon with the plugin, into this worker's /dev/shm folder. (database path, info)."""
    db = os.path.join(wdir(wi), "db", "testmondata")
    os.makedirs(os.path.dirname(db), exist_ok=True)
    for s in ("", "-wal", "-shm"):
        if os.path.exists(db + s):
            os.remove(db + s)
    os.environ["PROVISO_TESTMON_CWDGUARD"] = "1"
    PL.LAST_PYTEST[0] = None
    t = time.time()
    got = PL.testmon(tree, db)
    secs = round(time.time() - t, 1)
    lp = PL.LAST_PYTEST[0] or {}
    tail = (lp.get("stdout") or "").strip().splitlines()
    last = tail[-1] if tail else ""
    summ = {k.rstrip("s") if k.startswith("error") else k: int(n) for n, k in SUMMARY.findall(last)}
    g = PL.jload(lp.get("cwdguard_out")) if lp.get("cwdguard_out") else None
    info = {"record_s": secs, "exit": lp.get("rc"), "summary_line": last[-300:], "summary": summ,
            "cwdguard": lp.get("cwdguard"),
            "internalerror": "INTERNALERROR" in (lp.get("stdout") or "") + (lp.get("stderr") or ""),
            "restores": None if g is None else {"tests": g.get("tests"), "restored_gone": g.get("n_restored_gone"),
                                                "restored_changed": g.get("n_restored_changed"),
                                                "first_gone": (g.get("restored_gone") or [])[:5],
                                                "first_changed": (g.get("restored_changed") or [])[:5]}}
    if info["exit"] not in (0, 1):
        ie = [l_ for l_ in tail if l_.startswith("INTERNALERROR>")]
        info["internalerror_lines"] = "\n".join(ie[-60:])[-6000:]
        info["stdout_tail"] = "\n".join(tail[-30:])[-3000:]
        info["stderr_tail"] = (lp.get("stderr") or "")[-2000:]
    if lp.get("cwdguard_out") and os.path.exists(lp["cwdguard_out"]):
        os.remove(lp["cwdguard_out"])   # its counts are in the case line
    return got, info


def keep_db(db, d):
    try:
        c = sqlite3.connect(db)
        c.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        c.close()
    except sqlite3.Error:
        pass
    dst = os.path.join(d, f"testmondata.{TAG}.gz")
    with open(db, "rb") as fi, gzip.open(dst + ".tmp", "wb", compresslevel=6) as fo:
        shutil.copyfileobj(fi, fo)
    os.replace(dst + ".tmp", dst)
    return os.path.relpath(dst, W)


def select(tree, db, extra_m=None):
    """pipeline.testmon_select: {"got", "secs", "status", "errs"} or {"error"}."""
    keep = PL.CFG.get("testmon_extra")
    if extra_m is not None:
        PL.CFG["testmon_extra"] = extra_m
    try:
        t = time.time()
        got = PL.testmon_select(tree, db)
        return {"got": list(got), "secs": round(time.time() - t, 2), "status": PL.TESTMON_LAST.get("status"),
                "errs": PL.TESTMON_LAST.get("collect_errors")}
    except Exception as e:  # noqa: BLE001
        return {"error": repr(e)[:1500], "package_check": PL.TESTMON_LAST.get("package_check")}
    finally:
        if extra_m is not None:
            PL.CFG["testmon_extra"] = keep


def stored_raw(sc_row):
    ref = (sc_row or {}).get("selections") or {}
    if not ref.get("file"):
        return None
    x = PL.jload(os.path.join(W, ref["file"]))
    return None if x is None else x.get("testmon")


def asis_check(sel, stored):
    if "error" in sel:
        pc = (sel.get("package_check") or {}).get("result")
        return {"result": "not checkable" if pc == "differs" else "selection failed", "why": sel["error"][:400]}
    if stored is None:
        return {"result": "no stored side file"}
    a, b = {norm(x) for x in sel["got"]}, {norm(x) for x in stored}
    return {"result": "equal" if a == b else "differs", "rerun": len(a), "stored": len(b), "only_rerun": len(a - b),
            "only_stored": len(b - a), "examples": sorted(a ^ b)[:6]}


def score_new(sel, universe, plain, failing, ref, ref_ok, edited, rt, tree):
    always = {n for n in universe if n.split("::", 1)[0] in set(PL._noext_test_files(tree))}
    if "error" in sel:
        return {"error": sel["error"][:600]}, None
    got = [rt(n) for n in sel["got"]] if rt else list(sel["got"])
    s = (set(got) & set(universe)) | always
    extra = {"selection_s": sel["secs"], "collect_errors": sel["errs"], "status": sel["status"]}
    e = b1.score({"testmon": s}, {"testmon": extra}, set(universe), plain, failing, ref if ref_ok else {},
                 edited)["testmon"]
    if not ref_ok:
        e["safer_not_scored"] = "the row's reference sets were not reproduced here (sizes differ): no skipped_* fields"
    raw = {"testmon": sorted(sel["got"]), "testmon_collect_errors": sel["errs"], "testmon_always_added": sorted(always)}
    fake = {"tools": {"testmon": e}}
    visible.annotate_new(fake, raw)
    return e, (raw, fake.get("visible_rule"))


def retree(universe, trees):
    import valuerts_only as VO
    return VO._retree(set(universe), trees)


def redo_map(d, row, stored):
    """The map the counted row was scored with (abl251.map_of's rule): the pair's own (native rows); a redo row whose
    record_s says "map from valuerts-v2.5": that redo's map; else the v2.5.1 redo's. None when it is no longer kept."""
    if not stored:
        p = os.path.join(d, "covmap.json")
    elif str(row.get("record_s", "")).startswith("map from valuerts-v2.5"):
        p = os.path.join(d, "valuerts-v2.5", "covmap.json")
    else:
        p = os.path.join(d, "valuerts-v2.5.1", "covmap.json")
    return p if os.path.exists(p) else None


def ref_of(tree, cov, universe, sc_row):
    if cov is None:
        return {}, False, "the map the row was scored with is no longer kept"
    ref, _ = b1.affected(tree, cov, set(universe))
    sizes = {k: (None if v is None else len(v)) for k, v in ref.items()}
    return ref, sizes == (sc_row.get("ref") or {}), sizes


def new_entry(e, old, label):
    return {**e, "cwdguard": True, "rerecorded": label["tag"], ASIS: old}


# ------------------------------------------------------------------------------------------------ B1

def b1_case(wi, proj, cid, row, stored, d, db_old, ctl=False):
    b1.use(proj)
    PL.PY = B1_PY[proj]
    b1._FP = None
    fp = b1.fingerprint()
    if fp["hash"] != (row.get("env") or {}).get("hash"):
        raise RuntimeError(f"environment {PL.PY} fingerprint {fp} differs from the row's {row.get('env')}")
    if PL.CFG.get("sync"):
        raise RuntimeError("the project syncs packages into its environment per pair: not done here")
    p, c = row["parent"], row["id"]
    set_tmp(wi)
    tree = os.path.join(wdir(wi), f"tmcg-{proj}-w{wi}")
    clone_tree(PL.src_repo(), tree)
    PL.plain_checkout(tree, p)
    b1.to_parent(tree, p)
    b1.use_targets(tree)
    out = {"bench": "B1", "project": proj, "id": cid, "parent": p, "python": PL.PY, "env": fp, "at": now(),
           "stored_database": os.path.relpath(db_old, W), "counted_row": "redo (valuerts-v2.5.1)" if stored else "native"}
    collected = collect_only(tree) if ctl else None
    db, out["recording"] = record(tree, wi)
    if not db:
        raise RuntimeError(f"testmon recorded nothing: {out['recording']}")
    out["database_check"], rec = db_check(db, d)
    base = {k: tuple(v) for k, v in PL.jload(os.path.join(d, "base_outcomes.json")).items()}
    plain = {k: tt for k, (ok_, tt) in base.items()}
    cov_old = PL.jload(os.path.join(d, "covmap.json"))
    u, _ = b1.universe_at(cov_old, base, PL.failing(base), row.get("universe_def") or "map")
    if len(u) != row.get("universe"):
        raise RuntimeError(f"universe {len(u)} differs from the row's {row.get('universe')}")
    mp = redo_map(d, row, stored)
    rt = retree(u, [tree, os.path.join(PL.WORK, "trees", "vo-v2.5.1"), os.path.join(PL.WORK, "trees", "vo-v2.5")])
    import valuerts_only as VO
    cov_ref = None if mp is None else VO._retree_map(PL.jload(mp) if mp != os.path.join(d, "covmap.json") else cov_old, rt)
    out["ref_map"] = None if mp is None else os.path.relpath(mp, W)
    seldir = os.path.join(d, f"testmon-{TAG}")
    newrow = json.loads(json.dumps(row))
    label = tool_label()
    out["scenarios"], raws = {}, {}
    try:
        for sc in ("S", "F"):
            r_sc = row.get(sc) or {}
            old = (r_sc.get("tools") or {}).get("testmon")
            if not isinstance(old, dict):
                continue
            if sc == "S":
                changed = b1.apply_source(tree, p, c)
            else:
                b1.to_parent(tree, p)
                b1.apply_full(tree, p, c)
                changed = [f for _, f in b1._changed(tree, p, c)]
            edited = [f for f in changed if b1.I._is_test_path(f) and f.endswith(".py")] if sc == "F" else []
            ref, ref_ok, sizes = ref_of(tree, cov_ref, u, r_sc)
            asis = select(tree, db_old)
            chk = asis_check(asis, stored_raw(r_sc))
            sel = select(tree, db)
            e, extra = score_new(sel, u, plain, r_sc.get("failing") or [], ref, ref_ok, edited, rt, tree)
            o = {"as_is_check": chk, "ref_reproduced": ref_ok, "ref_sizes": sizes, "new": e, "old": old}
            if extra:
                raw, vr = extra
                o["selections"] = save_sel(seldir, sc, raw) if not ctl else None
                o["visible_rule"] = vr
                raws[sc] = raw["testmon"]
            raws[sc + "_asis"] = asis.get("got")
            out["scenarios"][sc] = o
            newrow[sc]["tools"]["testmon"] = new_entry(e, old, label)
            b1.to_parent(tree, p)
    finally:
        b1.to_parent(tree, p)
    if not ctl:
        out["new_database"] = keep_db(db, d)
    out["label"] = label
    newrow[f"testmon_{TAG.replace('-', '_')}"] = {**label, "database": out.get("new_database"),
                                                    "record_s": out["recording"]["record_s"],
                                                    "case_line": os.path.relpath(out_dir("B1", proj), RES) + "/cases.jsonl"}
    return out, newrow, {"recorded": rec, "collected": collected, "raws": raws, "db": db}


def collect_only(tree):
    """The plain run's test list with skipped tests: pytest --collect-only with the recording's own options (no testmon),
    through plug/collected.py."""
    o = os.path.join(SHM, f"collected-{os.getpid()}.json")
    r = subprocess.run([PL.PY, "-m", "pytest", "--co", "-q", "-p", "no:randomly", "-p", "collected",
                        "--continue-on-collection-errors", *PL._testmon_args(tree), *PL.CFG["pytest_args"],
                        *PL.CFG["targets"]], cwd=tree, env=PL.env(tree, [PL.PLUG], COLLECTED_OUT=o),
                       capture_output=True, text=True, timeout=3600)
    got = PL.jload(o)
    if os.path.exists(o):
        os.remove(o)
    PL.reset(tree)
    shutil.rmtree(os.path.join(tree, ".pytest_cache"), ignore_errors=True)
    if got is None:
        raise RuntimeError("collect-only gave no list: " + (r.stdout + r.stderr)[-400:])
    return got


# ------------------------------------------------------------------------------------------------ SWE (B1b, B3)

def env_copy(py, wi):
    import swe_envlock
    src = os.path.dirname(os.path.dirname(py))
    dst = os.path.join(wdir(wi), "env", os.path.basename(src))
    swe_envlock.hold(py, wait_busy=True, log=log)
    try:
        shutil.rmtree(dst, ignore_errors=True)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run(["cp", "-a", src, dst], check=True)
    finally:
        swe_envlock.release()
    return os.path.join(dst, "bin", "python")


def swe_tree(x, tree, with_fix, want):
    """The stored F (B1b) / base tree (B3) commit `want` in `tree`: fetched from the harness tree that still holds it (as
    testmon_pytest_rerecord.build_f), so the tree is the stored one byte for byte; else built as b1b.fixed_tree /
    b3.base_tree build it (base + test patch (+ reference fix), committed with the base's date) and its hash compared by
    the caller. Then installed (editable, no dependencies) into PL.PY."""
    import b1b
    import swe_probe as P
    src = P.repo_clone(x["instance_id"].rsplit("-", 1)[0])
    P.ensure_commit(src, x["base_commit"])
    clone_tree(src, tree)
    have = [t for t in sorted(glob.glob(os.path.join(PL.WORK, "trees", "*")))
            if os.path.isdir(os.path.join(t, ".git")) and subprocess.run(
                ["git", "-C", t, "cat-file", "-e", f"{want}^{{commit}}"], capture_output=True).returncode == 0] if want else []
    if have:
        b1b.git(tree, "fetch", "-q", have[0], want)
        PL.plain_checkout(tree, want)
        b1b.git(tree, "checkout", "-q", "-f", want)
        b1b.git(tree, "clean", "-q", "-fdx", "-e", ".dc-engine")
        how = f"fetched from {os.path.relpath(have[0], W)}"
    else:
        b1b.git(tree, "fetch", "-q", src, x["base_commit"], check=False)
        PL.plain_checkout(tree, x["base_commit"])
        b1b.git(tree, "checkout", "-q", "-f", x["base_commit"])
        b1b.git(tree, "clean", "-q", "-fdx", "-e", ".dc-engine")
        for what in (("test_patch", "patch") if with_fix else ("test_patch",)):
            if x.get(what):
                b1b.git(tree, "apply", "-", inp=x[what] if x[what].endswith("\n") else x[what] + "\n")
        b1b.git(tree, "add", "-A")
        when = b1b.git(tree, "log", "-1", "--format=%cI", x["base_commit"]).strip()
        os.environ.update(GIT_AUTHOR_DATE=when, GIT_COMMITTER_DATE=when)
        try:
            b1b.git(tree, "commit", "-q", "--allow-empty", "-m",
                    f"{x['instance_id']}: " + ("fixed version with its tests" if with_fix else "base with the reference tests"))
        finally:
            os.environ.pop("GIT_AUTHOR_DATE", None)
            os.environ.pop("GIT_COMMITTER_DATE", None)
        how = "built (no harness tree holds the stored commit)"
    f = b1b.git(tree, "rev-parse", "HEAD").strip()
    SWE_HOW[0] = how
    r = P.run(["uv", "pip", "install", "-q", "--python", PL.PY, "--no-deps", "-e", tree], timeout=1800)
    b1b.keep_generated(tree)
    inst = {}
    if r.returncode:
        if b1b.OLD_BUILD in r.stderr:
            inst = {"install": "skipped", "install_why": b1b.OLD_BUILD_WHY}
        else:
            raise RuntimeError("install: " + r.stderr[-300:])
    if not any(os.path.exists(os.path.join(tree, t_)) for t_ in PL.CFG["targets"]):
        alt = os.path.join(PL.CFG["pkg"], "tests")
        if os.path.isdir(os.path.join(tree, alt)):
            PL.CFG["targets"], PL.CFG["test_dirs"] = [alt], alt
    return f, inst


def b1b_case(wi, py, cid, row, stored, d, db_old, x, ctl=False):
    import b1b
    import b3  # noqa: F401  (its import adds PL.CFG["testmon_extra"] to testmon's runs: SELECT_M needs it)
    b1b.configure(row["repo"], py)
    PL.CFG["testmon_ignore_files"] = TM_IGNORE.get(row["repo"], [])
    set_tmp(wi)
    tree = os.path.join(wdir(wi), f"tmcg-swe-w{wi}")
    cov_old = PL.jload(os.path.join(d, "covmap.json"))
    want = ((cov_old.get("__base__") or {}).get("commit") or "").strip()
    f, inst = swe_tree(x, tree, True, want)
    if f != want:
        raise RuntimeError(f"F {f[:10]} differs from the stored map's {want[:10]}")
    out = {"bench": "B1b", "project": row["repo"], "id": cid, "version": row.get("version"), "f": f, "at": now(),
           "tree": SWE_HOW[0],
           "python": py, "install": inst or "editable", "stored_database": os.path.relpath(db_old, W),
           "counted_row": "redo (valuerts-v2.5.1)" if stored else "native"}
    dep = b1b.deps_fingerprint(py, row["repo"])
    out["env_deps"] = {"copy": dep["hash"], "row": (row.get("env_deps") or {}).get("hash"),
                       "same": dep["hash"] == (row.get("env_deps") or {}).get("hash")}
    collected = collect_only(tree) if ctl else None
    db, out["recording"] = record(tree, wi)
    if not db:
        raise RuntimeError(f"testmon recorded nothing: {out['recording']}")
    out["database_check"], rec = db_check(db, d)
    base = {k: tuple(v) for k, v in PL.jload(os.path.join(d, "base_outcomes.json")).items()}
    plain = {k: tt for k, (ok_, tt) in base.items()}
    u, _ = b1.universe_at(cov_old, base, PL.failing(base), row.get("universe_def") or "map")
    if len(u) != row.get("universe"):
        raise RuntimeError(f"universe {len(u)} differs from the row's {row.get('universe')}")
    import valuerts_only as VO
    rt = retree(u, [tree, os.path.join(PL.WORK, "trees", "vo-v2.5.1"), os.path.join(PL.WORK, "trees", "vo-v2.5")])
    mp = redo_map(d, row, stored)
    cov_ref = None if mp is None else VO._retree_map(PL.jload(mp) if mp != os.path.join(d, "covmap.json") else cov_old, rt)
    out["ref_map"] = None if mp is None else os.path.relpath(mp, W)
    label = tool_label()
    newrow = json.loads(json.dumps(row))
    raws = {}
    try:
        r_sc = row["R"]
        old = r_sc["tools"]["testmon"]
        b1b.reverse(tree, f, b1b.source_part(x["patch"]))
        ref, ref_ok, sizes = ref_of(tree, cov_ref, u, r_sc)
        m = SELECT_M.get(cid)
        asis = select(tree, db_old, m)
        chk = asis_check(asis, stored_raw(r_sc))
        sel = select(tree, db, m)
        e, extra = score_new(sel, u, plain, r_sc.get("failing") or [], ref, ref_ok, (), rt, tree)
        if m:
            e["adjustment"] = old.get("adjustment")
        o = {"as_is_check": chk, "ref_reproduced": ref_ok, "ref_sizes": sizes, "new": e, "old": old,
             "selection_args": m}
        if extra:
            raw, vr = extra
            o["selections"] = None if ctl else save_sel(os.path.join(d, f"testmon-{TAG}"), "R", raw)
            o["visible_rule"] = vr
            raws["R"] = raw["testmon"]
        raws["R_asis"] = asis.get("got")
        out["scenarios"] = {"R": o}
        newrow["R"]["tools"]["testmon"] = new_entry(e, old, label)
    finally:
        b1.to_parent(tree, f)
    if not ctl:
        out["new_database"] = keep_db(db, d)
    out["label"] = label
    newrow[f"testmon_{TAG.replace('-', '_')}"] = {**label, "database": out.get("new_database"),
                                                    "record_s": out["recording"]["record_s"],
                                                    "case_line": f"b1b/testmon-{TAG}/cases.jsonl"}
    return out, newrow, {"recorded": rec, "collected": collected, "raws": raws, "db": db}


def b3_instance(wi, py, inst, cs, meta, lines_done):
    """One B3 instance: recording at its base tree, then each counted case not yet done."""
    import b3
    import swe_eval as E
    import swe_install_edits as IE
    row0 = cs[0][3]
    b3.configure(row0["repo"], row0["version"], py)
    PL.CFG["testmon_ignore_files"] = TM_IGNORE.get(row0["repo"], [])
    set_tmp(wi)
    tree = os.path.join(wdir(wi), f"tmcg-swe-w{wi}")
    m = meta[inst]
    f, ins = swe_tree(m, tree, False, row0.get("base_commit_tree"))
    if f != row0.get("base_commit_tree"):
        raise RuntimeError(f"base tree {f[:10]} differs from the stored {str(row0.get('base_commit_tree'))[:10]}")
    d = cs[0][5]
    head = {"bench": "B3", "project": row0["repo"], "instance": inst, "version": row0.get("version"), "f": f,
            "tree": SWE_HOW[0],
            "python": py, "install": ins or "editable", "stored_database": os.path.relpath(cs[0][6], W),
            "testmon_extra": PL.CFG.get("testmon_extra") or []}
    db, rinfo = record(tree, wi)
    if not db:
        raise RuntimeError(f"testmon recorded nothing: {rinfo}")
    dbc, rec = db_check(db, d)
    base = {k: tuple(v) for k, v in PL.jload(os.path.join(d, "base_outcomes.json")).items()}
    plain = {k: tt for k, (ok_, tt) in base.items()}
    cov = PL.jload(os.path.join(d, "covmap.json"))
    u, _ = b1.universe_at(cov, base, PL.failing(base), "plain")
    import valuerts_only as VO
    rt = retree(u, [tree])
    cov_ref = VO._retree_map(cov, rt)
    newdb = keep_db(db, d)
    label = tool_label()
    tp_files = set(re.findall(r"(?m)^diff --git a/\S+ b/(\S+)", m.get("test_patch") or ""))
    plan = {c["id"]: c for x_, cl in b3.cases() if x_["instance"] == inst for c in cl}
    results = []
    for bench, proj, cid, row, stored, d_, db_old in cs:
        if cid in lines_done:
            continue
        out = {**head, "id": cid, "at": now(), "recording": rinfo, "database_check": dbc, "new_database": newdb,
               "label": label}
        try:
            if len(u) != row.get("universe"):
                raise RuntimeError(f"universe {len(u)} differs from the row's {row.get('universe')}")
            c = plan[cid]
            agent, _ = E.without_files(b3.patch_text(c), tp_files)

            def base_text(p_):
                p_ = os.path.join(tree, p_)
                return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
            agent, _ = IE.strip(agent, inst.rsplit("-", 1)[0], m.get("version") or "", base_text)
            b3.apply_forward(tree, agent)
            try:
                oldA = row["A"]
                old = oldA["tools"]["testmon"]
                ref, ref_ok, sizes = ref_of(tree, cov_ref, u, oldA)
                asis = select(tree, cs[0][6])
                chk = asis_check(asis, stored_raw(oldA))
                sel = select(tree, db)
                e, extra = score_new(sel, u, plain, oldA.get("failing") or [], ref, ref_ok,
                                     oldA.get("edited_test_files") or [], rt, tree)
                A = {k: v for k, v in oldA.items() if k not in ("tools", "visible_rule", "selections")}
                A["tools"] = {"testmon": e}
                sel_ref = None
                if extra:
                    raw, vr = extra
                    A["visible_rule"] = vr
                    dc = os.path.join(d, f"testmon-{TAG}",
                                      re.sub(r"[^A-Za-z0-9_.-]+", "_", f"{c['split']}-{c['submission']}"))
                    sel_ref = b1.save_selections(dc, "A", raw)
                if row.get("collect_failure") == "session":
                    b3.session_visible(A)
                summ = b3.summary(A, row["universe_s"], row["universe"]).get("testmon")
            finally:
                b1.to_parent(tree, f)
            out["scenarios"] = {"A": {"as_is_check": chk, "ref_reproduced": ref_ok, "ref_sizes": sizes,
                                      "new": A["tools"]["testmon"], "old": old, "selections": sel_ref,
                                      "visible_rule": A.get("visible_rule"),
                                      "b3_new": summ, "b3_old": (row.get("b3") or {}).get("testmon")}}
            newrow = json.loads(json.dumps(row))
            newrow["A"]["tools"]["testmon"] = new_entry(A["tools"]["testmon"], old, label)
            newrow.setdefault("b3", {})["testmon"] = {**(summ or {}), ASIS: (row.get("b3") or {}).get("testmon")}
            newrow[f"testmon_{TAG.replace('-', '_')}"] = {**label, "database": newdb, "record_s": rinfo["record_s"],
                                                            "case_line": f"b3/testmon-{TAG}/cases.jsonl"}
            results.append((out, newrow))
        except Exception:  # noqa: BLE001
            out["error"] = traceback.format_exc()[-2000:]
            results.append((out, None))
    return results


# ------------------------------------------------------------------------------------------------ unit / driver

def write_case(bench, proj, out, newrow):
    od = out_dir(bench, proj)
    ign = list(PL.CFG.get("testmon_ignore_files") or [])
    out["testmon_ignore_files"] = ign
    if newrow is not None:
        newrow["testmon_ignore_files"] = ign
    append(os.path.join(od, "cases.jsonl"), out)
    if newrow is not None:
        append(os.path.join(od, "rows.jsonl"), newrow)
    sc = out.get("scenarios") or {}
    log(f"w? {bench} {proj} {out['id'][:40]}", "ERROR " + out["error"].strip().splitlines()[-1][:200] if out.get("error")
        else {"rec": (out.get("database_check") or {}).get("recorded"), "plain": (out.get("database_check") or {}).get("plain"),
              "short%": (out.get("database_check") or {}).get("short_pct"), "rc": (out.get("recording") or {}).get("exit"),
              **{k: [(v.get("old") or {}).get("selected"), (v.get("new") or {}).get("selected"),
                     (v.get("as_is_check") or {}).get("result")] for k, v in sc.items()}})


def save_sel(d, which, raw):
    """b1.save_selections into the new testmon-cwdguard folder, made first (the controls never wrote one)."""
    os.makedirs(d, exist_ok=True)
    return b1.save_selections(d, which, raw)


def run_unit(key, wi):
    resource.setrlimit(resource.RLIMIT_NOFILE, (65536, resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    cases = units(all_cases())[key]
    done, _ = done_ids()
    todo = [c for c in cases if c[2] not in done]
    log(f"w{wi} unit {key}: {len(todo)} of {len(cases)} cases to do")
    if not todo:
        return
    if key.startswith("b1:"):
        bench, proj, cid, row, stored, d, db = todo[0]
        try:
            out, newrow, _ = b1_case(wi, proj, cid, row, stored, d, db)
        except Exception:  # noqa: BLE001
            out, newrow = {"bench": bench, "project": proj, "id": cid, "at": now(), "error": traceback.format_exc()[-2000:]}, None
        finally:
            cleanup(wi)
        write_case(bench, proj, out, newrow)
        return
    import b1b
    import swe_probe as P
    repo, version = key.split(":")[1:]
    py = env_copy(b1b.envs_ok()[(repo, version)], wi)
    try:
        meta = P.load_instances()
        b1bs = [c for c in todo if c[0] == "B1b"]
        for bench, proj, cid, row, stored, d, db in b1bs:
            gate(f"w{wi}")
            try:
                out, newrow, _ = b1b_case(wi, py, cid, row, stored, d, db, meta[cid])
            except Exception:  # noqa: BLE001
                out, newrow = {"bench": bench, "project": proj, "id": cid, "at": now(),
                               "error": traceback.format_exc()[-2000:]}, None
            finally:
                cleanup(wi)
            write_case(bench, proj, out, newrow)
        by = collections.OrderedDict()
        for c in todo:
            if c[0] == "B3":
                by.setdefault(c[3]["instance"], []).append(c)
        for inst, cs in by.items():
            gate(f"w{wi}")
            try:
                res = b3_instance(wi, py, inst, cs, meta, done)
            except Exception:  # noqa: BLE001
                tb = traceback.format_exc()[-2000:]
                res = [({"bench": "B3", "project": c[1], "id": c[2], "instance": inst, "at": now(), "error": tb}, None)
                       for c in cs]
            finally:
                cleanup(wi)
            for out, newrow in res:
                write_case("B3", out["project"], out, newrow)
    finally:
        shutil.rmtree(os.path.dirname(os.path.dirname(py)), ignore_errors=True)
        shutil.rmtree(os.path.join(wdir(wi), f"tmcg-swe-w{wi}"), ignore_errors=True)


def driver(workers, only):
    us = units(all_cases())
    # --only takes a unit prefix: "b1", "swe" or "b1:datasette"
    keys = [k for k in us if not only or k.split(":")[0] in only or ":".join(k.split(":")[:2]) in only]
    # long SWE units first, then B1 pairs (dask first)
    keys.sort(key=lambda k: (0 if k.startswith("swe:") else 1 if ":dask:" in k else 2, -len(us[k])))
    log(f"driver: {len(keys)} units, {sum(len(us[k]) for k in keys)} cases, {workers} workers")
    running = {}
    free = list(range(workers))
    while keys or running:
        for wi, (pr, k) in list(running.items()):
            if pr.poll() is not None:
                log(f"driver: unit {k} on w{wi} exit {pr.returncode}")
                del running[wi]
                free.append(wi)
        if keys and free:
            gate("driver")
            done, _ = done_ids()
            k = keys.pop(0)
            if all(c[2] in done for c in us[k]):
                continue
            wi = free.pop(0)
            mem = "10G" if (":dask:" in k) else "6G"
            cmd = ["systemd-run", "--user", "--scope", "--quiet", f"--unit=pc1224tm-w{wi}-{os.getpid()}-{len(keys)}",
                   "-p", f"MemoryMax={mem}", "-p", "MemorySwapMax=0", "nice", "-n", "19", "ionice", "-c3",
                   sys.executable, os.path.abspath(__file__), "unit", k, str(wi)]
            running[wi] = (subprocess.Popen(cmd, stdout=open(os.path.join(SHM, f"w{wi}.out"), "a"),
                                            stderr=subprocess.STDOUT), k)
            log(f"driver: unit {k} ({len(us[k])} cases) on w{wi}")
            continue
        time.sleep(20)
    status()


def status():
    cases = all_cases()
    done, err = done_ids()
    c = collections.Counter()
    for bench, proj, cid, *_ in cases:
        c[(bench, proj, "done" if cid in done else "error" if cid in err else "todo")] += 1
    for k in sorted(c):
        print(*k, c[k])
    for i, e in sorted(err.items())[:20]:
        print("ERR", i, e.strip().splitlines()[-1][:200])


# ------------------------------------------------------------------------------------------------ controls (item 2)

def control():
    os.makedirs(SHM, exist_ok=True)
    resource.setrlimit(resource.RLIMIT_NOFILE, (65536, resource.getrlimit(resource.RLIMIT_NOFILE)[1]))
    cases = all_cases()
    res = PL.jload(CONTROLS) or {}
    res.update({"generated": now(), "script": "research/v2/tm_cwdguard_1224.py control", "label": tool_label()})

    def save():
        json.dump(res, open(CONTROLS + ".tmp", "w"), indent=1, default=str)
        os.replace(CONTROLS + ".tmp", CONTROLS)

    def every_test(info, out):
        rec = {norm(x) for x in info["recorded"]}
        col = {norm(x) for x in info["collected"]}
        dc = out["database_check"]
        return {"collected_incl_skipped": len(col), "recorded": len(rec), "plain_tests": dc["plain"],
                "plain_recorded": dc["plain_recorded"], "collected_not_recorded": len(col - rec),
                "collected_not_recorded_examples": sorted(col - rec)[:10], "recorded_not_collected": len(rec - col),
                "collected_minus_plain": len(col) - dc["plain"],
                "pytest_summary": out["recording"]["summary"], "exit": out["recording"]["exit"],
                "internalerror": out["recording"]["internalerror"], "restores": out["recording"]["restores"],
                "ignored_files": list(PL.CFG.get("testmon_ignore_files") or []),
                "not_recorded_in_ignored_files": len({x for x in col - rec if x.split("::")[0] in
                                                      set(PL.CFG.get("testmon_ignore_files") or [])}),
                "pass": (col <= rec and dc["plain_not_recorded"] == 0) if not PL.CFG.get("testmon_ignore_files") else
                        not {x for x in col - rec if x.split("::")[0] not in set(PL.CFG["testmon_ignore_files"])}}

    # a) B1 datasette (the Track F recording pair) and one B1b sphinx instance: every test of the plain run recorded
    ds = next(c for c in cases if c[0] == "B1" and c[1] == "datasette" and c[2].startswith("05ca128c"))
    if not (res.get("a_datasette") or {}).get("pass"):
        gate("control")
        log("control a: datasette", ds[2][:12])
        try:
            out, _, info = b1_case(0, ds[1], ds[2], ds[3], ds[4], ds[5], ds[6], ctl=True)
            res["a_datasette"] = {"id": ds[2], "parent": ds[3]["parent"], **every_test(info, out),
                                  "record_s": out["recording"]["record_s"],
                                  "as_is_checks": {k: v["as_is_check"] for k, v in out["scenarios"].items()},
                                  "selected_old_new": {k: [v["old"].get("selected"), v["new"].get("selected")]
                                                       for k, v in out["scenarios"].items()}}
        except Exception:  # noqa: BLE001
            res["a_datasette"] = {"id": ds[2], "error": traceback.format_exc()[-2000:], "pass": False}
        finally:
            cleanup(0)
        save()
        log("control a datasette:", json.dumps({k: v for k, v in res["a_datasette"].items()
                                                if k not in ("collected_not_recorded_examples",)})[:900])
    sph = sorted((c for c in cases if c[0] == "B1b" and c[1] == "sphinx-doc__sphinx"), key=lambda c: c[2])[0]
    if not (res.get("a_sphinx") or {}).get("pass"):
        gate("control")
        import b1b
        import swe_probe as P
        log("control a: sphinx", sph[2])
        py = None
        try:
            py = env_copy(b1b.envs_ok()[(sph[3]["repo"], sph[3]["version"])], 0)
            out, _, info = b1b_case(0, py, sph[2], sph[3], sph[4], sph[5], sph[6], P.load_instances()[sph[2]], ctl=True)
            res["a_sphinx"] = {"id": sph[2], "version": sph[3]["version"], **every_test(info, out),
                               "record_s": out["recording"]["record_s"], "env_deps": out["env_deps"],
                               "recording": out["recording"], "tree": out.get("tree"),
                               "as_is_checks": {k: v["as_is_check"] for k, v in out["scenarios"].items()},
                               "selected_old_new": {k: [v["old"].get("selected"), v["new"].get("selected")]
                                                    for k, v in out["scenarios"].items()}}
        except Exception:  # noqa: BLE001
            res["a_sphinx"] = {"id": sph[2], "error": traceback.format_exc()[-2000:], "pass": False}
        finally:
            cleanup(0)
            if py:
                shutil.rmtree(os.path.dirname(os.path.dirname(py)), ignore_errors=True)
        save()
        log("control a sphinx:", json.dumps({k: v for k, v in res["a_sphinx"].items()
                                             if k not in ("collected_not_recorded_examples",)})[:900])
    # b) B1 pvlib, a pair whose stored recording is complete: the plugin changes neither the test set nor the selection
    if not (res.get("b_pvlib") or {}).get("pass"):
        import papercheck1224_tmcheck as T
        tm = json.load(open(SHORT))
        complete = sorted(x["id"] for x in tm["recordings"] if x["bench"] == "B1" and x["project"] == "pvlib"
                          and x.get("short_pct") == 0 and x.get("recorded_not_in_plain", 1) >= 0)
        pv = next((bench, proj, cid, row, stored) for bench, proj, cid, row, stored in T.counted()
                  if bench == "B1" and proj == "pvlib" and cid == complete[0])
        d, db_old, _, _ = T.recording_of(*pv)
        gate("control")
        log("control b: pvlib", pv[2][:12])
        try:
            out, _, info = b1_case(0, "pvlib", pv[2], pv[3], pv[4], d, db_old, ctl=True)
            old_rec, _ = db_names(db_old)
            a, b = {norm(x) for x in info["recorded"]}, {norm(x) for x in old_rec}
            sel = {}
            for sc in ("S", "F"):
                if sc not in info["raws"]:
                    continue
                new = {norm(x) for x in info["raws"][sc]}
                st = stored_raw(pv[3].get(sc))
                st = None if st is None else {norm(x) for x in st}
                asis = info["raws"].get(sc + "_asis")
                asis = None if asis is None else {norm(x) for x in asis}
                sel[sc] = {"new": len(new), "stored": None if st is None else len(st),
                           "as_is_rerun": None if asis is None else len(asis),
                           "new_equals_stored": st is not None and new == st,
                           "new_equals_as_is_rerun": asis is not None and new == asis,
                           "only_new": None if st is None else sorted(new - st)[:10],
                           "only_stored": None if st is None else sorted(st - new)[:10],
                           "entry_old_new": [{k: out["scenarios"][sc]["old"].get(k) for k in ("selected", "files", "missed")},
                                             {k: out["scenarios"][sc]["new"].get(k) for k in ("selected", "files", "missed")}]}
            res["b_pvlib"] = {"id": pv[2], "parent": pv[3]["parent"], "stored_database": os.path.relpath(db_old, W),
                              "recorded_new": len(a), "recorded_stored": len(b), "test_set_equal": a == b,
                              "only_new": sorted(a - b)[:10], "only_stored": sorted(b - a)[:10],
                              "recording": out["recording"], "selections": sel,
                              "pass": a == b and bool(sel) and all(v["new_equals_stored"] for v in sel.values())}
        except Exception:  # noqa: BLE001
            res["b_pvlib"] = {"id": pv[2], "error": traceback.format_exc()[-2000:], "pass": False}
        finally:
            cleanup(0)
        save()
        log("control b pvlib:", json.dumps(res["b_pvlib"])[:1200])
    res["all_pass"] = all((res.get(k) or {}).get("pass") for k in ("a_datasette", "a_sphinx", "b_pvlib"))
    save()
    log("controls all_pass:", res["all_pass"])
    shutil.rmtree(os.path.join(SHM, "w0"), ignore_errors=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "control":
        control()
    elif a[0] == "control2":
        # (user, 2026-12-24 ~03:55Z) the controls again with TM_IGNORE: one affected pair (sphinx) and pvlib
        CONTROLS = os.path.join(RES, "papercheck1224", "tm_ignore_controls.json")
        control()
    elif a[0] == "run":
        os.makedirs(SHM, exist_ok=True)
        n = int(a[a.index("--workers") + 1]) if "--workers" in a else 4
        driver(min(n, 4), set(a[a.index("--only") + 1].split(",")) if "--only" in a else None)
    elif a[0] == "unit":
        run_unit(a[1], int(a[2]))
    elif a[0] == "status":
        status()
