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
| B1 | seaborn | yes (30) | — | — | **3.12 / 3.13** | isolation; Python (a seaborn venv on 3.12) |
| B1 | pvlib | yes (30) | — | `spa.py` (being rerun after dask, one process) | 3.13 / 3.13 | isolation (+ blacklist) |
| B1 | pylint | **no (1)** | — | — | 3.13 / 3.13 | **none**: already as NameRTS runs it |
| B1 | datasette, pygments, sqlalchemy, sqlglot | not configured: NameBDP's default n = 60 | — | — | not configured (readme: 3.13) / 3.12 | isolation |
| B1b | seaborn | yes (30) | — | — | 3.12 / 3.12 | isolation |
| B1b | xarray | yes (40) | — | — | **3.13 / 3.12** | isolation; Python (see below) |
| B1b | sphinx | yes (30) | — | — | **3.13 / 3.12** | isolation; Python (see below) |
| B1b | pylint | **no (1)** | — | — | **3.13 / 3.12** | Python only (see below) |
| B1b | flask | not configured (60) | — | — | — / 3.12 | isolation |
| B1b | pytest | — | — | — | — / 3.12 | none planned: in all 7 rows NameRTS's own run recorded nothing (`dynamic_deps` empty), so it has no result there |
| held-out | networkx | not configured (60) | — | — | — / 3.12 | isolation for its rows so far (22 of 50, one process) |
| held-out | boto3, packaging, urllib3, s3transfer, fsspec | not configured (60) | — | — | — / 3.12 (packaging built; others not yet) | none if they start in isolation mode (below) |

**Pool size.** n only sets how many pytest-xdist workers are pre-started; each test file runs in a fresh process
either way. NameRTS's 30-60 pre-started workers each hold a full collection of the suite in memory. Our lanes cannot
hold that beside the other runs (main slice ~19 GB guard; held-out lane 3.5 GB; side lane 2 GB). The plan therefore
uses n = 2 everywhere, as the pilot does. This is recorded as a difference in TOOL_ADJUSTMENTS.md.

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
| B1 | seaborn | 4.0 | 4.0 *k* (+ building a 3.12 venv) |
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
| B1b | pylint | 0.3 (Python only, if chosen) | 0.3 |
| **B1b** | **total** | **4.3** | **~4 *k*** |
| held-out | networkx, its 22 rows so far | 0.6 (1.5 at 50 pairs) | 0.6 *k* |

The B1 total is dominated by sympy and dask: 34 of 55 plain hours.

## Held-out projects still to run: isolation mode from the start

- **Networkx so far:** its 22 rows used one process, `NAMERTS_WORKERS=1` in heldout_lane.sh, the same as every other
  run (its nr-logs show only `xargs -a tests_to_run.txt pytest`).
- **The change:** at the networkx → boto3 boundary, set NameRTS's pool to 2 for the held-out lane only.
- **What must be added first:** `NAMERTS_WORKERS` also sets EkstaP's pool (ekstap_driver.py). So this needs a
  NameRTS-only variable in namerts_driver.py, for example `NAMERTS_POOL`, falling back to `NAMERTS_WORKERS`.
  Otherwise EkstaP would be isolated too.
- **Rule:** the lane is changed only between projects, never inside a pair.
- **Memory:** with 2 pre-started workers the lane's peak grows by about one pytest collection. The pilot's memory
  data (`oom_kills`, per pair) shows whether 3.5 GB holds.
- **Networkx's own rows:** either rerun NameRTS on them in isolation (0.6 *k* h), or leave them as one process and
  mark that in the report. This is a user decision.

## Python versions

- **B1 seaborn** (3.13, NameRTS 3.12): a new venv on 3.12 with nr-deps-3.12, the same build as B1b's NameRTS
  dependencies.
- **B1b xarray, sphinx, pylint** (3.12, NameRTS 3.13): the SWE-bench environments are 3.12, with versions pinned per
  instance; many of their old commits (sphinx 3.5, pylint 2.8, xarray 0.12) are not expected to install on 3.13.
  - Option 1: keep 3.12 and record the difference.
  - Option 2: build 3.13 environments and accept that some instances will not install.
  - This is a user decision.
- **datasette, pygments, sqlalchemy, sqlglot, flask, pytest and the held-out projects:** NameRTS never configured
  them. Its readme's default would be 3.13; ours is 3.12. No change is planned.

## Order (proposed)

1. The pilot (side lane, queued after dask and pvlib). It gives *k*, memory per pool, and whether isolation changes
   misses.
2. User decision on scope: all projects, or only where the pilot shows a change; Python options; networkx's rows.
3. The NameRTS-only pool variable (driver), then the held-out lane's change at the next project boundary.
4. B1 and B1b reruns on the main slice when it is free (after the current queue), or on the side lane, which is slower (the
   pilot's as-is checks give that lane's own times). Each project gets an as-is check pair, then apply, reports and TOOL_ADJUSTMENTS rows.
