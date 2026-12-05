"""(2026-12-05, user, approved) B1b pytest, the 5 rows where testmon selected every test because its database was
recorded with another pytest commit installed than at selection (testmon's package check: "The packages installed in
your Python environment have been changed. All tests have to be re-executed."; results/TESTMON_DEACTIVATED.md c,
results/TESTMON_ENVCHECK.json).

Per pair, in a scratch tree of its own (trees/tm-rerecord):
  F built as B1b built it (the map's base commit), installed (editable, --no-deps) into the pytest environment as B1b
  does per instance; testmon's database re-recorded at F (pipeline.testmon: the whole suite with --testmon) into
  <pair>/testmondata.rerecorded (the stored testmondata is kept); the fix reversed (R) and testmon's selection run from
  the new database; cut to the plain-run universe and re-scored for testmon only, in the B1b result rows and the
  v2.5.1 redo rows. Test ids naming the scratch tree are renamed to the pair's tree (TREE_PATH_IDS.md).
The environment's previous editable install is restored at the end.

  python testmon_pytest_rerecord.py run     # -> results/b1b/testmon_pytest_rerecord.json
  python testmon_pytest_rerecord.py apply   # rows rewritten (testmon only); each old row -> superseded.jsonl beside it
  ... run --redo / apply --redo                # the same for the v2.5.1 redo rows only, once the redo has written them
                                               # (-> results/b1b/testmon_pytest_rerecord_redo.json; main rows untouched)
"""
import copy
import glob
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dunder_gap as DG  # noqa: E402

sys.path.insert(0, DG.WT)
import b1  # noqa: E402
import b1b  # noqa: E402
import pipeline as PL  # noqa: E402

W, RES = DG.W, DG.RES
REPO = "pytest-dev__pytest"
IDS = ["pytest-dev__pytest-8428", "pytest-dev__pytest-11143", "pytest-dev__pytest-11148", "pytest-dev__pytest-11160",
       "pytest-dev__pytest-11217"]
OUT = os.path.join(RES, "b1b", "testmon_pytest_rerecord.json")
REDO = os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")
TREE = os.path.join(W, "trees", "tm-rerecord")
WHY = ("testmon re-scored (user, 2026-12-05): its stored database was recorded with another pytest commit installed "
       "than at selection, so its package check re-executed every test; database re-recorded at F with F installed, "
       "selection rerun, cut to the plain-run universe (results/b1b/testmon_pytest_rerecord.json; "
       "results/TESTMON_DEACTIVATED.md c)")


def rows_of(paths):
    out = {}
    for f in paths:
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                if r.get("repo") == REPO and r.get("status") == "ok":
                    out[r["id"]] = (f, r)
    return out


def editable_source(py):
    r = subprocess.run([py, "-c", "import importlib.metadata as m; d = m.distribution('pytest'); "
                        "print(d.version); print(d.read_text('direct_url.json') or '')"], capture_output=True, text=True)
    lines = r.stdout.splitlines()
    url = json.loads(lines[1]).get("url", "") if len(lines) > 1 and lines[1].strip() else ""
    return (lines[0] if lines else None), (url[len("file://"):] if url.startswith("file://") else None)


def install(py, tree):
    r = subprocess.run(["uv", "pip", "install", "-q", "--python", py, "--no-deps", "-e", tree], capture_output=True,
                       text=True, timeout=1800)
    if r.returncode:
        raise RuntimeError("install: " + r.stderr[-300:])


def build_f(x, cov):
    """F in the scratch tree TREE: as dunder_gap.b1b_tree, in a tree of its own."""
    src = b1b.P.repo_clone(REPO)
    if not os.path.isdir(os.path.join(TREE, ".git")):
        os.makedirs(os.path.dirname(TREE), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, TREE], check=True)
    g = b1b.git
    want = ((cov.get("__base__") or {}).get("commit") or "").strip()
    have = [t for t in [os.path.join(PL.WORK, "trees", "vo-v2.5.1")] + sorted(glob.glob(os.path.join(PL.WORK, "trees", "*")))
            if t != TREE and os.path.isdir(os.path.join(t, ".git")) and subprocess.run(
                ["git", "-C", t, "cat-file", "-e", f"{want}^{{commit}}"], capture_output=True).returncode == 0]
    if not have:
        raise RuntimeError(f"the map's F {want[:10]} is in no B1b tree")
    g(TREE, "fetch", "-q", have[0], want)
    PL.plain_checkout(TREE, want)
    g(TREE, "checkout", "-q", "-f", want)
    g(TREE, "clean", "-q", "-fdx", "-e", ".dc-engine")
    return want, b1b.source_part(x["patch"])


