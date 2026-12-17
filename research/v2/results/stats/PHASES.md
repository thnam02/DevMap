# Part C: set-up and teardown time

Written 2026-12-17T14:30:47Z by `research/v2/phases.py check` (read only). Plan: results/stats/PLAN.md, 3.7 and its amendment of 2026-12-17.

**Answer: no.** The stored rows and the stored plain-run outcome files do not hold per-test set-up or teardown durations, so the share of test time with all three phases cannot be computed from stored data.

## What is stored

- The plain runs' outcomes plugin (`research/v2/plug/outcomes.py`) writes, per test, `[passed, seconds]`. The seconds are the **call phase** (pytest's `report.duration` for `when == "call"`). A set-up or teardown duration is added to the test's time **only when that phase fails** (an error), and a test skipped at set-up is left out. The duration of a passing set-up or teardown, fixtures included, is not kept anywhere.
- Every time figure in the rows is built from those seconds: a tool's `test_s` (its selected tests' sum), the row's `universe_s` (the universe's sum) and `time_share` (their ratio).
- Per run, the rows also hold the whole plain run's wall time (`base_s`, and per scenario `run_s`). The gap between it and the call-phase sum covers start-up, collection, every fixture's set-up and teardown and the session's end together, per run, not per test (END_TO_END.md section 4 measures it on a sample), so it cannot be split over a tool's selected tests.

Stored outcome files checked, by bench (value shapes over every entry; `.phases` files beside them):

| Bench | Outcome files | Test entries | Value shapes | Files with set-up/teardown durations |
|---|---|---|---|---|
| B1 | 1,836 | 15,290,342 | list of 2 15,290,342 | 0 |
| B1b | 579 | 2,831,473 | list of 2 2,831,473 | 0 |
| B3 | 187 | 1,103,792 | list of 2 1,103,792 | 0 |
| held-out | 902 | 12,137,649 | list of 2 12,137,649 | 0 |

## What it would take

Pytest's own durations for all three phases from the plain runs, which means running them again: the plain run at the parent (B1, held-out), the fixed version (B1b) or the instance's base (B3), with a plugin that keeps `report.duration` for `setup`, `call` and `teardown` of every test. The selections are stored, so no tool needs to run again: each tool's share with all three phases = the three-phase time of its stored selection (cut to the universe, as scored) over that of the universe. Cost: one plain suite run per pair (B1 and held-out), instance (B1b) or base (B3), the time of the stored `base_s` each.

For the audit's Part 2 fresh runs (76 cases) this is now in the harness (user, 2026-12-17): `plug/phases.py` observes and writes `{test: {setup, call, teardown}}` beside the outcomes file when the runner sets `PROVISO_PHASES=1` (pipeline.run_tests); the run is otherwise unchanged (checked on a toy suite: the same outcomes with and without it). `phases.py part2` reports those cases' three-phase share beside the call-only share once they have run.
