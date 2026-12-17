"""(user, 2026-12-17, decision 1) Stored data only: for every stored row with a testmon entry, in every benchmark (B1,
held-out B1-H, B1b, B3, the ValueRTS-only redo rows and the other rows files beside them), whether the package list in
the testmon database the selection used equals the environment's package list when that selection ran.

testmon records drop_patch_version(get_system_packages()) in its database's `environment` table, and on a later run
computes the same string; when they differ it treats the run as a new environment and reselects (testmon/common.py,
testmon_core.py). So the comparison is made in testmon's own form (name and major.minor), with testmon's own function
run in the row's interpreter.

The environment at selection time is established in this order:
  1. exact: the row's environment hash (b1.fingerprint for B1 and held-out, taken when the run's process started;
     b1b.deps_fingerprint for B1b and B3, without the project under test, whose editable install changes per instance)
     equals the interpreter's hash now. Then the environment then is the environment now, and testmon's list now is
     compared with the database's list (for B1b and B3 without the project's own entry).
  1b. exact after removal: the row's hash equals the hash of the environment now without the distributions whose
     dist-info was written after the selection time. Then those were absent when the selection ran, and the rest is as
     now: compared as in 1 without them.
  2. by timestamps, where neither hash matches: every distribution whose dist-info was written after the selection time
     (install timestamps) is "changed after"; the rest of the list now was there at selection time. A package the
     database lacks that was installed before the selection, or a database entry that disagrees with a distribution
     unchanged since, is a difference; entries only of changed-after or since-removed packages are "unknown".
Selection time: the scenario's outcomes file in the pair's directory (written right after the selection's run), else
the database's own time; for a redo row, its `valuerts_only.at` (its testmon selection was rerun then).
The database on disk belongs to the last run in its directory, so only the last row per id is checked.
A redo row's testmon numbers count only where the redo reproduced the stored row (rescore_status "re-scored"); else
the stored row's numbers are kept, and the redo's own rerun is listed as not counted.

Counted: the entry is in audit_unscored.entries() (every report's counted entries) with tool testmon.

  python3 research/v2/audit_testmon_env.py [OUT_JSON]   (default results/audit/testmon_env.json)
"""
import collections
import datetime as dt
import glob
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile

V = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V)
import audit_unscored as U  # noqa: E402

RES, W = U.RES, U.W
VENV = os.path.expanduser("~/proviso-work/venv/bin/python")
HELPER = r"""
import sys, os, json, importlib.metadata as m
out = {"python": sys.version.split()[0], "dists": []}
for d in m.distributions():
    n = d.metadata["Name"]
    if not n:
        continue
    p = getattr(d, "_path", None)
    t = None
    if p is not None:
        for q in (os.path.join(str(p), "RECORD"), os.path.join(str(p), "METADATA"), os.path.join(str(p), "PKG-INFO"), str(p)):
            if os.path.exists(q):
                t = os.stat(q).st_mtime
                break
    out["dists"].append([n, d.version, t])
try:
    from testmon.common import get_system_packages, drop_patch_version
    out["testmon"] = drop_patch_version(get_system_packages())
except Exception as e:
    out["testmon"] = None
    out["testmon_error"] = repr(e)[:300]
print(json.dumps(out))
"""


def norm(n):
    return re.sub(r"[-_.]+", "-", n).lower()


def jl(p):
    with open(p) as f:
        return [json.loads(l) for l in f if l.strip()]


_ENV = {}


def env_now(py):
    if py not in _ENV:
        try:
            # -B: no bytecode written into the environment (read only)
            r = subprocess.run([py, "-I", "-B", "-c", HELPER], capture_output=True, text=True, timeout=300)
            _ENV[py] = json.loads(r.stdout) if r.returncode == 0 else {"error": r.stderr[-300:]}
        except (OSError, subprocess.TimeoutExpired, ValueError) as e:
            _ENV[py] = {"error": repr(e)[:300]}
    return _ENV[py]


def fp_hash(e, project=None):
    """b1.fingerprint's hash (project None) or b1b.deps_fingerprint's (the project's own lines left out)."""
    lines = sorted(f"{n}=={v}" for n, v, _ in e["dists"])
    if project:
        lines = [l for l in lines if norm(l.split("==", 1)[0]) != norm(project)]
    return hashlib.sha256(("\n".join([e["python"], *lines]) + "\n").encode()).hexdigest()[:16]


def db_envs(db):
    with tempfile.TemporaryDirectory() as t:
        for suf in ("", "-wal", "-shm"):
            if os.path.exists(db + suf):
                shutil.copy(db + suf, os.path.join(t, "db" + suf))
        try:
            c = sqlite3.connect(os.path.join(t, "db"))
            r = c.execute("select id, environment_name, system_packages, python_version from environment").fetchall()
            c.close()
        except sqlite3.Error as e:
            return None, repr(e)
    return r, None


