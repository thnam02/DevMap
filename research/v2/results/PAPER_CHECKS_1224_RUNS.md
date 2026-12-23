# Paper checks of 24 Dec: the two runs (follow-ups 1 and 2)

Written 2026-12-23 ~20:00Z (PC clock; the request is dated 24 Dec) by Claude for the user. PC only; no B1c row was
read. Every script was committed before the numbers it produced. Copies only: datasette's environment (the shared
~/proviso-work/venv, pytest-testmon 2.2.0) and tree were copied to /dev/shm/pc1224 and deleted after the runs; no
environment or tree of another job was used or changed. Scripts: `research/v2/papercheck1224_runs.py` (datasette runs),
`research/v2/papercheck1224_tmcheck.py` (stored recordings), `research/v2/papercheck1224_e2e.py` (follow-up 1). Outputs:
`results/papercheck1224/ds_*` and `results/papercheck1224/tm_recordings.json`.

Quiet PC for the timed runs: the runs started after 300 s with a 1-minute load under 1.0 and no other user unit using
CPU. The other units present were the v262 job (lanes/v262_jobs.sh, waiting for C:) and the callfail replay
(callfail_replay.py, waiting at its gate for this timing block). Both wait while a timing block runs, and both were
idle during every timed run. lanes/v262_jobs.sh has no hold file. Its gate, like the callfail replay's, waits while a
tmux session or unit whose name holds "timing" runs, so the runs were named pc1224timing / pc1224-timing-*. Neither
was edited or stopped. Load at the start of each timed run, 1/5/15 min: run1 0.45/0.37/0.70, run2 0.00/0.05/0.65,
run3 0.01/0.07/0.46.

## 1. End-to-end share of the final tool's first selection after a recording: not run yet (C: below 12.5 GiB)

C: had 12.08-12.10 GiB free all session, under the 12.5 GiB the item needs, so no tree was made and nothing was
timed. The runner is committed: `papercheck1224_e2e.py`. It covers the 608 B1 S items of Track F, with
proviso-v2.6.2 from ~/devmap-v262 (at 47a42433, src clean, imported first). Per item it does the following:
1. Builds the tree at the parent and removes .dc-engine.
2. Runs `impact.warm_base` alone in a new process. This is the warming step a v2.6.2 recording runs at its end, here
   on the stored map. It writes the per-base caches.
3. Applies the change.
4. Runs one cold selection in a new process with those caches present, timed as Track F times it.
5. Compares the selection with Track F's stored v2.6.2 selection and with the stored v2.6.0 selection.

Trees go in /dev/shm, one project at a time. pylint gets a copy of its environment, because its sync installs the
commit's pinned astroid. The report (`papercheck1224_e2e.py report`) writes results/TRACKF_E2E_FINAL.md and
results/trackf_e2e_final.json. It puts this run beside TRACKF_E2E.md's two ValueRTS columns (per change; cold incl.
base) and testmon, with the same `test_s`, `universe_s` and terciles.

A waiter is running: tmux session pc1224e2ewait, /dev/shm/pc1224/e2e_wait.sh, log /dev/shm/pc1224/e2e.log. When C:
reaches 12.5 GiB it will do the following, in order:
1. Run the test on the first item (dask 001f4d0a) and stop unless that item's selection equals Track F's v2.6.2
   selection.
2. Run all 608 items in a scope named pc1224-timing-e2e-*, pausing between items while C: is under 12.5 GiB.
3. Write the report.
4. Commit each output file on its own and push.

While it runs, the v262 job and the callfail replay wait. The runner has not been exercised on a tree yet, because
of the C: rule.

## 2. datasette: testmon's recording of the B1 recording pair (measured), and the stored recordings (stored)

Setup: B1's datasette recording pair, the parent 8614bb77 of 05ca128c, the pair Track F recorded. The command is
pipeline.testmon's: `pytest --testmon -p no:randomly --tb=no -q --continue-on-collection-errors tests`, with
env(tree, [plug]) and `ulimit -n 65536`. TMPDIR was a tmpfs folder of the run's own (/dev/shm/pc1224/ds/tmp). Output
is kept gzipped under results/papercheck1224/.

### Runs

| Run | What | Exit | Time (wall / monotonic) | pytest summary | testmon database: listed / with a record |
|---|---|---|---|---|---|
| run1 | harness command, nothing deselected | 3 (INTERNALERROR) | 33.5 s / 33.5 s | 1 failed, 494 passed, 2 skipped, 3 xpassed (500 tests) | 2,853 / **250** (a) |
| run2-deselect1 | the same, **one test deselected**: `tests/test_cli.py::test_serve_with_inspect_file_prepopulates_table_counts_cache` | 3 (INTERNALERROR) | 49.7 s / 49.7 s | 1 failed, 991 passed, 3 skipped, 1 deselected, 1 xfailed, 4 xpassed (1,000 tests) | 2,853 / not counted (b) |
| run3-restore | the same command plus a plugin (pc1224_cwdwatch) that **changes back to the tree** whenever a test has left the process in a removed directory; nothing deselected | 1 (2 tests failed) | **121.6 s / 124.6 s** | **2 failed, 2,775 passed, 55 skipped, 6 xfailed, 15 xpassed** | **2,853 / 2,853** |

(a) run1's database was replaced by the next run before its rows with a duration were counted. The 250 is from the
identical run diag1 (the same command plus the cwd watch, also stopped after 500 tests), counted in its database. It
is also what testmon's source gives for a stop at the second batch close.
(b) The database was removed with the tree; by testmon's batch rule, 750.

