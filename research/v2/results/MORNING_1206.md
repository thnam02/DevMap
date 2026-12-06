# Morning report, 2026-12-06 (night of 2026-12-05/06; written 23:50Z)

Times are UTC (local = UTC+7). The night ran from about 19:20Z to 23:45Z. There was no restart: WSL has been up
since 17:29Z. The memory guards made no pause, so the side lane was not dropped. The tool stayed frozen at v2.5.1,
with no change under src/.

## a. Rows per project and end estimates

| Lane | Project | ok rows at 19:15Z | ok rows at 23:31Z | Of | Estimated end |
|---|---|---|---|---|---|
| B1 main (CPUs 0-5) | sqlalchemy | 14 | 16 | 50 | about 19 h left (progress.json): around 2026-12-06 19:00Z |
| B1 beside (CPU 9) | xarray | 17 | 21 | 50 | about 12 h left: around 2026-12-06 12:00Z |
| held-out | networkx | 28 | 49 (pair 50 running) | 50 | about 23:55Z; then the isolation self-test |
| held-out | boto3, packaging, urllib3, s3transfer, fsspec | 0 | 0 | — | not estimable until the self-test gives NameRTS's pool size |

- **sqlalchemy:** one automatic relaunch at 19:48Z. After row 15, the worker's RSS was 10.8 GB, above the 9 GB
  limit. The lane stopped it at the pair boundary and started a fresh worker. This is the existing sqla_lane rule; no
  row was lost.
- **The py314 rule is in effect.** Pair 16 (7b95e267c867) is the first written with it. Both tools' lists left out
  `test/orm/test_tstring_py314.py` and `test/sql/test_tstrings_py314.py` (probe 0.7-1.4 s). Both tools ran:
  - NameRTS: its set-up ran sqlalchemy's suite to the end (26,947 passed, 20 min). It selected 0 of 224 files and
    missed 0.
  - EkstaP selected 224 of 224 files (27,760 tests) and missed 0.
  - Pair 17 (ebce1a5165cd) has the same two files left out.

## b. ValueRTS misses

There was none overnight, on any lane. misswatch's list of seen misses has not changed since 17:48Z, and no
`HELDOUT MISS` was logged.

## c. NameRTS verification: every NameRTS miss against NameRTS's published selection

From `results/NAMERTS_VERIFICATION.md`, section 3 (one-process runs; nothing changed overnight). It lists 61 misses
in the stored rows.

| Scenario | Misses | Published selection has the file | Not in the published selection |
|---|---|---|---|
| F (full commit: the published setting) | 34 | 1: **from our setup** (sympy 8fcd3ac17435, `sympy/testing/tests/test_code_quality.py::test_files`; our `NAMERTS_SCOPE` leaves out `sympy/testing`, while the published run selects every file) | 33: **the published tool misses them too** (31 are loguru's `tests/typesafety/test_logger.yml`, a YAML test NameRTS does not handle) |
| S (source change only; never published) | 27 | 22: selected on the full commit, by ours and the published alike, but not from the source change alone. This is NameRTS's own behaviour. (loguru `test_pickling.py` 17, pvlib 2, seaborn 2, sympy 1) | 5: not selected on the full commit either |

- dask, pylint and xarray (17 rows) have no NameRTS miss.
- Equal selections in scenario F:

  | Project | NameRTS | EkstaP |
  |---|---|---|
  | seaborn | 50/50 | 50/50 |
  | pvlib | 49/50 | 49/50 |
  | loguru | 48/50 | 50/50 |
  | pylint | 47/50 | 50/50 |
  | sympy | 39/50 | 50/50 |
  | xarray | 11/17 | 17/17 |
  | sphinx | 25/50 | 50/50 |
  | dask | 18/48 | 49/49 |

- EkstaP is verified everywhere except pvlib.
- NameRTS is provisional everywhere, and every report says so. Its rule needs isolated runs, and the isolation pilot
  below did not produce any.

## d. dask and pvlib reruns; isolation pilot

**Main finding: the side lane's 2 GB cap is too small for NameRTS's set-up on most projects.** In every dask pair,
and in nearly every pilot run, the kernel killed NameRTS's own instrumented pytest run partway through for memory.
None of these results can be used.

### dask, NameRTS with its own registry keywords `{"register"}` (one process): not valid; not applied

- It stopped at 19:41Z after 27 of 46 pairs, when its main process was killed for memory at the 2 GB cap.
- In each of those 27 pairs, NameRTS's set-up pytest was killed for memory before it finished.
  - 24 kills in the kernel log, each about 1.3 GB RSS, at the end of each set-up.
  - Each set-up log stops right after `xargs -a tests_to_run.txt pytest`, with no pytest summary.
  - The set-up took 135-230 s, against 1,189 s for the same pair's one-process as-is check, which had no kill and
    reproduced the stored row.
- So every pair's dependency map is truncated, and its selections (stored in
  `results/b1/dask/namerts_kwregister.json`) are not valid.
