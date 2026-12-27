"""(2026-12-05, user) B1b pylint, the 19 rows whose setup.cfg addopts has -m "not acceptance" (pylint 2.8 and 2.9):
testmon 2.2.0 deactivates its selection whenever -m is used, so these rows show testmon keeping every collected test.
testmon's selection is rerun from each pair's stored testmon database, with -m "" after the project's options for
testmon's run (as on held-out packaging), its selection cut to the plain-run universe (plus the no-extension test files,
as b1.selections), and re-scored for testmon only, in the B1b rows and in the B1b ValueRTS-only redo rows. The recording
is not redone (the stored database, recorded with the project's -m). Every other tool's numbers are unchanged.

Each pair's F is installed (editable, --no-deps) into the repository's environment before its selection, as B1b's own
run did per instance, so testmon finds the environment its database recorded; each environment's previous install is
restored at the end.

Test ids that contain the tree's path (pylint's test_regr.py / test_self.py parameters) name the worker tree the pair ran
in (trees/w0 ...); testmon's ids from the scratch tree are renamed to that path before the cut, as b1.selections does
for the redo (its `rename`).

  python testmon_pylint_m.py run     # selections and both scorings -> results/b1b/testmon_pylint_m.json
  python testmon_pylint_m.py apply   # rows rewritten (testmon only); each old row -> superseded.jsonl beside its file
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
REPO = "pylint-dev__pylint"
OUT = os.path.join(RES, "b1b", "testmon_pylint_m.json")
REDO = os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")
WHY = ('testmon re-scored (user, 2026-12-05): setup.cfg addopts -m "not acceptance" deactivated testmon\'s selection; '
       'its selection rerun from the stored database with -m "" for testmon\'s run, cut to the plain-run universe '
       '(results/b1b/testmon_pylint_m.json; results/TESTMON_DEACTIVATED.md)')


def ids():
    cfg = json.load(open(os.path.join(RES, "TESTMON_ROWS_CONFIG.json")))
    return sorted(x["id"] for x in cfg["rows"][f"b1b:{REPO}"] if "-m" in x["flags"])


def main_rows():
    out = {}
    for f in sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))):
        for l in open(f):
            r = json.loads(l)
            if r.get("repo") == REPO and r.get("status") == "ok":
                out[r["id"]] = (f, r)
    return out


def redo_rows():
    out = {}
    for l in open(REDO):
        r = json.loads(l)
        if r.get("repo") == REPO and r.get("status") == "ok":
            out[r["id"]] = (REDO, r)
    return out


def editable_source(py):
    r = subprocess.run([py, "-c", "import importlib.metadata as m, json; d = m.distribution('pylint'); "
                        "print(d.version); print(d.read_text('direct_url.json') or '')"], capture_output=True, text=True)
    lines = r.stdout.splitlines()
    url = json.loads(lines[1]).get("url", "") if len(lines) > 1 and lines[1].strip() else ""
    return (lines[0] if lines else None), (url[len("file://"):] if url.startswith("file://") else None)


def install(py, tree):
    r = subprocess.run(["uv", "pip", "install", "-q", "--python", py, "--no-deps", "-e", tree], capture_output=True,
                       text=True, timeout=1800)
    if r.returncode:
        raise RuntimeError("install: " + r.stderr[-300:])


def select(tree, db, extra_args):
    keep = list(PL.CFG["pytest_args"])
    PL.CFG["pytest_args"] = keep + extra_args
    try:
        t = time.time()
        got = PL.testmon_select(tree, db)
        return set(got), round(time.time() - t, 1), PL.TESTMON_LAST.get("status"), PL.TESTMON_LAST.get("collect_errors")
    finally:
        PL.CFG["pytest_args"] = keep


def tree_path_of(universe):
    for n in universe:
        m = re.search(r"(/home/[^\[\]]*?/trees/[^/\]]+)/", n)
        if m:
            return m.group(1)
    return None


def run():
    want = ids()
    mains, redos = main_rows(), redo_rows()
    inst = {json.loads(l)["instance_id"]: json.loads(l) for l in open(os.path.join(W, "swe", "instances.jsonl"))}
    res = {"tool": b1.proviso_version(), "why": WHY, "ids": want, "envs": {}, "pairs": {}}
    try:
        for i in want:
            rec = {}
            res["pairs"][i] = rec
            try:
                _, mr = mains[i]
                x = inst[i]
                py = os.path.join(W, "swe", "envs", f"{REPO}__{mr['version']}", "bin", "python")
                b1b.configure(REPO, py)
                PL.PY = py
                if mr["version"] not in res["envs"]:
                    v, src = editable_source(py)
                    res["envs"][mr["version"]] = {"python": py, "before": {"version": v, "source": src}}
                pdir = os.path.join(W, f"b1b-{REPO}", "b1b", i)
                db = os.path.join(pdir, "testmondata")
                cov_main = PL.jload(os.path.join(pdir, "covmap.json"))
                tree, f, fix = DG.b1b_tree(b1b, b1, PL, x, cov_main)
                if tree is None:
                    raise RuntimeError(f)
                install(py, tree)
                rec["installed"] = editable_source(py)[0]
                b1b.reverse(tree, f, fix)
                base = PL.jload(os.path.join(pdir, "base_outcomes.json"))
                plain = {k: tt for k, (ok_, tt) in base.items()}
                noext = set(PL._noext_test_files(tree))
                asis, s_asis, st_asis, ce_asis = select(tree, db, [])
                adj, s_adj, st_adj, ce_adj = select(tree, db, ["-m", ""])
                rec["as_is"] = {"raw": len(asis), "status": st_asis, "selection_s": s_asis}
                rec["adjusted"] = {"raw": len(adj), "status": st_adj, "selection_s": s_adj, "collect_errors": ce_adj}
                for kind, (rf, row) in (("main", mains[i]), ("redo", redos.get(i, (None, None)))):
                    if row is None:
                        continue
                    cov = cov_main if kind == "main" else PL.jload(os.path.join(pdir, "valuerts-v2.5.1", "covmap.json"))
                    universe, _ = b1.universe_at(cov, base, PL.failing(base), row.get("universe_def") or "map")
                    universe = set(universe)
                    always = {n for n in universe if n.split("::", 1)[0] in noext}
                    orig = tree_path_of(universe)
                    ren = (lambda ids: {n.replace(tree, orig) for n in ids}) if orig else (lambda ids: set(ids))
                    ref, _ch = b1.affected(tree, cov, universe)
                    stored_ref = (row["R"].get("ref") or {})
                    ref_ok = {k: (None if v is None else len(v)) for k, v in ref.items()} == stored_ref
                    truth = row["R"]["failing"]
                    sc = {}
                    for name, got, secs, st, ce in (("as_is", asis, s_asis, st_asis, ce_asis),
                                                    ("adjusted", adj, s_adj, st_adj, ce_adj)):
                        s = (ren(got) & universe) | always
                        extra = {"selection_s": secs, "collect_errors": ce, "status": st}
                        sc[name] = b1.score({"testmon": s}, {"testmon": extra}, universe, plain, truth,
                                            ref if ref_ok else {})["testmon"]
                    old = row["R"]["tools"].get("testmon") or {}
                    if kind == "main":
                        rec["selection_renamed"] = {"scratch_tree": tree, "pair_tree": orig,
                                                    "adjusted": sorted(ren(adj))}
                    rec[kind] = {"rows_file": os.path.relpath(rf, RES), "universe": len(universe),
                                 "universe_row": row.get("universe"), "ref_reproduced": ref_ok,
                                 "stored": {k: old.get(k) for k in ("selected", "files", "time_share", "test_s", "missed")},
                                 "reproduced": sc["as_is"]["selected"] == old.get("selected")
                                 and sc["as_is"]["missed"] == old.get("missed"),
                                 "as_is": sc["as_is"], "adjusted": sc["adjusted"]}
                b1.to_parent(tree, f)
            except Exception as e:  # noqa: BLE001
                import traceback
                rec["error"] = traceback.format_exc()[-1500:]
            print(i, {k: (v if k in ("error",) else (v.get("raw") if isinstance(v, dict) and "raw" in v else
                                                      (v.get("adjusted", {}).get("selected") if isinstance(v, dict) else v)))
                      for k, v in rec.items() if k != "selection_renamed"}, flush=True)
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
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    changes = {}   # rows file -> {id: new row}
    old_rows = {}
    for i, rec in res["pairs"].items():
        st = (rec.get("adjusted") or {}).get("status") or {}
        if rec.get("error") or st.get("select") is not True or "packages" in (st.get("message") or ""):
            print("not applied", i, rec.get("error", "")[-200:], st)
            continue
        for kind in ("main", "redo"):
            k = rec.get(kind)
            if not k:
                continue
            rf = os.path.join(RES, k["rows_file"])
            rows = {json.loads(l)["id"]: json.loads(l) for l in open(rf) if l.strip()}
            row = rows[i]
            new = copy.deepcopy(row)
            t = dict(k["adjusted"])
            t["adjustment"] = ('-m "" after the project\'s -m "not acceptance" for testmon\'s selection run (selection '
                               'deactivated by -m otherwise); stored database; cut to the plain-run universe')
            t["as_is"] = {kk: k["stored"].get(kk) for kk in ("selected", "time_share", "missed")}
            t["as_is"]["status"] = (rec.get("as_is") or {}).get("status")
            new["R"]["tools"]["testmon"] = t
            new["testmon_rescored"] = {"at": at, "why": WHY, "old_row": "superseded.jsonl (beside this rows file)",
                                       "as_is_reproduced": k["reproduced"]}
            changes.setdefault(rf, {})[i] = new
            old_rows.setdefault(rf, []).append(row)
    for rf, new in changes.items():
        lines = []
        for l in open(rf):
            if not l.strip():
                continue
            r = json.loads(l)
            lines.append(json.dumps(new[r["id"]]) + "\n" if r["id"] in new else (l if l.endswith("\n") else l + "\n"))
        tmp = rf + ".tmp"
        open(tmp, "w").writelines(lines)
        os.replace(tmp, rf)
        sup = os.path.join(os.path.dirname(rf), "superseded.jsonl")
        with open(sup, "a") as fh:
            for r in old_rows[rf]:
                fh.write(json.dumps({"superseded": f"superseded {at}: {WHY}", **r}) + "\n")
        print(rf, "rows re-scored", len(new))


if __name__ == "__main__":
    {"run": run, "apply": apply}[sys.argv[1]]()
