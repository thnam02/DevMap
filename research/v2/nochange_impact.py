"""Impact of the import-time values that differ with no code change (sphinx, xarray, dask, sqlalchemy), with the frozen
Proviso (src/ unchanged; selection and snapshots only; one map recorded where none was saved).

  python research/v2/nochange_impact.py map PROJECT       # a map at one parent: saved if any, else recorded
  python research/v2/nochange_impact.py analyse PROJECT   # per value, and the selection for a no-op change
  python research/v2/nochange_impact.py write             # results/b1/NOCHANGE_IMPACT.md

The no-op change: a comment line added at the top of the package's __init__.py. Proviso treats an edit outside any
function as module-level code, so it compares the import-time snapshot of the tree with the base snapshot of the
parent; nothing behaves differently, so every value it reports differs without a change. Per value: the tests it links
(impact._selection's reader rule, as in v24_diagnosis.Links) and their share of the map's test time; whether the base
snapshot's 9 samples marked it unstable; its fingerprints; and 4 extra snapshots of the parent (2 s apart, other heap
shifts) to see whether, and how, it varies between processes."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import v24_diagnosis as V  # noqa: E402
from dc_engine import impact as I  # noqa: E402
from dc_engine import importstate as IS  # noqa: E402

SAVED = {"sqlalchemy": "record_speed_maps/sqlalchemy-diag-again.json"}   # full maps from the freeze-check diagnosis
NOOP = "# proviso no-op edit (NOCHANGE_IMPACT): a comment, so nothing behaves differently\n"


def work(name):
    d = os.path.join(PL.BASE_WORK, name, "nochange_impact")
    os.makedirs(d, exist_ok=True)
    return d


def build_map(name):
    b1.use(name)
    meta_p = os.path.join(work(name), "meta.json")
    if name in SAVED:
        path = os.path.join(PL.BASE_WORK, SAVED[name])
        cov = PL.jload(path)
        meta = {"map": path, "source": "saved (freeze-check diagnosis map)", "parent": cov["__base__"]["commit"]}
    else:
        nc = PL.jload(os.path.join(PL.WORK, "v24", "nochange-v2.3.2.json"))
        short = nc["pairs"][0]["parent"]
        tree = PL.make_tree("ni", short)
        parent = PL.git(tree, "rev-parse", "HEAD").strip()
        b1.use_targets(tree)
        out = os.path.join(work(name), "covmap.json")
        t = time.time()
        PL.covmap(tree, out, int(os.environ.get("NI_WORKERS", "4")))
        meta = {"map": out, "source": f"recorded fresh ({round(time.time() - t)} s, Proviso {b1.proviso_version()})",
                "parent": parent}
    PL.jdump(meta, meta_p)
    print(name, meta, flush=True)


def analyse(name):
    b1.use(name)
    meta = PL.jload(os.path.join(work(name), "meta.json"))
    cov = PL.jload(meta["map"])
    p = meta["parent"]
    tag = os.environ.get("NI_TAG", "")   # another Proviso checkout or mode: its own tree (and caches) and result file
    tree = PL.make_tree("ni" + tag, p)
    files = I._snapshot_files(cov)
    tests = I.tests_of(cov)
    universe = {n for n, v in tests.items() if v.get("ok", True)}
    times = {n: (tests[n].get("time") or 0) for n in universe}
    total_t = sum(times.values()) or 1e-9
    t_base = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        base = IS.base_snapshot(tree, files, PL.PY, os.path.join(tmp, "b.json"), rev=p)
    base_s = round(time.time() - t_base, 1)
    # the selection's own base snapshot (cached in the tree): taken fresh, so its time is that of this Proviso/mode
    shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
    unstable = set(base.get("unstable", []))
    # the no-op edit
    pkg = PL.CFG["pkg"].rstrip("/")
    init = os.path.join(pkg, "__init__.py")
    path = os.path.join(tree, init)
    src = open(path).read()
    open(path, "w").write(NOOP + src)
    try:
        t_sel = time.time()
        sel, why = I.selection(tree, cov, PL.PY)
        sel_s = round(time.time() - t_sel, 1)
        cur = IS.snapshot(tree, files, PL.PY)
        keys = why.get("import_state_changed", [])
        links = V.Links(tree, cov)
        dep = I._DepView(cov)
        always = {n for n in universe if dep.always(n)}
        vals, tsets = {}, {}
        for k in keys:
            kind, ts, nread = links.tests(k)
            ts &= universe
            tsets[k] = ts
            vals[k] = {"kind": kind, "tests": len(ts), "tests_pct": round(100 * len(ts) / max(1, len(universe)), 2),
                       "time_pct": round(100 * sum(times[n] for n in ts) / total_t, 2),
                       "tests_beyond_always": len(ts - always), "readers": nread,
                       "unstable": k in unstable, "base": base["state"].get(k), "cur": (cur or {}).get("state", {}).get(k)}
        noise_tests = set().union(*tsets.values()) if tsets else set()
    finally:
        open(path, "w").write(src)
    # extra samples of the parent: an export, 2 s apart and with other heap shifts, to see how each value varies
    samples = []
    arch = subprocess.run(["git", "-C", tree, "archive", p, *sorted({f.split("/", 1)[0] for f in files})],
                          capture_output=True)
    exp = tempfile.mkdtemp(prefix="ni-export-")
    try:
        subprocess.run(["tar", "-x", "-C", exp], input=arch.stdout, capture_output=True)
        for pad in (0, 0, 5003, 20011) if keys else ():
            time.sleep(2)
            s = IS.snapshot(exp, files, PL.PY, heap_pad=pad)
            samples.append({k: (s or {}).get("state", {}).get(k) for k in keys})
    finally:
        shutil.rmtree(exp, ignore_errors=True)
    for k in keys:
        fps = [s.get(k) for s in samples] or [None]
        vals[k]["extra_samples_distinct"] = len(set(fps))
        vals[k]["extra_samples_unordered_distinct"] = len({(f or "").split("~")[-1] for f in fps})
        vals[k]["base_vs_cur_unordered_equal"] = (vals[k]["base"] or "").split("~")[-1] == (vals[k]["cur"] or "").split("~")[-1]
    selset = universe if sel is None else PL.within(sel, universe)
    res = {"project": name, "parent": p, "map": meta, "universe": len(universe), "always": len(always),
           "always_time_pct": round(100 * sum(times[n] for n in always) / total_t, 2),
           "edit": init, "full": sel is None, "reason": why.get("reason"), "values": vals,
           "selected": len(selset), "selected_pct": round(100 * len(selset) / max(1, len(universe)), 2),
           "selected_time_pct": round(100 * sum(times[n] for n in selset) / total_t, 2),
           "noise_tests": len(noise_tests), "noise_tests_pct": round(100 * len(noise_tests) / max(1, len(universe)), 2),
           "noise_time_pct": round(100 * sum(times[n] for n in noise_tests) / total_t, 2),
           "base_samples": base.get("unstable_samples"), "unstable_total": len(unstable),
           "base_snapshot_s": base_s, "selection_s": sel_s, "importstate": IS.__file__,
           "data_and_shared_changes": why.get("shared_test_code") or [],
           "git_status_after_checkout": PL.git(tree, "status", "--porcelain", "--untracked-files=no").splitlines(),
           "proviso_off": os.environ.get("PROVISO_OFF", ""), "tag": tag}
    PL.jdump(res, os.path.join(work(name), f"result{tag}.json"))
    print(json.dumps({k: res[k] for k in ("project", "universe", "selected", "selected_pct", "selected_time_pct",
                                          "noise_tests", "always", "reason")}), flush=True)
    for k, v in vals.items():
        print("  ", k, {x: v[x] for x in ("kind", "tests", "time_pct", "unstable", "extra_samples_distinct",
                                          "extra_samples_unordered_distinct", "base_vs_cur_unordered_equal")}, flush=True)


# --------------------------------------------------------------------------------------------- report

PURPOSE = ("v2.3's own unit test `test_value_differing_between_imports_still_counts_when_code_changes` "
           "(tests/test_importstate_noise.py): a value that differs on every import, such as a registry keyed by "
           "`id()` or the process id, cannot be compared; Proviso keeps reporting it rather than ignoring it, because "
           "ignoring such values hid real changes to SQLAlchemy registries. Sampling marks it unstable, and unstable "
           "values are compared without order, which forgives a different order but not different contents.")


# what each value holds (checked by importing it; the git-derived versions in an export and in the working tree)
NOTES = {
    "sphinx.builders.gettext:timestamp": "the time of import (time.localtime() unless SOURCE_DATE_EPOCH is set)",
    "sphinx.writers.texinfo:TEMPLATE": ("embeds sphinx.__display_version__, which adds the git commit when imported "
                                        "from a git checkout ('8.3.0+/eaebbec4d') but not from the base snapshot's "
                                        "export ('8.3.0'); every base sample is an export, so none sees it"),
    "dask.cli:cli": ("click's --version option holds dask.__version__, derived from git by versioneer: "
                     "'2025.3.0+21.g08d1856d3' in the working tree, '0+unknown' in the base snapshot's export; every "
                     "base sample is an export"),
    "dask.threaded:main_thread": "threading.current_thread() at import: a Thread object whose ident differs per process",
    "xarray.backends.locks:SerializableLock._locks": "registry of the module-level locks, keyed by their random tokens",
}
for _k in ("xarray.backends.h5netcdf_:HDF5_LOCK", "xarray.backends.locks:HDF5_LOCK", "xarray.backends.netCDF4_:HDF5_LOCK",
           "xarray.backends.locks:NETCDFC_LOCK", "xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK",
           "xarray.backends.netCDF4_:NETCDFC_LOCK"):
    NOTES[_k] = "a SerializableLock created at import with a random token (str(uuid.uuid4()))"


def classify(name, k, v, universe):
    c, why = _classify(name, k, v, universe)
    return c, (why + (f". Holds: {NOTES[k]}" if k in NOTES else ""))


def _classify(name, k, v, universe):
    few = v["tests"] <= max(5, universe // 100) and v["time_pct"] < 1.0
    if few:
        return "a", f"links {v['tests']} tests ({v['time_pct']}% of test time): harmless"
    if name == "sqlalchemy" and re.search(r"event\.registry|_sa_instrumented|_NO_STATE_SYMBOLS", k):
        return "c", "an id-keyed registry or marker that differs in every process; reported on purpose (see below)"
    if v["unstable"]:
        return "b", ("the 9 base samples saw it vary and marked it unstable, but its contents (not only its order) "
                     "differ between processes, and unstable values are compared without order only")
    if v["extra_samples_distinct"] > 1:
        return "b", ("varies between processes but the 9 base samples did not: they are taken at nearly the same "
                     "moment (in parallel, a few seconds in total), and this value changes with time or with "
                     "something constant within those seconds")
    return "b", ("differs between the base snapshot and the working tree but not between the base samples: the "
                 "samples are all exports of the commit (no .git), the working tree is a git checkout")


def write():
    L = ["# No-change values: impact on selection (sphinx, xarray, dask, sqlalchemy)", "",
         "Frozen Proviso (v2.3.2; src/ unchanged), selection and snapshots only. Per project one map at one parent "
         "(sqlalchemy: a saved full map from the freeze-check diagnosis; the others recorded fresh). The no-op change "
         "is a comment line added at the top of the package's `__init__.py`: Proviso treats it as module-level code "
         "and compares the import-time snapshot, so everything it reports differs without a behavioural change. "
         "`research/v2/nochange_impact.py`.", "",
         "## Effect: selection for a no-op import-time change", "",
         "| Project | Map | Tests | Always selected | Selected | % tests | % test time | Tests linked by the no-change "
         "values | % of tests | % of test time |", "|---|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for name in ("sphinx", "xarray", "dask", "sqlalchemy"):
        r = PL.jload(os.path.join(PL.BASE_WORK, name, "nochange_impact", "result.json"))
        if not r:
            L.append(f"| {name} | (not analysed yet) | | | | | | | | |")
            continue
        res[name] = r
        L.append(f"| {name} | {r['map']['source'].split(' (')[0]} at {r['parent'][:10]} | {r['universe']} | "
                 f"{r['always']} ({r['always_time_pct']}% time) | {r['selected']}{' (full: ' + str(r['reason']) + ')' if r['full'] else ''} | "
                 f"{r['selected_pct']} | {r['selected_time_pct']} | {r['noise_tests']} | {r['noise_tests_pct']} | "
                 f"{r['noise_time_pct']} |")
    L += ["", "Always-selected tests run for any change; the rest of the selection comes from the no-change values.", "",
          "## Per value", "",
          "Unstable: marked by the base snapshot's 9 samples (3 export locations, heap shifts). Extra samples: 4 more "
          "snapshots of an export of the parent, 2 s apart and with other heap shifts (distinct fingerprints, and "
          "distinct when order is ignored). Class: (a) links few tests, harmless; (b) varies between processes and "
          "should have been caught as unstable; (c) reported on purpose.", "",
          "| Project | Value | Kind | Tests linked | % test time | Unstable (9 samples) | Extra samples: distinct / "
          "ignoring order | Base vs tree equal ignoring order | Class | Why |", "|---|---|---|---|---|---|---|---|---|---|"]
    counts = {}
    for name, r in res.items():
        for k, v in sorted(r["values"].items(), key=lambda kv: -kv[1]["tests"]):
            c, why = classify(name, k, v, r["universe"])
            counts[(name, c)] = counts.get((name, c), 0) + 1
            L.append(f"| {name} | `{k}` | {v['kind']} | {v['tests']} | {v['time_pct']} | {'yes' if v['unstable'] else 'no'} | "
                     f"{v['extra_samples_distinct']} / {v['extra_samples_unordered_distinct']} | "
                     f"{'yes' if v['base_vs_cur_unordered_equal'] else 'no'} | {c} | {why} |")
    L += ["", "Counts per class: " + "; ".join(f"{n} {c}: {k}" for (n, c), k in sorted(counts.items())) + ".", "",
          "### Why a value marked unstable is still reported", "",
          "importstate compares an unstable value by its order-free fingerprint (the part after `~`). That forgives "
          "values whose order follows memory addresses, but a value whose contents differ (a random token, a thread "
          "id, the time of import, an id-keyed registry) still differs and is reported. The column 'Base vs tree equal "
          "ignoring order' shows this per value.", "",
          "### (c) Reported on purpose", "", PURPOSE, ""]
    open(os.path.join(b1.OUT, "NOCHANGE_IMPACT.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def write_v25():
    """results/v25/NOCHANGE_IMPACT_V25.md: v2.3.2 (result.json), v2.5 default (result-v25.json) and v2.5 with
    PROVISO_OFF=volatile (result-v25-novolatile.json), same parents and maps."""
    modes = [("v2.3.2", ""), ("v2.5", "-v25"), ("v2.5, volatile off", "-v25-novolatile")]
    L = ["# No-change impact with v2.5 (sphinx, xarray, dask, sqlalchemy)", "",
         "Same parents, same maps and same no-op change as results/b1/NOCHANGE_IMPACT.md (a comment line at the top of "
         "the package's `__init__.py`; nothing behaves differently). v2.5: the worktree of origin/v2.5-dev (408579e), "
         "with eval-pc's research scripts; run twice, default and with PROVISO_OFF=volatile. Each mode used its own "
         "tree and caches; the base snapshot was taken fresh in each run (its time below). "
         "`research/v2/nochange_impact.py`.", "",
         "| Project | Mode | Tests | Always selected | Selected | % tests | % test time | Values still reported | "
         "Base snapshot (s) | Selection (s) |", "|---|---|---|---|---|---|---|---|---|---|"]
    detail = []
    recheck = [("v2.3.2, plain checkout", "-recheck"), ("v2.5, plain checkout", "-v25-recheck"),
               ("v2.5, volatile off, plain checkout", "-v25-novolatile-recheck")]
    for name in ("sphinx", "xarray", "dask", "sqlalchemy"):
        for label, tag in modes + (recheck if name == "sphinx" else []):
            r = PL.jload(os.path.join(PL.BASE_WORK, name, "nochange_impact", f"result{tag}.json"))
            if not r:
                L.append(f"| {name} | {label} | (not run) | | | | | | | |")
                continue
            L.append(f"| {name} | {label} | {r['universe']} | {r['always']} ({r['always_time_pct']}% time) | "
                     f"{r['selected']}{' (full: ' + str(r['reason']) + ')' if r['full'] else ''} | {r['selected_pct']} | "
                     f"{r['selected_time_pct']} | {len(r['values'])} | {r.get('base_snapshot_s', '-')} | "
                     f"{r.get('selection_s', '-')} |")
            for k, v in sorted(r["values"].items(), key=lambda kv: -kv[1]["tests"]):
                detail.append(f"| {name} | {label} | `{k}` | {v['kind']} | {v['tests']} | {v['time_pct']} |")
    L += ["", "**sphinx, v2.5 rows: a checkout artifact, not import-time values.** v2.5 reports no value for sphinx; its "
          "remaining selection (447 tests besides the 3 always-selected ones, by the selection's own output) comes from "
          "two test data files, `tests/roots/test-root/wrongenc.inc` (440 readers) and `tests/roots/test-warnings/"
          "wrongenc.inc` (5), which git reports as modified in the v2.5 tree: sphinx's `.gitattributes` gives them "
          "`working-tree-encoding=latin-1`, and git cannot apply it (`failed to encode ... from UTF-8 to latin-1`), so "
          "depending on how a tree was checked out its status shows them changed or not (the v2.3.2 run's tree showed "
          "them clean). Without that artifact v2.5 would select only the always-selected tests here too. The same "
          "artifact could appear in sphinx's B1 worker trees (sphinx is held).", ""]
    rc = {t: PL.jload(os.path.join(PL.BASE_WORK, "sphinx", "nochange_impact", f"result{t}.json")) or {}
          for _, t in recheck}
    L += ["**Fixed in the harness (2026-11-28, `pipeline.plain_checkout`).** Before each checkout the harness's trees "
          "switch working-tree-encoding off, in their own `.git/info/attributes` (the project's files and the tool "
          "unchanged), for exactly the files git cannot convert (the attribute set on stored bytes that are not valid "
          "UTF-8; in sphinx the two wrongenc.inc files): those are written as before, byte for byte as stored, and now "
          "compared as stored; every other file is checked out as the project asks (sphinx's windows-1251 test file "
          "still converted). Rows \"plain checkout\" above: the same "
          "parent re-run in fresh trees (v2.3.2: this checkout; v2.5: a separate worktree at 408579e with eval-pc's "
          "research scripts). `git status` after checkout: "
          + "; ".join(f"{lab}: {'clean' if not rc[t].get('git_status_after_checkout') else ', '.join(rc[t]['git_status_after_checkout'])}"
                      for lab, t in recheck)
          + ". Data and shared files the selection reports as changed: "
          + "; ".join(f"{lab}: {', '.join(rc[t].get('data_and_shared_changes') or []) or 'none'}" for lab, t in recheck)
          + " (the no-op edit's own file, which one test reads; no data file). v2.3.2's selection is unchanged by the "
          "fix (its 718 tests come from the two import-time values listed below); v2.5's falls to the always-selected "
          "tests plus the one test that reads `sphinx/__init__.py`. `git status` at every sphinx parent "
          "(`research/v2/checkout_scan.py every sphinx`): see results/CHECKOUT_SCAN.md.", "",
          "## Values still reported, with the tests each links", "",
          "| Project | Mode | Value | Kind | Tests linked | % test time |", "|---|---|---|---|---|---|"] + (detail or ["| - | | | | | |"])
    os.makedirs(os.path.join(HERE, "results", "v25"), exist_ok=True)
    open(os.path.join(HERE, "results", "v25", "NOCHANGE_IMPACT_V25.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    a = sys.argv[1:]
    if a[0] == "write-v25":
        return write_v25()
    if a[0] == "map":
        build_map(a[1])
    elif a[0] == "analyse":
        analyse(a[1])
    elif a[0] == "write":
        write()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
