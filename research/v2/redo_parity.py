"""redo_parity.py (user, 2026-12-03): read-only. For every B1b instance of the ValueRTS-only redo (the 270 stored rows
with status ok and scenario R), the redo map's set of tests against the original map's. Proviso's recorder changes
between the version that recorded the original maps and v2.5.1 change what a test's record holds (multiprocessing
workers, shared workers), not which tests are recorded (record.py and forkrec.py did not change), so a test that is in
one map and not the other is not explained by the version: each such instance is listed with the tests and what the
original plain run said of them.

  redo_parity.py [TAG]   -> results/b1b/REDO_PARITY.md (re-run as the redo goes on)"""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")

PREP = """## Tree preparation: what b1b.py does that the redo does not (2026-12-03)

The redo builds each instance's fixed commit F in a tree of its own (`trees/vo-<tag>`) without installing
(`rescore_v232._fetch_commit`, else `_fixed_commit`), checks that F is the commit the original map was recorded at,
and records a new map. Step by step against `b1b.fixed_tree` and `b1b.run_instance`:

| # | b1b.py step | The redo | Matters? |
|---|---|---|---|
| 1 | Worker tree (`trees/w<i>`), base commit, `git clean -fdx -e .dc-engine`, test patch and reference fix applied, committed with the base commit's dates: F | F fetched from the worker trees' objects (or rebuilt the same way), `git clean -fdx -e .dc-engine` | No: the redo stops unless its F is the original map's F (same hash, so the same tracked files); ignored and untracked files are cleaned in both |
| 2 | `uv pip install --no-deps -e <tree>` into the shared environment | Not installed; the tree is first on PYTHONPATH (`pipeline.env`), as b1b.py itself does for xarray 0.12 (63 instances, old build script, never installed) | See 3-5 |
| 3 | The install writes files into the tree: pytest's `src/_pytest/_version.py` (setuptools_scm `write_to`); `_pytest/terminal.py` imports it | Missing: pytest did not import and the map recorded no tests (pytest-dev__pytest-11125, 2026-12-02) | **Yes. Fixed** (`valuerts_only._b1b_install_files`): the file as the install wrote it, with the original install's version string (from the editable wheel uv built for it, in uv's cache; one per instance, e.g. 7.4.0.dev149+g8e6bd9b02 for 11125) |
| 4 | The install writes `Sphinx.egg-info/` into the tree for sphinx versions built with setup.py (seen in a 4.2 tree); no other repository's tree held install files (seaborn, flask, xarray, pylint, sphinx 5.2 on: checked in the worker trees) | Missing | No for the map's tests: it holds package metadata (version with a date tag, console scripts, the `distutils.commands` entry `build_sphinx`), which the redo takes from the environment's installed metadata of the same version group; sphinx's own version is a constant in `sphinx/__init__.py`. Shown by the comparison below (sphinx rows) |
| 5 | The environment's installed metadata is this instance's own (version string, entry points) | The environment's metadata is the last instance installed into it (same environment, same version group) | No for the map's tests (collection does not read it). A package that reads its own version from metadata (xarray from 0.18) sees a version of the same release series; shown by the comparison below |
| 6 | Test folder: `<package>/tests` when no configured target exists (seaborn) | Same (`valuerts_only._b1b_targets`, since 2026-12-02) | No |
| 7 | Not installed (old build script): the package must import from the tree and the FAIL_TO_PASS tests collect, else skipped | Not checked again | No: only instances that passed are stored rows; a failure would show as a map without tests |
| 8 | `.dc-engine` kept between instances in a worker tree (`-e .dc-engine`) | Removed before recording | No for the map's tests (it holds Proviso's own state, not the recording) |
| 9 | Recorded in `trees/w<i>` (the plain run's test ids too) | Recorded in `trees/vo-<tag>` | **Yes, for parametrized tests that put a path under the tree in their id** (pylint, one flask instance; see the counts above): their ids in the redo map differ from the plain run's, so they count as universe tests the map lacks (selected). Not yet fixed: the fix is to rename those ids to the original tree's path before scoring and re-score the instances concerned from their recorded redo maps (no re-recording); it supersedes rows already written, so it waits for a decision |

One more finding, from step 3, about the **original** B1b rows (reported, not changed): `b1.to_parent`'s
`git clean -fdx` (run before scenario R, which reverses the reference fix) also removes `_version.py`, so in the
original run pytest no longer imported in scenario R: all 7 stored pytest rows (11125 on 7.4; 8428, 11143, 11148, 11160,
11178, 11217 on 8.0) have R with 0 outcomes in 0.1-0.3 s, so every tool trivially misses nothing there. The redo keeps
that behaviour on purpose (the file lives until the same clean), so its rows match the original's; the 7 pytest
instances are held out of the redo until it is decided whether both B1b and the redo should keep the file through R.
"""


