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
| packaging | testmon (its recording and selection runs only) | `-p legacypath -W ignore::pytest.PytestAssertRewriteWarning` added to testmon's pytest command (`heldout_b1.py` TESTMON_EXTRA, e68d8ea; user, 2026-12-05) | packaging's `pyproject.toml` disables pytest's legacypath plugin (`-p no:legacypath` in addopts); testmon 2.2.0 reads `config.rootdir`, which that plugin provides, and stops at start-up without it. Re-enabling the plugin makes pytest warn that `_pytest.legacypath` is already imported and cannot be rewritten (PytestAssertRewriteWarning), and packaging's `filterwarnings = ["error"]` turns that warning into a start-up error, so the warning is ignored for testmon's runs. No other tool's run changes. | Yes, on one check pair (56402fd89388): testmon's recording run gives all 64,206 tests the plain run's outcome (0 differ, 0 on one side only); S and F selection runs complete. Open: testmon's selection is deactivated on packaging by the project's own `-m "not property"` (see below) |

## Open before packaging's result run

testmon 2.2.0 turns its selection off when -m, -k or --lf is used (`testmon/configure.py`), and packaging's `addopts` contains `-m "not property"` (property-based tests are opt-in). On the check pair above testmon therefore kept all 64,206 tests for a 9-line change to `src/packaging/specifiers.py`, although its own database links only 8,297 tests to that file. The harness runs testmon with -q, which hides testmon's status line ("selection automatically deactivated because -m was used"), so its deactivation check does not fire and the row shows "all selected" with no reason. Of the six held-out projects only packaging has -m in its addopts. `overnight/heldout-packaging.go` is not set until the user decides.
