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
| boto3 | NETNS | 14 | 89.0 (89-89) | 0.0 (0-0) | not recorded per pair; the probe's offline run at the newest qualifying commit skipped 23 (phase not known) | not recorded | not recorded |

### Pooled over the held-out projects, with and without fsspec

Every pair of every held-out project together, per scenario and tool. fsspec fails criterion C4 as written (SELECTION.md, correction of 2026-12-06) and stays on the locked list, so every pooled number is given with and without it. fsspec has no rows yet: both sets are the same so far.

Each table is given three ways (2026-12-07, user):
- **all pairs**, as above;
- **without the pairs whose code does not change**: a pair is dropped when, by the rule of "What the held-out commits change" (`commit_changes.json`), none of its files is real source. Dropped: boto3 49 of 50 (48 with version bump, changelog; 1 with CI/build config (238d6ecf8284); 14 of them have a row now); networkx 5 of 50 (1 with docs, CI/build config (141985b49f66); 2 with version bump (b69beb2c4f6e, fee1ebc14f48); 1 with version bump, changelog, docs (49ca2290b80c); 1 with version bump, changelog (4106c33b2ad8); 5 of them have a row now). Projects not classified there (packaging, urllib3, s3transfer, fsspec) keep every pair;
- **docstring/comment-only pairs**: only the pairs whose real-source files all change docstrings or comments only (the module's AST without docstrings is the same), networkx 15. These pairs are in the first two variants too.

#### Scenario S (behaviour change)

All pairs:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|
| all held-out projects | run_all | 2 | 64 | 0/1 | 0/1 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| all held-out projects | proviso | 2 | 64 | 0/1 | 0/1 | 0.0 | 0.0 | 98.0 | 0 | 0.6 / 3.3*, 0 > 100% |
| all held-out projects | traditional | 2 | 64 | 0/1 | 0/1 | 0.3 | 0.6 | 60.4 | 25 | 0.6 / 39.5*†, 0 > 100% |
| all held-out projects | testmon | 2 | 64 | 0/1 | 0/1 | 0.1 | 0.0 | 92.8 | 0 | 3.2 / 27.1*, 2 > 100% |
| all held-out projects | namerts | 2 | 64 | 0/1 | 0/1 | 0.0 | 0.0 | 99.0 | 0 | 4.5 / 5.8*, 1 > 100% |
| all held-out projects | tdad | 2 | 64 | 1/1 | 1/1 | 0.0 | 0.0 | 99.7 | 0 | 0.3 / 0.8*, 0 > 100% |
| all held-out projects | ekstap | 2 | 64 | 0/1 | 0/1 | 0.0 | 0.0 | 60.9 | 0 | 4.4 / 41.8*, 25 > 100% |
| without fsspec | run_all | 2 | 64 | 0/1 | 0/1 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| without fsspec | proviso | 2 | 64 | 0/1 | 0/1 | 0.0 | 0.0 | 98.0 | 0 | 0.6 / 3.3*, 0 > 100% |
| without fsspec | traditional | 2 | 64 | 0/1 | 0/1 | 0.3 | 0.6 | 60.4 | 25 | 0.6 / 39.5*†, 0 > 100% |
| without fsspec | testmon | 2 | 64 | 0/1 | 0/1 | 0.1 | 0.0 | 92.8 | 0 | 3.2 / 27.1*, 2 > 100% |
| without fsspec | namerts | 2 | 64 | 0/1 | 0/1 | 0.0 | 0.0 | 99.0 | 0 | 4.5 / 5.8*, 1 > 100% |
| without fsspec | tdad | 2 | 64 | 1/1 | 1/1 | 0.0 | 0.0 | 99.7 | 0 | 0.3 / 0.8*, 0 > 100% |
| without fsspec | ekstap | 2 | 64 | 0/1 | 0/1 | 0.0 | 0.0 | 60.9 | 0 | 4.4 / 41.8*, 25 > 100% |

Without the pairs whose code does not change:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|
| all held-out projects | run_all | 1 | 45 | 0/1 | 0/1 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| all held-out projects | proviso | 1 | 45 | 0/1 | 0/1 | 0.0 | 0.0 | 97.1 | 0 | 0.6 / 4.6*, 0 > 100% |
| all held-out projects | traditional | 1 | 45 | 0/1 | 0/1 | 0.1 | 0.0 | 83.7 | 7 | 0.0 / 16.1*†, 0 > 100% |
| all held-out projects | testmon | 1 | 45 | 0/1 | 0/1 | 0.1 | 0.0 | 94.6 | 0 | 2.9 / 9.1*, 2 > 100% |
| all held-out projects | namerts | 1 | 45 | 0/1 | 0/1 | 0.0 | 0.0 | 98.6 | 0 | 5.3 / 7.4*, 1 > 100% |
| all held-out projects | tdad | 1 | 45 | 1/1 | 1/1 | 0.0 | 0.0 | 99.7 | 0 | 0.3 / 1.0*, 0 > 100% |
| all held-out projects | ekstap | 1 | 45 | 0/1 | 0/1 | 0.0 | 0.0 | 84.4 | 0 | 4.1 / 19.1*, 7 > 100% |
| without fsspec | run_all | 1 | 45 | 0/1 | 0/1 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| without fsspec | proviso | 1 | 45 | 0/1 | 0/1 | 0.0 | 0.0 | 97.1 | 0 | 0.6 / 4.6*, 0 > 100% |
| without fsspec | traditional | 1 | 45 | 0/1 | 0/1 | 0.1 | 0.0 | 83.7 | 7 | 0.0 / 16.1*†, 0 > 100% |
| without fsspec | testmon | 1 | 45 | 0/1 | 0/1 | 0.1 | 0.0 | 94.6 | 0 | 2.9 / 9.1*, 2 > 100% |
| without fsspec | namerts | 1 | 45 | 0/1 | 0/1 | 0.0 | 0.0 | 98.6 | 0 | 5.3 / 7.4*, 1 > 100% |
| without fsspec | tdad | 1 | 45 | 1/1 | 1/1 | 0.0 | 0.0 | 99.7 | 0 | 0.3 / 1.0*, 0 > 100% |
| without fsspec | ekstap | 1 | 45 | 0/1 | 0/1 | 0.0 | 0.0 | 84.4 | 0 | 4.1 / 19.1*, 7 > 100% |

Docstring/comment-only pairs only:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|
| docstring/comment-only pairs | run_all | 1 | 15 | 0/0 | 0/0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| docstring/comment-only pairs | proviso | 1 | 15 | 0/0 | 0/0 | 0.0 | 0.0 | 99.8 | 0 | 0.5 / 1.8*, 0 > 100% |
| docstring/comment-only pairs | traditional | 1 | 15 | 0/0 | 0/0 | 0.1 | 0.0 | 86.4 | 2 | 0.0 / 13.3*†, 0 > 100% |
| docstring/comment-only pairs | testmon | 1 | 15 | 0/0 | 0/0 | 0.1 | 0.0 | 93.2 | 0 | 2.6 / 10.2*, 1 > 100% |
| docstring/comment-only pairs | namerts | 1 | 15 | 0/0 | 0/0 | 0.0 | 0.0 | 100.0 | 0 | 5.3 / 5.1*, 0 > 100% |
| docstring/comment-only pairs | tdad | 1 | 15 | 0/0 | 0/0 | 0.0 | 0.0 | 99.7 | 0 | 0.3 / 0.6*, 0 > 100% |
| docstring/comment-only pairs | ekstap | 1 | 15 | 0/0 | 0/0 | 0.0 | 0.0 | 93.3 | 0 | 4.2 / 10.7*, 1 > 100% |

#### Scenario F (full commit)

All pairs:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|
| all held-out projects | run_all | 2 | 64 | 0/0 | 0/0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| all held-out projects | proviso | 2 | 64 | 0/0 | 0/0 | 0.0 | 0.0 | 96.4 | 0 | 0.7 / 5.1*, 1 > 100% |
| all held-out projects | traditional | 2 | 64 | 0/0 | 0/0 | 0.4 | 1.1 | 58.9 | 25 | 1.1 / 41.2*†, 0 > 100% |
| all held-out projects | testmon | 2 | 64 | 0/0 | 0/0 | 0.2 | 0.0 | 91.2 | 0 | 3.2 / 28.9*, 3 > 100% |
| all held-out projects | namerts | 2 | 64 | 0/0 | 0/0 | 0.0 | 0.0 | 98.8 | 0 | 5.4 / 6.4*, 1 > 100% |
| all held-out projects | tdad | 2 | 64 | 0/0 | 0/0 | 0.0 | 0.0 | 99.7 | 0 | 0.3 / 1.2*, 0 > 100% |
| all held-out projects | ekstap | 2 | 64 | 0/0 | 0/0 | 0.3 | 0.0 | 59.3 | 0 | 4.8 / 43.8*, 26 > 100% |
| without fsspec | run_all | 2 | 64 | 0/0 | 0/0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| without fsspec | proviso | 2 | 64 | 0/0 | 0/0 | 0.0 | 0.0 | 96.4 | 0 | 0.7 / 5.1*, 1 > 100% |
| without fsspec | traditional | 2 | 64 | 0/0 | 0/0 | 0.4 | 1.1 | 58.9 | 25 | 1.1 / 41.2*†, 0 > 100% |
| without fsspec | testmon | 2 | 64 | 0/0 | 0/0 | 0.2 | 0.0 | 91.2 | 0 | 3.2 / 28.9*, 3 > 100% |
| without fsspec | namerts | 2 | 64 | 0/0 | 0/0 | 0.0 | 0.0 | 98.8 | 0 | 5.4 / 6.4*, 1 > 100% |
| without fsspec | tdad | 2 | 64 | 0/0 | 0/0 | 0.0 | 0.0 | 99.7 | 0 | 0.3 / 1.2*, 0 > 100% |
| without fsspec | ekstap | 2 | 64 | 0/0 | 0/0 | 0.3 | 0.0 | 59.3 | 0 | 4.8 / 43.8*, 26 > 100% |

Without the pairs whose code does not change:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|
| all held-out projects | run_all | 1 | 45 | 0/0 | 0/0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| all held-out projects | proviso | 1 | 45 | 0/0 | 0/0 | 0.0 | 0.0 | 94.9 | 0 | 0.8 / 7.1*, 1 > 100% |
| all held-out projects | traditional | 1 | 45 | 0/0 | 0/0 | 0.2 | 0.0 | 81.5 | 7 | 0.0 / 18.6*†, 0 > 100% |
| all held-out projects | testmon | 1 | 45 | 0/0 | 0/0 | 0.1 | 0.0 | 92.3 | 0 | 2.9 / 11.7*, 3 > 100% |
| all held-out projects | namerts | 1 | 45 | 0/0 | 0/0 | 0.0 | 0.0 | 98.3 | 0 | 5.5 / 8.3*, 1 > 100% |
| all held-out projects | tdad | 1 | 45 | 0/0 | 0/0 | 0.0 | 0.0 | 99.6 | 0 | 0.3 / 1.6*, 0 > 100% |
| all held-out projects | ekstap | 1 | 45 | 0/0 | 0/0 | 0.0 | 0.0 | 82.1 | 0 | 4.6 / 21.9*, 8 > 100% |
| without fsspec | run_all | 1 | 45 | 0/0 | 0/0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| without fsspec | proviso | 1 | 45 | 0/0 | 0/0 | 0.0 | 0.0 | 94.9 | 0 | 0.8 / 7.1*, 1 > 100% |
| without fsspec | traditional | 1 | 45 | 0/0 | 0/0 | 0.2 | 0.0 | 81.5 | 7 | 0.0 / 18.6*†, 0 > 100% |
| without fsspec | testmon | 1 | 45 | 0/0 | 0/0 | 0.1 | 0.0 | 92.3 | 0 | 2.9 / 11.7*, 3 > 100% |
| without fsspec | namerts | 1 | 45 | 0/0 | 0/0 | 0.0 | 0.0 | 98.3 | 0 | 5.5 / 8.3*, 1 > 100% |
| without fsspec | tdad | 1 | 45 | 0/0 | 0/0 | 0.0 | 0.0 | 99.6 | 0 | 0.3 / 1.6*, 0 > 100% |
| without fsspec | ekstap | 1 | 45 | 0/0 | 0/0 | 0.0 | 0.0 | 82.1 | 0 | 4.6 / 21.9*, 8 > 100% |

Docstring/comment-only pairs only:

| Set | Tool | Projects | Pairs | Breaking pairs with a missed failure | Failing tests missed | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|
| docstring/comment-only pairs | run_all | 1 | 15 | 0/0 | 0/0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| docstring/comment-only pairs | proviso | 1 | 15 | 0/0 | 0/0 | 0.0 | 0.0 | 93.1 | 0 | 0.6 / 8.5*, 1 > 100% |
| docstring/comment-only pairs | traditional | 1 | 15 | 0/0 | 0/0 | 0.1 | 0.0 | 79.7 | 2 | 0.0 / 20.0*†, 0 > 100% |
| docstring/comment-only pairs | testmon | 1 | 15 | 0/0 | 0/0 | 0.1 | 0.0 | 86.6 | 0 | 2.6 / 17.4*, 2 > 100% |
| docstring/comment-only pairs | namerts | 1 | 15 | 0/0 | 0/0 | 0.0 | 0.0 | 99.9 | 0 | 5.5 / 5.8*, 0 > 100% |
| docstring/comment-only pairs | tdad | 1 | 15 | 0/0 | 0/0 | 0.0 | 0.0 | 99.7 | 0 | 0.3 / 0.6*, 0 > 100% |
| docstring/comment-only pairs | ekstap | 1 | 15 | 0/0 | 0/0 | 0.0 | 0.0 | 86.7 | 0 | 4.6 / 17.6*, 2 > 100% |

### What the held-out commits change

Read-only, from the diffs alone: per pair, the files the commit changes (parent to commit) by kind, whether it changes real source code, and what each tool selected. Diffs: `results/heldout/commit_changes.json` (`heldout_report.py changes`, all 50 pairs of the frozen list; the list and the protocol are unchanged). Tool cells: tests selected (test files) and % time, which is the row's time_share (the selected tests' time over run_all's, in the plain run at the parent); one value when S and F agree, else both.

Rule: Each file changed between the pair's parent and its commit (git diff parent commit, renames as delete + add) gets one kind, in this order: changelog (.changes/, CHANGELOG*, doc/release/); tests (a tests/ or test/ folder, test_*.py, conftest.py); version bump (a modified file whose every changed line differs only in version strings and names a version or an x.y.z number: __version__, the botocore>=x.y.z pin in setup.cfg and setup.py); generated data (.json or .yaml under the package); real source (.py under the package), split off as 'docstrings/comments only' when the module's AST without docstrings is the same at both ends; other files under the package; docs (doc/, docs/, examples/, top-level .rst/.md/.txt); CI/build config (.github/, .circleci/, requirements/, setup.py, setup.cfg, pyproject.toml, .gitignore and other top-level config); other. A pair changes real source code when at least one file is real source, the docstrings/comments-only ones included.

#### boto3

14 of the 50 pairs have an ok result row so far (rows present when this report was generated).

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

ValueRTS (proviso) selects nothing in S and F on the 14 version-bump pairs with a row: the only package code they change is `__version__` in boto3/__init__.py, and ValueRTS skips every module-level name that starts and ends with two underscores when it snapshots a module (`importstate.py` line 601), so a change to `__version__` is never a changed import-time value ([DUNDER_GAP.md](../DUNDER_GAP.md)). No test fails in S or F in any of these 14 pairs, so there is no failure to miss (they are all of boto3's 14 ok rows so far).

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
| no real source (14) | S | 14/14, 100.0% | 0/14, 0.0% | 14/14, 100.0% | 14/14, 93.2% | 0/14, 0.0% | 0/14, 0.0% | 14/14, 100.0% |
| no real source (14) | F | 14/14, 100.0% | 0/14, 0.0% | 14/14, 100.0% | 14/14, 93.2% | 0/14, 0.0% | 0/14, 0.0% | 14/14, 100.0% |

The rows' own count of changed source .py files (F changed_src_py) is above zero in 14 pairs where this rule finds no real source (8367ea93808b, 1ed03968e753, c810942ef93d, 52040c72bf13, a0eb97d2bd10, b0ef46593f83, ...; there boto3/__init__.py changes only its version line), and zero in 0 where it finds some.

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

Proviso: proviso-v2.5.1 (14 pairs).

Pairs: 14 ok, 0 skipped (do not build here), 0 errors. Environment hashes: ['2bdb613e47ffed87'].

Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).

#### Scenario S (behaviour change): 14 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Visible rule (pairs / tests) | Visible, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.2 / 100.2*, 14 > 100% |
| namerts (provisional) | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 1537.0 | 0.0 | 0.0 | 100.0 | 0 | 0.2 / 0.2*, 0 > 100% |
| proviso | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 1537.0 | 0.0 | 0.0 | 100.0 | 0 | 0.1 / 0.1*, 0 > 100% |
| run_all | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 1537.0 | 0.0 | 0.0 | 100.0 | 0 | 0.0 / 0.0*, 0 > 100% |
| testmon | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 1037.0 | 32.5 | 93.2 | 84.8 | 0 | 93.4 / 93.4*, 0 > 100% |
| traditional | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 0.0 | 100.0 | 100.0 | 0.0 | 14 | 100.0 / 100.0*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Scenario F (full commit): 14 pairs, 0 break a test; flaky failures dropped 0, flaky at parent 0

| Tool | Pairs | Breaking pairs with a missed failure | Failing tests missed | Same, order-dependent tests excluded (pairs / tests) | Visible rule (pairs / tests) | Visible, order-dependent excluded | SafeR (func, files) | Skipped exec tests (median) | Median % tests | Median % time | Mean TestR | Full suite | End-to-end % (median / mean, pairs > 100%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ekstap (provisional) | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.2 / 100.2*, 14 > 100% |
| namerts (provisional) | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 1537.0 | 0.0 | 0.0 | 100.0 | 0 | 0.2 / 0.2*, 0 > 100% |
| proviso | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 1537.0 | 0.0 | 0.0 | 100.0 | 0 | 0.1 / 0.0*, 0 > 100% |
| run_all | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 0.0 | 100.0 | 100.0 | 0.0 | 0 | 100.0 / 100.0, 0 > 100% |
| tdad | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 1537.0 | 0.0 | 0.0 | 100.0 | 0 | 0.0 / 0.0*, 0 > 100% |
| testmon | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 1037.0 | 32.5 | 93.2 | 84.8 | 0 | 93.4 / 93.4*, 0 > 100% |
| traditional | 14 | 0/0 | 0/0 | 0 / 0 | 0 / 0 | 0 / 0 | 14/14 | 0.0 | 100.0 | 100.0 | 0.0 | 14 | 100.0 / 100.0*†, 0 > 100% |

*(provisional)*: NameRTS's or EkstaP's set-up for this project is not yet verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md).

#### Overhead (seconds, median over ok pairs)

| Plain suite at P | Proviso recording | Proviso selection (cold / warm) | testmon recording | NameRTS init | TDAD index |
|---|---|---|---|---|---|
| 567.5 | 556.0 | 1.6 / 0.3 | 683.0 | 593.8 | 0.3 |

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