FLASK_4045 = """## pallets__flask-4045: testmon 11 in the re-score, 1 in the stored row (2026-12-03)

testmon's saved data for this instance (`testmondata`) was recorded in the original worker tree, `trees/w2`: of its
467 test records, 10 carry that tree's path in their id (`tests/test_cli.py::test_prepare_import[...]`). The redo runs
testmon's selection in its own tree, `trees/vo-v2.5.1`, where those 10 tests are collected under ids that name
`vo-v2.5.1`. testmon has no record of those ids, so it treats them as new tests and selects them; its raw selection
has exactly 10 ids that are not in its database, and they are those 10. With the ids renamed to the plain run's tree,
they enter the universe: 1 + 10 = 11 within the stored row's universe.

In the original run testmon ran in `trees/w2`, where the 10 ids matched its records, and selected 1 test: **the stored
row's 1 is what testmon selected in the original run**. The 11 is an artefact of running testmon's selection in a tree
at another path (unknown ids look new to it), not a selection testmon made. The redo's reproduction check (the redo's
selection, cut to the stored universe, must give the stored numbers) fails on it (selected 1 against 11, files 1
against 2), so the stored numbers are kept, as for every tool whose saved data cannot be reproduced. The reason is
clear, so the row is not marked "testmon not reproducible".
"""


def _rows():
    rows = {}
    for f in glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl")):
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                rows[r["id"]] = r
    return {i: r for i, r in rows.items() if r.get("status") == "ok" and "tools" in (r.get("R") or {})}


TREE_RE = re.compile(r"/[^\s\[\]]*?/trees/[^/\s\]\[]+")


def _norm(nid):
    """A test id with the absolute path of the tree it was recorded in replaced by <tree>: pylint's and flask's
    parametrized tests put that path in their ids (trees/w2/... in the original, trees/vo-v2.5.1/... in the redo)."""
    return TREE_RE.sub("<tree>", nid)


def _keys(path):
    m = json.load(open(path))
    return ({k for k in m if not k.startswith("__")}, m.get("__base__") or {}, set(m.get("__collected__") or []),
            sum(1 for k, v in m.items() if not k.startswith("__") and isinstance(v, dict) and v.get("unrecorded")))


def _file(nid):
    return nid.split("::", 1)[0]


def _redo_ids(tag):
    f = os.path.join(RES, "b1b", f"valuerts-{tag}", "rows.jsonl")
    return {json.loads(l)["id"] for l in (open(f) if os.path.exists(f) else []) if l.strip()}


def _todo_why(repo):
    """(2026-12-03) Why an instance has no redo map yet."""
    if repo == "pytest-dev__pytest":
        return ("deferred: one of the 7 pytest instances rerun on 2026-12-03; their redo needed more than the side "
                "lane's 2 GB beside B1 sqlalchemy (oom-kill) and runs after it")
    if repo == "sphinx-doc__sphinx":
        return "not reached yet: the redo (sorted order) paused at sphinx-doc__sphinx-10819; it resumes on side lane 2 or after B1 sqlalchemy"
    return "not reached yet"


def coverage(tag):
    """(2026-12-03, user) Which B1b instances the comparison covers and why the others are not in it: the B1b sample
    (sample_list.txt) against the stored rows and the redo's maps and rows."""
    sample = [l.split()[0] for l in open(os.path.join(RES, "b1b", "sample_list.txt")) if l.strip()]
    stored = {}
    for f in glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl")):
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                stored[r["id"]] = r
    why = collections.Counter()
    for i in sample:
        r = stored.get(i)
        if r is None:
            why[("no stored row", i.split("__")[0])] += 1
        elif r.get("status") != "ok":
            why[(f"stored row {r.get('status')}", i.split("__")[0])] += 1
        elif "tools" not in (r.get("R") or {}):
            why[("ok, but scenario R has no tool results (" + ", ".join(sorted((r.get("R") or {}).keys()))[:40] + ")",
                 i.split("__")[0])] += 1
    return len(sample), why


