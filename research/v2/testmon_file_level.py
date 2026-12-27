"""testmon_file_level.py (user, 2026-12-03): read-only for the rows. For every test file that fails to import or
collect in a pair's changed state (the file-level failures of FILE_LEVEL_SCORING.md), does pytest-testmon's run in
that state report the error, or does testmon skip the file before importing it (its pytest_ignore_collect returns True
for files it judges stable)? And would each other tool's own run of its selection show the error?

Per pair / instance, in a tree of its own ("tmfl") at the changed state (B1: scenario S; B1b: scenario R), with the
pair's stored testmondata copied in:
  1. testmon's selection run exactly as the scoring ran it (pipeline.testmon_select's command: pytest --co --testmon
     -p collected), full output kept;
  2. control: pytest --co on each failing file alone, without testmon (does the file fail to collect at all);
  3. (cases given with --real) testmon's own test run, pytest --testmon (not --co), full output kept; and ValueRTS's
     selected tests of the file run by node id (does running them hit the import error).
The testmondata copy is removed afterwards; the stored one is never written.

  testmon_file_level.py run b1 PROJECT [--ids a,b] [--real]   -> <PROVISO_WORK>/tmfl/<project>/<id12>.json (+ .txt)
  testmon_file_level.py run b1b [--ids a,b] [--real]          -> <PROVISO_WORK>/tmfl/b1b/<id>.json (+ .txt)
  testmon_file_level.py write                                 -> results/b1/TESTMON_FILE_LEVEL.md"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402

RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
TREE = "tmfl"
OUTW = os.path.join(PL.BASE_WORK, "tmfl")


def _fl_entries():
    return json.load(open(os.path.join(PL.BASE_WORK, "flcheck", "fl.json")))


def _run(tree, args, extra_env=None, timeout=3600):
    t = time.time()
    try:
        r = subprocess.run([PL.PY, "-m", "pytest", *args], cwd=tree, env=PL.env(tree, [PL.PLUG], **(extra_env or {})),
                           capture_output=True, text=True, timeout=timeout,
                           preexec_fn=PL._limit_memory if PL.mem_limit_gb() > 0 else None)
        return {"rc": r.returncode, "stdout": r.stdout, "stderr": r.stderr, "secs": round(time.time() - t, 1)}
    except subprocess.TimeoutExpired as e:
        return {"rc": None, "stdout": (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""),
                "stderr": "timed out", "secs": round(time.time() - t, 1)}


def _reported(out, f):
    """Does pytest's output name this file as failing to collect/import?"""
    txt = out["stdout"] + "\n" + out["stderr"]
    return bool(re.search(r"(?m)^(ERROR collecting |ERROR )" + re.escape(f) + r"\b", txt) or
                re.search(r"(?m)^_+ ERROR collecting " + re.escape(f) + r" _+$", txt))


def _stored_packages(db):
    """The system packages testmon stored with the database's environment (B1b: the instance installed)."""
    import sqlite3
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        r = c.execute("select system_packages from environment where environment_name='default'").fetchone()
        return r[0] if r else None
    finally:
        c.close()


