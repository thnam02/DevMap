"""scenario_audit.py (user, 2026-12-03): read-only. Every B1 and B1b row (and the ValueRTS-only redo's rows), every
scenario it has (S, F, R): the scenario run's outcomes against the universe at the parent (B1) or the fixed version
(B1b), and its run time against the plain suite's there. A row is listed when a scenario has outcomes for under 90% of
the universe's tests, or ran in under 5% of the base suite's time. Any such row is invalid until explained.

  scenario_audit.py   -> results/SCENARIO_AUDIT.md"""
from __future__ import annotations

import collections
import glob
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
MIN_SHARE, MIN_TIME = 0.90, 0.05

GENERATED = """## Does b1.to_parent's clean delete generated files? (2026-12-03)

`b1.to_parent` runs `git clean -fdqx` (ignored files too) before scenario F in B1 and before scenario R in B1b.

- **B1** (all 12 projects): the project is installed (editable) from its own checkout, `nrbench/<project>/repo`, not
  from the B1 worker trees; the trees are first on PYTHONPATH. So no install ever writes into a B1 tree and the clean
  removes nothing an install made. What an install generates exists only in the installed checkout, and every run in
  a pair (parent, S, F) sees the same tree without it: sqlglot's `sqlglot/_version.py` (setuptools_scm `version_file`),
  sqlalchemy's and pvlib's compiled extensions (sqlalchemy falls back to pure Python, pvlib's `spa` to numpy). dask's
  versioneer `_version.py` is tracked. Ignored files the B1 trees held: one test artefact (sqlalchemy's
  `pysqlite_test_schema.db`, written by its tests and remade by them).
- **B1b**: each instance's tree is installed into its environment (`b1b.fixed_tree`), so what the install writes is
  in the tree for the plain run and the map, and the clean before R removed it. Found in the worker trees:
  pytest's `src/_pytest/_version.py` (pytest did not import in R: 7 rows, below) and `Sphinx.egg-info/` (sphinx
  versions built with setup.py: package metadata; sphinx's version is a constant in its code, and its R runs are
  checked below). No B1b repository builds a compiled extension. Since 2026-12-03 `b1.KEEP_ON_CLEAN` keeps pytest's
  file through R and `b1b.side_tree` copies it into the other tools' trees; the 7 pytest instances are run again.
"""


# (2026-12-03) what was found for the listed runs; a row not here stays invalid
EXPLAINED = {
    **{(f"pytest-dev__pytest-{n}", "R"): "not valid: the clean before R removed src/_pytest/_version.py (written by the "
       "install), so pytest did not import; the instance is run again with the file kept (b1.KEEP_ON_CLEAN), the old "
       "row superseded" for n in (11125, 8428, 11143, 11148, 11160, 11178, 11217)},
    ("pydata__xarray-5233", "R"): "explained, valid: every missing outcome is a test in one of the 16 test files that "
       "fail to collect once the reference fix is reversed (they import what the fix adds; 3,650 tests, 0 missing "
       "elsewhere); each such file is a failing entry of R",
    ("pydata__xarray-4758", "R"): "explained, valid: every missing outcome is a test in one of the 3 test files that "
       "fail to collect once the reference fix is reversed (2,334 tests, 0 missing elsewhere); each such file is a "
       "failing entry of R",
    ("bd14af0a9757", "F"): "NOT explained: F's suite run ended after 313 s (S's took 906 s) with no outcomes and no "
       "output kept (before the 50-line rule); F's failing set is empty for want of outcomes. Invalid; F is run again "
       "(retry rule) after B1 sqlalchemy",
    ("46751674abfc", "F"): "NOT explained: F's suite run ended after 308 s (S's took 934 s) with no outcomes and no "
       "output kept; invalid; F is run again (retry rule) after B1 sqlalchemy",
}


def _explained(rid, sc):
    return EXPLAINED.get((rid, sc)) or EXPLAINED.get((rid[:12], sc)) or "NOT explained: invalid"


