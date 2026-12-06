# Held-out projects: B1 protocol results (Proviso v2.5.1)

Projects (frozen 2026-12-02, run in this order): networkx, boto3, packaging, urllib3, s3transfer, fsspec. Protocol as
B1: 50 pairs each, scenarios S and F, all six tools, the plain run's universe, Proviso v2.5.1 (6de5486) with the
visible-rule fields, the retry-once rule, testmon's collection errors stored. Harness: `research/v2/heldout_b1.py`;
lane: `heldout_lane.sh` (1 worker on CPUs 6, 7, 8, 10, 11, 4 recording processes, MemoryMax 3.5 GB) beside B1
sqlalchemy and B1 xarray, so every row carries a timing note and its times are not comparable with a project run
alone. Checks before each project: `CHECKS_<PROJECT>.md`. Rows: `b1/<project>/rows.w0.jsonl`. Results are added per
project as its run ends.

## Per-tool adjustments

| Project | Tool | Adjustment | Reason | Verified |
|---|---|---|---|---|
| packaging | testmon (its recording and selection runs only) | `-p legacypath -W ignore::pytest.PytestAssertRewriteWarning -m ""` added to testmon's pytest command (`heldout_b1.py` TESTMON_EXTRA: e68d8ea, 02b3efa; user, 2026-12-05) | (1) packaging's `pyproject.toml` disables pytest's legacypath plugin (`-p no:legacypath` in addopts); testmon 2.2.0 reads `config.rootdir`, which that plugin provides, and stops at start-up without it. Re-enabling the plugin makes pytest warn that `_pytest.legacypath` is already imported and cannot be rewritten (PytestAssertRewriteWarning), and packaging's `filterwarnings = ["error"]` turns that warning into a start-up error, so that warning is ignored. (2) packaging's addopts also has `-m "not property"` (property-based tests are opt-in), and testmon deactivates its selection whenever -m is used; the later empty `-m ""` overrides it for testmon's runs, so testmon also records and collects the 446 property tests, and its selection is cut to the plain run's tests (b1.py), which leave them out. No other tool's run changes. | Check pair 641a31f7efd7 (rank 4 of the check rows): testmon's recording run gives all 64,206 plain-run tests the plain run's outcome (0 differ, none missing; the 446 property tests run only there, all pass); its selection is active (status "select": true). On check pair 56402fd89388, testmon's selection with the adjustment keeps 8,736 tests (property tests included, before the cut to the plain run's tests) instead of all 64,207. |

## As-is observation: packaging with the project's own options (before the -m adjustment)

With only the legacypath adjustment (e68d8ea), on check pair 56402fd89388 (rank 3; a 9-line change to
`src/packaging/specifiers.py`): testmon's recording run gives all 64,206 tests the plain run's outcome (0 differ), but
its selection is deactivated by the project's own `-m "not property"` (testmon's message: "selection automatically
deactivated because -m was used"), so it keeps every collected test: all 64,206 selected in S and in F, although its
database links only 8,297 tests to the changed file. The harness ran testmon with -q, which hides that message, so the
row shows "all selected" with no reason; rows written from 2026-12-05 14:00Z record testmon's own status (b1.py
d626182). Of the six held-out projects only packaging has -m in its addopts.

## Network: networkx online, the others offline (2026-12-06, user)

networkx ran online. boto3, packaging, urllib3, s3transfer and fsspec run offline, in a network namespace with
loopback only (`heldout_b1.py`). Their rows carry `"network"`. boto3 runs in the selection probe's namespace; from
packaging on the namespace also resolves `localhost.` on loopback and drops packets to outside addresses instead of
having no route (corrected 2026-12-06, below).

Reason: boto3's suite takes 2,708 s online against 556 s offline, with identical outcomes. Each project was accepted on
its offline suite. This was decided before any tool's result on boto3 existed.