- **A complete run with the harness command alone is not possible.** It stops at the first batch close (every 250
  tests, testmon's TEST_BATCH_SIZE) that falls while the working directory is removed. In this order that is test 500
  (run1). With the first test to blame deselected, it is test 1,000 (run2).
- The only complete recording is **run3**: 121.6 s, all 2,853 tests with a record (= 2,798 counted in the plain run +
  55 skipped), 2 failed, the same outcome counts as the plain run (R20261220T191943Z: 73.9 s, 2,798 counted). It ran
  with the cwd-restoring plugin, so it is labelled as such. Its database is kept (ds_cwdwatch_run3-restore.testmondata.gz).
- **Which test removes the working directory.** It is a family of tests, not one. datasette's `make_app_client`
  (tests/fixtures.py) runs `os.chdir()` into a `tempfile.TemporaryDirectory()` and does not change back. The directory
  is then removed when the context exits.
  - The cwd watch saw **108 tests** after which the directory was gone (`gone` in ds_cwdwatch_run3-restore.json).
    The first is `tests/test_api.py::test_config_force_https_urls` (test 92).
  - Most removals are repaired by the next test whose fixture changes directory again, before a batch closes.
  - The one that stops the harness run is
    **`tests/test_cli.py::test_serve_with_inspect_file_prepopulates_table_counts_cache`** (test 424). No test between it
    and test 500 changes directory, so the batch close at test 500 calls `cov.start()` -> `os.path.abspath` in a removed
    directory -> FileNotFoundError, as in the 31.2 s Track F run.
  - With that test deselected, the next stop is at test 1,000, after the removal by
    `tests/test_html.py::test_edit_sql_link_not_shown_if_user_lacks_permission[False]` (test 934).
- **How a cut-short run looks in the database.** testmon 2.2.0 lists every collected test in `test_execution` at the
  start, with `duration` null. It fills a test's row when its batch is written. So a stopped run still shows 2,853 rows,
  but only the tests of the batches already written have a record (250 after a stop at test 500).
  - This corrects PAPER_CHECKS_1224 item 4. The 20 Dec diagnosis databases (ds-suite-diag/nofile1024 and nofile10240,
    "2,853 test executions") have **250** rows with a duration: they are cut-short runs too, not full recordings.

### The stored testmon recordings used for counted rows

`results/papercheck1224/tm_recordings.json` (papercheck1224_tmcheck.py, read only) covers 1,222 recordings used by the
counted rows of B1 (608), B1b (184), B3 (322 cases on 130 instances) and held-out (300). Definitions:
- **recorded**: tests with a duration in `test_execution`. Listed rows are kept beside.
- **plain**: the tests with an outcome in the pair's plain run (its base_outcomes.json, nodeids only; skipped tests are
  not in it).
- **short**: (plain - plain tests with a record) / plain.

| Benchmark | Project | Recordings (cases) | Median recorded/plain | Min | Short by > 1% |
|---|---|---|---|---|---|
| B1 | dask | 50 | 1.000 | 0.013 | **2** |
| B1 | datasette | 52 | **0.093** | 0.087 | **52** |
| B1 | loguru, pvlib, pylint, seaborn, sphinx, sqlalchemy, sqlglot, sympy, xarray | 50-52 each | 1.000 | 1.000 | 0 |
| B1 | pygments | 52 | 0.994 | 0.994 | 0 (0.6% short: `tests/examplefiles/...::` ids) |
| B1b | seaborn, xarray, sympy | 9, 37, 25 | 1.000 | 1.000 | 0 |
| B1b | pylint | 21 | 1.000 | 0.939 | **1** |
| B1b | pytest | 7 (1 not stored) | 1.000 | 1.000 | 0 |
| B1b | sphinx | 85 | **0.830** | 0.754 | **85** |
| B3 | seaborn, xarray, pylint, pytest, sympy | 6 (15), 26 (74), 6 (18), 6 (8), 52 (123) | 1.000 | 1.000 | 0 |
| B3 | sphinx | 34 (84) | **0.835** | 0.754 | **34** |
| held-out | boto3, fsspec, networkx, packaging, s3transfer, urllib3 | 50 each | 1.000 | 1.000 | 0 |

**Recordings short by more than 1%: 174.** Every one has a recorded count that is an exact multiple of 250, i.e. the
run stopped at a batch close:
- **B1 datasette, all 52**: 250 recorded (44) or 500 (8) of 2,422-2,849. They are 79.1-91.3% short.
- **B1 dask, 2**: cf5bf12850c3 and ba63b71b6ae6, 250 of 17,454 and 17,445 (98.7% short).
- **B1b sphinx, all 85**: 1,250 (23), 1,500 (59) or 1,750 (3) recorded. They are 11.6-24.6% short.
- **B3 sphinx, all 34 instances (84 cases)**: 1,500 (32) or 1,750 (2) recorded. They are 11.6-24.6% short.
- **B1b pylint-4339**: 1,250 of 1,295 (6.1% short).

The full list with ids and the missing test files is in `tm_recordings.json` ("short_over_1pct"). Not stored:
B1b pytest-dev__pytest-11125 (its row's testmon entry is "not installed"; no database). Track F's testmon recordings
were never kept: they were timing only, and their databases are removed after each block. There is no B3 testmon rerun
database (the rerun never ran).

**For the draft:** testmon's B1 rows for datasette (52 pairs) and two dask pairs, and its B1b and B3 rows for sphinx
(85 + 84 cases), were selected from recordings that cover only part of the suite. Tests with no record are selected by
testmon as new, so these rows show testmon selecting more, and spending more time, than a full recording would make it
(datasette: 98.8% median end-to-end share in TRACKF_E2E.md). Those figures are not testmon's behaviour on a complete
recording. Recomputing them needs new recordings. The size of the change is not computed here, so whether it moves
the draft by more than 0.5 points is open.