def tree_path_of(universe):
    for n in universe:
        m = re.search(r"(/home/[^\[\]]*?/trees/[^/\]]+)/", n)
        if m:
            return m.group(1)
    return None


def run(redo_only=False):
    mains = rows_of(sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))))
    redos = rows_of([REDO])
    inst = {json.loads(l)["instance_id"]: json.loads(l) for l in open(os.path.join(W, "swe", "instances.jsonl"))}
    res = {"tool": b1.proviso_version(), "why": WHY, "ids": IDS, "envs": {}, "pairs": {}, "redo_only": redo_only}
    try:
        for i in IDS:
            rec = {}
            res["pairs"][i] = rec
            try:
                if redo_only and i not in redos:
                    raise RuntimeError("no v2.5.1 redo row yet")
                _, mr = mains[i]
                x = inst[i]
                py = os.path.join(W, "swe", "envs", f"{REPO}__{mr['version']}", "bin", "python")
                b1b.configure(REPO, py)
                PL.PY = py
                if mr["version"] not in res["envs"]:
                    v, src = editable_source(py)
                    res["envs"][mr["version"]] = {"python": py, "before": {"version": v, "source": src}}
                pdir = os.path.join(W, f"b1b-{REPO}", "b1b", i)
                cov_main = PL.jload(os.path.join(pdir, "covmap.json"))
                f, fix = build_f(x, cov_main)
                install(py, TREE)
                b1b.keep_generated(TREE)
                rec["installed"] = editable_source(py)[0]
                db = os.path.join(pdir, "testmondata.rerecorded")
                if os.path.exists(db):
                    os.remove(db)
                t = time.time()
                got_db = PL.testmon(TREE, db)
                rec["record_s"] = round(time.time() - t, 1)
                if not got_db:
                    raise RuntimeError("testmon recorded nothing (WORK/testmon.log)")
                c = __import__("sqlite3").connect(f"file:{db}?mode=ro", uri=True)
                sp = c.execute("select system_packages from environment").fetchone()[0]
                c.close()
                m = re.search(r"(?:^|, )pytest ([^,]+)", sp)
                rec["db_pytest_version"] = m.group(1) if m else None
                b1b.reverse(TREE, f, fix)
                base = PL.jload(os.path.join(pdir, "base_outcomes.json"))
                plain = {k: tt for k, (ok_, tt) in base.items()}
                noext = set(PL._noext_test_files(TREE))
                t = time.time()
                got = set(PL.testmon_select(TREE, db))
                secs = round(time.time() - t, 1)
                st, ce = PL.TESTMON_LAST.get("status"), PL.TESTMON_LAST.get("collect_errors")
                rec["selection"] = {"raw": len(got), "status": st, "selection_s": secs, "collect_errors": ce}
                for kind, (rf, row) in (("main", mains[i]), ("redo", redos.get(i, (None, None)))):
                    if row is None or (redo_only and kind == "main"):
                        continue
                    cov = cov_main if kind == "main" else PL.jload(os.path.join(pdir, "valuerts-v2.5.1", "covmap.json"))
                    universe, _ = b1.universe_at(cov, base, PL.failing(base), row.get("universe_def") or "map")
                    universe = set(universe)
                    always = {n for n in universe if n.split("::", 1)[0] in noext}
                    orig = tree_path_of(universe)
                    ren = {n.replace(TREE, orig) for n in got} if orig else set(got)
                    ref, _ch = b1.affected(TREE, cov, universe)
                    stored_ref = row["R"].get("ref") or {}
                    ref_ok = {k: (None if v is None else len(v)) for k, v in ref.items()} == stored_ref
                    s = (ren & universe) | always
                    extra = {"selection_s": secs, "collect_errors": ce, "status": st}
                    new = b1.score({"testmon": s}, {"testmon": extra}, universe, plain, row["R"]["failing"],
                                   ref if ref_ok else {})["testmon"]
                    old = row["R"]["tools"].get("testmon") or {}
                    if kind == "main":
                        rec["selection_renamed"] = sorted(ren)
                    rec[kind] = {"rows_file": os.path.relpath(rf, RES), "universe": len(universe),
                                 "universe_row": row.get("universe"), "ref_reproduced": ref_ok,
                                 "stored": {k: old.get(k) for k in ("selected", "files", "time_share", "test_s", "missed",
                                                                    "missed_visible")},
                                 "rerecorded": new}
                b1.to_parent(TREE, f)
            except Exception:  # noqa: BLE001
                import traceback
                rec["error"] = traceback.format_exc()[-1500:]
            print(i, json.dumps({k: rec.get(k) for k in ("installed", "db_pytest_version", "record_s", "error")})[:600],
                  (rec.get("selection") or {}).get("raw"), ((rec.get("main") or {}).get("rerecorded") or {}).get("selected"),
                  flush=True)
            json.dump(res, open(OUT, "w"), indent=1, default=str)
    finally:
        for ver, e in res["envs"].items():   # each environment's previous install back
            src = e["before"].get("source")
            if src and os.path.isdir(src):
                try:
                    install(e["python"], src)
                    e["after_restore"] = editable_source(e["python"])
                except Exception as ex:  # noqa: BLE001
                    e["restore_error"] = repr(ex)[:300]
            else:
                e["restore_error"] = f"previous source not found: {src}"
        json.dump(res, open(OUT, "w"), indent=1, default=str)


