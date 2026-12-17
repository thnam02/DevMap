"""(user, 2026-12-17) Part C: set-up and teardown time.

  python phases.py check    -> results/stats/PHASES.md, results/stats/phases.json: what the stored data holds (read only)
  python phases.py part2 [ROWS_GLOB ...]
                            -> results/stats/PHASES_PART2.md, phases_part2.json: for the audit's Part 2 fresh runs, whose
                               plain runs store pytest's set-up, call and teardown durations (PROVISO_PHASES=1:
                               plug/phases.py, <outcomes file>.phases), each tool's share of test time with all three
                               phases beside the call-only share, both from the same file, and the stored share beside.
"""
from __future__ import annotations

import glob
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
OUT = os.path.join(RES, "stats")
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
TOOLS = ["proviso", "traditional", "testmon", "namerts", "ekstap", "tdad"]


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def check():
    """Every stored plain-run outcomes file: its value shape; any per-phase durations anywhere beside it."""
    dev = ["pvlib", "pygments", "loguru", "datasette", "sqlglot", "pylint", "seaborn", "sympy", "sphinx", "xarray", "dask",
           "sqlalchemy"]
    ho = ["boto3", "fsspec", "networkx", "packaging", "s3transfer", "urllib3"]
    pats = {"B1": [f"{p}/b1/*/*_outcomes.json" for p in dev], "B1b": ["b1b-*/b1b/*/*_outcomes.json"],
            "B3": ["b3-*/b3/*/*_outcomes.json"], "held-out": [f"{p}/b1/*/*_outcomes.json" for p in ho]}
    res = {"written": now(), "benches": {}}
    for b, ps in pats.items():
        files = [f for pat in ps for f in glob.glob(os.path.join(W, pat))]
        shapes, tests, phase_files = {}, 0, 0
        for f in files:
            if os.path.exists(f + ".phases"):
                phase_files += 1
            try:
                x = json.load(open(f))
            except (OSError, ValueError):
                shapes["unreadable"] = shapes.get("unreadable", 0) + 1
                continue
            for v in x.values():
                k = f"list of {len(v)}" if isinstance(v, list) else type(v).__name__
                shapes[k] = shapes.get(k, 0) + 1
                tests += 1
        res["benches"][b] = {"outcome_files": len(files), "test_entries": tests, "value_shapes": shapes,
                             "phase_files": phase_files}
    os.makedirs(OUT, exist_ok=True)
    json.dump(res, open(os.path.join(OUT, "phases.json"), "w"), indent=1)
    L = ["# Part C: set-up and teardown time", "",
         f"Written {res['written']} by `research/v2/phases.py check` (read only). Plan: results/stats/PLAN.md, 3.7 and its "
         "amendment of 2026-12-17.", "",
         "**Answer: no.** The stored rows and the stored plain-run outcome files do not hold per-test set-up or teardown "
         "durations, so the share of test time with all three phases cannot be computed from stored data.", "",
         "## What is stored", "",
         "- The plain runs' outcomes plugin (`research/v2/plug/outcomes.py`) writes, per test, `[passed, seconds]`. The "
         "seconds are the **call phase** (pytest's `report.duration` for `when == \"call\"`). A set-up or teardown "
         "duration is added to the test's time **only when that phase fails** (an error), and a test skipped at set-up "
         "is left out. The duration of a passing set-up or teardown, fixtures included, is not kept anywhere.",
         "- Every time figure in the rows is built from those seconds: a tool's `test_s` (its selected tests' sum), the "
         "row's `universe_s` (the universe's sum) and `time_share` (their ratio).",
         "- Per run, the rows also hold the whole plain run's wall time (`base_s`, and per scenario `run_s`). The gap "
         "between it and the call-phase sum covers start-up, collection, every fixture's set-up and teardown and the "
         "session's end together, per run, not per test (END_TO_END.md section 4 measures it on a sample), so it cannot "
         "be split over a tool's selected tests.", "",
         "Stored outcome files checked, by bench (value shapes over every entry; `.phases` files beside them):", "",
         "| Bench | Outcome files | Test entries | Value shapes | Files with set-up/teardown durations |",
         "|---|---|---|---|---|"]
    for b, v in res["benches"].items():
        L.append(f"| {b} | {v['outcome_files']:,} | {v['test_entries']:,} | "
                 + ", ".join(f"{k} {n:,}" for k, n in v["value_shapes"].items()) + f" | {v['phase_files']} |")
    L += ["", "## What it would take", "",
          "Pytest's own durations for all three phases from the plain runs, which means running them again: the plain "
          "run at the parent (B1, held-out), the fixed version (B1b) or the instance's base (B3), with a plugin that keeps "
          "`report.duration` for `setup`, `call` and `teardown` of every test. The selections are stored, so no tool needs "
          "to run again: each tool's share with all three phases = the three-phase time of its stored selection (cut to "
          "the universe, as scored) over that of the universe. Cost: one plain suite run per pair (B1 and held-out), "
          "instance (B1b) or base (B3), the time of the stored `base_s` each.", "",
          "For the audit's Part 2 fresh runs (76 cases) this is now in the harness (user, 2026-12-17): `plug/phases.py` "
          "observes and writes `{test: {setup, call, teardown}}` beside the outcomes file when the runner sets "
          "`PROVISO_PHASES=1` (pipeline.run_tests); the run is otherwise unchanged (checked on a toy suite: the same "
          "outcomes with and without it). `phases.py part2` reports those cases' three-phase share beside the call-only "
          "share once they have run."]
    open(os.path.join(OUT, "PHASES.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


def _share(times, selected, universe, key):
    tot = sum(key(times[t]) for t in universe if t in times)
    return None if not tot else sum(key(times[t]) for t in selected if t in times) / tot


def part2(globs):
    """Rows of the Part 2 runs: each row's plain-run phases file and its stored selections side file per scenario."""
    out, L = [], []
    for g in globs:
        for f in sorted(glob.glob(g)):
            for line in open(f):
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                for sc in ("S", "F", "R", "A"):
                    x = r.get(sc) or {}
                    sel = (x.get("selections") or {}).get("file")
                    if not sel:
                        continue
                    d = os.path.dirname(os.path.join(W, sel))
                    ph = next((p for p in (os.path.join(d, "base_outcomes.json.phases"),
                                           os.path.join(os.path.dirname(d), "base_outcomes.json.phases")) if os.path.exists(p)), None)
                    if not ph:
                        continue
                    times = json.load(open(ph))
                    raw = json.load(open(os.path.join(W, sel)))
                    uni = set(times)
                    for t in TOOLS:
                        s = raw.get(t)
                        e = (x.get("tools") or {}).get(t) or {}
                        if s is None and t in raw:
                            s = list(uni)
                        if s is None:
                            continue
                        s = set(s) & uni if s and "::" in next(iter(s), "::") else {n for n in uni if n.split("::")[0] in set(s)}
                        out.append({"row": r.get("id"), "sc": sc, "tool": t,
                                    "call_only": _share(times, s, uni, lambda v: v["call"]),
                                    "all_phases": _share(times, s, uni, lambda v: v["setup"] + v["call"] + v["teardown"]),
                                    "stored_time_share": e.get("time_share")})
    res = {"written": now(), "entries": out}
    json.dump(res, open(os.path.join(OUT, "phases_part2.json"), "w"), indent=1)
    L = ["# Part 2 fresh runs: share of test time with set-up, call and teardown", "",
         f"Written {res['written']} by `research/v2/phases.py part2`. Both shares from the same phases file "
         "(plug/phases.py); the stored call-only `time_share` beside.", "",
         "| Tool | entries | call only (median) | all three phases (median) | stored (median) |", "|---|---|---|---|---|"]
    for t in TOOLS:
        xs = [e for e in out if e["tool"] == t and e["call_only"] is not None and e["all_phases"] is not None]
        if xs:
            m = lambda k: statistics.median(e[k] for e in xs if e[k] is not None) if any(e[k] is not None for e in xs) else None
            f = lambda v: "–" if v is None else f"{100 * v:.1f}%"
            L.append(f"| {t} | {len(xs)} | {f(m('call_only'))} | {f(m('all_phases'))} | {f(m('stored_time_share'))} |")
    big = sorted((e for e in out if e["call_only"] is not None and e["all_phases"] is not None),
                 key=lambda e: -abs(e["all_phases"] - e["call_only"]))[:15]
    L += ["", "Largest changes:", ""] + [f"- {e['row']} {e['sc']} {e['tool']}: {100 * e['call_only']:.1f}% → "
                                        f"{100 * e['all_phases']:.1f}%" for e in big]
    open(os.path.join(OUT, "PHASES_PART2.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["check"]:
        check()
    elif a[:1] == ["part2"] and len(a) > 1:
        part2(a[1:])
    else:
        sys.exit(__doc__)
