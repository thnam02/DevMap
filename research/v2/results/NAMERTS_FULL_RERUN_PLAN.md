# Plan (not started): NameRTS rerun with NameRTS's own settings everywhere (user, 2026-12-05)

Status: a plan only; nothing in it has run. The pilot (`NAMERTS_ISOLATION.md`) runs first, and its results give the
one missing number, the isolation multiplier *k*. How the set-up ran in our harness and in NameRTS's own scripts:
`namerts_isolation_how.md`.

## What changes per project

Settings are NameRTS's own (src/config.py, readme). Every other tool stays as stored. Every changed row keeps its old
values under `as_is`, and the old row goes to `superseded.jsonl`, as with dask.

| Bench | Project | Isolation (NameRTS's n) | Registry keywords | Instrumentation blacklist | Python: NameRTS's / ours | Rerun needed |
|---|---|---|---|---|---|---|
| B1 | dask | yes (40) | `{"register"}` (being rerun now, one process) | — | 3.13 / 3.13 | isolation (+ keywords) |
| B1 | sympy | yes (50) | `{"register"}` (already) | — | 3.13 / 3.13 | isolation |
| B1 | xarray | yes (40) | — | — | 3.13 / 3.13 | isolation |
| B1 | loguru | yes (40) | — | — | 3.13 / 3.13 | isolation |
| B1 | sphinx | yes (30) | — | — | 3.13 / 3.13 | isolation |
| B1 | seaborn | yes (30) | — | — | **3.12 / 3.13** | isolation (Python: recorded only) |
| B1 | pvlib | yes (30) | — | `spa.py` (being rerun after dask, one process) | 3.13 / 3.13 | isolation (+ blacklist) |
| B1 | pylint | **no (1)** | — | — | 3.13 / 3.13 | **none**: already as NameRTS runs it |
| B1 | datasette, pygments, sqlalchemy, sqlglot | not configured: NameBDP's default n = 60 | — | — | not configured (readme: 3.13) / 3.12 | isolation |
| B1b | seaborn | yes (30) | — | — | 3.12 / 3.12 | isolation |
| B1b | xarray | yes (40) | — | — | **3.13 / 3.12** | isolation (Python: recorded only) |
| B1b | sphinx | yes (30) | — | — | **3.13 / 3.12** | isolation (Python: recorded only) |
| B1b | pylint | **no (1)** | — | — | **3.13 / 3.12** | **none** (n = 1 as NameRTS; Python: recorded only) |
| B1b | flask | not configured (60) | — | — | — / 3.12 | isolation |
| B1b | pytest | — | — | — | — / 3.12 | none planned: in all 7 rows NameRTS's own run recorded nothing (`dynamic_deps` empty), so it has no result there |
| held-out | networkx | not configured (60) | — | — | — / 3.12 | isolation for all its rows: run in one process, each marked `namerts_mode: "one process"` until this rerun redoes them (user, 2026-12-05) |
| held-out | boto3, packaging, urllib3, s3transfer, fsspec | not configured (60) | — | — | — / 3.12 (packaging built; others not yet) | none: they start in isolation mode (below) |

**Pool size.** n only sets how many pytest-xdist workers are pre-started; each test file runs in a fresh process
either way. NameRTS's 30-60 pre-started workers each hold a full collection of the suite in memory. Our lanes cannot
hold that beside the other runs (main slice ~19 GB guard; held-out lane 3.5 GB; side lane 2 GB). The plan therefore
uses n = 2 everywhere in B1 and B1b, as the pilot does. This is recorded as a difference in TOOL_ADJUSTMENTS.md. The held-out lane picks its own n from its self-test (below).

## Hours at main speed

- *Plain* is the stored set-up time (one process) from each row's `namerts_init_s`, scaled to the full pair count
  where a project is still running.
- Isolated hours = plain × *k*. The pilot measures *k* on the same lane: its as-is check against its isolated run.
- Selection adds seconds per pair.

| Bench | Project | Plain hours (stored) | Isolated hours |
|---|---|---|---|
| B1 | sympy | 19.5 | 19.5 *k* |
| B1 | dask | 14.3 (49 rows: 13.7) | 14.3 *k* |
| B1 | xarray | 8.0 (17 rows so far: 2.7) | 8.0 *k* |
| B1 | seaborn | 4.0 | 4.0 *k* |
| B1 | datasette | 2.2 | 2.2 *k* |
| B1 | sqlalchemy | 1.7 (14 rows: 0.5; every stored run was interrupted at collection, so its real set-up time is not known) | ≥ 1.7 *k* |
| B1 | sphinx | 1.6 | 1.6 *k* |
| B1 | sqlglot | 1.3 | 1.3 *k* |
| B1 | loguru | 1.0 | 1.0 *k* |
| B1 | pvlib | 0.9 | 0.9 *k* |
| B1 | pygments | 0.3 | 0.3 *k* |
| B1 | pylint | — (no rerun) | — |
| **B1** | **total** | **54.8** | **54.8 *k*** |
| B1b | sphinx | 1.8 | 1.8 *k* |
| B1b | seaborn | 1.5 | 1.5 *k* |
| B1b | xarray | 0.6 (many stored runs were interrupted; the rerun list's runs were short) | 0.6 *k* |
| B1b | flask | 0.1 | 0.1 *k* |
| **B1b** | **total** | **4.0** | **4.0 *k*** |
| held-out | networkx, all 50 rows (one process now) | 1.5 (0.6 for its first 22 rows) | 1.5 *k* |

The B1 total is dominated by sympy and dask: 34 of 55 plain hours.

## Held-out projects still to run: isolation mode from the start (decided by the user, 2026-12-05; in place)

- **Networkx:** it runs to its end in one process, `NAMERTS_WORKERS=1`, the same as every other stored run (its
  nr-logs show only `xargs -a tests_to_run.txt pytest`). Every networkx row carries
  `namerts_mode: {"mode": "one process", ...}` (`nr_iso_selftest.py mark`). This full rerun redoes them in
  isolation: 1.5 *k* h at 50 pairs.
- **Boto3 and the later projects:** NameRTS runs as its scripts run it:
  `xargs -a tests_to_run.txt pytest -n <n> --dist=isolation`. Each row states n, the command and why
  (`namerts_mode`, heldout_b1.py). n is NameRTS's own value for projects it never configured (NameBDP's default,
  60) if it fits the lane's memory, else the largest n that does.
- **Self-test before boto3** (heldout_lane.sh, `nr_iso_selftest.py`):
  - One networkx pair is run three ways: one process, `-n 2`, and `-n 4`.
  - The one-process run must reproduce the stored row, and both isolated runs must complete with no process killed
    for memory.
  - n is then estimated from the memory per pre-started worker, keeping within 3 GB of the lane's 3.5 GB with a
    2× margin.
  - If the test fails, the lane stops before boto3 (`HELDOUT STOP`) and waits for the user.
  - Result: `results/heldout/NAMERTS_ISOLATION_SELFTEST.md`.
- **No driver change was needed for EkstaP:** `NAMERTS_WORKERS` sets NameRTS's pool only. EkstaP is never isolated:
  NameRTS's artifact runs it with `use_isolation=False`, and so do we (below). An earlier version of this plan said
  a NameRTS-only variable was needed. That was wrong.
- **Rule:** the lane is changed only between projects, never inside a pair.

## EkstaP: already run as NameRTS's artifact runs it (no rerun)

- **The artifact:** `evaluate_ekstazip` calls `run_and_catch_dep(..., use_isolation=False)`. So EkstaP's run is one
  process, `xargs -a tests_to_run.txt <test_command>`, with no `-n` and no `--dist=isolation`, whatever the
  project's `ISOLATION_MULTIPROC_N`. `<test_command>` is `get_test_command`'s: the seaborn and sphinx `-k`
  filters, else `pytest`.
- **Ours, B1, B1b and held-out:** the same command in one process. Our EkstaP trees are `<project>/trees/b1-ek-w*`,
  so seaborn's and sphinx's `-k` filters apply as in the artifact.
- So EkstaP needs no rerun for its mode, and has no hours in this plan. The held-out projects keep it as it is.
- **Python:** EkstaP runs on the same Python as every other tool on a project. The differences in the next section
  apply to it as well. They are recorded only (user, 2026-12-05: no rerun for them).
- **B1 sqlalchemy:** EkstaP did not run there, for a reason other than its mode. Its run, like NameRTS's, stopped at
  collection on two `*_py314.py` test files (`results/b1/NAMERTS_DID_NOT_RUN.md`). Leaving those two files out of
  both tools' lists and rerunning would take about 1 h for the 14 pairs so far. This is a user decision; it is not
  part of this plan's isolation rerun.

## Python versions

Decided by the user, 2026-12-05: the differences are recorded only (`results/b1b/ENV_NOTES.md` and
`TOOL_ADJUSTMENTS.md`, row "Python against NameRTS's own"). There is no rerun for them, so this plan's isolation
rerun keeps each project's current Python.

- **B1 seaborn:** 3.13 here; NameRTS uses 3.12.
- **B1b xarray, sphinx, pylint:** 3.12 here (the SWE-bench environments); NameRTS uses 3.13.
- **datasette, pygments, sqlalchemy, sqlglot, flask, pytest and the held-out projects:** NameRTS never configured
  them. Its readme's default would be 3.13; ours is 3.12. No change is planned.

## Order (proposed)

1. The pilot (side lane, queued after dask and pvlib). It gives *k*, memory per pool, and whether isolation changes
   misses.
2. User decision on scope: all projects, or only where the pilot shows a change. (Decided already: Python is
   recorded only; networkx's rows are redone here; the held-out lane runs isolation from boto3 on, after its
   self-test.)
3. B1 and B1b reruns on the main slice when it is free (after the current queue), or on the side lane, which is slower (the
   pilot's as-is checks give that lane's own times). Each project gets an as-is check pair, then apply, reports and TOOL_ADJUSTMENTS rows.