def examine(tree, d, files, real, vr_ids, out_json, stored_env=False):
    db = os.path.join(d, "testmondata")
    res = {"tree": tree, "files": {}, "db": db}
    if not os.path.exists(db):
        res["error"] = "no stored testmondata"
        PL.jdump(res, out_json)
        return res
    txt = []
    tm_env, tm_plug = {}, []
    if stored_env:   # B1b: testmon's environment check as when the row was scored (plug/tm_sysp.py)
        tm_env, tm_plug = {"TM_SYSTEM_PACKAGES": _stored_packages(db)}, ["-p", "tm_sysp"]
        res["stored_system_packages"] = True
    # 1. the scoring's selection run (pipeline.testmon_select's command), output kept
    shutil.copy(db, os.path.join(tree, ".testmondata"))
    col = os.path.join(OUTW, f"collected_{os.getpid()}.json")
    sel = _run(tree, ["--co", "--testmon", "-q", "-p", "no:randomly", "-p", "collected", *tm_plug,
                      "--continue-on-collection-errors",
                      *PL._testmon_args(tree), *PL.CFG["pytest_args"], *PL.CFG["targets"]], {"COLLECTED_OUT": col, **tm_env})
    coll = PL.jload(col, []) or []
    res["collected_n"] = len(coll)
    base = PL.jload(os.path.join(d, "base_outcomes.json"), {}) or {}
    # the same cut as the scoring (universe: the plain run's tests passing at the parent), to check against the row
    res["collected_in_universe"] = sum(1 for n in coll if (base.get(n) or [False])[0])
    m = re.search(r"(\d+)/(\d+) tests collected \((\d+) deselected\)", sel["stdout"])
    res["deselected_n"] = int(m.group(3)) if m else 0
    collected = PL.jload(col, []) or []
    if os.path.exists(col):
        os.remove(col)
    os.remove(os.path.join(tree, ".testmondata"))
    shutil.rmtree(os.path.join(tree, ".pytest_cache"), ignore_errors=True)
    res["selection_run"] = {k: sel[k] for k in ("rc", "secs")}
    res["testmon_line"] = next((l for l in sel["stdout"].splitlines() if l.startswith("testmon:")), "")
    txt += ["===== 1. testmon selection run (pytest --co --testmon, as scored)", sel["stdout"], sel["stderr"]]
    for f in files:
        ctl = _run(tree, ["--co", "-q", "-p", "no:randomly", "-p", "no:cacheprovider", *PL.CFG["pytest_args"], f], timeout=900)
        txt += [f"===== 2. control: pytest --co {f} (no testmon)", ctl["stdout"], ctl["stderr"]]
        res["files"][f] = {"testmon_reports_error": _reported(sel, f),
                           "testmon_collected_from_file": sum(1 for n in collected if n.split("::", 1)[0] == f),
                           "control_fails_to_collect": ctl["rc"] not in (0, 5) or _reported(ctl, f)}
    if real:
        shutil.copy(db, os.path.join(tree, ".testmondata"))
        run = _run(tree, ["--testmon", "-p", "no:randomly", "--tb=short", "-q", "--continue-on-collection-errors",
                          *PL._testmon_args(tree), *PL.CFG["pytest_args"], *PL.CFG["targets"]], timeout=3600)
        os.remove(os.path.join(tree, ".testmondata"))
        shutil.rmtree(os.path.join(tree, ".pytest_cache"), ignore_errors=True)
        txt += ["===== 3. testmon's own run (pytest --testmon)", run["stdout"], run["stderr"]]
        res["real_run"] = {"rc": run["rc"], "secs": run["secs"],
                           "summary": (run["stdout"].strip().splitlines() or [""])[-1][:300]}
        for f in files:
            res["files"][f]["real_run_reports_error"] = _reported(run, f)
            ids = [n for n in vr_ids if n.split("::", 1)[0] == f][:5]
            if ids:
                v = _run(tree, ["-q", "-p", "no:randomly", "-p", "no:cacheprovider", "--tb=short", *PL.CFG["pytest_args"], *ids],
                         timeout=900)
                txt += [f"===== 4. ValueRTS's selected tests of {f} run by node id: {ids}", v["stdout"], v["stderr"]]
                res["files"][f]["valuerts_ids_run"] = {"ids": ids, "rc": v["rc"], "reports_error": _reported(v, f) or
                                                       bool(re.search(r"(?m)^(E\s+)?(ImportError|ModuleNotFoundError|AttributeError|NameError|SyntaxError)", v["stdout"])),
                                                       "summary": (v["stdout"].strip().splitlines() or [""])[-1][:300]}
    open(out_json[:-5] + ".txt", "w").write("\n".join(txt))
    PL.jdump(res, out_json)
    return res