def split_pk(s):
    return {x for x in (s or "").split(", ") if x}


def pk_name(x):
    return norm(x.rsplit(" ", 1)[0])


def interpreter(bench, project, r):
    if bench in ("B1b", "B1b v2.5.1 redo", "B3"):
        return os.path.join(W, "swe", "envs", f"{r['repo']}__{r['version']}", "bin", "python")
    if bench == "B1-H":
        return os.path.join(W, "heldout", project, "b1-venv", "bin", "python")
    if project in ("sqlglot", "pygments", "datasette"):
        return VENV
    return os.path.join(W, "nrbench-venvs", project, "bin", "python")


def pair_dir(bench, project, r):
    if bench == "B3":
        return os.path.join(W, f"b3-{r['repo']}", "b3", r.get("instance") or r["id"].split("::")[0])
    if bench == "B1-H":   # held-out pairs keep their tool data under <project>/b1, like B1
        return os.path.join(W, project, "b1", r["id"][:12])
    return U.pair_dir("B1b" if bench.startswith("B1b") else ("B1-H" if bench == "B1-H" else "B1"), project, r)


def row_sets():
    """(bench, project, rows file, kind) for every rows file with testmon entries."""
    out = []
    for f in sorted(glob.glob(os.path.join(RES, "b1", "*", "rows.w*.jsonl"))):
        out.append(("B1", f.split(os.sep)[-2], f, "main"))
    for f in sorted(glob.glob(os.path.join(RES, "b1", "*", "*", "rows*.jsonl"))):
        sub, p = f.split(os.sep)[-2], f.split(os.sep)[-3]
        out.append(("B1 v2.5.1 redo" if sub == "valuerts-v2.5.1" else f"B1 {sub}", p, f, "redo"))
    for f in sorted(glob.glob(os.path.join(RES, "heldout", "b1", "*", "rows.w*.jsonl"))):
        out.append(("B1-H", f.split(os.sep)[-2], f, "main"))
    for f in sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))):
        out.append(("B1b", None, f, "main"))
    out.append(("B1b v2.5.1 redo", None, os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl"), "redo"))
    for f in sorted(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl"))):
        out.append(("B3", None, f, "main"))
    return out


def scenarios(r):
    return [k for k, v in r.items() if isinstance(v, dict) and "tools" in v and "testmon" in (v["tools"] or {})]


def sel_time(bench, d, r, scn, kind):
    if kind == "redo":
        at = (r.get("valuerts_only") or {}).get("at")
        if at:
            return dt.datetime.strptime(at, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).timestamp(), "redo at"
    for q in ([os.path.join(d, f"test-{r.get('submission')}", f"{scn}_outcomes.json")] if bench == "B3" else []) + \
             [os.path.join(d, f"{scn}_outcomes.json"), os.path.join(d, "testmondata")]:
        if os.path.exists(q):
            return os.stat(q).st_mtime, os.path.basename(q)
    return None, None


def compare(db_pk, e, t, exact, project, drop=()):
    now_tm = {x for x in split_pk(e.get("testmon")) if pk_name(x) not in drop}
    if project:
        db_pk = {x for x in db_pk if pk_name(x) != norm(project)}
        now_tm = {x for x in now_tm if pk_name(x) != norm(project)}
    if exact:
        a, b = sorted(now_tm - db_pk), sorted(db_pk - now_tm)
        return ("same" if not a and not b else "differs"), {"in_env_not_db": a, "in_db_not_env": b}
    after = {norm(n) for n, _, m in e["dists"] if m is None or m > t}
    present = {norm(n) for n, _, _ in e["dists"]}
    now_known = {x for x in now_tm if pk_name(x) not in after}
    a = sorted(now_known - db_pk)                                   # there at selection time, not in the database
    b = sorted(x for x in db_pk - now_tm if pk_name(x) in present and pk_name(x) not in after)  # db disagrees with an unchanged dist
    unk = sorted({x for x in (now_tm ^ db_pk) if pk_name(x) in after or pk_name(x) not in present})
    v = "differs" if a or b else ("unknown" if unk else "same (by install times)")
    return v, {"in_env_not_db": a, "in_db_not_env": b, "unknown_changed_after_or_removed": unk}


def main():
    out_p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, "audit", "testmon_env.json")
    counted = {(x["bench"], x["project"], x["id"], x["scenario"]) for x in U.entries() if x["tool"] == "testmon"}
    res, cnt = [], collections.Counter()
    for bench, proj0, f, kind in row_sets():
        if not os.path.exists(f):
            continue
        last = {}
        for r in jl(f):
            if scenarios(r):
                last[r["id"]] = r
        for r in last.values():
            project = proj0 or r.get("repo")
            d = pair_dir(bench, project, r)
            db = os.path.join(d, "testmondata")
            py = interpreter(bench, project, r)
            swe = bench.startswith("B1b") or bench == "B3"
            own = r["repo"].split("__", 1)[1] if swe else None
            rid = r["id"] if swe else r["id"][:12]
            base = {"bench": bench, "project": project, "id": rid, "rows": os.path.relpath(f, RES), "db": os.path.relpath(db, W)}
            envs, err = db_envs(db) if os.path.exists(db) else (None, "database not on disk")
            e = env_now(py) if os.path.exists(py) else {"error": f"interpreter not on disk: {py}"}
            for scn in scenarios(r):
                te = r[scn]["tools"]["testmon"] or {}
                key = (bench, project, rid, scn)
                st = str(((r[scn].get("rescore_status") or {}).get("testmon")) or "") if kind == "redo" else ""
                is_counted = key in counted and (kind != "redo" or st == "re-scored")
                rec = {**base, "scenario": scn, "selected": te.get("selected"), "counted": is_counted,
                       "redo_status": st or None}
                if err or "error" in e or e.get("testmon") is None:
                    rec["verdict"] = "not checkable"
                    rec["why"] = err or e.get("error") or f"testmon not importable: {e.get('testmon_error')}"
                else:
                    t, src = sel_time(bench, d, r, scn, kind)
                    row_h = ((r.get("env_deps") if swe else r.get("env")) or {}).get("hash")
                    now_h = fp_hash(e, own)
                    exact = bool(row_h) and row_h == now_h
                    method = "exact (row hash = environment hash now)"
                    after = {norm(n) for n, _, m in e["dists"] if m is None or m > (t or 0)}
                    drop = set()
                    if not exact and row_h and after:
                        e2 = {**e, "dists": [x for x in e["dists"] if norm(x[0]) not in after]}
                        if fp_hash(e2, own) == row_h:
                            exact, drop = True, after
                            method = f"exact (row hash = environment now without {sorted(after)}, installed after the selection)"
                    if not exact:
                        method = f"install times against {src}"
                    db_pk = set().union(*[split_pk(x[2]) for x in envs]) if envs else set()
                    v, diff = compare(db_pk, e, t or 0, exact, own, drop)
                    if own:   # the project's own entry: the database's against the row's record of the installed project
                        ex = [l for l in (r.get("env_deps") or {}).get("excluded") or []]
                        # testmon's form: "name version", then its drop_patch_version (testmon/common.py)
                        want = {re.sub(r"\b([\w_-]+\s\d+\.\d+)\.\w+\b", r"\1", l.replace("==", " ", 1)) for l in ex}
                        have = {x for x in db_pk if pk_name(x) == norm(own)}
                        diff["own_project"] = {"db": sorted(have), "row": sorted(want)}
                        if {pk_name(x) + " " + x.rsplit(" ", 1)[1] for x in have} != \
                                {norm(x.rsplit(" ", 1)[0]) + " " + x.rsplit(" ", 1)[1] for x in want}:
                            v = "differs" if ex else v
                            diff["own_project"]["differs"] = True
                    pyv = sorted({x[3] for x in envs or []})
                    if pyv and e["python"] not in pyv:
                        v, diff["python"] = "differs", [pyv, e["python"]]
                    rec.update({"verdict": v, "method": method, "selection_time": dt.datetime.fromtimestamp(
                                    t or 0, dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                                "db_environments": len(envs or []), "row_hash": row_h, "env_hash_now": now_h, **diff})
                cnt[(bench, rec["verdict"], rec["counted"])] += 1
                res.append(rec)
    summary = [{"bench": b, "verdict": v, "counted": c, "n": n} for (b, v, c), n in sorted(cnt.items(), key=str)]
    differ = [x for x in res if x["verdict"] == "differs"]
    out = {"summary": summary, "differs": differ,
           "counted_differs": [x for x in differ if x["counted"]],
           "unknown_or_not_checkable": [x for x in res if x["verdict"] in ("unknown", "not checkable")],
           "interpreters": {k: {"python": v.get("python"), "error": v.get("error"),
                                "testmon_error": v.get("testmon_error")} for k, v in _ENV.items()},
           "all": res}
    os.makedirs(os.path.dirname(out_p), exist_ok=True)
    json.dump(out, open(out_p, "w"), indent=1)
    for s in summary:
        print(s)
    print("differs:", len(differ), "counted:", len(out["counted_differs"]))
    for x in out["counted_differs"][:40]:
        print(" ", x["bench"], x["project"], x["id"], x["scenario"], x["selected"], x["in_env_not_db"][:4], x["in_db_not_env"][:4])
    print(out_p)


if __name__ == "__main__":
    main()
