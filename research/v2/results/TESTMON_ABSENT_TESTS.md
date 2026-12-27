# testmon and tests without a record in its database (user item 1, 24 Dec)

Written 2026-12-24 by Claude (helper) for the user. **Stored data only**: no tool, test or testmon was run, no row or
recording was changed, databases were opened read-only, no B1c row was read. Script: `research/v2/testmon_absent.py`
(committed before its output). Output: `results/TESTMON_ABSENT_TESTS.json` (per case and per group). The 174 short
recordings are taken as listed in `results/papercheck1224/tm_recordings.json` ("short_over_1pct",
papercheck1224_tmcheck.py), not re-derived; the cases are that script's `counted()` (1,414 counted cases of B1, B1b,
B3, held-out). The 174 recordings carry **224 cases** (B1 datasette 52, B1 dask 2, B1b sphinx 85, B1b pylint-4339 1,
B3 sphinx 84 cases on 34 instances).

## Answer

**A test with no record is selected: testmon treats it as new or affected and runs it. There is one exception. If the
test is not in the database at all and its test file is "stable" in testmon's sense (the file has other tests in the
database, none of them affected and none failed), testmon skips collecting the whole file, so the test is not run.**

The stored data shows this in every case that has a selection by name (222 of the 224 short cases):
- **Listed but not recorded** (a row in `test_execution` with no duration, i.e. a batch never written): **191,983 of
  191,983 selected**.
- **Not in the database at all**: 15,012 of 15,851 selected. The 839 left out (45 cases, B1b and B3 sphinx) are all in
  test files that were not collected, which is the exception above.

This is why the short recordings were scored the way they were. Their misses can only come from tests that do have a
record: across the short cases, 0 missed tests (under either rule) have no record.

## From the source (pytest-testmon 2.2.0, ~/proviso-work/venv/lib/python3.12/site-packages/testmon)

How the harness reaches testmon:
- Recording: `pipeline.testmon()` runs `pytest --testmon`.
- Selection: `pipeline.testmon_select()` runs `pytest --co --testmon -p collected`. `plug/collected.py` writes
  `session.items` after testmon's deselection, so the stored selection is exactly what testmon left.

What testmon does:
1. **Deselection works by listing tests to drop.** `pytest_testmon.py:515-530` (`TestmonSelect.__init__`) builds:
   - `deselected_tests` = `stable_test_names` minus the tests that failed;
   - `deselected_files` = `stable_files` minus the files with a failed test.

   `testmon_core.py:371-372` (`determine_stable`) defines them: `stable_test_names = all_tests - unstable_test_names`,
   where `all_tests` is every `test_execution` row (`db.py:580`, `all_test_executions`).

   `pytest_collection_modifyitems` (`pytest_testmon.py:539-556`) drops an item only if
   `item.nodeid in self.deselected_tests` (line 545). Everything else is kept. **So a collected test with no
   `test_execution` row is never deselected: it is selected as new.**
2. **The exception: stable files are not collected.** `pytest_ignore_collect` (`pytest_testmon.py:532-536`) returns
   True for any file in `deselected_files`. Tests in such a file are never collected, including tests that are not in
   the database. A file with no test in the database at all is not in `all_files`, so it is collected.
3. **A listed test with no record is always affected.** At the start of a run, `sync_db_fs_tests`
   (`testmon_core.py:321-344`) writes a row for every collected test not yet in the database:
   - its duration is null;
   - its dependency is its own test file, with `fsha` None and a single checksum of the string `"0match"` (line 330).

   A run that stops before that test's batch of 250 (`TEST_BATCH_SIZE`, `testmon_core.py:43`) is written keeps that
   placeholder. At selection:
   - `_fetch_unknown_files_from_one_v` returns every file with `f.fsha IS NULL` (`db.py:486`);
   - `determine_tests` (`db.py:496-559`) checks each test's stored checksums against the file's current method
     checksums (`check_fingerprint_db`, `db.py:39-46`, called at line 541);
   - the `"0match"` checksum is not a checksum of any code block, so the check fails;
   - the test is "affected", and both it and its file become unstable (`testmon_core.py:366-369`).

   So it is selected, and its file is collected.
4. The listing at the start happens only when `not session.testsfailed` (`pytest_testmon.py:381-386`). After a
   collection error (the harness runs with `--continue-on-collection-errors`), testmon does not list tests at start.
   Unwritten tests are then absent rather than listed. That is likely why the sphinx recordings show both kinds; this
   was not checked against their recording logs.

## From stored data

Definitions, per case:
- **unrecorded**: tests listed in the database but with no duration, that are also in the parent's plain run (P) and
  have an outcome at the child (C).
- **absent**: tests in C that are not in the database at all.
- **selection**: the row's stored testmon selection (its `selections` file, key `testmon` plus
  `testmon_always_added`). Every analysed case had one.
- **left out because the file was not collected**: no test of that file is in the selection (testmon's
  `pytest_ignore_collect`), or the file had a collection error. Every test left out was of the first kind. There were
  0 cases of a test whose file was collected but which was still deselected.