def _vr_ids(d, sc, rid):
    s = PL.jload(os.path.join(d, f"{sc}_selections.json"), {}) or {}
    if s.get("proviso"):
        return s["proviso"]
    for p in glob.glob(os.path.join(PL.BASE_WORK, "*", "misscause", f"{rid[:12]}.json")) + \
            glob.glob(os.path.join(PL.BASE_WORK, "*", "misscause", f"{rid}.json")):
        m = PL.jload(p, {}) or {}
        if (m.get("valuerts") or {}).get("selected"):
            return m["valuerts"]["selected"]
    return []


def run_b1(name, ids=None, real=False):
    b1.use(name)
    os.makedirs(os.path.join(OUTW, name), exist_ok=True)
    E = [e for e in _fl_entries() if e["group"] == "B1" and e["project"] == name]
    pairs = collections.OrderedDict()
    for e in E:
        pairs.setdefault(e["id"], []).append(e["entry"])
    for c, files in pairs.items():
        if ids and c[:12] not in ids:
            continue
        out = os.path.join(OUTW, name, f"{c[:12]}.json")
        if os.path.exists(out) and not real:
            continue
        r = next(x for x in b1.rows(name, any_version=True).values() if x["id"] == c)
        p, d = r["parent"], os.path.join(PL.WORK, "b1", c[:12])
        tree = PL.make_tree(TREE, p)
        b1.use_targets(tree)
        b1.to_parent(tree, p)
        b1.apply_source(tree, p, c)
        res = examine(tree, d, sorted(set(files)), real, _vr_ids(d, "S", c), out)
        res["row_testmon_selected"] = ((r.get("S") or {}).get("tools") or {}).get("testmon", {}).get("selected")
        PL.jdump(res, out)
        b1.to_parent(tree, p)
        print(time.strftime("%H:%M:%S"), name, c[:10], {f: v.get("testmon_reports_error") for f, v in res["files"].items()}, flush=True)


def run_b1b(ids=None, real=False):
    import rescore_v232 as RS
    import swe_probe as P
    B = RS._b1b()
    meta, envs = P.load_instances(), B.envs_ok()
    os.makedirs(os.path.join(OUTW, "b1b"), exist_ok=True)
    E = [e for e in _fl_entries() if e["group"] == "B1b"]
    inst = collections.OrderedDict()
    for e in E:
        inst.setdefault(e["id"], []).append(e["entry"])
    rows = B.rows()
    for i, files in inst.items():
        if ids and i not in ids:
            continue
        out = os.path.join(OUTW, "b1b", f"{i}.json")
        if os.path.exists(out) and not real:
            continue
        r, x = rows[i], meta[i]
        repo = r["repo"]
        B.configure(repo, envs[(repo, r["version"])])
        d = os.path.join(PL.WORK, "b1b", i)
        cov = PL.jload(os.path.join(d, "covmap.json"))
        tree = os.path.join(PL.WORK, "trees", "mc")   # miss_causes.py's B1b tree (its runner is held meanwhile)
        want = ((cov or {}).get("__base__") or {}).get("commit", "")
        fc = RS._fetch_commit(tree, P.repo_clone(repo), want) or RS._fixed_commit(tree, P.repo_clone(repo), x)
        B.reverse(tree, fc, B.source_part(x["patch"]))
        res = examine(tree, d, sorted(set(files)), real, _vr_ids(d, "R", i), out, stored_env=True)
        sc_n = ((r.get("R") or {}).get("tools") or {}).get("testmon", {}).get("selected")
        res["row_testmon_selected"] = sc_n
        PL.jdump(res, out)
        b1.to_parent(tree, fc)
        print(time.strftime("%H:%M:%S"), i, {f: v.get("testmon_reports_error") for f, v in res["files"].items()}, flush=True)


LABEL = {"proviso": "ValueRTS", "traditional": "traditional", "testmon": "testmon", "namerts": "NameRTS",
         "ekstap": "EkstaP", "tdad": "TDAD"}
GROUPS = ("B1", "B1 redo", "B1b", "B1b redo")