- The harness did not flag this. `b1.tool_run_interrupted` detects only collection errors, not a run killed for
  memory.
- Nothing was applied: dask's rows are unchanged. `nrchain_f.done` is set, so boot resume does not restart it.

### pvlib, NameRTS with its own instrumentation blacklist (`spa.py` not instrumented): valid; not applied

- It ran all 50 pairs with no process killed for memory. The as-is check reproduced the stored row.
- Against the stored rows: 49 of 50 pairs give identical selections in S and F, and the same misses (S 3, F 0).
- The exception is 62535f8cf5cc, where the blacklist selects more: S 8 → 15 tests, F 58 → 65 tests (F: 3 files).
  On that commit our as-is run equalled NameRTS's published selection (2 files). With NameRTS's own blacklist, it
  no longer does.
- Not applied: see question 2.

### Isolation pilot (`pytest -n 2 --dist=isolation`, side lane at 1 CPU and 2 GB): no usable result

| Project | What happened |
|---|---|
| loguru, seaborn, sphinx, sympy, datasette, pygments, sqlglot, B1b sphinx | Isolated set-up failed ("NameRTS init failed"): 1-5 processes killed for memory per pair |
| dask, sqlalchemy | Job ended in its first pair (exit 255; a 2.1 GB process killed for sqlalchemy) |
| pvlib (5 pairs), xarray (2 pairs) | Finished, but with 2-16 processes killed for memory per pair, so not trusted. Taken at face value: pvlib's misses are unchanged except one pair in S (0 → 4); xarray's misses are unchanged. |
| pylint | Not run: NameRTS's own configuration runs it without isolation, as ours did |

- The as-is checks on the same lane reproduced the stored rows, except sqlglot (499/517 selected).
- So the one-process set-up fits in 2 GB, and the isolated set-up does not. The pilot gives no isolation
  multiplier *k*.
- `results/NAMERTS_ISOLATION.md` is generated as-is.

## e. Stopped, skipped or needing a decision

1. **Where should the dask keyword rerun and the isolation pilot run again?** Both need more than the side lane's
   2 GB. Options:
   - on the main slice after sqlalchemy and xarray finish (about 19 h from now);
   - now on the side lane with a higher cap, e.g. 4 GB.
   I have not changed the side lane's limits.
2. **pvlib blacklist: apply it to the stored rows?** The as-is check reproduced, and the condition you set is met.
   But on 62535f8cf5cc the blacklist moves our selection away from NameRTS's published one. I held the apply until
   you decide.
3. **Harness fix, research/ only, one commit each.** I plan to make `namerts_setting_rerun.py`, `b1_tool_rerun.py` and
   `b1.tool_run_interrupted` detect a tool run killed for memory. They would record it as "did not run (killed for
   memory)", not store a result. This matters before sqlalchemy's queued NameRTS/EkstaP rerun (unit cap 4 GB; a
   2.1 GB NameRTS process was killed in the pilot). I will do this unless you say no.