Criterion C4 ran each suite online and offline at the newest qualifying commit:
- networkx, boto3, packaging and s3transfer gave the same outcome for every test;
- urllib3: 32 tests that pass online skip themselves offline. Corrected 2026-12-06: the probe's namespace caused
  this (no name resolution for `localhost.`, no route for urllib3's timeout target), not a need for the outside
  network. In the namespace used from packaging on, urllib3's outcomes equal the online run's for every test
  (`NETNS2_VERIFY.md`).
- fsspec: 1 test passes online and fails offline (`test_async_cat_file_ranges`, an https fetch from S3). Corrected
  2026-12-06: its error is a DNS failure, which the probe missed (it read the last 2,000 characters of the error text
  only), so **fsspec fails C4 as written**. It stays: the list was locked on 2 Dec, before this was found, and no tool
  had run on fsspec (`SELECTION.md`, correction of 2026-12-06; `C4_RECHECK.md`). Every pooled number below is given
  with and without fsspec.

Tests that fail at a pair's parent offline, or are in files that fail to collect, or are skipped at set-up, are
outside the universe for every tool; their counts per project are in "Tests outside the universe at the parent"
below. A test that skips itself in its body (`pytest.skip()`) or is an expected failure is recorded as a passed call
by the outcomes plugin, as in B1, so it is inside the universe; those counts are given there too.

Before each offline project's timed run, `OFFLINE_CONFIRM_<PROJECT>.md` checks one pair: every tool ran to the end
offline. It also compares the plain run's failing tests with the probe's offline run (a pass condition when the
check pair is the probe's commit, as boto3's is). Details: `results/b1b/ENV_NOTES.md`,
section "Network".

<!-- results: generated by research/v2/heldout_report.py; do not edit below -->

## Results so far

Generated by `research/v2/heldout_report.py` from `results/heldout/b1/<project>/rows.w*.jsonl` with B1's report tables (`research/v2/b1.py report`). Every held-out row so far ran beside B1 sqlalchemy and B1 xarray (timing_note_beside), so its times, the end-to-end column included, are provisional.


### Tests outside the universe at the parent

Per pair, the plain run at the parent (offline for every project but networkx). Its failing tests and the tests in files that fail to collect are outside the universe for every tool, and so are the tests it skips at set-up (a skip marker or a skipping fixture: such a test has no outcome). A test that calls pytest.skip() in its own body, and an expected failure (xfail), are recorded by the outcomes plugin as passed calls, so they are **inside** the universe (as in B1). Median over the project's ok pairs (min-max).

| Project | Network | Ok pairs | Failing at the parent | Files failing to collect | Skipped at set-up (outside) | Skipped in the body (inside) | xfail (inside) |
|---|---|---|---|---|---|---|---|
| networkx | online | 50 | 0.0 (0-0) | 0.0 (0-0) | not recorded per pair; the probe's offline run at the newest qualifying commit skipped 1116 (phase not known) | not recorded | not recorded |

### Pooled over the held-out projects, with and without fsspec

Every pair of every held-out project together, per scenario and tool. fsspec fails criterion C4 as written (SELECTION.md, correction of 2026-12-06) and stays on the locked list, so every pooled number is given with and without it. fsspec has no rows yet: both sets are the same so far.

#### Scenario S (behaviour change)

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|
| all held-out projects | run_all | 1 | 50 | 0/1 | 0/1 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| all held-out projects | proviso | 1 | 50 | 0/1 | 0/1 | 0.0 | 0.0 | 97.4 | 0 | 0.7 / 4.2*, 0 > 100% |
| all held-out projects | traditional | 1 | 50 | 0/1 | 0/1 | 0.1 | 0.0 | 77.3 | 11 | 0.0 / 22.5*†, 0 > 100% |
| all held-out projects | testmon | 1 | 50 | 0/1 | 0/1 | 0.1 | 0.0 | 95.0 | 0 | 3.0 / 8.5*, 2 > 100% |
| all held-out projects | namerts | 1 | 50 | 0/1 | 0/1 | 0.0 | 0.0 | 98.7 | 0 | 5.4 / 7.4*, 1 > 100% |
| all held-out projects | tdad | 1 | 50 | 1/1 | 1/1 | 0.0 | 0.0 | 99.7 | 0 | 0.3 / 1.0*, 0 > 100% |
| all held-out projects | ekstap | 1 | 50 | 0/1 | 0/1 | 0.0 | 0.0 | 78.0 | 0 | 4.1 / 25.5*, 11 > 100% |
| without fsspec | run_all | 1 | 50 | 0/1 | 0/1 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| without fsspec | proviso | 1 | 50 | 0/1 | 0/1 | 0.0 | 0.0 | 97.4 | 0 | 0.7 / 4.2*, 0 > 100% |
| without fsspec | traditional | 1 | 50 | 0/1 | 0/1 | 0.1 | 0.0 | 77.3 | 11 | 0.0 / 22.5*†, 0 > 100% |
| without fsspec | testmon | 1 | 50 | 0/1 | 0/1 | 0.1 | 0.0 | 95.0 | 0 | 3.0 / 8.5*, 2 > 100% |
| without fsspec | namerts | 1 | 50 | 0/1 | 0/1 | 0.0 | 0.0 | 98.7 | 0 | 5.4 / 7.4*, 1 > 100% |
| without fsspec | tdad | 1 | 50 | 1/1 | 1/1 | 0.0 | 0.0 | 99.7 | 0 | 0.3 / 1.0*, 0 > 100% |
| without fsspec | ekstap | 1 | 50 | 0/1 | 0/1 | 0.0 | 0.0 | 78.0 | 0 | 4.1 / 25.5*, 11 > 100% |

#### Scenario F (full commit)

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|
| all held-out projects | run_all | 1 | 50 | 0/0 | 0/0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| all held-out projects | proviso | 1 | 50 | 0/0 | 0/0 | 0.0 | 0.0 | 95.4 | 0 | 0.9 / 6.5*, 1 > 100% |
| all held-out projects | traditional | 1 | 50 | 0/0 | 0/0 | 0.2 | 0.0 | 75.3 | 11 | 0.0 / 24.7*†, 0 > 100% |
| all held-out projects | testmon | 1 | 50 | 0/0 | 0/0 | 0.1 | 0.0 | 93.0 | 0 | 3.0 / 10.8*, 3 > 100% |
| all held-out projects | namerts | 1 | 50 | 0/0 | 0/0 | 0.0 | 0.0 | 98.5 | 0 | 5.6 / 8.2*, 1 > 100% |
| all held-out projects | tdad | 1 | 50 | 0/0 | 0/0 | 0.0 | 0.0 | 99.6 | 0 | 0.3 / 1.5*, 0 > 100% |
| all held-out projects | ekstap | 1 | 50 | 0/0 | 0/0 | 0.0 | 0.0 | 75.9 | 0 | 4.7 / 28.0*, 12 > 100% |
| without fsspec | run_all | 1 | 50 | 0/0 | 0/0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| without fsspec | proviso | 1 | 50 | 0/0 | 0/0 | 0.0 | 0.0 | 95.4 | 0 | 0.9 / 6.5*, 1 > 100% |
| without fsspec | traditional | 1 | 50 | 0/0 | 0/0 | 0.2 | 0.0 | 75.3 | 11 | 0.0 / 24.7*†, 0 > 100% |
| without fsspec | testmon | 1 | 50 | 0/0 | 0/0 | 0.1 | 0.0 | 93.0 | 0 | 3.0 / 10.8*, 3 > 100% |
| without fsspec | namerts | 1 | 50 | 0/0 | 0/0 | 0.0 | 0.0 | 98.5 | 0 | 5.6 / 8.2*, 1 > 100% |
| without fsspec | tdad | 1 | 50 | 0/0 | 0/0 | 0.0 | 0.0 | 99.6 | 0 | 0.3 / 1.5*, 0 > 100% |
| without fsspec | ekstap | 1 | 50 | 0/0 | 0/0 | 0.0 | 0.0 | 75.9 | 0 | 4.7 / 28.0*, 12 > 100% |

### networkx

Proviso: proviso-v2.5.1 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['bc28680de34d67d3'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

#### Scenario S (behaviour change): 50 pairs, 1 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Visible rule (pairs / tests) | Visible, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/1 | 0/1 | 0 / 0 | 0 / 0 | 0 / 0 | 25/49 | 1.0 | 0.0 | 0.0 | 78.0 | 0 | 4.1 / 25.5*, 11 > 100% |
| namerts (provisional) | 50 | 0/1 | 0/1 | 0 / 0 | 0 / 0 | 0 / 0 | 22/49 | 8.5 | 0.0 | 0.0 | 98.7 | 0 | 5.4 / 7.4*, 1 > 100% |
| proviso | 50 | 0/1 | 0/1 | 0 / 0 | 0 / 0 | 0 / 0 | 36/49 | 0.0 | 0.0 | 0.0 | 97.4 | 0 | 0.7 / 4.2*, 0 > 100% |
| run_all | 50 | 0/1 | 0/1 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 1/1 | 1/1 | 1 / 1 | 1 / 1 | 1 / 1 | 27/49 | 7.5 | 0.0 | 0.0 | 99.7 | 0 | 0.3 / 1.0*, 0 > 100% |
| testmon | 50 | 0/1 | 0/1 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 0.1 | 0.0 | 95.0 | 0 | 3.0 / 8.5*, 2 > 100% |
| traditional | 50 | 0/1 | 0/1 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 0.1 | 0.0 | 77.3 | 11 | 0.0 / 22.5*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Scenario F (full commit): 50 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Visible rule (pairs / tests) | Visible, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 30/49 | 0.0 | 0.0 | 0.0 | 75.9 | 0 | 4.7 / 28.0*, 12 > 100% |
| namerts (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 27/49 | 5.5 | 0.0 | 0.0 | 98.5 | 0 | 5.6 / 8.2*, 1 > 100% |
| proviso | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 37/49 | 0.0 | 0.0 | 0.0 | 95.4 | 0 | 0.9 / 6.5*, 1 > 100% |
| run_all | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 32/49 | 4.5 | 0.0 | 0.0 | 99.6 | 0 | 0.3 / 1.5*, 0 > 100% |
| testmon | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 0.1 | 0.0 | 93.0 | 0 | 3.0 / 10.8*, 3 > 100% |
| traditional | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/49 | 0.0 | 0.2 | 0.0 | 75.3 | 11 | 0.0 / 24.7*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 66.2 | 96.4 | 0.4 / 0.3 | 229.2 | 107.2 | 1.5 |

### End-to-end column

End-to-end % = (selection time + test time of the selected tests) / test time of the universe, per pair; median / mean over the pairs, and how many exceed 100% (results/END_TO_END.md, research/v2/end_to_end.py). Test times are the call phase of each test in P's plain run; ValueRTS's selection time here is its warm call (END_TO_END.md also gives its cold call per change and with the per-base part). * some pairs' times were taken on the side slice or beside other timed work (provisional); † no selection time of its own (test time only); ‡ ValueRTS's selection time from the main-slice gap run (3 pairs); § from the main-slice TOOL_COST run (one pair).