HOW = '''## a. How testmon's selection is taken for scoring

From pytest-testmon's deselection of collected items, in the changed state: `pipeline.testmon_select` copies the
pair's stored testmondata into the tree and runs collection only, with testmon on and a small plugin that writes the
items left after collection and deselection:

```python
r = subprocess.run([PY, "-m", "pytest", "--co", "--testmon", "-q", "-p", "no:randomly", "-p", "collected",
                    "--continue-on-collection-errors", *_testmon_args(tree), *CFG["pytest_args"],
                    *CFG["targets"]], cwd=tree,
                   env=env(tree, [PLUG], COLLECTED_OUT=out), capture_output=True, text=True, timeout=3600)
```

```python
# research/v2/plug/collected.py
@pytest.hookimpl(trylast=True)
def pytest_collection_finish(session):
    json.dump([it.nodeid for it in session.items], open(os.environ["COLLECTED_OUT"], "w"))
```

Not from testmon's database directly and not from a run's outcomes; the console output (where a collection error is
printed) is discarded. pytest-testmon 2.2.0 (`testmon/pytest_testmon.py`, `TestmonSelect`) deselects in two places:
files it judges stable are not collected at all (`pytest_ignore_collect` returns True: the file is never imported), and
stable tests in collected files are deselected (`pytest_collection_modifyitems`):

```python
self.deselected_files = [file for file in testmon_data.stable_files if file not in failing_files]
...
def pytest_ignore_collect(self, collection_path: Path, config):
    strpath = cached_relpath(str(collection_path), config.rootdir.strpath)
    if strpath in self.deselected_files and self.config.testmon_config.select:
        return True
```

(`stable_files`: the files of the database's tests minus the files of the tests whose recorded dependencies changed.)
The scored set is `(collected items & universe) | testmon_always_added` (`b1.selections`).

**testmon_always_added**: the universe tests in test files without an extension under the test targets
(`PL._noext_test_files`), for projects configured with `testmon_ignore_noext`: pytest-testmon 2.2.0 crashes
(INTERNALERROR, IndexError in source_tree.get_file) on such a collected file, so testmon is run with them `--ignore`d
and their tests count as always selected by testmon. Empty for every project without that setting.

**Consequence for a file that fails to import in the changed state:** when testmon collects it (the file is not
stable), the import fails, pytest reports a collection error, and the file yields no items; the scoring sees no test of
that file in testmon's selection and counts the file as missed, although testmon's run shows the error.
'''