| Group | cases (by name) | unrecorded: selected / all | absent: selected / all | absent left out: file not collected | missed tests with no record (visible + original) |
|---|---|---|---|---|---|
| B1 datasette, short | 52 | 123,760 / 123,760 | 1 / 1 | 0 | 0 |
| B1 dask, short | 2 | 34,429 / 34,429 | 0 / 0 | 0 | 0 |
| B1b sphinx, short | 85 | 14,994 / 14,994 | 10,792 / 11,163 | 371 (22 cases) | 0 |
| B1b pylint-4339, short | 1 | 0 / 0 | 79 / 79 | 0 | 0 |
| B3 sphinx, short | 82 (2 have no selection) | 18,800 / 18,800 | 4,140 / 4,608 | 468 (23 cases) | 0 |
| **All short** | **222** | **191,983 / 191,983** | **15,012 / 15,851** | **839 (45 cases)** | **0** |
| All other counted cases | 1,158 | none | 1,932 / 1,939 | 7 (held-out boto3 1, s3transfer 6: new `test_changelog.py` parameters in an unchanged file) | 0 |

The absent tests in the other cases are mostly pygments (1,675) and sqlalchemy (256), all selected.

**What a short recording does to testmon's figures.** Every test without a record is selected, so testmon cannot miss
a test that lacks a record. The selection and its time share are inflated by the unrecorded part of the suite.

## Selected share and complete cases: the short recordings against testmon's other rows

Definitions:
- **Selected share**: the row's testmon `selected` / the row's `universe`.
- **Time share**: the row's testmon `time_share`.
- **Complete case**: the row's testmon `missed_visible` is empty (visible rule, main); `missed` is empty (original rule,
  beside).
- **Recorded part**: the share testmon selects among the plain-run tests it does have a record of. It is descriptive
  only. It is **not** an estimate of what a complete recording would select, because a complete recording changes which
  tests have a record.

Rows whose testmon entry is an error are left out (no selection):
- B3 sphinx-10757 (one case) and sphinx-9602 (one case): both in the short set; the submission breaks the import of
  sphinx.
- 31 other B3 cases.
- B1b pytest-11125.

| Group | n | Selected share mean / median | Time share mean / median | Complete, visible (original) | Recorded part, median |
|---|---|---|---|---|---|
| **B1 datasette, short** | 52 | **0.943 / 0.926** | 0.936 / 0.937 | 52/52 (51/52) | 0.300 |
| B1 datasette, other | 0 | (none: all 52 datasette recordings are short) | | | |
| **B1 dask, short** | 2 | **0.998 / 0.998** | 1.000 / 1.000 | 2/2 (2/2) | 0.883 |
| B1 dask, other | 48 | 0.343 / 0.093 | 0.401 / 0.105 | 48/48 (48/48) | 0.096 |
| B1 other projects (all complete) | 506 | 0.254 / 0.083 | 0.336 / 0.168 | 494/506 (484/506) | 0.241 |
| B1 sphinx (complete; another benchmark's sphinx) | 50 | median 0.112 | median 0.191 | 46/50 (43/50) | 0.115 |
| **B1b sphinx, short** | 85 | **0.480 / 0.363** | 0.577 / 0.483 | 85/85 (85/85) | 0.434 |
| B1b sphinx, other | 0 | (none: all 85 are short) | | | |
| **B1b pylint-4339, short** | 1 | 0.122 | 0.176 | 1/1 (1/1) | 1.000 |
| B1b pylint, other | 20 | 0.347 / 0.420 | 0.509 / 0.714 | 19/20 (14/20) | 1.000 |
| B1b other projects | 77 | 0.204 / 0.043 | 0.325 / 0.102 | 75/77 (74/77) | 1.000 |
| **B3 sphinx, short** | 82 of 84 | **0.466 / 0.401** | 0.563 / 0.460 | 72/82 (71/82) | 0.260 |
| B3 sphinx, other | 0 | (none: all 34 instances are short) | | | |
| B3 other projects | 207 | 0.169 / 0.042 | 0.296 / 0.043 | 159/207 (153/207) | 0.096 |
| held-out (all complete) | 300 | 0.137 / 0.054 | 0.270 / 0.038 | 300/300 (298/300) | 0.072 |
| **All short** | 222 of 224 | **0.586 / 0.794** | 0.658 / 0.803 | **212/222 (210/222)** | 0.375 |
| All other | 1,158 | 0.211 / 0.072 | 0.317 / 0.101 | 1,095/1,158 (1,071/1,158) | 0.127 |

What the table shows:
- On the short recordings, testmon selects far more:
  - median selected share 0.79 against 0.07 on its other rows;
  - datasette 0.93;
  - the two dask pairs 0.998, against 0.09 on dask's other 48;
  - sphinx 0.36-0.40, against 0.11 on B1's (complete) sphinx.
- On the short recordings, it is complete more often: 212/222 = 95.5% visible (210/222 original), against 1,095/1,158 =
  94.6% (1,071/1,158) on its other rows.
- The 10 incomplete short cases are all B3 sphinx. All of their misses are tests with a record.
- For datasette, B1b sphinx and B3 sphinx, the project has no rows from a complete recording in that benchmark. The
  only within-benchmark comparison is with other projects. B1's sphinx (50 complete recordings, a different set of
  sphinx versions) is the nearest same-project reference.
- Recomputing testmon's figures on complete recordings needs the re-recordings of item 3. Nothing here estimates them,
  and no paper statistic was recomputed.

## Not established

- testmon was not run, so the decision rule rests on reading its source plus the stored selections. The stored
  selections match the rule in all 1,380 cases with a selection, with 0 counter-examples.
- Item 4 of the source section (why the sphinx recordings have absent rather than listed tests) was not checked
  against their recording logs.
- For one B3 sphinx short case, the child's A_outcomes.json is missing. There, C = P was used.
- The 2 short B3 sphinx cases whose testmon entry is an error are not in the shares or complete counts above.
