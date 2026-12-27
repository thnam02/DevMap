"""regen_tmcg_20261224.py (user, 24 Dec 2026): the standing statistics files regenerated with the re-recorded testmon rows
(tm_cwdguard_1224.py; results/TESTMON_FIGURES_20261224.md). A new script, not an edit: each generator's own functions
are called with its outputs pointed at OUTDIR, so nothing under results/ is written here; the caller compares OUTDIR
with the committed files and puts them in place. Stored data only: no tool or test is run, no row file is changed,
nothing of B1c is read.

MODE  old  the counted rows as they are (shows whether the generator still gives the committed file);
      new  the re-recorded cases' testmon entries substituted:
           stats, classic   stats_tmcg_20261224.load_new (the counted row replaced by its line of the
                            testmon-cwdguard-20261224 rows.jsonl; every other tool's entry checked equal)
           split            import_split.py reads the stored rows (rows.w*.jsonl, as common_set.py does), not
                            stats_ab's counted rows: in each stored row of a re-recorded case, exactly the fields
                            stats_tmcg_20261224._strip leaves out (each scenario's tools.testmon, rescore_status.testmon
                            and testmon* keys; b3.testmon; testmon_cwdguard_20261224, testmon_ignore_files,
                            testmon_extra) are taken from the re-recorded row; the stored testmon entry is compared
                            with the re-recorded row's as_is_20261224 (the counted entry it replaced), counts in
                            OUTDIR/check.json.

  ~/proviso-work/venv-stats/bin/python regen_tmcg_20261224.py stats MODE OUTDIR
        stats_ab.py a (STATS.md, stats.json), stats_explore.py e2e + write (X1-X3; X2/X3 from the committed
        safer_sample/explore_safer/explore_safer_all, which read testmon's databases, not the rows), stats_x59.py all
  ~/proviso-work/venv-stats/bin/python regen_tmcg_20261224.py classic MODE OUTDIR    stats_ab.py b (classic.md, classic.json)
  ~/proviso-work/venv/bin/python regen_tmcg_20261224.py split MODE OUTDIR            import_split.py (IMPORT_TIME_SPLIT.md,
        import_time_split.json, IMPORT_TIME_SAMPLE.csv)
"""
from __future__ import annotations

import collections
import copy
import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
NEWROWS = {"B1": "b1/datasette/testmon-cwdguard-20261224/rows.jsonl",
           "B1b": "b1b/testmon-cwdguard-20261224/rows.jsonl",
           "B3": "b3/testmon-cwdguard-20261224/rows.jsonl"}
TOP = ("testmon_cwdguard_20261224", "testmon_ignore_files", "testmon_extra")


def jl(p):
    return [json.loads(x) for x in open(p) if x.strip()]


def stats(mode, out):
    import stats_tmcg_20261224 as TM   # imports stats_ab; TM.ORIG_LOAD is stats_ab's own load
    SA = TM.SA
    if mode == "new":
        SA.load = TM.load_new
    SA.OUT = out
    SA.part_a("v2.5.1")
    import stats_explore as SE
    SE.OUT = out
    for f in ("safer_sample.json", "explore_safer.json", "explore_safer_all.json"):
        shutil.copy2(os.path.join(RES, "stats", f), os.path.join(out, f))
    SE.e2e()
    SE.write()
    import stats_x59 as SX
    SX.OUT = os.path.join(out, "explore_x59.json")
    SX.STATS_MD = os.path.join(out, "STATS.md")
    SX.compute()
    SX.write()
    check(TM, out)


def classic(mode, out):
    import stats_tmcg_20261224 as TM
    SA = TM.SA
    if mode == "new":
        SA.load = TM.load_new
    SA.OUT = out
    wb = SA.write_b

    def write_b(res):   # stats_ab.write_b writes RES/classic.md: pointed at OUTDIR for the call only
        keep = SA.RES
        SA.RES = out
        try:
            wb(res)
        finally:
            SA.RES = keep
    SA.write_b = write_b
    SA.part_b("v2.5.1")
    check(TM, out)