def _pylint_gap(res):
    """(2026-12-03, user) The B1b pylint instances where the re-run's testmon count within the universe is short of the
    row's: the selected test ids that carry the tree's absolute path (parametrized by a path), renamed from the re-run's
    tree to the row's worker tree. The re-run here (tree `mc`) kept counts only; the redo's selection on the same stored
    testmondata (tree `vo-v2.5.1`, R_selections.json) has the same counts and keeps the ids, so it is used."""
    import re
    rows = {}
    for p in glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl")):
        for line in open(p):
            if line.strip():
                r = json.loads(line)
                rows[r["id"]] = r
    out = []
    for (k, i), r in sorted(res.items()):
        if k != "b1b" or "collected_in_universe" not in r or r.get("collected_in_universe") == r.get("row_testmon_selected"):
            continue
        d = os.path.join(PL.BASE_WORK, f"b1b-{rows[i]['repo']}", "b1b", i)
        base = PL.jload(os.path.join(d, "base_outcomes.json"), {}) or {}
        up = {n for n, v in base.items() if v and v[0]}
        sel = (PL.jload(os.path.join(d, "valuerts-v2.5.1", "R_selections.json"), {}) or {}).get("testmon") or []
        trees = {m.group(0) for n in up for m in re.finditer(re.escape(PL.BASE_WORK) + r"/[^/\s\[\]]+/trees/w\d+", n)}
        other = os.path.join(PL.BASE_WORK, f"b1b-{rows[i]['repo']}", "trees", "vo-v2.5.1")
        if len(trees) != 1:
            continue
        u = trees.pop()
        tp = [n for n in sel if n not in up and other in n]
        rn = [n for n in tp if n.replace(other, u) in up]
        fns = collections.Counter(n.split("[")[0] for n in rn)
        short = (r.get("row_testmon_selected") or 0) - r["collected_in_universe"]
        out.append(f"| {i} | {r.get('row_testmon_selected')} | {r['collected_in_universe']} | {short} | "
                   f"{len(sel)} / {sum(1 for n in sel if n in up)} | {len(tp)} | {len(rn)} | "
                   f"{'yes' if r['collected_in_universe'] + len(rn) == r.get('row_testmon_selected') else 'no'} | "
                   + ", ".join(f"`{f}` {c}" for f, c in sorted(fns.items())) + f" | {os.path.basename(u)} |")
    if not out:
        return []
    return ["", "**The pylint instances that do not match: the difference, test by test.** The tests testmon selects are "
            "the same; 8 or 9 of them are parametrized by a path, so pytest puts the tree's absolute path into their ids "
            "(`tests/test_regr.py::test_crash[<tree>/tests/regrtest_data/import_assign.py]`). The row was scored in its "
            "worker tree (`trees/w0`, `w1`, `w2`), whose ids the universe holds; the re-run selects in another tree, so "
            "those ids fall outside the universe. Renamed back to the worker tree's path, every one of them is in the "
            "universe and the counts match the row exactly. No file-level failure is involved.", "",
            "| Instance | Row's testmon selected | Re-run, in the universe | Short | Redo's selection (same counts) / in the universe | Selected ids outside the universe with the re-run tree's path | Of them in the universe once renamed | Re-run + renamed = row | Tests (parametrized by a path) | Row's worker tree |",
            "|---|---|---|---|---|---|---|---|---|---|", *out, ""]