def apply():
    res = json.load(open(OUT))
    if "--redo" not in sys.argv:
        assert not res.get("redo_only"), OUT
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    changes, old_rows = {}, {}
    for i, rec in res["pairs"].items():
        st = (rec.get("selection") or {}).get("status") or {}
        if rec.get("error") or st.get("select") is not True or "packages" in (st.get("message") or ""):
            print("not applied", i, (rec.get("error") or "")[-200:], st)
            continue
        for kind in ("main", "redo"):
            k = rec.get(kind)
            if not k:
                continue
            rf = os.path.join(RES, k["rows_file"])
            rows = {json.loads(l)["id"]: json.loads(l) for l in open(rf) if l.strip()}
            row = rows[i]
            new = copy.deepcopy(row)
            t = dict(k["rerecorded"])
            t["adjustment"] = ("database re-recorded at F with F installed (the stored one was recorded with another "
                               "pytest commit installed, so testmon re-executed everything); cut to the plain-run universe")
            t["as_is"] = {kk: k["stored"].get(kk) for kk in ("selected", "time_share", "missed", "missed_visible")}
            new["R"]["tools"]["testmon"] = t
            new["testmon_rescored"] = {"at": at, "why": WHY, "old_row": "superseded.jsonl (beside this rows file)",
                                       "database": f"b1b-{REPO}/b1b/{i}/testmondata.rerecorded"}
            changes.setdefault(rf, {})[i] = new
            old_rows.setdefault(rf, []).append(row)
    for rf, new in changes.items():
        lines = []
        for line in open(rf):
            if not line.strip():
                continue
            r = json.loads(line)
            lines.append(json.dumps(new[r["id"]]) + "\n" if r["id"] in new else (line if line.endswith("\n") else line + "\n"))
        tmp = rf + ".tmp"
        open(tmp, "w").writelines(lines)
        os.replace(tmp, rf)
        with open(os.path.join(os.path.dirname(rf), "superseded.jsonl"), "a") as fh:
            for r in old_rows[rf]:
                fh.write(json.dumps({"superseded": f"superseded {at}: {WHY}", **r}) + "\n")
        print(rf, "rows re-scored", len(new))


if __name__ == "__main__":
    if "--redo" in sys.argv:   # (2026-12-05) redo rows only, in a result file of their own
        OUT = os.path.join(RES, "b1b", "testmon_pytest_rerecord_redo.json")
    if sys.argv[1] == "run":
        run(redo_only="--redo" in sys.argv)
    else:
        apply()