def compare(tag):
    rows = _rows()
    redo_rows = _redo_ids(tag)
    out = []
    for iid in sorted(rows):
        r = rows[iid]
        d = os.path.join(W, f"b1b-{r['repo']}", "b1b", iid)
        o, n = os.path.join(d, "covmap.json"), os.path.join(d, f"valuerts-{tag}", "covmap.json")
        rec = {"id": iid, "repo": r["repo"], "version": r["version"], "orig_proviso": r.get("proviso"),
               "redo_row": iid in redo_rows}
        if not os.path.exists(n):
            rec["state"] = "to do"
            rec["todo_why"] = _todo_why(r["repo"])
            out.append(rec)
            continue
        ka, ba, ca, ua = _keys(o)
        kb, bb, cb, ub = _keys(n)
        base = json.load(open(os.path.join(d, "base_outcomes.json"))) if os.path.exists(os.path.join(d, "base_outcomes.json")) else {}
        path_only = len(ka - kb)   # ids that differ only by the tree's path
        na, nb = {_norm(k) for k in ka}, {_norm(k) for k in kb}
        oo = sorted(k for k in ka if _norm(k) not in nb)
        on = sorted(k for k in kb if _norm(k) not in na)
        path_only = path_only - len(oo)
        rec.update(state=("same" if not (ka ^ kb) else "same but the tree's path" if not (oo or on) else "differs"),
                   path_renamed=path_only, orig=len(ka), redo=len(kb), only_orig=oo, only_redo=on,
                   same_commit=ba.get("commit") == bb.get("commit"), unrecorded=(ua, ub),
                   files_only_orig=sorted({_file(t) for t in oo} - {_file(t) for t in kb}),
                   files_only_redo=sorted({_file(t) for t in on} - {_file(t) for t in ka}),
                   collected_only_orig=sorted({_norm(c) for c in ca} - {_norm(c) for c in cb}),
                   collected_only_redo=sorted({_norm(c) for c in cb} - {_norm(c) for c in ca}),
                   plain=collections.Counter(("pass" if base[t][0] else "fail") if t in base else "no outcome"
                                             for t in oo + on))
        out.append(rec)
    return out


SUPERSEDE_WHY = "re-scored with test ids renamed to the plain run's tree path"


def _tree_of(ids):
    """The tree names (trees/<name>) found in test ids."""
    return collections.Counter(m.group(0).rsplit("/", 1)[1] for n in ids for m in [TREE_RE.search(n)] if m)


def selection_paths():
    """(2026-12-03) Every saved tool selection (B1 S/F, the B1 and B1b redo's) whose test ids name another tree than
    the plain run's: such ids never match the universe, so the tool is counted as not selecting those tests."""
    found, checked = [], collections.Counter()
    for sel in sorted(glob.glob(os.path.join(W, "**", "*_selections.json"), recursive=True)):
        d = os.path.dirname(sel)
        base = os.path.join(d if not os.path.basename(d).startswith("valuerts-") else os.path.dirname(d),
                            "base_outcomes.json")
        if not os.path.exists(base):
            continue
        group = ("B1b redo" if "/b1b-" in sel else "B1 redo") if "/valuerts-" in sel else ("B1b" if "/b1b-" in sel else "B1")
        try:
            raw = json.load(open(sel))
        except ValueError:
            continue
        utrees = _tree_of(json.load(open(base)))
        for tool, ids in raw.items():
            if not isinstance(ids, list):
                continue
            checked[(group, tool)] += 1
            other = {t: n for t, n in _tree_of(ids).items() if t not in utrees}
            if other:
                found.append({"group": group, "file": os.path.relpath(sel, W), "tool": tool, "ids_other_tree": other,
                              "universe_tree": sorted(utrees)})
    return found, checked


