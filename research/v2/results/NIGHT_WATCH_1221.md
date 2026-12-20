# Night watch 2026-12-21 (user's night-watch message, received 2026-12-20 ~17:33Z)

Checks every 30 minutes (PC and cloud), decisions recorded here with the time (UTC). Stop items are parked at the top of
results/MORNING_REPORT_1221.md.

## Decisions

- 17:20Z Trace before the check passes (PLAN 10d.1): the PC's main trace loop was stopped after its B1 dask unit (the
  unit in progress finishes and keeps its rows); B1 sqlalchemy's 3 identity rows traced on the PC (exit 0, 17:25Z),
  the cloud repeats them once its check's ids match (autodrive, cond=ids).
- 17:21Z sqlglot's check still differs with the open-file limit 65536 (161 / 166 test_executor tests pass on the PC and
  fail on the cloud; a plain full run on the cloud passes them, same package versions). The check now keeps its pytest
  output (cloud/equiv.py 9f802d48, fixed 7c02fd00) and was rerun to see the failure.
- 17:26Z datasette's check: 2,798 tests on both machines now; one test differs in both pairs
  (test_allowed_many_more_than_sqlite_compound_select_limit fails on the PC, passes on the cloud: SQLite 3.54.1 against
  3.55.0). The shared cloud venv is also used by pygments (passed) and sqlglot, so it is not changed: a copy
  (/home/thnam/proviso-work/venv-pcpy-datasette) on the PC's Python build is used for datasette only on the cloud
  (PROVISO_PY_DATASETTE, trackf.py afc56944, cloud/cjob.sh 988d229e, cloud/equiv_one.sh fe104285). Check rerun.
- 17:32Z Shared-state smoke test started on the side slice (statedeps_loop.sh); its first unit began while
  trackf_rerec.sh was pausing loops for the datasette block (the lock not yet taken). Not stopped mid-case: trackf.py's
  settle step waits until no other unit runs, so the block is delayed by the case (about 15 minutes), not disturbed.
  The loop now also waits while any Track F lane script runs (464c410c) and was restarted to run after that unit.