def check(TM, out):
    c = TM.CHECK
    json.dump({"replaced": dict(c["replaced"]), "other_fields_differ": c["other_fields_differ"],
               "new_rows_not_counted": c["not_found"]}, open(os.path.join(out, "check.json"), "w"), indent=1)


# ------------------------------------------------------------------------------------------------ split
SPLIT = {"transplanted": collections.Counter(), "as_is_equal": collections.Counter(),
         "as_is_differs": [], "new_rows_not_read": []}


def _bench(paths):
    for p in paths:
        q = os.path.relpath(p, RES).split(os.sep)
        if len(q) == 3 and q[0] == "b1" and q[2].startswith("rows.w"):
            return "B1"
        if len(q) == 2 and q[0] in ("b1b", "b3") and q[1].startswith("rows.w"):
            return {"b1b": "B1b", "b3": "B3"}[q[0]]
    return None


def _plain(e):
    if not isinstance(e, dict):
        return e
    return {k: v for k, v in e.items() if k != "as_is_20261224"}


def transplant(b, r, nr, count=True):
    for sc in ("S", "F", "R", "A"):
        x, nx = r.get(sc), nr.get(sc)
        if not isinstance(nx, dict) or "testmon" not in (nx.get("tools") or {}):
            continue
        old = (x.get("tools") or {}).get("testmon")
        asis = nx["tools"]["testmon"].get("as_is_20261224")
        if not count:
            pass
        elif _plain(old) == _plain(asis):
            SPLIT["as_is_equal"][b] += 1
        else:
            SPLIT["as_is_differs"].append([b, r["id"], sc, sorted(k for k in set(_plain(old) or {}) | set(_plain(asis) or {})
                                                                if (old or {}).get(k) != (asis or {}).get(k))[:12]])
        x["tools"]["testmon"] = copy.deepcopy(nx["tools"]["testmon"])
        if "testmon" in (nx.get("rescore_status") or {}):
            x.setdefault("rescore_status", {})["testmon"] = nx["rescore_status"]["testmon"]
        for k in [k for k in x if k.startswith("testmon")]:
            x.pop(k)
        for k, v in nx.items():
            if k.startswith("testmon"):
                x[k] = copy.deepcopy(v)
    if isinstance(nr.get("b3"), dict) and "testmon" in nr["b3"]:
        r.setdefault("b3", {})["testmon"] = copy.deepcopy(nr["b3"]["testmon"])
    for k in TOP:
        r.pop(k, None)
        if k in nr:
            r[k] = copy.deepcopy(nr[k])
    if count:
        SPLIT["transplanted"][b] += 1


def split(mode, out):
    import import_split as IS
    IS.OUT_MD = os.path.join(out, "IMPORT_TIME_SPLIT.md")
    IS.OUT_JSON = os.path.join(out, "import_time_split.json")
    IS.OUT_CSV = os.path.join(out, "IMPORT_TIME_SAMPLE.csv")
    seen = set()
    if mode == "new":
        NR = {(b, r["id"]): r for b, f in NEWROWS.items() for r in jl(os.path.join(RES, f))}
        orig = IS.CS.latest

        def latest(paths, keep=lambda r: True):
            paths = list(paths)
            got = orig(paths, keep)
            b = _bench(paths)
            if b:
                for i, r in got.items():   # every read gets fresh rows from the file: each is substituted
                    if (b, i) in NR:
                        first = (b, i) not in seen
                        transplant(b, r, NR[(b, i)], count=first)
                        seen.add((b, i))
            return got
        IS.CS.latest = latest
    IS.main()
    if mode == "new":
        SPLIT["new_rows_not_read"] = [list(k) for k in NR if k not in seen]
    json.dump({k: (dict(v) if isinstance(v, collections.Counter) else v) for k, v in SPLIT.items()},
              open(os.path.join(out, "check.json"), "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) != 3 or a[0] not in ("stats", "classic", "split") or a[1] not in ("old", "new"):
        sys.exit(__doc__)
    os.makedirs(a[2], exist_ok=True)
    {"stats": stats, "classic": classic, "split": split}[a[0]](a[1], a[2])
