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