def _rows():
    out = []
    for f in sorted(glob.glob(os.path.join(RES, "b1", "*", "rows.w*.jsonl"))):
        proj = f.split(os.sep)[-2]
        for line in open(f):
            if line.strip():
                out.append(("B1", proj, f, json.loads(line)))
    for f in sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))):
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                out.append(("B1b", r.get("repo", "?"), f, r))
    for f in sorted(glob.glob(os.path.join(RES, "**", "valuerts-*", "rows.jsonl"), recursive=True)):
        grp = "B1b redo" if f"{os.sep}b1b{os.sep}" in f else "B1 redo"
        for line in open(f):
            if line.strip():
                r = json.loads(line)
                out.append((grp, r.get("repo") or f.split(os.sep)[-3], f, r))
    return out


def audit():
    rows = _rows()
    flagged, seen = [], collections.Counter()
    for grp, proj, f, r in rows:
        if r.get("status") != "ok":
            continue
        u, bs = r.get("universe") or 0, r.get("base_s") or 0
        for sc in ("S", "F", "R"):
            s = r.get(sc)
            if not isinstance(s, dict) or "outcomes" not in s:
                continue
            seen[(grp, proj, sc)] += 1
            o, rs = s.get("outcomes") or 0, s.get("run_s")
            why = []
            if u and o < MIN_SHARE * u:
                why.append(f"outcomes {o} = {100 * o / u:.1f}% of the universe's {u}")
            if bs and rs is not None and rs < MIN_TIME * bs:
                why.append(f"ran {rs} s = {100 * rs / bs:.1f}% of the base suite's {bs} s")
            if why:
                flagged.append({"group": grp, "project": proj, "id": r["id"], "scenario": sc, "format": r.get("format"),
                                "file": os.path.relpath(f, RES), "why": why, "outcomes": o, "universe": u,
                                "run_s": rs, "base_s": bs})
    return rows, seen, flagged


def write():
    rows, seen, flagged = audit()
    by = collections.Counter((x["group"], x["project"], x["scenario"]) for x in flagged)
    L = ["# Scenario audit: did each scenario run the suite?", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/scenario_audit.py` (read-only). "
         "Every row with status ok in the B1 and B1b row files and the ValueRTS-only redo's row files, every scenario it "
         "has: its run's outcomes against the universe at the parent (B1) or fixed version (B1b), and its run time "
         f"against the base suite's. Listed: under {int(MIN_SHARE * 100)}% of the universe's tests with an outcome, or "
         f"under {int(MIN_TIME * 100)}% of the base suite's time. **A listed row is invalid until explained.** The counts "
         "compare numbers of tests (a scenario can add tests, so a share near the line is checked by hand).", "",
         f"**{len(flagged)} scenario runs listed**, in {len({(x['group'], x['id']) for x in flagged})} rows.", "",
         "| Group | Project | Scenario | Scenario runs checked | Listed |", "|---|---|---|---|---|"]
    for k in sorted(seen):
        L.append(f"| {k[0]} | {k[1]} | {k[2]} | {seen[k]} | {by.get(k, 0)} |")
    L.append("")
    if flagged:
        L += ["## Listed scenario runs (invalid until explained)", "",
              "| Group | Project | Row | Scenario | Row format | Why listed | Finding |", "|---|---|---|---|---|---|---|"]
        for x in flagged:
            L.append(f"| {x['group']} | {x['project']} | {x['id'][:40]} | {x['scenario']} | {x['format']} | "
                     f"{'; '.join(x['why'])} | {_explained(x['id'], x['scenario'])} |")
        L.append("")
    L += [GENERATED]
    p = os.path.join(RES, "SCENARIO_AUDIT.md")
    open(p, "w").write("\n".join(L) + "\n")
    print(p, len(flagged), "listed")
    return flagged


if __name__ == "__main__":
    write()