def write():
    import file_level_scoring as F
    E = F.jl(os.path.join(PL.BASE_WORK, "flcheck", "fl.json"), [])
    res = {}
    for p in glob.glob(os.path.join(OUTW, "*", "*.json")):
        k = os.path.basename(os.path.dirname(p))
        r = PL.jload(p, {}) or {}
        res[(k, os.path.basename(p)[:-5])] = r

    def tm(e):
        key = ("b1b", e["id"]) if e["group"].startswith("B1b") else (e["project"], e["id"][:12])
        return (res.get(key) or {}).get("files", {}).get(e["entry"])

    def raw_of(e):
        d = F.pair_dir(e["group"], e["project"], e["id"])
        src = e["src"]
        if "redo" in e["group"]:
            tag = src.split("/valuerts-")[1].split("/")[0]
            return PL.jload(os.path.join(d, f"valuerts-{tag}", f"{e['sc']}_selections.json"), None)
        s = PL.jload(os.path.join(d, f"{e['sc']}_selections.json"), None)
        if s is None:   # v2.3 rows: ValueRTS from MISS_CAUSES's re-selection (same version, same map), if any
            for p in glob.glob(os.path.join(PL.BASE_WORK, "*", "misscause", f"{e['id'][:12]}.json")) + \
                    glob.glob(os.path.join(PL.BASE_WORK, "*", "misscause", f"{e['id']}.json")):
                m = PL.jload(p, {}) or {}
                if "valuerts" in m and not m["valuerts"].get("error"):
                    return {"proviso": m["valuerts"].get("selected") if not m["valuerts"].get("full") else None,
                            "_partial": True}
        return s

    import tdad_select as T
    c = collections.Counter()
    unk = collections.defaultdict(list)
    for e in E:
        raw = raw_of(e) or {}
        f = e["entry"]
        for t, v in e["tools"].items():
            k = (e["group"], t)
            c[k + ("n",)] += 1
            c[k + ("now",)] += v["missed_scored"]
            vis = None
            if t == "testmon":
                x = tm(e)
                vis = None if x is None else bool(x["testmon_reports_error"] or x["testmon_collected_from_file"])
                if x is not None:
                    c[k + ("tm_err",)] += x["testmon_reports_error"]
                    c[k + ("tm_skip",)] += (not x["testmon_reports_error"]) and not x["testmon_collected_from_file"]
            elif not v["missed_scored"]:
                vis = True   # caught by the scoring: it selected universe tests of the file; running them imports it
            elif t in ("namerts", "ekstap") and t not in raw and e["universe_tests"] > 0:
                vis = False   # file tools: a missed file with universe tests was not among the selected files
            elif t in raw:
                sel = raw[t]
                if sel is None:
                    vis = True
                elif t in ("namerts", "ekstap"):
                    vis = f in set(sel)
                elif t == "tdad":
                    vis = any(b.split("::", 1)[0] == f for b in sel)
                else:
                    vis = any(n.split("::", 1)[0] == f for n in sel)
            if vis is None:
                c[k + ("unknown",)] += 1
                unk[k].append(f"{e['id'] if e['group'].startswith('B1b') else e['id'][:12]} {f}")
            else:
                c[k + ("vis_missed",)] += not vis
    three = [("pvlib", "258f78f61c3c"), ("seaborn", "3d3d715989d1"), ("sphinx", "fdf5411c1c32")]
    L = ["# testmon and file-level failures: the scoring's rule and what each tool's own run shows", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/testmon_file_level.py` "
         "(read-only; no stored row is changed). File-level failures: a test file that fails to import or collect in "
         "the changed state (FILE_LEVEL_SCORING.md: 93 in B1, the B1 redo, B1b and the B1b redo).", "", HOW,
         "## b. Reproduction on 3 cases", "",
         "Each in a tree of its own at the pair's changed state (scenario S) with the pair's stored testmondata: "
         "testmon's selection run exactly as scored, a control (`pytest --co` on the file alone, no testmon), "
         "testmon's own test run (`pytest --testmon`), and ValueRTS's selected tests of the file run by node id. Full "
         "output: `results/b1/testmon_file_level/<project>-<pair>.txt`.", "",
         "| Pair | File | Fails to collect (control) | testmon's selection run reports the error | Items testmon collected from the file | testmon's own run reports the error | ValueRTS's ids run by node id report the error |",
         "|---|---|---|---|---|---|---|"]
    for proj, pid in three:
        r = res.get((proj, pid)) or {}
        for f, v in sorted((r.get("files") or {}).items()):
            yn = lambda b: "yes" if b else ("no" if b is not None else "-")
            L.append(f"| {proj} {pid} | `{f}` | {yn(v.get('control_fails_to_collect'))} | {yn(v.get('testmon_reports_error'))} | "
                     f"{v.get('testmon_collected_from_file')} | {yn(v.get('real_run_reports_error'))} | "
                     f"{yn((v.get('valuerts_ids_run') or {}).get('reports_error'))} |")
        if r.get("real_run"):
            L.append(f"| | testmon's own run: {r['real_run'].get('summary')} | | | | | |")
    L += ["", "**testmon does not skip these files.** In all 3 it collects the file (its tests depend on changed code in "
          "testmon's records, so the file is not stable), the import fails, and both its selection run and its own test "
          "run report the collection error. The scoring counts it as missed because the failed file yields no items.", ""]
    L += ["## c. testmon over all file-level failures", "",
          "Per pair or instance, testmon's selection run as scored, with its output kept (`<work>/tmfl/`); the B1 and "
          "B1b redo rows are the same pairs and instances with the same stored testmondata, so they take the same result.",
          "",
          "**B1b: testmon's environment as when the row was scored.** Each B1b instance was scored with its own tree "
          "installed (editable) in a shared environment; that environment now holds another instance's install, so "
          "testmon finds the project's own version changed (e.g. stored `xarray 0.17.dev69+gd6b21186d`, now "
          "`xarray 0.17.dev6+g9dfb38fa6`, the only difference), declares the environment new and deselects nothing. A "
          "first pass run that way did not reproduce the rows (it collected every test). The runs here give testmon the "
          "system packages stored in the copied database (`plug/tm_sysp.py`; testmon's `drop_patch_version` is not "
          "idempotent on dev versions, so the stored string is passed unchanged); the environment is not changed. Check "
          "per pair: testmon's collected tests within the universe against the row's testmon count "
          "(`testmon_always_added` is empty for these projects). The 5 pylint instances that do not match are 8-9 tests "
          "short of the original row and equal to the redo's own testmon selection on the same database (e.g. "
          "pylint-4421: 1,341 collected, 1,187 in the universe, as the redo's): pylint's parametrized test ids carry the "
          "tree's absolute path (TREE_PATH_IDS.md), so those ids match the universe only in the original worker tree. "
          "The difference is not in the failing files:", "",
          "| Pair / instance | testmon collected | of them in the universe | Row's testmon selected | Match |", "|---|---|---|---|---|"]
    for (k, pid), r in sorted(res.items()):
        if "collected_in_universe" in r:
            ok = r.get("collected_in_universe") == r.get("row_testmon_selected")
            L.append(f"| {k} {pid} | {r.get('collected_n')} | {r.get('collected_in_universe')} | {r.get('row_testmon_selected')} | "
                     f"{'yes' if ok else '**no**'} |")
    L += _pylint_gap(res)
    L += ["", "| Group | File-level failures | testmon's run reports the error | testmon skips the file silently | Not run |", "|---|---|---|---|---|"]
    for g in GROUPS:
        n = c[(g, "testmon", "n")]
        if n:
            L.append(f"| {g} | {n} | {c[(g, 'testmon', 'tm_err')]} | {c[(g, 'testmon', 'tm_skip')]} | "
                     f"{n - c[(g, 'testmon', 'tm_err')] - c[(g, 'testmon', 'tm_skip')]} |")
    L += ["", "## d-e. Every tool: the scoring rule and the user-visible rule", "",
          "**User-visible rule** (not used for any reported number): a file-level failure counts as caught when the "
          "tool's own run of its selection would show the error. ValueRTS, its traditional variant and TDAD select test "
          "ids (TDAD: base ids); running any test id of the file makes pytest import the file, which fails: shown in "
          "the 3 cases above (ValueRTS's ids: \"1 error\", exit 4). NameRTS and EkstaP select the file itself. testmon: "
          "its run's report (c). Under this rule a tool's selected tests of the file count even when they are outside "
          "the universe (failing at the parent), which the scoring leaves out.", "",
          "| Group | Tool | File-level failures | Missed, scoring rule | Missed, user-visible rule | Unknown |",
          "|---|---|---|---|---|---|"]
    for g in GROUPS:
        for t in ("proviso", "traditional", "testmon", "namerts", "ekstap", "tdad"):
            if c[(g, t, "n")]:
                L.append(f"| {g} | {LABEL[t]} | {c[(g, t, 'n')]} | {c[(g, t, 'now')]} | {c[(g, t, 'vis_missed')]} | "
                         f"{c[(g, t, 'unknown')]} |")
    L += ["", "Unknown: a tool the scoring counts as missing the file, with no stored selection before the cut to the "
          "universe (the original B1b rows kept none; TDAD's B1b redo selections are a later run, so not used for the "
          "original rows).", ""]
    for k, v in sorted(unk.items()):
        L.append(f"- {k[0]} {LABEL[k[1]]}: " + ", ".join(v[:12]) + (f" and {len(v) - 12} more" if len(v) > 12 else ""))
    L.append("")
    p = os.path.join(RES, "b1", "TESTMON_FILE_LEVEL.md")
    open(p, "w").write("\n".join(L) + "\n")
    print(p)


def main():
    a = sys.argv[1:]
    if a[:1] == ["write"]:
        return write()
    ids = a[a.index("--ids") + 1].split(",") if "--ids" in a else None
    real = "--real" in a
    if a[:2] == ["run", "b1"]:
        run_b1(a[2], ids, real)
    elif a[:2] == ["run", "b1b"]:
        run_b1b(ids, real)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