def _old_new(tag):
    """ValueRTS's selected count per re-scored instance: the superseded row's and the current one's."""
    old = {}
    p = os.path.join(RES, "b1b", "superseded.jsonl")
    for line in (open(p) if os.path.exists(p) else []):
        r = json.loads(line)
        if SUPERSEDE_WHY in str(r.get("superseded", "")):
            old[r["id"]] = r
    cur = {}
    f = os.path.join(RES, "b1b", f"valuerts-{tag}", "rows.jsonl")
    for line in (open(f) if os.path.exists(f) else []):
        r = json.loads(line)
        cur[r["id"]] = r
    pv = lambda r, k: (((r or {}).get("R") or {}).get("tools") or {}).get(k) or {}
    return [(i, pv(o, "proviso").get("selected"), pv(cur.get(i), "proviso").get("selected"),
             pv(o, "testmon").get("selected"), pv(cur.get(i), "testmon").get("selected"),
             (((o.get("R") or {}).get("rescore_status") or {}).get("testmon") or "")[:60],
             ((((cur.get(i) or {}).get("R") or {}).get("rescore_status") or {}).get("testmon") or "")[:60])
            for i, o in sorted(old.items())]


def write(tag="v2.5.1"):
    out = compare(tag)
    done = [x for x in out if x["state"] != "to do"]
    diff = [x for x in done if x["state"] == "differs"]
    by = collections.defaultdict(lambda: collections.Counter())
    for x in out:
        by[(x["repo"], x["version"])][x["state"]] += 1
    L = ["# B1b redo: the redo map's tests against the original map's", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/redo_parity.py` (read-only). The "
         f"ValueRTS-only redo on {tag} records a new map at each instance's fixed commit; here its set of tests is "
         "compared with the original B1b map's. The recorder changes from the original maps' Proviso to v2.5.1 "
         "(covplugin.py: multiprocessing workers recorded, shared workers) change what a test's record holds, not which "
         "tests are recorded (record.py, forkrec.py unchanged), so no difference in the set of tests is explained by the "
         "version: every instance with one is listed.", "",
         f"**{len(done)} of {len(out)} instances compared** (the rest are still to do): "
         f"{sum(1 for x in done if x['state'] == 'same')} with the same test ids; "
         f"{sum(1 for x in done if x['state'] == 'same but the tree' + chr(39) + 's path')} with the same tests whose ids "
         "differ only by the tree's absolute path (parametrized tests that put a path under the tree in their id: "
         "pylint's `test_regr.py::test_crash[...]`, `test_main.py::test_project_root_in_sys_path[...]`, flask's "
         "`test_cli.py::test_prepare_import[...]`; the original recorded in `trees/w<i>`, the redo in `trees/vo-<tag>`); "
         f"{len(diff)} that differ otherwise.", "",
         "The tree's path in a test id also matters to the scores: the universe is the plain run's test ids (recorded "
         "in the original worker tree), so in the redo these tests are universe tests its map lacks, which count as "
         "selected by ValueRTS (the rule for universe tests a map lacks).", "",
         "| Repository | Version | Same ids | Same but the tree's path | Differ | To do |", "|---|---|---|---|---|---|"]
    for (repo, ver), c in sorted(by.items()):
        L.append(f"| {repo} | {ver} | {c['same']} | {c[chr(39).join(['same but the tree', 's path'])]} | {c['differs']} | {c['to do']} |")
    L.append("")
    n_sample, why = coverage(tag)
    todo = [x for x in out if x["state"] == "to do"]
    maponly = [x for x in done if not x["redo_row"]]
    L += ["## Which instances are compared, and why not all (2026-12-03)", "",
          f"The B1b sample has {n_sample} instances (`sample_list.txt`). The comparison takes the {len(out)} with a stored "
          "row of status ok and tool results in scenario R (`_rows`); the others have no map of R to redo:", "",
          "| Left out of the comparison | Repository | Instances |", "|---|---|---|"]
    L += [f"| {k[0]} | {k[1]} | {v} |" for k, v in sorted(why.items())]
    L += ["", f"Of the {len(out)}, an instance counts as compared once its redo map (`valuerts-{tag}/covmap.json`) "
          f"exists: {len(done)}. The {len(todo)} without one:", "",
          "| Instance | Repository | Version | State |", "|---|---|---|---|"]
    L += [f"| {x['id']} | {x['repo']} | {x['version']} | {x['todo_why']} |" for x in todo]
    L.append("")
    if maponly:
        L += [f"Compared on its map although its redo has no row yet ({len(maponly)}): "
              + ", ".join(x["id"] for x in maponly)
              + " (the map was written; the unit was then ended before its row; the map is the comparison's input, "
                "the row comes when the instance is redone).", ""]
    pr = [x for x in done if x["state"] == "same but the tree's path"]
    if pr:
        L += ["Ids renamed by the tree's path, per instance: " + ", ".join(f"{x['id']} {x['path_renamed']}" for x in pr), ""]
    if diff:
        L += ["## Instances whose tests differ", "",
              "| Instance | Original | Redo | Only original | Only redo | Files only original | Files only redo | Same F | Plain run of the differing tests |",
              "|---|---|---|---|---|---|---|---|---|"]
        for x in diff:
            L.append(f"| {x['id']} | {x['orig']} | {x['redo']} | {len(x['only_orig'])} | {len(x['only_redo'])} | "
                     f"{len(x['files_only_orig'])} | {len(x['files_only_redo'])} | {x['same_commit']} | "
                     f"{dict(x['plain'])} |")
        L.append("")
        for x in diff:
            L += [f"### {x['id']}", "",
                  f"- only in the original map ({len(x['only_orig'])}): " + ", ".join(f"`{t}`" for t in x["only_orig"][:15]),
                  f"- only in the redo map ({len(x['only_redo'])}): " + ", ".join(f"`{t}`" for t in x["only_redo"][:15]),
                  f"- whole test files only in the original: {x['files_only_orig'][:10]}; only in the redo: {x['files_only_redo'][:10]}",
                  f"- collected files only in the original: {x['collected_only_orig'][:10]}; only in the redo: {x['collected_only_redo'][:10]}",
                  f"- tests kept unrecorded (crashed file, safety setting): original {x['unrecorded'][0]}, redo {x['unrecorded'][1]}", ""]
    on = _old_new(tag)
    if on:
        L += ["## Re-scored with the tree path renamed (2026-12-03)", "",
              "The instances whose map ids differ only by the tree's path, re-scored from their recorded redo map with "
              "every test id (the map's, the reference sets', testmon's) renamed to the plain run's tree before the cut "
              "to the universe (`valuerts_only._retree`); the old rows are in `results/b1b/superseded.jsonl`.", "",
              "| Instance | ValueRTS selected, old | new | testmon selected, old | new | testmon status, old | new |",
              "|---|---|---|---|---|---|---|"]
        L += [f"| {a} | {b} | {c} | {d_} | {e} | {f_} | {g} |" for a, b, c, d_, e, f_, g in on]
        L.append("")
    found, checked = selection_paths()
    L += ["## Other tools' saved selections: test ids naming another tree (2026-12-03)", "",
          "Every saved selection file (`<pair>/<scenario>_selections.json`, B1 and the redo's; the original B1b run kept "
          "none) against the tree its plain run named in its test ids. A test id from another tree never matches the "
          "universe, so the tool counts as not selecting it. NameRTS and EkstaP select test files (no tree path); "
          "TDAD selects node-id bases (no parameters).", "",
          "| Group | Tool | Selection files checked | With ids from another tree |", "|---|---|---|---|"]
    by = collections.Counter((x["group"], x["tool"]) for x in found)
    for k in sorted(checked):
        L.append(f"| {k[0]} | {k[1]} | {checked[k]} | {by.get(k, 0)} |")
    L.append("")
    if found:
        L += ["Files with ids from another tree:", ""] + [
            f"- {x['group']} {x['tool']}: `{x['file']}`: {x['ids_other_tree']} (plain run's tree: {x['universe_tree']})"
            for x in found[:60]] + [""]
    L += [FLASK_4045, PREP]
    p = os.path.join(RES, "b1b", "REDO_PARITY.md")
    open(p, "w").write("\n".join(L) + "\n")
    json.dump(out, open(os.path.join(W, "redo_parity.json"), "w"), indent=1, default=list)
    print(p, len(done), "compared,", len(diff), "differ")


if __name__ == "__main__":
    write(*(sys.argv[1:2] or ["v2.5.1"]))
