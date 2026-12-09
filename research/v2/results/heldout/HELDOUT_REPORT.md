# Held-out projects: B1 protocol results (Proviso v2.5.1)

**Scoring:** the visible rule is the main scoring (`missed_visible`: a test file that fails to import or collect counts as caught when the tool's own run of its selection shows the error; results/SCORING_VISIBLE.md); the original rule (`missed`: caught only when a test of that file in the universe is selected) is shown beside it. An entry without `missed_visible` is scored by `missed`.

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
| boto3 | NETNS | 50 | 89.0 (89-89) | 0.0 (0-0) | not recorded per pair; the probe's offline run at the newest qualifying commit skipped 23 (phase not known) | not recorded | not recorded |
| packaging | NETNS2 | 50 | 0.0 (0-0) | 0.0 (0-0) | 1.0 (1-1) | 2.0 (2-2) | 0.0 (0-0) |
| urllib3 | NETNS2 | 50 | 1.0 (0-2) | 0.0 (0-0) | 573.0 (547-576) | 35.0 (32-35) | 2.0 (2-2) |
| s3transfer | NETNS2 | 50 | 45.0 (45-57) | 0.0 (0-0) | 12.0 (12-16) | 60.0 (57-65) | 0.0 (0-0) |
| fsspec | NETNS2 | 50 | 1.0 (1-1) | 0.0 (0-0) | 156.0 (140-156) | 72.0 (72-72) | 2.0 (2-2) |

### Pooled over the held-out projects, with and without fsspec

Every pair of every held-out project together, per scenario and tool. fsspec fails criterion C4 as written (SELECTION.md, correction of 2026-12-06) and stays on the locked list, so every pooled number is given with and without it.

Each table is given three ways (2026-12-07, user):
- **all pairs**, as above;
- **without the pairs whose code does not change**: a pair is dropped when, by the rule of "What the held-out commits change" (`commit_changes.json`), none of its files is real source. Dropped: boto3 49 of 50 (48 with version bump, changelog; 1 with CI/build config (238d6ecf8284); 49 of them have a row now); networkx 5 of 50 (1 with docs, CI/build config (141985b49f66); 2 with version bump (b69beb2c4f6e, fee1ebc14f48); 1 with version bump, changelog, docs (49ca2290b80c); 1 with version bump, changelog (4106c33b2ad8); 5 of them have a row now). Projects not classified there (packaging, urllib3, s3transfer, fsspec) keep every pair;
- **docstring/comment-only pairs**: only the pairs whose real-source files all change docstrings or comments only (the module's AST without docstrings is the same), networkx 15. These pairs are in the first two variants too.

#### Scenario S (behaviour change)

All pairs:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Original rule (pairs / tests) | Median % tests | % time (median / mean) | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all held-out projects | run_all | 6 | 300 | 0/17 | 0/90 | 0 / 0 | 100.0 | 100.0 / 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| all held-out projects | proviso | 6 | 300 | 0/17 | 0/90 | 0 / 0 | 0.9 | 1.4 / 11.4 | 87.9 | 2 | 6.2 / 20.5*, 7 > 100% |
| all held-out projects | traditional | 6 | 300 | 0/17 | 0/90 | 0 / 0 | 100.0 | 100.0 / 56.0 | 42.8 | 156 | 100.0 / 56.0*†, 0 > 100% |
| all held-out projects | testmon | 6 | 300 | 0/17 | 0/90 | 2 / 3 | 5.4 | 3.8 / 27.0 | 83.3 | 0 | 17.8 / 57.6*, 33 > 100% |
| all held-out projects | namerts | 6 | 300 | 0/17 | 0/90 | 0 / 0 | 0.0 | 0.0 / 14.3 | 91.1 | 0 | 6.8 / 21.7*, 8 > 100% |
| all held-out projects | tdad | 6 | 300 | 15/17 | 70/90 | 15 / 70 | 0.6 | 0.1 / 2.5 | 94.6 | 0 | 1.4 / 4.3*, 0 > 100% |
| all held-out projects | ekstap | 6 | 299 | 0/17 | 0/90 | 0 / 0 | 100.0 | 100.0 / 74.3 | 25.9 | 0 | 101.8 / 79.8*, 217 > 100% |
| without fsspec | run_all | 5 | 250 | 0/16 | 0/85 | 0 / 0 | 100.0 | 100.0 / 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| without fsspec | proviso | 5 | 250 | 0/16 | 0/85 | 0 / 0 | 0.0 | 0.0 / 11.0 | 88.8 | 2 | 2.0 / 21.7*, 7 > 100% |
| without fsspec | traditional | 5 | 250 | 0/16 | 0/85 | 0 / 0 | 100.0 | 100.0 / 60.6 | 38.7 | 143 | 100.0 / 60.6*†, 0 > 100% |
| without fsspec | testmon | 5 | 250 | 0/16 | 0/85 | 2 / 3 | 8.1 | 8.4 / 30.9 | 82.7 | 0 | 26.2 / 66.8*, 32 > 100% |
| without fsspec | namerts | 5 | 250 | 0/16 | 0/85 | 0 / 0 | 0.0 | 0.0 / 14.0 | 90.8 | 0 | 6.8 / 21.9*, 8 > 100% |
| without fsspec | tdad | 5 | 250 | 14/16 | 65/85 | 14 / 65 | 0.1 | 0.0 / 2.1 | 95.0 | 0 | 1.2 / 4.0*, 0 > 100% |
| without fsspec | ekstap | 5 | 249 | 0/16 | 0/85 | 0 / 0 | 100.0 | 100.0 / 73.0 | 26.8 | 0 | 102.2 / 79.0*, 177 > 100% |

Without the pairs whose code does not change:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Original rule (pairs / tests) | Median % tests | % time (median / mean) | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all held-out projects | run_all | 6 | 246 | 0/17 | 0/90 | 0 / 0 | 100.0 | 100.0 / 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| all held-out projects | proviso | 6 | 246 | 0/17 | 0/90 | 0 / 0 | 2.0 | 5.6 / 13.8 | 85.3 | 2 | 7.5 / 25.0*, 7 > 100% |
| all held-out projects | traditional | 6 | 246 | 0/17 | 0/90 | 0 / 0 | 9.2 | 20.1 / 47.1 | 51.4 | 104 | 20.1 / 47.1*†, 0 > 100% |
| all held-out projects | testmon | 6 | 246 | 0/17 | 0/90 | 2 / 3 | 2.1 | 0.5 / 14.7 | 82.6 | 0 | 8.3 / 51.9*, 33 > 100% |
| all held-out projects | namerts | 6 | 246 | 0/17 | 0/90 | 0 / 0 | 1.1 | 0.3 / 17.4 | 89.1 | 0 | 17.1 / 26.3*, 8 > 100% |
| all held-out projects | tdad | 6 | 246 | 15/17 | 70/90 | 15 / 70 | 2.7 | 0.2 / 3.0 | 93.4 | 0 | 1.9 / 5.2*, 0 > 100% |
| all held-out projects | ekstap | 6 | 245 | 0/17 | 0/90 | 0 / 0 | 100.0 | 100.0 / 69.4 | 30.8 | 0 | 102.3 / 76.1*, 165 > 100% |
| without fsspec | run_all | 5 | 196 | 0/16 | 0/85 | 0 / 0 | 100.0 | 100.0 / 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| without fsspec | proviso | 5 | 196 | 0/16 | 0/85 | 0 / 0 | 1.2 | 1.6 / 14.1 | 85.7 | 2 | 7.8 / 27.7*, 7 > 100% |
| without fsspec | traditional | 5 | 196 | 0/16 | 0/85 | 0 / 0 | 22.5 | 50.1 / 50.7 | 48.4 | 91 | 50.1 / 50.7*†, 0 > 100% |
| without fsspec | testmon | 5 | 196 | 0/16 | 0/85 | 2 / 3 | 3.6 | 0.9 / 16.5 | 81.7 | 0 | 11.4 / 62.3*, 32 > 100% |
| without fsspec | namerts | 5 | 196 | 0/16 | 0/85 | 0 / 0 | 0.0 | 0.0 / 17.9 | 88.2 | 0 | 15.1 / 27.7*, 8 > 100% |
| without fsspec | tdad | 5 | 196 | 14/16 | 65/85 | 14 / 65 | 1.6 | 0.1 / 2.6 | 93.6 | 0 | 2.0 / 5.1*, 0 > 100% |
| without fsspec | ekstap | 5 | 195 | 0/16 | 0/85 | 0 / 0 | 100.0 | 100.0 / 66.6 | 33.2 | 0 | 102.9 / 74.1*, 125 > 100% |

Docstring/comment-only pairs only:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Original rule (pairs / tests) | Median % tests | % time (median / mean) | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| docstring/comment-only pairs | run_all | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| docstring/comment-only pairs | proviso | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.0 | 0.0 / 0.1 | 99.8 | 0 | 0.5 / 1.8*, 0 > 100% |
| docstring/comment-only pairs | traditional | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.1 | 0.0 / 13.3 | 86.4 | 2 | 0.0 / 13.3*†, 0 > 100% |
| docstring/comment-only pairs | testmon | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.1 | 0.0 / 6.7 | 93.2 | 0 | 2.6 / 10.2*, 1 > 100% |
| docstring/comment-only pairs | namerts | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.0 | 0.0 / 0.0 | 100.0 | 0 | 5.3 / 5.1*, 0 > 100% |
| docstring/comment-only pairs | tdad | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.0 | 0.0 / 0.3 | 99.7 | 0 | 0.3 / 0.6*, 0 > 100% |
| docstring/comment-only pairs | ekstap | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.0 | 0.0 / 6.7 | 93.3 | 0 | 4.2 / 10.7*, 1 > 100% |

#### Scenario F (full commit)

All pairs:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Original rule (pairs / tests) | Median % tests | % time (median / mean) | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all held-out projects | run_all | 6 | 300 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| all held-out projects | proviso | 6 | 300 | 0/0 | 0/0 | 0 / 0 | 2.4 | 5.4 / 13.1 | 86.7 | 2 | 6.9 / 22.3*, 10 > 100% |
| all held-out projects | traditional | 6 | 300 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 57.2 | 42.0 | 156 | 100.0 / 57.2*†, 0 > 100% |
| all held-out projects | testmon | 6 | 300 | 0/0 | 0/0 | 0 / 0 | 8.2 | 9.1 / 28.9 | 81.9 | 0 | 19.8 / 59.8*, 38 > 100% |
| all held-out projects | namerts | 6 | 300 | 0/0 | 0/0 | 0 / 0 | 0.2 | 0.0 / 14.8 | 90.6 | 0 | 7.4 / 22.9*, 9 > 100% |
| all held-out projects | tdad | 6 | 300 | 0/0 | 0/0 | 0 / 0 | 1.9 | 0.1 / 4.7 | 93.3 | 0 | 1.8 / 6.7*, 0 > 100% |
| all held-out projects | ekstap | 6 | 299 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 75.8 | 24.5 | 0 | 102.1 / 81.9*, 220 > 100% |
| without fsspec | run_all | 5 | 250 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| without fsspec | proviso | 5 | 250 | 0/0 | 0/0 | 0 / 0 | 0.5 | 0.3 / 12.6 | 87.4 | 2 | 3.2 / 23.4*, 10 > 100% |
| without fsspec | traditional | 5 | 250 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 61.7 | 37.8 | 143 | 100.0 / 61.7*†, 0 > 100% |
| without fsspec | testmon | 5 | 250 | 0/0 | 0/0 | 0 / 0 | 8.5 | 10.8 / 32.8 | 81.2 | 0 | 29.1 / 69.2*, 37 > 100% |
| without fsspec | namerts | 5 | 250 | 0/0 | 0/0 | 0 / 0 | 0.0 | 0.0 / 14.5 | 90.3 | 0 | 7.2 / 23.3*, 9 > 100% |
| without fsspec | tdad | 5 | 250 | 0/0 | 0/0 | 0 / 0 | 0.3 | 0.1 / 4.3 | 93.6 | 0 | 1.2 / 6.5*, 0 > 100% |
| without fsspec | ekstap | 5 | 249 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 74.1 | 25.8 | 0 | 102.3 / 80.6*, 178 > 100% |

Without the pairs whose code does not change:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Original rule (pairs / tests) | Median % tests | % time (median / mean) | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all held-out projects | run_all | 6 | 246 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| all held-out projects | proviso | 6 | 246 | 0/0 | 0/0 | 0 / 0 | 4.5 | 6.3 / 16.0 | 83.8 | 2 | 9.0 / 27.2*, 10 > 100% |
| all held-out projects | traditional | 6 | 246 | 0/0 | 0/0 | 0 / 0 | 13.9 | 22.3 / 48.7 | 50.4 | 104 | 22.3 / 48.7*†, 0 > 100% |
| all held-out projects | testmon | 6 | 246 | 0/0 | 0/0 | 0 / 0 | 6.2 | 2.2 / 17.1 | 80.9 | 0 | 12.6 / 54.7*, 38 > 100% |
| all held-out projects | namerts | 6 | 246 | 0/0 | 0/0 | 0 / 0 | 4.8 | 2.4 / 18.0 | 88.5 | 0 | 18.3 / 27.8*, 9 > 100% |
| all held-out projects | tdad | 6 | 246 | 0/0 | 0/0 | 0 / 0 | 4.4 | 0.6 / 5.7 | 91.8 | 0 | 3.3 / 8.2*, 0 > 100% |
| all held-out projects | ekstap | 6 | 245 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 71.3 | 29.0 | 0 | 102.4 / 78.6*, 168 > 100% |
| without fsspec | run_all | 5 | 196 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| without fsspec | proviso | 5 | 196 | 0/0 | 0/0 | 0 / 0 | 4.0 | 6.0 / 16.1 | 83.9 | 2 | 9.2 / 29.8*, 10 > 100% |
| without fsspec | traditional | 5 | 196 | 0/0 | 0/0 | 0 / 0 | 32.6 | 55.3 / 52.2 | 47.2 | 91 | 55.3 / 52.2*†, 0 > 100% |
| without fsspec | testmon | 5 | 196 | 0/0 | 0/0 | 0 / 0 | 7.8 | 3.5 / 19.1 | 79.7 | 0 | 15.4 / 65.2*, 37 > 100% |
| without fsspec | namerts | 5 | 196 | 0/0 | 0/0 | 0 / 0 | 2.4 | 0.8 / 18.5 | 87.6 | 0 | 17.1 / 29.5*, 9 > 100% |
| without fsspec | tdad | 5 | 196 | 0/0 | 0/0 | 0 / 0 | 3.9 | 0.3 / 5.5 | 91.8 | 0 | 3.1 / 8.3*, 0 > 100% |
| without fsspec | ekstap | 5 | 195 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 67.9 | 32.0 | 0 | 103.0 / 76.1*, 126 > 100% |

Docstring/comment-only pairs only:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Original rule (pairs / tests) | Median % tests | % time (median / mean) | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| docstring/comment-only pairs | run_all | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 100.0 | 100.0 / 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| docstring/comment-only pairs | proviso | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.0 | 0.0 / 6.8 | 93.1 | 0 | 0.6 / 8.5*, 1 > 100% |
| docstring/comment-only pairs | traditional | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.1 | 0.0 / 20.0 | 79.7 | 2 | 0.0 / 20.0*†, 0 > 100% |
| docstring/comment-only pairs | testmon | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.1 | 0.0 / 13.3 | 86.6 | 0 | 2.6 / 17.4*, 2 > 100% |
| docstring/comment-only pairs | namerts | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.0 | 0.0 / 0.0 | 99.9 | 0 | 5.5 / 5.8*, 0 > 100% |
| docstring/comment-only pairs | tdad | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.0 | 0.0 / 0.3 | 99.7 | 0 | 0.3 / 0.6*, 0 > 100% |
| docstring/comment-only pairs | ekstap | 1 | 15 | 0/0 | 0/0 | 0 / 0 | 0.0 | 0.0 / 13.3 | 86.7 | 0 | 4.6 / 17.6*, 2 > 100% |

### Per project: misses and test time, in seconds and as a share of the full suite

Per held-out project and scenario. Test time is the selected tests' own time in the plain run at the parent (row `test_s`); the share is that time over the full suite's time on the same commit (row `time_share`), so projects with short and long suites can be compared. Median and mean are over the commits where the tool ran. A miss is a commit where a failing test is missed under the visible rule (the original rule beside it).

#### networkx, scenario S (behaviour change)

50 commits, 1 breaking (1 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/1 | 0 / 0 | 50.97 / 51.01 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/1 | 0 / 0 | 0.0 / 1.35 | 0.0 / 2.4 |
| traditional rule | 50 | 0 | 0/1 | 0 / 0 | 0.01 / 11.39 | 0.0 / 22.5 |
| testmon | 50 | 0 | 0/1 | 0 / 0 | 0.0 / 2.68 | 0.0 / 5.1 |
| NameRTS | 50 | 0 | 0/1 | 0 / 0 | 0.0 / 1.16 | 0.0 / 1.9 |
| TDAD | 50 | 1 | 1/1 | 1 / 1 | 0.0 / 0.35 | 0.0 / 0.7 |
| EkstaP | 50 | 0 | 0/1 | 0 / 0 | 0.0 / 10.98 | 0.0 / 22.0 |

#### networkx, scenario F (full commit)

50 commits, 0 breaking (0 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/0 | 0 / 0 | 50.97 / 51.01 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 2.51 | 0.0 / 4.6 |
| traditional rule | 50 | 0 | 0/0 | 0 / 0 | 0.01 / 12.52 | 0.0 / 24.7 |
| testmon | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 3.82 | 0.0 / 7.2 |
| NameRTS | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 1.4 | 0.0 / 2.4 |
| TDAD | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 0.61 | 0.0 / 1.2 |
| EkstaP | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 12.18 | 0.0 / 24.3 |

#### boto3, scenario S (behaviour change)

50 commits, 0 breaking (0 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/0 | 0 / 0 | 542.15 / 545.27 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 12.27 | 0.0 / 2.0 |
| traditional rule | 50 | 0 | 0/0 | 0 / 0 | 542.15 / 534.57 | 100.0 / 98.0 |
| testmon | 50 | 0 | 0/0 | 0 / 0 | 504.04 / 488.08 | 93.2 / 89.7 |
| NameRTS | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 11.65 | 0.0 / 1.9 |
| TDAD | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 11.98 | 0.0 / 2.0 |
| EkstaP | 50 | 0 | 0/0 | 0 / 0 | 542.15 / 534.57 | 100.0 / 98.0 |

#### boto3, scenario F (full commit)

50 commits, 0 breaking (0 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/0 | 0 / 0 | 542.15 / 545.27 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 12.27 | 0.0 / 2.0 |
| traditional rule | 50 | 0 | 0/0 | 0 / 0 | 542.15 / 534.57 | 100.0 / 98.0 |
| testmon | 50 | 0 | 0/0 | 0 / 0 | 504.04 / 488.08 | 93.2 / 89.7 |
| NameRTS | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 11.65 | 0.0 / 1.9 |
| TDAD | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 11.98 | 0.0 / 2.0 |
| EkstaP | 50 | 0 | 0/0 | 0 / 0 | 542.15 / 534.57 | 100.0 / 98.0 |

#### packaging, scenario S (behaviour change)

50 commits, 4 breaking (29 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/29 | 0 / 0 | 5.59 / 5.86 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/29 | 0 / 0 | 0.43 / 0.71 | 7.2 / 12.3 |
| traditional rule | 50 | 0 | 0/29 | 0 / 0 | 3.3 / 3.08 | 63.0 / 53.1 |
| testmon | 50 | 0 | 0/29 | 1 / 2 | 0.51 / 0.81 | 9.3 / 14.0 |
| NameRTS | 50 | 0 | 0/29 | 0 / 0 | 0.9 / 1.46 | 15.0 / 25.0 |
| TDAD | 50 | 4 | 29/29 | 4 / 29 | 0.0 / 0.07 | 0.0 / 1.2 |
| EkstaP | 50 | 0 | 0/29 | 0 / 0 | 5.44 / 4.72 | 100.0 / 81.5 |

#### packaging, scenario F (full commit)

50 commits, 0 breaking (0 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/0 | 0 / 0 | 5.59 / 5.86 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/0 | 0 / 0 | 0.54 / 0.9 | 9.6 / 15.2 |
| traditional rule | 50 | 0 | 0/0 | 0 / 0 | 5.19 / 3.22 | 100.0 / 55.1 |
| testmon | 50 | 0 | 0/0 | 0 / 0 | 0.58 / 1.03 | 10.1 / 17.5 |
| NameRTS | 50 | 0 | 0/0 | 0 / 0 | 0.9 / 1.48 | 15.0 / 25.2 |
| TDAD | 50 | 0 | 0/0 | 0 / 0 | 0.01 / 0.33 | 0.2 / 5.5 |
| EkstaP | 50 | 0 | 0/0 | 0 / 0 | 5.44 / 4.74 | 100.0 / 81.8 |

#### urllib3, scenario S (behaviour change)

50 commits, 3 breaking (25 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/25 | 0 / 0 | 20.45 / 20.66 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/25 | 0 / 0 | 0.18 / 4.52 | 0.9 / 21.2 |
| traditional rule | 50 | 0 | 0/25 | 0 / 0 | 11.32 / 10.67 | 54.8 / 51.2 |
| testmon | 50 | 0 | 0/25 | 0 / 0 | 5.36 / 6.19 | 26.3 / 29.2 |
| NameRTS | 50 | 0 | 0/25 | 0 / 0 | 5.29 / 6.04 | 26.0 / 28.4 |
| TDAD | 50 | 3 | 25/25 | 3 / 25 | 0.13 / 0.4 | 0.6 / 1.9 |
| EkstaP | 49 | 0 | 0/25 | 0 / 0 | 20.4 / 17.36 | 100.0 / 83.7 |

#### urllib3, scenario F (full commit)

50 commits, 0 breaking (0 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/0 | 0 / 0 | 20.45 / 20.66 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/0 | 0 / 0 | 1.49 / 4.79 | 7.3 / 22.4 |
| traditional rule | 50 | 0 | 0/0 | 0 / 0 | 11.55 / 10.88 | 55.3 / 52.2 |
| testmon | 50 | 0 | 0/0 | 0 / 0 | 5.62 / 6.72 | 27.5 / 31.8 |
| NameRTS | 50 | 0 | 0/0 | 0 / 0 | 5.54 / 6.28 | 26.4 / 29.5 |
| TDAD | 50 | 0 | 0/0 | 0 / 0 | 0.34 / 0.95 | 1.6 / 4.6 |
| EkstaP | 49 | 0 | 0/0 | 0 / 0 | 20.4 / 17.81 | 100.0 / 85.9 |

#### s3transfer, scenario S (behaviour change)

50 commits, 8 breaking (30 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/30 | 0 / 0 | 29.41 / 30.38 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/30 | 0 / 0 | 2.06 / 4.98 | 6.6 / 17.2 |
| traditional rule | 50 | 0 | 0/30 | 0 / 0 | 28.16 / 23.9 | 100.0 / 78.1 |
| testmon | 50 | 0 | 0/30 | 1 / 1 | 0.03 / 4.73 | 0.1 / 16.4 |
| NameRTS | 50 | 0 | 0/30 | 0 / 0 | 0.0 / 3.76 | 0.0 / 12.8 |
| TDAD | 50 | 6 | 10/30 | 6 / 10 | 0.02 / 1.38 | 0.1 / 4.6 |
| EkstaP | 50 | 0 | 0/30 | 0 / 0 | 28.63 / 24.46 | 100.0 / 80.0 |

#### s3transfer, scenario F (full commit)

50 commits, 0 breaking (0 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/0 | 0 / 0 | 29.41 / 30.38 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/0 | 0 / 0 | 2.32 / 5.46 | 8.4 / 18.8 |
| traditional rule | 50 | 0 | 0/0 | 0 / 0 | 28.16 / 24.0 | 100.0 / 78.5 |
| testmon | 50 | 0 | 0/0 | 0 / 0 | 0.03 / 5.17 | 0.1 / 17.9 |
| NameRTS | 50 | 0 | 0/0 | 0 / 0 | 0.0 / 3.95 | 0.0 / 13.5 |
| TDAD | 50 | 0 | 0/0 | 0 / 0 | 0.02 / 2.53 | 0.1 / 8.5 |
| EkstaP | 50 | 0 | 0/0 | 0 / 0 | 28.63 / 24.63 | 100.0 / 80.6 |

#### fsspec, scenario S (behaviour change)

50 commits, 1 breaking (5 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/5 | 0 / 0 | 29.24 / 29.28 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/5 | 0 / 0 | 1.67 / 3.83 | 5.7 / 13.0 |
| traditional rule | 50 | 0 | 0/5 | 0 / 0 | 1.83 / 9.62 | 6.3 / 32.9 |
| testmon | 50 | 0 | 0/5 | 0 / 0 | 0.02 / 2.18 | 0.1 / 7.4 |
| NameRTS | 50 | 0 | 0/5 | 0 / 0 | 4.26 / 4.58 | 14.5 / 15.6 |
| TDAD | 50 | 1 | 5/5 | 1 / 5 | 0.14 / 1.28 | 0.5 / 4.4 |
| EkstaP | 50 | 0 | 0/5 | 0 / 0 | 28.6 / 23.58 | 98.1 / 80.5 |

#### fsspec, scenario F (full commit)

50 commits, 0 breaking (0 failing tests).

| Tool | Commits | Commits with a miss | Failing tests missed | Original rule (commits / tests) | Test time s (median / mean) | % of full suite time (median / mean) |
|---|---|---|---|---|---|---|
| run all | 50 | 0 | 0/0 | 0 / 0 | 29.24 / 29.28 | 100.0 / 100.0 |
| ValueRTS | 50 | 0 | 0/0 | 0 / 0 | 1.94 / 4.53 | 6.7 / 15.4 |
| traditional rule | 50 | 0 | 0/0 | 0 / 0 | 4.8 / 10.22 | 16.3 / 34.9 |
| testmon | 50 | 0 | 0/0 | 0 / 0 | 0.24 / 2.77 | 0.8 / 9.5 |
| NameRTS | 50 | 0 | 0/0 | 0 / 0 | 4.26 / 4.7 | 14.5 / 16.0 |
| TDAD | 50 | 0 | 0/0 | 0 / 0 | 0.77 / 1.91 | 2.6 / 6.5 |
| EkstaP | 50 | 0 | 0/0 | 0 / 0 | 28.64 / 24.73 | 98.1 / 84.4 |

### What the held-out commits change

Read-only, from the diffs alone: per pair, the files the commit changes (parent to commit) by kind, whether it changes real source code, and what each tool selected. Diffs: `results/heldout/commit_changes.json` (`heldout_report.py changes`, all 50 pairs of the frozen list; the list and the protocol are unchanged). Tool cells: tests selected (test files) and % time, which is the row's time_share (the selected tests' time over run_all's, in the plain run at the parent); one value when S and F agree, else both.

Rule: Each file changed between the pair's parent and its commit (git diff parent commit, renames as delete + add) gets one kind, in this order: changelog (.changes/, CHANGELOG*, doc/release/); tests (a tests/ or test/ folder, test_*.py, conftest.py); version bump (a modified file whose every changed line differs only in version strings and names a version or an x.y.z number: __version__, the botocore>=x.y.z pin in setup.cfg and setup.py); generated data (.json or .yaml under the package); real source (.py under the package), split off as 'docstrings/comments only' when the module's AST without docstrings is the same at both ends; other files under the package; docs (doc/, docs/, examples/, top-level .rst/.md/.txt); CI/build config (.github/, .circleci/, requirements/, setup.py, setup.cfg, pyproject.toml, .gitignore and other top-level config); other. A pair changes real source code when at least one file is real source, the docstrings/comments-only ones included.

#### boto3

50 of the 50 pairs have an ok result row so far (rows present when this report was generated).

| Pair | Subject | Files changed, by kind | Real source | run_all | proviso | traditional | testmon | namerts | tdad | ekstap |
|---|---|---|---|---|---|---|---|---|---|---|
| 8367ea93808b | Merge branch 'release-1.44.15' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.15.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.0% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| 1ed03968e753 | Merge branch 'release-1.44.14' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.14.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 92.8% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| c810942ef93d | Merge branch 'release-1.44.13' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.13.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.4% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| 52040c72bf13 | Merge branch 'release-1.44.12' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.12.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.4% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| a0eb97d2bd10 | Merge branch 'release-1.44.11' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.11.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| b0ef46593f83 | Merge branch 'release-1.44.10' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.10.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| 7c4ea12f1336 | Merge branch 'release-1.44.9' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.9.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.1% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| 51cc771b0f04 | Merge branch 'release-1.44.8' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.8.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.1% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| 22ba32b4b053 | Merge branch 'release-1.44.7' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.7.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.0% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| 79109820731d | Merge branch 'release-1.44.6' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.6.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.1% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| b227dd16318b | Merge branch 'release-1.44.5' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.5.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| af133c55518b | Merge branch 'release-1.44.4' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.4.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| 3755d3acd73d | Merge branch 'release-1.44.3' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.3.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.1% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| f87bd415809e | Merge branch 'release-1.44.2' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.2.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| 5f71de5799f7 | Merge branch 'release-1.44.1' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.1.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| 9b4cfdaff5ce | Merge branch 'release-1.44.0' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.44.0.json, CHANGELOG.rst) | no | 1,537 (46) 100.0% | 0 (0) 0% | 1,537 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,537 (52) 100.0% |
| 024beed3da4a | Merge branch 'release-1.43.127' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 3 (.changes/1.43.127.json, .changes/next-release/bugfix-botocore-90193.json, CHANGELOG.rst) | no | 1,538 (47) 100.0% | 0 (0) 0% | 1,538 (47) 100.0% | 500 (7) 92.8% | 0 (0) 0% | 0 (0) 0% | 1,538 (52) 100.0% |
| cad6fc247902 | Skip DynamoDB docstring customizations when botocore lack... | real source 2 (boto3/docs/utils.py, boto3/dynamodb/transform.py); changelog 1 (.changes/next-release/bugfix-botocore-90193.json); tests 2 (tests/unit/docs/test_utils.py, tests/unit/dynamodb/test_transform.py) | yes | 1,534 (46) 100.0% | 1,534 (46) 100.0% | 1,534 (46) 100.0% | 68 (18) 9.7% | S 952 (8) 94.9%; F 956 (9) 94.9% | 504 (11) 97.6% | 1,534 (52) 100.0% |
| ed37b7307d34 | Merge branch 'release-1.43.126' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.126.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.6% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 6b6c175381a9 | Merge branch 'release-1.43.125' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.125.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.5% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 6b03fe3f848c | Merge branch 'release-1.43.124' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.124.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 92.5% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 8497462b46b6 | Merge branch 'release-1.43.123' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.123.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 92.7% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| f0464ef1e875 | Merge branch 'release-1.43.122' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.122.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 807ecf82324a | Merge branch 'release-1.43.121' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.121.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.3% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 117bf30473f7 | Merge branch 'release-1.43.120' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.120.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 3fa3f507d591 | Merge branch 'release-1.43.119' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.119.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.4% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| c0c0756bdd51 | Merge branch 'release-1.43.118' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.118.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 92.8% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| ea1363487385 | Merge branch 'release-1.43.117' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.117.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.4% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| fd4bd17d9501 | Merge branch 'release-1.43.116' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.116.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 92.9% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| ca7458bacab4 | Merge branch 'release-1.43.115' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.115.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.9% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 899bd858c111 | Merge branch 'release-1.43.114' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.114.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.1% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 3abaa49c8b7c | Merge branch 'release-1.43.113' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.113.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.1% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| f5581ba376ab | Merge branch 'release-1.43.112' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.112.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.6% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 3557491c6c13 | Merge branch 'release-1.43.111' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.111.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.4% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 9b19947c3cfc | Merge branch 'release-1.43.110' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.110.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.4% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 1a2fc5c27d88 | Merge branch 'release-1.43.109' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.109.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.8% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 97c94267beac | Merge branch 'release-1.43.108' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.108.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 65340debb639 | Merge branch 'release-1.43.107' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.107.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.1% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| fac0859a5381 | Merge branch 'release-1.43.106' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.106.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.5% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 82c6dbe501e5 | Merge branch 'release-1.43.105' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.105.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.6% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| f2605d9b8bcc | Merge branch 'release-1.43.104' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.104.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.6% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 378d6705ec7c | Merge branch 'release-1.43.103' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.103.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.3% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 76d6266fbb63 | Merge branch 'release-1.43.102' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.102.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.1% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 931d5a231405 | Merge branch 'release-1.43.101' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.101.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 9506482f327a | Merge branch 'release-1.43.100' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.100.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 399bd00bf646 | Merge branch 'release-1.43.99' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.99.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.3% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 79f46cc4d591 | Merge branch 'release-1.43.98' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.98.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.3% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| fba1e41a696d | Merge branch 'release-1.43.97' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.97.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.1% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| bc6248938c18 | Merge branch 'release-1.43.96' into develop | version bump 3 (boto3/__init__.py, setup.cfg, setup.py); changelog 2 (.changes/1.43.96.json, CHANGELOG.rst) | no | 1,534 (46) 100.0% | 0 (0) 0% | 1,534 (46) 100.0% | 500 (7) 93.2% | 0 (0) 0% | 0 (0) 0% | 1,534 (52) 100.0% |
| 238d6ecf8284 | Update PyPI package summary to add Boto3 (#4846) | CI/build config 1 (setup.py) | no | 1,534 (46) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% |

ValueRTS (proviso) selects nothing in S and F on the 48 version-bump pairs with a row: the only package code they change is `__version__` in boto3/__init__.py, and ValueRTS skips every module-level name that starts and ends with two underscores when it snapshots a module (`importstate.py` line 601), so a change to `__version__` is never a changed import-time value ([DUNDER_GAP.md](../DUNDER_GAP.md)). No test fails in S or F in any of these 48 pairs, so there is no failure to miss.

Of boto3's 50 pairs, 1 changes real source code (from the diffs alone).

Kinds over all 50 pairs:

| Kind | Pairs | Files |
|---|---|---|
| real source | 1 | 2 |
| version bump | 48 | 144 |
| changelog | 49 | 98 |
| tests | 1 | 2 |
| CI/build config | 1 | 1 |

48 of the 50 commits are merges; the diff is from the pair's parent (the first parent in each).

Pairs with a row whose code does not change: in how many each tool selected at least one test, and the median % time over them.

| Pairs | Scenario | run_all | proviso | traditional | testmon | namerts | tdad | ekstap |
|---|---|---|---|---|---|---|---|---|
| no real source (49) | S | 49/49, 100.0% | 0/49, 0.0% | 48/49, 100.0% | 48/49, 93.2% | 0/49, 0.0% | 0/49, 0.0% | 48/49, 100.0% |
| no real source (49) | F | 49/49, 100.0% | 0/49, 0.0% | 48/49, 100.0% | 48/49, 93.2% | 0/49, 0.0% | 0/49, 0.0% | 48/49, 100.0% |

The rows' own count of changed source .py files (F changed_src_py) is above zero in 48 pairs where this rule finds no real source (8367ea93808b, 1ed03968e753, c810942ef93d, 52040c72bf13, a0eb97d2bd10, b0ef46593f83, ...; there boto3/__init__.py changes only its version line), and zero in 0 where it finds some.

#### networkx

50 of the 50 pairs have an ok result row so far (rows present when this report was generated).

| Pair | Subject | Files changed, by kind | Real source | run_all | proviso | traditional | testmon | namerts | tdad | ekstap |
|---|---|---|---|---|---|---|---|---|---|---|
| 892de25b36a6 | ENH: Consistent node location in bipartite_layout (#8982)... | real source 1 (networkx/drawing/layout.py); tests 1 (networkx/drawing/tests/test_layout.py) | yes | 9,501 (235) 100.0% | 1 (1) <0.1% | 1 (1) <0.1% | 1 (1) <0.1% | S 0 (0) 0%; F 0 (1) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% |
| 8452f83512c7 | Bugfix kosaraku (#9021) | real source 1 (networkx/algorithms/components/strongly_connected.py); tests 1 (networkx/algorithms/components/tests/test_strongly_connected.py) | yes | 9,509 (235) 100.0% | S 3 (1) 0%; F 13 (1) <0.1% | S 3 (1) 0%; F 13 (1) <0.1% | S 3 (1) 0%; F 13 (1) <0.1% | S 0 (0) 0%; F 13 (1) <0.1% | S 1 (1) 0%; F 14 (2) <0.1% | S 0 (0) 0%; F 13 (1) <0.1% |
| 2e0ae8ad9578 | Speed up chain_decomposition and bridges 2.5x to 4x by dr... | real source 1 (networkx/algorithms/chains.py); tests 1 (networkx/algorithms/tests/test_chains.py) | yes | 9,499 (235) 100.0% | 37 (4) 1.4% | 37 (4) 1.4% | 37 (4) 1.4% | S 0 (0) 0%; F 5 (1) 0% | S 0 (0) 0%; F 5 (1) 0% | S 0 (0) 0%; F 5 (1) 0% |
| 6855cd586982 | Fix: weisfeiler_lehman_graph_hash drops directed edge-lab... | real source 1 (networkx/algorithms/graph_hashing.py); tests 1 (networkx/algorithms/tests/test_graph_hashing.py) | yes | 9,495 (235) 100.0% | 30 (1) 7.0% | 30 (1) 7.0% | 30 (1) 7.0% | S 0 (0) 0%; F 30 (1) 7.0% | S 0 (0) 0%; F 30 (1) 7.0% | S 0 (0) 0%; F 30 (1) 7.0% |
| 5f9d15fb7e40 | BUG: preserve node degrees during double edge swaps with ... | real source 1 (networkx/algorithms/swap.py); tests 1 (networkx/algorithms/tests/test_swap.py) | yes | 9,492 (235) 100.0% | S 18 (2) <0.1%; F 31 (2) <0.1% | S 18 (2) <0.1%; F 31 (2) <0.1% | S 18 (2) <0.1%; F 31 (2) <0.1% | S 0 (0) 0%; F 27 (1) <0.1% | S 8 (1) <0.1%; F 27 (1) <0.1% | S 0 (0) 0%; F 27 (1) <0.1% |
| c32b376b5322 | BUG: view_pygraphviz removes graph attrs in some cases  (... | real source 1 (networkx/drawing/nx_agraph.py); tests 1 (networkx/drawing/tests/test_agraph.py) | yes | 9,492 (235) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% | 0 (0) 0% | 9,492 (268) 100.0% |
| d42ee47c0990 | DOC: correct uniformity claim in random_regular_graph (#8... | real source (docstrings/comments only) 1 (networkx/generators/random_graphs.py) | yes | 9,492 (235) 100.0% | 0 (0) 0% | 12 (1) <0.1% | 12 (1) <0.1% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% |
| 010548255cfe | BUG: capacity_scaling raises NetworkXUnfeasible on infeas... | real source 1 (networkx/algorithms/flow/capacityscaling.py); tests 1 (networkx/algorithms/flow/tests/test_mincost.py) | yes | 9,489 (235) 100.0% | S 18 (1) 0.8%; F 19 (1) 0.8% | S 18 (1) 0.8%; F 19 (1) 0.8% | S 18 (1) 0.8%; F 19 (1) 0.8% | S 0 (0) 0%; F 19 (1) 0.8% | S 0 (0) 0%; F 19 (1) 0.8% | S 0 (0) 0%; F 19 (1) 0.8% |
| e59d71890e74 | Fix docstring spacing and scraper image move (#8929) | real source (docstrings/comments only) 77; changelog 6; tests 1 (networkx/algorithms/tests/test_summarization.py); docs 7; CI/build config 4 | yes | 9,489 (235) 100.0% | S 60 (6) 1.5%; F 77 (7) 1.5% | 9,489 (235) 100.0% | 8,643 (226) 99.7% | S 0 (0) 0%; F 17 (0) <0.1% | S 18 (1) 0.8%; F 35 (2) 0.8% | 9,489 (268) 100.0% |
| 6561ca28db7d | BUG: don't pop "id" from G.graph in the GraphML writers (... | real source 1 (networkx/readwrite/graphml.py); tests 1 (networkx/readwrite/tests/test_graphml.py) | yes | 9,489 (235) 100.0% | S 1 (1) 0%; F 22 (1) <0.1% | S 1 (1) 0%; F 22 (1) <0.1% | S 1 (1) 0%; F 22 (1) <0.1% | 22 (1) <0.1% | 31 (2) 4.7% | 22 (1) <0.1% |
| 9d866a5f447d | ENH: add Infomap community detection (map equation) (#8727) | real source 3 (networkx/algorithms/community/__init__.py, networkx/algorithms/community/infomap.py, networkx/algorithms/community/quality.py); real source (docstrings/comments only) 2 (networkx/algorithms/community/leiden.py, networkx/algorithms/community/louvain.py); tests 2 (networkx/algorithms/community/tests/test_infomap.py, networkx/algorithms/community/tests/test_quality.py); docs 1 (doc/reference/algorithms/community.rst) | yes | 9,386 (234) 100.0% | S 60 (6) 1.6%; F 87 (7) 1.9% | 9,386 (234) 100.0% | S 96 (6) 7.8%; F 97 (6) 7.8% | S 0 (0) 0%; F 341 (11) 0.5% | S 50 (2) <0.1%; F 52 (2) 0.3% | S 9,386 (267) 100.0%; F 9,386 (268) 100.0% |
| a2c859eb56cb | BUG: Prominent group refactor and correction of betweenne... | real source 1 (networkx/algorithms/centrality/group.py); tests 1 (networkx/algorithms/centrality/tests/test_group.py) | yes | 9,386 (234) 100.0% | 51 (5) 1.5% | 9,386 (234) 100.0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% |
| 971eee9bd4e0 | Ignoring self loops in chordal graphs -  8471 (#8913) | real source 1 (networkx/algorithms/chordal.py); tests 1 (networkx/algorithms/tests/test_chordal.py) | yes | 9,381 (234) 100.0% | S 19 (2) <0.1%; F 22 (2) <0.1% | S 19 (2) <0.1%; F 22 (2) <0.1% | S 19 (2) <0.1%; F 22 (2) <0.1% | 22 (2) <0.1% | S 11 (2) <0.1%; F 22 (2) <0.1% | 9,381 (267) 100.0% |
| abf2feda2252 | ENH: Speed up node_connectivity and minimum_node_cut with... | real source 2 (networkx/algorithms/connectivity/connectivity.py, networkx/algorithms/connectivity/cuts.py) | yes | 9,381 (234) 100.0% | 218 (11) 11.5% | 9,381 (234) 100.0% | 267 (8) 12.5% | 0 (0) 0% | 18 (1) 4.8% | 0 (0) 0% |
| 92f497e2eb81 | DOCS: changes for group_betweenness_centrality and promin... | real source (docstrings/comments only) 1 (networkx/algorithms/centrality/group.py) | yes | 9,381 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% |
| c1ebe046ec67 | BUG: group betweenness centrality changes output with reo... | real source 1 (networkx/algorithms/centrality/group.py); tests 1 (networkx/algorithms/centrality/tests/test_group.py) | yes | 9,381 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% |
| 9f6079c01204 | BUG: Fix row-max normalization in vectorized effective_si... | real source 1 (networkx/algorithms/structuralholes.py); tests 1 (networkx/algorithms/tests/test_structuralholes.py) | yes | 9,381 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% |
| 4a72b69adcf2 | Optimize _triangles_and_degree_iter by caching neighbor s... | real source 1 (networkx/algorithms/cluster.py) | yes | 9,381 (234) 100.0% | 32 (6) 0.3% | 32 (6) 0.3% | 32 (6) 0.3% | 213 (6) 1.0% | 1 (1) <0.1% | 9,381 (267) 100.0% |
| 141985b49f66 | CI: Execute sphinx gallery examples in parallel (#8842) | docs 2 (doc/conf.py, examples/algorithms/plot_parallel_betweenness.py); CI/build config 2 (pyproject.toml, requirements/doc.txt) | no | 9,381 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% |
| f1baf0318551 | remove arbitrary 2-digit rounding in prominent_group cent... | real source 1 (networkx/algorithms/centrality/group.py); tests 1 (networkx/algorithms/centrality/tests/test_group.py) | yes | 9,381 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% |
| b69beb2c4f6e | Bump release version | version bump 1 (networkx/__init__.py) | no | 9,381 (234) 100.0% | 0 (0) 0% | 9,381 (234) 100.0% | 4 (3) 0% | 0 (0) 0% | 4 (1) <0.1% | 9,381 (267) 100.0% |
| 49ca2290b80c | Designate 3.7 release | version bump 1 (networkx/__init__.py); changelog 3 (doc/release/index.rst, doc/release/release_3.7.rst, doc/release/release_dev.rst); docs 1 (doc/_static/version_switcher.json) | no | 9,381 (234) 100.0% | 0 (0) 0% | 9,381 (234) 100.0% | 4 (3) 0% | 0 (0) 0% | 4 (1) 0.1% | 9,381 (267) 100.0% |
| fee1ebc14f48 | Bump release version | version bump 1 (networkx/__init__.py) | no | 9,381 (234) 100.0% | 0 (0) 0% | 9,381 (234) 100.0% | 4 (3) <0.1% | 0 (0) 0% | 4 (1) 0.1% | 9,381 (267) 100.0% |
| 4106c33b2ad8 | Designate 3.7rc0 release | version bump 1 (networkx/__init__.py); changelog 2 (doc/release/index.rst, doc/release/release_dev.rst) | no | 9,381 (234) 100.0% | 0 (0) 0% | 9,381 (234) 100.0% | 4 (3) 0% | 0 (0) 0% | 4 (1) <0.1% | 9,381 (267) 100.0% |
| 083e47255d70 | BUG: Hold the graph weakly in cached edge and degree view... | real source 2 (networkx/classes/graph.py, networkx/classes/reportviews.py); tests 2 (networkx/classes/tests/test_graph.py, networkx/classes/tests/test_reportviews.py) | yes | 9,341 (234) 100.0% | S 6,881 (203) 76.3%; F 6,917 (203) 77.9% | 9,341 (234) 100.0% | S 8,850 (223) 99.7%; F 8,851 (223) 99.7% | 8,118 (143) 96.1% | S 60 (2) <0.1%; F 308 (2) 1.7% | 9,341 (267) 100.0% |
| 4e74880b0da0 | Fix typo while dispatching vf2pp (#8904) | real source 1 (networkx/algorithms/isomorphism/vf2pp.py) | yes | 9,341 (234) 100.0% | 120 (2) 0.2% | 120 (2) 0.2% | 460 (3) 0.9% | 0 (0) 0% | 76 (1) <0.1% | 76 (1) <0.1% |
| c94928ed9489 | fix: handle empty candidate sets in ISMAGS.largest_common... | real source 1 (networkx/algorithms/isomorphism/ismags.py); tests 1 (networkx/algorithms/isomorphism/tests/test_ismags.py) | yes | 9,338 (234) 100.0% | S 3 (1) 0%; F 103 (1) 0.4% | S 3 (1) 0%; F 103 (1) 0.4% | S 3 (1) 0%; F 103 (1) 0.4% | S 0 (0) 0%; F 103 (1) 0.4% | S 50 (3) 4.8%; F 153 (4) 5.1% | S 0 (0) 0%; F 103 (1) 0.4% |
| 9ec50e847776 | Add: Shrikhande graph (#8884) | real source 1 (networkx/generators/small.py); tests 1 (networkx/generators/tests/test_small.py); docs 1 (doc/reference/generators.rst) | yes | 9,338 (234) 100.0% | S 60 (6) 1.6%; F 98 (7) 1.6% | 9,338 (234) 100.0% | 114 (31) 5.7% | S 0 (0) 0%; F 38 (1) <0.1% | S 0 (0) 0%; F 38 (1) <0.1% | S 0 (0) 0%; F 38 (1) <0.1% |
| 56c7b0d0b614 | BUG: Fix vf2 handling of isomorphism_iter with isolated s... | real source 1 (networkx/algorithms/isomorphism/isomorphvf2.py); tests 2 (networkx/algorithms/isomorphism/tests/test_common.py, networkx/algorithms/isomorphism/tests/test_isomorphvf2.py) | yes | 9,298 (234) 100.0% | S 335 (40) 2.2%; F 2,177 (40) 8.5% | S 335 (40) 2.2%; F 2,177 (40) 8.5% | S 335 (40) 2.2%; F 2,177 (40) 8.5% | S 0 (0) 0%; F 1,975 (2) 8.1% | S 48 (2) 0.2%; F 2,023 (4) 8.3% | S 0 (0) 0%; F 1,975 (2) 8.1% |
| 9058e2f3029d | DOC: Fix Parameters indentation in generate_gexf (#8897) | real source (docstrings/comments only) 1 (networkx/readwrite/gexf.py) | yes | 9,298 (234) 100.0% | 0 (0) 0% | 3 (1) 0% | 3 (1) 0% | 0 (0) 0% | 51 (2) <0.1% | 0 (0) 0% |
| 31ab6fd7e1e1 | BUG: Fix _hits_numpy inf/NaN when eigh returns negated ei... | real source 1 (networkx/algorithms/link_analysis/hits_alg.py); tests 1 (networkx/algorithms/link_analysis/tests/test_hits.py) | yes | 9,298 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (1) 0% | 0 (0) 0% | 0 (1) 0% |
| 675034adb14a | [BUG][PERF] Fix ISMAGS directed matching and monomorphism... | real source 1 (networkx/algorithms/isomorphism/ismags.py); tests 2 (networkx/algorithms/isomorphism/tests/test_common.py, networkx/algorithms/isomorphism/tests/test_ismags.py); other 1 (benchmarks/benchmarks/benchmark_ismags.py) | yes | 9,290 (234) 100.0% | S 729 (2) 5.4%; F 2,036 (2) 7.1% | S 729 (2) 5.4%; F 2,036 (2) 7.1% | S 729 (2) 5.4%; F 2,036 (2) 7.1% | S 0 (0) 0%; F 2,036 (2) 7.1% | S 50 (3) 4.8%; F 2,086 (5) 11.9% | 9,290 (267) 100.0% |
| caa3b60b526a | MAINT: sparse.eye is deprecated, use eye_array (#8901) | real source (docstrings/comments only) 1 (networkx/convert_matrix.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% |
| 0db822700087 | BUG: correct normalization of group betweenness centralit... | real source 1 (networkx/algorithms/centrality/group.py); tests 1 (networkx/algorithms/centrality/tests/test_group.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% |
| 5377a1bd531f | DOC: Fix gml docstring examples (#8894) | real source (docstrings/comments only) 1 (networkx/readwrite/gml.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 14 (1) <0.1% | 14 (1) <0.1% | 0 (0) 0% | 26 (1) <0.1% | 0 (0) 0% |
| 68206456ba00 | ENH: Speed up connectivity checks in random_reference and... | real source 1 (networkx/algorithms/smallworld.py) | yes | 9,290 (234) 100.0% | 6 (1) 4.0% | 6 (1) 4.0% | 6 (1) 4.0% | 0 (0) 0% | 4 (1) 4.0% | 0 (0) 0% |
| 301b9a9381c6 | DOC: Fix multiadjlist docstring examples (#8886) | real source (docstrings/comments only) 1 (networkx/readwrite/multiline_adjlist.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 10 (1) <0.1% | 10 (1) <0.1% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% |
| 8da1628bfaa9 | DOC: Update bipartite.read_edgelist docstring examples. (... | real source (docstrings/comments only) 1 (networkx/algorithms/bipartite/edgelist.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 7 (1) 0% | 7 (1) 0% | 0 (0) 0% | 2 (1) 0% | 0 (0) 0% |
| 6f39270c5765 | DOC: Fix pajek docstring examples (#8888) | real source (docstrings/comments only) 1 (networkx/readwrite/pajek.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 5 (1) <0.1% | 5 (1) <0.1% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% |
| 8e0b38e1a113 | BUG: Handle KeyErrors in directed not strongly-connected ... | real source 1 (networkx/algorithms/centrality/group.py); tests 1 (networkx/algorithms/centrality/tests/test_group.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% |
| c279073cc33d | BUG: Group betweenness skips adjustments if any sigma is ... | real source 1 (networkx/algorithms/centrality/group.py); tests 1 (networkx/algorithms/centrality/tests/test_group.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% |
| 0e3f58edd891 | BUG: Group betweenness centrality counts paths incorrectl... | real source 1 (networkx/algorithms/centrality/group.py); tests 1 (networkx/algorithms/centrality/tests/test_group.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% |
| 73cb92bbaed1 | BUG: group betweenness gives incorrect values for undirec... | real source 1 (networkx/algorithms/centrality/group.py); tests 1 (networkx/algorithms/centrality/tests/test_group.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% | 0 (0) 0% | S 0 (0) 0%; F 0 (1) 0% |
| a7d049b4992a | DOC: Fixing `bipartite.write_edgelist` docstring examples... | real source (docstrings/comments only) 1 (networkx/algorithms/bipartite/edgelist.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 12 (1) <0.1% | 12 (1) <0.1% | 0 (0) 0% | 2 (1) 0% | 0 (0) 0% |
| 3abb1a9c0b5d | DOC: Fix gexf docstring examples (#8877) | real source (docstrings/comments only) 1 (networkx/readwrite/gexf.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 24 (1) <0.1% | 24 (1) <0.1% | 0 (0) 0% | 51 (2) <0.1% | 0 (0) 0% |
| 39f3ffae934c | DOC: Fixing adjlist docstring examples (#8875) | real source (docstrings/comments only) 1 (networkx/readwrite/adjlist.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 6 (1) 0% | 6 (1) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% |
| 39c1671bbc29 | DOC: Fix TeX docstring examples (#8874) | real source (docstrings/comments only) 1 (networkx/drawing/nx_latex.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 9,290 (234) 100.0% | 6 (1) 0% | 0 (0) 0% | 0 (0) 0% | 0 (0) 0% |
| 853bb2c8caa3 | DOC: Fix edgelist docstring examples (#8876) | real source (docstrings/comments only) 1 (networkx/readwrite/edgelist.py) | yes | 9,290 (234) 100.0% | 0 (0) 0% | 21 (1) <0.1% | 21 (1) <0.1% | 0 (0) 0% | 2 (1) 0% | 0 (0) 0% |
| e8981d030808 | DOC: Fix write graphml docstring examples (#8873) | real source (docstrings/comments only) 1 (networkx/readwrite/graphml.py); tests 1 (networkx/conftest.py) | yes | 9,290 (234) 100.0% | S 0 (0) 0%; F 9,290 (234) 100.0% | S 1 (1) 0%; F 9,290 (234) 100.0% | S 1 (1) 0%; F 9,290 (234) 100.0% | S 0 (0) 0%; F 27 (1) <0.1% | 31 (2) 4.2% | S 0 (0) 0%; F 9,290 (267) 100.0% |
| d66d81f54f9d | Add and correct ISMAGS method docs (#8856) | real source 1 (networkx/algorithms/isomorphism/ismags.py) | yes | 9,290 (234) 100.0% | 728 (2) 5.2% | 737 (2) 5.2% | 737 (2) 5.2% | 0 (0) 0% | 50 (3) 4.5% | 0 (0) 0% |

ValueRTS (proviso) selects nothing in S and F on the 4 version-bump pairs with a row: the only package code they change is `__version__` in networkx/__init__.py, and ValueRTS skips every module-level name that starts and ends with two underscores when it snapshots a module (`importstate.py` line 601), so a change to `__version__` is never a changed import-time value ([DUNDER_GAP.md](../DUNDER_GAP.md)). No test fails in S or F in any of these 4 pairs, so there is no failure to miss.

Of networkx's 50 pairs, 45 change real source code (from the diffs alone); in 15 of them every real-source file changes only docstrings or comments.

Kinds over all 50 pairs:

| Kind | Pairs | Files |
|---|---|---|
| real source | 30 | 34 |
| real source (docstrings/comments only) | 16 | 93 |
| version bump | 4 | 4 |
| changelog | 3 | 11 |
| tests | 27 | 31 |
| docs | 5 | 12 |
| CI/build config | 2 | 6 |
| other | 1 | 1 |

Pairs with a row whose code does not change: in how many each tool selected at least one test, and the median % time over them.

| Pairs | Scenario | run_all | proviso | traditional | testmon | namerts | tdad | ekstap |
|---|---|---|---|---|---|---|---|---|
| no real source (5) | S | 5/5, 100.0% | 0/5, 0.0% | 4/5, 100.0% | 4/5, 0.0% | 0/5, 0.0% | 4/5, 0.1% | 4/5, 100.0% |
| no real source (5) | F | 5/5, 100.0% | 0/5, 0.0% | 4/5, 100.0% | 4/5, 0.0% | 0/5, 0.0% | 4/5, 0.1% | 4/5, 100.0% |
| docstrings/comments only (15) | S | 15/15, 100.0% | 1/15, 0.0% | 13/15, 0.0% | 13/15, 0.0% | 0/15, 0.0% | 8/15, 0.0% | 1/15, 0.0% |
| docstrings/comments only (15) | F | 15/15, 100.0% | 2/15, 0.0% | 13/15, 0.0% | 13/15, 0.0% | 2/15, 0.0% | 8/15, 0.0% | 2/15, 0.0% |

The rows' own count of changed source .py files (F changed_src_py) is above zero in 4 pairs where this rule finds no real source (b69beb2c4f6e, 49ca2290b80c, fee1ebc14f48, 4106c33b2ad8; there networkx/__init__.py changes only its version line), and zero in 0 where it finds some.

### boto3

Proviso: proviso-v2.5.1 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['2bdb613e47ffed87'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

#### Scenario S (behaviour change): 50 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 2.0 | 0 | 100.2 / 98.2*, 49 > 100% |
| namerts (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 1534.0 | 0.0 | 0.0 | 99.7 | 0 | 0.2 / 2.1*, 0 > 100% |
| proviso | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 1534.0 | 0.0 | 0.0 | 98.0 | 1 | 0.1 / 2.1*, 1 > 100% |
| run_all | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 1534.0 | 0.0 | 0.0 | 99.5 | 0 | 0.0 / 2.0*, 0 > 100% |
| testmon | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 1034.0 | 32.6 | 93.2 | 84.6 | 0 | 93.4 / 89.9*, 0 > 100% |
| traditional | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 2.0 | 49 | 100.0 / 98.0*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Scenario F (full commit): 50 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 2.0 | 0 | 100.2 / 98.2*, 49 > 100% |
| namerts (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 1534.0 | 0.0 | 0.0 | 99.7 | 0 | 0.2 / 2.1*, 0 > 100% |
| proviso | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 1534.0 | 0.0 | 0.0 | 98.0 | 1 | 0.1 / 2.1*, 1 > 100% |
| run_all | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 1534.0 | 0.0 | 0.0 | 99.5 | 0 | 0.0 / 2.0*, 0 > 100% |
| testmon | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 1034.0 | 32.6 | 93.2 | 84.6 | 0 | 93.4 / 89.9*, 0 > 100% |
| traditional | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 2.0 | 49 | 100.0 / 98.0*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 548.8 | 512.3 | 1.4 / 0.3 | 653.8 | 560.4 | 0.3 |

### fsspec

Proviso: proviso-v2.5.1 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['3eeace506d84ddbf'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

#### Scenario S (behaviour change): 50 pairs, 1 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/1 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 47/50 | 0.0 | 92.0 | 98.1 | 21.3 | 0 | 101.7 / 84.2*, 40 > 100% |
| namerts (provisional) | 50 | 0/1 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 32/50 | 59.0 | 6.5 | 14.5 | 92.6 | 0 | 20.3 / 20.6*, 0 > 100% |
| proviso | 50 | 0/1 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 0.0 | 2.4 | 5.7 | 83.6 | 0 | 6.9 / 14.4*, 0 > 100% |
| run_all | 50 | 0/1 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 1/1 | 5/5 | 1 / 5 | 1 / 5 | 1 / 5 | 23/50 | 96.5 | 2.7 | 0.5 | 92.7 | 0 | 1.7 / 5.7*, 0 > 100% |
| testmon | 50 | 0/1 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 46/50 | 59.0 | 0.8 | 0.1 | 85.9 | 0 | 3.4 / 11.4*, 1 > 100% |
| traditional | 50 | 0/1 | 0/5 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 2.9 | 6.3 | 63.3 | 13 | 6.3 / 32.9*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Scenario F (full commit): 50 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 47/50 | 0.0 | 92.0 | 98.1 | 17.5 | 0 | 102.1 / 88.4*, 42 > 100% |
| namerts (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 33/50 | 59.0 | 6.7 | 14.5 | 92.3 | 0 | 19.5 / 21.2*, 0 > 100% |
| proviso | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 0.0 | 7.2 | 6.7 | 83.5 | 0 | 8.9 / 16.9*, 0 > 100% |
| run_all | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 25/50 | 67.0 | 5.3 | 2.6 | 91.8 | 0 | 3.9 / 7.8*, 0 > 100% |
| testmon | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 47/50 | 59.0 | 4.5 | 0.8 | 85.7 | 0 | 4.8 / 13.3*, 1 > 100% |
| traditional | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 8.2 | 16.3 | 63.2 | 13 | 16.3 / 34.9*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 61.2 | 29.6 | 0.2 / 0.2 | 76.0 | 67.2 | 1.0 |

### networkx

Proviso: proviso-v2.5.1 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['bc28680de34d67d3'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

#### Scenario S (behaviour change): 50 pairs, 1 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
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

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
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

### packaging

Proviso: proviso-v2.5.1 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['dafe89ec35beaf16'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

#### Scenario S (behaviour change): 50 pairs, 4 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/4 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 0.0 | 100.0 | 100.0 | 18.4 | 0 | 118.2 / 99.4*, 39 > 100% |
| namerts (provisional) | 50 | 0/4 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 47/50 | 205.5 | 9.1 | 15.0 | 81.0 | 0 | 39.3 / 48.3*, 7 > 100% |
| proviso | 50 | 0/4 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 47/50 | 1643.5 | 3.3 | 7.2 | 81.0 | 0 | 24.3 / 61.8*, 4 > 100% |
| run_all | 50 | 0/4 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 4/4 | 29/29 | 4 / 29 | 4 / 29 | 4 / 29 | 17/50 | 33498.0 | 0.0 | 0.0 | 96.4 | 0 | 9.4 / 8.7*, 0 > 100% |
| testmon | 50 | 0/4 | 0/29 | 0 / 0 | 1 / 2 | 1 / 2 | 48/50 | 2298.0 | 2.4 | 9.3 | 77.2 | 0 | 164.2 / 181.8*, 30 > 100% |
| traditional | 50 | 0/4 | 0/29 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 56.8 | 63.0 | 42.4 | 25 | 63.0 / 53.1*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Scenario F (full commit): 50 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 0.0 | 100.0 | 100.0 | 18.1 | 0 | 118.8 / 101.7*, 39 > 100% |
| namerts (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 47/50 | 412.0 | 9.1 | 15.0 | 80.3 | 0 | 42.5 / 52.5*, 8 > 100% |
| proviso | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 47/50 | 1643.5 | 3.9 | 9.6 | 78.4 | 0 | 25.7 / 64.9*, 5 > 100% |
| run_all | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 18/50 | 34049.0 | 0.1 | 0.2 | 93.6 | 0 | 11.0 / 14.3*, 0 > 100% |
| testmon | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 2298.0 | 4.0 | 10.1 | 75.1 | 0 | 168.4 / 187.1*, 32 > 100% |
| traditional | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 40.2 | 25 | 100.0 / 55.1*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 36.2 | 108.6 | 1.1 / 1.0 | 291.0 | 46.7 | 1.8 |

### s3transfer

Proviso: proviso-v2.5.1 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['ffbed06c225e3c01'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

#### Scenario S (behaviour change): 50 pairs, 8 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/8 | 0/30 | 0 / 0 | 0 / 0 | 0 / 0 | 48/50 | 0.0 | 100.0 | 100.0 | 19.2 | 0 | 102.8 / 82.8*, 40 > 100% |
| namerts (provisional) | 50 | 0/8 | 0/30 | 0 / 0 | 0 / 0 | 0 / 0 | 43/50 | 660.0 | 0.0 | 0.0 | 93.7 | 0 | 3.5 / 16.2*, 0 > 100% |
| proviso | 50 | 0/8 | 0/30 | 0 / 0 | 0 / 0 | 0 / 0 | 48/50 | 630.0 | 7.3 | 6.6 | 88.6 | 0 | 8.2 / 18.5*, 1 > 100% |
| run_all | 50 | 0/8 | 0/30 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 6/8 | 10/30 | 6 / 10 | 6 / 10 | 6 / 10 | 33/50 | 638.5 | 6.7 | 0.1 | 89.1 | 0 | 0.7 / 5.2*, 0 > 100% |
| testmon | 50 | 0/8 | 0/30 | 0 / 0 | 1 / 1 | 1 / 1 | 47/50 | 624.0 | 8.3 | 0.1 | 85.8 | 0 | 1.8 / 18.1*, 0 > 100% |
| traditional | 50 | 0/8 | 0/30 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 22.6 | 38 | 100.0 / 78.1*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Scenario F (full commit): 50 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 0.0 | 100.0 | 100.0 | 19.0 | 0 | 102.7 / 83.4*, 40 > 100% |
| namerts (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 44/50 | 649.5 | 0.0 | 0.0 | 92.9 | 0 | 3.5 / 16.8*, 0 > 100% |
| proviso | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 626.0 | 7.4 | 8.4 | 86.7 | 0 | 9.9 / 20.2*, 2 > 100% |
| run_all | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 38/50 | 633.0 | 7.3 | 0.1 | 87.4 | 0 | 0.7 / 9.1*, 0 > 100% |
| testmon | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 624.0 | 8.3 | 0.1 | 84.9 | 0 | 1.8 / 19.6*, 1 > 100% |
| traditional | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 22.5 | 38 | 100.0 / 78.5*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 32.4 | 18.8 | 1.7 / 0.5 | 37.8 | 37.0 | 0.4 |

### urllib3

Proviso: proviso-v2.5.1 (50 pairs).

Pairs: 50 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['e15b5eb662255b94'].

Recorder stalls (recwatch): 2; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 2 (their timing is not used for overhead).

#### Scenario S (behaviour change): 50 pairs, 3 break a test; flaky failures dropped 9, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 49 | 0/3 | 0/25 | 0 / 0 | 0 / 0 | 0 / 0 | 48/49 | 0 | 100.0 | 100.0 | 16.3 | 0 | 105.8 / 89.2*, 38 > 100% |
| namerts (provisional) | 50 | 0/3 | 0/25 | 0 / 0 | 0 / 0 | 0 / 0 | 32/50 | 38.5 | 18.0 | 26.0 | 80.8 | 0 | 34.0 / 35.7*, 0 > 100% |
| proviso | 50 | 0/3 | 0/25 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 0.0 | 1.3 | 0.9 | 79.1 | 1 | 2.2 / 22.1*, 1 > 100% |
| run_all | 50 | 0/3 | 0/25 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 3/3 | 25/25 | 3 / 25 | 3 / 25 | 3 / 25 | 19/50 | 491.5 | 5.8 | 0.6 | 90.3 | 0 | 1.9 / 3.2*, 0 > 100% |
| testmon | 50 | 0/3 | 0/25 | 0 / 0 | 0 / 0 | 0 / 0 | 47/50 | 0.0 | 10.9 | 26.3 | 71.0 | 0 | 31.8 / 35.9*, 0 > 100% |
| traditional | 50 | 0/3 | 0/25 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 25.8 | 54.8 | 49.3 | 20 | 54.8 / 51.2*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Scenario F (full commit): 50 pairs, 0 break a test; flaky failures dropped 7, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Original rule (pairs / tests) | Original, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 49 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 48/49 | 0 | 100.0 | 100.0 | 14.1 | 0 | 106.4 / 91.7*, 38 > 100% |
| namerts (provisional) | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 33/50 | 38.5 | 18.5 | 26.4 | 79.9 | 0 | 34.4 / 36.9*, 0 > 100% |
| proviso | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 49/50 | 0.0 | 9.3 | 7.3 | 78.4 | 1 | 8.1 / 23.4*, 1 > 100% |
| run_all | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 19/50 | 464.5 | 10.5 | 1.6 | 87.7 | 0 | 2.8 / 5.6*, 0 > 100% |
| testmon | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 47/50 | 0.0 | 21.8 | 27.5 | 68.2 | 0 | 33.6 / 38.3*, 1 > 100% |
| traditional | 50 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 50/50 | 0.0 | 32.6 | 55.3 | 48.8 | 20 | 55.3 / 52.2*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 48.7 | 31.8 | 0.2 / 0.2 | 53.2 | 910.7 | 0.7 |

### End-to-end column

End-to-end % = (selection time + test time of the selected tests) / test time of the universe, per pair; median / mean over the pairs, and how many exceed 100% (results/END_TO_END.md, research/v2/end_to_end.py). Test times are the call phase of each test in P's plain run; ValueRTS's selection time here is its warm call (END_TO_END.md also gives its cold call per change and with the per-base part). * some pairs' times were taken on the side slice or beside other timed work (provisional); † no selection time of its own (test time only); ‡ ValueRTS's selection time from the main-slice gap run (3 pairs); § from the main-slice TOOL_COST run (one pair).