4. **Held-out self-test (next, after networkx's 50th pair).** It runs NameRTS isolated at `-n 2` and `-n 4` in the
   held-out lane's 3.5 GB. Going by the pilot, it may fail for memory. If it does, the lane stops before boto3
   (`HELDOUT STOP`) and waits for you, as you set.
5. **Recorded for the side-lane log (`main_overlap.json`):**
   - the read-only verification run, 18:55-19:17Z;
   - the dask window, closed at 19:41:44Z with its cause.

## Addendum, 00:00Z: held-out lane stopped (HELDOUT STOP), waiting for you

- networkx finished with 50 ok rows at 23:43Z.
- The NameRTS isolation self-test then ran on one networkx pair, in the held-out lane's limits (MemoryMax 3.5 GB):
  - One process: reproduced the stored row; peak 521 MB.
  - `-n 2 --dist=isolation` and `-n 4 --dist=isolation`: each unit was killed for memory at 3.5 GB within about
    1.5 minutes, and neither left a result. The kernel log shows three python processes killed.
- So the lane stopped before boto3, as you set. No project was skipped.
- `results/heldout/NAMERTS_ISOLATION_SELFTEST.md` has the result. Its report step had crashed on the missing
  isolated results; the fix is in its own commit (`nr_iso_selftest.py`).
- **Question 6:** how should boto3 and the later held-out projects run NameRTS? Options:
  - in one process, like networkx and every stored run (marked `namerts_mode: one process`);
  - in isolation with more memory than the lane's 3.5 GB;
  - wait until the isolation question (question 1) is settled.

## Addendum, 03:10Z: your answers, what was done

- **Held-out (answers 6 and 4).** The lane resumed at 02:17Z from boto3, beside sqlalchemy and xarray as before.
  NameRTS runs in one process, as on networkx; each such row's `namerts_mode` says "one process, provisional", with the
  reason. Set by `overnight/heldout-nr-oneprocess`; the self-test gate is off while that file exists. Other tools are
  unchanged. NameRTS on the held-out projects is redone in isolation with the full rerun.
- **Isolation measurement, pilot and dask keyword rerun (answer 1): queued, not started.** `nriso_main.sh` runs at
  the start of after_sqla3.sh's held-out step: after sqlalchemy, dask's 3 pairs, xarray's rest and the main-slice
  TOOL_COST, and before the held-out lane resumes alone.
  - It holds `main_rerun.lock` throughout, so sqlalchemy's tool rerun waits. Its window goes into `main_overlap.json`.
  - Each run is its own unit: MemoryMax 16 GB, no swap, 12 CPUs, nice 10.
  - Only the B1b redo may run at that time, on the side slice (1 CPU, nice 19). The driver logs whatever is active.
  - Step 1, measure: on one pair per project (its first ok pair), NameRTS's set-up at n = 1 (the time base on the
    same lane), 2, 4 and 8. It records peak memory, time and kills for memory. A larger n is skipped once a smaller
    one fails. Output: `NAMERTS_ISOMEASURE.md`, with the multiplier and the largest n that fits in 16 GB.
  - Step 2, pilot: the pilot pairs at the largest n that completed, then B1b sphinx. Output:
    `NAMERTS_ISOLATION_MAIN.md`.
  - Step 3, dask keyword rerun: one process. The invalid side-lane file is moved aside first.
  - Then the held-out lane goes on. The full rerun waits for you; "NRISO MAIN" lines in overnight.log mark each step.
  - Time: the stored one-process set-ups of these 11 pairs sum to about 65 minutes. The isolated runs will take a
    multiple of that, so the measurement probably needs several hours. The pilot and the dask rerun come after it;
    dask's 46 pairs in one process take about 15 h.
- **pvlib (answer 2).** Not applied; recorded in TOOL_ADJUSTMENTS.md. The standard is the published selection.
- **Kills for memory (answer 3).**
  - Harness: `b1.tool_run_interrupted` now returns "did not run (killed for memory) …" for a NameRTS or EkstaP set-up
    with no pytest summary when the kernel log shows a kill in the unit. testmon's recording does the same. The
    reruns compare this status.
  - Audit: `TOOL_SETUP_AUDIT.md`, over all 866 stored rows of B1, B1b and held-out. **No set-up was cut short by
    memory.**
  - Invalid until rerun, for other reasons:
    - B1b pytest EkstaP, 7 rows: pytest never started (`No module named '_pytest._version'`).
    - B1b sphinx testmon, 38 rows: the recording stops partway.
- **Sympy scope (new item): your premise did not hold, so nothing was changed.** On B1 NAMERTS_SCOPE is the whole
  `sympy` package. On 8fcd3ac17435 NameRTS's own log lists all 612 test files, sympy/testing included. The narrower
  scopes belong to the old pipeline runs. The verification report and TOOL_ADJUSTMENTS.md were corrected, not the
  scope. Our 429 tests against the published 612 remain unexplained.
- **The 27 scenario-S lines (new item).** Section 3b of NAMERTS_VERIFICATION.md has one line per miss.
  - 22 selected only on the full commit:
    - 21 are test files changed in the commit (loguru 17, pvlib 2, seaborn 2);
    - the sympy one is not S-only, since S = F there.
  - 5 not selected on the full commit either:
    - 2 are test files deleted with their module (pvlib test_psm3.py, seaborn test_decorators.py);
    - 3 are sphinx's order-dependent test_import_native_module_stubs.
  - EkstaP selects the file in S in all 27.

### Questions

7. **B1b pytest EkstaP (7 rows).** In the repo tree, `src/_pytest` shadows the installed pytest, so the set-up never
   ran. How should the harness fix this? Options: install the tree in its venv first, or run with the tree's `src` on
   the path. Or leave the 7 rows invalid?
8. **B1b sphinx testmon (38 rows).** The recording stops after 1,250 or 1,500 tests. Should they be rerun on the side
   lane, one instance at a time, after the B1b redo?
9. **Order.** The measurement, the pilot and the dask rerun come before the held-out lane resumes alone, so they delay
   it. The dask rerun alone takes about 15 h. Keep this order, or run the dask rerun after the held-out lane?
10. **sqlalchemy's queued tool rerun** sizes its isolation pool from a 3 GB budget, and that may be killed for memory.
    It now records such a run as "did not run". Should it wait for the measurement's numbers instead?
