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
- 17:37Z Cloud memory: the three B1 sympy NameRTS chunks (c0, c2, c3) held 96 GiB and grew ~2.5 GiB a minute
  (MemAvailable 21 -> 14.8 GiB). Frozen at once (nothing killed) to protect the trace jobs. Cause: NameRTS's init runs
  the suite with `pytest -n 2 --dist=isolation` and every per-file process stays alive until the session ends (610
  test files x ~320 MB = ~195 GB for one pair, more than the 125 GiB machine even alone). The NameRTS dependency folders
  are identical on both machines (sha256 of every .py); the PC's attempt (2026-12-05, 16 GB cap) ended the same way
  (init failed, OOM kill). 17:39Z the chunks were stopped (no cloud record had been written by any of them). B1 sympy
  NameRTS isolated is recorded as "did not run: memory"; the stored one-process rows stay as they are; no restart
  (~/cloud-queue/nriso-b1-sympy.stopped). Taken as the safer option: the chunks could not finish and would have stalled
  the trace and the checks.
- 17:40Z cloud/memguard.sh (cc5ec7d5, tmux memguard): while MemAvailable is under 15 GiB the largest NameRTS unit is
  frozen (not killed) and thawed above 25 GiB; trace jobs and checks are never frozen.
- 17:38Z datasette's check passed on the PC-build copy (0 tests differ in both pairs): moved.
- Done-marker audit (user item 6a). Cause: lanes/trace10_run.sh touched a unit's done marker whatever its exit code
  (meant for a kill at the cap, rows kept), and night_queue.sh marked its trace step whatever the exit code. At 10:23Z
  every B1b/B3 side unit failed at import (cloud_moved) and was marked done. Fixed: done only on exit 0 (40789841).
  Every trace marker of today was checked against the rows present: the 8 B1 projects' markers hold every expected row
  (100-104 each); the 12 false B1b/B3 markers had been set aside (overnight/trace10.false-done-20261220) and their units
  redone (flask 10+8, pylint 40+27, exit 0; B3 flask's 8 are "stored missing": no Track E selection); the rest moved
  to the cloud. Second false marker found: nriso_full.done and nriso_full_b3.done (12:08Z) were written although all 8
  B3 flask NameRTS cases failed at once (b3.STEPS was None in namerts_isolation.py: fixed 2881c322). Both markers set
  aside (*.false-done-20261220); the 8 cases are retried (error records are redone) on the cloud once flask's check
  passes. Other markers (trackf.done, trackf_rerec.done, nq.makeup/paper/window, queue/b1v25-full) match finished work.
- B3 sphinx row not reproduced on the cloud (user item 6b): sphinx-doc__sphinx-11503::test/20241103_OpenHands-CodeAct-
  2.1-sonnet-20241022 (A). The selection rests on one changed import-time key, sphinx.util.requests:_session (a
  requests Session built at import). The row is kept aside. A PC re-trace of the row into a separate folder
  (trace10-check, not the rows) runs after the datasette block, to see whether it reproduces on the PC.
- 17:44Z The B1 sympy NameRTS driver had started its last chunk (c1, 17:39Z): stopped with its driver (same memory
  growth; no record written).
- 17:45Z flask's check passed with the normaliser fix (464 / 471 tests, 0 differ): moved; its NameRTS isolation (B1b
  and B3, the 8 B3 cases that failed on the PC included) started on the cloud. Its trace was already complete on the PC.
- 17:45Z sqlglot still differed (158 / 155): the check's output shows MemoryError and "failed to map segment" in
  test_executor: the run's address-space cap (10 GB, the same on both machines) is reached on the cloud because DuckDB
  sizes itself from the machine (cloud 16 threads / 100.6 GiB memory limit, PC 12 / 19.4 GiB). A unit with the PC's CPU
  quota (1200%) and memory (MemoryMax = the PC's MemTotal) gives DuckDB exactly the PC's values (12, 19.4 GiB). Applied
  to sqlglot only, through per-project unit properties (cloud/cjob.sh 2d9cce44, cloud/equiv_one.sh 53c55f75,
  ~/cloud-queue/unit_props/sqlglot); environment unchanged. Check rerun.
- 17:45Z SWE pylint 4175: 2 tests still differ on the PC's Python build (await_outside_async fails on the PC and passes
  on the cloud; stop_iteration_inside_generator the reverse); unbalanced_tuple_unpacking now agrees. astroid is
  identical; the environments differ only in the editable pylint stamp (2.10.3.dev0 on the PC from a later instance,
  2.10.0.dev0 on the cloud). Open. SWE pylint's trace is complete on the PC, so nothing waits on it tonight.
- 17:47Z B3 sympy trace: 340 s a row in one process (123 rows, ~11.6 h). cloud/trace_split.sh (3b8d701a) stops it right
  after its next row is written (no row lost) and runs the rest as 6 chunks (each its own tree; the B3 trace reads
  trees only).
- 17:50Z B1 dask trace on the PC: 50/50 pairs, 100 rows, all reproduced (unit ended 17:22Z, peak 6.0 GB = its cap, no
  failure); its rows were committed in cdd01cbb (whose message names only sqlalchemy). Done marker written.
- 17:50Z The PC's B1b and B3 trace rows (flask 10 + 8, pylint 40 + 27) had never been committed (new files the side
  units wrote): committed (cd7a7295, c946e585).
- 17:50Z Shared-state smoke case 1 (B3 sphinx-10435) ran without fault: base outcomes equal the stored ones in all
  three runs (1,758). Default 350 selected, 27 missed (visible); order-in-file complete (1,017, +670); closure touched
  complete (+1,112, 1,445 of 1,747), all complete (+1,106); touched and all do not agree (6 tests). Recorder alone
  73.3 s, touched 95.8 s (+31%), all 106.4 s (+45%), indicative. Cases 2-3 wait for the datasette block.
- 17:50Z B1 pylint differed only in 11 test ids per side ("<pylint-tree>-w0/..." against "<pylint-tree>/..."): the
  flask normaliser fix cut tree names at "-", so the PC's worker tree "b1-w0" kept "-w0". Pattern now takes names
  ending in wN whole (cloud/equiv.py eb6a6592; tested on flask, B1 pylint and SWE pylint ids; flask's pass unchanged).
  Same tests, 0 pass/fail differences. Check rerun (old result kept as .run2); waiting for a slot.
- 17:51Z B1 xarray trace complete on the cloud: 100/100 reproduced (c0 34, c1 34, c2 32).
- 18:09Z memguard froze cj-nriso-b1-xarray-c2 (23 GiB) at 14 GiB free; thawed 20 s later at 61 GiB. No job lost.
- 18:14Z Cloud disk 38 GB free (below the 40 GB warning): compressed the finished NameRTS logs of B1 sympy and B1b
  xarray; 39 GB free. The 197 GB is mostly trees and environments (nothing deleted). Warning kept in the report.
- 18:14Z cj-nriso-b1-sympy-c1 shows "failed": the unit stopped at 17:44Z (memory, see above); no record, not done.
- 18:14Z flask NameRTS (B1b, B3) jobs wait for 3 CPUs: the cloud is full (load 20-24 on 16; 6 B3 sympy trace chunks,
  3 checks, 3 NameRTS). They start as the trace ends (trace first).
- 18:14Z B3 sympy trace: 42 of 123 rows (c0 4; s1-s6 1/4/3/12/11/7). The datasette block still waits to pause the
  miss-causes loop between units: its unit mc-b1b-251 (miss_causes.py run b1b) has run since 16:12Z. Not stopped
  (kill nothing mid-case); the block starts when it ends.
- 18:44Z All running, nothing failed, no action. B3 sympy trace 82 of 123 rows (s5 done 20/20 reproduced; s1-s3 slower:
  7-8 of ~20 each), so B3 sympy ends about 20:15-20:45Z. Cloud load 21-25 on 16 CPUs (nothing idle), 55 GiB free,
  disk 39 GB. Checks dask, sqlalchemy (since 17:17Z) and sqlglot (since 17:45Z) still running; B1 pylint waits for a
  slot. PC: datasette block still waits for mc-b1b-251; C: 30 GB free.
- 18:48Z sqlglot check fault: its suite reached the 3,600 s run limit under the PC's CPU quota. Diagnosis on the cloud
  (tests/test_executor.py alone): still MemoryError under the 10 GB address-space cap with DuckDB at the PC's sizes; with
  MALLOC_ARENA_MAX=96 (glibc's default on the PC: 8 x 12 CPUs; cloud 8 x 16) the file gives the same result as with
  no cap (1 failed, 59 passed). Added to sqlglot's unit properties; check rerun (old outputs kept as run4). Recorded in
  TOOL_ADJUSTMENTS.md with the datasette PC-build copy.
- 18:50Z B3 sympy chunks s4 (20), s5 (20), s6 (19) done, all reproduced; s1-s3 running.
- 19:00Z B1 pylint passed (2,006 / 2,033 tests, 0 differ) and moved. Its trace (100 rows) and NameRTS isolation were
  already complete on the PC; marked pc-owns/b1-pylint.trace so nothing of it runs twice.
- 19:14Z Cloud load 11 (under 12 busy) while flask's NameRTS (B1b, B3) waited: slot.sh counted declared CPUs (19 of 16:
  each check declares 4, uses ~1). NameRTS may now also start by load, up to 14 of 16, 2 kept for the trace and checks
  (cloud/slot.sh d30a1c35). The two flask waiters had started no job: restarted on the new rule; B3 flask started
  19:17Z, B1b flask follows as load allows.
- 19:15Z B3 sympy chunks s1 (20) and s3 (20) done, all reproduced: 103 rows, s2 at 17 of ~20. The trace is then
  complete except B1 sqlalchemy, whose check (since 17:17Z) still runs; trace_merge waits for it.
- 19:22Z B3 flask NameRTS on the cloud: 2 of 8 records, 6 "base tree commit differs from the stored". Cause: the PC's
  stored base commits contain .dc-engine/record_times.json (the recorder's timing file, untracked in the PC's work tree
  when the base was committed); every other file is identical (same parent, author, date; file lists compared). Harness
  fix: the check accepts a rebuilt base tree whose file list, without .dc-engine/, equals the stored commit's (lists
  from the PC's trees: lanes/base_trees.py 5dff63a9, results/cloud/nriso/base_trees.json, namerts_isolation.py
  16a892a8; verified equal for the cloud's 5063 tree). Such records carry base_tree_equal_but. The 6 rerun (first
  output kept as *.run1-1919.json). Lists made for every B3 repository.
- 19:19Z PC: the datasette suite re-record block started (trackf-rerec-20261220T191943).
- 19:30Z dask check fault: the second pair reached the check's 3,600 s limit. The first pair's suite took 2,696 s on
  the cloud (PC ~1,033 s; the cloud at load 20+), 35 failed + 35 errors. Cloud-only causes in its output: "can't start
  new thread" (address-space cap with the cloud's thread and arena counts, as sqlglot), moto server timeouts, one broken
  process pool; graphviz's dot is missing on both machines (same failures on the PC). dask sizes its pools from
  dask.system.cpu_count (16 on the cloud). dask's units get sqlglot's settings (PC CPU quota 12, PC memory,
  MALLOC_ARENA_MAX=96; dask.system.cpu_count now 12 as on the PC) and its check a 7,200 s limit (cloud/equiv_one.sh
  3f28d890; the night-watch rule allows raising a check's limit; the 3,600 s suite limit of result rows is unchanged).
  Check rerun; old outputs kept as run4.
- 19:35Z sqlalchemy check on the PC's Python build: test ids match (27,648 / 27,562 tests, 0 only-PC, 0 only-cloud);
  1 pass/fail difference (test_reconnect RecycleTest::test_basic fails on the PC, passes on the cloud; a pool-recycle
  timing test). By the rule (ids match) the cloud repeats the PC's 3 identity rows (started 19:35Z). The cloud's trace
  then leaves out the pairs the PC traced (cloud/trace_cloud.sh 2a8cde31): 49 of 52 pairs, in 3 chunks.
- 19:39Z sqlalchemy identity: the cloud's 3 rows identical to the PC's: its trace moved to the cloud (49 pairs, 3
  chunks), started 19:44Z after memory was freed.
- 19:44Z Cloud stalled since 19:26Z: memguard had frozen all three NameRTS jobs (B1b sympy 65 GiB, B1 xarray c0 20,
  c2 24) at 14 GiB free; frozen jobs keep their memory, so nothing could start (load 0; sqlalchemy trace and dask check
  waiting). B1b sympy's NameRTS had written 0 records after a 4,338 s NameRTS init and held 65 GiB: the same
  one-process-per-test-file growth as B1 sympy. Stopped at 19:47Z (no record lost; marker
  ~/cloud-queue/nriso-b1b-sympy__sympy.stopped); recorded as did not run (memory), stored rows unchanged. The xarray
  chunks (records being written, 20-24 GiB) thawed and continue. memguard can still stall the machine when the frozen
  jobs alone hold the memory; watched at each check.
- 19:44Z B3 sympy trace complete on the cloud: 123 of 123 rows (c0 4, s1-s6 20/20/20/20/20/19), all reproduced.
- 19:57Z sqlglot check fault again (3,600 s). Its full suite in the same unit with MALLOC_ARENA_MAX=96 ran in 148 s
  (4 failed: test_max_nodes MemoryError beside the PC's 3). Cause of the fault: pipeline.env() builds the test runs'
  environment from scratch, so the unit's MALLOC_ARENA_MAX never reached the check's pytest (my fault at 18:55Z).
  cloud/equiv.py passes it on (8775572b, cloud only; pipeline.py unchanged; verified on the cloud). sqlglot check rerun
  20:03Z (outputs kept as run5). The dask check started 19:31Z before this: it has dask's CPU count (12) but not the
  arena setting; rerun if it faults or differs.
- 20:08Z sqlglot PASSED with the arena setting reaching pytest (1,324 / 1,301 tests, 0 differ); moved. Its trace was
  complete on the PC. Its NameRTS isolation, started by autodrive at 20:07Z, would also have missed the setting
  (NameRTS's test runs use pipeline.env too): held before any job ran (its chunk files still the PC's copies), then
  restarted 20:10Z through cloud/envpass.py (3ce37d46, nriso_cloud.sh 3d3a2ff1; verified: the setting reaches
  pipeline.env). Unset for every other project, so nothing else changes.
- 20:20Z The datasette re-record block has waited since 19:19Z (settling) for mc-b1b-251, which since 16:12Z only waits
  for its turn behind the v2.5.1 ablation (not yet set up), so it will not end tonight. Stopping that idle unit was
  refused by the session's permission check: left running; the datasette re-record waits for your go (morning report).
- 20:14Z sqlalchemy trace on the cloud: 64 rows (pairs 12/18, 11/17, 9/17), all chunks running; about 20:45Z.
  Two failed cloud units are the two sympy NameRTS jobs stopped for memory (not done).
- 20:17Z sqlglot NameRTS job: exit 0, 0 new records in 3 min. Not a fault: all 52 sqlglot pairs were already isolated
  (no error) in the PC's file the job starts from, so it had nothing to run.
- 20:45Z The cloud pull loop had pulled nothing since 19:15Z: it copies nothing while a trackf-* unit is active, and the
  datasette block has been active (settling only) since 19:19Z, held by the idle mc-b1b-251. While that unit holds the
  block in settling no measurement can start, so the finished jobs (sqlalchemy c0-c2, B3 sympy s2, sqlalchemy identity)
  were pulled once by hand with the loop's own copy, sha256 check and commits (logged "one-off pull").
- 20:46Z TRACE COMPLETE: sqlalchemy 98 cloud rows (36/34/34, all reproduced) + the PC's 6; B3 sympy s2 20/20.
  The cloud's queue started sqlalchemy's trace at 19:39:49Z, 5 s before trace_cloud.sh's exclusion of the PC's 3 pairs
  reached it (19:39:54Z): those 3 pairs (6 rows) were traced in both places. The merge kept the PC's rows and skipped
  the cloud's (identical by the identity check).
- 20:50Z cloud/trace_merge.py keeps cloud rows that do not reproduce aside (be careful: never merged) in
  results/trace10/aside-not-reproduced-<bench>.jsonl; merge run: B1 +298 (6 already there), B1b +245, B3 +338 (1 kept
  aside: B3 sphinx-11503). results/trace10/MACHINES.md written. Commits 1d6e35d3, cc39bf2d, b9ae8f12, e56fca16, e7bdc0ad.
- 20:55Z Both cost simulations (sim10.py; stored data only, no test runs) run on the PC's side slice (CPU 5, idle,
  6G): safety tables first, then the reports (def64bc6, 94f076c9, 4758cc80, e5fcf6df, 61043662). PLAN's condition "never
  overlaps a timing block": the datasette block was settling, and it cannot measure while any other unit runs; each
  run took seconds. 1,884 scenarios; 8 left out (0.42%, under the 1% stop): the 8 B3 flask rows without a Track E
  selection; the sphinx-11503 row is kept aside before (B3 breaking cases 321 of 322).
- 21:02Z dask check (PC CPU count, 7,200 s limit): ids match (17,458 / 17,429 tests, 0 only-PC, 0 only-cloud); 3 tests
  differ per pair, all "can't start new thread" (test_threaded interrupt / thread_safety, tokenize thread_safe): this
  run started 19:31Z, before cloud/equiv.py passed MALLOC_ARENA_MAX to pytest (8775572b). Rerun with it (old outputs
  kept as run5). moto-server errors occur on both machines.
- 21:20Z The 19:22Z B3 flask NameRTS rerun had not run: cloud/cjob.sh skips a job already recorded with exit 0, and
  the first chunk exited 0 with 6 failed cases. Its chunk record moved aside (nriso-b3-pallets__flask-c0.run1-1919.json;
  the 19:25Z empty merge record kept as .skip-1925.json); rerun started 21:20Z. B1b flask's NameRTS job (exit 0, no
  records) had nothing to run: NameRTS was never configured for flask (NAMERTS_FULL_RERUN_PLAN.md), so no stored entry.
- 21:14Z Cloud: B1 xarray NameRTS in 4 chunks, dask check rerun; load 12-15, 63 GiB free, disk 37 GB (warning kept).
  PC: datasette block still settling behind the idle mc-b1b-251 (stopping it needs your go); C: 30 GB free.
- 21:22Z B3 flask NameRTS rerun done (cases ran: 4045 (0, 0), 4642 (0, 0) (49, 49), ...); pulled by the watcher.
- 21:44Z Cloud stalled again since 21:27Z: memguard froze all 4 B1 xarray NameRTS chunks (25-29 GiB each, 109 GiB in
  all; each grows with one process per test file during a pair). Frozen jobs keep their memory, so MemAvailable stays
  ~14 GiB and the old thaw (above 25 GiB) could never happen. memguard now thaws the smallest frozen job when none runs
  and at least 16 GiB is free (one job at a time; d47f19ee), and its thaw finds frozen units from systemd, not its own
  list (99dc66de; a restart had emptied it). With 14 GiB free nothing thaws yet: B1 xarray's NameRTS waits frozen,
  nothing killed (no pair cut), the 15 GiB floor kept. Morning report: the four chunks cannot run together; running
  them one at a time (or with a lower floor) is your call if the dask check's end does not free enough.
- 22:07Z dask check with the arena setting (8775572b): pair 001f4d0a now identical (17,458 tests, 0 differ); pair
  0194ef49 ids match (17,429), 3 tests still fail only on the cloud with "can't start new thread" (test_threaded
  interrupt / thread_safety, tokenize nested_sequence_thread_safe). Stack size, thread and map limits are the same on
  both machines (8 MiB, no address-space limit outside the harness's own 10 GB cap); the cause is not found. Decision:
  no further rerun tonight; dask stays on the PC (its trace is done there; no dask result rows are needed from the
  cloud). Verdict stays DIFFERED.
- 22:15Z Cloud idle (load 0.4) since the dask check ended: the 4 frozen B1 xarray NameRTS chunks hold 105 GiB of anon
  memory (24-27 GiB each, 64-72 processes each, all mid-pair); 15.7 GiB free, under memguard's 16 GiB thaw line, and
  no queued job fits beside them. Not done: lowering the 15 GiB floor (your rule) or stopping chunks (cuts pairs).
  Parked at the top of the morning report; nothing killed.
- 22:14Z B3 flask NameRTS rerun (21:20-21:22Z): 8 of 8 records without error; the 6 earlier failures carry the
  base_tree_equal_but note (only .dc-engine/ differs). Not yet on the PC: cloud_pull is paused while the datasette
  block unit is active; the file stays on the cloud until the pull loop runs (no hand pull: nothing waits on it).
  Cloud still idle behind the frozen xarray NameRTS (15.8 GiB free); PC unchanged; C: 30 GB free.
- 22:44Z No change: cloud idle (load 0.0) behind the 4 frozen B1 xarray NameRTS chunks, 15.8 GiB free, disk 37 GB; PC: datasette block still settling behind mc-b1b-251; C: 30 GB free; in sync.
- 23:14Z No change: cloud idle behind the 4 frozen B1 xarray NameRTS chunks (15.8 GiB free, disk 37 GB); PC: datasette block settling behind mc-b1b-251; C: 30 GB free.
- 23:44Z No change: cloud idle behind the 4 frozen B1 xarray NameRTS chunks (15.8 GiB free, disk 37 GB); PC: datasette block settling behind mc-b1b-251; C: 30 GB free.
- 12-21 00:14Z No change: cloud idle behind the 4 frozen B1 xarray NameRTS chunks (15.8 GiB free, disk 37 GB); PC: datasette block settling behind mc-b1b-251; C: 30 GB free.
- 00:44Z No change: cloud idle behind the 4 frozen B1 xarray NameRTS chunks (15.8 GiB free, disk 37 GB); PC: datasette block settling behind mc-b1b-251; C: 30 GB free.
- 01:14Z No change: cloud idle behind the 4 frozen B1 xarray NameRTS chunks (15.8 GiB free, disk 37 GB); PC: datasette block settling behind mc-b1b-251; C: 30 GB free.

### User decisions 2026-12-21 ~01:40Z, carried out
- 01:42Z PC: mc-b1b-251 stopped (user's go). The datasette re-record block then settled and ran: exit 0, not discarded
  (01:48:55Z); recordings.jsonl committed. lanes/miss_causes_run.sh (809216d4): a unit that would wait (v2.5.1
  ablation, v2.5.1 validation, the redos) or would run in a Track F timing block is skipped and tried again every 2 h;
  loop restarted 01:48Z (mc-b1b-23/25/251 skipped: the v2.5.1 ablation is still pending).
- 01:47Z Cloud: the four frozen B1 xarray NameRTS chunks stopped (user's option a; 12 pairs had finished on the cloud,
  c0 1 with an error, rerun). cloud/nriso_cloud.sh c86b35bc: NRISO_PAR chunks at a time, and a job memguard stops for a
  deadlock runs again. cloud/memguard.sh 1a762ee8: when every NameRTS job is frozen and none can thaw for 10 min, the
  youngest is stopped and requeued. B1 xarray restarted with NRISO_PAR=2.
- Other cleared work started at once: NameRTS isolation of B1b seaborn, B1b sphinx, B3 xarray, B3 seaborn, B3 sphinx.
  These had never rerun after the 12-20 home-link fault (their specs were marked started). B3 sympy not started (sympy
  NameRTS isolation cannot fit in memory: B1 and B1b sympy were stopped for that). Pull markers of the two jobs whose
  later results were never copied (b1b xarray 16:41Z, b3 flask 21:22Z) set aside: both pulled 01:48-01:49Z.
- dask "can't start new thread": the cloud's task and process limits are higher than the PC's (unit pids.max 144,028
  vs 29,802; ulimit -u 480,094 vs 99,341). Cause: the harness's 10 GB address-space cap with 16 CPUs (numpy, pyarrow,
  dask size thread pools by CPUs): thread room 158-161 on the cloud vs 201 on the PC; with CPUAffinity=0-11, 231 in all
  as on the PC. unit_props/dask adds CPUAffinity=0-11 (TOOL_ADJUSTMENTS.md fd53f1f9); dask check rerun 01:51Z.
- B3 321 / 297: the 322nd case, sphinx-doc__sphinx-11503 (OpenHands), is the cloud trace row that did not reproduce
  (kept aside); it was complete under v2.6.0 default (0 missed visible), so with it B3 reads 298 of 322. The reports'
  "left out: 8 of 1884" omits it: 9 of 1885 left out (0.48%, under the 1% stop line).
- 01:54Z Cloud: load 10.4, 112 GiB free, disk 36 GB (warning kept). Running: B1 xarray NameRTS c0 (c1 waits in
  slot.sh for CPU room; NRISO_PAR=2), B1b sphinx and B3 sphinx (init done), B1b seaborn (holds the seaborn environment
  lock) with B3 seaborn waiting for it, B3 xarray, the dask check (12 CPUs). No deadlock.
- 01:55Z PC: the shared-state smoke cases resumed after the datasette block (case 2 sphinx-9591 exit 0; case 3 sympy
  running). The sphinx-11503 re-trace (fault 6b) had been refused by trace10's moved-project guard (B3 sphinx is on the
  cloud). trace10.py 0eefaa24: a check run (TRACE10_CHECK=1 with its own TRACE10_OUT, never the rows) runs on the PC;
  waiter restarted (runs after the smoke units). C: 30 GB free.

### User decisions 2026-12-21 ~02:00Z
- Cost simulations: no verdict for main / strict / line-level; recorded as stats/PLAN.md 10e (368d6810).
- Cloud disk: the user enlarges it to 500 GB. cloud/diskgrow.sh (644e4a97, tmux diskgrow, from 02:08Z) grows sda1 and
  the filesystem online (growpart, resize2fs) once lsblk shows the new size, and logs df; below 25 GB free it holds new
  NameRTS jobs (cloud/slot.sh 9a0f9fbe, disk.hold) and gzips finished nr-logs. At 02:08Z: 250 GiB disk, 36 GB free.
  What uses the 206 GB (du): copied per-pair inputs from the PC 155 GiB (B1 115: sqlalchemy 46, sympy 20, xarray 12,
  dask 9; B1b 26; B3 15), environments 15 GiB (SWE envs, nrbench venvs, trajectories 5.8), job trees 8.7 GiB,
  NameRTS logs 3.9 GiB (compressed), proviso-dev 1 GiB, cloud-logs 3 MB, system ~6 GiB.
- PC disk: C: was 67.8 GB free at the user's reading (17:13Z) and 30 GB at the first night-watch check (17:48Z); it
  stayed at 29.6-30 GB all night. The WSL disk (sdd) has had 5.0 GiB written since WSL started (15:34Z). On C: no file
  over 200 MB was written in the last 20 h except the WSL virtual disk (ext4.vhdx 319.9 GiB, not sparse, holding 262
  GiB of files: about 58 GiB inside it is free and only a compaction returns it) and the Claude app's VM disk (7.0 GB,
  unchanged). Not explained by the night's jobs; see the morning report.
- 02:14Z Cloud: load 15 (all CPUs busy), 85 GiB free, disk 35 GB (250 GiB disk, enlargement not yet visible). NameRTS records coming in for B1b seaborn and sphinx, B3 xarray and sphinx; B1 xarray c0 on its first pair, c1 waits for CPU room; B3 seaborn waits for the seaborn environment lock; dask check running. PC: shared-state case 3 (sympy) running; C: 30 GB free.
- 02:36Z Cloud disk: the user enlarged it to 500 GB; cloud/diskgrow.sh saw it at 02:36:35Z and grew it online
  (growpart: partition 1 522,188,767 -> 1,046,476,767 sectors; resize2fs: 130,809,595 4k blocks). df at 02:40Z:
  /dev/root 484G, 208G used, 276G free. No NameRTS hold was ever set (free never fell under 25 GB); nothing to release.
- 02:39Z Shared-state smoke case 3 (B3 sympy__sympy-23950, lingma) ended exit 1: the unit sd-smoke-2 was killed by the
  OOM killer at its 2G limit (side slice, MemoryMax=2G, standing rule) during the first run (recorder alone), after
  45 min CPU. No row was written; only alone.covmap.json.mp exists. A fault of the prototype's run on sympy (memory),
  not a test result. Not rerun: a higher limit needs the user's go. Smoke finished with 2 of 3 cases.
- 02:52Z Shared-state round (user ~02:40Z): PLAN.md 12a declared (32b469b7) before any number. variants.json (e89dc309):
  no variant complete on both recorded smoke cases with less time than order in file, so **not adopted**, the 40 cases
  not run (SUMMARY.md). Profile (profile.json): fingerprint scan 12.8 s, sys.modules walk 2.1 s, PY_START 5.7 s, audit
  hook >= 1.9 s. Correction to 02:39Z: case 3's OOM was in the normal recorder's run (alone), before the plugin ran.
  The first profile run wrote no profile (env not passed; fixed b0cb535a/976cdb88; kept as profile.run1-noprofile.json).
- 02:39Z sphinx-11503 PC re-trace (trace10 check, TRACE10_CHECK): NOT REPRODUCED on the PC too (differs, 22.1 s). The
  cloud's result is not a cloud fault; the row stays aside as on the cloud.
- 02:53Z Cloud: load 14.5, 63 GiB free, disk 276 GB free of 484G. 7 NameRTS units running (B1 xarray c0 and c1, B1b seaborn and sphinx, B3 xarray, seaborn, sphinx; B3 sphinx waits for the sphinx 5.0 environment lock); memguard froze xarray c1 for 21 s at 02:49Z and thawed it. dask check running. No failures. PC: idle (shared-state round done, no trace unit); C: 30 GB free; repo in sync.
- 03:04Z dask equivalence check PASSED on the cloud (rerun at 01:51Z with the 12-CPU affinity, TOOL_ADJUSTMENTS.md fd53f1f9): both pairs equal in test sets and pass/fail (17,458 and 17,429 tests, 0 differences). overnight/cloud_moved/dask written; the cloud's autodrive starts dask's NameRTS isolation and queues its trace. Cloud result rows for dask are allowed from now (check passed).
- 03:10Z User decision: shared-state case 3 (sympy-23950) is not rerun with a higher memory limit; the verdict by rule 12a stands (not adopted), results/statedeps/SUMMARY.md is the record. The PC stays idle apart from pulling, verifying and pushing cloud results, and timing blocks.
- 03:25Z Datasette re-record (user ~03:10Z), block R20261221T031333Z, quiet, exit 0, not discarded; open files 65,536,
  tmpfs TMPDIR, as the suite run R20261220T191943Z. Test counts: plain suite 2,798 (2 failing, 73.9 s, one process);
  ValueRTS v2.5.1 map 2,798 tests, recorded in 4 processes in parallel (171.8 s of per-file time in 50.0 s), so not the
  suite's one-process layout; testmon stopped with pytest INTERNALERROR (exit 3) after 500 tests (1 failed, 494
  passed, 2 skipped, 3 xpassed, 31.2 s): testmon's coverage restart calls os.path.abspath after a test left the
  process in a removed working directory (FileNotFoundError). The earlier 29.3 s testmon recording is of the same kind.
  Old rows of R20261220T115631Z (testmon, v2.5.1) marked superseded in results/trackf/recordings_superseded.jsonl (both
  kept). Datasette stays out of the overhead table: no full testmon recording exists, and ValueRTS's is parallel.
- 03:20Z Design audit (PLAN.md 9f d06d4cff, design_audit.py 066ac600): cloud smoke B1b pytest 7/7 reproduced (kept as
  results/cloud/design_audit/smoke1-*); 14 cloud units started (cloud/da_cloud.sh, kind audit, beside NameRTS); PC units
  in tmux dapc (lanes/da_pc.sh, side slice between timing blocks), datasette first.
- 03:30Z Check. Cloud: ssh ok; 6 NameRTS units running (b1 xarray c0/c1, b1b sphinx, b3 seaborn/xarray/sphinx; dask
  NameRTS waits for a slot); 14 design-audit units queued in slot.sh (load 22.8 on 16 CPUs, so none started; no
  change); 2 failed units are the sympy NameRTS units stopped 12-20 (known, .stopped markers); memory 37 GiB available,
  disk 275 GB free. PC: C: 30 GB free; design audit b1 datasette 21/52 (side slice); no timing block running; loops
  and monitors up. Found: Track E's v2.6.0+order rows (rerun-v2.6.0-orderinfile) were never committed, for any
  project. Each was checked against its v2.6.0 file (same row ids, 20 of 20) and committed, one file per commit, as
  written; pushed (GitHub warns that the B3 file is 72.5 MB; the limit is 100 MB).
- 03:40-04:10Z User (~03:40Z): audit and ordering before NameRTS, 6 CPUs reserved, load at or below 16; (~03:50Z)
  environment copies, sympy NameRTS now, no empty slot, a wait table every check. Done:
  - cloud/loadguard.sh (new, tmux loadguard): NameRTS hold (~/cloud-queue/prio.hold; disk.hold mirrored for waiters of
    the old slot.sh) while an audit job waits or a sympy job is listed first; pauses the youngest NameRTS unit (systemd
    freeze, nothing killed) when CPU demand stays over 16, or after 30 min of audit waiting with no NameRTS finish;
    resumes at demand 12. Paused 03:42-03:50Z: b1 xarray c1, c0, b3 seaborn, b3 sphinx (two of them by restarts of
    loadguard before its start delay was added).
  - cloud/slot.sh: no job starts over CPU demand 16 (tasks running or ready: /proc/stat procs_running; the load
    average also counts disk waits: 03:50Z load 17.6 with 12 of 16 CPUs busy); NameRTS waits during the hold.
    memguard.sh leaves paused units alone and freezes the sympy unit last; diskgrow.sh keeps disk.hold during the hold.
  - Waiting audit chains of the old slot.sh (none had started anything) stopped and started again under the new rules
    (da_cloud.sh DA_ONLY). B3 pytest, seaborn, xarray, sympy and B1b sphinx audit units run in the environment copy
    root (TOOL_ADJUSTMENTS.md; check equal on all five repositories).
  - Sympy NameRTS: B1 sympy not started: NameRTS's init keeps one process per test file (610 x ~320 MB, ~195 GB per
    pair; the machine has 125 GiB), blocked by memory. B1b sympy (25 instances), then B3 sympy (123 cases), are first
    among NameRTS jobs (cloud/sympy_next.sh, tmux sympynext): each starts when no audit job waits and 80 GiB is free
    (it held 65 GiB after init on 12-20); no other NameRTS job starts before it.
  - Held-out O2 audit runs queued on the PC after the PC audit units (tmux dapcho).
  - Ordering (PLAN 13): O2 from the trace rows and stored maps (edited functions rebuilt as the tag's _selection does:
    95 of 100 traced B1 cases equal to the trace's count; the other 5 wait for the audit); 5-case smoke (all pvlib,
    the first eligible B1 cases) run and sent; OR at test level fixed to a failing test first.
- 04:05Z Check. Cloud: ssh ok; no new failed unit (the two sympy NameRTS units of 12-20 remain, known); finished since
  03:30Z: da-b1b-pytest c0 exit 0 (0.03 h); 11 audit units running (B3 seaborn 29 rows, B3 sphinx 32, B1 sympy c3 16,
  B1b xarray 18, B3 sympy 0 so far); all six NameRTS units paused by loadguard; disk 269 GB free. Memory is the
  binding limit now (paused units keep their memory; audits started in the last 10 min reserve theirs), not CPUs.
  The table's repeated rows were slot.sh's lock subshell (one chain per key, checked); fixed. PC: C: 30 GB free, design
  audit b1b pylint 32/40, no timing block, loops up; held-out O2 queued (dapcho).
  ### Cloud 2026-12-21T04:02Z
  
  busy CPUs 11.3 of 16; CPU demand (running or ready) 10; load average 17.07 / 20.57 / 19.09; MemAvailable 30 GiB (15 kept free); units running 15
  
  | waiting | kind | CPUs | reason |
  |---|---|---|---|
  | nriso-b1-dask-c0 | nriso | 3 | memory 30 - 18 reserved < 15 + 16; NameRTS hold: 19 audit jobs waiting |
  | nriso-b1-dask-c1 | nriso | 3 | memory 30 - 18 reserved < 15 + 16; NameRTS hold: 19 audit jobs waiting |
  | nriso-b1-dask-c2 | nriso | 3 | memory 30 - 18 reserved < 15 + 16; NameRTS hold: 19 audit jobs waiting |
  | nriso-b1-dask-c3 | nriso | 3 | memory 30 - 18 reserved < 15 + 16; NameRTS hold: 19 audit jobs waiting |
  | da-b1-sqlalchemy-c0 | audit | 1 | memory 30 - 18 reserved < 15 + 6 |
  | da-b1-sympy-c0 | audit | 1 | memory 30 - 18 reserved < 15 + 6 |
  | da-b1-sympy-c2 | audit | 1 | memory 30 - 18 reserved < 15 + 6 |
  | da-b1-xarray-c0 | audit | 1 | memory 30 - 18 reserved < 15 + 6 |
  | da-b1-xarray-c1 | audit | 1 | memory 30 - 18 reserved < 15 + 6 |
  | da-b1b-mwaskom__seaborn-c0 | audit | 1 | memory 30 - 18 reserved < 15 + 2 |
  | da-b1b-sympy__sympy-c0 | audit | 1 | memory 30 - 18 reserved < 15 + 6 |
  | da-b3-pytest-dev__pytest-c0 | audit | 1 | memory 30 - 18 reserved < 15 + 2 |
  | da-b3-pydata__xarray-c0 | audit | 1 | memory 30 - 18 reserved < 15 + 2 |
  | da-b1b-sphinx-doc__sphinx-c0 | audit | 1 | memory 30 - 18 reserved < 15 + 2 |
  | nriso-b1b-sympy__sympy | nriso (first) | 3 | cloud/sympy_next.sh: needs no audit job waiting (11 wait) and 80 GiB available (30) |
  | cj-nriso-b1-xarray-c0 | nriso (paused) | 3 | paused by loadguard since 2026-12-21T03:47:30Z; resumes when no audit job waits and load is at most 12 |
  | cj-nriso-b1-xarray-c1 | nriso (paused) | 3 | paused by loadguard since 2026-12-21T03:42:29Z; resumes when no audit job waits and load is at most 12 |
  | cj-nriso-b1b-sphinx-doc__sphinx-c0 | nriso (paused) | 3 | paused by loadguard since 2026-12-21T03:59:42Z; resumes when no audit job waits and load is at most 12 |
  | cj-nriso-b3-mwaskom__seaborn-c0 | nriso (paused) | 3 | paused by loadguard since 2026-12-21T03:50:39Z; resumes when no audit job waits and load is at most 12 |
  | cj-nriso-b3-pydata__xarray-c0 | nriso (paused) | 3 | paused by loadguard since 2026-12-21T03:55:41Z; resumes when no audit job waits and load is at most 12 |
  | cj-nriso-b3-sphinx-doc__sphinx-c0 | nriso (paused) | 3 | paused by loadguard since 2026-12-21T03:50:36Z; resumes when no audit job waits and load is at most 12 |
  
  waiting or held: 21
- 04:08Z loadguard: a paused NameRTS unit is resumed at CPU demand 12 also when the waiting audit jobs are held by memory (04:02Z: 11 of 16 CPUs busy, audits waiting for memory, paused units keep theirs).
- 04:08Z Design audit B3 flask rows: NOT REPRODUCED (stored missing), as in the trace (all 8 B3 flask trace rows were stored_missing: Track E keeps no stored selection for them). Kept aside by the audit's rule (9a); no action.
- 04:15Z Check. Cloud: ssh ok; no new failed unit; finished: da-b3-seaborn c0 and da-b3-pytest c0, exit 0 (B3 seaborn
  31 rows, B3 pytest 8 rows; the copy root). 18 audit units ran or run; loadguard paused da-b1-xarray c1 and c0 (CPU
  demand 23-32: the audit units use ~3 CPUs each), all six NameRTS units still paused; 16 of 16 CPUs busy, 63 GiB free,
  disk 269 GB free. B3 sympy audit 6 rows. PC: C: 30 GB; design audit at b1 pvlib 39/50, no failed unit; loops up.
- 04:45Z Check. Cloud: ssh ok; no new failed unit; finished with exit 0 since 04:15Z: da-b1-sympy c1 (0.71 h) and c3
  (0.89 h), da-b3-sphinx c0 (0.51 h, 83 rows). Rows so far: B1b xarray 90, B3 xarray 71, B1 dask 30+38, B1 sqlalchemy
  30+30, B3 sympy 21. 9.5 of 16 CPUs busy with 7 audit units and all 6 NameRTS units paused: resumed cj-da-b1-xarray-c1 by hand
  (loadguard resumes one unit per 4 min). 63 GiB free, disk 269 GB free. PC: C: 30 GB; design audit at b1 seaborn
  23/50, no failed unit; loops up.
- 05:10Z PC design audit units finished (05:06Z), all 12 exit 0: B1 812 rows (8 projects, all reproduced), B1b 50
  (pylint 40, flask 10, all reproduced), B3 35 (pylint 27 reproduced; flask 8 stored missing, kept aside as in the
  trace). Rows committed (results/design_audit/rows-b1/b1b/b3.jsonl). Held-out O2 runs started on the PC side slice
  (tmux dapcho, boto3 first); stored held-out rows unchanged (checked).
- 05:15Z Check. Cloud: no new failed unit; 14 audit units done, all exit 0 (since 04:45Z: B1 xarray c1, sqlalchemy c1
  and c2, sympy c2, dask c0 and c1, B3 xarray, B1b xarray and seaborn). Running: B1 sqlalchemy c0, sympy c0, xarray
  c0, B1b pytest, sphinx, sympy, B3 sympy (33 rows). No audit job waits; 6.3 of 16 CPUs busy, 71 GiB free: resumed by
  hand cj-nriso-b1-xarray-c1 cj-nriso-b1-xarray-c0
cj-nriso-b1b-sphinx-doc__sphinx-c0 cj-nriso-b3-mwaskom__seaborn-c0 cj-nriso-b3-pydata__xarray-c0 cj-nriso-b3-sphinx-doc__sphinx-c0  (still paused after: the rest, resumed by loadguard one per 4 min). B1b sympy NameRTS still first (needs 80
  GiB). Disk 268 GB free. PC: C: 30 GB; held-out O2 at fsspec (boto3 done).
- 05:50Z Check. Cloud: no new failed unit (the two sympy NameRTS units of 12-20 remain); 16 audit units done, all exit 0
  (since 05:15Z: B1 xarray c0, B1b sphinx); running: B1 sqlalchemy c0 (24 rows), B1 sympy c0 (12), B1b sympy (10),
  B3 sympy (43); no audit job waits. Disk 268 GB free, 76-84 GiB available. PC: C: 30 GB; held-out O2 at packaging
  26/50 (boto3, fsspec done).
  B1b sympy NameRTS: sympy_next.sh "started" it at 05:18Z, but its slot.sh waited behind disk.hold (loadguard's mirror
  of prio.hold, set 03:42Z for the waiters started before the prio rule), which had no exception for the job listed
  first. Given its slot by hand under the slot lock (registered 3 CPUs / 16 GiB like slot.sh, memory 79 GiB, demand
  10) and its waiting slot.sh ended; cjob.sh started cj-nriso-b1b-sympy__sympy-c0 at 05:46Z. slot.sh fixed: the job
  listed first is not held by the mirror.
  loadguard fixed: the hold applies only while an audit job waits or the job listed first has not started (it would
  otherwise have held every other NameRTS job for the whole sympy run), and rule (b) times audit waits only (05:32-
  05:44Z it paused B1 xarray c0, B3 sphinx and B3 seaborn NameRTS citing "audit jobs waiting 30 min" with none
  waiting); waiting jobs counted from slot.sh processes only. Hold lifted 05:48Z: the dask NameRTS waiters and the
  paused units now go by the load (16) and memory (15 GiB) rules; memguard freezes other NameRTS units before sympy.
  waittable.sh: same process filter; audit jobs waiting counted at the time of the table.
- 06:00Z Decisions (user, ~05:55Z):
  1. B1 sympy NameRTS isolation: recorded as "did not run (memory)". Measured need: NameRTS's isolation keeps one
     live process per test file, 610 test files x ~320 MB = ~195 GB per pair; the cloud machine has 125 GiB. No larger
     machine. NameRTS's B1 sympy result stays the stored single-process rows, labelled as such wherever reported. B1b
     sympy and B3 sympy isolation run on the cloud as planned (they fit). For the paper: on the projects where both
     modes ran, how isolated and single-process differ (complete cases, cases with no failing test selected, test-time
     share), so the single-process rows on B1 sympy are supported by data.
  2. Held-out trace rows (the "held-out O2" runs) exist only for section 13's ordering: their own folder, marked
     heldout; the cost audit (section 9, 9f), its counterfactuals and its candidate rules never read them; the audit
     report confirms this in one line.
  3. Part B, 9f-1 and candidates report now, from the rows that are in, pending projects marked; sent with the
     ordering smoke test.
- 06:15Z Design audit report, first part (user ~05:55Z): results/audit/DESIGN_AUDIT.md, design_audit.json,
  DESIGN_AUDIT_9f1_rows.md (design_audit_report.py, committed before its numbers). Cloud audit rows of the 17 finished
  units pulled, checked (exit 0, machine cloud, no error) and committed; side files to ~/proviso-work/v2/design_audit_cloud.
  Pending (units running, rows not used): B1 sqlalchemy, B1 sympy, B1b sympy, B3 sympy. 9a: 1523 rows equal; 1 differs
  (B1b sphinx-10673, equal in the trace: told to the user); 8 B3 flask rows have no stored selection. No candidate passes
  the bar (nearest: dropping k:pylint.lint.pylinter:MANAGER, 2.8 pts B1b, 2.6 pts B3 A, 0 visible lost).
  NameRTS isolated vs single-process: results/stats/NAMERTS_ISOLATED_VS_ONEPROCESS.md (nriso_compare.py), partial.
  Held-out O2: design_audit.py writes to results/ordering_heldout (53d3c731); ho_migrate moved networkx's 100 rows there.
  Fault found: for the 5 offline held-out projects v26_rerun re-executed itself in the network namespace and dropped the
  audit's hooks: their 05:07-06:03Z runs were Track E's plain rerun into the trace's test-output folder
  (~/proviso-work/v2/trace10/te-test-out/heldout, rows marked test; kept, not used); no stored row was touched
  (results/heldout clean, tag worktree unchanged). Fixed (design_audit.py enters the namespace itself); the 5 projects
  rerun from 06:06Z (tmux dapcho2), O2 rows confirmed.
- 06:20Z Check. Cloud: ssh ok. Failed: nriso-b1-dask-c3, oom-kill at 06:11Z (machine-wide OOM killer, unit peak 24.2
  GiB, while B1b sympy NameRTS started; memguard had frozen/thawed it at 05:58Z): transient, retried once (tmux
  retry-dask-c3, reserve 24 GiB instead of 16; old record kept as nriso-b1-dask.aside-oom-0611-c3.json; to check: the
  dask merge includes the retried chunk). The known sympy unit of 12-20 remains. Audit units finished, exit 0: B1
  sqlalchemy c0 (36 rows), B1 sympy c0 (26), B1b sympy (25); pulled, checked, committed; only B3 sympy runs (61 of 123).
  DESIGN_AUDIT.md regenerated (f9f16a03, b7fb9115, 84fab309): 1752 rows equal, no candidate passes; figures moved
  under 0.5 pts (MANAGER on B1b 2.8 -> 2.5). B1b sympy NameRTS running since 05:46Z (set-up, quiet log). 6.7-9.5 of
  16 CPUs busy, 73-79 GiB free, disk 267 GB free; loadguard keeps 4 NameRTS units paused (5-min demand 13.6 > 12);
  left so after the OOM: memory, not CPU, is the limit now. dask c0, c2 starting.
  PC: C: 29 GB; held-out O2 rerun: boto3, fsspec done (O2 rows written), packaging running; loops up.
- 06:50Z Check. Cloud: nriso-b1-dask-c1 oom-kill at 06:31Z (machine-wide, peak 24.3 GiB; dask chunks peak ~24 GiB
  each in isolation): transient, retried once (tmux retry-dask-c1, reserve 24 GiB; old record set aside). The dask
  merge would miss the retried chunks: cloud/remerge.sh (tmux remerge-dask) merges again when nriso-b1-dask and both
  retries end. loadguard paused B1b sympy NameRTS at 06:40Z as the youngest unit: resumed by hand, and loadguard now
  never pauses the job listed first. No new audit unit finished; B3 sympy audit 84 of 123 rows. 10.7 of 16 CPUs busy,
  53 GiB free, disk 266 GB free. PC: C: 29 GB; held-out O2 rows complete and committed (c22acc39, 600 rows); loops up.
- 07:15Z Check. Cloud: ssh ok; no new failed unit; nothing finished since 06:45Z. B1b sympy NameRTS past its set-up
  (07:04Z, init 4685 s), running its pairs, not paused. B3 sympy audit 107 of 123 rows. dask isolation chunks reach a
  CPU demand of 39 and ~24 GiB each: loadguard paused dask c0-c3 and B1 xarray c1 (demand over 16), memguard froze
  B1 xarray c0 at 14 GiB available (07:13Z); they resume by the rules. 8.1 of 16 CPUs busy, 45 GiB available, disk
  264 GB free. Retries of dask c1 and c3 running; remerge-dask waits. PC: C: 29 GB; no unit running; loops up.
- 07:45Z Check. Cloud: B3 sympy audit unit exit 0 (123 rows, all reproduced): pulled and committed; the cost audit is
  complete for Part B, 9f-1 and 9f-3 (DESIGN_AUDIT.md 73225d7a, design_audit.json cf58a7c8, 9f1 rows 3d9629d2):
  1875 rows equal, no candidate passes. Moved over 0.5 pts since 06:20Z (B3 sympy added): drop MANAGER on B3 A
  2.6 -> 1.8; fallback off: syntax on B3 A 1.2 -> 1.6 (lost visible unchanged at 1984). Told the user. ordering.py reads
  the cloud audit side files (32902f3f); `ordering.py all` started 07:45Z (tmux orderall). The dask c3 retry was
  OOM-killed again at 07:38Z (peak 24.2 GiB): kept aside, marked failed, not retried again; remerge-dask still waits for
  the c1 retry and will merge without c3. B3 seaborn NameRTS exit 0 (31 records), comparison regenerated (99529ec0,
  71a0bd47). 13.9 of 16 CPUs busy, 24 GiB available, disk 263 GB free. PC: C: 29 GB; loops up.
- 07:55Z Decision (user): B1 dask NameRTS chunk 3 (12 of 50 pairs, oom-killed twice, peak 24.24 GiB) is recorded as
  "did not run in isolation (memory)" (results/cloud/nriso_memory/b1-dask-c3.json, 6fadca88); its pairs use the stored
  single-process rows, labelled, as for B1 sympy; not retried. nriso_compare.py now shows per project how many pairs
  are isolated and how many single-process (memory / isolated run failed / not yet run); regenerated (ffe9c4a0,
  9614d5f6). The ordering D table and primary comparison go to the user as soon as `ordering.py all` ends; progress
  report at 09:45Z if it has not.
- 08:15Z Check. Cloud: ssh ok; no new failed unit. Memory: all 8 NameRTS units frozen by memguard (they hold 111 GiB:
  B1b sympy 35, B1 xarray c0 26 / c1 19, dask c2 14, others 1-7), MemAvailable 14 GiB, 0.1 of 16 CPUs busy. memguard's
  deadlock rule (user 12-21) stopped and requeued the youngest at 08:01Z: the dask c1 retry, after 1 of its pairs; its
  record said exit 0 "success" (systemctl stop), so it is set aside as nriso-b1-dask.aside-memguard-0801-c1.json with
  that note, and the chunk is requeued (tmux requeue-dask-c1, the finished pair skipped). remerge-dask restarted to wait
  for it. The deadlock rule frees memory one unit at a time; NameRTS progress is slow until the large units finish.
  Disk 263 GB free. PC: C: 29 GB; `ordering.py all` running 29 min (CPU-bound); loops up.
- 08:45Z Check. `ordering.py all` ended 08:32Z exit 0 (47 min): ORDERING.md 8ee94c27, ordering.json 05b25437; sent to
  the user (D tables B1, B1b, B3, held-out; primary comparison). Cloud: memory recovered (62 GiB available, B1b sympy
  NameRTS running at 40 GiB); 10.5 of 16 CPUs busy, CPU demand 24, loadguard paused dask c1 and c2. memguard's deadlock
  rule also stopped dask c0 (08:14Z) and c2 (08:26Z); nriso_cloud.sh requeued both (running again), but their stop left
  "exit 0, success" job records until the requeued runs end. Fixed: memguard marks the stop and cjob.sh records
  "stopped by memguard (deadlock rule); requeued", exit -2 (memguard.sh, cjob.sh committed; memguard restarted).
  Disk 263 GB free. PC: C: 29 GB; loops up.

## 09:25Z — cloud memory deadlock; warm-base evidence started

- Cloud: from 09:01Z memguard froze all 8 NameRTS jobs (MemAvailable 4 GiB; B1b sympy 57 GiB, B1 xarray c0 24 GiB and
  c1 13 GiB). At 09:15Z the deadlock rule stopped and requeued the youngest, B1 dask c1, which held 1 GiB, so nothing
  was freed; the next stops would have been dask c2 (5 GiB) and c0 (1 GiB), each losing its pair. Decision (b36993c0):
  the deadlock stop now takes the youngest frozen job whose memory reaches the 16 GiB line, passing over the sympy job
  listed first (nriso-first); if none is large enough, the youngest as before. Next stop expected ~09:35Z: B1 xarray
  c1 (13 GiB), requeued, its unfinished pair reruns. memguard restarted in tmux memguard (09:24:56Z).
- ITEM 1 (perf/warm-base, 534ba234): PC lane wbpc started 09:18Z (recordings first; pvlib and loguru done, key equal,
  0 base samples). Cloud wbcloud: 14 audit units queued behind the memory hold.
- ITEM 2: order_signals.py (492e016a) → ORDER_SIGNALS.md aa8a99c9, order_signals.json 583434e7.

## 09:35Z check

- Cloud (ssh fine): 8 NameRTS jobs all frozen by memguard, MemAvailable 4-6 GiB (B1b sympy 57 GiB, B1 xarray c0 24 and
  c1 13 GiB); load ~0; disk 262 GB free. B1 sympy c1 stays failed (memory, user decision). Requeued: B1 dask c1.
  14 warm-base audit units (wb-*) wait in slot.sh for memory (15 GiB + 4 or 8).
- Decision (065e26b2, user rule "audit before NameRTS"): while an audit job waits, memguard's line for thawing a
  NameRTS job alone and for the deadlock stop is 15 GiB + the smallest waiting reserve (19 GiB now), not 16. With
  b36993c0 the deadlock stop takes the youngest frozen job large enough to reach that line (not the sympy job listed
  first). Expected next: B1 xarray c1 (13 GiB) stopped and requeued; its unfinished pair reruns. memguard restarted.
- PC: wbpc recordings at datasette (IO-bound on sqlite fsync, progressing); C: 27 GB free; monitors re-armed
  (blha0qi33, bke21ik8c); timing blocks quiet; trace/statedeps/aftertrmain/cloudhandover2/cloudpull sessions present.

## 09:45Z check

- Cloud: 09:38:48Z deadlock stop took B1 xarray c1 (13 GiB, requeued); one audit unit started (wb-b3-seaborn), but at
  09:39Z memguard also thawed B1 dask c0 alone, which grew to 6 GiB and took the waiting audits' memory (14 GiB free,
  12 wb units waiting). Decision (this commit of cloud/memguard.sh): no NameRTS thaw of any kind while an audit job
  waits for memory; the deadlock stop (line 15 + reserve) frees room for the next audit. Load 4.6 of 16: memory-bound,
  nothing cleared to start. Disk 261 GB free. B1 sympy c1 failed (decided). Requeued: dask c1, xarray c1.
- PC: wbpc recordings done for pvlib, loguru, datasette (1027 s, IO-bound), pygments, sqlglot, seaborn, sphinx,
  pylint: every one key equal, 0 base samples. C: 26 GB free. Monitors live (blha0qi33, bke21ik8c). Nothing unpushed.
- Ordering follow-up committed and sent (ORDERING_FOLLOWUP.md c9bb63b9, json 8f2b4537; 0 of 700 T1 differ from
  ordering.json).

- 09:50Z: the memguard change above is commit bae9e7e1 (09:45Z attempt did not apply; memguard ran unchanged meanwhile).

## 10:15Z check

- Cloud: warm-base units done with exit 0: wb-b1b-seaborn, wb-b3-seaborn, wb-b3-pytest (rows all identical, no base
  sample; key equal on every row whose selection needed the base snapshot). Running: wb-b1b-sphinx, wb-b3-sphinx. 8 wait
  (the 8 GiB units: sympy, xarray, dask, sqlalchemy need 23 GiB free). memguard's 09:55Z deadlock stop requeued B1 dask
  c2; the next stop, at most one per 10 min, frees room for the 8 GiB units. NameRTS: 6 jobs frozen. Load 4.6 of 16,
  memory-bound. Disk 261 GB free; ssh fine.
- PC: all 12 B1 recordings done (sympy last), held-out started (networkx done); every one key equal, 0 base samples.
  C: 24 GB free. Monitors re-armed (b0tdu7rpx, bdscqeif6).

## 10:45Z check — environment locks held by frozen NameRTS jobs

- Found: wb-b1b-sphinx had waited from 10:12Z for the sphinx 3.5 environment lock, held by cj-nriso-b1b-sphinx-c0
  (frozen by memguard; while audits wait nothing is thawed, so it would never be released). wb-b1b-sympy waited the same
  way for sympy 1.8 (held by frozen cj-nriso-b1b-sympy-c0). The B3 units already ran in the environment copy root
  (v2-swecopy2, cloud/envcopy.sh); the B1b units did not.
- Decision (wb_cloud.sh a62dc4b7): every B1b unit also runs in the copy root. wb-b1b-sphinx (44 rows) and wb-b1b-sympy
  (0 rows) stopped while waiting for the lock, between cases, and relaunched in the copy root (tmux wbcloud2); rows
  already written are kept and skipped. wb-b1b-sphinx's job record, written by cjob.sh as "exit 0 success" after the
  stop, is set aside as jobs/wb-b1b-sphinx-doc__sphinx.stopped-lockwait.json with a note; it is not a completed run.
  Next time a unit is stopped by hand: cloud-queue/stopped/KEY first (cjob.sh records the stop).
- My withdrawal of the queued copy-root waiters raced: wb-b1b-xarray started at 10:45:32Z in the first root before I
  moved it; it holds xarray 0.12 itself, no frozen job holds an xarray lock, so it continues there (15 rows).
- Running: wb-b1-dask, wb-b1-sympy, wb-b1-xarray, wb-b1b-xarray; waiting: wb-b1-sqlalchemy, wb-b3-xarray, wb-b3-sympy,
  wb-b1b-sphinx, wb-b1b-sympy. Done: 6 units, every row identical.
- PC: replays of the 8 PC B1 projects under way (pygments 48/52 at 10:44Z), every row identical, 0 base samples.
  C: 23 GB free.

## 11:00Z — C: writes; warm-base replay moved to the cloud; B1c declared

- User: C: fell from 30 to 23 GB today. Cause: the WSL disk (ext4.vhdx on C:, 348 GB file, grows on new writes and
  never shrinks; no compaction per the user's rule). Files written today in WSL: ~4.5 GB, mostly my warm-base lane
  (warm_base/rec 1.5 GB this morning; the replay lane then wrote ~105 MB/min: tree checkouts and base-snapshot exports),
  then trace10 test output (0.3 GB), statedeps (0.3 GB), design-audit side files and checkout trees; /tmp 0.4 GB.
  Windows-side Temp and Research: ~1 MB. A 2-minute sample showed the replay lane as the only heavy writer.
- Decision: the PC replay lane moved to the cloud (cloud/wb_cloud_moved.sh ce7b3f6e: B1 seaborn's 22 pairs without a PC
  row, B1 sphinx, B1 pylint, B1b/B3 pylint and flask). Held-out stays on the PC (selections in the PC's network
  namespace): lanes/wb_pc_ho.sh 5f2bd260 in tmux wbpcho.
- Fault (mine): ending lanes/wb_pc.sh closed its tmux pane and the hangup stopped the B1 seaborn replay at pair 28 of 50,
  mid-pair. Selection replay only (no test run); every row file ends on a whole line; the interrupted pair has no row
  and is among the 22 the cloud replays. Rule kept from now on: stop a lane only between projects, without closing the
  pane of a running job.
- B1c: B1C_PREREG.md 4f16d9fe (user's text and addition verbatim; history rule for all 12 projects, user's choice).

## 11:21Z — B1c plain runs started on the cloud

- User (≈11:10Z): cap 200 kept (the 4 days meant wall-clock); plain runs of core and extension in parallel on the cloud,
  up to 10 at once, 15 GiB free, cores of all 12 first, longest suites spread; B1c before NameRTS (NameRTS paused as
  needed, resumes afterwards); warm-base replays keep their slots; stop and report if the plain runs project to more
  than 3 days on the clock after the first 20 candidates.
- Driver b1c.py d7b9068e, scheduler cloud/b1c_sched.py cb9ecff4, candidate lists (12 commits), B1C_PREREG.md 23f454c5
  (driver commit and environment copies listed before the first run). pygments/sqlglot run in venv-b1c-86 (a copy
  without httpx/httpcore: B1's hash 7c1d39129f10abf7); the shared environments are unchanged.
- Started 11:20Z in cloud tmux b1c: 10 units (kind audit), waiting for memory: the 5 frozen NameRTS units hold ~95 GiB;
  memguard's deadlock rule requeues them one by one (never nriso-first), loadguard's hold keeps new NameRTS back.

## 11:25Z — check

- Cloud (ssh ok): CPU ~12.4 of 16 busy (warm-base replays; 5 NameRTS units frozen); MemAvailable 12 GiB, under 15: the
  5 frozen NameRTS units hold ~95 GiB, the 10 B1c units wait; memguard's deadlock rule (10 min, from ~11:20Z) requeues
  the youngest frozen unit with enough memory, never nriso-first. Disk 261 GB free. Failed units: only the known
  cj-nriso-b1-sympy-c1 (12-20, did not run: memory, user's decision) and nriso-b1-dask c3 (OOM, kept aside, user's decision).
- PC: idle (load 0.6); trace complete (12-20 20:46Z, merged); loops present (statedeps, aftertrmain, cloudhandover2,
  cloudpull); monitors armed; C: 22 GB free. Held-out warm-base replays finished 11:21Z: 600 rows, all identical.
  Committed: warm_base/rec.jsonl, replay-b1.jsonl (568 PC rows, all identical), replay-heldout.jsonl.

## 11:50Z — check

- Cloud (ssh ok): B1c 5 of 10 units running (sqlalchemy r0-r2, sympy r0-r1), 5 waiting (dask r0-r1, xarray r0, sympy
  r2 and one more) beside 6 warm-base units waiting (reserves 4-8 GiB); 3 warm-base replays running (b1 sphinx, b1
  sympy, b3 sympy); b1b pylint and flask finished (exit 0). CPU ~12.6 of 16 busy. MemAvailable 10-20 GiB: the 5 frozen
  NameRTS units hold ~95 GiB. memguard's deadlock rule has not fired because MemAvailable keeps returning above its
  18 GiB line (each time a unit ends; the timer restarts); it fires once the waiting units hold the memory under the
  line for 10 min. Decision: left to the rule (a NameRTS unit stopped by hand would lose its case in flight; the rule
  is the one the user accepted). Disk 260 GB free. No new failed unit. No B1c row yet (first sqlalchemy/sympy suites
  take 20-60 min per pair with S and F).
- PC: idle (load 0.0); loops present; monitors re-armed 11:36Z; C: 22 GB free; nothing to pull.

## 11:52Z — user overrule: NameRTS stopped for B1c; guards changed; sympy B1c held

- User: stop the five frozen NameRTS jobs now and requeue them (stop marker first); until B1c's plain runs end,
  NameRTS only after all 10 B1c slots and the warm-base replays run, with 25 GiB kept free; never frozen to wait,
  stopped and requeued at once; the guard stops the youngest NameRTS at once when a B1c run or warm-base replay waits.
- Done: cloud/slot.sh 3505bfce, cloud/memguard.sh fffaefb4, cloud/loadguard.sh 08b29639 (both guards restarted
  11:51Z). The five stopped 11:51-11:52Z (b1b sympy by the new memguard rule, the other four by hand); MemAvailable
  104 GiB after. Their runners requeue them (cloud/nriso_cloud.sh); they start again only under the new slot rule.
- Fault found: the stopped jobs' records read "exit 0, success": their cjob.sh had started before the stop-marker check
  (08:50Z), so the marker was never read. The same holds for the deadlock stops of 08:14, 08:27, 09:38, 09:55, 10:22Z.
  Records kept as they are, each with a .note.json beside it ("stopped and requeued, not a finished job"); the 9
  unconsumed markers set aside (stopped-consumed-*), so the relaunched jobs (new cjob.sh) are not recorded as stopped
  when they finish.
- B1c sympy: rank 1's plain run at the parent timed out at 1,800 s on the cloud (B1's PC run of sympy's suite: median
  ~1,150 s, max 1,709 s). The cloud runs slower; at B1's 1,800 s most sympy pairs would be marked ineligible for a
  reason of the machine, not the commit. New sympy runs held 11:54Z (its candidates.json set aside as
  candidates.json.held on the cloud; restored when decided); ranks 0, 2 run to their end (not stopped mid-pair); rank
  3, started before the hold, ends without a row. Question to the user: the suite limit on the cloud.

## 12:15Z — check

- Cloud (ssh ok): B1c 8 of 10 running (sqlalchemy r0-r2, dask r0-r2, xarray r0, sympy r2), 2 waiting for CPU
  (sqlalchemy r3; sympy r3, which ends without a row: sympy held). CPU 100% busy (16 of 16): CPU, not memory, is the
  limit now (dask's units see 12 CPUs as in B1's checks). MemAvailable 99 GiB. No NameRTS unit running (all requeued,
  waiting under the B1c rule); warm-base replays running: b1 sympy, b1 seaborn, b3 sympy, b3 xarray; waiting: b1
  sqlalchemy, b1 pylint, b1b sympy, b3 pylint. Disk 260 GB free. Failed units: only the known b1 sympy NameRTS c1.
- B1c rows so far: sympy ranks 0 and 1, both "the suite timed out at the parent" at 1,800 s (held; user's decision on
  the cloud suite limit asked). No other row yet (sqlalchemy r1 running 45 min). No 3-day projection possible yet.
- PC: idle; loops present; monitors re-armed 12:08Z; C: 22 GB free.

## 12:30Z — user: B1c suite limit 3,600 s; 8 at once; NameRTS row check

- B1C_PREREG.md eeec25a5 (pushed before the hold was released): the change of 21 December, before any tool ran:
  3,600 s for every project (reason: the cloud runs several suites at once and is slower per run; eligibility must not
  depend on machine load); a 3,600 s timeout reruns once with at most 4 plain runs active, a second is final ("timeout
  twice"); rows timed out under 1,800 s superseded and rerun; 8 at once; RESULTS.md to state that test-time shares come
  from plain runs on a loaded machine, each tool against the same plain run of the same pair.
- b1c.py 90c62f4b, cloud/b1c_sched.py a4456f21. The old scheduler is frozen in its own scope (b1c-sched-old.scope; its
  job wrappers are its children, so ending it would hang them up); the new one (tmux b1c2) reads the runs in flight
  from the job wrappers and adopted the 9 then running. Sympy hold released 12:25:44Z. Superseded (kept, listed in
  superseded.jsonl): sympy ranks 0, 1, 2 and dask ranks 0, 1 (all "timed out at the parent" under 1,800 s): dask too
  exceeds 1,800 s on the cloud. Runs started before the change keep 1,800 s (sqlalchemy 3,600 s); a timeout among them
  is superseded the same way.
- xarray rank 0 (95a37d95fbc6): "does not build here": the plain run at the parent crashed (signal 11) twice, in the
  same test both times (xarray/tests/test_duck_array_ops.py::test_push_dask), after ~1,000 s each. B1's rule, applied
  unchanged: ineligible (reported to the user).
- User: before NameRTS results are merged into any table, check that each job recorded as success has as many rows as
  cases given. cloud/nriso_verify.py (committed); run 12:29Z on the 5 merged jobs on the PC: none short
  (results/cloud/nriso/VERIFY.md). It is run again before every merge.

## 12:50Z — check; B1c new starts stopped (user's 3-day rule), runs in flight continue

- Cloud (ssh ok): CPU 99% busy; MemAvailable 93 GiB; disk 260 GB free; no new failed unit (only the known b1 sympy
  NameRTS c1). NameRTS: all requeued, none running (B1c rule).
- B1c candidates with an outcome: 12, none usable for timing: sympy ranks 0-2 and dask ranks 0-2 timed out at the
  parent at 1,800 s (superseded); sqlalchemy ranks 0-2 timed out at the parent at 3,600 s (first timeouts: due a
  second run at 4 active); xarray rank 0 crashed twice (signal 11, same test). B1's PC runs of these suites: sqlalchemy
  median 1,271 s, max 1,733 s; dask max 1,137 s; sympy max 1,709 s. So the cloud, as loaded, is at least 2.1 times
  slower per run than the PC (sqlalchemy: over 3,600 s against at most 1,733 s).
- CPU per unit over 20 s at 12:45Z: the 6 warm-base replays used 11.1 of 16 CPUs; the 4 B1c runs then active 4.2
  (the other 4 waiting for CPU). The machine has 8 physical cores (16 threads).
- Projection: B1c's plain runs were estimated at ~389 run-hours at PC speed (core ~214, extension ~175); at 2.1 times
  slower and 8 at once that is at least ~100 h on the clock (4.2 days), over the user's 3-day line, and more while the
  warm-base replays hold most of the CPU. Per the user's rule 3: stopped and reported with the numbers. The
  scheduler (tmux b1c2) ended 12:47Z, so no new B1c run starts; the 8 runs in flight continue to their end (their job
  wrappers run in their own sessions; checked: 8 before and after). The frozen old scheduler keeps the B1c-first rule
  for NameRTS until the user decides.
- Found: the scheduler would start a timeout's second run only when 3 or fewer runs were in flight, while it kept
  filling 8: the second runs would have waited indefinitely. To be fixed (stop new runs while one is due) before
  restart.
- PC: idle; loops present; monitors re-armed; C: 22 GB free.

## 13:05Z — user: B1c on both machines, one machine per project

- B1C_PREREG.md ea9e37b5 (amendment "Machine", verbatim, with its details; pushed before the restart).
- b1c.py e4a14ac3 (one machine per project; PC: B1's limits, a timeout final as in B1; rows on the other machine
  superseded; xarray pinned to one CPU; outputs gzipped after each row, tree removed), cloud/b1c_sched.py b12cf80f +
  room fix (8 busy cores with the replays, measured from their cgroups; no B1c start while a replay waits; a timeout's
  second run: no new run until 3 or fewer are in flight, then it starts, at most 4 while it runs), lanes/b1c_pc.py
  60749810 (6 at once = the PC's physical cores; timing block: start nothing, freeze runs, a paused run that times out
  is superseded and rerun; C: under 14 GB: hold and alert).
- Superseded (kept, reason in superseded.jsonl): sympy ranks 0-2, dask 0-2 and 4, sqlalchemy 0-2 (timeouts, cloud;
  10) and xarray rank 0 (crash, cloud): reason load / project moved. The user's count was 12 timeouts; the rows show 10
  timeouts and 1 crash at 13:00Z. Cloud runs of the moved projects still in flight (started before) finish; their rows
  are superseded the same way and copied to the PC.
- PC: tmux b1cpc, started 12:59Z: sqlalchemy r0-r1, dask r0-r1, sympy r0-r1 (6). Cloud: tmux b1c3 (12:58Z), the nine
  projects; no new run yet: the replays use the cores (replays first). NameRTS held on the cloud (rules unchanged).
- Projection: from the first 10 finished candidates on each machine (watch running).

## 13:20Z — check; NameRTS restarted on the cloud through a gap in the hold: closed

- Cloud (ssh ok): CPU 77% busy, MemAvailable 77 GiB, disk 260 GB free; failed units: only the known b1 sympy NameRTS c1.
  Replays running: b1 sqlalchemy, b1 sympy, b1b sympy, b3 sympy (b1 pylint, b1 seaborn, b1 sphinx, b3 pylint, b3 xarray
  finished since 12:45Z, exit 0). B1c cloud: no run of the nine started yet (replays plus the 5 earlier runs in flight
  fill the 8 cores); in flight from before: xarray r1 and the moved projects' sqlalchemy r3, r4, sympy r0, r1.
- Fault (mine): three requeued NameRTS jobs (b1 xarray c0, b1b sphinx, b1b sympy) started 13:01-13:14Z. The slot rule
  held NameRTS back only while a B1c run or a replay waited in the slot queue; the new B1c scheduler holds its runs
  itself, so nothing waited. Closed: cloud/slot.sh (no NameRTS start while the B1c scheduler runs or any replay runs
  or waits) and cloud/memguard.sh (a NameRTS unit running then is stopped and requeued); restarted 13:14Z; the three
  stopped 13:14-13:15Z and requeued, records read "stopped ... requeued" (cjob.sh's wording says "deadlock rule").
- PC: B1c 6 runs (sqlalchemy r0-r1, dask r0-r1, sympy r0-r1), load ~6, MemAvailable 15 GiB, C: 22 GB free; no timing
  block; loops present; monitors re-armed.

## 13:50Z — check

- Cloud (ssh ok): CPU 65% busy (~10 of 16), MemAvailable 73 GiB, disk 260 GB free; failed: only the known b1 sympy
  NameRTS c1. NameRTS: none running (memguard stopped b1 xarray c1 at 13:16Z under the hold). Replays running: b1
  sqlalchemy, b1 sympy, b1b sympy, b3 sympy.
- B1c cloud: no run of the nine started since the split: the 8-core budget is taken by the replays (~4-6 CPUs) and by
  4 runs of the moved projects started before the split (sqlalchemy r3, r4 since 12:49Z; sympy r0 since 12:53Z, r1
  since 12:38Z, 3,600 s limit). Their rows will be superseded (the projects run on the PC). Stopping them mid-pair is
  against the standing rule: asked the user.
- Rows of the nine so far: seaborn r0 ok (base 637 s on the cloud; B1's PC mean 282 s); xarray r1 crashed at the parent
  twice (signal 11) in the same test as r0 (test_duck_array_ops.py::test_push_dask) at another commit: started before
  the amendment, unpinned: superseded (load), runs again pinned. The same test failing at two commits suggests the
  cloud's environment, not the commits; the pinned runs will show it.
- PC: 6 B1c runs (no row yet: started 12:59Z), load ~7, MemAvailable 16 GiB, C: 22 GB; no timing block; loops present.

## 14:05Z — user: leftover cloud runs stopped; standing permission; xarray rule

- User (13:55Z): stop the four leftover cloud runs of the moved projects; standing permission to stop, without
  asking, any run whose rows will be superseded or discarded whatever it shows (stop marker first, partial rows kept
  and marked, a line here); not for runs whose results we intend to use. xarray: if the pinned runs still crash in
  test_duck_array_ops.py::test_push_dask at two different commits, it is the cloud environment: move xarray whole to
  the PC (amend B1C_PREREG.md before any tool runs on it), never mark commits ineligible for a machine-specific crash.
- Done 13:56Z: sympy r0-a2 and r1-a2 stopped (marker first); partial rows kept, status "stopped", why "stopped:
  project moved to the PC"; trees removed; note files beside the job records (cjob.sh's fixed text says "deadlock rule").
- Error (mine), corrected: sqlalchemy r3 and r4 had already ended by themselves at 13:49Z (timed out at the parent,
  3,600 s; rows written). My stop step wrote "stopped" rows for them too without checking; those two rows are
  superseded ("written in error ... it was not stopped") and their note files corrected. Nothing else touched.
- All cloud rows of sqlalchemy, dask and sympy copied into the PC's plain.jsonl (superseded there by b1c_pc.py: wrong
  machine).
- Cloud B1c of the nine started (13:49-13:58Z): seaborn r1, xarray r0-a2, r1-a2 (the two pinned reruns of the crashes,
  CPUs 0 and 1) and xarray r2 (CPU 2). Replays running: b1 sqlalchemy, b1b sympy, b3 sympy (b1 sympy done).

## 14:20Z — check

- Cloud (ssh ok): CPU ~71% busy, MemAvailable 32 GiB (b1 sqlalchemy replay 21 GiB), disk 260 GB free; failed: only the
  known b1 sympy NameRTS c1; NameRTS held (none running). Replays running: b1 sqlalchemy, b3 sympy (b1b sympy done).
  B1c cloud, 6 runs: seaborn r1, xarray r0-a2, r1-a2, r2 (pinned, CPUs 0-2), pylint r0, datasette r0. Finished
  candidates of the nine: 1 (seaborn r0).
- PC: B1c 6 runs; first rows (machine pc): sympy r0 ok (base 1,204 s, breaking), sympy r1 ok (1,210 s), dask r0 ok
  (1,011 s), dask r1 ok (1,008 s). B1's PC medians: sympy 1,141 s, dask 971 s (6 runs at once now: +4-6%). Load ~6,
  MemAvailable 16 GiB, C: 22 GB, no timing block, loops present, monitors re-armed.

## 14:50Z — check

- Cloud (ssh ok): CPU ~68% busy, MemAvailable 117 GiB, disk 259 GB free; failed: only the known b1 sympy NameRTS c1;
  NameRTS held. Replays: only b3 sympy still running (b1 sqlalchemy and b1b sympy ended). B1c cloud, 7 runs: datasette
  r0, pylint r2, seaborn r2, r3, xarray r0-a2, r1-a2, r2 (pinned). Finished of the nine: 4 (seaborn r0, r1; pylint r0,
  r1, all ok). The xarray pinned reruns have not finished (started 13:49Z).
- PC: 8 rows, all ok (sympy r0 breaking): sympy 1,204/1,210 s, dask 1,008-1,028 s, sqlalchemy 1,571/1,592 s base
  (B1 PC medians 1,141 / 971 / 1,271 s: +5% / +5% / +24% with 6 at once). Load ~11 (6 pytest + their workers?
  plain runs are single-process: other lanes), MemAvailable 17 GiB, C: 21 GB, no timing block, loops present.

## 15:20Z — check; xarray reruns pass (load); pylint harness fault fixed

- xarray: the two pinned reruns of the crashed candidates finished: rank 0 ok (base 1,674 s), rank 1 ok (1,544 s); no
  crash. The signal-11 crashes in test_push_dask were the earlier arrangement (load, unpinned); xarray stays on the
  cloud, pinned. No commit marked ineligible.
- pylint fault (harness, found 15:14Z): ranks 3-9 each ended in seconds with "environment hash 7ac034ddb9203f07 is not
  B1's bb3742ef662846f2" (13 error rows; ranks 3-8 "left out" by the two-error rule). Cause: B1's harness
  (nrbench.sync_pinned_test_deps) installs each pylint commit's pinned astroid into the project's environment; rank 2
  installed astroid 3.3.8 at 14:39Z, and from then on B1c's check saw a changed hash. Checked on the cloud: the
  environment with astroid set back to B1's 4.0.0a0 hashes to bb3742ef662846f2 exactly; nothing else differs. The
  three pylint runs so far ran one after another (14:05-14:55Z), so no run's environment changed under it.
  Fix (research/ only): b1c.py compares with the synced package at B1's version and records the astroid found;
  cloud/b1c_sched.py runs pylint one at a time (two at once would change astroid under each other) and does not count
  superseded error rows. pylint held 15:14-15:16Z (candidates.json aside), the 13 error rows superseded (harness
  fault), the ranks run again. Scheduler restarted 15:16Z (adopted 7 runs).
- Cost: pylint one at a time: ~950 s per candidate on the cloud, so 50 candidates ~13 h, 200 ~53 h; in the
  projection.
- Cloud: CPU ~95% busy (7 B1c runs + b3 sympy replay), MemAvailable 118 GiB, disk 260 GB; failed: only the known b1
  sympy NameRTS c1; NameRTS held. Replays b1 sqlalchemy, b1 sympy, b1b sympy ended exit 0; b3 sympy running.
  Finished of the nine: 7 (seaborn 0-2, pylint 0-2, xarray 0-1 pinned; xarray 0, 1 earlier rows superseded).
- PC: 10 rows, all ok (sympy r0 breaking); 6 runs; MemAvailable 15 GiB, C: 21 GB; no timing block; loops present.
- Correction (15:25Z): finished candidates of the nine at 15:20Z were 8 (seaborn 0-2, pylint 0-2, xarray 0-1), not 7.

## 15:55Z — check; first slowdown and projection (user item 4, 13:55Z)

Rows counted (eligible, not superseded): PC 13 (sympy 4, dask 6, sqlalchemy 3); cloud 13 (seaborn 5, pylint 4, xarray 3,
datasette 1). Base suite (median) against B1's PC median for the same project; pair = wall time of one candidate.

| machine | project | n | base s | B1 PC s | x | pair s | breaking |
|---|---|---|---|---|---|---|---|
| PC | sympy | 4 | 1,206 | 1,141 | 1.06 | 3,657 | 1 |
| PC | dask | 6 | 1,026 | 970 | 1.06 | 3,072 | 1 |
| PC | sqlalchemy | 3 | 1,592 | 1,256 | 1.27 | 4,946 | 0 |
| cloud | seaborn | 5 | 511 | 284 | 1.80 | 2,013 | 3 |
| cloud | pylint | 4 | 323 | 147 | 2.20 | 951 | 0 |
| cloud | xarray | 3 | 1,544 | 543 | 2.84 | 4,766 | 1 |
| cloud | datasette | 1 | 1,726 | 119 | 14.5 | 5,390 | 0 |

- Cloud, at its 8-core budget: 1.8-2.8x the PC (median 2.2x) except datasette, 14.5x: its test time is spread over
  many tests at ~15 s each (test_permissions, test_html, test_table_*), not one hang; name lookups on the cloud are
  fast (0.05 s); cause not found yet. loguru, pvlib, pygments, sqlglot, sphinx: no row yet (estimated at 2.2x).
- Projection (candidates per project are not known until the walks stop: 50 at least, 200 at most; 15 breaking stops
  the extension):
  PC (6 at once, from 13:00Z): 50 each 27 h (12-22 ~16:00Z); 100 each 54 h (12-23 ~19:00Z); 200 each 108 h (12-26
  ~01:00Z). At the breaking rates so far (sympy 1/4 -> ~60, dask 1/6 -> ~90, sqlalchemy 0/3 -> 200): ~69 h, 12-24 ~10:00Z.
  Cloud (8 cores, from 13:50Z): 50 each 27 h (12-22 ~17:00Z); 100 each 54 h; 200 each 108 h (12-26 ~02:00Z); with
  datasette at 2.2x instead: 19 / 38 / 77 h. pylint one at a time: 200 x 951 s = 53 h, inside these.
- Step-3 estimate for the tool runs: not made yet (needs each project's candidate count; follows the first frozen list).
- Asked the user about datasette (stay on the cloud at 14.5x, or move to the PC).
- Checks: cloud ssh ok, CPU ~70%, MemAvailable 117 GiB, disk 260 GB, failed only the known b1 sympy NameRTS c1,
  NameRTS held, b3 sympy replay running; PC 6 runs, MemAvailable 15 GiB, C: 21 GB, no timing block, loops present.

## 16:20Z — check

- Cloud (ssh ok): CPU ~43% busy (the 8-core budget: 7 B1c runs + b3 sympy replay), MemAvailable 116 GiB, disk 259 GB;
  failed: only the known b1 sympy NameRTS c1; NameRTS held. Eligible rows of the nine: seaborn 7 (3 breaking), pylint
  5 (1), xarray 3 (1), datasette 1; loguru, pvlib, pygments, sqlglot, sphinx not started (the scheduler starts the
  longest suites first). pylint reruns after the fix pass the environment check. Datasette: still on the cloud,
  waiting for the user.
- PC: eligible rows sympy 6 (1 breaking), dask 6 (1), sqlalchemy 4 (0); 6 runs; MemAvailable 16 GiB, C: 21 GB; no
  timing block; loops present; monitors re-armed.

## 16:50Z — cloud stopped for the machine type change; datasette's temporary folder; warm-base differences

- User (16:3xZ): datasette stays on the cloud, check TMPDIR; then: machine type to c2d-standard-32, stop at clean points.
- Stopped 16:35-16:41Z, marker first: xarray r6, r7, r8, seaborn r8, r9, pylint r7, datasette r1 (partial rows kept);
  xarray r3 finished; the B3 sympy replay stopped after a finished row (113 of 123). Pulled and pushed: 260 files, sha256
  equal. Note: results/cloud/RESUME_C2D.md. The PC's 6 runs continue.
- datasette: confirmed, TMPDIR was on the disk (harness fault of b1c.py). Fixed; both rows superseded. Settings audit of
  the nine projects: results/b1c/SETTINGS_AUDIT.md (also fixed: xarray r3 and r6 shared CPU 0, my restart of the
  scheduler at 15:16Z; sqlglot's malloc setting; 12 visible CPUs; the PC's open-file limit).
- Warm-base replays (evidence c), found while verifying: 29 cloud rows not marked identical. B3 flask 8: no stored
  selection to compare with. B1b pylint 20: 19 differ only in the tree's folder name inside test ids; 1 does not reduce to
  that. B3 sphinx 1: sphinx-11503 / 20241103_OpenHands-CodeAct-2.1: 36 tests selected against 135 stored. The last two are
  UNEXPLAINED and open; by the user's rule one unexplained difference means the change is not adopted. Earlier entries
  here that called the replays "finished, exit 0" did not look at this.

## 16:55Z — user decisions; the two differing warm-base rows (times in the entry before this one ran ~6 min ahead)

- User: the 21 plain runs of the old cloud machine (seaborn 8, pylint 7, xarray 6) are superseded and run again on
  c2d-standard-32; a pair's plain run and tools come from one machine type (B1C_PREREG.md amendment). Four test runs
  (xarray pinning, sqlglot allocator, 12 visible CPUs, datasette tmpfs) come before the queue resumes.
- Rule from now on (user): a replay is reported finished only after its rows are compared.
- warm_onoff.py (three times off, three times on, PC, same stored inputs), results/warm_base/ONOFF.md:
  - B3 sphinx-11503 (OpenHands): all six runs 36 tests, the same set; stored 135. Off differs from the stored row too:
    a KNOWN NON-REPRODUCING ROW of v2.6.0 (the two traces, PC and cloud, did not reproduce it either). Nothing varies
    between runs now: one changed import-time name, sphinx.util.requests:_session. The stored run counted three; it did
    not store which two more, so what made them differ that once cannot be recovered from the stored files.
  - B1b pylint-4492: all six runs 1,199 tests, equal to the stored row. The cloud's difference is not the switch: the
    cloud replay ran in a copied work folder (PROVISO_WORK=v2-swecopy2), so the harness's rename of the tree path in the
    stored map (v26_rerun.retree matches the work folder's own path) did not apply. That moves the edited functions'
    share from 89.74% to 90.36%, over the 90% full-suite shortcut (V26_GATE.md, closed 2026-12-18). Shown on the PC: with
    another folder path, off and on both give the full suite (results/warm_base/altpath/).
  - pylint-4492 is not one of the 2 differing rows of the 183-of-186 check. Those are the B1 v2.5.1 redo rows
    38b63ac1d9c1 S (118 / 107) and c66868215665 S (861 / 850), both pylint. Correction: PAPER_CHECKS.md's list also names a B1b pylint
    row from its earlier attempt; that is pylint-4175 (54 / 63), whose latest result agrees.
  - B1b pylint, 19 rows: identical after normalising the tree's folder name (same missing cause). All 20 are being
    replayed from the original path on the PC for a direct comparison (unit warm-pylint20).

## 17:10Z — cloud back as c2d-standard-32; settings tests; queue restarted

- Alias updated (user's address); host key equal to the saved one. 32 CPUs, 16 cores (AMD EPYC 7B13), 125 GiB, disk 484 GB
  with 262 GB free; the 13 environments equal the baseline taken before the stop; queue folders intact; offline
  namespaces checked again (netns_probe ok); siblings are CPU n and n + 16.
- One test run each, through the scheduler's own launch path: xarray r0 and r1 started by separate processes got CPUs 0
  and 1; sqlglot r0's pytest has MALLOC_ARENA_MAX=96; seaborn, sqlglot and datasette runs see 12 CPUs; datasette r0's
  TMPDIR is tmpfs. sqlglot r0 (base 68 s) and datasette r0 (base 78 s; 1,726 s on the disk) finished, exit 0. These runs
  count (the settings were right); the xarray and seaborn ones went on under the scheduler.
- Restarted 17:05-17:06Z: guards, wbcloud (B3 sympy 10 left, B1b xarray's job record), b1c3 (16 busy cores with the
  replays). slot.sh's and loadguard's limit was already 16 running tasks, which is the new core budget: not changed.
  NameRTS stays held. The runs' stored outputs from the old machine: moved to <project>/b1c-old-machine on both sides.
- New PC loop b1cpull (lanes/b1c_pull.sh): every 20 min the cloud's B1c and replay rows, sha256, commit, push.
- B1b pylint's 20 rows replayed from the original path (PC): 20 of 20 identical to the stored selections. They replace the
  cloud's 20 in the warm-base report (both kept).

## 17:39Z — warm-base evidence complete; base times and projection

- Every replay row compared (results/warm_base/WARM_BASE.md): B1 1,216 of 1,216, B1b 295 of 295, held-out 600 of 600, B3
  365 of 366 identical; the one is sphinx-11503 (does not reproduce in v2.6.0; off = on, 3 + 3 runs). The 8 B3 flask rows
  have no stored selection: off and on give the same result on all 8 (flask8/). Unit tests on the branch: 390 passed, 3
  skipped. Not adopted by me: the diff and the evidence go to the user; no tag.
- Base times and projection (b1c_projection.py):

```
== PC at 2026-12-21T17:39:45Z
sympy       eligible  8/ 8  base   1210 s  B1 on the PC  1141 s  x1.06  pair  3690 s  breaking 2
dask        eligible 10/10  base   1030 s  B1 on the PC   970 s  x1.06  pair  3108 s  breaking 3
sqlalchemy  eligible  6/ 6  base   1702 s  B1 on the PC  1256 s  x1.36  pair  5095 s  breaking 0
  50 candidates each:   23.3 h -> 22 Dec 16:58Z
  100 candidates each:   50.8 h -> 23 Dec 20:30Z
  200 candidates each:  105.9 h -> 26 Dec 03:33Z
  sympy 60, dask 50, sqlalchemy 200: 60.4 h -> 24 Dec 06:03Z
== cloud at 2026-12-21T17:39:45Z
datasette   eligible  8/ 8  base     80 s  B1 on the PC   119 s  x0.68  pair   252 s  breaking 1
loguru      eligible  4/ 4  base     92 s  B1 on the PC    78 s  x1.17  pair   258 s  breaking 1
pvlib       eligible  1/ 1  base     87 s  B1 on the PC    58 s  x1.51  pair   282 s  breaking 1
pygments    eligible  1/ 1  base     19 s  B1 on the PC    20 s  x0.97  pair    61 s  breaking 0
pylint      eligible  2/ 2  base    183 s  B1 on the PC   147 s  x1.25  pair   553 s  breaking 0
seaborn     eligible  3/ 3  base    243 s  B1 on the PC   284 s  x0.86  pair   985 s  breaking 2
sqlglot     eligible  4/ 4  base     93 s  B1 on the PC    75 s  x1.25  pair   314 s  breaking 0
xarray      no finished pair
sphinx      eligible  4/ 4  base    115 s  B1 on the PC   100 s  x1.15  pair   349 s  breaking 0
xarray      pair taken as 2600 s (base about 780 s from the runs' files)
  50 candidates each:    7.4 h -> 22 Dec 01:02Z  (pylint alone 7.4 h; the others together 4.7 h)
  100 candidates each:   15.1 h -> 22 Dec 08:43Z  (pylint alone 15.1 h; the others together 9.6 h)
  200 candidates each:   30.4 h -> 23 Dec 00:06Z  (pylint alone 30.4 h; the others together 19.5 h)
```

## 17:41Z — check

- Cloud: 12 B1c units active, more waiting for room, 0 failed, no error or skip row since the restart; about 12 CPUs busy
  of the 16-core budget, 113 GiB available, 260 GB disk free. Seaborn's runs use up to 2 CPUs each (B1's setting, not
  changed). NameRTS held. Guards, scheduler up.
- PC: 6 B1c units active, no trace unit (trace complete), no timing block; loops up; C: 25 GB free; pulls verified and
  pushed; no new alert since 06:23Z. Warm base: waits for the user's decision; nothing merged or tagged.

## 17:55Z — warm base adopted, sqlalchemy to the cloud, timing block queued (user)

- **Tag** `proviso-v2.6.1` (annotated, thnam02) at 534ba2341b7a, pushed; v2.5.1 and v2.6.0 tags unchanged. The name is mine.
  The tool's VERSION string still reads 2.6.0 (no src change), so rows carry the tag and commit. B1C_PREREG.md names it.
- **sqlalchemy** moved: amendment committed before any tool ran. Its two PC runs in flight (r6, r7) stopped under the
  standing permission, marker first, partial rows kept; its PC rows superseded (6 finished, 2 partial). The cloud
  runs it from 17:46Z with the PC's Python build, 3,600 s, 65,536 open files (checked on the running process).
- **Cloud check of sqlalchemy:** not fully equal: test ids equal on both pairs, one timing test (RecycleTest::test_basic)
  differs on one. The move is the user's order; stated in the amendment.
- **Recording and selection environment:** results/warm_base/env/ENV_COMPARE.md. Nothing found that affects B1c when both
  steps run in one process.
- **Timing block:** lanes/warm_timing.sh (tmux warmtiming). From 17:54Z no new B1c run starts on the PC; the 6 in flight
  end by themselves (about 18:50Z), then the block. They are not frozen: a pause would sit in their stored durations.
- Warm-base replays are all finished, so no timing-independent warm-base work is left; NameRTS stays held.

## 18:25Z — step-4 check and the timing block's comparison (user)

- warm_check.py and b1c_tools.py: the per-pair check. Test on one B1 pair of loguru (results/warm_base/env/check_test.json):
  nothing changed: cache read; HOME, PATH, value budget or interpreter changed after the recording: base deleted, taken fresh,
  row marked, selections equal in every case. The runner refuses to start without a frozen list and a go file; NameRTS,
  EkstaP, pytest-impacted and order-in-file are not wired yet.
- warm_timing.py: 18 pairs that Track F timed and whose change reads the base (6 are not Track F's recording pair: dask, pvlib,
  pylint, sphinx, networkx, fsspec). Match rule, fixed before the block: within 10% or 0.1 s, whichever is wider.
- Expected before the block, from Track F's own stored parts: the warmed figure will be higher than the stored one where the
  import-only pass and the per-base analyses take time (sympy 17.7 s, dask 5.1 s, sphinx and networkx 2.7 s): warming takes only the base
  snapshot, and Track F's per-change figure leaves those two steps out.

## 18:25Z — check

- Cloud: 16 B1c units active (9 sqlalchemy, 4 xarray, 2 seaborn, 1 pylint), 0 failed units, about 16 CPUs busy (the full
  budget), 112 GiB available, 261 GB disk free. Trace complete; NameRTS held. No error or skip row on the current machine.
- First xarray pairs finished on this machine: 7, base 788 s (B1 on the PC 543 s), whole pair about 2,420 s; no crash.
- sqlalchemy: no pair finished yet (first started 17:46Z).
- PC: two B1c runs left (dask r12, sympy r10); the hold is on and the timing block starts when they end. C: 25 GB free.
  Loops up; pulls verified, committed, pushed; no new alert. B1c monitor armed again.

## 18:39Z — timing block held, warm base round 2 started (user)

- Timing block held before it started (18:27Z); the PC's B1c runs go on (6 at once).
- Round 2 on perf/warm-base: recording also does the import-only pass and the per-base analyses. Both are cached per base
  commit and can be warmed by the selection's own calls (results/warm_base2/CACHES.md). Whole unit suite: 393 passed, 3 skipped.
  No tag; the user reviews first.
- Evidence b, d: warm_pairs2.py on the PC (unit side-warmpairs2), 18 pairs; the first two: all four files identical.
- Evidence c: cloud/wr2_sched.py (tmux wr2), 43 units, 1,577 items. It starts a unit only when B1c leaves 2 of the 16 cores
  free; B1c uses all 16 now, so nothing has started. B1 pylint waits for B1c's pylint walk (shared environment).

## 18:50Z — cloud utilisation rules (user)

- 18:44Z: B1c up to 24 runs at once: short suites (median base suite under 300 s here) fill the places past 16; long ones
  (xarray, sqlalchemy, any at 300 s or more) keep to 16 among themselves.
- 18:49Z: back to 16 by the user's rule: b1c-sqlalchemy-r0-a3's suite was at 1,828 s of 3,600. Its suites already took about
  1,700-1,755 s with 16 runs. The runs above 16 finish; none is stopped. It stays at 16 (~/cloud-queue/b1c.cap16) until the user says otherwise.
- Candidates of a project run several at once also near the stop (up to 6 past the need). pylint stays one at a time: each run
  installs its commit's astroid into the shared environment.
- NameRTS: cloud/nr_fill.py hands the queued jobs over when B1c and the round-2 replay (which goes first) leave 3 of the 16
  cores and 41 GiB (25 kept free, 16 for the job). memguard stops and requeues the youngest one within about 10 s of a B1c run
  waiting; nothing is frozen. Not yet seen live: no core has been free.
- Log every 5 minutes: ~/cloud-logs/util.log (cloud/util.py). Now: 2026-12-21T18:50:06Z busy: 16 of 16 cores, 25.5 CPUs; available 108 GiB; B1c 23 of 16 (14 long) [16: b1c-sqlalchemy-r0-a3: the suite running now is at 1828 s of 3600], 1 waiting for a slot; B1c candidates waiting: datasette 39 (23 of 16 places taken); loguru 50 (23 of 16 places taken); pvlib 53 (23 of 16 places taken); pygments 55 (23 of 16 places taken); pylint 47 (one at a time (shared environment)); seaborn 40 (23 of 16 places taken); sqlglot 49 (23 of 16 places taken); xarray 43 (23 of 16 places taken); sqlalchemy 46 (23 of 16 places taken); sphinx 50 (23 of 16 places taken); replay: 0 running, 43 units waiting (cores free of the 16 after B1c: 0); NameRTS: 0 running, 0 waiting, 7 jobs not handed over (cores free of the 16 after B1c: 0, replay first)

## 18:51Z — night watch

- Cloud: 21 B1c runs in flight, settling to 16; 0 failed units, no error rows; 16 of 16 cores busy; 111 GiB available; 261 GB of disk free.
  43 replay units and 7 NameRTS jobs wait: no core is free of B1c.
- PC: 6 B1c runs, pair check 5 of 18 (all identical), 0 failed units; trace work complete; no timing block runs (held by the user); C: 25 GB free.
- Pulled rows committed; the PC's dask and sympy rows committed. Monitor re-armed.

## 18:58Z — B1c at 24 with the long suites on their own cores; 4 cores for round 2 (user)

- In force from 18:56Z (cloud/b1c_sched.py). Every sqlalchemy and xarray run has its own physical core; at most 8 at once, so
  that 16 short runs have one logical processor each of the other 8 cores (24 runs). While four cores are reserved for
  round 2, that is 8 long and 8 short runs. 12 long runs from before are in flight: until they are 8, the short runs have less room.
- Placement is by affinity, set again every 30 s, on runs in flight too; checked on every unit. No unit of another job is on a
  long run's core.
- The 18-pair check goes first: sympy, sqlalchemy, dask and xarray on the reserved cores (cj-wp2-a, cj-wp2-b), the rest on the PC.
  The replay (42 units, up to 4 at once) starts when all 18 have passed (~/cloud-queue/wr2.go). B1 pylint's replay unit runs
  on the PC: B1c's pylint runs change the environment it needs here.
- NameRTS only when neither a B1c candidate nor a replay unit waits.
- b1c-sqlalchemy-r9-a1 had waited since 18:42Z in the slot script of before; let through by hand.

## 19:10Z — 18-pair check: sqlglot's difference explained, check run again with equal paths

- sqlglot's importstate_base.json differed in one entry (sqlglot.optimizer.canonicalize:_CANONICALIZE_TYPES = tuple of a set of classes: its
  order follows memory addresses). 17 further snapshots of the same pair and 14 from other folders: the value depends only on
  the length of the path of the tool's folder, not on the version, nor on recording against selection. The branch in a folder as long as
  v2.6.1's writes v2.6.1's value. The selection was equal all along. My check had the two versions in folders of 27 and 28 characters.
- Now both versions run from equally long folders (the script refuses otherwise). sqlglot's row kept in pairs_superseded.jsonl and
  run again; the cloud's four checks (no row yet) stopped, marker first, and started again. In use, recording and selection
  run from one installation, so the order is the same for both.
- Fault of mine: from 19:05Z to 19:12Z no short B1c run started (the scheduler waited for the long runs to fall to 8): 2 places empty. Fixed.
- sphinx's first row (also from unequal paths) differed in 2 entries of the base snapshot in which v2.6.1 also differs from itself between
  three takes of its own; none differs only with the warmed file, and the selection was equal. Superseded and run again. A pair whose only
  differences are of this kind counts as finished for the gate and is named in the evidence, not called byte-identical.

## 19:16Z — night watch

- Cloud: 13 B1c runs (11 long), 2 pair-check units, 0 failed units, 0 error rows since 17:00Z; 15 of 16 cores busy; 111 GiB available; 261 GB of disk.
- PC: 6 B1c runs, pair check on boto3; 0 failed units; C: 24 GB free; no timing block.
- Suite times with pinning (since 18:56Z): xarray's five latest base suites 801-873 s, all started before it; none after. sqlalchemy: no base suite yet; the first
  suite to end after it (a69c5c40, scenario F, 18 of its 29 minutes pinned) took about 1,734 s against 1,720 s for the same pair's S before.
- Replay: 0 of 43 units; it waits for the pair check (8 of 18 finished).
- Projection: PC 22 Dec 07:20Z (50 each), 24 Dec 07:10Z (200 each). Cloud with 8 long places: 22 Dec 07:40Z (50 each), 23 Dec 22:20Z at the
  breaking rates so far, 24 Dec 00:00Z (200 each). The long suites decide it. Changed: they take over cores once no short run waits.

## 19:44Z — night watch

- Cloud: 16 B1c runs (8 long, 8 short: every place taken), 1 pair-check unit, 0 failed units, 0 error rows since 17:00Z; 110 GiB available, 260 GB of disk.
- PC: 6 B1c runs, 0 failed units, C: 23 GB free, no timing block.
- sqlalchemy's first base suite pinned from its start (rank 9): about 1,712 s (unit start to outcomes). The nine unpinned ones: 1,661-1,905 s,
  median 1,728 s. The user's 2,700 s line is far, but the slowness against the PC (B1 median 1,256 s) does not come from sharing a core.
- Pair check: 17 of 18 passed; sqlalchemy's runs on the cloud. Replay 0 of 43.
- Projection: cloud 22 Dec 06:30Z (50 each), 23 Dec 14:10Z (breaking rates so far), 23 Dec 22:50Z (200 each); PC 22 Dec 07:10Z, 09:50Z, 24 Dec 07:20Z.

## 19:50Z — 18-pair check finished, round-2 replay started

- 18 of 18 pairs: the first selection after recording does none of the three steps and equals v2.6.1's. import_funcs.json, lookup_patterns.json and
  names_index3.json byte-identical in all 18; importstate_base.json in 13. In the other 5 v2.6.1 differs from itself in the same entries and
  nothing else differs: process ids (fsspec), import time (sphinx), locks (xarray), three module values (dask), registries and
  instrumentation attributes keyed by objects (sqlalchemy). For the user's review.
- Replay: started 19:46Z on the four reserved cores (4 units at once, B1 sympy first); B1 pylint on the PC. First rows identical.

## 20:14Z — night watch

- Cloud: 16 B1c runs (every place taken), 4 replay units, 0 failed units, 0 error rows since 17:00Z; 16 of 16 cores busy, 106 GiB available, 260 GB of disk.
- Round-2 replay: B1 pylint done on the PC (exit 0, 100 of 100 rows identical). Cloud 0 of 42 units finished, 4 running (B1 sympy, 66 of 100 rows, all
  identical, no step left to the first selection). At round 1's unit hours (12.5) on four cores it ends about 23:00Z.
- PC: 6 B1c runs, 0 failed units, C: 23 GB free, no timing block.
- xarray, pinned from the start: ranks 13 and 14, base 712 and 717 s (unpinned median 813 s).
- Projection: cloud 22 Dec 06:45Z (50 each), 23 Dec 15:40Z (breaking rates so far), 23 Dec 23:10Z (200 each); PC 22 Dec 07:30Z, 07:50Z, 24 Dec 07:45Z.

## 20:44Z — night watch

- Cloud: 16 B1c runs (every place taken), 4 replay units, 0 failed units, 0 error rows since 17:00Z; 16 of 16 cores busy, 106 GiB available, 260 GB of disk.
- Round-2 replay: 5 of 43 units done (B1 sympy's four, B1 pylint on the PC): 200 of 200 rows identical. B1b and B3 sympy running: 19 rows, all
  identical. No first selection had a step left. Expected end about 23:00Z.
- PC: 6 B1c runs, 0 failed units, C: 23 GB free, no timing block.
- Pinned from the start: sqlalchemy rank 9 1,723 / 1,693 / 1,692 s (base, S, F); xarray ranks 13-16 base 712-728 s.
- Projection: cloud 22 Dec 06:55Z (50 each), 23 Dec 17:10Z (breaking rates so far), 23 Dec 23:15Z (200 each); PC 22 Dec 07:10Z, 08:55Z, 24 Dec 07:10Z.

## 21:14Z — night watch

- Cloud: 16 B1c runs (every place taken), 4 replay units, 0 failed units, 0 error rows since 17:00Z; 16 of 16 cores busy, 108 GiB available, 260 GB of disk.
- Round-2 replay: 7 of 43 units done (B1 sympy, B1b sympy, B1 pylint); 259 rows, all identical, no step left to a first selection. B3 sympy is slow
  (34 rows in 45 minutes): the end moves from about 23:00Z to about 00:30Z.
- PC: 6 B1c runs, 0 failed units, C: 23 GB free, no timing block.
- sqlalchemy pinned from the start, ranks 9-14: base 1,634-1,805 s (median 1,720; unpinned 1,728). First breaking pair: 1 of 15.
- Projection: cloud 22 Dec 06:10Z (50 each), 23 Dec 17:10Z (breaking rates so far), 23 Dec 22:00Z (200 each); PC 22 Dec 07:10Z, 07:20Z, 24 Dec 07:10Z.

## 21:44Z — night watch

- Cloud: 16 B1c runs (every place taken), 4 replay units, 0 failed units, 0 error rows since 17:00Z; 15 of 16 cores busy, 107 GiB available, 260 GB of disk.
- Round-2 replay: 8 of 43 units done; 298 rows, all identical, no step left to a first selection. B3 sympy 73 of 123 rows. End about 00:45Z.
- PC: 6 B1c runs, 0 failed units, C: 23 GB free, no timing block.
- Projection: cloud 22 Dec 06:40Z (50 each), 23 Dec 17:40Z (breaking rates so far), 23 Dec 22:30Z (200 each); PC 22 Dec 07:10Z, 07:10Z, 24 Dec 07:00Z.

## 22:04Z — back to 16 by the user's rule: sqlglot rank 25

- 22:04Z: cloud/b1c_sched.py went back to 16 runs: b1c-sqlglot-r25-a1's suite in scenario S (its change applied) at 1,816 s of 3,600.
  sqlglot's suites otherwise take 80-120 s; this one is a single pytest process at 97% of one CPU since 21:34Z. That points to the change
  itself (a test that does not end), not to sharing a core. It will reach the 3,600 s limit and be handled by the timeout rule.
- No effect now: while four cores are reserved for the replay, B1c has 16 places anyway. From the replay's end (about 00:45Z) it keeps
  B1c at 16 instead of 24 until the user decides. Left as the rule says.

## 22:16Z — night watch

- Cloud: 16 B1c runs (cap 16 since 22:04Z, sqlglot rank 25), 4 replay units, 0 failed units, 0 error rows since 17:00Z; 14 of 16 cores busy, 109 GiB available, 260 GB of disk.
- Fixed: B1c starts were held one to two minutes each by slot.sh's CPU-demand test (demand 22-35 with the replay running); removed for B1c runs, places
  are bounded by cores. Waiting runs pick up the new file at their next check.
- Round-2 replay: 9 of 43 units done; 362 rows, all identical, no step left to a first selection. B3 sympy's last unit and B1 dask running. End about 00:45Z.
- PC: 6 B1c runs, 0 failed units, C: 22 GB free, no timing block.
- Pinned: sqlalchemy ranks 15-17 base 1,665-1,740 s; xarray ranks 19-20 717-719 s.
- Projection: cloud 22 Dec 06:30Z (50 each), 23 Dec 14:20Z (breaking rates so far), 23 Dec 22:15Z (200 each); PC 22 Dec 07:10Z, 07:20Z, 24 Dec 06:45Z.

## 22:47Z — night watch

- Cloud: 9 B1c runs (6 sqlalchemy, 2 xarray, 1 seaborn), 4 replay units, 0 failed units; 13 of 16 cores busy, 112 GiB available, 260 GB of disk.
- B1c starts paused by the declared timeout rule (B1C_PREREG.md, 21 December): sqlglot rank 25 timed out at 3,600 s in S at 22:36Z; its
  second run waits until 3 or fewer plain runs are in flight, then runs with at most 4. The long sqlalchemy runs in flight (about 1.5 h a
  pair) set when that is: cores stand partly empty meanwhile. Not changed: the user's rule.
- Round-2 replay: 12 of 43 units done (B1 dask, B1 sqlalchemy part, B1 xarray started). 499 rows; 498 identical, 1 differs:
  B1 dask 279448836b98 (F): 17,156 tests selected against 1,737 stored (only extra tests, dask/array/_array_expr/...). Round 1 reproduced
  this row exactly (cloud, 11:11Z). Being checked now: the same row with the round-2 source, warming off and on (~/wbcheck on the cloud,
  outside the results).
- PC: 6 B1c runs, 0 failed units, C: 22 GB free, no timing block.

## 22:49Z — the differing B1 dask row, first checks

- B1 dask 279448836b98 alone, round-2 source fb7ac59b, in a scratch folder (~/wbcheck on the cloud, not in the results): warming off
  22:47Z identical (S and F), warming on 22:48Z identical (S and F, key equal, 0 base samples). So the row is not changed by the warming
  as such; it differed only inside its unit (wr2-b1-dask-c1, 20th of 25 commits).
- Now: the whole unit again in scratch, warming off (tmux wbu0) and on (wbu1), same order, to see whether the difference returns and
  whether it depends on the switch. About 25 minutes. Nothing is decided on this row until then.
- Git: commits warn of reflog entries pointing at pruned objects (gc.log of 13:16Z). git fsck without the reflogs reports nothing;
  local and pushed heads are equal. Reflog not touched.

## 23:09Z — the differing B1 dask row: not reproduced

- The whole unit wr2-b1-dask-c1 again in scratch (~/wbcheck/u0, u1 on the cloud), same 25 commits in the same order, round-2 source
  fb7ac59b: warming off 50 of 50 rows identical (22:59Z), warming on 50 of 50 identical (23:07Z), 279448836b98 F included.
- In the replay unit, S of that commit was identical and only F differed (17,156 tests against 1,737), with the same warming (36.8 s,
  key equal, 0 base samples). The other dask unit had ended 14 minutes before, so they did not overlap. Cause not found.
- Standing: four later runs of this row identical (alone off/on, unit off/on); one replay run differs. The stored replay row is kept as
  it is (results/cloud/warm_base2/wr2-b1-dask-c1). It goes to the user as a second non-reproducing row beside B3 sphinx-11503: the
  acceptance rule ("identical except the known non-reproducing row") is the user's to apply. The scratch rows stay on the cloud only.

## 23:14Z — night watch

- Cloud: 6 B1c runs (all sqlalchemy), 4 replay units, 0 failed units; 10 of 16 cores busy, 117 GiB available, 260 GB of disk.
- Under 12 cores busy, left so: B1c is draining to 3 plain runs for sqlglot rank 25's second run (timeout rule, B1C_PREREG.md);
  NameRTS stays out (it would load the machine the rule keeps quiet, and B1c candidates wait). The sqlalchemy runs end from about 23:40Z.
- Round-2 replay: 16 of 43 units done; 753 rows, 752 identical, the B1 dask row as recorded (not reproduced in 4 reruns). About 01:30Z.
- PC: 6 B1c runs, 0 failed units, C: 22 GB free, no timing block.
- Projection: cloud 22 Dec 06:35Z (50 each), 23 Dec 05:50Z (breaking rates so far), 23 Dec 22:15Z (200 each); PC 22 Dec 07:00Z, 08:05Z, 24 Dec 06:00Z.

## 23:44Z — night watch

- sqlglot rank 25's second run (23:37-23:41Z, at most 4 plain runs): S ended without a timeout, the whole pair in about 4 minutes; its row
  counts (timeout_retry), the first row stands beside it. Correction of 22:04Z: the first run's 3,600 s in S was a hang, not a test the
  change makes endless. The cap went to 16 on that run.
- Cloud: 16 B1c runs again (8 long), 4 replay units, 0 failed units; 12 of 16 cores busy, 114 GiB available, 260 GB of disk.
- Round-2 replay: 21 of 43 units done; 1,253 rows, 1,252 identical (the B1 dask row as recorded). B1 done but seaborn, sphinx, sqlglot; about 01:30Z.
- PC: 6 B1c runs, 0 failed units, C: 22 GB free, no timing block.
- Projection: cloud 22 Dec 06:10Z (50 each), 23 Dec 00:15Z (breaking rates so far), 23 Dec 21:45Z (200 each); PC 22 Dec 06:50Z, 08:30Z, 24 Dec 05:40Z.

## 00:14Z — night watch

- Cloud: 16 B1c runs (8 long), 4 replay units, 0 failed units; 16 of 16 cores busy, 112 GiB available, 259 GB of disk.
- Round-2 replay: 28 of 43 units done; 1,625 rows, 1,624 identical (the B1 dask row as recorded). B1 1,212 of 1,216 rows in; B1b, B3 and
  held-out under way. About 01:30Z.
- PC: 6 B1c runs, 0 failed units, C: 21 GB free, no timing block.
- Projection: cloud 22 Dec 06:30Z (50 each), 23 Dec 01:30Z (breaking rates so far), 23 Dec 22:05Z (200 each); PC 22 Dec 06:50Z, 09:05Z, 24 Dec 05:40Z.

## 00:44Z — night watch

- Cloud: 16 B1c runs (8 long), 4 replay units, 0 failed units; 16 of 16 cores busy, 112 GiB available, 259 GB of disk.
- Round-2 replay: 34 of 43 units done. B1 complete. Differing rows: the B1 dask row (recorded, not reproduced) and B3
  sphinx-doc__sphinx-11503 (OpenHands, A: 36 tests against 135), the known non-reproducing row. B3 flask: 8 rows without a stored
  selection (known). All others identical. Held-out under way; about 01:30Z.
- PC: 6 B1c runs, 0 failed units, C: 21 GB free, no timing block.
- Projection: cloud 22 Dec 06:40Z (50 each), 23 Dec 02:25Z (breaking rates so far), 23 Dec 21:45Z (200 each); PC 22 Dec 06:50Z, 09:35Z, 24 Dec 05:35Z.

## 01:02Z — round-2 replay finished

- 01:01Z: all 42 cloud units exit 0 (each on its first try); B1 pylint on the PC exit 0 (19:57Z). The four reserved cores went back to B1c.
- Rows pulled and compared against round 1's expected counts: B1 1,216 of 1,216, B1b 295 of 295, B3 374 of 374, held-out 600 of 600;
  no duplicates, no errors; the first selection did none of the three steps in every row.
- Identical except two rows: B3 sphinx-doc__sphinx-11503 (OpenHands, A; the known non-reproducing row) and B1 dask 279448836b98 F
  (17,156 against 1,737; identical in four reruns, warming off and on, alone and in its unit; cause not found). B3 flask: 8 rows with
  no stored selection (known).
- REPLAY.md written (warm_replay.py report, WB_ROUND=2); PAIRS.md regenerated: 18 of 18.
- Evidence complete; goes to the user for review. No tag, no prereg change, timing block held.

## 01:14Z — night watch

- Cloud: 15 B1c runs (8 long; cap 16, user to decide on 24), no replay; 0 failed units; 16 of 16 cores busy, 112 GiB available, 259 GB of disk.
- Warm base round 2 with the user for review (diff and evidence sent 01:10Z). No tag; timing block held.
- PC: 6 B1c runs, 0 failed units, C: 21 GB free, no timing block.
- Projection: cloud 22 Dec 06:00Z (50 each), 23 Dec 06:20Z (breaking rates so far), 23 Dec 20:10Z (200 each); PC 22 Dec 06:35Z, 10:05Z, 24 Dec 04:20Z.

## 01:45Z — night watch

- sqlglot rank 32 timed out at the parent at 3,600 s (00:25-01:25Z; sqlglot's base suite otherwise about 100 s): its second run is
  due, so by the timeout rule B1c drains to 3 plain runs first. Now 4 sqlalchemy runs (started 01:00-01:06Z, pairs about 5,130 s): the
  second run starts about 02:26Z. Cloud 4 of 16 cores busy until then; NameRTS kept out (the rule keeps the machine quiet). Second drain
  tonight for a sqlglot hang (rank 25's second run took 4 minutes). Left as the rule says; reported to the user.
- Cloud: 0 failed units, 120 GiB available, 260 GB of disk. PC: 6 B1c runs, 0 failed units, C: 21 GB free, no timing block.
- Projection: cloud 22 Dec 06:05Z (50 each), 23 Dec 05:00Z (breaking rates so far), 23 Dec 20:20Z (200 each); PC 22 Dec 06:35Z, 10:40Z, 24 Dec 03:30Z.

## 02:14Z — night watch

- sqlglot rank 32's second run started 02:14Z (3 plain runs in flight). Cloud: 0 failed units, 260 GB of disk; B1c fills again when it ends.
- PC: 6 B1c runs, 0 failed units, C: 21 GB free, no timing block.
- Projection: cloud 22 Dec 06:25Z (50 each), 23 Dec 06:15Z (breaking rates so far), 23 Dec 20:35Z (200 each); PC 22 Dec 06:25Z, 11:25Z, 24 Dec 02:40Z.

## 02:44Z — night watch

- sqlglot rank 32's second run 02:14-02:17Z: no timeout (a hang again, as rank 25). Cloud refilled: 16 B1c runs (8 long), 14 of 16 cores
  busy, 115 GiB available, 259 GB of disk, 0 failed units.
- Walks: core complete (50 eligible) for datasette, loguru, pvlib, pygments, seaborn, sqlglot, sphinx; extension runs in flight, no walk
  done, no pair list frozen yet. pylint 48, sqlalchemy 37, xarray 33; PC: dask 39, sympy 36.
- PC: 6 B1c runs, 0 failed units, C: 21 GB free, no timing block.
- Projection: cloud 22 Dec 06:20Z (50 each), 23 Dec 00:40Z (breaking rates so far), 23 Dec 20:35Z (200 each); PC 22 Dec 06:30Z, 11:20Z, 24 Dec 02:25Z.

## 03:01Z — user's decisions of 22 December, carried out

- Warm base round 2 adopted. Tag proviso-v2.6.2 (annotated, thnam02, the user's message) on perf/warm-base 47a42433, pushed
  (tag object e0745de0). proviso-v2.5.1, v2.6.0, v2.6.1 unchanged (local and remote checked). Worktree ~/devmap-v262 at the tag.
- B1 dask 279448836b98 F: its row records reason null and full false (not a full-suite selection; every full-suite row in this
  replay has full true, no ids and a reason); load then 16 of 16 cores busy, CPU demand 19.6-23.0, 106-108 GiB available.
  No analysis step found with a time limit that ends in a full-suite selection. results/warm_base2/NOTES.md records the
  fields; the "timeout, then full suite" note is held for the user, since the row does not show it.
- B1C_PREREG.md: final tool proviso-v2.6.2 with the tag message (bf3ea328). warm_check.py: the tool process's Python in the
  context, every warmed cache deleted on a mismatch (0e02bb8b); b1c_tools.py on v2.6.2 (3432627a). test_warm_check.py rerun
  on v2.6.2 (scratch, never a B1c pair): running.
- Cloud back to 24 (user): latch of 22:04Z lifted 02:59Z (kept as b1c.cap16.lifted-0259); CAP_SINCE moved to then, so the two
  sqlglot hang rows do not re-latch it; sqlalchemy back to 16 only at 2,700 s, others at half the limit. b1c.state now gives
  candidates waiting for a place and B1c's logical CPUs; NameRTS starts on the logical CPUs B1c leaves of 32 and is stopped
  (never frozen) when the two pass 32 or a B1c candidate waits for a place (cloud/b1c_sched.py, slot.sh, memguard.sh,
  nr_fill.py; scheduler, memguard and nr_fill restarted 02:59Z, runs in flight adopted). 03:00Z: 24 B1c runs, 32 CPUs held.
- Timing block: warm_timing.py on v2.6.2 (results/warm_base2/), plus a measured recording with PROVISO_WARM_BASE=0 per project;
  comparison and matching rule unchanged. Dry run on loguru before it starts (rows in /tmp only).

## 03:07Z — step-4 check tested, timing block waiting for its gap

- test_warm_check.py on v2.6.2 (scratch, loguru's first B1 pair): ALL PASS (same context reads the cache; HOME, PATH,
  DC_VALUE_BUDGET, interpreter each detected, cache deleted, fresh base, selections as case 1).
- warm_timing.py dry run on loguru (rows in /tmp only, never reported): first try failed (the warmed recording reused the map
  the unwarmed one had written); fixed (own map file), second try: unwarmed 37.8 s, warmed 41.2 s (warming 1.1 s), 9 of 9
  selections equal, warm 0.33-0.39 s, cold 1.12-1.24 s.
- 03:07Z lanes/warm_timing.sh started (tmux warmtiming): hold set, no new PC B1c run; the 6 in flight end by themselves
  (sympy pairs up to about an hour), then the block (trackf-warm-*, 5 quiet minutes first), then the hold is lifted.

## 03:14Z — night watch

- Cloud: cap 24, 24 B1c runs holding 32 logical CPUs, 56 candidates waiting for a place, so NameRTS stays out (none started);
  0 failed units; 259 GB of disk. Long runs each on their own core (affinity listed below in the reply).
- PC: hold set 03:07Z for the timing block; 5 B1c runs still in flight (one ended 03:13Z); 0 failed units; C: 21 GB free.
- Projection: cloud 22 Dec 06:35Z (50 each), 23 Dec 01:30Z (breaking rates so far), 23 Dec 20:45Z (200 each).

## 03:45Z — night watch; five pair lists frozen

- Walks complete (15 breaking pairs): datasette (stop rank 66), loguru (93), pylint (52), seaborn (55), sphinx (56), sqlglot (72).
  Frozen and pushed (b1c.py freeze; pairs.json and PAIRS.md each its own commit): datasette 55 pairs, loguru 57, pylint 52,
  seaborn 51, sphinx 51 (50 core each; 0 ineligible; 0-4 candidates run past the stop point, listed, not in the set).
  sqlglot: 4 runs past its stop point still in flight; frozen when they end. No tool has run.
- Cloud: cap 24, 23-24 B1c runs, 32 logical CPUs held, 24 candidates waiting for a place, NameRTS out; 0 failed units;
  113 GiB available, 259 GB of disk.
- Push: 102 commits were waiting at 03:44Z (the hourly rounds had not pushed); pushed by hand, 0 left. GitHub reports the
  repository moved to thnam02/DevMap (same owner; pushes still accepted at the old address).
- PC: timing-block hold since 03:07Z; 1 B1c run left in flight (sympy rank 40); C: 21 GB free.
- Projection: cloud 22 Dec 06:10Z (50 each), 22 Dec 18:00Z (breaking rates so far), 23 Dec 20:10Z (200 each).

## 05:51Z — user's decisions of 04:45Z; dask F row (a); timing block done; three more lists frozen

- Dask F row: notes facts only, no timeout note (user). (a) read on the cloud (scratch trees, round-2 source): one
  changed file, private tree, no contamination; with the CPUs held fixed 1,737 (only dask:__git_revision__ changed);
  with the CPUs changed between the base snapshot and a selection 17,156, the stored count, via dask's CPU_COUNT keys,
  warming on (e2) and off (e3, the stored row's S/F pattern). The 22:38Z CPUs are not logged. results/warm_base2/NOTES.md.
  Stress test (b) and the verdict wait for the user (the test as specified, CPUs fixed, would show 0 of 40).
- Pygments rank 104: timed out (hang) 04:50Z; under the amendment its second run started 04:54:33Z on core 2 (both
  threads, checked) and ended 04:56Z, ok. cloud/b1c_sched.py and B1C_PREREG.md committed after the block.
- Timing block (v2.6.2, 18 projects): exit 0, nothing discarded, report and rows pushed by lanes/warm_timing.sh
  (results/warm_base2/TIMING.md); warmed first selection matches Track F in 15 of 18 (not: pygments, sphinx, dask).
  Hold lifted 05:49Z; PC B1c resumed.
- Frozen: pvlib 55 pairs (200-candidate cap, 12 breaking, 112 ineligible), pygments 57, sqlglot 57. Cloud rows checked
  equal to the PC's copy first. 8 of 12 lists frozen; xarray, sqlalchemy (cloud), dask, sympy (PC) walking.
- NameRTS on the cloud: B1b sympy (05:07Z) and B1 xarray (05:12Z) started on CPUs B1c left.

## 06:15Z — night watch

- Cloud: 12 long B1c runs (xarray 58 examined / 9 breaking, sqlalchemy 52 / 10), no other candidate due by the walk
  rule; NameRTS B1b sympy and B1 xarray running; 0 failed units; 74 GiB available, 254 GB of disk.
- PC: B1c resumed after the timing block (dask 3, sympy 3 runs); 0 failed; C: 18 GB free.
- Projection (breaking rates so far): cloud 22 Dec 13:45Z, PC 22 Dec 14:45Z.

## 06:44Z — night watch

- Cloud: 12 long B1c runs (xarray 63 / 9 breaking, sqlalchemy 56 / 12); NameRTS: B1b sympy, B1 xarray, B1 dask
  (0 1 2) in flight; 06:25:48Z memguard stopped and requeued xarray c1 (B1c 24 + NameRTS 9 > 32: the user's rule;
  each job runs two chunks, each start checked by slot.sh). 15 of 16 cores busy, 53 GiB available, 253 GB of disk; 0 failed.
- PC: dask 2, sympy 4 runs; 0 failed; C: 18 GB free.
- Projection (breaking rates so far): cloud 22 Dec 12:20Z, PC 22 Dec 15:40Z.

## 07:11Z — user's decisions of 06:50Z carried out

- Dask F row: stress test skipped (user); verdict in results/warm_base2/NOTES.md: in v2.6.0 itself, CPU-dependent
  import-time values, probes e1-e4; v2.6.2 kept.
- Step-4 check: warm_check.py compares the CPU set; b1c_tools.py fixes and records it; cloud/b1c_sched.py never re-pins
  a b1ct- run (deployed 07:00Z); B1C_PREREG.md amended. test_warm_check.py (scratch, loguru B1 pair) ALL PASS with
  case 6 (CPUs narrowed: base deleted, taken fresh, selections as case 1).
- Audit (read-only): no stored B1/B1b/B3/held-out/Track F row had a CPU-set change between base and selection for a
  project with a CPU-dependent value (only dask has one; its units were fixed). NOTES.md.
- Final-tool Track F block: trackf.py final + lanes/trackf_final.sh (tmux trackffinal, 07:04Z), waits for the PC's
  walks; 1,208 items, about 2.3 h; smoke test on two items equal to the stored selections. The v2.6.2 worktree got
  Track F's five harness files (copies from the v2.6.0 worktree, research/ only; src clean).

## 07:14Z — night watch

- Cloud: 12 long B1c runs (xarray 69 / 11 breaking, sqlalchemy 57 / 12); NameRTS: 07:02Z memguard stopped and requeued
  B1b sympy c0 (MemAvailable 24 GiB, under 25: the rule); B1 xarray and dask jobs running. 13 of 16 cores busy, 93 GiB
  available, 253 GB of disk; 0 failed.
- PC: dask 3, sympy 3 runs; 0 failed; C: 18 GB free; trackf_final waiting for the walks.
- Projection (breaking rates so far): cloud 22 Dec 11:35Z, PC 22 Dec 15:25Z.

## 07:44Z — night watch

- Cloud: 12 long B1c runs (xarray 75 / 11 breaking, sqlalchemy 59 / 13); 13 of 16 cores, 105 GiB available, 253 GB of
  disk; 0 failed. NameRTS: 07:38Z memguard stopped and requeued B1 dask c0 (B1c 26 at a long run's handover + NameRTS 9
  > 32), the third such stop; slot.sh now starts a NameRTS chunk only at 30 or below (memguard's line stays 32).
- PC: dask 2, sympy 4 runs; 0 failed; C: 18 GB free.
- Projection (breaking rates so far): cloud 22 Dec 11:20Z, PC 22 Dec 15:45Z.

## 08:14Z — night watch

- Cloud: 12 long B1c runs (xarray 78 / 12 breaking, sqlalchemy 63 / 14); 14 of 16 cores, 83 GiB available, 251 GB of
  disk; 0 failed. NameRTS: one more stop at 07:48Z (dask c0: a chunk waiting under the old slot.sh, which its running
  shell kept, restarted at 33); none since.
- PC: dask 1, sympy 3 runs; 0 failed; C: 18 GB free.
- Projection (breaking rates so far): cloud 22 Dec 10:40Z, PC 22 Dec 16:25Z.

## 08:46Z — cloud walks complete; 7 runs past the stop point stopped; xarray and sqlalchemy frozen

- xarray: 15 breaking pairs reached at rank 80; sqlalchemy at rank 63. Every cloud walk is complete.
- Stopped 08:5xZ under the standing permission, marker first (~/cloud-queue/stopped-pastend.txt), each still active
  when stopped: sqlalchemy r64-r68, xarray r84, r85: runs past their walk's stop point, whose rows are listed as
  run past the stop point and not in the set whatever they show. Rows kept with status "stopped", partial, their
  outputs listed. The scheduler starts nothing more (walks done).
- Frozen and pushed: xarray, sqlalchemy (cloud rows checked against the PC's copy first). 10 of 12 lists frozen; dask
  and sympy walking on the PC.
- The cloud now runs only NameRTS (B1 dask, B1 xarray, B1b sympy, B1b sphinx), on the CPUs B1c no longer holds.
- PC: dask 5, sympy 1 runs; 0 failed; C: 17 GB free.

## 09:14Z — night watch

- Cloud: B1c done; NameRTS only (B1 dask c0, B1b sphinx, B1b sympy, B3 xarray, B3 sphinx; B1 xarray c1 requeued).
  With B1c's scheduler ended, memguard's earlier memory rules apply again (the user's no-freeze rule held until B1c's
  plain runs ended): 08:59-09:01Z all five frozen at 9-14 GiB free; 09:11Z deadlock rule stopped and requeued B1 xarray
  c1 (27 GiB); 09:11-09:12Z the others thawed. Now 7 of 16 cores, 17-21 GiB available, 250 GB of disk; 0 failed units.
- PC: dask 5, sympy 1 runs; 0 failed; C: 17 GB free. Projection (breaking rates so far): 22 Dec 18:20Z.

## 09:46Z — night watch; cloud stall behind frozen NameRTS

- Cloud: 0 of 16 cores busy at 09:44Z: B1 dask c0 (22 GiB), B1b sympy (74 GiB), B3 sphinx frozen, only B1b sphinx (2 GiB)
  running, 15 GiB free; memguard's deadlock rule did not fire (one job running). 09:45Z by hand, as that rule does:
  B1 dask c0 stopped and requeued (marker first; its unfinished pair reruns); memguard then thawed B1b sympy and B3
  sphinx (42 GiB available). 249 GB of disk; 0 failed units.
- PC: dask 5, sympy 1 runs; 0 failed; C: 17 GB free.

## 10:16Z — night watch; second cloud stall behind frozen B1b sympy

- Cloud: again 0 of 16 cores at 10:14Z: memguard froze all at 9 GiB free (09:52Z), its deadlock rule requeued B1
  xarray c3 (10:02Z) and thawed B1b sphinx (3 GiB) alone; B1b sympy (90 GiB) and B3 sphinx stayed frozen, and with
  one job running neither rule fires again. 10:15Z by hand (sympy first, 12-21): B3 sphinx and B1b sphinx stopped and
  requeued, marker first (their in-flight pairs rerun); memguard thawed B1b sympy (93 GiB, running), 28 GiB available.
  nr_fill starts a new job only at 41 GiB available. 248 GB of disk; 0 failed units.
- Open: memguard's two rules (deadlock: none running; thaw alone: none running) both miss the case "one small job
  runs, the big one stays frozen"; twice by hand this morning. Not changed yet.
- PC: dask 5, sympy 1 runs; 0 failed; C: 17 GB free.

## 10:46Z — night watch; B1b sympy NameRTS held (does not fit the memory line)

- Cloud: B1b sympy, thawed at 10:15Z as the only large job, grew alone to 109 GiB and was frozen at 10:35Z (14 GiB free);
  memguard's deadlock rule stopped and requeued it at 10:45Z (peak 112,541 MiB). Since 12-21 it has started 4 times
  (init 2,582-4,685 s each) and never finished a pair; each time it reaches the 15 GiB line.
- 10:46Z held, between runs (no chunk running): its requeue loop (tmux nriso-b1b-sympy__sympy) ended, so it does not
  restart and stall the machine again. Finished pairs: none; its record set aside by nriso_cloud.sh as usual. Restart
  command in ~/cloud-logs/memguard.log. Decision for the user: memory line for this job, or leave B1b sympy NameRTS
  out (as B1 sympy, 12-21).
- Now running: B1 dask c0, B1 xarray c3, B1b sphinx, B3 sphinx; B1 xarray c1 waits for a slot; 113 GiB available;
  248 GB of disk; 0 failed units.
- PC: dask 4, sympy 2 runs; 0 failed; C: 17 GB free.

## 11:15Z — night watch

- Cloud: B1b sphinx NameRTS finished 10:53Z, exit 0, 449 pairs in its merged output (pulled 10:54Z, sha256 equal); its
  chunk output and job records pulled now. Running: B1 dask c0 (24 GiB), B1 xarray c1, c3, B3 sphinx, B3 sympy (27 GiB,
  started 10:48Z; watched: same project as the held B1b sympy). Nothing waits; 4 of 16 cores (jobs in init), 52 GiB
  available, 245 GB of disk, 0 failed units. B1b sympy held, waits for the user.
- memguard "STUCK: cj-nriso-b1-dask-c0 frozen over 2 h" (11:15Z) is stale: that run was stopped by hand at 09:45Z and the
  chunk runs again (not frozen); memguard's own clock for it was not cleared by the hand stop.
- PC: dask 4, sympy 2 runs; 0 failed; C: 17 GB free.

## 11:19Z — user's decision: B1b sympy NameRTS isolation left out; three-stop rule

- User (~11:20Z): B1b sympy NameRTS isolation left out, recorded "isolation not run (cost): needs 40 to 80 GiB for the
  whole job and was stopped by the memory guard N times; running it alone would have held up B1c"; N = 4 (2026-12-21
  11:51Z and 13:15Z B1c rule, 12-22 07:02Z memory under 25 GiB, 10:45Z deadlock); measured peak 112,541 MiB (109.9 GiB)
  in its last run. Its 25 pairs take the stored single-process rows, labelled (results/cloud/nriso_memory/
  b1b-sympy__sympy.json, 4b7c1f5f). Not requeued (held 10:46Z, its requeue loop ended).
- Standing rule (user): a NameRTS isolation job the memory guard has stopped three times is left out and recorded the
  same way, with its peak memory and number of stops; jobs that fit keep running. cloud/memguard.sh 7536399d
  (deployed, md5 842b5572, restarted 11:19Z): at a stop that is the job's third or later, no requeue; record
  results/cloud/nriso_memory/JOB.json; log "LEFT OUT (cost)". Stops counted from memguard.log, hand stops not counted.
  Already past three, so left out at their next stop: B1 dask (8), B1 xarray (9), B3 xarray (2 + this would be 3);
  B3 sympy 0, B3 sphinx 1. They keep running while they fit.
- NAMERTS_ISOLATED_VS_ONEPROCESS.md regenerated (a0b2e33c; nriso_compare.py 63926d54): per bench and project pairs
  isolated / single-process (not run in isolation: memory, cost / isolated run failed / not yet run). B1b sphinx now 85
  of 85 isolated; B1b sympy 25 single-process (cost). Regenerated as each job finishes.

## 11:27Z — user's corrections to the three-stop rule

- B1b sympy record: "peak 109.9 GiB measured before its last stop, of 125 GiB on the machine" in place of "needs 40 to
  80 GiB"; the rest kept.
- Only guard stops from 2026-12-22T11:19:09Z count; earlier ones (the 21 December deadlocks among them) were harness
  stalls. B1 dask, B1 xarray, B3 xarray start from zero (tested on a copy of the log). A job left out keeps its pairs
  finished in isolation; only unfinished pairs take single-process rows (nriso_compare.py already did so).
- memguard.sh deployed and restarted. The isolated / single-process table goes with the B1c pair-list report.

## 11:48Z — night watch; B1 dask NameRTS oom-kills were a harness cap

- B3 sphinx NameRTS finished 11:32Z, exit 0: 84 of 84 counted pairs isolated (pulled, sha256 equal). Table regenerated.
- B1 dask c0 oom-killed 11:14:40Z at 24.26 GiB (kernel: CONSTRAINT_MEMCG, limit 25,441,032 kB on the unit). Every B1
  dask chunk died at that line: c1 07:13Z 23.74, c2 07:25Z 24.26 (machine ~100 GiB free then), c3 twice on 12-21 at
  24.2. Cause (harness): ~/cloud-queue/unit_props/dask (the PC's CPU quota, CPUs 0-11, the PC's memory as MemoryMax,
  MALLOC_ARENA_MAX; set 12-20/21 for dask's check) is applied by cloud/cjob.sh to every job whose key names the project,
  the NameRTS isolation chunks too. Not memguard stops (three-stop count unaffected).
- Fixed: cloud/cjob.sh (own commit, deployed, md5 4006915e): nriso-* jobs drop the file's MemoryMax, keep the rest.
  B1 dask chunks 0, 1, 2 started again 11:46:53Z (NRISO_PAR=2; they wait in slot.sh for memory room). Chunk 3 left as
  the user decided on 12-21 ("did not run in isolation (memory)") -- that decision rested on these oom-kills; for the
  user.
- Cloud now: B1 xarray c1, c3, B3 sympy (63 GiB, growing); 27-34 GiB available; 244 GB of disk; 0 failed units.
- PC: dask 4, sympy 1 runs; 0 failed; C: 17 GB free.

## 12:14Z — night watch

- Cloud: 11:52Z memguard froze all at 12 GiB free (B3 sympy grown); 12:03Z deadlock rule stopped and requeued B3 sympy
  (its stop 1 of 3 under the rule); the others thawed, B3 sympy started again. Running: B1 dask c0, c1 (rerun without the
  PC memory cap), B1 xarray c1, c3, B3 sympy; 75 GiB available, 244 GB of disk; 0 failed units.
- PC: dask 4, sympy 1 runs; 0 failed; C: 17 GB free.

## 12:20Z — user's decisions: B1 dask chunk 3 rerun; harness-cap audit; B1c step 4 conditions

- B1 dask chunk 3: started again without the harness cap 12:19:26Z (tmux nriso-b1-dask-c3, NRISO_ONLY=3), under the
  three-stop rule. Record corrected (results/cloud/nriso_memory/b1-dask-c3.json): the two oom-kills of 21 December were
  the harness's 24 GiB cap, not the machine; its earlier status kept beside. nriso_compare.py: a pair with an isolated
  result is isolated whatever a record says, so the label comes off as its pairs finish.
- Audit of "did not run in isolation (memory)": the only such record is B1 dask chunk 3 (harness cap, above). The cap
  also killed B1 dask c0 (12-22 11:14Z), c1 (07:13Z), c2 (07:25Z): not recorded as memory, rerun since 11:46Z. B1b sympy
  (cost): memory-guard stops on the whole machine, no project file for sympy, no cap. Cloud sqlglot NameRTS (its project
  file also sets the PC's memory): all four chunks exit 0. PC NameRTS isolation (MemoryMax 16G): no oom-kill in
  nriso_main / nriso_full / nriso_hold logs (oom counters 0). B1 sympy stays out (~195 GB per pair measured).
- B1c: xarray 56 pairs / 15 breaking, sqlalchemy 56 / 15, frozen 08:5xZ. Step-3 estimate not yet made. Step-4 runner
  (b1c_tools.py) wired for ValueRTS (v2.6.2), traditional rule, testmon only; NameRTS and EkstaP are in b1.run_pair but
  not switched on for B1c; pytest-impacted and order-in-file are not wired. B1C_PREREG.md has the CPU-set amendment.
  So step 4 does not start yet (no go file).
- User: from step 4's start, NameRTS on the old benchmarks gets only the cores and memory step 4 leaves free (to be
  built into the step-4 scheduler and memguard before the go file).

## 12:36Z — B1c step 4 started on the cloud (user, ~12:25Z): ValueRTS and testmon, first two pairs

- User: start the step-3 estimate from real runs (ValueRTS v2.6.2 + testmon on the first two pairs of each of the 10
  frozen projects; rows are real step-4 rows) and, in parallel, connect NameRTS, EkstaP, pytest-impacted (both
  configurations) and order-in-file, each smoke-tested on a B1 pair first. Limits: ValueRTS + testmon over 5 days or
  everything over 10: stop and ask; else continue on all pairs without waiting.
- Cloud set-up: ~/devmap-v262 cloned from a bundle of the tag (HEAD 47a42433, src clean, no remote); warm_check.py
  copied (it was not on the cloud); b1c.py, b1.py, pipeline.py, b1c_tools.py md5-equal on both machines. All 10
  projects: tool from devmap-v262, testmon present, environment hash B1's, machine cloud.
- b1c_tools.py (2492bd5d): go file per project (overnight/b1c-tools.go.d/PROJECT = sha256 of its pairs.json), tools from
  B1C_TOOLS (recorded as tools_on), tag checked strictly. The frozen lists were not on the cloud (made on the PC): copied,
  sha256 equal to the pushed copies; 10 go files written 12:33Z.
- cloud/b1ct_sched.py (new): placement as the plain runs (long suites on their own core, xarray one CPU), cap
  ~/cloud-queue/b1c.cap (16 now), pylint one at a time, CPU set fixed per run (never re-pinned), error twice = FAULT.
  slot.sh, memguard.sh, loadguard.sh count step 4 as B1c (NameRTS gets what step 4 leaves; "waiting" = pairs held by
  places or memory, not by step 4's own cap). lanes/b1c_pull.sh also pulls tools.jsonl, b1ct job records, progress.
- 12:34:15Z: 14 runs started, 3 first pairs queued. Progress reports give pairs done per tool, faults, hours only.

## 12:48Z — step 4: three harness faults in the first minutes, fixed; affected rows superseded and rerun

- sqlglot: launched through cloud/envpass.py, which imports pipeline before the tag's src, so b1c_tools.py's check (tool
  from devmap-v262) refused at import (exit 1, no row). The scheduler counted failures by rows only and relaunched it
  ~8 times (12:34-12:39Z). Fixed: b1c_tools.py passes MALLOC_ARENA_MAX itself (5a9170c2), no envpass for tool runs, and
  two launches without a good row = FAULT (b1ct_sched.py). The scheduler's stop at 12:39Z also ended its tmux session
  (my pkill pattern matched the shell); restarted 12:42Z, adopting the runs in flight.
- Per-pair check: warm_check.cpu_set read cpu.max as raw text. systemd turns the cpu controller on for the jobs' slice
  only while some unit there has a CPU quota, so the file comes and goes: "absent" vs "max 100000" (both: no quota)
  looked different, and selections deleted their warmed base and took a fresh one (valid selections, rows marked).
  Fixed: the quota as it acts ("max" or Q/P; 61b3d7b6). Rows that started before 12:46Z whose only differences were
  cpu_max are superseded (kept; results/b1c/PROJECT/tools_superseded.jsonl; scoring skips them) and their pairs run
  again (B1C_PREREG.md: harness fix applies to all tools, listed, affected rows rerun): datasette 0, 1, loguru 0, pvlib 0,
  pygments 0, 1, pylint 0 so far; rows of runs started before the fix are handled the same when they end.
- Running: 1 scheduler (tmux b1ct). Progress so far, pairs with a good row: loguru 2 (1 superseded), pvlib 1, datasette
  0 of 2 kept; faults: none open.

## 12:59Z — step-3 estimate sent; step 4 on all pairs of the 10 frozen cloud projects

- Estimate (b1c_estimate.py, results/b1c/ESTIMATE.md): ValueRTS + testmon 163 cloud run-h, 13.8 cloud wall-h (USD ~20 at
  1.4528/h, c2d-standard-32 on demand) and PC 30 wall-h (dask, sympy provisional) = 1.27 days; everything 2.24 days.
  Under the user's stop rule (5 / 10 days): continued without waiting, ~/cloud-queue/b1ct.all written.
- NameRTS inclusion decision in B1C_PREREG.md: all 12 projects (multiples 0.07-1.02 of V+T, rule <= 2; memory: ran on
  every B1 pair on the PC).
- Three-stop rule: memguard now counts only memory stops (MemAvailable < 25 GiB, deadlock). The B1C-rule stops made
  only for a step-4 slot with 27-64 GiB free are not counted (B1 xarray c1 x2, B1 dask c0/c1), pending the user's word.
- Smoke test NameRTS + EkstaP: b1c_smoke.py on B1 pvlib rank 0 (cloud, unit cj-smk-nrek-pvlib-r0, NameRTS slot class).

## 13:13Z — item B: the other tools connected to the B1c runner

- Smoke tests on B1 pairs (never B1c), results/b1c/smoke/ on the cloud:
  - EkstaP (B1 pvlib rank 0, through b1.run_pair): same selection as the stored B1 row in S and F (1,375 tests, 51 files).
  - order-in-file (b1c_more.py on B1 loguru 940b7cfea0be): v2.6.2 with F2 gives exactly the stored v2.6.0+order entry in S
    and F; v2.6.2's default reproduces v2.6.0's stored default ("check" equal, raw selection equal).
  - pytest-impacted default (B1 loguru 06e0d3adfed7): identical to the stored row in S and F, changed files equal.
    no-dep-files: no stored B1 row exists for any pair, so it cannot be smoke-tested as asked; held off B1c, user to decide.
  - NameRTS: the first smoke run failed at init on the cloud: /home/thnam is a link and NameRTS resolves the project root,
    then refuses paths given through the link (the cloud's isolation jobs already use the real path). Rerun with
    PROVISO_WORK as the real path: running (init 88 s). NameRTS and EkstaP select test files by relative path, so the
    path in test ids (pylint: 11 of 2,004) does not enter their scoring.
- Runner: b1c_tools.py B1C_ROUND (a later round from a copy of the step-4 map: ValueRTS not recorded again; rows in
  tools-ROUND.jsonl); b1c_more.py (order-in-file, impacted); impacted/settings.json "b1c/P" from layouts only;
  b1ct_sched.py later rounds switched on by ~/cloud-queue/b1ct.rounds ("more" now; "nrek" once its smoke passes), on
  pairs with a good vt row, a project's later rounds after all its vt pairs are launched.
- Incident 13:07-13:08Z: my first priority rule for the smoke tests (at most 2 at once) let a waiter held by that count
  trigger memguard's B1c rule three times: B3 sympy c0, B1 xarray c3 and c1 stopped and requeued (memory 52-92 GiB
  free: not counted for the three-stop rule). Count limit removed 13:09Z (slot.sh d80ebeb4).

## 13:16Z — NameRTS smoke passed; NameRTS + EkstaP round switched on

- b1c_smoke.py on B1 pvlib rank 0 with PROVISO_WORK as the real path: NameRTS 159 tests in 1 file in S and F, EkstaP
  1,375 in 51, both equal to the stored B1 row. ~/cloud-queue/b1ct.rounds = more, nrek. The first failed run's record is
  kept as results/b1c/smoke/ekstap-namerts-pvlib-r0.link-path-fault.json.

## 13:17Z — night-watch check

- Cloud: 15 tmux sessions; units: 16 step-4 runs (sqlalchemy 6 and xarray 2 on their own cores, 8 short), NameRTS B1
  dask c0, c1 running; B3 sympy c0, B1 xarray c1/c3 and B1 dask c3 wait for a slot (step 4 holds 24 of 32 logical CPUs).
  No failed unit, no FAULT, no error row. Memory 65 GiB available, disk 235 GB free, ssh fine.
- Step 4: ValueRTS + testmon pairs done datasette 6, loguru 6, seaborn 5, pylint 3, sqlglot 3, sphinx 3, pvlib 2,
  pygments 2, sqlalchemy 0, xarray 0 (first long pairs still running); 3.7 h. Later rounds on (more, nrek), none started
  yet (they wait until each project's vt pairs are all launched).
- PC: B1c walks dask and sympy running (to 15 breaking ~4.2 h); all loops present, no failed units; trackf_final waits
  for the walks; C: 17 GB free (over 14). Pulls current, nothing unpushed. Monitor re-armed (b3yi226k6).

## 13:44Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row; 16 step-4 runs at the cap (24 logical CPUs); NameRTS B1 dask c0 and B1
  xarray c3 running, the rest waiting for a slot. Memory 36 GiB available, disk 234 GB free.
- Step 4 pairs done (ValueRTS + testmon): loguru 14, datasette 13, seaborn 8, pylint 6, sqlglot 5, sphinx 5, pvlib 2,
  pygments 2, xarray 0, sqlalchemy 0; 6.4 h. xarray r0/r1 (started 12:35Z, before the quota fix) ended with only
  cpu_max differences: superseded by the rule (kept) and running again (a2), as designed; sqlalchemy r0/r1 started
  before the fix too and will be handled the same if affected.
- PC: walks running, no failed units, C: 17 GB free; pulls current; nothing unpushed.

## 14:14Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row; step 4 at the cap. Pairs done (ValueRTS + testmon): datasette 21,
  loguru 20, seaborn 16, pylint 9, sqlglot 8, sphinx 8, pvlib 4, pygments 2, sqlalchemy 2, xarray 1; 13.9 h, 398 queued.
  sqlalchemy r0/r1 (started before the quota fix) came out clean, not superseded. Memory 60 GiB available, disk 232 GB.
- NameRTS on the old benchmarks: memguard's B1C rule stopped B1 xarray c3, c1 and B1 dask c1, c0 for step-4 slots
  (13:48-14:11Z, MemAvailable 25-51 GiB): requeued, not counted for the three-stop rule (counting rule pending the user).
- PC: walks running, no failed units, C: 17 GB free; pulls current; nothing unpushed.

## 14:44Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row; step 4 at the cap. Pairs done (ValueRTS + testmon): datasette 29,
  loguru 24, seaborn 22, pylint 12, sqlglot 11, sphinx 11, pvlib 10, sqlalchemy 6, xarray 2, pygments 2 (ranked last by
  suite length; it runs later); 24.6 h, 363 queued. Memory 45 GiB available, disk 228 GB.
- memguard B1C rule: B1 xarray c3 (14:27Z) and c1 (14:43Z) stopped for step-4 slots (MemAvailable 58, 30 GiB):
  requeued, not counted. Only B1 dask c1 of the old-benchmark NameRTS jobs is running.
- PC: walks running, no failed units, C: 17 GB free; pulls current; nothing unpushed.

## 15:14Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row, no scenario timeout in any step-4 row. Pairs done (ValueRTS + testmon):
  datasette 36, loguru 31, seaborn 27, pvlib 17, pylint 16, sphinx 14, sqlglot 13, sqlalchemy 7, xarray 4, pygments 2;
  31.2 h, 329 queued. Load 110 on 32 logical CPUs (the test processes' own threads); sqlalchemy pairs up to 6,110 s
  (projected 4,304 s: the long-run wall projection rises to ~12 h for sqlalchemy, still far inside the stop rule).
  Memory 72 GiB available, disk 224 GB.
- memguard B1C rule: B1 dask c1 stopped again at 14:50Z (MemAvailable 34 GiB), requeued, not counted. NameRTS B1 dask c0
  and B3 sympy c0 running.
- PC: walks running, no failed units, C: 17 GB free; pulls current; nothing unpushed.

## 15:44Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. Pairs done (ValueRTS + testmon): datasette 44, loguru 36, seaborn 32,
  pvlib 24, pylint 19, sphinx 16, sqlglot 16, sqlalchemy 10, xarray 5, pygments 2; 39.5 h, 295 queued. Memory 57 GiB
  available, disk 222 GB.
- memguard B1C rule: B3 sympy c0 (15:30Z, 39 GiB free) and B1 xarray c3 (15:38Z, 47 GiB) stopped for step-4 slots,
  requeued, not counted. NameRTS B1 dask c0 and B1 xarray c3 running.
- PC: walks running, no failed units, C: 17 GB free; pulls current; nothing unpushed. Monitor re-armed.

## 16:18Z — user decisions (~16:00Z) carried out

- Three-stop rule: only memory stops count; stops for a step-4 core or slot never count. memguard.sh already counts
  this way (since 12:55Z); only its comment changed (3196e79a… on the cloud).
- pytest-impacted no-dep-files: smoke test `b1c_more.py smoke-nodep` on B1 pairs only (cloud, smk units, never a B1c
  pair): loguru's 5 smoke pairs and pvlib's 5 (dependency-file pairs first). 20 scenario checks, all pass:
  loguru 9 with pyproject.toml changed (subset), 1 without (equal); pvlib 4 subset, 6 equal. results/b1c/smoke/nodep-*.json.
  Switched on in b1ct_sched.py (f860a74c…): the "more" round runs default and no-dep-files; a pair counts done for
  "more" with order + both configurations. Scheduler restarted 16:16Z (adopted 15 runs in flight).
- Estimate update from 251 step-4 rows (results/b1c/ESTIMATE.20261222T16.md): ValueRTS + testmon 1.29 days, everything
  2.28 days (step 3: 1.27 / 2.24); cloud ~$22 / ~$39. The NameRTS decision in B1C_PREREG.md stays as written at step 3.

## 16:19Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. Pairs done (ValueRTS + testmon): datasette 46/55, loguru 40, seaborn 37,
  pvlib 32, pylint 23, sphinx 23, sqlglot 20, sqlalchemy 11, xarray 7, pygments 2; 46.9 h, 262 queued. datasette's 9
  remaining pairs (46-49, 53, 55, 59, 64, 66) are queued behind the cap, not faulted; no later round has started yet
  (a project's later rounds start once none of its step-4 pairs is left to launch). Memory 68 GiB available, disk 218 GB.
- memguard B1C rule (slot stops, never counted): B1 xarray c3 15:45Z, B1 dask c0 15:55Z, B1 xarray c1 16:06Z.
  NameRTS B1 dask c0 and B3 sympy c0 running.
- PC: walks running, no failed units, C: 17 GB free; pulls current; nothing unpushed.

## 16:44Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row; no new memguard stop since 16:06Z. Pairs done (ValueRTS + testmon):
  datasette 47/55, loguru 43, seaborn 41, pvlib 35, sphinx 26, pylint 25, sqlglot 25, sqlalchemy 13, xarray 9,
  pygments 2; 54.2 h, 239 queued; no later round started yet. Memory 35 GiB available, disk 215 GB.
  NameRTS B1 dask c0 and B3 sympy c0 running.
- PC: walks running, no failed units, C: 17 GB free; pulls current; nothing unpushed. Monitor re-armed (it had
  expired at ~16:15Z unnoticed; its filter now also shows later-round starts).

## 17:14Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. Pairs done (ValueRTS + testmon): datasette 49/55, loguru 46/57,
  seaborn 44/51, pvlib 40/55, sphinx 31/51, sqlglot 30/57, pylint 28/52, sqlalchemy 15/56, xarray 10/56,
  pygments 4/57; 61.7 h, 211 queued; no later round started yet. Memory 38 GiB available, disk 212 GB.
- memguard B1C rule: B1 dask c0 stopped for a slot 16:50Z (MemAvailable 28 GiB), requeued, not counted.
  NameRTS B3 sympy c0 running.
- PC: walks running, no failed units, C: 16 GB free; pulls current; nothing unpushed.

## 17:44Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. Pairs done (ValueRTS + testmon): datasette 51/55, loguru 49/57,
  seaborn 47/51, pvlib 44/55, sphinx 37/51, sqlglot 35/57, pylint 32/52, sqlalchemy 16/56, xarray 13/56,
  pygments 7/57; 69.4 h, 181 queued; no later round started yet. Memory 62 GiB available, disk 210 GB.
- memguard B1C rule (slot stops, not counted): B3 sympy c0 17:20Z (33 GiB free), B1 dask c1 17:26Z (67 GiB).
  NameRTS B1 dask c0 and B1 xarray c3 running.
- PC: walks running, no failed units, C: 16 GB free; pulls current; nothing unpushed.

## 18:14Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. Pairs done (ValueRTS + testmon): datasette 52/55, loguru 52/57,
  seaborn 49/51, pvlib 48/55, sphinx 42/51, sqlglot 40/57, pylint 35/52, sqlalchemy 18/56, xarray 15/56,
  pygments 11/57; 77.9 h, 153 queued; no later round started yet. Memory 47 GiB available, disk 208 GB.
- memguard B1C rule (slot stops, not counted): B1 xarray c3 18:04Z (66 GiB free), B3 sympy c0 18:11Z (48 GiB).
  NameRTS B1 dask c0 running.
- PC: walks running, no failed units, C: 16 GB free; pulls current; nothing unpushed.

## 18:44Z — night-watch check (held: Track F v2.6.2 timing block running; committed after it)

- PC: trackf_final found the B1c walks (dask, sympy) complete at 18:18:26Z and started the timing block
  trackf-v262-20261222T181826 (try 1). No commits, no PC work during it; this check read logs only. No failed units;
  C: 15 GB free (17 GB at 16:44Z; over the 12 GB rule, watched).
- Cloud: no failed unit, no FAULT, no error row; no memguard stop since 18:11Z. Pairs done (ValueRTS + testmon):
  datasette 54/55, loguru 54/57, seaborn 50/51, pvlib 51/55, sphinx 46/51, sqlglot 46/57, pylint 38/52, sqlalchemy 21/56,
  pygments 17/57, xarray 16/56; 86.9 h; no later round started yet. Memory 75 GiB available, disk 205 GB.

## 19:13Z — night-watch check (held: timing block trackf-v262-20261222T181826 running)

- PC: block running (try 1, since 18:18:26Z); read-only check; no failed units; C: 20 GB free.
- Cloud: no failed unit, no FAULT, no error row. Pairs done (ValueRTS + testmon): seaborn 51/51 (all), loguru 56/57,
  datasette 54/55, pvlib 53/55, sqlglot 50/57, sphinx 48/51, pylint 40/52, pygments 24/57, sqlalchemy 22/56,
  xarray 18/56; 92.9 h. Memory 55 GiB available, disk 203 GB.
- Later rounds: none started yet, seaborn included. By design (b1ct_sched.py) they take only the places no step-4 pair
  can take, and with ~120 step-4 pairs still queued every place goes to step 4.
- memguard: B1 xarray c1 stopped 19:03Z for MEMORY (MemAvailable 24 GiB, under 25), requeued. Memory stops since
  11:19Z under the three-stop rule: B1 xarray c1 1, B3 sympy c0 1 (12:03Z deadlock); nothing left out. The 12:59Z
  xarray c1 stop was the CPU rule and does not count.

## 19:44Z — night-watch check (held: timing block running)

- PC: block trackf-v262-20261222T181826 running; read-only; no failed units; C: 19 GB free.
- Cloud: no failed unit, no FAULT, no error row. Pairs done (ValueRTS + testmon): datasette 55/55, loguru 57/57,
  seaborn 51/51 (all three complete), sqlglot 55/57, pvlib 54/55, sphinx 50/51, pylint 43/52, pygments 36/57,
  sqlalchemy 23/56, xarray 20/56; 100.0 h, 79 queued; later rounds not started (step 4 takes every place).
  Memory 61 GiB available, disk 199 GB.
- memguard slot stops (not counted): B1 xarray c1 19:16Z, B1 dask c0 19:28Z.

## 20:14Z — night-watch check (held: timing block running)

- PC: block trackf-v262-20261222T181826 running; read-only; no failed units; C: 19 GB free.
- Cloud: no failed unit, no FAULT, no error row, no memguard stop since 19:28Z. Pairs done (ValueRTS + testmon):
  complete: datasette 55, loguru 57, pvlib 55, seaborn 51, sphinx 51, sqlglot 57; pygments 47/57, pylint 46/52,
  sqlalchemy 26/56, xarray 22/56; 109.5 h, 59 queued; later rounds not started. Memory 63 GiB available, disk 196 GB.

## 20:3xZ — later rounds: two harness faults; both rounds off; step-4 detail files overwritten (datasette)

- 20:22Z the first later rounds started on datasette (step 4 complete there).
- "more" (b1c_more.py): every pair run of a project shared one tree (trees/b1cmore): concurrent runs hit git's
  index.lock and could check out under each other, so its "ok" rows are not trusted either. The scheduler also counted
  error ROWS (a run writes three), so rank 0 was faulted after one run. Paused at 20:24:53Z (b1ct.rounds). Fix
  written (one tree per pair, MORE_FIX_T 20:35Z: earlier rows superseded; errors counted per run), uncommitted and not
  deployed: the Track F block forbids commits on the PC; it goes in after the block.
- "nrek" (b1c_tools.py, B1C_ROUND=nrek): rows status ok but NameRTS and EkstaP init failed in every one
  (NameRTS/src/checksum.py load_code_from_pyc; namerts_driver shutil.copy). Worse: B1C_ROUND only moved the map; the
  runs wrote S_/F_selections.json, config_excluded.json, nr-cache, ek-cache into proviso-work/v2/datasette/b1/ID12,
  the step-4 pair directory. 34 step-4 selection files (datasette ranks 0-11, 13, 14, 16) no longer match the sha256
  their step-4 rows record; no copy on the PC. Every other project's files match (checked against every row).
  Step-4 rows themselves are intact. Rounds file emptied 20:30:10Z (standing permission: these runs' rows are
  superseded anyway; marker ~/cloud-queue/nrek-stopped-20261222.txt; no nrek unit was running). Nothing deleted.
- Asked the user how to recover the 15 datasette pairs' step-4 selection detail.

## 20:44Z — night-watch check (held: timing block running); correction to 20:3xZ

- Correction: at 20:30Z I listed units with the wrong systemctl scope (system, not --user) and wrote "no nrek unit was
  running". Six nrek runs (datasette ranks 12, 15, 17-20) were in flight and ran to their end by 20:33:07Z. Damage
  re-checked against every step-4 row: datasette 46 selection files over ranks 0-20 no longer match their rows'
  sha256; every other project matches. No later-round unit has run since 20:33Z (rounds file empty).
- PC: block trackf-v262-20261222T181826 running; read-only; no failed units; C: 19 GB free.
- Cloud: no failed unit, no step-4 FAULT, no error row. Step 4 done: datasette, loguru, pvlib, pygments, seaborn,
  sphinx, sqlglot all complete; pylint 50/52, sqlalchemy 27/56, xarray 24/56; 115.1 h; 9 runs (pinned places of the
  long projects). Memory 86 GiB available, disk 194 GB. Monitor re-armed without the per-unit "Running as unit" lines.

## 20:5xZ — Track F final block try 1 exit 1 (kept), try 2 started

- trackf-v262-20261222T181826 ended 20:49:08Z with exit 1: RecursionError in heldout_b1.py make_tree (line 420). Cause:
  trackf.py final calls setup(bench, p) for every item and heldout_b1 wraps PL.make_tree again on each call
  (orig_make_tree = the already wrapped one), so the chain grew by one per held-out item until Python's recursion
  limit at item 1102. Block not discarded ("end kept", others seen none): 1102 rows kept. Memory peak 16.0G (the
  unit's cap) in the same unit; not the cause of the error, noted.
- trackf_final try 2 (trackf-v262-20261222T204908) started at once; kept rows are not redone, so it runs only the
  rest (s3transfer 6, urllib3) and stays far from the limit. Harness fix (wrap once) to be written after the block,
  in its own commit; not needed for this block.

## 20:56Z — Track F final block done; held entries above committed now

- trackf_final: try 2 exit 0 at 20:55:52Z, not discarded; REPORT 20:55:56Z, rows_v262.jsonl (cef22da4), blocks.jsonl
  (b9aa1212), V262.md (c3de36b9) committed and pushed by trackf_final. 1208 of 1208 items timed (1102 in try 1, 106 in
  try 2), one row per item, every call rc 0. Selection differs from the stored v2.6.0 one in 9 rows, all b1/pylint S,
  each with 0 tests more and 0 fewer (to look at: pylint is the one project with test ids carrying a path).
- The entries from 18:44Z to 20:5xZ above were written during the block and appended now, as the block rule asks.
- Harness fixes committed: b1c_more.py (one tree per pair) and cloud/b1ct_sched.py (MORE_FIX_T, errors per run).

## 21:01Z — dask and sympy lists frozen; step 4 started on the PC

- Walks complete (trackf_final saw them at 18:18Z). b1c.py freeze: dask 58 pairs (50 core + 8 extension breaking;
  stop: 15 breaking pairs at rank 97; none ineligible), sympy 52 (50 + 2; 15 breaking at rank 55; none ineligible).
  pairs.json/PAIRS.md committed (25522dac, d783e6e4, 767b416e, 167999b8) and pushed; go files written 20:58:40Z with
  sha256 equal to the pushed copies. No B1c pair of any project is a B1 pair (checked on both machines), so step 4's
  out-dir (P/b1/ID12, deleted before each run by b1c_tools.py) holds no B1 data anywhere.
- PC step-4 runner written: lanes/b1ct_pc.py (c7075d7f): b1c_tools.py pair, testmon on, 3 runs at most, MemAvailable
  >= 6 GiB, C: > 14 GB, hold file, timing blocks freeze runs; first two pairs per project first; two launches without
  a good row = FAULT.
- First start 20:58:43Z: all three runs failed at once (KeyError 'settings': the first 10 dask and 8 sympy PC plain rows
  predate df06f529 and hold no settings); no row written; runner stopped 20:59:34Z. Fix cc73a117: for such rows the
  row's machine stands in for the CPU check and the row records "plain_cpu_model: not recorded". Restarted 21:00:06Z:
  sympy r0, r1 and dask r0 running.

## 21:16Z — night-watch check

- Cloud: no failed unit, no step-4 FAULT, no error row. Step 4 complete for 8 projects (pylint now too);
  sqlalchemy 28/56, xarray 26/56; 118.2 h. Memory 86 GiB available, disk 192 GB. Later rounds still off.
- Idle CPUs: only the 8 long places were in use (LONG_MAX) with 16 of 32 logical CPUs idle, yet b1c.state said
  "50 waiting", so slot.sh kept every NameRTS job out. Cause: b1ct_sched.py counted every queued pair as waiting
  whenever the cap had room. Fix (cloud/b1ct_sched.py f3f6f206…): only pairs the place rule lets start now count.
  Deployed with the b1c_more.py fix (3a3537f1…; inactive while the rounds file is empty); scheduler restarted 21:15Z
  (adopted 8 runs): "0 waiting", three NameRTS jobs on the old benchmarks started at once.
- PC: step 4 running (sympy r0, r1, dask r0, since 21:00Z); no row yet; no failed unit; C: 18 GB; MemAvailable 19 GiB.
  Nothing unpushed. Monitor re-armed (now also the PC step-4 log).

## 21:44Z — night-watch check

- Cloud: no failed unit, no step-4 FAULT, no error row. sqlalchemy 31/56, xarray 28/56 (8 long places), 45 pairs
  queued; 123.6 h. NameRTS on the old benchmarks now on the free CPUs: B1 dask c0, c1, B1 xarray c1, B3 sympy c0.
  Memory stops (counted, three-stop rule): B1 dask c0 21:32Z, B1 xarray c3 21:33Z (MemAvailable 24 GiB); counted since
  11:19Z: B1 dask c0 1, B1 xarray c1 1, B1 xarray c3 1, B3 sympy c0 1; nothing left out. MemAvailable 33 GiB, disk 189 GB.
- PC step 4: first row dask r0 21:40:57Z, ok, 2,429 s (estimate 3,133 s/pair), machine pc, env c5efda39 (as the plain
  run), 12 CPUs no quota, plain_cpu_model "not recorded" as designed; testmon and ValueRTS ran. dask r1, sympy r0, r1
  running. C: 17 GB, MemAvailable 14 GiB, no failed unit; nothing unpushed.

## 21:52Z — B1 dask NameRTS isolation left out (three-stop rule)

- memguard counts stops per job (b1-dask = all its chunks), not per chunk: my 21:4xZ entry counted per chunk; wrong.
  Counted stops of job b1-dask since 11:19:09Z: c0 21:32:30Z, c0 21:46:19Z, c1 21:49:28Z (MemAvailable 24, 24, 23 GiB);
  10 B1C slot stops not counted. At the third, memguard left the job out: LEFT OUT (cost), c1 not requeued; record
  results/cloud/nriso_memory/b1-dask.json. memguard wrote only the last stop and c1's peak (13.9 GiB); I added
  counted_stops_detail (all three), uncounted_stops 10, and a note that c0's run stopped at 19:28Z had peaked at
  51.7 GiB. The "why" wording is memguard's, as the user set it for B1b sympy.
- The stops came after 21:15Z, when NameRTS got the CPUs step 4 cannot use: MemAvailable now dips under 25 GiB with
  the eight long sqlalchemy/xarray runs.
- c0, c2, c3 of b1-dask are still queued; they run if they fit (user: jobs that fit keep running) and any further
  memory stop leaves that chunk out at once. Job b1-xarray: 2 counted stops (c1 19:03Z, c3 21:33Z); B3 sympy: 1.
- NAMERTS_ISOLATED_VS_ONEPROCESS.md/.json regenerated: B1 dask 50 pairs, none isolated, single-process rows labelled.

## 21:55Z — B1 xarray NameRTS isolation left out (three-stop rule)

- Job b1-xarray: counted stops c1 19:03:04Z, c3 21:33:47Z, c1 21:54:50Z (MemAvailable 24 GiB each); 15 slot stops not
  counted. Left out (cost), c1 not requeued; record results/cloud/nriso_memory/b1-xarray.json (peak 28.5 GiB before
  its last stop), completed with counted_stops_detail as for b1-dask. NAMERTS_ISOLATED_VS_ONEPROCESS.md/.json
  regenerated: B1 xarray 50 pairs, none isolated, single-process rows labelled.
- Both left-outs follow from NameRTS running beside the eight long step-4 runs since 21:15Z (MemAvailable dips under
  25 GiB). Still running: B1 dask c0 (queued chunk of a left-out job), B3 sympy c0 (1 counted stop). Told the user.

## 22:14Z — night-watch check

- Cloud: no failed unit, no step-4 FAULT, no error row. sqlalchemy 33/56, xarray 30/56 (8 long places), 41 queued;
  128.0 h. NameRTS: only B3 sympy c0 running (1 counted stop); B1 dask c0 stopped 22:04Z, not requeued (job left out);
  B1 dask c2 slot stop 22:10Z (not counted). MemAvailable 35 GiB, disk 187 GB.
- PC step 4: dask r0 ok 2,429 s, r1 ok 1,770 s (first two pairs done; env c5efda39); dask r2, sympy r0, r1 running.
  C: 17 GB, MemAvailable 11 GiB, no failed unit. Nothing unpushed.
- Open with the user: hold NameRTS until step 4's long runs end, or keep; the 21 datasette pairs (rerun or label).

## 22:21Z — B3 sympy NameRTS isolation left out (three-stop rule)

- Job b3-sympy__sympy: third counted memory stop 22:21:15Z (c0, MemAvailable 24 GiB, peak 62 GiB before the stop);
  left out (cost), not requeued; record results/cloud/nriso_memory/b3-sympy__sympy.json completed with counted_stops_detail.
  NAMERTS_ISOLATED_VS_ONEPROCESS.md/.json regenerated.
- Left out tonight: B1 dask 21:49Z, B1 xarray 21:54Z, B3 sympy 22:21Z, all after NameRTS got the CPUs beside the long
  step-4 runs (21:15Z). Hold-or-keep question is with the user; nothing changed meanwhile.
- PC step 4: sympy r0 ok 4,667 s, r1 ok 4,600 s (env 3e9a6f03); TDAD's "ran out of memory (over 23 GB)" is the B1
  stored reason, carried over. dask and sympy first-two-pairs checks done.

## 22:45Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. sqlalchemy 34/56, xarray 31/56 (8 long places), 39 queued; 130.0 h.
  NameRTS: B1 dask c2 and B1 xarray c3 (chunks of left-out jobs, run while they fit); every other old-benchmark job
  started or left out, so no cleared work waits; load 17. MemAvailable 47 GiB, disk 184 GB.
- PC step 4: dask 2/58, sympy 2/52 done ok; dask r2, r3, sympy r2 running. C: 17 GB, MemAvailable 13 GiB. Nothing
  unpushed. MORNING_REPORT_1221.md updated.

## 23:14Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. sqlalchemy 36/56, xarray 34/56 (8 long places), 34 queued; 135.7 h.
  B1 xarray c3 stopped 23:13Z, not requeued (job left out 21:54Z; record's stop list completed). NameRTS: only B1 dask
  c2 running (left-out job's chunk). Load 76 on 32 logical CPUs (busy). MemAvailable 43 GiB, disk 183 GB.
- PC step 4: dask 4/58, sympy 2/52 done ok; dask r4, sympy r2, r3 running. C: 16 GB, MemAvailable 13 GiB. Nothing
  unpushed. Open with the user: the 21 datasette pairs (rerun or label).

## 23:44Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. sqlalchemy 37/56, xarray 36/56 (8 long places), 31 queued; 138.4 h.
  NameRTS: B1 dask c2 running; c3 slot stop 23:40Z (not counted; requeued as a chunk of the left-out job). Load 69.
  MemAvailable 31 GiB, disk 181 GB.
- PC step 4: dask 5/58, sympy 3/52 done ok; dask r5, sympy r3, r4 running. C: 16 GB, MemAvailable 15 GiB. Nothing
  unpushed. Open with the user: the 21 datasette pairs.

## 00:14Z — night-watch check

- B1 dask c3 (the uncapped rerun) stopped 00:02:55Z, not requeued (job left out 21:49Z); peak 33.3 GiB; records
  b1-dask.json and b1-dask-c3.json updated. NAMERTS_ISOLATED_VS_ONEPROCESS regenerated 00:0xZ: B1 xarray 15 of 50
  pairs isolated. Source: results/cloud/nriso/b1-xarray.json (f81a4878, pulled 23:14Z), the job's merge written by
  nriso_cloud.sh when its last chunk ended (23:13Z), from the chunk files c0-c3 of 12-20/12-21; pairs finished in
  isolation stay isolated (user). Moves under 0.5 points (B1 pooled 41.8->42.1 / 42.3->42.5, difference +0.48 as before).
- Cloud: no failed unit, no FAULT, no error row. sqlalchemy 39/56, xarray 37/56, 28 queued; 142.4 h. NameRTS: only B1
  dask c2. Load 33. MemAvailable 40 GiB, disk 179 GB.
- PC step 4: dask 6/58, sympy 4/52 done ok; dask r6, sympy r4, r5 running. C: 16 GB, MemAvailable 16 GiB. Nothing
  unpushed. Open with the user: the 21 datasette pairs.

## 00:44Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. sqlalchemy 42/56, xarray 39/56, 23 queued; 148.0 h. NameRTS: only B1
  dask c2. Load 22. MemAvailable 50 GiB, disk 177 GB.
- PC step 4: dask 7/58, sympy 4/52 done ok; dask r7, sympy r4, r5 running. C: 15 GB (17 GB at 21:44Z; the runner
  holds at 14 GB and I tell the user), MemAvailable 12 GiB. Nothing unpushed. Open with the user: the 21 datasette pairs.

## 01:14Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. sqlalchemy 44/56, xarray 42/56, 18 queued; 152.7 h. NameRTS: only B1
  dask c2. Load 118 (busy). MemAvailable 88 GiB, disk 175 GB.
- PC step 4: dask 8/58, sympy 5/52 done ok; dask r8, sympy r5, r6 running. C: 14.8 GB (15.2 at 00:44Z, ~0.8 GB/h);
  the runner holds at 14 GB, about 01:15Z + 1 h; user told at 00:44Z. MemAvailable 16 GiB. Nothing unpushed.

## 01:44Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. sqlalchemy 45/56, xarray 43/56, 16 queued; 154.6 h. NameRTS: only B1
  dask c2. Load 45. MemAvailable 82 GiB, disk 173 GB.
- PC step 4: dask 8/58, sympy 6/52 done ok; dask r8, sympy r6, r7 running. C: 14.5 GB (decimal, as the runner
  measures; df 13,865 MiB); hold at 14 GB expected ~02:20Z. MemAvailable 14 GiB. Nothing unpushed.

## 02:14Z — night-watch check

- Cloud: no failed unit, no FAULT, no error row. sqlalchemy 47/56, xarray 45/56, 12 queued; 158.8 h. NameRTS: only B1
  dask c2. Load 43. MemAvailable 88 GiB, disk 171 GB.
- PC step 4: dask 9/58, sympy 7/52 done ok; dask r9, sympy r7, r8 running. C: 14.1 GB (runner's measure): no hold yet;
  the next start after it falls under 14 holds. MemAvailable 13 GiB. Nothing unpushed.

## 02:43Z — dask and sympy move to the cloud (user, 23 Dec ~02:15Z)

- PC: no new B1c pair starts from 02:20:46Z (overnight/b1c_pc.hold); running: dask r10 (started 02:19:05Z), sympy r7,
  r8; their rows are kept and superseded (machine changed) when the cloud scheduler takes the projects' tool rows.
- Limits checked against the PC: tasks per unit cloud 143,995 / PC 29,802; ulimit -u 479,985 / 99,341; stack 8 MiB
  both; open files 65,536 both; the harness's 10 GB address-space cap the same. Thread room probe (dask's environment,
  MALLOC_ARENA_MAX=96, under the 10 GB cap): 12 visible CPUs 343 threads on both machines; 32 CPUs on the cloud 143
  (the 12-21 cause: thread pools sized by CPUs). unit_props/dask's CPUAffinity=0-11 are now long-run cores, so dask
  runs on 12 CPUs of the shared zone (8-15, 24-27).
- dask's equivalence check on the c2d machine started 02:27:12Z (cloud/equiv_one.sh EQUIV_AFFINITY, 7d63011f; run
  directly, unit cj-b1ct-equiv-dask-c2d: slot.sh's CPU-demand rule held it behind the long runs and a waiting check
  holds every other start). The earlier result kept as results/cloud_equiv/b1-dask.run7.json (cloud).
- Amendment in B1C_PREREG.md (485ffa34) before anything ran; b1c.py f56e1ea9 (MOVED, redo_todo, compare; B1's 1,800 s
  limit, final timeouts, 12 CPUs); cloud/b1ct_sched.py 76bb600f + 5450df41 (plain phase first, gate
  ~/cloud-queue/moved.ok/PROJECT, at most 8 moved runs, PC tool rows superseded); lanes/b1c_pull.sh (dask/sympy files,
  outputs to b1c-cloud/; tools_superseded and later-round rows of every project). PC's dask/sympy row files copied to
  the cloud (the cloud's older copies kept as *.cloud-before-20261223.jsonl; its 21 Dec outputs moved to
  b1c.cloud-20261221/). Environment hashes on the cloud: dask c5efda39, sympy 3e9a6f03 (B1's).
- sympy gate 02:35Z: 8 plain runs started 02:35:28Z (r0-r7). Scheduler restarted 02:35Z and 02:37Z (a pkill pattern also
  matched the restart's own shell; down 1.5 min, adopted all 16 runs).
- datasette: 21 step-4 rows (ranks 0-20) superseded 02:38Z (tools_superseded.jsonl), rerun by the scheduler after the
  moved projects; cause and fix results/b1c/datasette/SELECTION_OVERWRITE.md; fix b1c_tools.py (later round's PL.WORK
  at its own root, step-4 folder checked), deployed; later rounds stay off.
- Reports sent: results/b1c/PAIR_LISTS.md (12 projects, 657 pairs), NAMERTS_ISOLATED_VS_ONEPROCESS.md, trackf/V262.md
  (note: the 9 pylint rows are equal after tree-path renaming).

## 02:44Z — night-watch check

- Cloud: no failed unit. Running: 8 long step-4 runs (sqlalchemy 5, xarray 3), sympy plain runs r0-r7 (since 02:35Z),
  dask's check (since 02:27Z). 28 step-4 pairs queued (datasette's 21 reruns among them), 44 sympy plain runs to redo.
  NameRTS: B1 dask c2 stopped for slots 02:26Z, 02:35Z (not counted). Load 81; MemAvailable 85 GiB; disk 169 GB.
- PC: hold in force; sympy r7 ended 02:26:22Z; dask r10 and sympy r8 still running. C: 13 GB (over the 12 GB line),
  MemAvailable 15 GiB. Nothing unpushed. nw4.sh's progress line made tolerant of the moved projects' entries.

## 03:12Z — dask moves

- dask's check on the c2d machine ended exit 0: EQUAL on both pairs (17,458 and 17,429 ids, 0 differences; 68 failing
  on both for 001f4d0a). Pulled as results/cloud_equiv/b1-dask.c2d.json; note added to the amendment in B1C_PREREG.md.
- PC: last runs ended (dask r10 02:49Z, sympy r8 03:01Z, all ok); no B1c unit on the PC. PC tool rows dask 0-10 and
  sympy 0-8 copied to the cloud (sha256 equal), to be superseded there (machine changed).
- Gate ~/cloud-queue/moved.ok/dask written; scheduler superseded dask's PC plain rows 03:10:54Z. 102 plain runs to
  redo (sympy 44, dask 58), sharing 12 CPUs at most 8 at a time.

## 03:14Z — night-watch check

- Cloud: no failed unit. 16 runs: sqlalchemy 4 and xarray 2 (long cores), sympy plain r0-r7 (since 02:35Z),
  datasette reruns r10, r11 (r0-r9 rerun done). 15 step-4 pairs queued, 102 plain runs to redo (sympy 44, dask 58).
  Step 4 done: 7 of 10 cloud projects complete; datasette 44/55, xarray 50/56, sqlalchemy 50/56. Load 56;
  MemAvailable 85 GiB; disk 168 GB.
- PC: no B1c unit; C: 13 GB; nothing unpushed.

## 03:45Z — night-watch check

- Cloud: no failed unit. 16 runs = the cap: sqlalchemy 4 and xarray 4 (long cores), sympy plain r0-r7 (since 02:35Z;
  the PC's sympy plain runs took a median 3,631 s, max 4,376 s, so ~03:40-04:00Z expected). datasette reruns r0-r19
  done 03:36Z; 2 pairs queued behind the cap (not idle CPUs). Step 4: datasette 54/55, xarray 51/56, sqlalchemy
  52/56, 7 projects complete. Load 50; MemAvailable 84 GiB; disk 166 GB.
- PC: no B1c unit; C: 13 GB; nothing unpushed.

## 04:17Z — sympy's first plain runs; second CPU set for the moved projects

- sympy plain r0-r7 redone on the cloud, all ok, ended 03:49-03:52Z: breaking status equal to the PC walk on all 8
  (r0, r6 breaking on both); base failing 2 on both; no timeout. Slower than the PC: base suite 1,429-1,532 s (PC
  1,202-1,228 s), whole run 4,368-4,572 s (PC 3,628-4,127 s), against the 1,800 s limit per suite. dask plain r0-r3
  and sympy r8-r11 running since 03:49-03:52Z.
- With the step-4 queue empty, only 4 long runs left (cores 1, 3, 5, 6) and the moved projects held to 8 runs on one
  12-CPU set, 94 plain runs would take ~15 h at 8 at a time. cloud/b1ct_sched.py 44a896e5: a second set B (cores
  0-7, first threads and the siblings of 0-3), the same shape as set A where dask's check ran, used only while no long
  run holds a core of 0-7 and none is queued (long suites keep their own cores); 8 runs per set. Scheduler restarted
  04:16Z (by pid), adopted the 12 runs in flight. Memory is no limit: plain runs peak 1.5 GB (sympy), 2.8 GB (dask);
  MemAvailable 101 GiB.

## 04:17Z — night-watch check

- Cloud: no failed unit. 12 runs: sqlalchemy r62, r63 and xarray r79, r80 (long cores 1, 3, 5, 6), dask plain r0-r3,
  sympy plain r8-r11 (set A). 94 plain runs wait for set B, which opens when the four long runs end (long suites keep
  their own cores); not idle cleared work. datasette's 21 reruns all done (55/55, 03:56Z). Step 4: 8 of 10 cloud
  projects complete; xarray 54/56, sqlalchemy 54/56. Load 15; MemAvailable 98 GiB; disk 166 GB.
- PC: no B1c unit; C: 13 GB; nothing unpushed.

## 04:44Z — night-watch check

- Cloud: no failed unit. 9 runs: sqlalchemy r63 (core 3, the last step-4 pair of the cloud projects), dask plain
  r0-r3, sympy plain r8-r11. xarray 56/56 done 04:42Z; sqlalchemy 55/56. Fewer than 12 busy with 94 plain runs
  queued: held by the long-core rule (set B includes core 3) until r63 ends (started 03:34:07Z; sqlalchemy pairs median
  4,996 s, max 6,518 s, so ~05:00-05:20Z). Not changed: the wait is under an hour. Load 15; MemAvailable 110 GiB;
  disk 166 GB.
- PC: no B1c unit; C: 13 GB; nothing unpushed.

## 05:15Z — night-watch check

- Cloud: no failed unit. Step 4 (ValueRTS + testmon) of the ten cloud projects complete: sqlalchemy r63 ended
  04:52:41Z, 547 of 547 pairs. Set B opened then: 16 plain runs (dask r4-r12, sympy r12-r18), 8 per set; 78 to start.
  Redone so far: sympy 12 of 52, dask 4 of 58, all equal to the PC walk (status and breaking), no timeout.
- NameRTS isolation queue empty: every job finished or recorded (B1 sympy memory; B1 dask, B1 xarray, B1b sympy, B3
  sympy cost); the requeued B1 dask c2 was consumed as stale (its job left out). nrfill idle.
- Idle logical CPUs (16 of 32) are the second threads of the cores the plain runs use. The later rounds (order,
  pytest-impacted) stay off: they would share those cores while the plain runs are ~20% slower than on the PC against
  the 1,800 s limit, and the user put the moved projects first. Load 26; MemAvailable 109 GiB; disk 166 GB.
- PC: no B1c unit; C: 13 GB; nothing unpushed. Monitor re-armed.

## 05:31Z — user (23 Dec ~05:30Z): final NameRTS report; row check; plan for after the plain runs

- Later rounds stay off until dask's and sympy's plain runs are done (~10:30-11:00Z); then compare with the PC walk,
  list differing pairs in B1C_PREREG.md, then start together: ValueRTS + testmon on dask/sympy (first claim on the
  cores, long suites on their own), and on the rest the later rounds of the ten finished projects (order-in-file,
  pytest-impacted both configurations, EkstaP, NameRTS by the declared rule) and pytest-impacted on the four existing
  benchmarks.
- namerts_final.py (2a49e169) -> results/stats/NAMERTS_FINAL.md (9af8dcca): NameRTS per counted case, isolated where
  there is one, else stored single-process, with why. Pooled stored -> final: B1 complete 95 -> 96 of 116 breaking,
  mean share 44.9 -> 45.3; **B1b complete 124 -> 147 of 175 (+13.1 pts), did not run 41 -> 17**; B3 complete 253 ->
  255 of 322, median share 61.1 -> 64.7; held-out unchanged (all single-process: isolation waits for the user since
  12-06). Moves over 0.5 pts reported to the user with the file; no paper table changed.
- Labels found while building it: pylint (B1, B1b, B3) single-process is NameRTS's own mode (n = 1); B1b/B3 pytest: no
  isolation planned (NameRTS records nothing); B1 sqlalchemy: queued, never started (stored runs stop at collection);
  27 B1 xarray pairs and 1 B1 dask pair have isolated entries in which NameRTS did not run (single-process used).
  nriso_compare.py (72a0bfb5): the left-out dask record supersedes the stale chunk-3 note; reasons per project.
- nriso_rowcheck.py (2e7a84ad) -> results/cloud/NRISO_ROWCHECK.md: 4 success records short of their cases: B1 dask c1
  (1 of 13; 12 counted pairs with no isolated row anywhere: single-process, job left out for cost), B1 xarray c0 (11 of
  13 + 1 error row) and c2 (5 of 12), B3 xarray c0 (85 of 93); the B1/B3 xarray missing cases are in the merged files
  from earlier runs of the same job (B3 all with a selection; B1 xarray 2 with a selection, 7 without).

## 2026-12-23T05:51Z: later rounds prepared (rounds still off until dask's and sympy's plain runs are compared)
- NameRTS/EkstaP start-up fault (datasette "nrek", 22 Dec 20:25Z): cause found. b1.prepare_assets makes side trees
  b1-nr-w0 / b1-ek-w0 under one name per project; b1c_tools.py renamed only the main tree, so the 21 concurrent runs
  checked out over each other's NameRTS/EkstaP tree (shutil.copy and pyc checksum errors). Fix: each pair's side trees
  are its own (TREE-b1-nr-w0 ...), removed after the pair (b1c_tools.py, committed). cloud/b1ct_sched.py: a nrek row
  whose NameRTS or EkstaP "init failed" now counts as an error run (rerun once, then FAULT), not as done; scheduler
  restarted by pid 05:50:26Z, 16 runs adopted. No stored B1 row has such an error, so this costs nothing normally.
- b1c_smoke.py: superseded B1 rows are now matched by content (datasette's B1 pairs were rerun on 28 Nov under the same
  ids, so rank+id matched every row). Smoke on B1 datasette: rank 0 on the old code (PL.WORK fix), ranks 1 and 2 at
  the same time on the new code (side-tree fix under concurrency); results to follow.
- b1c_more.py one-tree-per-pair fix: committed (2c870b46) and deployed (md5 equal).
- pytest-impacted on the four existing benchmarks: settings.json gets b1/*, heldout/*, b1b/*, b3/* from layouts only
  (committed before any selection); impacted.py gets B1b (scenario R) and B3 (scenario A) in unstaged mode, trees
  re-created from stored data as namerts_isolation does (the installed 0.47.3 has --git-mode unstaged; checked);
  cloud/impacted_all.sh runs every project and both configurations, one cjob unit at a time. Not started.

## 2026-12-23T06:04Z: check
- Cloud: 16 cj-b1ct plain-run units (dask r13-r20, sympy r12-...), 0 failed units; plain runs redone today: sympy 12,
  dask 13, all ok, no timeout; 69 still to run (16 running). Load 22.6, MemAvailable 104 GiB, disk 166 GB free.
  rounds=[] (later rounds off as agreed). Smoke units cj-smk-nrek4/5 (B1 datasette ranks 0, 1, 2) running.
- PC: no B1c unit (hold since 02:20:46Z), no timing block, load 0.1, C: 13 GB free (over 12; under 14: told before,
  unchanged), unpushed 0. b1c_pull loop running (last round 05:47Z). Stopped one stale waiter of this session's own
  (warm_pairs2 finished 21 Dec 19:37Z). Monitor re-armed 05:4xZ.

## 2026-12-23T06:14Z: check
- Cloud: 16 cj-b1ct plain-run units, 0 failed; plain runs redone today: sympy 16, dask 13, all ok, no timeout; 65
  still to run. Load 24.7, MemAvailable 105 GiB, disk 165 GB free; rounds=[]. Smoke units (B1 datasette 0, 1, 2) still
  running (NameRTS start-up slow: three jobs share CPUs 28-31).
- PC: no B1c unit, no timing block, C: 13 GB free, b1c_pull 06:08Z: 14 files pulled and committed, unpushed 0.

## 2026-12-23T06:44Z: check
- Cloud: 16 cj-b1ct plain-run units, 0 failed; plain runs redone today: sympy 19, dask 16, all ok, no timeout; 59
  still to run. Load 28.1, MemAvailable 104 GiB, disk 165 GB free; rounds=[].
- Smoke (B1 datasette): NameRTS started in all three (rank 0 old code 06:20Z; ranks 1 and 2 together, new code with
  their own side trees, 06:42Z; init ~1,530 s each, three jobs on CPUs 28-31); EkstaP init running. Results to follow.
- PC: no B1c unit, no timing block, C: 13 GB free, b1c_pull 06:29Z: 5 files pulled and committed, unpushed 0.

## 2026-12-23T07:14Z: check
- Cloud: 16 cj-b1ct plain-run units, 0 failed; plain runs redone today: sympy 20, dask 22, all ok, no timeout; 52
  still to run. Load 25.9, MemAvailable 105 GiB, disk 166 GB free; rounds=[].
- Smoke (B1 datasette 0, 1, 2): NameRTS and EkstaP started in all three; now on the scenario runs. Two of this
  session's waiters on them timed out (my own timeout, not the units). The final NameRTS tables were sent again on
  request (NAMERTS_FINAL.md 9af8dcca, NAMERTS_ISOLATED_VS_ONEPROCESS.md 3a96ad92, NRISO_ROWCHECK.md 3ac61040; copies in
  a new folder Desktop\Research\namerts_final on the Windows side, reported to the user).
- PC: no B1c unit, no timing block, C: 13 GB free, b1c_pull 07:11Z: 6 files pulled and committed, unpushed 0.

## 2026-12-23T07:44Z: check
- Cloud: 16 cj-b1ct plain-run units, 0 failed; plain runs redone today: sympy 26, dask 27, all ok, no timeout; 41
  still to queue. Load 20.1, MemAvailable 104 GiB, disk 166 GB free; rounds=[].
- Smoke B1 datasette rank 0 (old code: later-round folder fix, alone): exit 0, NameRTS and EkstaP selections equal to
  the stored B1 row in S and F (NameRTS 33, EkstaP 2,844); results/b1c/smoke/ekstap-namerts-datasette-r0.json pulled
  and committed. Ranks 1 and 2 (side-tree fix, together) still running.
- PC: no B1c unit, no timing block, C: 13 GB free, b1c_pull 07:32Z: 8 files pulled and committed, unpushed 0.

## 2026-12-23T08:14Z: check
- Cloud: 16 cj-b1ct plain-run units, 0 failed; plain runs redone today: sympy 27, dask 30, all ok, no timeout; 37
  still to queue. Load 19.7, MemAvailable 108 GiB, disk 166 GB free; rounds=[].
- Smoke B1 datasette rank 1 (new code, run beside rank 2, own side trees smoke-...-r1-b1-nr-w0 / -b1-ek-w0): exit 0,
  NameRTS (1,636) and EkstaP (2,844) equal to the stored B1 row in S and F; pulled, sha256 equal, committed. Rank 2
  still running.
- PC: no B1c unit, no timing block, C: 13 GB free; 5 commits were unpushed at the check (push retried below).

## 2026-12-23T08:16Z: NameRTS/EkstaP smoke passed (later rounds still off until the dask/sympy compare)
- B1 datasette rank 2 (new code, beside rank 1): exit 0, NameRTS (1,785) and EkstaP (2,844) equal to the stored B1 row
  in S and F; pulled, sha256 equal, committed. With ranks 0 and 1 (committed earlier), the later-round folder fix and
  the side-tree fix are smoke-tested on B1 datasette: 3 of 3 equal, two of them run at the same time.
- The rounds file stays empty until dask's and sympy's plain runs are compared and listed (user, 23 Dec ~05:3xZ).

## 2026-12-23T08:44Z: check
- Cloud: 16 cj-b1ct plain-run units, 0 failed; plain runs redone today: sympy 32, dask 37 (69 of 110), all ok, no
  timeout; 25 still to queue. Load 21.6, MemAvailable 108 GiB, disk 166 GB free; rounds=[].
- PC: no B1c unit, no timing block, C: 13 GB free, b1c_pull 08:35Z: 12 files pulled and committed, unpushed 0.

## 2026-12-23T09:14Z: check
- Cloud: 16 cj-b1ct plain-run units, 0 failed; plain runs redone today: sympy 35, dask 42 (77 of 110), all ok, no
  timeout; 18 still to queue. Load 24.0, MemAvailable 110 GiB, disk 166 GB free; rounds=[].
- PC: no B1c unit, no timing block, C: 13 GB free, b1c_pull 08:56Z: 8 files pulled and committed, unpushed 0.

## 2026-12-23T09:44Z: check
- Cloud: 16 cj-b1ct plain-run units, 0 failed; plain runs redone today: sympy 40, dask 46 (86 of 110), all ok, no
  timeout; 8 still to queue. Load 27.7, MemAvailable 110 GiB, disk 166 GB free; rounds=[].
- PC: no B1c unit, no timing block, C: 13 GB free, b1c_pull 09:38Z: 7 files pulled and committed, unpushed 0.

## 2026-12-23T10:14Z: check
- Cloud: cj-b1ct plain-run units still running (dask r60-r94, sympy r42-...), 0 failed; plain runs redone today:
  sympy 42, dask 51 (93 of 110), all ok, no timeout; 2 still to queue. Load 19.1, MemAvailable 107 GiB, disk 166 GB
  free; rounds=[]. The monitor reports when no plain-run unit is left; the compare follows.
- PC: no B1c unit, no timing block, C: 13 GB free, b1c_pull 09:59Z: 9 files pulled and committed, unpushed 0.

## 2026-12-23T10:44Z: check
- Cloud: 10 cj-b1ct plain-run units left (dask r92, r94, r97; sympy r45-r55), 0 failed; plain runs redone today:
  sympy 46, dask 55 (101 of 110), all ok, no timeout; none left to queue. 10 of 16 places busy: no cleared work is
  queued (later rounds and pytest-impacted wait for the compare, user 23 Dec ~05:3xZ), so nothing started. Load 10.9,
  MemAvailable 112 GiB, disk 166 GB free; rounds=[].
- PC: no B1c unit, no timing block, C: 13 GB free, b1c_pull 10:41Z: 7 files pulled and committed, unpushed 0.

## 2026-12-23T11:09Z: user's four NameRTS items (23 Dec): findings so far
- Item 4: Desktop\Research\namerts_final removed (user's go); files are sent from the scratch folder from now on.
- Item 2: the PC's copies of the cloud NameRTS isolation files were from 21 Dec (results/cloud/nriso: 8 files older;
  results/cloud/jobs: 77 nriso/smk/b1ct records missing or older). NRISO_ROWCHECK, NAMERTS_ISOLATED_VS_ONEPROCESS and
  NAMERTS_FINAL sent this morning were made from those copies. All pulled (md5 equal to the cloud), committed, and the
  three reports regenerated (c183a747, 192001aa, 3eab8bab). With the current records none of the four named jobs is a
  success short of rows: B1 xarray c0 and c2 and B3 xarray c0 have every row (93/93 for B3); B1 dask c1's live record
  is a memguard stop (the "success" with 1 row was its 21 Dec record, now set aside on the cloud). So no record is
  relabelled. Only B1 dask c2 has error rows (4 of 12; they take the single-process entry). Figures: only B1 dask moves
  (7 pairs now isolated, 43 single-process); no complete-case or share figure changes.
- Item 2 (rerun): B3 xarray needs none (every counted case isolated). B1 xarray: 35 counted pairs have no isolated
  result (left out under the three-stop rule on 22 Dec); they are queued at lowest priority with the stop count
  starting now (being wired; not started).
- Item 3: namerts_paired.py (cae26215) -> NAMERTS_PAIRED.md (ec7bc84c). Stored figures equal PAPER_CHECKS item 4.
  Final: A1 B1 113/96 (17/0, p 1.5e-05; was 18/0, 7.6e-06); B1b 167 cases (was 143), 167/155 (12/0, p 0.00049); B3
  290/255 (52/17, p 2.9e-05). A2 share final: B1 p 3.2e-10, B1b p 1.6e-06, B3 p 1.1e-09. Run in both modes: B1 408
  (378 both selected, 109 differ by count, 1 with different misses; 30 only single-process), B1b 131 (107; 22; 0; 24
  only isolated), B3 173 (173; 35; 5; 0). B1b moves over 0.5 points (case set 143 -> 167): reported to the user.
- Item 1: held-out isolation being wired (namerts_isolation.py heldout mode, nriso_cloud.sh, nr_fill.py); not started.

## 2026-12-23T11:14Z: night-watch check
- Cloud: one cj unit active (b1ct-sympy-r55-plain-a1); dask's plain runs all done, sympy's last one running. No
  failed unit, no new memguard stop since 02:35Z. MemAvailable 122 GiB, disk 166 GB free, load 2. CPUs mostly idle:
  nothing cleared to start (later rounds wait for the plain runs, by the user's order; held-out NameRTS isolation and
  the B1 xarray rerun are still being wired and checked, not queued).
- PC: idle, hold kept; C: 13 GB free; b1c_pull at 11:02Z pulled and committed 2 files; unpushed 0. Monitor for the
  plain runs' end is armed. No timing block running.
- Integrity: no tool rows for dask or sympy yet (their check comes after the plain-run compare).

## 2026-12-23T11:21Z: held-out NameRTS isolation started; B1 xarray rerun queued (user, 23 Dec)
- Harness (each its own commit, deployed, md5 equal on both sides): namerts_isolation.py heldout mode 38f960d2,
  cloud/nriso_cloud.sh heldout case 3cd46c28, cloud/memguard.sh per-job stop count start ced5b8cf, cloud/nr_fill.py
  held-out jobs then B1 xarray rerun 6757f345, nriso_compare.py 188dad86, namerts_final.py 86daf8c4. Report scripts
  give the same output on current data (held-out note text only changes).
- Settings: NameRTS's isolation mode, pool 2 (its config has no held-out entry), otherwise as the stored held-out rows
  (b1-venv Python 3.12, nr-deps-3.12). Offline: boto3 NETNS, fsspec/packaging/s3transfer/urllib3 NETNS2, networkx
  online (its rows ran online). netns_probe.py passed (ok true) before boto3's chunks.
- memguard restarted with the new leftout (pid 2821007); nr_fill restarted in tmux nrfill: boto3 handed over 11:18:40Z,
  c0 and c1 running offline. Order: boto3, fsspec, networkx, packaging, s3transfer, urllib3, then B1 xarray rerun
  (stop count from its hand-over: ~/cloud-queue/stopcount.since/b1-xarray).
- Correction to the morning note: B1 xarray's rerun is 8 pairs (c1: 4, c3: 4), the pairs with no isolated record.
  The other 27 of the 35 single-process pairs ran in isolation and NameRTS gave no selection (pytest-xdist node down
  or signal 11, no memory kill); they are not rerun unless the user says so. c0/c2 are complete and skipped.

## 2026-12-23T11:44Z: plain runs done; dask/sympy compare; later rounds and pytest-impacted started; check
- dask and sympy plain runs all redone on the cloud (dask 58/58, sympy 52/52). b1c.py compare: no pair differs
  (breaking in S 15/15 for each); B1C_PREREG.md entry and PLAIN_REDO.md/plain_redo.json committed before any tool ran.
  Go files written 11:29Z (pairs.json sha256 equal on PC, cloud and pushed copy).
- Started together at 11:29Z: dask and sympy ValueRTS + testmon (8 runs per 12-CPU set A/B, one per physical core,
  as b1ct_sched's moved-project placement); rounds file "more", "nrek" for the ten finished projects;
  cloud/impacted_all.sh (IMPACTED_SWE=1: B1, held-out, B1b, B3; both configurations; 64 jobs, one at a time).
- pytest-impacted: imp_b1_dask_default failed in 15 s, "no settings for b1/dask": the cloud's settings.json was the
  22 Dec copy (3ed06e3b had not been deployed). Stopped at the job boundary (stop file, after datasette default),
  settings.json deployed (md5 equal), restarted 11:43:41Z; failed jobs run again (only exit-0 records are skipped).
  The datasette default job that ran on the old settings: its result is checked against the deployed settings before use.
- Held-out NameRTS isolation: boto3 c0/c1 running offline. fsspec c0/c1 and networkx c0 were stopped by memguard's
  B1C RULE for step-4 slots (MemAvailable 99-115 GiB, not memory stops, requeued; they wait for cores B1c leaves).
- Cloud: 18 cj units active, none failed; load ~525 on 32 CPUs (16 dask/sympy suites); MemAvailable 61 GiB; disk 162 GB.
- PC: idle, hold kept; C: 13 GB; b1c_pull 11:23Z pulled 8 files; unpushed pushed by this entry.

## 2026-12-23T11:45Z: correction to the entry above (pytest-impacted)
- imp_b1_datasette_default never started: it was waiting for an audit slot (loadguard hold, B1c has the cores) when
  the old impacted_all.sh was ended with its tmux session; no unit, log or record exists for it. One impacted_all.sh
  runs now (pid 3043492), its first job imp_b1_dask_default waiting for a slot with the deployed settings.

## 2026-12-23T11:55Z: user's four items on load and xarray (23 Dec ~11:45Z)
- Item 1: B1 xarray's 27 crashed pairs not rerun. All 54 of their isolated scenario runs ended "node down" or signal 11
  with no memory kill. namerts_final.py 234ba963 labels them "isolated run crashed (native crash in the test run)" and
  uses the single-process entries; NAMERTS_FINAL.md 99af1334 (also B1 dask: 3 pairs the same way; the "no isolated
  result" lines now count only pairs with no isolated record: B1 xarray 8, dask 40). The 8 stay queued last.
- Item 2: load source. ValueRTS's recording (dc_engine.forkrec) starts PROVISO_WORKERS processes; unset, pipeline.py
  takes os.cpu_count() - 1 = 31 (it ignores the run's 12-CPU set; B1's PC had 12 CPUs: 11). Each sympy run had 32
  forkrec processes, all runnable. A dask run: ~20 processes, ~370-580 threads, 13-20 runnable (dask's thread pools sized
  from the 12 CPUs it sees: 12-13 threads per spawned worker, 24-38 in the recording process). testmon: one pytest process.
- Changes (cloud/b1ct_sched.py 7e08ccf4, 9dc500d6; deployed, md5 equal): at most 4 dask/sympy runs per CPU set (8 in
  total); the other projects' runs off sets A and B while dask/sympy have work (their short runs on the 8 remaining
  logical CPUs, long runs wait); PROVISO_WORKERS=11 for every new run (B1's value). Stopped on the user's order at
  11:50:4xZ, marker ~/cloud-queue/stopped/KEY and load-cut-20261223.txt first: dask r2 r3 r6 r7, sympy r2 r3 r6 r7
  (requeued; no rows lost: tool rows are written at the end). Load 525 -> 145 at 11:55Z; the 4 sympy runs still in
  flight record with 31 workers until their recordings end; new runs record with 11.
- Scheduler bug found and fixed (9dc500d6): after a restart the attempt numbers start at 1, and keys used on 22 Dec
  with exit 0 were skipped by cjob.sh, so datasette rank 1 "more" faulted (no row). Keys with an exit-0 record are now
  skipped; the restart cleared the fault and the pair runs again.
- Item 3: B1C_PREREG.md 815d85e5 (dated note: harness condition, decided without any comparison looked at). Checker
  b1c_loadcheck.py being written; no dask/sympy tool row is used before it passes the check.
- Item 4: same checker, once over the ten finished projects; counts to the user, no rerun.

## 2026-12-23T12:05Z: design audit 9f-2 sent; worker-count verdict recorded
- 9f-2 (user's request): design_audit_9f2.py 39e33ce8 -> results/audit/DESIGN_AUDIT_9f2.md c3c247af (json 397ab49d),
  stored audit rows only, run on the idle PC at nice 19 (no cloud core used). B1: 243 function-body-only rows, v2.6.0
  selects more than testmon on 130. Row's cause: fixture/session 85, function vs line 13, whole file 1, other 21, empty
  extra set 10 (why testmon's stored share differs there is not established; listed apart). Sent from the scratch folder.
- User's decision on the ten projects' 31-worker recordings, recorded in B1C_PREREG.md 7f6c6270 before any check:
  (a) overload check on every step-4 row, (b) 4 pairs per project re-recorded with 11 workers and compared (map, S and
  F selection); verdict rules as the user fixed them. Runs after dask/sympy tool runs, before scoring.

## 2026-12-23T12:14Z: night-watch check
- Cloud: 16 cj units, none failed: dask 4 and sympy 4 ValueRTS + testmon (4 per set), datasette nrek 8 on the 8 CPUs
  off the sets. Load 19 (1/5/15 min 19 / 41 / 130), down from 525 after the cut. MemAvailable 95 GiB, disk 160 GB.
- datasette ranks 0 and 1 "more": both have good rows from 23 Dec 11:51-11:54Z (rank 1 under a fresh key after the
  key fix); the two FAULT lines in the log are from before it and no longer hold.
- Waiting, by the rules: pytest-impacted's first job (imp_b1_dask_default, deployed settings) waits in slot.sh for an
  audit slot (step 4 holds the cap of 16); held-out NameRTS chunks (boto3, fsspec, networkx) stopped by the B1C RULE
  (memory ample, not counted) and requeued. Both start on cores B1c leaves.
- PC: idle, hold kept; C: 13 GB; b1c_pull 12:05Z pulled 63 files and committed; unpushed 0. Monitor armed.
- Integrity: no dask/sympy tool row used; the overload checker is still being written.

## 2026-12-23T12:30Z: overload check written and run once on the ten finished projects (item 4): held for the user
- b1c_loadcheck.py 944143d1 (run on the cloud from that exact file, nice/ionice, outputs under /tmp then pulled,
  sha256 equal): results/b1c/loadcheck/ (REPORT10.md b723956d and per-project jsonl, one commit each).
- Item 4 count: pairs where a recording lost tests that pass in the plain run: 279 of 547 under the literal rule; 128
  when losses recurring in at least half of a project's pairs (harness, not load; the checker's split, not the user's)
  are left out. Almost all ValueRTS (267 flagged, 122 sporadic); testmon 99 flagged, 6 sporadic. By project
  (checked/flagged/sporadic): datasette 55/47/37, loguru 57/4/4, pvlib 55/0/0, pygments 57/57/0 (harness: testmon's
  testmon_ignore_noext and 3 example .py files never recorded), pylint 52/52/12, seaborn 51/0/0, sphinx 51/51/14,
  sqlalchemy 56/56/49 (10 pairs with whole files absent from the map; ranks 0-17 ran beside 90-131 jobs), sqlglot
  57/0/0, xarray 56/12/12. NameRTS and EkstaP cannot be checked (no per-test record); pytest-impacted runs no tests.
- Nothing rerun (user: "do not rerun until I answer"). The literal rule would flag nearly every dask/sympy pair on
  recurrent harness losses; which rule item 3 uses for dask/sympy goes to the user. dask/sympy: no row since 11:29Z yet.

## 2026-12-23T12:44Z: night-watch check; first dask cloud rows checked
- Cloud: 16 cj units, none failed: dask r2 r3 r6 r7 (restarted, 11 recorder workers), sympy 4, loguru nrek 8. Load
  32 (46 / 52 over 5 / 15 min). MemAvailable 107 GiB, disk 158 GB. pytest-impacted and held-out NameRTS still wait for
  slots (step 4 at its cap of 16).
- dask: 4 tool rows on the cloud (r0 r1 r4 r5, started 11:29-11:30Z, recorded with 31 workers, maps written
  11:56-11:57Z, i.e. during the overload). b1c_loadcheck: all 4 flagged on ValueRTS: 349 passing tests absent from
  the map in every one (the same count each: looks recurring, not load) and 1-2 failed in the recording; testmon none.
  Not rerun yet: which rule decides a flagged pair is with the user. sympy: no cloud row yet.
- PC: idle, hold kept; C: 13 GB; b1c_pull 12:26Z 39 files committed; unpushed 0. Monitor re-armed.

## 2026-12-23T12:56Z: user's answer on the dask flags; 349 diagnosis started
- dask r0 r1 r4 r5: rule as written. Their artefacts (b1 and b1c folders, ~176 MB each) copied first to
  proviso-work/v2/kept/dask-31w-20261223 on the cloud (a rerun wipes the pair's folder). Rows kept and superseded
  12:54:20Z in results/b1c/dask/tools_superseded.jsonl, reason "recorded with 31 workers under overload"; the scheduler
  reruns them for both tools with 11 workers (next unused keys).
- b1c_loadcheck.py 54c02b1e: the report now also gives, per tool and kind, "recurring, same set in every row" with its
  count and what lies outside it; flags unchanged, nothing hidden. On the 4 superseded rows: ValueRTS absent: the same
  349 tests in all 4, none outside; ValueRTS failed: 1 test common to all 4, r0 one more.
- 349 diagnosis (a-e) started, read only; no dask row is final until the user answers. Each new dask/sympy cloud row
  is checked as it lands (watcher /tmp/lcwatch.sh on the cloud, read only, nice 19).

## 2026-12-23T13:03Z: dask 349 diagnosis done (results/b1c/loadcheck/dask349/DASK349.md 2d85c618): to the user
- 349 = 276 + 73, the same ids in all four 31-worker rows. 276: one flaky-marked test_groupby function, missing in
  every map on both machines at both worker counts (recorder + pytest-rerunfailures, from code; no experiment).
  73: all of dask/dataframe/io/tests/test_io.py, missing only at 31 workers (its recorder child wrote no part; cause
  not logged). Unmapped tests are always run by ValueRTS (impact.py:2211) and added by the harness: cost, never a miss.
  The p2p-shuffle recording failures at 31 workers pass at 11. No rule made; user decides.

## 2026-12-23T13:14Z: night-watch check
- Cloud: 17 cj units, none failed: dask r2 r3 r6 r7 (11 workers, still in testmon), sympy 4, pvlib nrek 8, held-out
  NameRTS boto3 1. Load 20 (24 over 15 min). MemAvailable 86 GiB, disk 150 GB.
- pytest-impacted: imp_b1_dask_default finished 13:10:15Z, exit 0 (peak 9.9 GiB); datasette default running next.
- Held-out NameRTS: packaging started 12:56Z; chunks keep being stopped by the B1C RULE for step-4 slots (MemAvailable
  83-88 GiB: not memory stops, not counted) and requeued; done pairs are skipped on each restart.
- dask/sympy rows: no new cloud row since the 4 superseded ones; the row watcher is running (/tmp/lcwatch.sh).
- PC: idle, hold kept; C: 13 GB; b1c_pull 13:09Z 110 files committed; unpushed 0. Monitors armed.

## 2026-12-23T13:21Z: dask 11-worker rows r2 r3 r6 r7 checked
- All four flagged under the rule as written: ValueRTS absent 276 in each (the flaky-marked test_groupby set, missing
  on every machine and worker count; DASK349.md), test_io.py present; r6 also 1 recording failure
  (test_order.py::test_string_ordering_dependents, passes in the PC map of the same pair). testmon: nothing lost.
- Not rerun and not final: under the rule as written every dask row flags on the 276, so a rerun cannot clear it;
  held for the user's answer on the 349 diagnosis.

## 2026-12-23T13:44Z: night-watch check
- Cloud: 16 cj units, none failed: dask r0 r1 r4 r5 rerunning (a3, 11 workers), sympy 4 (11 workers), pygments
  "more" 8. Load 68 (55 / 46 over 5 / 15 min): a little over the user's ~64 aim, from 8 recordings with 11 workers
  each at once; watched. MemAvailable 108 GiB, disk 148 GB.
- Rows checked as they land: dask r2 r3 r6 r7 (11 workers; 276 kind A each, r6 one kind-C failure: superseded, its
  artefacts kept in proviso-work/v2/kept/dask-r6-kindC-20261223, rerun once queued); sympy r0 r1 r4 r5 (31 workers):
  clean, nothing lost for either tool; no recurring set in sympy so far.
- pytest-impacted: datasette default exit 0 at 13:24Z; loguru default running. Held-out NameRTS chunks still stopped
  by the B1C RULE for slots (memory 85-97 GiB free; not counted) and requeued.
- PC: idle, hold kept; C: 13 GB; b1c_pull 13:30Z 57 files committed; unpushed 0. Fault and row monitors re-armed.

## 2026-12-23T14:00Z: user's kinds rule set up (A disclosed; B and C flag, rerun once at 11 workers)
- B1C_PREREG.md f8282fdaf: kinds A/B/C, dask's 276 kind A ("no record: flaky-marked test, always run by the tool"),
  ranks 2 3 7 final once written, rank 6 rerun once (superseded 13:2xZ, artefacts kept), ranks 0 1 4 5 rerunning
  (a3, 11 workers); load rule. My reading, stated there: the "rerun once, keep the rerun row if it recurs" rule for
  rank 6 applies to both B and C.
- b1c_loadcheck.py 44bfc7684: kinds per tool and row; A = no record here and none on the PC's first 3 B1 pairs
  (kind-A references results/b1c/loadcheck/kindA_ref/*.json 4b0647e26: dask VR 302 (the 276 + 26 skipped in the
  body), pygments VR 3 / TM 33, pylint VR 30, sqlalchemy VR 22, others 0); literal reasons kept beside.
- Load rule: cloud/loadwatch.sh 80da187ce (tmux loadwatch) writes 3 to ~/cloud-queue/b1c.moved_max after 15 minutes
  above 80; b1ct_sched.py 65bd5f425 reads it (restarted 13:59Z, adopted 16 runs).
- Kinds check running on the cloud (tmux lc3, read only, nice 19): dask and sympy since 11:29Z, then the ten
  projects' step-4 rows. B/C pairs to be superseded and rerun at 11 workers when it ends; per-row kind-A notes then.

## 2026-12-23T14:15Z: kinds check on the ten projects done; 145 pairs rerun, 77 held for the user
- Check (cloud, read only, 14:00-14:09Z; outputs results/b1c/loadcheck/kinds-20261223/). Flagged pairs (B or C),
  with the pairs per kind:
  datasette 47/55 (VR B 26, VR C 27, TM C 36); loguru 4/57 (VR C 2, TM C 2); pylint 52/52 (VR C 52); sphinx 51/51
  (VR C 51, TM C 4); sqlalchemy 56/56 (VR B 56, VR C 56); xarray 12/56 (VR C 12); pvlib, pygments, seaborn, sqlglot 0.
  Kind A disclosed: pygments 57 (VR + TM), pylint 52, sqlalchemy 56; dask r2 r3 r7 (276 each); sympy none.
- Found: pylint's 4 and sphinx's 1 VR kind-C tests fail in every cloud row AND in all 3 PC B1 maps (11 workers):
  failures recurring everywhere, which the user's kinds do not cover (A is for no record). 77 pairs flagged by such
  tests only (pylint 40, sphinx 37): HELD, not superseded, question to the user. The other 145 flagged pairs
  (datasette 47, loguru 4, pylint 12, sphinx 14, sqlalchemy 56, xarray 12) superseded and rerun once with 11 workers
  for all tools per the user's rule (no ask).
- Before the reruns overwrite them, the 40 declared comparison pairs' 31-worker artefacts (map, testmon DB,
  selections, outcomes) were kept in proviso-work/v2/kept/cmp40-31w-20261223 (4.7 GB). Disk 140 GB.
- Per-row kind-A notes: results/b1c/PROJECT/tools_notes.jsonl (dask: "no record: flaky-marked test, always run by the
  tool", n 276); regenerated as new rows are checked.

## 2026-12-23T14:16Z: dask 11-worker reruns of ranks 0 1 4 5 checked
- r0 r4 r5: kind A only (276): final. r1: kind A 276 + kind C 1 (dask/tests/test_order.py::test_string_ordering_dependents,
  the same test as rank 6's kind C; it passes on the PC's map). r1 has had its one rerun (31 -> 11 workers, for kind B):
  kept with the kind-C failure recorded, not rerun again (rule in B1C_PREREG.md f8282fdaf). Told the user.
- Load 84 (1 min) after the 145 reruns started; loadwatch counts from now (limit 80 for 15 min -> 6 recordings).

## 2026-12-23T14:17Z: night-watch check
- Cloud: 15 cj units, none failed: dask r6 (its one rerun) r8 r9, sympy 4, datasette reruns 5, pylint r40, sphinx r1
  (11 workers), pygments nrek 1. 219 step-4 pairs queued (dask/sympy remaining + the 145 kind B/C reruns).
  Load 89 (1 min; 56 / 44 over 5 / 15 min) since the reruns began ~14:15Z; loadwatch counts 15 minutes above 80
  before setting 6 recordings. MemAvailable 102 GiB, disk 141 GB.
- pytest-impacted: loguru default running. Held-out NameRTS waits for slots (no memory stops).
- Held for the user: 77 pylint/sphinx pairs (kind C failing also on the PC B1 maps).
- PC: idle, hold kept; C: 13 GB; b1c_pull 14:12Z 37 files committed. Monitors armed (fault, row watcher).

## 2026-12-23T14:44Z: night-watch check
- Cloud: 14 cj units, none failed: dask r6 r8 r9, sympy 4, datasette 4, pylint 1, sphinx 2 (reruns, 11 workers).
  184 step-4 pairs queued. Load 46 (15 min 47): under the 80 limit, loadwatch never reached 15 minutes above.
  MemAvailable 94 GiB, disk 141 GB.
- Kind B/C reruns landing (datasette 39 of 55 rows written so far); each will be checked with the kinds rule when its
  project's reruns finish (rerun once; B/C again -> kept with it recorded).
- pytest-impacted: loguru default still running. Held-out NameRTS waits for slots.
- Held for the user: 77 pylint/sphinx pairs.
- PC: idle, hold kept; C: 13 GB; b1c_pull 14:33Z 41 files committed; unpushed 0. Monitors armed.

## 2026-12-23T14:51Z: dask rank 6 rerun checked
- r6 (one rerun, 11 workers, start 14:11:25Z): kind A 276 only, no B or C: final. The earlier kind-C failure
  (test_order.py::test_string_ordering_dependents) did not recur. dask final so far: r0 r2 r3 r4 r5 r6 r7; r1 kept
  with 1 kind C recorded.

## 2026-12-23T14:58Z: user's answer on the 77 held pairs; recurring-everywhere test; reruns held; flag table sent
- 77 pylint/sphinx pairs: not rerun (kind A for failures, "recurring everywhere"). B1C_PREREG.md 50048192c: dated
  rule (a flag that recurs on all 3 PC B1 maps does not flag) and the test list per project.
- New ten-project reruns held from 14:52Z (cloud/b1ct_sched.py 3e92a22b5 + ~/cloud-queue/b1ct.rerun_hold.json, all
  145 pairs listed; in flight then: datasette 1, pylint 1, sphinx 3, loguru 1 finish). dask, sympy, later rounds and
  pytest-impacted continue.
- Recurring-everywhere test applied to every flagged test: the 145 flagged pairs are unchanged (each has at least one
  non-recurring test). Rerun so far / running / held: datasette 42/1/4, loguru 2/0/2, pylint 4/1/7, sphinx 5/3/6,
  sqlalchemy 0/0/56, xarray 0/0/12. Table results/b1c/loadcheck/kinds-20261223/FLAG_TABLE.md 85d133a55, sent.
- b1c_loadcheck.py f9aa2b9d8 (A_fail; A = no record on all 3 PC maps whatever the PC plain outcome) broke ref mode
  (NameError), fixed 4d9c95307; references rebuilt (with the PC's failure sets) and deployed. The finished reruns
  are not yet checked.

## 2026-12-23T15:07Z: per-tool reruns; reruns checked; scheduler outage 14:52-15:04Z
- B1C_PREREG.md 2601741d1: a flagged pair is rerun only for its flagged tool; a clean tool row stands
  (results/b1c/PROJECT/tools_pertool.jsonl per pair, also for the pairs already rerun with both tools).
- OUTAGE: b1ct_sched.py 3e92a22b5 (held()) crashed at its first loop at 14:52Z (UnboundLocalError: main()'s local
  'held' shadowed the function). No B1c run was started 14:52-15:04Z; runs in flight were unaffected (systemd
  units). Fixed 0e6e4e108 (rerun_held), restarted 15:04:48Z; per-tool scheduler decfbac02. Lesson: restart check
  must look at the tmux pane, not only the log.
- Reruns checked (11 workers, kinds with the PC test; /tmp/b1c_lc4 on the cloud): datasette 43 pairs: ValueRTS
  cleared 11/33, remains 22 (test_serve_localhost_http no record 6 of 21; test_sql_time_limit, homepage_sort,
  startup_hook C); testmon cleared 16/34, remains 18 (test_homepage_sort_by_relationships fails again in 18);
  loguru 2: cleared; pylint 5: ValueRTS remains 5 (unittest_imports test_wildcard_import_init/_non_init fail again;
  they pass on the PC maps); sphinx 8: cleared (VR 6, TM 2); xarray: none rerun yet.
- datasette testmon test_homepage_sort_by_relationships: fails in testmon's recording on 4 of the PC's 52 stored
  DBs too (48 ok): not cloud-only. Failure message not kept (testmon DB has only a failed flag; output not stored).
- Started per flagged tool (11 workers): datasette 4 (53 55 testmon; 64 66 VR only), loguru 2, pylint 7 (VR),
  sphinx 6, xarray 12 (VR); sqlalchemy trial r31 (77 tests with no record) and r3 (2302), VR only: queued; as a long
  run it starts only when no dask/sympy run is active (scheduler rule of 23 Dec ~11:50Z).
- PC: user's go for the ablation (proviso-v2.6.2) and the order-in-file replay on all four benchmarks, stored
  recordings only, lowest priority, pausing for timing blocks, C: above 12 GB: started by a helper (background).

## 2026-12-23T15:08Z: dask r8 r9 checked
- r8: kind A only: final. r9 (first run, 11 workers): ValueRTS kind C 1, dask/tests/test_order.py::
  test_string_ordering_dependents (also r1, and r6's first run; not failing on all 3 PC B1 maps). Per the per-tool
  rule: r9's ValueRTS entries superseded, testmon's stand; ValueRTS-only rerun queued (pertool); artefacts kept in
  proviso-work/v2/kept/dask-r9-kindC-20261223.

## 2026-12-23T15:17Z: user's decisions of ~15:10Z (tiers, sqlalchemy trial, pylint, datasette) carried out
- B1C_PREREG.md 40d59ebd2: tiers 1-4 and the hard stop; the sqlalchemy trial override; datasette
  test_homepage_sort_by_relationships declared flaky = kind A (both tools).
- sqlalchemy trial (cloud/sqltrial.sh abce87285, pause fix 89723813f; tmux sqltrial; log ~/cloud-logs/sqltrial.log):
  rank 31 started 15:15:21Z (load 26.26 50.67 45.45), ValueRTS only, 11 workers, CPUs 30,31 reserved
  (~/cloud-queue/b1ct.reserved_cpus; b1ct_sched.py 152d76355 keeps every run off them; tested on the cloud first).
  Tier 3 off (rounds "more" only), cap 16 -> 15, tier 4 launchers + pytest-impacted frozen in scope
  sqltrial-pause.scope (46 processes; the script's first freeze failed on an exited pid and was redone by hand at
  ~15:20Z: until then tier 4 launchers and pytest-impacted were not paused). Rank 3 next; all restored at the end.
- datasette: no more reruns beyond ranks 53 55 64 66; ranks 11 31 35 (clean tool flagged in its rerun): pertool lines
  keep the clean tool's original entry (checked). b1c_loadcheck.py e7d32269c: A_declared for the flaky test (tested on
  rank 31: no flag).
- pylint: no more reruns for the wildcard-import flag; the two tests are being run alone on the cloud (plain and under
  the recorder) for the failure message (helper, /tmp copy, CPUs 20-29).
- Tier 3 NameRTS projection per project and the inclusion rule: being worked out (read only).
- Rule saved: a cloud harness change is tested on one pair / by loading it before it reaches the scheduler.

## 2026-12-23T15:25Z: check
- Scheduler: b1ct_sched.py a38b63839 (a queued long run no longer keeps set B empty; with xarray reruns queued dask/sympy
  had set A only: 6 runs, 105 queued). Tested on the cloud first (moved_room import test), restarted 15:19Z, alive, no Traceback.
- Trial pause, two faults, both fixed: (1) the first freeze failed on an exited pid (redone 15:16Z); (2) the freeze also caught
  frozen slot.sh waiters holding /tmp/cloudslot.lock, so no job could start 15:16-15:22Z. Thawed 15:22:36Z; job wrappers moved
  to sqltrial-keep.scope (unfrozen), only the launcher loops frozen (16 processes) 15:23:30Z. Held-out waiters stay blocked by
  disk.hold (prio), so tier 4 starts nothing. 14 units ran at 15:23Z.
- Trial rank 31: exit 0, 15:15:23-15:23:38Z, peak 6.9 GiB, load at end 21.37 23.25 33.47. Checker 359c84a00 now checks
  ValueRTS-only rows (tools_on []), which it skipped before (tested on rank 31). Rank 31 kinds: B 12 (was 77), C 23 (was 32),
  A_fail 8, A 22; GreenletImportTests 0 (was 3). The 12 B and 19 of 23 C are the same tests as the 31-worker row. Losses
  remain: no conclusion (user's rule). Rank 3 started 15:23:38Z.
- pylint: the two wildcard-import tests fail whenever tests/checkers/unittest_imports.py runs in a process that has not imported
  tests/test_regr.py (which inserts tests/regrtest_data into sys.path), at pylint commits before upstream c0fe1c5cf; extra
  "import-error" for 'empty'. Cloud B1c: 11 pre-fix maps both False, 40 post-fix maps both True; PC B1 maps all post-fix.
- Tier 3 projection: the declared rule admits all 12 projects (multiples 0.07-1.02 at step 3; measured B1c 0.39-0.93).
- PC: ablation/order-in-file runner (05aa5c076 etc.) waits for C: >= 12.5 GiB (12.39 GiB). C: 13 GB df. Monitors running.

## 2026-12-23T15:46Z: check; sqlalchemy trial done; per-tool reruns checked
- sqlalchemy trial rank 3: 15:23:48-15:36:19Z, exit 0, peak 7.1 GiB; load at start 21.37 23.25 33.47, at end 71.10 73.52 57.96
  (tiers 3-4 and pytest-impacted resumed at 15:36:19Z, cap 16, rounds more nrek). Kinds against the 31-worker row: B 2302 -> 12,
  C 36 -> 21 (17 the same), GreenletImportTests 3 -> 0, A 22 = 22, A_fail 14 (none before). The 12 B are the same 12 tests as
  rank 31's trial (sqlite AttachedDBTest x8, engine test_execute x4); 16 of the 21 C are shared with rank 31. Losses remain on
  both pairs: no conclusion (user's rule). Repeat of rank 31 when dask and sympy have no run active: cloud/sqlrepeat.sh
  53b1771df, tmux sqlrepeat (waiting). sqltrial.sh b1d826ef6 leaves job wrappers out of the pause (tested: 16 processes, no
  wrapper or lock holder).
- Per-tool reruns since 15:04Z (checker 359c84a00): loguru 39, 42 clean; sphinx 32, 35, 40, 46, 49 clean, 47 VR kind C
  (3 intersphinx load_mappings_cache tests) kept with the flag; pylint 45-50, 52 VR kind C the two wildcard-import tests
  (cause established: pre-c0fe1c5cf commits), kept with the flag; datasette 53, 55 testmon clean; datasette 64, 66 VR still
  kind B (test_serve_unix_domain_socket no record), 64 also C test_sql_time_limit: kept with the flag, no further datasette reruns.
  xarray 12 not run yet (long; waits for its place).
- dask r9 VR-only rerun: kind A only (276): final.
- Load 85.45 at 15:30Z (loadwatch above-limit run 2, 66 now): under the 15-minute rule. 16 B1c CPUs, 0 pairs waiting.
- Scheduler alive, no Traceback; no failed cj unit; 105 GiB available, 140 GB disk free. PC: C: 13 GB, pulls pushed, monitors re-armed.

## 2026-12-23T16:20Z: check; tier rule enforced for pytest-impacted
- Found: imp_b1_sphinx_default (tier 2) waited in slot.sh from 15:22Z (frozen until 15:36Z, then ~40 min) while tier-3
  NameRTS/EkstaP runs (pygments nrek) took every place: against the tier rule. b1ct_sched.py 0f0c4f7a8: while a
  pytest-impacted job waits, no nrek run starts and its place is left free. Tested on the cloud first (imp_waiting() = 1),
  restarted ~16:15Z, alive, no Traceback; cj-imp_b1_sphinx_default running by 16:19Z, no nrek queued.
- dask r10, r11: kind A only (276): final. sqlalchemy repeat waits (tmux sqlrepeat).
- Cloud: no failed cj unit (sqlglot exit-1 lines are old); load 19-22 (44.95 at 16:00Z, no above-limit run); 100 GiB
  available, 138 GB free. Tier 4 held-out NameRTS starts nothing (disk.hold by prio): idle cores only, as ruled.
- PC: C: 13 GB; v262jobs waits for C: > 12.5 GiB (12.38); pulls pushed; monitors re-armed.

## 2026-12-23T16:36Z: dask r13 kind C; sqlalchemy trial pairs held
- dask r13 (start 15:43:06Z, 11 workers): ValueRTS kind C, one test, dask/tests/test_order.py::test_string_ordering_dependents
  (the same test as rank 9; not in the PC maps' failure list, so not "recurring everywhere"). Per-tool rule: ValueRTS entry
  superseded (tools_superseded.jsonl + tools_pertool.jsonl, testmon stands), ValueRTS-only rerun queued (b1ct.pertool.json
  dask 13 ""), once; if it fails again the rerun row is kept with the failure recorded. Artefacts kept in
  proviso-work/v2/kept/dask-r13-kindC-20261223 (map, selections, testmon DB).
- sqlalchemy 3 and 31 added to b1ct.rerun_hold.json: the scheduler reruns neither (they were still in pertool from the trial
  set-up); the one repeat runs through cloud/sqlrepeat.sh.
- pytest-impacted moving again: imp_b1_sphinx_default done, imp_b1_sqlalchemy_default started 16:27:25Z.

## 2026-12-23T16:44Z: check
- Cloud: 14 b1ct units (dask 4 incl. the r13 ValueRTS-only rerun, sympy 4, sqlglot more 5, pylint more 1); no nrek run while
  imp_b1_sqlalchemy_default waits (tier rule holds). That job waits since 16:27Z on slot.sh's load gate (tasks ready + fresh
  CPUs + 1 <= 16), not on a place: same tier as the "more" runs; starts when the ready count dips (sphinx did). Not changed.
- dask r14, r15: kind A only (276): final. No failed cj unit; load 47 (28 at 16:30Z, no above-limit run); 98 GiB available,
  136 GB free. Scheduler alive, no Traceback.
- PC: C: 13 GB; v262jobs waits (C: 12.38 GiB, its own 12.5 GiB gate); pulls pushed; monitors re-armed.

## 2026-12-23T17:14Z: dask r17 kind C (same test, third time)
- dask r17 (start 16:31:55Z, 11 workers): ValueRTS kind C, dask/tests/test_order.py::test_string_ordering_dependents, the
  same single test as ranks 9 and 13 (both reruns clean). ValueRTS entry superseded (testmon stands), ValueRTS-only rerun
  queued once; artefacts in proviso-work/v2/kept/dask-r17-kindC-20261224. 3 of 17 dask pairs at 11 workers so far: sporadic
  (not in the PC maps' failure list), reruns clean; reported to the user.
- dask r13 ValueRTS-only rerun (16:40:38Z): kind A only: final. dask r16: kind A only: final.

## 2026-12-23T17:14Z: check
- C: 12,587 MiB free (12.29 GiB; 12,687 MiB at ~15:30Z): the WSL disk grows ~50 MiB/h with the pulls. At this rate it
  reaches 12 GiB (12,288 MiB) in ~6 h. No compaction (user rule); nothing on Windows changed; told the user.
- Cloud: 13 b1ct units (dask 3, sympy 5, sphinx more 4, pylint more 1), 15 CPUs, 0 waiting, 88 queued. dask 18 of 58 done
  (r17 ValueRTS-only rerun queued). No failed cj unit; load 27 (25 at 17:00Z); 93 GiB available, 133 GB free.
- imp_b1_sqlalchemy_default still waits (since 16:27Z): slot.sh's ready-task gate (load + fresh + 1 <= 16) with dask/sympy
  at 11 workers; the "more" runs (same tier) start in the same gaps. No nrek run starts while it waits. Watching.
- sqlalchemy repeat waits (dask/sympy active). PC: v262jobs waits (its 12.5 GiB gate); pulls pushed; monitors running.

## 2026-12-23T17:44Z: check
- C: 12,524 MiB free (12.23 GiB; 12,587 MiB at 17:14Z): ~240 MiB above 12 GiB, ~5 h at this rate. Asked the user (free
  space on Windows, or pause the pulls at 12 GB); no answer yet. Nothing changed on Windows.
- Cloud: imp_b1_sqlalchemy_default started (waited 16:27Z-~17:3xZ). 16 b1ct units (dask 3, sympy 5, seaborn nrek 7, pylint
  nrek 1), 3 held-out NameRTS chunks (fsspec c2, networkx c0, c1) on the logical CPUs B1c leaves; memguard stops and
  requeues one whenever a B1c run waits (16:37, 17:23, 17:33Z), loadguard holds new ones while an audit job waits. Load 75
  (69.6 at 17:30Z, no above-limit run); 82 GiB available, 131 GB free; no failed unit; scheduler alive.
- dask 20 of 58, sympy 11 of 52. dask r17 ValueRTS-only rerun clean (all three test_string_ordering_dependents reruns clean);
  dask r18, r19 and sympy r9, r10, r11 clean: final.
- PC: v262jobs waits (its 12.5 GiB gate); pulls pushed; monitors running.

## 2026-12-23T18:03Z: C: disk (user's decisions ~17:50Z)
- 1. User will run "powercfg /h off" on Windows; C: free is reported at the next check after it rises.
- 2. The pulls were NOT rows-only: lanes/b1c_pull.sh also rsynced every cloud project's run outputs (maps, testmon DBs,
  selections) to proviso-work/v2/PROJECT/b1c and dask/sympy b1c-cloud each round (~1.8 GB). Changed (82d2ea4e8): only
  rows and reports (jsonl/json/md) come over; run outputs stay on the cloud. Loop restarted 17:54Z (tmux b1cpull), first
  round 13 files, fine. cloud_pull.sh (trace rows and job records only) unchanged.
- 3. Pull line: b1c_pull.sh skips a round under 8 GiB free on C: (CMIN_MIB 8192, logs PAUSE). v262jobs keeps 12.5 GiB.
- 4. Cause (read only): ext4.vhdx 334.18 GiB (358,822,707,200 bytes) at 17:56Z; 319.9 GiB after the 20 Dec compaction
  (night-watch reading, 21 Dec) = +14.3 GiB. Files written inside WSL since 20 Dec 17:00Z: 14.3 GiB, largest:
  proviso-work/v2/dask 2.39 GiB, proviso-work/v2/sympy 2.28 GiB, proviso-work/v2/warm_base 1.51 GiB (rec), /var/log/journal
  0.78 GiB, proviso-work/v2/sqlalchemy 0.66 GiB. ext4 holds 294.7 GiB of files now; ~39 GiB inside the file is free.
- 5. Deleted inside WSL (no result files): /tmp/pytest-of-thnam (1.2 GB), four old /tmp/tmp*/reference temp dirs (21-22
  Dec, not open, 1.15 GB), proviso-work/v2/dask/trees and sympy/trees (temporary trees, none open, 3.9 GB), ~/.cache/uv
  (0.2 GB); copies of cloud run outputs whose sha256 equals the cloud's original (7,750 files, ~0.6 GB; list in
  ~/proviso-logs/deleted_copies_20261223.txt); copies that differ from the cloud's (older versions) kept. ~6.9 GB freed
  inside WSL: reused by later writes, so C: does not rise until the virtual disk would have grown by that much.
  Kept: ~/.cache/huggingface (0.5 GB, could not be downloaded again if blocked), warm_base/rec, journal (needs root).

## 2026-12-23T18:14Z: check
- sqlalchemy (user ~18:05Z): repeat cancelled 18:06:05Z; B1C_PREREG.md 6514215a5 (amendment, B-fixed); checker 4853b3542
  (B-fixed, tested on ranks 3 and 31: B 0, B_fixed 12, C 23/21). The 54-pair ValueRTS rerun is HELD by the user until
  step 4 (the 12 tests alone, plain and under the recorder at 1 and 11 workers) reports; helper running; step 5 (kind C
  against the PC's B1 maps) with it.
- Cloud: 16 b1ct units (dask 3, sympy 5, seaborn nrek 7, pylint nrek 1), imp_b1_sqlalchemy_default running, 3 held-out
  NameRTS chunks. No failed unit; load 43 (46.9 at 18:00Z); 57 GiB available (pytest-impacted sqlalchemy and NameRTS boto3
  are large), 129 GB free; scheduler alive. dask 21 of 58, sympy 12 of 52; dask r20 clean: final.
- PC: C: 12,533 MiB (12.24 GiB), level since the cleanup and the rows-only pulls; pulls pushed; monitors running.

## 2026-12-23T18:26Z: sqlalchemy step 4 result: the 12 are recorded when run alone -> step 2 NOT started (user's condition)
- The 12 alone (fresh clone at rank 31's parent, harness env, CPUs 20-27): plain 12/12 passed; recorder 1 worker: 12/12
  entries ok=True; recorder 11 workers (the two files): 12/12 entries, 10 ok=True, AttachedDBTest test_crud and
  test_no_tables ok=False. In the trial map the 12 are {"always": true, "ok": false, "unrecorded": true} (setup failed).
- Cause (established by reproduction): provision.py attaches "pysqlite_test_schema.db" relative to the cwd (the tree)
  with no per-process name and removes it on engine dispose; the recorder runs one pytest per test file in parallel with
  cwd = tree, so concurrent files share and delete it: "sqlite3.OperationalError: attempt to write a readonly database".
  One process passes. Not established: the setup-error text inside the full trial recording; why the PC's maps record them.
- Step 5: the 28 kind-C tests of the two trial pairs (16 shared) fail in some of the PC's 52 B1 maps (shared 16: 6-43 of 52),
  none in all 52; 2 never fail there (TableDDLTest drop_table_if_exists, _via_drop; unrecorded in 10). All use test_schema.
- Held for the user: step 2 (the 54-pair ValueRTS rerun) not started.

## 2026-12-23T18:33Z: sqlalchemy decided (user ~18:50Z): rerun started; attached-schema rule
- B1C_PREREG.md b0a1450d4: rerun goes ahead; "B-fixed" replaced by the attached-schema collision rule (tests using the
  attached SQLite schema, defined from the source; not flagged, not rerun; count per pair recorded); idea recorded only:
  one working directory per recording process (no src change).
- cloud/sqlrerun.sh 2dd7bcebe, tmux sqlrerun: 54 pairs, ValueRTS only, 11 workers, CPUs 30,31 (reserved), one at a time,
  cap 16 -> 15 while it runs (tier 1 place), nothing paused; all 56 sqlalchemy ranks in b1ct.rerun_hold.json, none in
  pertool (the scheduler never launches sqlalchemy). Bookkeeping already in place: 56 tools_pertool lines (ValueRTS
  superseded, testmon standing; testmon passed the check on all 56). Rank 0 waited ~2 min for slot.sh's load gate
  (memguard stopped and requeued 4 held-out NameRTS chunks meanwhile: tier 4 first), running from ~18:32Z (load at start
  32.52 40.83 47.72). Log ~/cloud-logs/sqlrerun.log (START/END with load).
- Helpers (read only, PC): the attached-schema test list from the source (script + list to be committed); the selection
  source answer for "setup failed" and "failed in call" entries with counts over B1/B1b/B3 maps and the 27 incomplete
  cases; per-project no-usable-record counts and their share of ValueRTS's test time on B1. Paper checks (24 Dec) running.

## 2026-12-23T18:44Z: cloud priorities fixed (user ~18:40Z) carried out
- B1C_PREREG.md 0a06cc888 (tier 1 a-d order, tier 2 three at a time, load band 28-34, scoring point, hard stop).
- NameRTS projection and decision sent to the user (tier3_projection.md: all 12 admitted under the declared rule).
- Tier 1 c) xarray: cloud/vrlane.sh 7ddbec40a, two lanes (tmux vrlane-xA CPU 28: ranks 4 13 32 36 42 48; vrlane-xB CPU 29:
  10 30 35 41 47 66), ValueRTS only, 11 workers, B1C_CPU pinned as xarray's own runs; each waits for tier-3 runs already on
  its CPU to end (nothing killed). b1ct_sched.py 9dd51db6e: lane files b1ct.reserved_cpus.LANE reserved, one cap place
  each (tested on the cloud; restarted 18:39:51Z, alive, no Traceback). xarray ranks held from the scheduler.
- Tier 2: impacted_all.sh 73f86301b: claiming copies (dry-tested); w1, w2 started 18:41:56Z (xarray, boto3), w3 starts when
  the old loop ends after imp_b1_sympy_default (stop file).
- Load band: cloud/fillband.sh 32595903d (tmux fillband; dry-tested): above 40 for 5 min stops tier 4 (requeue) then holds
  tier 3; under 28 for 3 min with no tier-1 waiter allows them again. slot.sh 7da5da757: fill.hold4 holds tier-4 starts.
  The 80-load rule (6 dask/sympy recordings) stays as the last resort.
- Tier 1 d) the 40-pair comparison (cmp40.json, kept 31-worker artefacts): runner not written yet; it starts when dask's
  queue empties (~9 h); sqlalchemy ranks 0, 1, 12, 20 get 11-worker recordings from the rerun anyway.
- Open: the 8 leftover xarray isolation pairs (old tier 4) are not in the new tier list; nr_fill keeps them lowest.

## 2026-12-23T18:48Z: check
- Cloud: 12 B1c units + 1 pytest-impacted, no failure. dask 3, sympy 5 (8 at once), sqlalchemy rerun r0 done (exit 0,
  18:44Z), r1 running; xarray lanes r4 (CPU 28) and r10 (CPU 29) running from 18:44:53Z. Load 23-27 at 18:45Z, 46.8 at
  18:47Z (a dask pair starting); fillband alive (log written only on action or at :00/:30). Memory 91 GiB available,
  disk 129 GiB free. memguard stopped and requeued 3 tier-4 chunks (B1c candidates waiting): tier rule.
- Tier 3 runs off sets A and B while dask/sympy have work (existing rule), so after the seaborn runs ended none
  started: correct under "a lower tier never holds a core a higher tier waits for".
- Tier 1 pairs left: dask 35 (23/58 done), sympy 40 (12/52), sqlalchemy 53, xarray 12 (2 running); 40-pair
  comparison not started. Projection (scheduler's figure): 132 h of tier-1 run time left.
- PC: C: 13 GiB free (no rise yet), pulls OK (18:34Z, 21 files), 3 commits from the paper-check helper unpushed (it
  pushes its own), progress-tools-pc.json being rewritten by the pull loop.

## 2026-12-23T18:56Z: sympy takes dask's places; tier-1 clock finish; PC items 2-4 done
- User (~19:00Z): when dask finishes, its places go to sympy, up to memory with 15 GiB free. b1ct_sched.py 14d1ac186:
  a dask/sympy run starts only if MemAvailable less its measured peak (6 GiB) leaves 15 GiB; the 8 places (4 per set)
  are shared, so sympy takes dask's as dask's queue empties. Tested on the cloud; restarted 18:55:22Z, alive, no
  Traceback. More than 8 at once is not opened (load rule of 23 Dec 11:50Z).
- Measured per-pair times (cloud, exit 0): dask 0.73 h (n 28, peak 5.9 GiB), sympy 1.9 h (n 8, peak 5.0), sqlalchemy
  rerun 0.19 h (n 2), xarray tool pairs 0.77 h (n 58, peak 8.1). Tier 1 clock finish, see the reply of this time.
- PC item 2-3 (selection of partial records; no-usable-record table): done, read only, report sent to the user
  (scratchpad partial_records/report.md). Paper checks done (PAPER_CHECKS_1224.md 44885d85c). Attached-schema list
  done (sqla_schema_tests.py 448881cdf, list 79c2ad343, SQLA_ATTACHED_SCHEMA.md 790e63ad2): 168 patterns, the 12 in,
  45 of 49 observed in; TableDDLTest drop_table_if_exists(_via_drop) not in (no schema reference in their source).
  Checker change to the list: next.

## 2026-12-23T19:02Z: overload check on the attached-schema list (user ~19:20Z)
- b1c_loadcheck.py 729e6d0bf (deployed to the cloud, md5 78da6e39...): for sqlalchemy ValueRTS, tests in the
  attached-schema list (sqla_schema_tests.py, results/b1c/sqlalchemy_attached_schema.json, 168 patterns) are taken out
  of kinds B and C and counted per pair (kind "attached_schema"); B-fixed removed. Tested on ranks 3 and 31 beside the
  old version: rank 3 B 0, C 21 -> 2, attached_schema 31; rank 31 B 0, C 23 -> 2, attached_schema 33. The 2 left on each
  are the DDL drop_table_if_exists tests (TableDDLTest on 3, FutureTableDDLTest on 31): usual rule, kind C. These two
  rows are already the 11-worker rerun of their pairs, so this is a second kind-C flag: kept and recorded, no third run.
- PC helpers started: call-failed-always replay variant (side branch, PLAN.md first), the 75 recorder-only failures
  (RECORDER_ONLY_FAILURES.md); earlier: follow-ups 3-5 and the timed runs 1-2.

## 2026-12-23T19:08Z: rerun at most once (user ~19:30Z)
- B1C_PREREG.md 639fe8b22: a row is rerun at most once; a rerun row flagged again (B or C) is kept as recorded with
  flag and counts; no third run on any project. sqlalchemy rank 2 stands flagged (B 741 outside the list, 1,461
  test_suite.py set-up failures). The rerun goes on (ranks 3 and 31 were rerun in the trial: their trial rows are
  their reruns, both kept with a second kind-C flag, 2 DDL tests each). Checked so far: r0 C 2 (FutureTableDDLTest
  drop tests), r1 clean, r2 B 741.
- Check (stored PC B1 data only): the 10 PC maps with the whole-file test_suite.py set-up failure (1,669-1,742 tests
  always run): over their 20 row-scenarios the always-run tests add mean 0.107% of suite time (0.152% on the 14 with
  a selection; 6 are full-suite rows, 0 added), max 0.189% (fe060eb8c4d4 S): the item-4 maximum is one of these maps.
  Computed with the partial_records analysis (analyse.py restricted to sqlalchemy), scratchpad only.
- The per-project rerun record for the paper (rerun rows, clean after rerun, kept with a second flag, tests without
  a record; sqlalchemy whole-file failures beside the PC's 10 of 52): to be produced from the checker rows.

## 2026-12-23T19:16Z: check; night rules from now (user asleep until ~02:00Z)
- Night rules (user): carry on with what is decided; non-stop questions -> least-change choice, recorded here; at
  tier-1 completion with all rows checked: no B1c scoring, no comparison, only pull/verify/push, then tiers 2-4; pulls
  pause at C: 8 GiB; MORNING_REPORT_1224.md by 02:00Z.
- Cloud 19:14Z: 12 B1c units + pytest-impacted (w1 xarray, w2 boto3; the old loop ended at its stop file after
  imp_b1_sympy_default exit 0, peak 11.1 GiB; w3 takes over). No failure. Load 49 (1/5/15 min 49/46/44) with tiers 3
  and 4 held by fillband: what runs is tier 1 and 2 only, so nothing lower is left to stop; under the 80-load rule.
  Memory 85 GiB available, disk 128 GiB free.
- Tier 1 left: dask 32 of 58 (26 done, 3 running), sympy 39 of 52 (13 done, 5 running), sqlalchemy rerun 51 (r0-r2
  done, r4 running), xarray reruns 10 (r4, r10 done clean; r13, r30 running), 40-pair comparison not started.
- Rerun record (checker on the newest row per rerun rank; ranks of the per-tool reruns):
  dask 3 reruns: 3 clean. datasette 4 (53,55,64,66): 4 kept with a second flag (B 5 tests, C 3). loguru 2 (39,42): 2
  clean. pylint 7 (45-50,52): 7 kept, kind C 14 tests (wildcard import, no more reruns by decision). sphinx 6: 5 clean,
  1 kept (rank 47, C 3). sqlalchemy 5 of 56 so far: r1 clean; r0, r3, r31 kept C (2 DDL tests each); r2 kept B (741);
  whole-file test_suite.py failure 1 of 5 reruns (PC 10 of 52). xarray 2 of 12: clean.
  (tools_pertool.jsonl also has "rerun" lines for other ranks of datasette/loguru/pylint/sphinx with no newer row:
  not counted as reruns here.)
- PC: C: 13 GiB, pulls OK (19:14Z, 11 files), unpushed 0. Helpers running: timed runs 1-2, causes fix/fairness,
  testmon _mapping trace, call-failed replay, recorder-only failures.

## 2026-12-23T19:16Z: item 5 (testmon _mapping.py trace) done
- results/TESTMON_MAPPING_TRACE.md 0977ec4c7: pygments/styles/_mapping.py (data only) runs in full at pytest's own
  start-up (pytest's terminalwriter imports pygments, and with the tree first on PYTHONPATH that is the tree's
  pygments), before testmon starts coverage (testmon_core.py:531-532, at the first test); no filter excludes it (a
  reload after coverage starts records it). Same for lexers/_mapping.py, formatters/_mapping.py, unistring.py (0 of
  5,270 records). Experiment on a git-archive copy in /dev/shm, tests/contrast only. Deviation recorded: the helper
  used B1's venv read-only (no install, no bytecode written) instead of a copy; nothing changed in it.

## 2026-12-23T19:23Z: causes fix, regeneration, non-Python class, fairness (items 1-4) done
- Regenerated: CAUSES_ALL_TOOLS.md 59917c727, AFFECTED_VS_FAILING.md 1ba1846db (+ json cd0699317, 729d1be08,
  f73f9f8a0); previous kept as *_20261224a (b0108f47a, e4c464976, json 60469f077 2980176b1 023de47fb).
  stats_causes.py b9b8d09bf (selected nothing -> every failing test missed), 86b0fb254 (non-Python class), 547d15b66
  (15a); PLAN.md 3201f6d2a (section 15, before numbers), 0d1bad7ba (15a). NONPYTHON_FAIRNESS.md ddd19620f (+json).
- Fix changes only NameRTS B3: 48 -> 59 (all tools 210 -> 221); ValueRTS/testmon/EkstaP identical (checked: old code
  reproduces the stored files; fix alone adds exactly the 11). Non-Python class: 9 cases each for NameRTS and EkstaP
  (the 5 pygments import-time cases + 4 not diagnosed); EkstaP's 5 import-time cases are the same pygments pairs.
- The 11: all caused by the agent's patch (base collects; patched collection fails twice; 10 of 11 patched files do
  not compile, sympy-21614 a circular import); ValueRTS, testmon, EkstaP complete on all 11. Cause "file that fails to
  import or collect" via rule 15a, which the helper ADDED (not asked for): flagged for the user, left in place
  (least change: it only labels; the counts do not depend on it).
- Moves > 0.5 points (NameRTS B3, AFFECTED_VS_FAILING): 4.7% -> 5.8%; 30.9% -> 30.2%.
- Exploratory (PLAN 15): without the 6 B1 pygments non-Python cases, ValueRTS vs NameRTS 11/0 p 9.8e-4; ValueRTS vs
  EkstaP 1/3 p 0.625 (EkstaP ahead by 2, not significant; full set 7/3 p 0.344): for the user, possible draft wording.
- Timed runs helper: its quiet check is waiting (other helpers' CPU jobs); least change: let it wait, no overlap.

## 2026-12-23T19:29Z: the 75 recorder-only failures (item 3 of ~19:20Z) done
- RECORDER_ONLY_FAILURES.md 40b96f329 (script recorder_only_failures.py c425efb03). Same 75 (B3 67, B1b sympy 8); none
  is a missed failing test in any counted case. Groups: sympy test_pinjoint_arbitrary_axis 28 (own process per file:
  Vector.simp set at import by other test modules; established); pylint wildcard import 26 (own process per file:
  test_regr.py sys.path insert; established); seaborn test_theme_params 1 (own process + order; established); sphinx
  4.x linkcheck 19 (port 7777 socket leak within the file, freed only by cyclic GC; mechanism established, recorder
  timing likely); sphinx-11510 1 (not established; likely the other sphinx worker on port 7777 at the same time).
- test_import_native_module_stubs: the same import-hook dependency (pyximport.install() at import of
  test_ext_autodoc.py, MISS_DIAGNOSIS_SPHINX.md c49fd1af2), but ORDER_DEPENDENT.md lists the test (line 28, rows 32-36)
  without describing the hook. Case b in all 40 B1 sphinx maps that contain it.
- Copies in /dev/shm only (deleted); sphinx runs in a private network namespace.

## 2026-12-23T19:45Z: check
- Cloud 19:44Z: tier 1 only running (dask 3, sympy 5, sqlalchemy r6, xarray r32/r35); no failure. Load 70/58/49
  (dask/sympy starts; under the 80 rule). Memory 93 GiB available, disk 127 GiB free. fillband allowed tier 3 again
  at 19:33Z (load 26.5); tier 4 still held.
- Tier 2: the 3 pytest-impacted jobs (b1 xarray, heldout boto3, heldout fsspec) wait in slot.sh's load gate (load +
  cpus <= 16), since 18:42Z / 19:15Z: held by the load of tier 1, not by a place. Least change (night rule): left as
  is; they start when the load dips (imp_b1_sympy did at 18:39Z). Recorded for the user.
- Tier 1 left: dask 30 of 58 (28 done), sympy 36 of 52 (16 done), sqlalchemy rerun 49 (r0-r2, r4, r5 done), xarray
  reruns 8 (4 done, clean). Projection unchanged (dask ~03:00Z, sympy ~07:30Z, sqlalchemy ~05:00Z, xarray ~23:30Z).
- Rerun record: sqlalchemy 7 checked: 1 clean, 6 kept with a second flag (r0, r3, r4, r31 C; r2, r5 B); kind B tests
  1,482 in all; whole-file test_suite.py failure 2 of 7 reruns (r2, r5; PC 10 of 52). xarray 4 checked, 4 clean.
- PC: C: 13 GiB; pulls OK (19:33Z, 12 files); 3 commits of the timed-runs helper (its quiet-check scripts) unpushed:
  it pushes its own.

## 2026-12-23T20:04Z: timed-runs helper done (part 2), part 1 waits for C:; testmon cut-short recordings (STOP ITEM: draft)
- PAPER_CHECKS_1224_RUNS.md b27a38fa1 (scripts and outputs committed before it). datasette testmon: no complete run
  with the harness command: datasette's make_app_client chdirs into a temp dir that is deleted and never changes
  back (108 tests); testmon's batch write (every 250 tests) then crashes (INTERNALERROR). Complete recording only with a
  plugin that changes back: 121.6 s, all 2,853 recorded, outcomes as the 74 s plain run.
- Stored recordings (counted rows, B1/B1b/B3/held-out, 1,222): 174 short by more than 1%, all stopped at a 250 batch:
  B1 datasette all 52 (79-91% short), B1 dask 2, B1b sphinx all 85, B3 sphinx 34 instances (84 cases), B1b pylint-4339.
  testmon's rows there were selected from partial recordings (it runs tests it has no record of): selections and time
  too large, incl. datasette's 98.8% end-to-end share. Size not computed. Contradicts the draft's testmon figures for
  those projects: STOP ITEM, for the user; nothing changed or rerun (night rule: least change).
- Also corrects PAPER_CHECKS_1224 item 4: the 20 Dec "full" diagnosis DBs have 250 tests recorded.
- Same check on the cloud's B1c testmon DBs (cloud/tm_recorded_count.py 39da80137, output 4b4f557bb; read only, on
  copies): datasette 53 of 53 short (500 or 750 of ~2,400), loguru 10 of 56 (1,250 of ~1,380: a 250 multiple),
  sqlalchemy 46 of 46 (27.4k of 44.4k, not a 250 multiple: likely skipped tests have no duration, not established),
  sympy 17 of 17 (199 short, ~1.4%: likely skips); dask, pvlib, pygments, pylint, seaborn, sphinx, sqlglot, xarray 0.
  b1c_loadcheck.py counts distinct test_name in test_execution, so it does not see a cut-short testmon recording:
  the "passed the overload check" status of testmon rows is not reliable for datasette (and loguru). Not changed
  tonight (a checker change would flag rows and start reruns: the user's decision). Morning report item.
- Part 1 (end-to-end timing with the final tool): not run, C: 12.08-12.10 GiB < 12.5; waiter tmux pc1224e2ewait starts
  it when C: allows (tests one item against the stored v2.6.2 selection first).

## 2026-12-23T20:15Z: check
- Cloud 20:14Z: tier 1 only (dask 3, sympy 5, sqlalchemy r9, xarray r36/r41); no failure, all ENDs exit 0. Load
  43/44/48; fillband held tier 3 again at 19:39Z (56.6 for 5 min). Memory 94 GiB available, disk 127 GiB free.
- Tier 2: 4 pytest-impacted waiters still in slot.sh's load gate (since 18:42Z): left (night rule), recorded.
- Tier 1 left: dask ~27 (r30-r32 running), sympy ~31 (r17-r21 running), sqlalchemy rerun 46 (r0-r2, r4-r8 done), xarray
  reruns 6 (6 done, clean).
- Rerun record: sqlalchemy 10 checked (incl. trial r3, r31): 1 clean, 9 kept with a second flag; whole-file
  test_suite.py set-up failure 5 of the 8 reruns of tonight (r2, r5, r6, r7, r8: 1,459-1,500 unrecorded, 739-741 kind
  B each), against the PC's 10 of 52. Checked read only for a stale schema file: none (each tree has only its own
  current pysqlite_test_schema.db; trees are per rank). Kept as recorded, by decision. dask 3/3, xarray 6/6 clean.
- PC: C: 13 GiB, pulls OK (20:13Z, 10 files), unpushed 0.

## 2026-12-23T20:45Z: check
- Cloud 20:44Z: tier 1 (dask r33-r35, sympy r18-r22, sqlalchemy r12, xarray r42/r47); no failure, all ENDs exit 0.
  Load 55/54/45 (fillband: tier 3 allowed 20:25Z, held again 20:40Z). Memory 95 GiB available, disk 127 GiB free.
- Tier 2: imp_b1_xarray_default exit 0 at 20:39Z (peak 12.8 GiB); w1 now imp_heldout_networkx_default; w2 boto3 and
  w3 fsspec still in the load gate.
- Tier 1 left: dask ~24, sympy ~30, sqlalchemy rerun 43 (r9-r11 done), xarray reruns 4 (8 done, clean).
- Rerun record: sqlalchemy 13 checked: 2 clean, 11 kept with a second flag; whole-file test_suite.py failure 6 of the
  11 reruns of tonight (PC 10 of 52); kind B 4,442 tests, kind C 10 in all. xarray 8/8 clean.
- PC: C: 13 GiB, pulls OK (20:33Z, 8 files), unpushed 0; end-to-end timing waiter waiting for C: 12.5 GiB; callfail
  replay still running.

## 2026-12-23T21:15Z: check
- Cloud 21:14Z: tier 1 (dask r34-r36, sympy r19-r23, sqlalchemy r14, xarray r48: the last rerun); no failure, all
  ENDs exit 0. xarray lane B DONE 21:10:39Z (6 of 6), its CPU back to the scheduler. Load 28/31/36; fillband allowed
  tier 3 at 21:13Z. Memory 89 GiB available, disk 126 GiB free.
- Tier 1 left: dask ~22, sympy ~29, sqlalchemy rerun 41 (r12, r13 done), xarray reruns 1 (11 done, 11 clean).
- Rerun record: sqlalchemy 15 checked: 2 clean, 13 kept with a second flag; whole-file test_suite.py failure 7 of the
  13 reruns of tonight (PC 10 of 52); kind B 5,181, kind C 12. xarray 11/11 clean.
- Tier 2: w1 networkx running/waiting; w2 boto3, w3 fsspec in the load gate. PC: C: 13 GiB, pulls OK (21:12Z, 11
  files), unpushed 0.

## 2026-12-23T21:33Z: tier 1 c) complete: xarray's 12 reruns
- Lane A DONE 21:30:15Z (r48 exit 0). All 12 xarray ValueRTS reruns (11 workers, pinned CPU) exit 0 and clean in the
  overload check (12 of 12, no kind B or C). Lane reservation files removed; CPUs 28, 29 back to the scheduler. The
  xarray ranks stay in b1ct.rerun_hold.json (no further run).

## 2026-12-23T21:46Z: check
- Cloud 21:44Z: tier 1 (dask r37-r39, sympy r22-r26, sqlalchemy r16); no failure, all ENDs exit 0. Load 26/40/42.
  Memory 101 GiB available, disk 125 GiB free. 43 dask/sympy pairs queued.
- Tier 1 left: dask ~19, sympy ~26, sqlalchemy rerun 39 (r14, r15 done), xarray 0 (complete).
- Rerun record: sqlalchemy 17 checked: 2 clean, 15 kept with a second flag; whole-file test_suite.py failure 9 of the
  15 reruns of tonight (PC 10 of 52); kind B 6,659, kind C 12.
- Tier 2: w1 networkx; w2 boto3, w3 fsspec in the load gate. PC: C: 13 GiB, pulls OK (21:32Z, 13 files), unpushed 0.

## 2026-12-23T22:01Z: tier 2 failure kept aside: imp_heldout_urllib3_default
- Exit 1 at 22:01:15Z after 15 s (log ~/cloud-logs/imp_heldout_urllib3_default.log): impacted.py commit_state
  (line 134) runs `git add -A -- . :(exclude).dc-engine :(exclude).tdad`; urllib3's own .gitignore ignores .dc-engine,
  and git refuses a pathspec naming an ignored path ("The following paths are ignored ... Use -f"). Deterministic, not
  transient: not retried; kept aside and marked failed (job record exit 1; its claim stays, so no copy reruns it).
  A harness fix under research/ (impacted.py) would be needed; not made tonight (night rule: least change). For the
  user. Its no-dep-files twin will hit the same error.
- 21:52-21:58Z: imp_heldout_boto3, fsspec, networkx exit 0.

## 2026-12-23T22:11Z: tier 2 progress; B1b flask has no counted instance
- imp_heldout s3transfer, packaging exit 0; imp_b1b_pylint-dev__pylint exit 0; imp_b1b_pallets__flask exit 0 with an
  empty log and no row: correct, B1b flask has no counted instance (all its instances excluded by the inclusion rule:
  70-80% of tests fail at base, universe under 5 s; 8 of 8 rows checked in rows.w1/w2). Not a failure.

## 2026-12-23T22:17Z: check
- Cloud 22:14Z: tier 1 (dask r39-r41, sympy r22+, sqlalchemy r20) plus tier 3 (pylint, seaborn, sqlglot nrek); no
  failure in tier 1, all ENDs exit 0. Load 28/28/31 (in the band). Memory 99 GiB available, disk 125 GiB free.
- Tier 2: 22 jobs exit 0 so far; kept aside: imp_heldout_urllib3_default (exit 1, .gitignore pathspec; see 22:01Z).
  (imp_b1_dask_default's exit-1 line in imp-cjob.log is an early attempt; its record is exit 0 from 13:10Z.)
- Tier 1 left: dask ~17, sympy ~24, sqlalchemy rerun 35 (r16-r19 done).
- Rerun record: sqlalchemy 21 checked: 2 clean, 19 kept with a second flag; whole-file test_suite.py failure 12 of
  the 19 reruns of tonight (PC 10 of 52); kind B 8,876, kind C 14.
- PC: C: 13 GiB, pulls OK (22:11Z, 20 files), unpushed 0. Fault monitor re-armed (now also imp-cjob.log exits).

## 2026-12-23T22:47Z: check
- Cloud 22:44Z: tier 1 (dask r42, r43, sympy r23+, sqlalchemy r23) plus tier 3 (pylint, sqlglot nrek); no tier-1
  failure, all ENDs exit 0. Load 41/49/42; fillband stopped and requeued 1 tier-4 chunk at 22:42Z (networkx c1).
  Memory 94 GiB available, disk 123 GiB free. Scheduler: 37 pairs queued, 0 held by places.
- Tier 2: 30 jobs exit 0; now the no-dep-files configuration (imp_b1_datasette_no-dep-files); urllib3 default kept
  aside.
- Tier 1 left: dask ~15, sympy ~22, sqlalchemy rerun 32 (r20-r22 done).
- Rerun record: sqlalchemy 24 checked: 2 clean, 22 kept with a second flag; whole-file test_suite.py failure 15 of the
  22 reruns of tonight (PC 10 of 52); kind B 11,093, kind C 14.
- PC: C: 13 GiB, pulls OK (22:31Z, 19 files), unpushed 0.

## 2026-12-23T23:18Z: check
- Cloud 23:14Z: tier 1 (dask r43-r45, sympy r25, r27-r30, sqlalchemy r25) plus tier 2 (imp_b1_dask_no-dep-files,
  imp_b3_sympy default); no failure, all ENDs exit 0. Load 24/33/36; fillband: tier 4 stopped/requeued 1 chunk at
  23:06Z (packaging c0), allowed again 23:14Z. Memory 100 GiB available, disk 122 GiB free.
- Tier 2: 31 jobs exit 0; kept aside only urllib3 default.
- Tier 1 left: dask ~13, sympy ~20, sqlalchemy rerun 30 (r23, r24 done).
- Rerun record: sqlalchemy 26 checked: 2 clean, 24 kept with a second flag; whole-file test_suite.py failure 16 of the
  24 reruns of tonight (PC 10 of 52); kind B 11,832, kind C 16.
- PC: C: 13 GiB, pulls OK (23:10Z, 16 files), unpushed 0. Monitor re-armed (the "allowed" lines dropped from it).

## 2026-12-23T23:48Z: check
- Cloud 23:44Z: tier 1 (dask, sympy, sqlalchemy r28) plus tier 3 (pylint, sqlglot nrek); no failure, all ENDs exit 0.
  Load 50/45/38 (fillband holds tier 3 since 23:43Z). Memory 92 GiB available, disk 121 GiB free.
- Tier 2: 36 jobs exit 0; kept aside only urllib3 default.
- Tier 1 left: dask ~11, sympy ~19, sqlalchemy rerun 27 (r25-r27 done).
- Rerun record: sqlalchemy 29 checked: 3 clean, 26 kept with a second flag; whole-file test_suite.py failure 18 of the
  27 reruns of tonight (PC 10 of 52); kind B 13,310, kind C 16.
- PC: C: 13 GiB, pulls OK (23:30Z, 7 files), unpushed 0. callfail replay now on B1b (tmux cfareplay2); e2e timing
  waiter still waiting for C: 12.5 GiB.

## 2026-12-24T00:25Z: check; 3 dask rows flagged kind C (missed earlier), ValueRTS reruns queued
- Overload check on every dask and sympy row since 11:29Z (newest row per rank): sympy 28 rows, none flagged; dask
  47 rows, 3 flagged kind C, ValueRTS only, all the same test (dask/tests/test_order.py::
  test_string_ordering_dependents): r1 (13:18Z), r23 (17:59Z), r30 (19:41Z). Missed until now: the overload monitor
  (btf8w64fe) expired after ~18:30Z and was not re-armed; from now the check runs at every night check.
- Decided rule applied (first flag: the flagged tool rerun once, the clean tool's row stands): tools_pertool.jsonl
  lines for r1, r23, r30 (ValueRTS superseded, testmon standing); b1ct.pertool.json dask "1", "23", "30" = "" (ValueRTS
  only, as r9/r13/r17; first written as "testmon" by mistake and corrected within ~2 min, before any launch). Artefacts
  kept in kept/dask-r{1,23,30}-kindC-20261224/b1 (map, selections, testmon DB). Same test as the r9/r13/r17 reruns
  (all clean then); the user's answer on treating it as kind A is still open.
- Cloud 00:14Z: tier 1 (dask r47, r48, sympy, sqlalchemy r33) plus tier 3 (pylint, sqlglot); no failure. Load
  46/37/36. Memory 83 GiB available, disk 121 GiB free. Tier 2: 39 exit 0; urllib3 default kept aside.
- Rerun record: sqlalchemy 33 checked: 3 clean, 30 kept with a second flag; whole-file failure 20 of the 31 reruns of
  tonight (PC 10 of 52); kind B 14,788, kind C 20. sqlalchemy rerun left 23.
- PC: C: 13 GiB, pulls OK (00:09Z, 17 files), unpushed 0.

## 2026-12-24T00:57Z: check; dask reruns r1, r23, r30 done
- dask ValueRTS reruns: r1 (end 00:40Z), r23 (00:46Z), r30 (00:55Z), all exit 0. Rerun record dask: 6 reruns checked
  (r1, r9, r13, r17, r23, r30): 5 clean; r23 kept with a second flag (kind C 1 test, ValueRTS), as recorded, no third
  run (rule 639fe8b22).
- Cloud 00:44Z: tier 1 dask, sympy, sqlalchemy r34; tier 3 pylint, sqlglot; no failure. Load 36/42/39; fillband
  stopped/requeued nriso boto3 c0 at 00:42Z (load stop, not a memory stop). Memory 95 GiB available, disk 119 GiB free.
  Tier 2: 43 exit 0; urllib3 default kept aside.
- Progress (tools): dask 48/58, sympy 29/52; sqlalchemy rerun 34 checked: 3 clean, 31 kept; whole-file failure 21 of
  32 reruns of tonight (PC 10 of 52); kind B 15,527, kind C 20.
- PC: C: 13 GiB, pulls OK (00:29Z), unpushed 0. callfail replay: B1 done, B1b running, B3 next (helper's interim
  report; branch explore/callfail-always 2bb9d7ec1184; commits 7904e1053, c746e07d9, 375812eff); estimate 5-9 h from
  23:35Z. Provisional (not committed): B1 S complete 605 -> 608 (the 3 sphinx stub cases), F 608/608; time share mean
  34.50% -> 35.92%.

## 2026-12-24T01:16Z: check; MORNING_REPORT_1224.md written
- Cloud 01:14Z: tier 1 dask 49/58, sympy 32/52, sqlalchemy rerun r35 done (rc 0); tier 2 46 exit 0, urllib3 default
  kept aside; no failure. Load 37/31/33. Memory 101 GiB available, disk 119 GiB free.
- Overload check at 01:14Z (newest row per rank): dask 49 rows, only r23 flagged (its kept rerun, second flag);
  sympy 32 rows, none flagged.
- C: is 12.08 GiB free (12,366 MiB by df -BM): the "13 GiB" in my checks tonight was df -h rounding up. Above the
  8 GiB pull line, under the 12.5 GiB line for the timed runs (part 1 still waits). Corrected in the morning report.
- MORNING_REPORT_1224.md written (tier 1 per project, rerun record, paper checks, draft contradictions, items waiting
  for the user, machine hours: B1c job-hours 132.92 at 18:54Z -> 197.65 at 01:08Z).

## 2026-12-24T01:32Z: tier 2: imp_heldout_urllib3_no-dep-files exit 1, kept aside
- Same deterministic cause as its default twin (22:01Z): impacted.py commit_state's git add of an excluded path that
  urllib3's .gitignore ignores ("Use -f if you really want to add them"). Not retried (not transient), marked failed,
  kept aside; waits for the user's decision on the harness fix (morning report item 2).

## 2026-12-24T01:44Z: check
- Cloud 01:44Z: 20 cj units; tier 1 dask 50/58, sympy 33/52, sqlalchemy rerun r37 done (rc 0; 36 ENDs); tier 2 54
  exit 0, both urllib3 jobs kept aside; no other failure. Load 15/28/35: fillband allowed tier 3 again at 01:43Z (tier
  4 still held). Memory 96 GiB available, disk 117 GiB free. B1c job-hours 200.49 at 01:28Z.
- Overload check started again at 01:44Z (tmux lcds).
- PC: C: 12.07 GiB free (12,364 MiB), pulls OK (01:28Z, 8 files), unpushed 0.

## 2026-12-24T01:51Z: tier 1 d) runner written, tested, waiting for its start condition
- b1c_tools.py 94378a04b: B1C_RECORD_AGAIN=1 with a B1C_ROUND records ValueRTS's map afresh in the round's own folder
  instead of copying the step-4 map (rows tools-ROUND.jsonl, files PL.WORK/b1c-ROUND/b1/ID12, step-4 folder checked
  unchanged). Without the variable nothing changes (the running nrek rounds are unaffected). Copied to the cloud (md5
  equal).
- cloud/cmp40_compare.py 25bc52094: per pair of cmp40.json, kept 31-worker artefacts against the 11-worker re-recording:
  tests, per test funcs/classes/always/fx (time and ok not compared; ok differences counted beside), __global__,
  __fixtures__, ValueRTS's S and F selections; verdict identical or the differences. Self-test on the cloud: a kept
  map against itself "identical"; one test dropped + one value changed "map differs" (1, 1); no row "not run yet".
- cloud/cmp40lane.sh b990330cd: one pair at a time on a reserved CPU (as vrlane.sh), keys b1ct-P-rN-cmp40-aK (outside
  the scheduler), ValueRTS only, 11 workers, one retry.
- cloud/cmp40wait.sh 3c325c76e (tmux cmp40wait, started 01:51Z): waits until dask + sympy pairs left < 8 (their places;
  25 left now), then loguru r0 alone on CPU 28 as the one-pair test, compares it, and only then starts the other 39 on
  lanes A (CPU 28) and B (CPU 29). A failed test stops it. Expected start ~05:00-06:00Z.

## 2026-12-24T02:19Z: check; dask r60 flagged (rerun queued); r49 flag not reproduced (for the user)
- Overload check started 01:44Z (output read 02:14Z): dask 51 rows flagged r23 (kept) and r49 (kind C, ValueRTS).
  ValueRTS rerun of r49 queued 02:14Z. My mistake: I restarted the check before reading r49's details, so the first
  tools_pertool.jsonl line (02:14:31Z) has an empty start and test list, and the first artefact copy found no id. The
  artefacts were then kept (kept/dask-r49-kindC-20261224, map of 00:54Z) before the rerun started (b1ct-dask-r49-a2,
  02:15:12Z). A correcting line (02:18:55Z, "corrects_line_at") gives the full fields; the incomplete line stays.
- The check run 02:14-02:18Z gives r49 (same row, start 00:45:55Z) NOT flagged, and flags r60 (row of 01:25Z, end
  02:09Z) kind C on dask/tests/test_order.py::test_string_ordering_dependents. So the check's result for r49 is not
  reproduced. Night rule (least change, nothing lost): r49's rerun goes on, both rows kept, for the user; r60 = first
  flag: ValueRTS rerun once (pertool "60" = "", tools_pertool line), artefacts kept (kept/dask-r60-kindC-20261224).
- Cloud 02:14Z: tier 1 dask 51/58, sympy 34/52, sqlalchemy rerun r40 done (39 ENDs, all rc 0); tier 2 61 exit 0 (urllib3
  both kept aside). Load 37/33/32. Memory 94 GiB available, disk 115 GiB free. cmp40wait waiting (a) left 25 at 01:51Z).
- PC: C: 12.08 GiB, pulls OK (02:08Z, 21 files), unpushed 0.

## 2026-12-24T02:38Z: call-failed-always replay (exploratory) done
- results/CALLFAIL_ALWAYS_REPLAY.md 79d45ccc3, .json c6a1b2214; runner callfail_replay.py c746e07d9, 375812eff,
  707897709, e121863b4; definition stats/PLAN.md 14 7904e1053 first. Side branch explore/callfail-always 2bb9d7ec1184
  (pushed; behind PROVISO_CALLFAIL_ALWAYS, "0" = v2.6.2). Checked here: 7 commits thnam02, one file each, no trailer,
  on origin/eval-pc.
- Default replay = Track E's stored default on all 608 B1 S, 608 B1 F, 288 B1b; B3 360 of 361 (sphinx-11503 OpenHands:
  35 against 134 tests selected, same map and universe, not explained).
- Variant (visible rule; original same): B1 S complete 605 -> 608 (the 3 sphinx test_import_native_module_stubs
  cases), nothing else completes or becomes incomplete. Time share mean B1 S 34.50 -> 35.92, B1 F 38.00 -> 39.39,
  B1b counted 42.40 -> 43.46, B3 counted 45.31 -> 47.03; sqlalchemy B1 S mean 27.95 -> 37.80. Added tests in B1b/B3
  are almost all plain-run call-skips or xfails (xfails carry the time); B1's cannot be split (no skips file).
- Left out: 7 B1b pytest items (uv cache no longer resolves the install), 5 B3 pytest cases (base commit in no tree);
  92 B1b items replayed on a rebuilt commit with another id (in memory; all equal Track E's default), given apart.
- Helper's note for the user: v262_rerun's timing gate matches "b1b" inside tmux spawn-scope UUIDs (blocked the
  helper once); the v262 job's gate has the same weakness. Not changed.

## 2026-12-24T02:48Z: check (user awake ~02:45Z, asked for a report)
- Overload check 02:44-02:47Z (newest row per rank): sympy 36 rows, none flagged. dask 53 rows: r49's rerun row
  (02:15Z) clean; r60's rerun row (02:24Z) flagged again, kind C, dask/tests/test_order.py::
  test_string_ordering_dependents: kept with the second flag as recorded, no third run (rule 639fe8b22). dask rerun
  record now: 8 reruns (r1, r9, r13, r17, r23, r30, r49, r60): 6 clean, 2 kept with a second flag (r23, r60).
- Cloud 02:44Z: dask 53/58 (r63, r79 running), sympy 34/52 (7 running), sqlalchemy rerun r43 done (42 ENDs, all rc 0);
  tier 2 61 exit 0. Load 51/50/41; fillband holds tier 3 since 02:40Z. Memory 95 GiB available, disk 112 GiB free.
  cmp40wait: 23 a) pairs left. Note: running nrek units pinned to CPUs 20-23,28,29; the comparison lanes wait for
  units on CPUs 28/29 to end (nothing killed).
- PC: C: 12.07 GiB, pulls OK (02:28Z, 25 files), unpushed 0.

## 2026-12-24T03:02Z: user's go of 24 Dec (~02:50Z): testmon cwd plugin, checks, reruns; urllib3 fix; dask ordering test; 15a
- B1C_PREREG.md 85a4ff329 (dated, no comparison seen): testmon's check counts tests with a database entry against the
  plain run's tests (>1% short flags); cwd plugin for testmon's re-recordings and reruns; B1c datasette 53 and loguru
  10 rerun, sqlalchemy 46 / sympy 17 checked for skipped-only; scoring also waits for this; dask
  test_string_ordering_dependents alone no longer triggers a rerun (rows already rerun stand).
- plug/cwdguard.py 43a95c94f; pipeline.py 7e66441c0 (PROVISO_TESTMON_CWDGUARD=1, opt-in so runs under way keep their
  settings); TOOL_ADJUSTMENTS.md 0b18da589. stats/PLAN.md 3806e23df (15a kept: added by a helper, approved 24 Dec).
- impacted.py 7699621d9 (commit_state: git add -A then git rm --cached of .dc-engine/.tdad instead of an exclude
  pathspec; unit test in a scratch repo, ignored and not ignored: same staged files); TOOL_ADJUSTMENTS.md 22c6c4f8c.
  Deployed to the cloud with pipeline.py and the plugin (md5 equal). Rerun: tmux urllib3fix, default first (the
  one-pair test), no-dep-files only if it ends with exit 0.
- b1c_loadcheck.py 583af7afc: testmon_entries (WAL-aware, on a copy) against the plain run's collected tests; flag
  "testmon_short" when the missing tests that the plain run did not skip exceed 1%; the skipped part is reported beside.
  Test on rows: datasette r0, r1 entries 500 of 2,378 (flagged); loguru r0-r3, pvlib r0, sympy r0 complete (not flagged).
- FOUND: the sqlalchemy ValueRTS-only rerun (b1c_tools.run removes the pair's folder first) deletes the standing
  step-4 testmon DB of each rank it reruns. 36 of sqlalchemy's 46 B1c testmon DBs are gone (ranks rerun so far); the
  testmon rows and their selections stay in tools.jsonl. The 10 left were copied at 03:00Z to
  kept/sqlalchemy-testmon-step4-20261224 (801 MB) before the rerun reaches them. Last night's count (tm_recorded_count,
  20:04Z) had 5 of them: entries 27,240-27,515 against ~27,200 plain tests, i.e. not short against the plain run.
  Same mechanism on dask's per-tool reruns: kept copies exist for r1, r23, r30, r49, r60 (and r17).
- Helpers started: item 1 (stored rows: testmon's treatment of a test absent from its DB, on the 174) and items 2-3
  (controls, then re-recording the 174 on the PC if C: allows).

## 2026-12-24T03:15Z: item 1 done; B1c testmon check and reruns started; lane interpreter fix
- Item 1 (helper): results/TESTMON_ABSENT_TESTS.md 2afb26ff7 (script fd1021acc, json fb8cff150; checked: thnam02, one
  file each, no trailer, pushed). testmon selects a test without a record (listed-unrecorded: dummy checksum -> affected;
  absent: never on the deselect list), except a test absent from the DB in a file testmon skips collecting as stable.
  Stored: 191,983 of 191,983 listed-unrecorded selected; 15,012 of 15,851 absent selected (the 839 in uncollected
  files). Short recordings: selected share mean 0.586 against 0.211 on the other rows; complete (visible) 212/222
  against 1,095/1,158. No paper statistic recomputed.
- New testmon check (b1c_loadcheck 583af7afc) on B1c: datasette 53 of 55 short (500 of 2,378), r64/r66 not checkable
  (DB removed by the ValueRTS-only rerun); loguru 10 of 57 short (r43-49, r51, r60, r61; 1,250 of ~1,360), r42 not
  checkable (same); sympy 0 of 38 short (17 were short only against the DB's own list: not against the plain run);
  sqlalchemy: the 10 kept DBs have entries >= plain tests (missing 0); 36 DBs removed by the rerun, not checkable.
- cloud/tmcglane.sh 1d0b101c9 (+ 628bc8b64): testmon reruns as round tmcg (B1C_TOOLS=testmon, cwd plugin, step-4 map
  copied, rows tools-tmcg.jsonl, step-4 folder checked unchanged). First try of the test pair: exit 127, wrong
  interpreter (datasette has no nrbench venv); job records renamed *.no-venv-20261224 (kept); fixed to the scheduler's
  interpreters in tmcglane.sh and cmp40lane.sh (8fe6c32c8, before cmp40 starts).
- One-pair test datasette r0 (03:09-03:13Z, exit 0, 228 s): DB 2,420 entries = all 2,378 plain tests + its skips
  (missing 0); plugin restored 108 removed and 49 changed directories; step-4 folder unchanged; testmon S selected 36.
- Started 03:16Z: lanes T1 (CPU 22) and T2 (CPU 23), 32 pairs each: datasette r1-49, 53, 55, 59, 64, 66 and loguru r43-49,
  51, 60, 61. datasette r64/r66 included (least change: every datasette recording without the plugin is short); loguru
  r42 not included (not checkable, no evidence it is short): for the user. tools_pertool.jsonl: testmon superseded,
  replaced_by_round tmcg, for these 65 ranks.
- urllib3 jobs: default waiting in slot.sh since 02:54Z (load gate).

## 2026-12-24T03:16Z: check
- Cloud 03:16Z: tier 1 dask 53/58, sympy 36/52, sqlalchemy rerun r46 done (45 ENDs, all rc 0); testmon reruns lanes T1/T2
  running (r0 test done; the FAULT line of 03:08Z is the wrong-interpreter try, superseded by the exit-0 run at
  03:13Z). Tier 2: 62 exit 0; urllib3 default waits in slot.sh (load gate) since 02:54Z. Load 27/30/36. Memory 99 GiB
  available, disk 111 GiB free. cmp40wait waiting.
- PC: C: 12.07 GiB; pulls OK (03:07Z); the items 2-3 helper started tmux pc1224tm-ctl (controls).

## 2026-12-24T03:24Z: item 2 controls: sphinx FAILS (not a cwd crash); loguru test stays short; loguru reruns held; urllib3 fixed
- Helper (items 2-3): controls in results/papercheck1224/tm_cwdguard_controls.json 02d7e5c5c (script tm_cwdguard_1224.py
  3c7f4a498, eaf66a0ef, 19a01f32f, a6995037c; checked: thnam02, one file each, no trailer, pushed).
  datasette 05ca128c PASS (all 2,853 collected tests recorded = plain 2,798 + 55 skipped; 108 gone + 49 changed
  restored). pvlib 0b6e1690a600 PASS (1,433 = 1,433 tests; S/F selection identical, 264 ids). B1b sphinx-10021 FAIL:
  INTERNALERROR after 1,750 tests, 1,500 recorded of 1,763, the plugin saw no cwd change; crash in testmon_core.py:93
  get_file (filename.rsplit(".",1)[1] IndexError: a file name without "." reaches testmon at a batch write). Item 3
  NOT started (rule: stop on a failed control). The 85 B1b + 84 B3 sphinx cases need another adjustment: the user's.
- Cloud: one-pair test loguru r43 (tmcg, 03:21-03:22Z, exit 0): still short, 1,250 of 1,360 (111 missing), plugin
  restored nothing: loguru's cut-off is not a cwd one either. Its rerun row is short again (kept as recorded, rule
  639fe8b22). The other 9 loguru reruns HELD (least change: a rerun the plugin cannot fix would use their one rerun):
  lanes T1/T2 (my own scripts) stopped at 03:24Z between launches (their running units datasette r5, r6 continue and
  write their records), restarted as D1 (CPU 22) / D2 (CPU 23) with the 50 datasette pairs not yet done; T reservation
  files removed. tools_pertool.jsonl correction lines for loguru r44-49, 51, 60, 61 (not rerun, held) and a note on r43.
- urllib3: imp_heldout_urllib3_default exit 0, 50 rows (fix 7699621d9 works); no-dep-files next.

## 2026-12-24T03:44Z: check
- Cloud 03:44Z: tier 1 dask 55/58, sympy 39/52 (progress 03:27Z); sqlalchemy rerun 48 ENDs, all rc 0 (r49 last);
  testmon reruns D1 4 + D2 5 exit 0 (plus r0, r5, r6), no fault. urllib3 default exit 0 (50 rows); no-dep-files started
  03:24Z. Tier 2: 63 exit 0. cmp40 waiting. Load 26/35/35; memory 102 GiB available; disk 110 GiB free. Job-hours 216.98.
- PC: C: 12.07 GiB (12,359 MiB); pulls OK (03:27Z), unpushed 0. Loguru reruns and the sphinx adjustment wait for the user.

## 2026-12-24T03:51Z: urllib3 reruns done
- imp_heldout_urllib3_no-dep-files exit 0, 50 rows (03:51Z); with default (03:24Z, exit 0, 50 rows) both urllib3
  pytest-impacted jobs are done after the commit_state fix 7699621d9. Rows come back with the next pull.

## 2026-12-24T03:56Z: user's decision ~03:55Z: testmon cut-offs
- B1C_PREREG.md f2eaffde6 and TOOL_ADJUSTMENTS.md f343f07cc amended, dated (no comparison seen): datasette continues;
  other cut-offs diagnosed within 3 h; rerun at most once per listed fixing adjustment (loguru r43 once more);
  else flagged "testmon recording short" with counts; H1/H2 on all pairs plus sensitivity without short >1% pairs, also
  B1, B1b, B3; B1c scoring waits for items 1-5 and cmp40.
- datasette B1 52 stored pairs: tm_cwdguard_1224.py 598317af7 (--only b1:datasette), started 03:54Z in tmux pc1224tm1
  on the PC (4 workers, C: 12.06 GiB, pause under 9.5). Old rows kept (new rows in testmon-cwdguard-20261224/).
- B1c datasette reruns continue on the cloud (lanes D1/D2).
- Diagnosis helper started ~03:57Z, limit 06:55Z: sphinx-10021, loguru r43, B1 dask 2, B1b pylint-4339; plain
  pytest --testmon check; pygments-kind adjustment tried on copies only, nothing listed or re-recorded by it.
- Item 7 (absent tests) was answered at 03:1xZ: results/TESTMON_ABSENT_TESTS.md 2afb26ff7.

## 2026-12-24T04:04Z: datasette B1 re-recording: first 4 cases failed at writing, fixed, running at 4 workers
- 03:59Z: the first 4 B1 datasette cases ended in an error after recording: the new selections folder
  (testmon-cwdguard-20261224/) was never created (the controls never wrote one). Error lines kept in cases.jsonl; the
  cases are redone. My driver stopped (pid), fix 6a5212175 (makes the folder), test with 1 worker: a8e13cc489b4 complete
  (2,935 recorded vs plain 2,849, short 0%; selection S 2,597 -> 2, F 2,597 -> 35; as-is check equal). Driver back to 4
  workers 04:04Z (an interrupted c435 try wrote nothing; no duplicate units).

## 2026-12-24T04:14Z: check
- Cloud 04:14Z: dask 56/58, sympy 40/52 (04:06Z); sqlalchemy rerun 51 ENDs, no fault (r58 running); B1c datasette
  testmon reruns 30 exit 0 (D1 15, D2 15) + r0, no fault; cmp40 waiting (a) left 14). Load 26/23/24 (fillband), memory
  84 GiB available, disk 108 GiB free. Job-hours 220.09.
- PC: datasette B1 re-recording 13 cases done, all complete (short 0%), as-is checks equal; the 4 ERROR lines are the
  03:59Z ones. C: 12.06 GiB; pull 04:06Z, unpushed 0. Diagnosis helper running (to 06:55Z).

## 2026-12-24T04:44Z: check; sqlalchemy rerun done
- Cloud 04:44Z: sqlalchemy ValueRTS rerun DONE 04:41Z: 54 pairs, all rc 0 / exit 0; overload check on all its rows
  running (tmux lcsq, --since 2026-12-23T18:30Z). dask 56/58, sympy 40/52 (progress 04:06Z). B1c datasette testmon
  reruns 48 exit 0 (D1 24, D2 24) + r0, no fault. cmp40 waiting. Load 22/25/29, memory 87 GiB available, disk 106 GiB.
- PC: datasette B1 re-recording 51 of 52 done, all complete (short 0%), last one running. C: 12.05 GiB; pull 04:26Z,
  unpushed 0. Diagnosis helper running (to 06:55Z).

## 2026-12-24T04:46Z: B1c datasette testmon reruns done and checked
- Lanes D1/D2 DONE 04:44-04:45Z. All 55 datasette ranks (0-49, 53, 55, 59, 64, 66) have a tmcg rerun with exit 0; rows
  in results/b1c/datasette/tools-tmcg.jsonl (machine cloud). testmon check on every rerun DB against the plain run's
  tests: 0 missing on all 55, no testmon error. B1c datasette's testmon is complete. Lane reservations removed.

## 2026-12-24T04:58Z: sqlalchemy rerun record final; diagnosis done; file-ignore adjustment, controls again
- sqlalchemy ValueRTS rerun (54 pairs, done 04:41Z) overload check: rerun record (rerunrec, 56 rerun rows incl. the 2
  earlier): 8 clean, 48 kept with a second flag (rule 639fe8b22, no third run); kind B 25,109 tests (24,376 of them
  attached-schema), kind C 28; whole-file test_suite.py failure 34 of 56 (PC 10 of 52). dask 8: 6 clean, 2 kept;
  xarray 12 clean.
- PC datasette B1 re-recording: 52 of 52 done, all complete (short 0%).
- Diagnosis (helper, 03:57-04:57Z; diag1224/dxwrap.py 67090973e, tm_crashdiag.py 2b836c161; outputs ~/proviso-work/dx1224):
  sphinx (B1b/B3, v3.0-7.3): tests/test_quickstart.py renders sphinx/templates/quickstart/Makefile_t (no ".") ->
  testmon get_file IndexError at a batch write; plain pytest --testmon crashes the same; --ignore of the test file:
  every plain test recorded but that file's 10. pylint-4339 (2.8): unittest_lint.py fake_path sets sys.path to ints ->
  coverage TypeError at testmon's batch close; same with plain pytest --testmon; --ignore: all but that file's 51.
  loguru r43: tests/test_repr.py monkeypatches builtins.callable recursively -> pytest INTERNALERROR (RecursionError)
  after test 1,361 with or without testmon; the stored plain run is cut the same way (1,360 of 1,392): a project-test
  crash, not testmon's -> for the user. B1 dask 2 pairs: not reproduced (cause unknown; no testmon crash found).
- Adjustment (pygments kind, item 3): pipeline.py ad90ce2f9 testmon_ignore_files (opt-in; no project sets it in the
  pipeline config); tm_cwdguard_1224.py 6815bea18 sets it for sphinx (tests/test_quickstart.py) and pylint
  (tests/lint/unittest_lint.py) in its SWE re-recordings only. Controls again (control2 ->
  results/papercheck1224/tm_ignore_controls.json) started 04:57Z: datasette, sphinx-10021, pvlib. Re-recording of the
  170 sphinx/pylint cases only if they pass; then listed in TOOL_ADJUSTMENTS.md. dask's 2 stay flagged (rule 5).

## 2026-12-24T05:06Z: adjustment controls pass, listed, re-recording started; cmp40 started after a path fix
- Controls with the file-ignore (results/papercheck1224/tm_ignore_controls.json 867dda032): all pass. sphinx-10021
  1,753 recorded = all collected but test_quickstart.py's tests (plain 1,742: 1,732 recorded + the file's 10 always
  selected; no INTERNALERROR); pvlib 1,433 = 1,433, S/F selection identical; datasette complete.
- TOOL_ADJUSTMENTS.md b03fa50b2: the row (sphinx test_quickstart.py, pylint 2.8 unittest_lint.py, 24 Dec re-recordings).
- Re-recording of B1b sphinx 85, B3 sphinx 84, pylint-4339 started 05:03Z on the PC (tmux pc1224tm2, 4 workers,
  --only swe). B1 dask 2 not included (rule 5: flagged "testmon recording short"). loguru: for the user.
- cmp40: test pair loguru r0 (05:02-05:03Z, exit 0) first compared as "no 11-worker map": a wrong path in
  cmp40_compare.py (W/b1c-cmp40 instead of W/PROJECT/b1c-cmp40), fixed c750679f1 and deployed; verdict "map differs"
  (per-test funcs of 2 tests differ: test_pickling_file_handler_rotation[10:00], [rotation3]; tests, fixtures counts and
  S/F selections identical). cmp40wait restarted 05:04Z: lanes A (20 pairs, CPU 28) and B (19, CPU 29) started.

## 2026-12-24T05:13Z: user's decisions ~05:10Z (loguru, cmp40 reporting, sqlalchemy question)
- loguru: B1C_PREREG.md 80f6276f9 (dated): short testmon recordings kept as recorded, flagged "testmon recording
  short", no file-ignore (loguru's own test cuts the plain run too); r43 rerun row stands; 9 held reruns cancelled
  (tools_pertool.jsonl lines "cancelled"); results/b1c/loguru/testmon_short.json (cloud, comes back with the pull):
  11 rows, 1,249-1,250 recorded of 1,325-1,360 plain-run tests (5.7-8.2% short).
- cmp40: per-pair watcher (cloud /tmp/c40mon2.sh -> monitor): S/F identical or not; map differences classed
  time-based / random-input / other; a selection difference or an "other" map difference: list it and stop for the
  user. No tool comparison computed. loguru r0: S/F same; map: funcs of 2 tests (test_pickling_file_handler_rotation
  [10:00], [rotation3]) and the setup/teardown fixture record of tests/test_filesink_rotation.py: time-based (file
  rotation by clock time).
- sqlalchemy whole-file failure question: read-only helper started (lowest priority).

## 2026-12-24T05:14Z: check
- Cloud 05:14Z: tier 1 dask/sympy 7 pairs left (cmp40wait 05:04Z); cmp40 lanes A/B running (2 ENDs exit 0, no fault);
  tier 2: 64 exit 0; fillband stopped/requeued tier-4 packaging c0 at 05:04Z (load >40). Load 34/39/40; memory 60
  GiB available (above 15); disk 101 GiB free.
- PC: re-recording B1b sphinx 22 of 85 done, each short only by test_quickstart.py's 10-11 tests (0.57-0.60%, under
  1%; always selected), rc 1 (test failures), no INTERNALERROR; as-is check "not checkable" (SWE version carries its
  install date, as in the controls). B3 84 and pylint-4339 to do. The 4 ERROR lines are the 03:59Z ones. C: 12.05 GiB;
  pull 05:06Z, unpushed 0.

## 2026-12-24T05:21Z: two of my faults fixed (B3 folder; cmp40 source-clone race)
- PC: B3 sphinx cases errored at writing (05:17Z, the B3 path also wrote into a folder not yet made); my driver stopped
  (pid), fix d0a3f7cb5, restarted 05:18Z; interrupted and errored cases are redone (error lines kept).
- Cloud cmp40: datasette r2 (lane A, 05:13:29Z) wrote an error row ("reference is not a tree": empty clone) with job
  exit 0: lanes A and B started the project's first round pairs 2 s apart and both cloned W/datasette/b1c-cmp40/src;
  one got an empty clone. The lane counted exit 0 as done. Fixes: the round's source clones made ahead for all ten
  projects (pvlib, pylint, seaborn, sphinx, xarray, pygments, sqlalchemy, sqlglot cloned; datasette, loguru existed),
  serially; cloud/cmp40lane.sh 9e011138e: done = exit 0 and the newest round row ok; an error row gets its one retry
  (running lanes A/B keep the old script; their later pairs no longer race). datasette r2 retried as a2 on lane C
  (CPU 22) 05:21Z. The other cmp40 rows so far: ok (loguru 0, datasette 15, 0).

## 2026-12-24T05:23Z: cmp40 STOPPED for the user: an "other" map difference (datasette)
- Verdicts so far (S and F selections identical on every pair): loguru 0, 2, 4: funcs of 2 tests
  (test_pickling_file_handler_rotation[10:00], [rotation3]) + the setup/teardown record of test_filesink_rotation.py:
  time-based. datasette 0: funcs differ on 233 tests, datasette 15 on 205: OTHER: once-per-process functions
  (database.py:138, :993, app.py:719, :742, :1537, sql_functions.py:5, utils:416) attributed to the first test that
  triggers them in each worker process, which changes with the worker count (31 vs 11): not time-based, not
  random-input.
- Per the rule (user, 24 Dec ~05:10Z) the comparison is stopped for the user: lane scripts A, B, C (mine) killed
  between pairs 05:3xZ; the 3 running pairs (datasette r2 a2, loguru r1, pvlib r1) finish and keep their rows; lane CPU
  reservations removed when they end. 33 pairs not started. No tool comparison computed.

## 2026-12-24T05:25Z: cmp40 running pairs ended; job records missing (my stop)
- datasette r2 a2 (05:21-05:24Z), loguru r1 (05:22-05:24Z), pvlib r1 (05:21-05:25Z): rows status ok in
  tools-cmp40.jsonl, units ended without failure (journal: "Consumed ..." with no failed state), but no job record
  (results/cloud/jobs/b1ct-*-cmp40-*.json): killing my lane scripts also ended cjob.sh, which writes the record after
  the unit. Recorded here as the substitute; rows kept. Lane CPU reservations removed 05:25Z.
- cmp40 rows so far: 10 ok (datasette 0, 1, 2, 15; loguru 0, 1, 2, 4; pvlib 1) + datasette r2's first error row
  (kept, superseded by a2). 30 pairs not started. Stopped for the user.

## 2026-12-24T05:27Z: cmp40: a selection difference (datasette r1)
- datasette r1: "map and selection differ": S and F each select one test more at 11 workers
  (tests/test_api.py::test_sql_time_limit; 98 vs 99), none fewer; funcs differ on 249 tests (once-per-process
  functions as r0/r15). test_sql_time_limit exercises datasette's SQL time limit (a query interrupted after a time
  limit), so its recorded functions depend on timing.
- datasette r2: map differs, S/F same (13/14). loguru r1: time-based (as r0/2/4), S/F same. pvlib r1: identical.
- Totals of the 10 compared: identical 1 (pvlib 1); time-based only 4 (loguru 0, 1, 2, 4); other 4 (datasette 0, 1, 2,
  15); selection difference 1 (datasette 1, +1 test at 11 workers). Stopped for the user since 05:23Z.

## 2026-12-24T05:31Z: sqlalchemy whole-file failure: stored-data answer; a settings finding for the user
- Helper (read-only): within the 56 cloud reruns nothing stored separates the 34 failing from the 22 clean (all 11
  recording processes on CPUs 30,31; same file order, test_suite.py ~179th of 211-213; recording time, load,
  concurrent jobs alike; no error text kept: --tb=no). Across rounds the failure rises with processes per CPU: first
  cloud round 31 processes on 2 CPUs 55 of 56; reruns 11 on 2 CPUs 34 of 56; PC 4 on 6 CPUs 10 of 52 (different
  commits, machine, order: suggestive only). Likely mechanism from source: sqlalchemy's sqlite provision attaches one
  file pysqlite_test_schema.db in the tree root for every process, so concurrent recording processes share it.
- FINDING (checked on the PC rows): B1's PC maps of sqlalchemy (52 of 52) and xarray (50 of 50) were recorded with
  mem.record_processes = 4 (RESTART_PLAN: 1 worker, 4 recording processes, CPUs 0-5), not 11. The B1c rule "B1's
  value: 11" (PROVISO_WORKERS=11) therefore does not match B1 for these two projects; B1c's sqlalchemy and xarray
  reruns used 11. For the user; nothing changed.

## 2026-12-24T05:41Z: user's decision ~05:45Z: 11 processes kept; comparison resumed with an 11-against-11 control
- B1C_PREREG.md 3fdd47698 (dated; no tool comparison seen; the comparison pairs concern ValueRTS's own maps and
  selections only): sqlalchemy/xarray stay at 11 recording processes; facts table of recording processes and CPU sets
  for all benchmarks; 11-against-11 control for every pair with a selection or "other" map difference; per-project
  rule (31-worker rows stand if 11v31 selection differences <= 11v11 ones, else that project's remaining 31-worker
  ValueRTS rows rerun at 11); scoring waits.
- cmp40_compare.py b75795fec (--a-round/--b-round), cmp40lane.sh ce1226912 (CMP40_ROUND); tested on both settings
  (11v31 as before; 11v11 all "not run yet"). Round cmp40b source clones made ahead for all ten projects.
- 05:40Z: lanes A (CPU 28, 16 pairs) and B (CPU 29, 15 pairs): the 31 remaining pairs (round cmp40); lane D (CPU 22,
  round cmp40b): datasette 0, 1, 2, 15. All wait for a tier-3 unit (pylint r39 nrek) pinned to those CPUs.
- Watcher (cloud /tmp/c40mon2.sh) reports both comparisons per pair. Facts-table helper started (read only;
  results/RECORDING_PROCESSES.md).

## 2026-12-24T05:44Z: check
- Cloud 05:44Z: tier 1 a) dask 58/58 DONE (progress 05:25Z), sympy 47/52 (4 running); dask's overload check
  started (tmux lcds; previous output read first: dask 53 rows, r23/r60 kept with their second flag, sympy 36 clean).
  Tier 3 dask nrek on dask's CPU set. cmp40 lanes A/B and control lane D started their pairs 05:43Z. Tier 2: 64 exit 0.
  Load 28/32/39; memory 74 GiB available; disk 97 GiB free. Job-hours 234.35.
- PC: re-recording B1b sphinx 65/85, B3 37/84, pylint-4339 to do; datasette 52/52. C: 11.89 GiB (12,180 MiB):
  under the checklist's 12 GB, from the re-recordings' new databases (script pauses at 9.5 GiB); pulls continue
  (pause at 8 GiB). Pull 05:26Z, unpushed 0.

## 2026-12-24T05:51Z: recording-process facts table; xarray correction; duplicate standing rows
- results/RECORDING_PROCESSES.md 08dc47eff (helper, read only; checked: thnam02, one file). B1 PC: 4 processes per
  map for all projects but sympy (12, unit vo-sympy-main); xarray on CPU 9, sqlalchemy on CPUs 0-5 from rank 2, the
  rest not bound. B1b: 4 (sphinx 57 rows at 1 on CPUs 6-8; pytest 1 row at 1). B3: 4 (launcher default; CPU sets
  from timing_note_beside). Held-out: 4, CPUs 6,7,8,10,11. B1c: first round 31 processes; reruns and cmp40 11.
- Correction (B1C_PREREG.md 4465e659e): B1c xarray's 46 standing first-round rows were recorded at 31 processes on
  one CPU each (verified on the rows: 58 rows at 31, 12 at 11); my report to the user said 11. Covered by item 4's rule.
- For the user: several B1c ranks have two standing step-4 rows of the same commit, neither marked superseded
  (datasette 0, 1; loguru, pvlib, pylint, seaborn 0; pygments 0, 1; xarray 0, 1); which one scoring reads is not
  established.
- cmp40b datasette 0 (11 vs 11): S/F same; funcs differ on 183 tests (233 at 11 vs 31): the once-per-process
  difference also appears between two 11-worker recordings.

## 2026-12-24T05:57Z: datasette verdict under the declared rule: 31-worker rows stand
- Control lane D done 05:57Z (4 pairs, round cmp40b, exit 0, rows ok). datasette, all 4 comparison pairs:
  11v31: selection differences S 0/0/1/0, F 0/0/1/0 (r1: test_sql_time_limit, +1 at 11); funcs differ 233/249/192/205.
  11v11: selection differences S 0/1/0/0, F 0/1/0/0 (r1: test_sql_time_limit, in one 11-worker run only); funcs differ
  183/182/103/160. Why: test_sql_time_limit is time-based (SQL time limit); the map differences are once-per-process
  functions credited to the first test in each process: present at 11 vs 11 too.
- Rule (B1C_PREREG.md 3fdd47698 item 4): 11v31 selection differences (2 tests in all) are no larger than 11v11 (2):
  datasette's 31-worker rows STAND.

## 2026-12-24T06:01Z: pvlib verdict: 31-worker rows stand
- pvlib's 4 comparison pairs (0, 1, 3, 4): identical at 11 vs 31 (maps, fixtures, S and F selections). No selection
  difference, so no control needed; rule item 4: pvlib's 31-worker rows STAND.

## 2026-12-24T06:15Z: check; testmon re-recordings all done and committed; statistics helper started
- PC: re-recording done: B1 datasette 52/52, B1b sphinx 85/85 + pylint-4339, B3 sphinx 84/84; no error; all within
  1% of the plain run except pylint-4339 at 3.94% = its 51 ignored tests (always selected). Committed one file each
  (cd8a0887d, 3f2981d05, 1f3095ffe, ad11cd881, cb99c540f, 122c5528e), pushed. B1 dask 2 stay flagged (rule 5).
  Statistics helper started: every testmon figure old beside new (B1, B1b, B3), item 7, sensitivity without short
  pairs; new dated outputs only. C: 11.67 GiB (11,951 MiB), under 12: the new databases; nothing else writing.
- Cloud 06:14Z: tier 1: dask 58/58; dask overload check: 58 rows, r23/r60 kept with their second flag (already
  recorded), no new flag; sympy 47/52 checked clean; sympy 5 left. cmp40 lanes A (7 ENDs) / B (3), pygments running;
  no fault. Tier 2: 64. Load 44/47/45 (fillband), memory 86 GiB available, disk 94 GiB free.

## 2026-12-24T06:36Z: pygments: random-input map differences only
- pygments' 4 comparison pairs (0, 1, 2, 8; ranks 1, 2, 8 checked directly on the maps before the watcher reported
  them): map differences only in tests/test_basic_api.py::test_random_input[*] (75, 63, 61, 33 parametrisations;
  the test feeds random text to each lexer): random-input; no fixture difference. S/F selections identical on r0; the
  others follow from the watcher. If all 4 have identical selections, pygments' 31-worker rows stand (rule item 4).

## 2026-12-24T06:37Z: testmon statistics regenerated, old beside new: STOP item (contradicts the paper draft) - for the user
- stats_tmcg_20261224.py e1500bcf1, TESTMON_FIGURES_20261224.json ab5451647, .md f94c0c707 (checked: thnam02, one
  file each, no trailer, pushed). New dated outputs only; stats outputs untouched; no B1c row read.
- With complete recordings testmon is cheaper: B1b A2 share median 37.1 -> 24.7% (ValueRTS 27.6%), ValueRTS now
  significantly dearer (Holm 0.001); B3 A2 share 24.9 -> 12.3% (ValueRTS 22.2%), Holm 8.8e-10; end-to-end likewise.
  H2 B1 p 0.00013 -> 0.058 (no longer significant); H2 B3 p 0.611 -> 0.014 (ValueRTS dearer). Safety: testmon a little
  less complete: A1 B1 visible 104 -> 103 of 116 (Holm 0.113 -> 0.051); B3 264 -> 260 of 322; B3 sphinx 74 -> 70.
- 5 cases changed complete -> incomplete for testmon (B1 datasette 9bce2eec; B3 sphinx 10673, 11445, 11510, 11544:
  test_versioning.py, test_setup_command.py misses) - not yet checked whether they reflect testmon's behaviour.
- Sensitivity (item 6): only B1 dask's 2 pairs remain short >1% (pylint-4339 3.9% = ignored file); conclusions same
  with or without them. Not regenerated: report-all.md, V26_RESULTS.md, STATS.md, classic.md etc.
- Under the night-watch stop rule (a result contradicting the paper draft) reported to the user; nothing else acted on.

## 2026-12-24T06:41Z: cmp40: pygments r1 random-input; pylint r4 "other" (test-set difference), control started
- pygments r1: S/F same; funcs differ only on test_random_input[*] (63; random-input).
- pylint r4: S/F same; tests 2,004 (31) vs 1,963 (11): 11 renamed test ids on each side (ids contain the tree path,
  which differs between rounds) and 41 tests only in the 31-worker map (test_check_parallel.py 31, benchmark *_j2 5,
  unittest_lint test_multiprocessing and similar 5): parallel/multiprocessing tests absent from the 11-worker map
  recorded on one CPU; cause not established (no skip in the test files; the tree is removed). funcs differ on 3
  (2 functional used_before_assignment cases, test_pylint_run_dont_crash_with_cgroupv2[max 100000]). Classed "other":
  11-against-11 control started (lane D, CPU 22, round cmp40b; waits for a tier-3 unit on that CPU).

## 2026-12-24T06:44Z: check 06:44Z: no failure
- Cloud: 19 cj units running, none failed; tmux sessions as before. cmp40 lane A 10 ok (pylint r1 running), B 6 ok
  (pylint r0), D control pylint r4 cmp40b started 06:42Z; no FAULT. sympy 47/52 (progress file 06:05Z). Load 34/36/41,
  memory 69 GiB available, disk 92 GiB free.
- PC: b1c_pull 06:25Z committed, unpushed 0; C: 11.66 GiB (unchanged; nothing writing). Monitors re-armed.
- Waiting for the user: testmon figures (stop item: contradict the paper draft); duplicate B1c step-4 rows.

## 2026-12-24T07:14Z: check 07:14Z; pylint r4 11v11 control; queued control fixed
- pylint r4 control (cmp40b, exit 0, 06:46Z): 11 vs 11: S 50/50, F 51/51, no selection difference; tests differ only
  by the 11 path-named ids on each side; funcs differ on 30. The 41 parallel tests (test_check_parallel etc.) are
  absent from both 11-worker maps on one CPU: a recording-setting effect on the map, not run-to-run noise; no
  selection difference at either setting.
- My queued control for pylint r0 (tmux cmp40D2) never started: its wait matched its own session name (tmux prefix
  match). Killed (my session), started directly 07:14Z (lane D, CPU 22, waits for a tier-3 unit).
- Cloud: 20 cj units running, none failed; sympy 51 ranks with ok rows (units r49, r52, r55 running); cmp40 lane A 14
  ok (sphinx), B 11 ok (sqlalchemy); no FAULT. Load 41, memory 75 GiB available, disk 85 GiB free.
- PC: b1c_pull 07:05Z, 43 files, unpushed 0. C: 11.22 GiB (11,494 MiB; pulled results); under 12.

## 2026-12-24T07:43Z: cmp40: missed reports (stale watchers); pylint r1/r8, sqlalchemy r12/r20 selection differences; controls
- My comparison watcher's remote loop outlived each expired monitor: 4 copies ran on the cloud (05:41-07:11Z) and
  marked pairs seen, so 07:11-07:41Z reported nothing. Stopped all 4 (mine, by pid after checking the command); the
  watcher now stops earlier copies when it starts.
- Reported now: seaborn 0, 2, 4 identical (all 4 seaborn pairs identical); sphinx 1, 4 identical; sphinx 0, 12: S/F
  same, funcs differ only on test_build_linkcheck.py::test_requests_timeout (time-based).
- pylint r1: S 1,141 (31) vs 1,132 (11): 17 only at 31 (benchmark *_j2, unittest_lint test_multiprocessing,
  test_check_parallel: parallel tests absent from the 11-worker map), 8 only at 11 (the path-named ids, renamed);
  F 18/9 likewise. pylint r8: S/F 3 only at 31 (test_check_parallel test_cyclic_import_parallel*). Class: other
  (worker setting: parallel tests unrecorded at 11 on one CPU).
- sqlalchemy r12: S/F 40 only at 31 (always-selected at 31: ComputedColumnTest, KeyTargetingTest
  test_adapt_result_columns: failed in the 31-worker recording); funcs differ on 607. sqlalchemy r20: 31-worker map
  826 tests fewer, 1,629 selected only at 31 (test_suite.py always-selected: whole-file failure in the recording), 25
  only at 11 (test_immediate_load.py: tests absent from the 31-worker map). Class: failed in recording.
- Controls queued 07:43Z, lane D CPU 22, round cmp40b: pylint 1, 8, sqlalchemy 12, 20.

## 2026-12-24T07:43Z: verdicts under rule item 4 (B1C_PREREG 3fdd47698): 31-worker rows stand for six projects
- No selection difference at 11 vs 31 on any comparison pair, so the rule's condition holds (0 <= 11v11):
  pvlib (0,1,3,4), seaborn (0,1,2,4), sphinx (0,1,4,12), loguru (0,1,2,4; map: time-based), pygments (0,1,2,8; map:
  random-input), plus datasette by its controls. pylint and sqlalchemy wait for their controls; the other projects'
  pairs are still running.

## 2026-12-24T07:44Z: check 07:44Z: no failure
- Cloud: 18 cj units running, none failed. sympy 51 ranks with ok rows; r55 (last tier-1 unit) running. cmp40 lane A
  16 ok, B 12 ok (sqlalchemy r1, r0 running); lane D control pylint r1 running; one watcher process. No FAULT.
  Load 43/46/43, memory 47 GiB available, disk 77 GiB free (was 92 at 06:44Z: sqlalchemy recordings; warn at 40).
- PC: b1c_pull 07:25Z, unpushed 0; C: 11.22 GiB (unchanged). Monitors armed.

## 2026-12-24T07:55Z: user's decisions of ~07:50Z; row-reading rule declared; comparison rows marked
- User: (1) check testmon's 5 newly missed cases (helper, read only, started); (2) sanity check of the new rows (same
  helper); (3) the B1c row-reading rule, declared in B1C_PREREG.md b5b00d96a (first-round step-4 row unless
  superseded, then the rerun row; cmp40/cmp40b never scored); (4) once (1) is clean, regenerate STATS.md, classic.md,
  report-all.md, V26_RESULTS.md and the by-kind split, old files kept under dated names; (5) B1c scoring waits.
- Checked: after tools_superseded.jsonl only dask has two standing tools.jsonl rows per rank (5 ranks, resolved per
  tool by tools_pertool.jsonl). The earlier helper's list of duplicate ranks did not apply tools_superseded.jsonl:
  corrected.
- A "not scored" marker line (no rank field, so the lanes' and the comparison's readers skip it) appended at 07:57Z to
  the 10 comparison row files on the cloud; sqlglot, xarray (cmp40) and sqlalchemy (cmp40b) get theirs when their
  files are created.

## 2026-12-24T08:01Z: items 1-2 clean; item 4 started
- Item 1 (helper, read only; checked on its raw output): the 5 newly missed testmon cases are testmon's own
  selection. Each missed test had only a placeholder record in the old database (duration NULL, one fsha-NULL file
  entry: listed at collection, never filled, so selected as changed); in the new database it is recorded with
  dependencies, none changed. datasette 9bce2eec: test_registry_matches_the_expected_names reads module-level values
  built at import (import-time blind spot). B3 sphinx 10673, 11445, 11510, 11544: test_versioning.py's module fixture
  coverage goes to its first test (test_get_ratio, selected); test_setup_command.py runs setup.py in a subprocess.
  test_quickstart.py ignore and cwdguard ruled out (no references; 0 restores in those sphinx recordings). Same tree
  as the old recordings (fsha equal). Side note: the old datasette 9bce2eec database has 13 files fingerprinted
  from a tree matching neither parent nor commit: unexplained, no effect on the verdict.
- Item 2: 5 sphinx + 5 datasette: entries vs plain run match each case's database_check; quickstart tests counted
  as selected (via testmon_always_added) and in the time share (0.08-0.27% of suite time); recomputed = row.
- Item 4: regeneration helper started (dated copies first; non-testmon figures must stay identical).

## 2026-12-24T08:04Z: pylint FAILS the rule (item 4, B1C_PREREG 3fdd47698): stopped for the user
- pylint's 4 comparison pairs, selection differences with path-renamed test ids counted as the same test:
  11 vs 31: r0 0, r4 0, r8 S 3 / F 3 (test_check_parallel test_cyclic_import_parallel*: only at 31), r1 S 16 / F 17
  (9 only at 31: benchmark *_j2, unittest_lint test_multiprocessing[1,2], test_custom_should_analyze_file,
  test_self test_jobs_score, test_similar test_duplicate_code_parallel; 7 / 8 only at 11:
  test_lint_module_output_update test_update_of_functional_output[*]). Total S 19, F 20.
  11 vs 11 (controls r0, r1, r4, r8, all exit 0): 0 in S and F.
- Why: the parallel / multiprocessing tests are not recorded in the 11-worker maps (each recorded on one CPU), so a
  31-worker map holds dependencies the 11-worker map lacks: a recording-setting effect. The 7 output-update tests:
  cause not established (class: other).
- Rule: 11v31 differences larger than 11v11 -> pylint's remaining 31-worker ValueRTS rows are rerun at 11 (one rerun)
  before scoring. Per the user's instruction, not started: waiting for the user.
- Not-scored marker added to results/b1c/sqlglot/tools-cmp40.jsonl. sqlglot r9, r13: identical.

## 2026-12-24T08:12Z: item 4: by-kind split regenerated; STATS.md and classic.md held for the user
- regen_tmcg_20261224.py bb28f5d81 (wrapper; writes to /dev/shm; modes old/new). Checked: thnam02, one file each,
  no trailer, pushed.
- By-kind split: old copies IMPORT_TIME_SPLIT.pre-tmcg-20261224.md 4c5a6463d, import_time_split.pre-tmcg-20261224.json
  d2295ce43; regenerated IMPORT_TIME_SPLIT.md 45ea4baa7, import_time_split.json d34c5e9d8. Old mode reproduces the
  committed files; only testmon cells change (testmon misses 20 -> 21).
- STATS.md held: the substitution changes testmon figures only (plus Holm p of families with testmon), but the
  generator no longer reproduces section X1 (ValueRTS e2e: explore_e2e.json predates the 18 Dec pylint re-score;
  pylint median 24.5 -> 23.9%). classic.md held: last written 17 Dec, the generator now also changes non-testmon
  figures (B1b 177 -> 184 rows incl. sympy 25; NameRTS 1212 -> 1214; pylint re-score). Both wait for the user.
- V26_RESULTS.md and report-all.md: no testmon content fed by the re-recorded rows; left as they are.

## 2026-12-24T08:14Z: check 08:14Z; sympy tier 1 complete; overload check started
- Cloud: 18 cj units running, none failed. sympy: all 52 ranks have ok rows (tier 1 ValueRTS + testmon done for dask
  and sympy); overload check rerun started 08:15Z (tmux lcds, /tmp/lcds2.sh, read only). cmp40 lane A 19 ok, B 15 ok
  (xarray r12, r2 running); D: sqlalchemy r12 control running, r20 next, then queued r0, r1. No FAULT.
  Load 48/47/45, memory 45 GiB available, disk 72 GiB free (warn at 40).
- Watcher: one extra copy (07:43Z) was still running; stopped (mine). /tmp/c40mon2.sh now exits when its ssh
  session ends (replaced atomically).
- PC: b1c_pull 08:04Z, unpushed 0; C: 11.20 GiB.
- Waiting for the user: pylint rerun at 11 (rule fails); STATS.md / classic.md catch-up choice.

## 2026-12-24T08:45Z: user's decisions of ~08:40Z and ~08:50Z; statistics regenerated; pylint reruns; sqlalchemy comparison stopped
- STATS.md, classic.md regenerated in full (helper; checked: thnam02, one file each, no trailer, pushed): dated copies
  b2804c8e6, 77dd13bc2, 131ee173e, f32a267ca, c0429c11a, 3b2a88a63; regenerated 52d8d9a69 (STATS.md), 3137c2610,
  c4efacf77, d200b9f91, 8b3e17dd9 (classic.md), e6cb06bc0. Top lines: V26_RESULTS.md 0dd745a71, report-all.md
  0295bc9d7. Moves sent to the user in 4 groups (testmon; pylint re-score; later B1b rows; other = 17 Dec dask NameRTS
  keywords and the dask 267272 rerun, which classic.md predated).
- sqlalchemy: no standing 31-worker ValueRTS row (56 rows at 11), so the comparison cannot change a row: rank 0's
  running control finishes, rank 1's control cancelled (waiter c40Dq2 removed, mine). Descriptive only: 11 vs 11
  selection differences 1,635 (ranks 12, 20) against 11 vs 31 1,694: test_suite.py's whole-file set-up failure occurs
  at random. Standing 31-worker ValueRTS rows elsewhere: datasette 8, loguru 53, pvlib 55, pygments 57, pylint 40,
  seaborn 51, sphinx 37, sqlglot 57, xarray 44, sympy 4 (not in the comparison); dask none.
- My error: `b1ct_sched.py --help` started a second scheduler (it takes no options) 08:40:33Z; stopped ~08:53Z by pid
  (mine). It started b1ct-sympy-r21/r22/r23-nrek (each once, no duplicate unit; 16 running, cap 16); nothing else.
- pylint rerun (user's go): 40 map folders of the standing 31-worker rows copied to
  kept/pylint-step4-31w-20261224 (1.9 GB; the rerun deletes them). Rank 0 queued first as the test pair (pertool.json
  ""; tools_pertool.jsonl line superseding its ValueRTS entry); ranks 1-39 follow once its row is checked.

## 2026-12-24T08:47Z: check 08:46Z
- Correction: the stray scheduler was stopped at ~08:44Z (not ~08:53Z as written above).
- Overload check (tmux lcds, done 08:18Z): dask 58 rows, r23 and r60 kept with their second flag (as recorded);
  sympy: all 53 cloud rows checked, none flagged (the 9 rows not checked are PC rows of 22-23 Dec, superseded,
  machine changed). Tier 1 dask and sympy: complete and checked.
- Cloud: no failed unit; running: 13 sympy nrek (tier 3), 2 xarray cmp40 (lanes A, B: r1, r0), 1 sqlalchemy cmp40b
  (r0 control), 1 held-out boto3 isolation. pylint r0 rerun queued, waits for a free slot (cap 16 full). Load 44,
  memory 76 GiB available, disk 67 GiB free (warn at 40).
- PC: b1c_pull 08:44Z, unpushed 0. C: 10.13 GiB (10,371 MiB), under 12 GB and falling with each pull (statistics
  work and pulls); nothing large is being written. If it reaches 9.5 GiB the pulls are the next to watch.

## 2026-12-24T08:51Z: pylint r0 rerun started; sqlalchemy r0 control done (descriptive)
- b1ct-pylint-r0-a3 started 08:49:22Z by the scheduler: B1C_TOOLS empty (ValueRTS only), PROVISO_WORKERS=11, CPUs
  20-23,30,31 (6 CPUs; 28, 29 still reserved by comparison lanes A, B), like pylint's earlier 11-process reruns
  (20-23,28-31 or 20-23,28-29).
- sqlalchemy r0 control (cmp40b, exit 0, 08:49Z): 11 vs 11 S/F 39 only in the first recording (failed in it), against
  7 at 11 vs 31. Descriptive only (no standing 31-worker sqlalchemy row). Lane D done; its CPU reservation released.

## 2026-12-24T08:52Z: pylint r0 test pair checked; ranks 1-39 queued
- b1ct-pylint-r0-a3: exit 0, row ok, tools_on [] (ValueRTS only), 11 record processes, CPUs 20-23,30,31, recorded anew
  (record 122 s, peak 873 MB; map content differs from the kept 31-worker one; same 2,006 tests, parallel tests
  recorded on 6 CPUs).
- Ranks 1-39 queued the same way (pertool.json "", tools_pertool.jsonl superseding each first-round ValueRTS entry);
  the scheduler runs pylint one at a time (~2.5 min each). Overload check on the 40 new rows when done.

## 2026-12-24T09:04Z: user's request ~09:05Z: paper numbers file; sympy's 4 31-worker rows rerun at 11
- PAPER_NUMBERS_20261224.md (+ json): helper started (stored data only, no B1c; script committed first).
- B1C_PREREG.md 7bd2e0ecd (dated): pylint rerun (rule fails), sympy's 4 rows rerun, sqlalchemy stopped/descriptive.
- sympy ranks 0, 1, 4, 5 (31 processes, 23 Dec 11:29-11:30Z): map folders kept in kept/sympy-step4-31w-20261224
  (886 MB); their tier-3 runs ended by 08:41Z (nothing reads the folders now); queued ValueRTS only via pertool.json,
  tools_pertool.jsonl (new file) supersedes each first-round ValueRTS entry; testmon entries stand.
- Comparison: xarray r1, r2, r12: S/F identical (map differences: funcs on a few dask/zarr backend tests).

## 2026-12-24T09:08Z: STOP ITEM: C: full (0 bytes free) - Windows side, for the user
- C: 0 bytes free at ~09:07Z (16:07 local). The WSL disk file has not grown since 08:46Z (334 GiB), so the drop from
  12 GB is on the Windows side; among recent writes: the Claude app's VM bundle
  (AppData\Local\Claude-Data\...\vm_bundles\claudevm.bundle\rootfs.vhdx, 7.2 GB). Nothing on Windows touched.
- Paper-numbers helper stopped before writing anything (nothing committed). PC loops left running (they write inside
  the existing WSL disk); git fsck clean. Cloud unaffected (pylint and sympy reruns, comparison table continue).

## 2026-12-24T09:14Z: check 09:14Z; C: still full; comparison complete
- C: 0 bytes free. VALORANT uninstall (user's go, game only): Riot's uninstaller started 09:09Z, its window opened;
  the user interrupted my look at the window; the game folder is still there (33.1 GB) and nothing more was done.
- Cloud: no failed unit; 19 running. pylint reruns: r0-r7 done, r8 running (one at a time, ~2.5 min); sympy r0,1,4,5
  queued. Load 28, memory 66 GiB available, disk 63 GiB free.
- 40-pair comparison complete (lanes A, B, D: 0 FAULT; one error row datasette r2 05:13Z = the clone race, redone ok).
  Not-scored markers on all 12 comparison row files (xarray cmp40, sqlalchemy cmp40b added 09:10Z).
- PC: loops up (31 tmux sessions), git clean against origin.

## 2026-12-24T09:15Z: comparison verdict table sent; VALORANT: the user confirms it
- Verdicts (rule item 4): stand: datasette, loguru, pvlib, pygments, seaborn, sphinx, sqlglot, xarray; rerun at 11:
  pylint (19/20 vs 0/0; running); sqlalchemy: no verdict (no standing 31-worker row; descriptive). sympy's 4 rows
  rerun at the user's request; dask none.
- VALORANT: the user confirms the uninstall in the Riot Client; nothing more done by this session on Windows.

## 2026-12-24T09:16Z: C: freed by the user
- The user uninstalled VALORANT: C: 37.4 GB free (09:25Z). Paper-numbers helper resumed (stops if C: < 15 GB).

## 2026-12-24T09:34Z: timing block running; paper numbers held
- The papercheck1224_e2e waiter (tmux pc1224e2ewait) started its full 608-item timed run at 09:21Z, once C: had
  room (unit pc1224-timing-e2e-run-*, ~30 s per item, ~5-6 h, to ~15:00Z). The paper-numbers helper ran its script
  ~09:23-09:25Z, inside the block's settling phase, then stopped it; held until the block ends (timing blocks quiet).
  Script written, not committed yet.

## 2026-12-24T09:40Z: sympy tier-1 reruns behind NameRTS; scheduler fix adaeabe18
- sympy ranks 0,1,4,5 (ValueRTS at 11, tier 1) had not started since 08:4xZ: 15 moved-project NameRTS runs (tier 3)
  held every moved place, and the later-round loop refilled each ending one without the moved-place check.
- Fix (harness, research/ only): cloud/b1ct_sched.py adaeabe18 - no moved project's later-round run starts while a
  moved project's step-4 pair waits. Loaded first (copy imported on the cloud: sympy todo [0,1,4,5], moved_room None).
- Scheduler restarted 09:38-09:39Z (pid 249066 -> 3615255; first send-keys missed the pane, ~1.5 min without a
  scheduler; adopted 14 runs; nothing killed). Before the stop the old process had started sympy r0-a3 (09:38:03Z).
- Paper numbers: held for the timing block (to ~15:00Z) pending the user's choice; script written, not committed.

## 2026-12-24T09:44Z: check 09:44Z
- Cloud: no failed unit; 15 running. Scheduler 3615255 up. Tier 1: pylint 20/40 ok (r20 running), sympy r0 and r1
  running (r1 started 09:41Z after the fix), r4 and r5 queued. Load 28, 88 GiB available, disk 59 GiB free.
- PC: 31 tmux sessions; timing block pc1224-timing-e2e-run running (item 31 of 608 at 09:44Z), kept quiet;
  C: 38 GB free; git clean against origin.

## 2026-12-24T10:14Z: check 10:14Z
- Cloud: no failed unit; 17 running; scheduler 3615255 up. Tier 1: pylint 30/40 ok (r31 running), sympy r0, r1, r4
  done, r5 running; 0 error rows. Load 28, 81 GiB available, disk 57 GiB free.
- PC: 31 tmux sessions; timing block at item 224 of 608, kept quiet; C: 38 GB free; git clean against origin.

## 2026-12-24T13:06Z: held lines (PC quiet 10:30-13:05Z), timing block ended
- 10:38Z tier 1 complete: pylint 40/40 and sympy 4/4 ValueRTS reruns at 11, exit 0, ok, ValueRTS only, workers 11;
  overload check (b1c_loadcheck check, since 08:40Z) on all 44: none flagged, all checkable.
- Checks 10:44, 11:14, 11:44, 12:14, 12:44Z: no failed unit; scheduler 3615255 up.
- 12:44Z cloud disk 37 GB (< 40): compressed 184 finished NameRTS logs (gzip; b3-sympy__sympy, b1b-sympy__sympy and
  xarray nr-logs, last written 22 Dec) and removed 13,493 /tmp/tmp* entries of the cloud user older than 24 h;
  66 GB free at 12:58Z. No row file, map or testmon database touched (list: ~/cloud-logs/disk-1224.log).
- User's go for B1c scoring (~12:05Z): once, after the block; freeze + stop check, scoring script committed first.
  Dry run (cloud, /tmp): 657 pairs, stop check passes; scripts not committed. Open question to the user: testmon
  rows whose short status cannot be checked (database gone), and datasette ranks 5/6 (two tmcg rows each).
- Timing block E20261224T092109Z ended 13:05Z: 608/608 items, exit 0 both steps, 608/608 selections equal to Track F's
  v2.6.2; other units seen: none. Waiter committed rows 757192e47, blocks 3f5abaa37, test dcb243dc3,
  trackf_e2e_final.json 78ae271bb, TRACKF_E2E_FINAL.md cafed5f41, pushed.

## 2026-12-24T13:17Z: check 13:14Z; later rounds for sqlalchemy and xarray (scheduler fix b8029d537)
- Cloud 13:14Z: no failed unit; only 10 running (pylint nrek 1, held-out NameRTS isolation 9); 66 GB free.
- Found: sqlalchemy's and xarray's later rounds (tier 2 "more": order-in-file and pytest-impacted; tier 3 "nrek") had
  never started. Their ValueRTS reruns ran outside the scheduler (cloud/vrlane.sh) and stay in b1ct.rerun_hold.json, so
  the scheduler counted them as pairs still to launch (sqlalchemy 56, xarray 12) and kept the later rounds closed.
- Fix (harness, research/ only): cloud/b1ct_sched.py b8029d537 - held ranks with a ValueRTS-only ok row get their later
  rounds after that row; held ranks no longer keep the later rounds closed. Loaded first: other ten projects' queues
  unchanged (pylint nrek 26 left), sqlalchemy and xarray 56 each per round. Scheduler restarted ~13:16Z (pid 3615255 ->
  382229, nothing killed); xarray "more" runs started at once.
- Freeze/score: waiting for the user's answer (93 testmon rows with unknown short status; datasette ranks 5/6).

## 2026-12-24T13:44Z: check 13:44Z
- Cloud: no failed unit; 13 running: xarray "more" 8 (the long-run limit of 8, one core each), pylint nrek 1,
  held-out NameRTS isolation 4. xarray "more" rows since the fix: 144, 0 errors. sqlalchemy waits for a long place.
  Load 16, 79 GiB available, disk 64 GB. Nothing else cleared is queued.
- PC: 30 tmux sessions (pc1224e2ewait ended with its block), C: 38 GB, git clean. Freeze/score wait for the user.

## 2026-12-24T14:15Z: check 14:14Z; later rounds in tier order (scheduler fix 80ef04da1)
- Cloud: no failed unit; 13 running. xarray "more" finished (168 rows, 0 errors); xarray nrek (tier 3) then took all 8
  long places while sqlalchemy's "more" (tier 2) waited: the later-round loop took projects in list order.
- Fix: cloud/b1ct_sched.py 80ef04da1 - tier 2 ("more") before tier 3 ("nrek") across projects. Loaded first (queues:
  sqlalchemy more 56 / nrek 56, xarray nrek 56, pylint nrek 18). Scheduler restarted 14:14Z (382229 -> 679136,
  adopted 9 runs, nothing killed); sqlalchemy's "more" pairs take long places as xarray's nrek runs end.
- Load 18, 58 GiB available, disk 59 GB; PC C: 38 GB, git clean. Freeze/score wait for the user.

## 2026-12-24T14:44Z: check 14:44Z
- Cloud: no failed unit; 12 running: sqlalchemy "more" 8 (tier 2, after the 14:14Z fix; 45 rows, 0 errors so far),
  pylint nrek, held-out NameRTS isolation 4. Load 19, 80 GiB available, disk 59 GB.
- B1C_PREREG.md 6d43fe4a1 (user ~14:50Z): unknown testmon short status reported two ways; duplicates of one
  adjustment: earliest complete scored. Freeze/score scripts being updated; nothing run for scoring yet.
- PC: 30 tmux sessions, C: 38 GB, git clean.

## 2026-12-24T15:14Z: check 15:14Z
- Cloud: no failed unit; 12 running: sqlalchemy "more" 4 (156 rows, 0 errors; last pairs queued), xarray nrek 3
  (taking long places as sqlalchemy's tier-2 runs end), pylint nrek 1, held-out NameRTS isolation 4.
  Load 18, 76 GiB available, disk 55 GB. PC: C: 38 GB, git clean. Freeze/score scripts still being updated.

## 2026-12-24T15:54Z: B1c scored once
- Scripts committed first: b1c_freeze_20261224.py b772820bb, b1c_score_20261224.py 765e94904.
- --mark 15:40Z: datasette tools-tmcg.jsonl ranks 5, 6 earlier rows (03:22Z) marked "duplicate, not scored"
  (completeness not shown from stored evidence; later rows scored, 2408 entries, 0 of 2366 plain tests missing);
  committed 790ca60bc. Freeze 15:43-15:50Z: stop check passes (657 pairs, 0 missing, 0 unsettled, 0 unmarked);
  freeze_20261224.json 3928032c3, FREEZE_20261224.md a1bc077d9.
- selftest 45/45, check exit 0; run once 15:53:46Z: score_20261224.json d1b393a20, SCORE_20261224.md 977073257.
- H1 (visible): ValueRTS 173/177, testmon 161/177; only ValueRTS 15, only testmon 3; McNemar p 0.0075, Holm 0.0151.
- H2: ValueRTS median 38.2% / testmon 37.7%; lower/equal/higher 142/12/201; Wilcoxon p 0.0214, Holm 0.0214:
  significant in the direction opposite to H2 (ValueRTS's share higher on the import-time pairs). STOP ITEM
  (result contradicting the paper draft's B1 claim): reported to the user; nothing changed.

## 2026-12-24T16:02Z: PAPER_NUMBERS_20261224 written and sent
- Script 214c9ae66 (committed before running), json 22e2612ef, md c70d9cc67; stored data only, no B1c row; runs at
  nice 19 after the timing block (13:05Z); the helper's 09:23-09:25Z dev run fell in the block's settling phase,
  before the first timed item (09:26:48Z).
- Moves over 0.5 pp against PAPER_CHECKS.md of 20 Dec are testmon's re-recordings (the same figures as
  TESTMON_FIGURES_20261224.md f94c0c707, e.g. A2 B3 testmon median 24.9 -> 12.3%). A2 ValueRTS vs testmon now has
  ValueRTS's share significantly higher on B1b and B3 (B3 p 1e-11) and on B1 before Holm (p 0.028); with B1c's H2
  (ValueRTS higher, p 0.021) this contradicts the draft's share claim: STOP ITEM, reported to the user, nothing changed.
- Track F e2e: ValueRTS v2.6.2 first after recording 23.6 / 38.0%, 98 over 100%; testmon recomputed 20.0 / 39.4%,
  56 over 100% (selection times still from the old databases); ValueRTS faster on 297, slower on 311.

## 2026-12-24T16:14Z: check 16:14Z
- Cloud: no failed unit; 12 running: xarray nrek 8 (long places), held-out NameRTS isolation 4; pylint nrek at r39.
  sqlalchemy "more" finished (168 rows, 0 errors); its nrek follows xarray's. Load 17, 37 GiB available, disk 49 GB.
- PC: 30 tmux sessions, C: 38 GB, git clean.

## 2026-12-24T16:44Z: check 16:44Z
- Cloud: no failed unit; 12 running: xarray nrek 8, held-out NameRTS isolation 4. Load 47 (1 min) / 29 (5 min):
  a short peak, not 5 minutes above 40, nothing stopped. 98 GiB available, disk 47 GB. PC: C: 38 GB, git clean.

## 2026-12-24T17:14Z: check 17:14Z
- Cloud: no failed unit; 12 running: xarray nrek 8 (r38 reached), held-out NameRTS isolation 4. Load 17,
  84 GiB available, disk 46 GB. PC: C: 38 GB, git clean.

## 2026-12-24T17:44Z: check 17:44Z
- Cloud: no failed unit; 12 running: xarray nrek 8 (r46 reached), held-out NameRTS isolation 4. Load 16,
  62 GiB available, disk 44 GB. PC: C: 38 GB, git clean.

## 2026-12-24T18:14Z: check 18:14Z
- Cloud: no failed unit; 12 running: xarray nrek 8 (r77 reached), held-out NameRTS isolation 4. Load 50 (1 min) /
  26 (5 min): a short peak again, nothing stopped. 91 GiB available, disk 42 GB (watch armed for < 40).
- PC: C: 38 GB, git clean.

## 2026-12-24T18:21Z: user's order (~18:20Z): cloud wind-down
- sqlalchemy's NameRTS round is not run: "NameRTS not run (cost)". b1ct_sched.py 56fa62a9d: projects in
  ~/cloud-queue/b1ct.nrek_skip get no nrek run; file holds "sqlalchemy". Loaded and checked on the cloud first;
  scheduler restarted 18:19Z (pid 1515319, adopted 8 xarray nrek runs); no sqlalchemy nrek run had started (0 in log).
- Held-out NameRTS isolation: running chunks finish, no new ones. networkx (c2 running) and packaging (c3 running)
  have no chunk left to launch. urllib3: c0 done, c1 and c2 running, c3 not started; its launcher loop
  (nriso_cloud.sh heldout urllib3, pid 271726, started by this session) stopped 18:2xZ so c3 never starts; c1/c2
  carry on under their own runjob shells. urllib3's merge (heldout-urllib3.json + job record) is done by hand
  when c1/c2 end. urllib3 c3's 13 pairs: "isolation not run (cost)".

## 2026-12-24T18:37Z: user's order of ~18:50Z: ablation before the rest of the order-in-file replay
- v262_jobs.sh's loop (pid 3364102, this session's) stopped with SIGKILL during b1 sympy (pair 34/50); sympy's process
  (2032894) runs on to its end. Status at the stop: order-in-file B1 7 of 12 done (pvlib pygments loguru datasette
  sqlglot pylint seaborn), sympy running; rows not yet committed; ablation and always-run breakdown not started.
- lanes/v262_jobs2.sh 906009a0d (tmux v262jobs2, started 18:36Z): waits for sympy's process, deletes its trees, stops
  the old loop's watcher (3364105) as the trap would; commits the 8 projects' order-in-file rows one commit each; runs
  abl262.py on all 12 B1 projects, B1b and B3 (each part committed when it ends), abl262.py write; then waits for
  ~/proviso-work/v2/overnight/v262.resume (made after the ablation table is sent); then the rest of the replay,
  committed after each project. The datasette testmon timing block (helper, tmux pc1224-timing-*) comes first: both
  scripts' gate waits per item while it runs.
- Ablation summary table (user's item 3: per variant, B1 commit-scenarios with a missed failing test, B1b and B3 cases
  with one, mean share of test time; all 12 projects; old beside, differences listed): written from the records after
  the ablation. Old figures: the stored v2.5.1 ablation has B1 only (11 projects, no sympy); B1b and B3 have none.

## 2026-12-24T18:44Z: check 18:44Z
- Cloud: no failed unit; 7 running: xarray nrek 4 (last ones, r80 the latest start), held-out isolation 3 (one
  chunk ended). No sqlalchemy nrek started. Load 8, 103 GiB available, disk 42 GB.
- PC: datasette testmon timing block running (pc1224-timing-tmds); v262 replay waits at its gate; C: 38 GB.

## 2026-12-24T19:14Z: check 19:14Z
- Cloud: xarray's NameRTS round finished (56 of 56; last run r80 ended 19:13:54Z); sqlalchemy nrek 0 ("NameRTS not
  run (cost)"), none started. B1c later rounds done except that. 3 held-out isolation chunks still running, no
  failure. Load 2.5, 112 GiB available, disk 43 GB.
- PC: datasette timing block running; v262 runners wait at their gate; C: 38 GB.

## 2026-12-24T19:30Z: user's correction of ~19:30Z: cost cuts withdrawn (credit 56%)
- B1C_PREREG.md 92257076a: dated note; the hard stop (15%) was not reached and cutting a project after other tools'
  rows were seen is what the rule excludes. The ~18:20Z records "NameRTS not run (cost)" (sqlalchemy) and "isolation
  not run (cost)" (urllib3 c3) above are withdrawn.
- sqlalchemy's tier-3 round (NameRTS + EkstaP) runs: skip list emptied 19:17Z; 8 runs started 19:17:2xZ. Ranks 1-5's
  first attempts failed in 6 s ("git checkout ... reference is not a tree"; their logs: "cloned an empty
  repository"): the round's source clone (b1c-nrek/src) was still being made by the first run (finished 19:17:53Z).
  Transient; the scheduler's retry (a2, 19:18:00Z) found the clone complete; all 8 have NameRTS trees and run. The 5
  error rows stay in tools-nrek.jsonl (skipped by the scoring's row rule). Skip list was set again 19:4xZ while this
  was checked, emptied again after.
- urllib3 c3: started 19:2xZ (tmux nriso-heldout-urllib3-c3, NRISO_ONLY=3; offline namespace). networkx c2,
  packaging c3, urllib3 c1, c2 ended; urllib3's four chunks are merged by hand when c3 ends.
- Cloud disk 36 GB (watch, 19:2xZ): removed 3,360 /tmp tmp* entries older than 24 h and not open (1.8 GB); gzip of
  the NameRTS logs of the 8 finished nrek rounds (b1c-nrek/nr-logs, ~25 GB, files idle 60 min, not open; tmux gzlogs);
  every file listed in ~/cloud-logs/disk-1224.log. Nothing else removed.
- b1c_other_tools_20261225.py tested on a copy (output /tmp; rc 0; its ValueRTS/testmon/traditional figures equal
  SCORE_20261224.md's); not committed yet; the table is written once, after sqlalchemy's round.

## 2026-12-24T19:44Z: check 19:44Z
- Cloud: 9 running: sqlalchemy nrek 8 (first pairs still in progress; error rows still the 5 of the start-up race),
  urllib3 isolation c3. No new failure. Load 9, 85 GiB available; disk 59 GB after the log gzip (finished 19:35Z).
- PC: datasette timing block running (24 of 52 timed); C: 38 GB. B1c causes diagnosis helper started (cloud, read only).

## 2026-12-24T19:54Z: B1c causes diagnosis (exploratory, post hoc)
- **Plan and code.** PLAN.md section 16 is eec2b3fb8. Section 16a is b4d1480ff: the fixture rule was narrowed and the dir() rule added, after a trial run whose output went to /tmp and was not kept. The script b1c_causes_20261225.py is b38d36cba. It was committed before its run, then run once on the cloud at nice 19 and ionice idle, with 89 GiB free.
- **Outputs.** causes_b1c_20261225.json is f0d5d3482 and CAUSES_B1C_20261225.md is 578bd6b05. Both sha256s match the cloud copies. The copies on the cloud were removed afterwards. No stored row, map or database changed; the testmon databases were read from /dev/shm copies.
- **testmon, 16 cases.** Import-time value 10 (established), data file 2 (established), subprocess 2 (established) and 1 (likely), fixture credited to another test 1 (established; sphinx 38).
- **ValueRTS, 4 cases.** Removed name 1 (sqlalchemy 12, established), fixture credited to another test 1 (sphinx 38, established), data file 1 (datasette 64, likely), not diagnosed 1 (dask 10). No missed test failed in the call phase during recording: every `ok` is True.

## 2026-12-24T20:14Z: check 20:14Z
- Cloud: 9 running (sqlalchemy nrek 8, in their first pairs since 19:17-19:18Z, ~56 min, no ok row yet, no new error;
  urllib3 isolation c3). Load 9, 88 GiB available, disk 58 GB. B1c causes diagnosis done (578bd6b05), sent.
- PC: datasette timing block running; C: 38 GB.

## 2026-12-24T20:24Z: sqlalchemy NameRTS round: first pairs and projection (user's item 5)
- First 6 ok rows (ranks 1, 2, 3, 5, 6, 7; ended 20:22-20:23Z): 3,863-3,934 s each (median ~3,904 s, ~65 min), 8 runs
  side by side (one core each). Both tools' entries present, no error. Projection: 50 pairs left over 8 places =
  ~6.3 rounds x ~65 min = ~6.8 h: finish ~03:00-04:00Z on 25 Dec (cloud machine; not a timing figure).

## 2026-12-24T20:39Z: item 1 done: testmon's complete datasette recording timed (quiet block)
- tm_ds_timing_1224.py 61528a891 (committed before its numbers): tm_cwdguard_1224's recording (cwd plugin) and Track F's
  testmon selection step (S), each in a new process, 52 B1 datasette pairs in Track F's order; tmux/scope
  pc1224-timing-tmds (the v262 replay paused at its pair boundaries).
- Test block M20261224T183004Z (1 item, 18:38:50-18:40:55Z) kept; run block M20261224T184118Z (52 items,
  18:46:18-20:38:44Z, start load 0.48, end 0.99, CPUs 0-11) kept, other units seen: none. 52/52 ok, pytest exit 1
  on all (the 2 known failing tests), 52/52 complete (no plain test without a record); selection equal to the
  re-recording's on 50/52 (266eaddb7370: 3 fewer, 926c6ed2cbc7: 1 more; recordings differ run to run).
- Recording s median 92.5 / mean 127.4 / total 6,622.6 (24 Dec re-recording, not quiet: 123.4 / 161.3; Track F's
  recording 31.1 s was cut short). Selection S s median 2.24 / mean 2.17 (Track F on the old databases: 3.28 / 3.28).
- TRACKF_E2E_FINAL testmon (re-recorded rows, datasette re-timed): median 20.0%, mean 39.3%, 56 over 100%; old row
  beside 22.4 / 43.3 / 78 (reproduced exactly). ValueRTS first selection after recording 297 faster / 311 slower.
- Commits: rows b415a56a7, blocks f4de0b62b, test 0c8508cc8; kept old TRACKF_E2E_FINAL.pre-tmds-20261224.md 70db9c9c6,
  .json 197f3a36f; TRACKF_E2E_FINAL.md f4b6869b0, trackf_e2e_final.json 452de2b5f, TRACKF_RECORDINGS.md 4d4979b44 (new
  file: no stored recording table existed; datasette testmon cell 92.5 s median, old 31.1 s beside).

## 2026-12-24T20:44Z: check 20:44Z
- Cloud: 9 running (sqlalchemy nrek 8, ranks up to r15 started; 8 ok + 5 race-error rows written; urllib3 isolation
  c3). No failure. Load 9.7, 80 GiB available, disk 52 GB.
- PC: datasette testmon timing block ended 20:38:44Z, kept (helper's report; commits 61528a891 ... 4d4979b44);
  order-in-file b1 sympy resumed 20:39Z (39 of 50 rows); ablation follows (v262_jobs2). C: 38 GB.

## 2026-12-24T20:48Z: TRACKF_RECORDINGS.md confirmed as the paper's recording-time source (user); two additions
- trackf_recordings_1225.py 619ab1d8c (tested on a copy in /dev/shm first); previous table kept
  TRACKF_RECORDINGS.pre-v262col-20261225.md 581a06560; TRACKF_RECORDINGS.md 4a58fe3bf.
- Final-tool column: record.py differs from v2.5.1 to v2.6.2 only by the warm-base step at the end of record()
  (impact.warm_base); v2.6.2 recording = Track F's recording + median warm_s of the project's items in block
  E20261224T092109Z (stored). A sum of two measurements, labelled so. loguru: 2 of 50 warm_s negative as stored
  (-0.28, -0.25 s), shown in the cell. Each cell's block and date listed under the table.
- PC order unchanged: sympy order-in-file, commits per project, then the ablation (v262_jobs2).

## 2026-12-24T21:01Z: night of 24/25 Dec set up (user's night instructions; user asleep until ~02:00Z)
- Waits (background, this session): ablation part end or any failure in v262.log; sqlalchemy nrek round done (56 ok
  ranks) or stalled 15 min; urllib3 c3 unit end; cloud idle; fault/disk monitor re-armed each 30 min; check every
  30 min (cron); MORNING_REPORT_1225.md reminder 01:23Z.
- Ablation summary script abl262_summary_1225.py e57622ba1 (tested on the stored v2.5.1 records standing in for new:
  every cell equal, no difference); runs once ABLATION_V262.md is written.
- Order kept: cloud 1-4 as listed; PC replay sympy -> commits -> ablation -> send -> resume marker -> rest of replay.
  The PC's stored-data items (FRONTIER, causes/affected, ORDERING testmon, always-run, break-even, subprocess toy)
  start once the ablation has started, at nice 19 beside it, one at a time (least change: nothing waits a day for
  the replay). TRACKF_RECORDINGS.md's two additions: done (4a58fe3bf).

## 2026-12-24T21:14Z: check 21:14Z
- Cloud: scheduler alive (1515319); 9 running (sqlalchemy nrek 8, 8 ranks ok so far, second wave since 20:22Z;
  urllib3 isolation c3). No failure. Load 9.9, 81 GiB available, disk 51 GB.
- PC: 31 tmux sessions; sympy order-in-file 47 of 50; v262_jobs2 waiting on it; C: 38 GB.

## 2026-12-24T21:22Z: night item (a), CAUSES_ALL_TOOLS / AFFECTED_VS_FAILING with testmon's 24 Dec re-recordings (fork, stored data only)
- Started after "v262_jobs2: start abl262.py" (21:20:17Z); nice 19, ionice idle, 6G user scope; C: 37.3 GiB.
- Script research/v2/causes_regen_1225.py (d4c6ca870, 7ddd3e98c, cfd705ef5): papercheck1224_item2's write pipeline (NameRTS final rows) with testmon's re-recorded entries transplanted (regen_tmcg_20261224.transplant) in 222 cases (B1 52, B1b 86, B3 84); other fields equal to the stored rows in all 222. Check run in /dev/shm/cr1225: only testmon lines differ from the old files.
- Old files kept and committed first: results/stats/CAUSES_ALL_TOOLS.pre-tmcg-20261225.md 4cc5138e5, AFFECTED_VS_FAILING.pre-tmcg-20261225.md c2f055c41, explore_part8_causes.namerts_final.pre-tmcg-20261225.json b760cb9db, explore_part8_affected.namerts_final.pre-tmcg-20261225.json bdbea63ff, papercheck1224_item2.pre-tmcg-20261225.json 5e674cb28.
- New: CAUSES_ALL_TOOLS.md 2a65e63fd, AFFECTED_VS_FAILING.md 019d5f7c2, explore_part8_causes.namerts_final.json 05e931758, explore_part8_affected.namerts_final.json 7b2509262, papercheck1224_item2.json abc34d8cd. Pushed.
- testmon incomplete cases (visible rule): B1 17 -> 18, B1b 3 -> 3, B3 58 -> 62, all 78 -> 83; "not diagnosed" 21 -> 26 (B1 datasette 9bce2eec and B3 sphinx 10673/11445/11510/11544 new; their 24 Dec read-only diagnosis listed beside in a closing section). Other tools unchanged.

## 2026-12-24T21:25Z: night item (b), ORDERING.md's testmon rows with the 24 Dec re-recorded selections (fork, stored data only)
- Script research/v2/ordering_tmcg_1225.py (9b59aedfe, cedaa36a8): ordering.json of 21 Dec with testmon's entry recomputed in the 171 re-recorded breaking cases (paper_numbers_20261224._tm_order, ordering.py's own order/t1; selection incl. always-added and caught tests from the re-recording). Check: the old selection recomputed this way gives the stored T1 in 171 of 171. Other tools and cases unchanged. Test run in /dev/shm/or1225 first.
- Kept first: results/stats/ORDERING.pre-tmcg-20261225.md 45af5c414, ordering.pre-tmcg-20261225.json 2a1107df3. New: ORDERING.md 8a8ee34eb (rule line added at the top), ordering.json e6093f1da. Pushed.
- testmon O1 (whole files) D@5% / T1 median: B1 65 (56%) -> 66 (57%), 1.9% -> 1.8%; B1b 55 (31%) -> 70 (40%), 22.1% -> 17.0%; B3 267 (83%) -> 279 (87%), 0.1% -> 0.1% (mean 5.1% -> 4.7%).
- Primary comparison (ValueRTS O2 vs testmon O1, files, D@5%; ValueRTS only / testmon only, p, Holm p): B1 22/14 0.243/0.486 -> 21/14 0.311/0.621; B1b 78/1 2.6e-22 -> 62/0 4.3e-19; B3 39/11 9.0e-05/2.7e-04 -> 27/11 0.0139/0.0416. ValueRTS still ahead on B1b and B3; the B3 margin is smaller.
- Not regenerated (least change, recorded): ORDERING_FOLLOWUP.md (c9bb63b92) still has the old testmon selections; its part 1 recomputes B1b from the stored rows, and a rerun of ordering_followup.py now would mix part 2 (new ordering.json) with part 1 (old rows).

## 2026-12-24T21:28Z: night item (c), the always-run breakdown for loguru, pylint and datasette (fork, stored data only)
- No earlier written definition (the request of 23 Dec ~19:05Z was in chat only): PLAN.md section 17 recorded first (9120b1695): item 4's column "always-run for other reasons" (map entries not unrecorded with their own always flag or an always fixture), kinds own (sub-kind from the test file at the parent: subprocess / process-fork / not established) and fixture, beside them the user's no-map kinds (nomap-param, nomap-gen).
- Script research/v2/always_run_1225.py (b3ae14d77, 93d155216; deviation recorded in the md: the sub-kind also reads the conftest.py files above the test file, added after the /dev/shm run showed datasette server tests whose fixture is in conftest.py). Output results/stats/ALWAYS_RUN_1225.md a3dfd889d, always_run_1225.json f9d8eb9bd. Pushed. The column reproduces item 4 exactly in all three (loguru 8.436/11.546%, pylint 6.722/7.885%, datasette 6.882/7.605%).
- loguru: 107 tests, all own-always, subprocess (likely): tests/test_exceptions_formatting.py (test_exception_others 2.40%, test_backtrace 2.25%, test_diagnose 1.54% mean share).
- pylint: 18 own-always, subprocess (likely), tests/test_self.py TestCallbackOptions (test_output_of_callback_options 2.61%, test_help_msg 1.46%, test_generate_toml_config 0.78%); beside the column 27 no-map parametrised ids (0.10% mean), no generated-at-collection tests.
- datasette: 13 own-always, subprocess (likely; 10 by the test file, 3 by conftest.py) + 2 fixture-always (ds_unix_domain_socket_server, ds_localhost_http_server; 0.03%); largest tests/test_pytest_autoclose_plugin.py (test_opt_out_via_ini 1.47%, test_fixture_scoped_instance_is_not_closed 1.46%) and tests/test_cli_serve_server.py. No test is in every non-full selection of any of the three.

## 2026-12-24T21:28Z: night item (d), break-even per B1 project (fork, stored data only)
- Script research/v2/breakeven_1225.py (1cc41a0dc, e710f9b5a). Recording cost: TRACKF_RECORDINGS.md at 4a58fe3bf (ValueRTS final-tool column, testmon's column). Saving per change: universe_s minus the tool's end-to-end time per Track F item (B1 S, 608 items, missing 0; ValueRTS "v2.6.2, per change", testmon "24 Dec re-recorded rows"), items rebuilt with tm_ds_timing_1224.report's code; check: per-project median shares equal trackf_e2e_final.json (452de2b5f) in all 12. Test run in /dev/shm/be1225 first.
- Output results/stats/BREAKEVEN_1225.md 4112140e1, breakeven_1225.json d68d2c582. Pushed.
- Break-even (changes, from the median saving; mean saving beside): ValueRTS 0.2 (sqlalchemy) to 14.9 (pygments), median over projects 0.9 (mean-based 1.0); testmon 1.3 (pvlib, seaborn) to 6.2 (loguru), median 2.6 (2.7). Every project pays back for both tools; no project has a median or mean saving at or below zero; items with a negative saving are counted per project (most: ValueRTS datasette 16, sqlglot 14; testmon sqlglot 21, sqlalchemy 14).
- Clocks noted in the file: ValueRTS's recording is Track F's 4-process wall clock, testmon's one process; suite and test seconds are summed per-test durations.

## 2026-12-24T21:30Z: night item (e), the subprocess toy (fork; the one allowed experiment)
- Script research/v2/subprocess_toy_1225.py (11ca23bae), committed before the run; ValueRTS = proviso-v2.6.2 imported read-only from ~/devmap-v262 (47a424339, src clean); testmon 2.2.0 in a fresh venv copy in /dev/shm/st1225 (site-packages copied from ~/proviso-work/venv, the original only read). nice 19, ionice idle, 4G scope; run 21:29Z, exit 0.
- Output results/subprocess_toy_20261225.json 2c959f1a2, write-up results/SUBPROCESS_TOY_20261225.md 0f2ca0bf7 (exact commands and outputs). Pushed. /dev/shm temp dirs of items (a)-(e) deleted (own files only).
- ValueRTS: the record holds none of the subprocess's code (funcs []) but marks both subprocess tests always; a change to compute_sub (reached only in the subprocess) selects both failing tests (complete); they are also selected for every other change (D, F).
- testmon: its database holds only tests/test_sub.py for the subprocess tests; the change to compute_sub selects nothing: both failing tests missed. In-process changes select exactly the calling test.

## 2026-12-24T21:31Z: ablation: harness fault fixed, runner resumed
- 21:20Z v262_jobs2: sympy order-in-file ended (50 rows); the 8 projects' rows committed one each (ffa1c6bac
  1343190c1 c2e510ba6 01219d9d4 e68641bb2 5d91d6ed5 a847fd168 67e00acfd), pushed.
- Ablation: every abl262.py b1 run exited 1 after its first item (pvlib, pygments, loguru, datasette: 1 record each,
  committed 8057ba2a6 380909c94 dc7d72018 a32e98caf): v26_rerun._summary, the progress line after each item, names
  Track E's selections and raised KeyError 'check' after the item's record was written. Harness fault (research/):
  abl262.py e734965ad gives the ablation its own progress line (load-tested on a copy). The records written are good
  (written before the crash) and are kept; the resumed runs skip them.
- v262_jobs2's loop (pid 2234796, this session's) stopped between items with SIGKILL; its sqlglot process (old code)
  ends after its item. lanes/v262_jobs3.sh 87c327d58 (tmux v262jobs3, 21:30Z): waits for that process, then the
  ablation on all 12 projects (resume), B1b, B3, write, the resume marker wait, the rest of the replay committed per
  project. Restart once per the night rule; if it fails the same way, it is left and recorded.
- Stored-data items (helper) done and sent: CAUSES_ALL_TOOLS 2a65e63fd, AFFECTED_VS_FAILING 019d5f7c2, ORDERING
  8a8ee34eb, ALWAYS_RUN_1225 a3dfd889d, BREAKEVEN_1225 4112140e1, SUBPROCESS_TOY_20261225 0f2ca0bf7. Possible draft
  conflict: ORDERING B3 testmon comparison 39/11 (Holm 2.7e-4) -> 27/11 (Holm 0.042); recorded, nothing acted on.

## 2026-12-24T21:44Z: check 21:44Z
- Cloud: scheduler alive; 9 running (sqlalchemy nrek 8, 16 of 56 ranks ok; urllib3 isolation c3). No failure. Load
  9.3, 86 GiB available, disk 46 GB.
- PC: 32 tmux sessions; ablation (v262_jobs3) on b1 pvlib, items progressing since 21:31:56Z; C: 38 GB.

## 2026-12-24T21:59Z: held-out NameRTS isolation: urllib3 c3 done; c1 and c2 requeued
- urllib3 c3: exit 0 (21:53Z), 12 of 12 pairs, peak 2.37 GiB; its launcher merged the chunk files it saw.
- urllib3 c1 (10 of 13 pairs) and c2 (7 of 12) had no job record: memguard's B1C RULE stopped them at 19:18:06Z and
  19:17:36Z to give slots to sqlalchemy's nrek round (tier 3 before tier 4), with requeue markers; the loop that
  requeues them lived in the urllib3 launcher stopped at ~18:2xZ, so they were not restarted. Slot stops, not memory
  stops: the three-stop rule does not count them. Requeued per the night rule: markers removed, NRISO_ONLY="1 2"
  launcher in tmux nriso-heldout-urllib3-c12 (22:0xZ); finished pairs are kept, the rest run; its end merges all
  four urllib3 chunks. networkx, packaging, boto3, fsspec, s3transfer: all four chunks exit 0.

## 2026-12-24T22:14Z: check 22:14Z
- Cloud: scheduler alive; 10 running (sqlalchemy nrek 8, 16 ranks ok, third wave since ~21:28Z; urllib3 isolation
  c1, c2 requeued). No failure. Load 9.2, 87 GiB available, disk 44 GB.
- PC: ablation b1 pvlib 27 of 50 records (~1.5 min an item, one CPU): B1's ~620 items alone ~15 h at this pace,
  then B1b and B3; it will not end tonight. No exit 1 since the fix. C: 38 GB, 32 tmux sessions.

## 2026-12-24T22:40Z: cloud disk 39 GB (watch): logs compressed, old temporary files removed
- Night rule: gzip of finished NameRTS logs (sqlalchemy b1c-nrek, held-out and B1 nr-logs; files idle 60 min, not
  open) and removal of /tmp tmp* / pytest-of-* entries older than 24 h not in use (tmux gzlogs2). Disk 39 -> 47 GB
  within 4 min (still running). Every file listed in ~/cloud-logs/disk-1224.log. No row file, map or testmon
  database touched.

## 2026-12-24T22:44Z: check 22:44Z
- Cloud: scheduler alive; 10 running (sqlalchemy nrek 8, 24 of 56 ranks ok, fourth wave since 22:32Z; urllib3 c1,
  c2). No failure. Load 9.9, 81 GiB available, disk 51 GB after the clean-up.
- PC: ablation b1 pvlib done (50 records, exit 0, b8ef664ea), pygments started 22:41Z. C: 38 GB, 32 sessions.
- FRONTIER helper ended without a report; asked for its state (it waits for sqlalchemy's round).

## 2026-12-24T22:44Z: FRONTIER helper state
- Script frontier_20261225.py 6e03b9c72 committed before its numbers; tested to /dev/shm (B1/B1b/B3/held-out equal
  PAPER_NUMBERS_20261224; B1c equal SCORE_20261224 on the cloud). It pulled results/impacted/rows.jsonl from the
  cloud (138bd3a3f, sha256 checked; the PC's 5 smoke rows are its unchanged start). Waits for the PC copy of
  sqlalchemy tools-nrek.jsonl (56 ok ranks, sha equal to the cloud) and every B1c later-round file the freeze reads
  (dask more.jsonl among the missing): the pull after sqlalchemy's round brings all B1c projects' later-round files.

## 2026-12-24T23:15Z: check 23:14Z; urllib3 c1 done, its job record misreads an old stop
- Cloud: scheduler alive; 9 running (sqlalchemy nrek 8, 24 of 56 ranks ok, next wave ~23:35Z; urllib3 c2). Load
  9.8, 83 GiB available, disk 50 GB. PC: ablation b1 pygments 12 records, no exit 1; C: 38 GB, 32 sessions.
- urllib3 c1 (requeued run 21:57-22:47Z) ended normally with 13 of 13 pairs in heldout-urllib3-c1.json, but its job
  record says exit -2 "stopped by memguard (deadlock rule) at 2026-12-24T19:18:06Z": cjob.sh reads
  ~/cloud-queue/stopped/KEY at a unit's end, and the 19:18Z stop's marker was never consumed (its launcher had been
  stopped). The record is kept as written; the hand merge states c1's true end. c2's stale marker (19:17:36Z) moved
  to ~/cloud-queue/stopped-consumed-stale-nriso-heldout-urllib3-c2 (as for dask/xarray before) so its record is right.

## 2026-12-24T23:25Z: held-out NameRTS isolation complete; pulled
- urllib3 c2 exit 0 at 23:21Z (12 of 12); the launcher merged all four chunks: heldout-urllib3.json 50 pairs = 13 +
  13 + 12 + 12, job record exit 0 (its start/end/hours cover only the 21:57-23:21Z launcher; cloud figures, report
  only). c1's chunk record stays exit -2 from the stale 19:18Z marker; its pairs are complete (13 of 13).
- All six held-out projects' isolation files (nriso/heldout-*, jobs/nriso-heldout-*, aside copies excluded) had never
  been on the PC: 60 files pulled by rsync, sha256 equal to the cloud, one commit each, pushed.

## 2026-12-24T23:44Z: check 23:44Z
- Cloud: scheduler alive; 8 running (sqlalchemy nrek, 32 of 56 ranks ok; fifth wave since 23:34Z). Waves of 8 at
  ~65 min: ranks 49-56 start ~01:45Z, round ends ~02:50Z (after the 02:00Z morning report). Load 8.9, 89 GiB, disk
  44 GB. No other unit: held-out isolation done.
- PC: ablation b1 pygments 21 records (pygments items ~3.3 min each), no exit 1; C: 37 GB, 32 sessions.

## 2026-12-25T00:14Z: check 00:14Z
- Cloud: scheduler alive; 8 running (sqlalchemy nrek, 32 of 56 ranks ok, fifth wave ends ~00:40Z). Load 8.9,
  89 GiB, disk 43 GB (~1 GB per 30 min; the watch acts under 40). No failure.
- PC: ablation b1 pygments 32 records, no exit 1; C: 36 GB, 32 sessions.

## 2026-12-25T00:43Z: cloud disk 39 GB again (watch)
- Growth is sqlalchemy's nrek round: b1c-nrek/b1 35 GB (per-pair covmap.json ~718 MB each, maps of scored rows:
  kept) and /tmp 18 GB (5,407 tmp* entries, all but 236 younger than a day). Night rule applied again (tmux gzlogs3):
  finished logs gzipped, the 236 day-old tmp entries removed; disk 41 GB at 00:39Z, listed in disk-1224.log. Nothing
  younger than a day and no map, row file or testmon database removed; the round's ~16 pairs left may take disk to
  ~30 GB of 484 GB, recorded, not a stop.

## 2026-12-25T00:44Z: check 00:44Z
- Cloud: scheduler alive; 8 running (sqlalchemy nrek, 39 of 56 ranks ok). Load 8.9, 90 GiB, disk 40 GB. No failure.
- PC: ablation b1 pygments, no exit 1; C: 36 GB, 32 sessions.

## 2026-12-25T01:13Z: check 01:13Z
- Cloud: scheduler alive; 8 running (sqlalchemy nrek, 40 of 56 ranks ok). Load 9.3, 85 GiB. Disk 39-40 GB: the
  night rule's clean-up ran again (gzlogs4, done 00:53Z, 40 GB); what remains is sqlalchemy's own maps and day-young
  /tmp, kept; the watch's further "under 40" events are expected until the round ends. No failure.
- PC: ablation b1 pygments, no exit 1; C: 36 GB, 32 sessions. MORNING_REPORT_1225.md 7a65e7d3f pushed and sent.

## 2026-12-25T01:36Z: cloud disk 36 GB (watch)
- b1c-nrek/b1 35 -> 39 GB in ~1 h (one wave of 8 pairs' maps), /tmp 18 GB unchanged. 16 pairs left: ~8-10 GB more,
  ~26 GB free of 484 at the round's end. Nothing older than a day left to remove; maps kept. Recorded, not a stop.

## 2026-12-25T01:44Z: check 01:44Z
- Cloud: scheduler alive; 8 running (sqlalchemy nrek, 46 of 56 ranks ok; last wave started 01:34-01:37Z, ends
  ~02:45Z). Load 10.0, 89 GiB, disk 34 GB (as projected). No failure.
- PC: ablation b1 loguru done 01:24Z (exit 0, 65e30bfd3), datasette running; no exit 1. C: 36 GB, 32 sessions.

## 2026-12-25T02:14Z: check 02:14Z
- Cloud: scheduler alive; 8 running (sqlalchemy nrek, 48 of 56 ranks ok; the last two started 01:45Z and 01:54Z,
  round ends ~03:00Z). Load 9.3, 90 GiB, disk 32 GB. No failure.
- PC: ablation b1 datasette, no exit 1; C: 36 GB, 32 sessions.

## 2026-12-25T02:44Z: check 02:44Z
- Cloud: scheduler alive; 2 running (sqlalchemy nrek r62, r63), 54 of 56 ranks ok; round ends ~03:00Z. Load 2.8,
  114 GiB, disk 33 GB. No failure.
- PC: ablation b1 datasette done 02:38Z (exit 0, bb12b0b83), sqlglot running; no exit 1. C: 36 GB, 32 sessions.

## 2026-12-25T03:05Z: sqlalchemy's round done; B1c pulled; SCORE_OTHER_TOOLS written
- sqlalchemy NameRTS/EkstaP: 56 of 56 ranks with an ok row; cloud idle from 02:53Z.
- Pull of results/b1c (every project's later-round files): 33 new files and 1 grown (PC copy its unchanged start),
  sha256 equal to the cloud, one commit each, pushed. Left: progress-tools.json (live progress file, changed during the
  copy).
- SCORE_OTHER_TOOLS_20261225: b1c_other_tools_20261225.py (1cabe5320, sha256 2f44b477a751de63 on both machines) run
  once on the cloud 02:54Z, rc 0; json 89aaeb59f, md fd58beea5, sha256 equal; sent. Headline (visible rule; original
  in brackets), breaking pairs complete: ValueRTS 173/177 (173), testmon 161 (146), traditional 176, order-in-file
  175, pytest-impacted 135/167 and 134/167, EkstaP 152/167, NameRTS 114/147. Not run: pytest-impacted pvlib 53 of 55,
  EkstaP dask 43 of 58, NameRTS dask 53 of 58 and loguru 57 of 57 ("row has no entry for the tool").
- 2,298 cloud result files never on the PC (trace10 1,084, design_audit 995, jobs 201 incl. aside records, old
  cloud_equiv runs): earlier work, not tonight's rounds. Copied, not committed, to ~/proviso-work/cloud-results-1225
  (outside the repo) with a sha256 check, so a stop loses nothing.

## 2026-12-25T03:06Z: FRONTIER_20261225 written (user's request of 25 Dec)
- pytest-impacted rows pulled from the cloud and committed (results/impacted/rows.jsonl 138bd3a3f, sha256 f17f1dd4f7cd1a13;
  the PC's 5 smoke rows its unchanged prefix). frontier_20261225.py 6e03b9c72 (committed before any number; tested on
  /dev/shm output and, for B1c, on the cloud; one fix before the commit: B1b's 9 cases without a stored failing list
  scored as stats_ab does). One run after the ablation started (21:20Z) and after sqlalchemy's B1c NameRTS/EkstaP round
  was in on the PC (56 of 56, sha256 equal to the cloud's): FRONTIER_20261225.json d7026b9f6, .md 46bff41b9.
- Paper benchmarks reproduce PAPER_NUMBERS_20261224 (B1 S ValueRTS 113/116, testmon 103 (92), NameRTS 96, EkstaP 109);
  B1c reproduces SCORE_20261224 for ValueRTS/testmon/traditional (173, 161 (146), 176 of 177). Descriptive; no test.

## 2026-12-25T03:08Z: cloud done; morning report updated
- Backup of the 2,298 never-pulled cloud result files: 2,298 of 2,298 in ~/proviso-work/cloud-results-1225 (799 MB),
  sha256 equal; not committed.
- FRONTIER_20261225 written by the helper (md 46bff41b9, json d7026b9f6), sent.
- MORNING_REPORT_1225.md 0fd837123 (status 03:10Z): "the cloud machine can be stopped now". Not stopped (user's).

## 2026-12-25T03:14Z: check 03:14Z
- Cloud: idle (0 units; scheduler 1515319 alive, nothing listed left to run; no new job started per the night rule).
  Load 0.6, 116 GiB, disk 33 GB. The machine can be stopped (user's).
- PC: ablation b1 sqlglot, no exit 1; C: 35 GB, 32 sessions.

## 2026-12-25T03:44Z: check 03:44Z
- Cloud: idle (0 units, scheduler alive, nothing listed left), load 1.0, 116 GiB. Disk watch not re-armed (idle,
  disk steady at 33 GB); the 30-min checks cover the cloud.
- PC: ablation b1 sqlglot, no exit 1; C: 35 GB, 32 sessions.

## 2026-12-25T04:14Z: check 04:14Z
- Cloud: idle (0 units, scheduler alive), load 0.5, 122 GiB, disk 33 GB.
- PC: ablation b1 sqlglot, items progressing, no exit 1; C: 35 GB, 32 sessions.

## 2026-12-25T04:44Z: check 04:44Z
- Cloud: idle (0 units, scheduler alive), load 0.1, 122 GiB, disk 33 GB.
- PC: ablation b1 sqlglot done, pylint started 04:37Z; no exit 1. C: 36 GB, 32 sessions.

## 2026-12-25T05:01Z: check 04:44Z
- Cloud: idle (0 units, scheduler alive), load 0.1, 122 GiB, disk 33 GB.
- PC: ablation b1 sqlglot done, pylint started 04:37Z; no exit 1. C: 36 GB, 32 sessions.

## 2026-12-25T05:03Z: check 04:44Z
- Cloud: idle (0 units, scheduler alive), load 0.1, 122 GiB, disk 33 GB.
- PC: ablation b1 sqlglot done, pylint started 04:37Z; no exit 1. C: 36 GB, 32 sessions.

## 2026-12-25T05:11Z: TRACKF_RECORDINGS held-out section; B1b breaking-only counts
- User: held-out section in TRACKF_RECORDINGS.md from Track F's 20 Dec quiet blocks, no new timing run. Script
  trackf_recordings_ho_1225.py 5c59d0f1f (tested to /dev/shm: B1 part byte-identical), previous file kept as
  TRACKF_RECORDINGS.pre-heldout-20261225.md f78a353ed, new md 354db132c, sent. boto3: last kept block
  B20261220T045913Z (ValueRTS 381.7, testmon 499.1), earlier block B20261220T043351Z beside (389.3, 542.1). No
  final-tool cell for held-out (no warm-base step timed for held-out). No waiter had been created (none to remove).
- B1b, the 175 cases with a failing test, read from the rows with frontier_20261225.py's own value functions (nothing
  written): EkstaP 171 of 175, pytest-impacted default 158 of 175, no-dep-files 157 of 175 (the 9 without a failing
  test are complete for all three). testmon 171 of 174 scored (165 original).

## 2026-12-25T05:38Z: check 05:15Z; cloud unreachable
- PC: ablation b1 pylint, no exit 1; C: 46 GB, 32 sessions.
- Cloud: ssh times out (port 22, connect timeout) from 05:15Z; 3 retries 05:31Z, 05:34Z, 05:38Z all failed
  (a first retry loop at 05:16Z did not wait between tries and is not counted). Last contact ~04:44Z: idle, 0 units,
  everything pulled, verified and pushed (MORNING_REPORT_1225.md "the cloud machine can be stopped now"). Most likely
  the user stopped the machine; nothing on the PC depends on it. Recorded; no further action, cloud checks paused
  until it answers.

## 2026-12-25T05:44Z: check 05:44Z
- PC: ablation b1 pylint done 05:19Z, seaborn running; no exit 1. C: 46 GB, 32 sessions.
- Cloud: still unreachable (ssh connect timeout); recorded at 05:38Z, nothing depends on it.

## 2026-12-25T06:14Z: check 06:14Z
- PC: ablation b1 seaborn, no exit 1; C: 46 GB, 32 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T06:44Z: check 06:44Z
- PC: ablation b1 seaborn done 06:43Z, sympy started; no exit 1. C: 46 GB, 32 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T07:14Z: check 07:14Z
- PC: ablation b1 sympy, 2 records in 31 min (~13-15 min an item: sympy's 50 items ~11-12 h); no exit 1. C: 46 GB,
  32 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T07:44Z: check 07:44Z
- PC: ablation b1 sympy 4 records, no exit 1; C: 46 GB, 32 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T08:14Z: check 08:14Z
- PC: ablation b1 sympy 8 records, no exit 1; C: 46 GB, 32 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T08:44Z: check 08:44Z
- PC: ablation b1 sympy 11 records, no exit 1; C: 46 GB, 32 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T09:14Z: check 09:14Z
- PC: ablation b1 sympy 12 records, no exit 1; C: 46 GB, 32 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T09:44Z: check 09:44Z
- PC: ablation b1 sympy 14 records, no exit 1; C: 46 GB, 32 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T10:14Z: check 10:14Z
- PC: ablation b1 sympy 16 records, no exit 1; C: 46 GB, 32 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T10:47Z: ablation in parallel lanes (user, 25 Dec)
- Checked first: lanes of different B1 projects use their own trees (<work>/<project>/trees/abl262) and records files;
  B1b and B3 use per-repo trees (b1b-<repo>, b3-<repo>) but one records file each, so B1b and B3 are one lane each
  (one writer per file). Lane units are named by number: v262_rerun's gate treats any unit/session name holding
  trackf, timing, slot or b1b as a timing block, which would have held every lane.
- abl262_check.py b42d08b9c (pvlib rerun beside the lanes, records to <work>/abl262check, side files to
  abl262side-check; compare ignores only `at` and `selection_s`; tested: clock-only change EQUAL, selection change
  DIFFER). lanes/abl262_lanes.sh 6da7f0560: queue check:pvlib, sqlalchemy, dask, xarray, sphinx, B3, B1b, 5 min apart;
  a lane starts with >= 4 idle CPUs and MemAvailable >= 4 GiB, up to 8 with the sympy process; one CPU, nice 19, idle
  I/O, MemoryMax 14G each; restart once on failure; each lane's own tree deleted, records committed when it ends; on a
  differing check every lane stops and nothing more starts; then write, summary, resume marker, rest of the replay.
- v262_jobs3's loop (pid 2649998, this session's) stopped 10:46:47Z between items; its b1 sympy process (3777998) runs
  on as a lane. Lanes runner in tmux abllanes from 10:46:47Z.

## 2026-12-25T10:48Z: check 10:47Z
- PC: lanes runner up (tmux abllanes); lane 1 (pvlib check) running since 10:47:07Z, the next lane starts ~10:52Z;
  sympy 19 of 50. MemAvailable 21.4 GiB, load 2.3, C: 46 GB, 33 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T11:14Z: check 11:14Z
- PC: 7 lanes (sympy 20/50; pvlib check 13/50; sqlalchemy 2, dask 1, xarray 3, sphinx 3, b3 3); B1b starts ~11:18Z if
  idle CPUs >= 4 and MemAvailable >= 4 GiB. Lane RSS 0.1-1.8 GiB; MemAvailable 16.0 GiB, load 6.3 of 12, C: 45 GB,
  33 sessions. No lane failure.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T11:44Z: check 11:44Z; lanes after the first hour, projected finish
- PC: 8 lanes (B1b started 11:18Z, idle CPUs 4.9, MemAvailable 17.1 GiB): sympy 21/50, pvlib check 27/50,
  sqlalchemy 5/52, dask 5/50, xarray 7/50, sphinx 13/50, B3 27/374, B1b 23/295. CPU 34% idle (~4 CPUs), MemAvailable
  16.1 GiB, lane RSS 0.1-1.8 GiB, C: 45 GB. No lane failure.
- Rates in the first hour (min per item): sqlalchemy ~10, dask ~9.4, sympy ~15, xarray ~6, sphinx ~2.8, B3 ~1.2, B1b
  ~1.1, pvlib check ~1.4 -> remaining: sqlalchemy ~8 h, dask ~7 h, sympy ~7 h, B3 ~7 h, B1b ~5 h, xarray ~4.5 h,
  sphinx ~1.7 h, check ~0.6 h. Projected end of the ablation ~19:00-20:00Z today (25 Dec), set by sqlalchemy, dask,
  sympy and B3; ABLATION_V262.md right after. Per-item times vary by commit: an estimate.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T12:14Z: check 12:14Z
- PC: 8 lanes, no failure: sympy 23/50, pvlib check 47/50 (compare at its end), sqlalchemy 9, dask 5, xarray 14,
  sphinx 18, B3 47/374, B1b 30/295. MemAvailable 16.3 GiB, load 10.6, C: 45 GB, 33 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T12:23Z: lanes' check passed
- pvlib check lane exit 0 at 12:22:45Z: 50 of 50 items, every record equal to the committed serial records apart from
  `at` and `selection_s` (abl262_check.py compare: EQUAL). The lanes are trusted; they run on. The check's records stay
  outside the repo (<work>/abl262check/pvlib.jsonl).

## 2026-12-25T12:44Z: check 12:44Z
- PC: 7 lanes, no failure: sympy 24/50, sqlalchemy 13/52, dask 10/50, xarray 19/50, sphinx 25/50, B3 59/374, B1b
  39/295 (pvlib check done, EQUAL). MemAvailable 16.5 GiB, load 6.9, C: 45 GB, 33 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T13:14Z: check 13:14Z
- PC: 7 lanes, no failure: sympy 27/50, sqlalchemy 17/52, dask 13/50, xarray 27/50, sphinx 32/50, B3 79/374, B1b
  44/295. MemAvailable 16.0 GiB, load 9.9, C: 49 GB, 33 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T13:44Z: check 13:44Z
- PC: 7 lanes, no failure: sympy 28/50, sqlalchemy 23/52, dask 15/50, xarray 37/50, sphinx 39/50, B3 91/374, B1b
  50/295. MemAvailable 16.4 GiB, load 7.0, C: 49 GB, 33 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T13:56Z: check 13:44Z
- PC: 7 lanes, no failure: sympy 28/50, sqlalchemy 23/52, dask 15/50, xarray 37/50, sphinx 39/50, B3 91/374, B1b
  50/295. MemAvailable 16.4 GiB, load 7.0, C: 49 GB, 33 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T14:00Z: 14:01Z B1b split (user's order 13:5xZ); STATS_FINAL; B1b instances without a worker tree
- B1b single lane: 114 of 295 instances end at once with "the map's fixed commit is in no B1b worker tree" (seaborn
  21, xarray 93): those worker trees are gone since Track E (12-19). The lane writes no record for them. Stored
  callfail replay: a rebuild gives the map's commit id for 22 of the 114 only (seaborn 6, xarray 16). Not acted on:
  for the user.
- Split: abl262_part.py 8e18307db, abl262.py f03d8c0cb (b1b without a repository skips claimed repositories, waits for
  the parts, merges), lanes/abl262_b1bsplit.sh da9e4fb9a (tmux ablsplit, 14:00Z). Tested on copies: merge order,
  refusal of an instance in two sources, claim skip (todo 243 -> 133 with sphinx+sympy claimed). Runner: waits for a
  B1 lane end, flask test (identical records or the split is dropped), claims sphinx then sympy, stops the single lane
  at its gate (side.hold for that moment), part lanes as B1 lanes end.
- STATS_FINAL (helper): stats_final.py eba22653b, stats_final.json 69281ae59, STATS_FINAL.md d74cd8cea. Main family
  48 (12 end-to-end tests without final-tool times). B1 VR vs testmon Holm 0.0430; B3 VR vs EkstaP Holm 0.0137.
  Result against the draft: B1 end-to-end VR vs testmon no longer significant (Holm 0.9275; medians 23.6% vs 20.0%).
  Recorded, not acted on.

## 2026-12-25T14:14Z: check 14:14Z
- PC: 7 lanes, no failure: sympy 29/50, sqlalchemy 26/52, dask 24/50, xarray 37/50 (item 1a734b7839 running since
  13:34Z, 40 min: watched), sphinx 46/50, B3 109/374, B1b 54/295. Split runner (tmux ablsplit) waiting for the first
  B1 lane to end; no side.hold. MemAvailable 16.7 GiB, load 9.4, C: 49 GB, 35 sessions.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T14:21Z: paper audit follow-ups 2-6 (AUDIT_1225.md)
- 14:10Z audit_1225.py committed before its numbers (ba96fb56a; a330e4bae part 5 reason text); runs niced beside the ablation lanes, no timing session active (trackffinal, warmtiming idle shells)
- 14:13Z item 2 X3 on v2.6.0 rows: 130 pair-scenarios, 119,146 skipped tests, recomputed = stored 130/130, all functions unchanged after compilation, 0 failing skipped (earlier v2.5.1 run 131 / 119,151)
- 14:01Z item 3c pygments 4a8a7b2c28b4: 5,295 - 32 extensionless example-file tests left out of testmon's recording by the harness + 7 mark-skipped tests testmon keeps = 5,270
- 14:12Z item 4 line-level with re-recorded testmon: failing tests dropped 17 -> 17 (upper 18), cases made incomplete unchanged (B3 2), function-body saving B1 S 0.39 -> 0.47 pp; B1b/B3 sphinx bounded (trace side files only on the cloud)
- 14:12Z item 5 B1c reruns: ValueRTS 200 of 657 pairs (185 flag, 29 harness), testmon 68 (58 flag, 29 harness); plain-run supersessions 217 lines / 188 pairs
- 14:19Z item 6 unrecorded always-run share (B1, v2.6.0): max 1.52% / mean 0.69% pylint; others <= 0.19% max; 7 projects 0
- 14:20Z AUDIT_1225.md 767104bcc, json c66a2a324 a76712c2f db2497bb9 eda116168 43fa30744; pushed

## 2026-12-25T14:40Z: 14:38Z B1b split in place
- 14:33Z first B1 lane ended (sphinx); 14:33-14:37Z flask test (abl262_part.py check): 10 of 10 records identical to
  the single lane's apart from at/selection_s -> TEST EQUAL.
- Claims: sphinx not claimed (the single lane had reached it: 2 records, on sphinx-10067); sympy claimed.
- side.hold 14:37:37-14:38:12Z (35 s); the single lane stopped at its gate (exit 143, no item cut), restarted by
  abl262_lanes.sh (its one restart): "skipped here: sympy", 203 to do (114 of them the no-worker-tree instances, which
  end at once). Part lane sympy started 14:38:51Z (unit abl262lane-p1).

## 2026-12-25T14:44Z: check 14:44Z
- PC: B1 sphinx done 50/50 (lane ended 14:33Z, committed). Lanes: sympy 30/50, sqlalchemy 28/52, dask 30/50,
  xarray 37/50 (item 1a734b7839 since 13:34Z, python busy at 100% CPU, RSS 0.8 GiB: computing, left), B3 120/374,
  B1b single lane 71 (try 2), B1b part sympy 3/25. MemAvailable 16.8 GiB, load 8.1, C: 49 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T15:14Z: check 15:14Z
- PC: 7 lanes, no failure: sympy 32/50, sqlalchemy 29/52, dask 36/50, xarray 43/50 (the long item ended), B3 132/374,
  B1b single lane 97, B1b part sympy 4/25. MemAvailable 16.1 GiB, load 6.6, C: 49 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T15:44Z: check 15:44Z
- PC: B1 xarray done 50/50, committed f81489c81 (15:30Z). Lanes, no failure: sympy 34/50, sqlalchemy 30/52, dask
  41/50, B3 139/374, B1b single lane 114, B1b part sympy 7/25. MemAvailable 15.4 GiB, load 6.7, C: 49 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T16:14Z: check 16:14Z
- PC: lanes, no failure: sympy 37/50, sqlalchemy 30/52 (one item since ~15:40Z), dask 45/50, B3 148/374, B1b single
  lane 129, B1b part sympy 8/25. MemAvailable 16.3 GiB, load 6.6, C: 49 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T16:50Z: 16:50Z ablation plan, 2 h item limit, the 22 rebuilt B1b instances (user's decisions 16:4xZ)
- results/ABLATION_V262_PLAN.md 58c348ae2 (dated 2026-12-25: lanes, B1b split, 2 h item limit, section 3 for the 114).
- Item limit: abl262.py 469152bab and abl262_part.py 07c79452f (a timed-out record counts as done: no second try);
  abl262_itemlimit.py 2b973295c, fc3a2389f (tmux abllimit, from 16:47Z; dry run listed every lane's item and age).
- The 22: abl262_rebuilt.py a1d07f7b1, lanes/abl262_rebuilt.sh 946a4de6b (tmux ablrebuilt, 16:49Z). Test before use on
  pallets__flask-4045 (worker tree present): default selection 316 tests, equal to Track E's stored 316 -> admitted;
  records to abl262parts/rebuilttest-* only. Admission on the 22 after their run; merged after the single lane's merge.
- sqlalchemy ad395ad499 (start 15:28:42Z, limit 17:28:42Z): scenario S's variant caches were written 15:29-16:17Z
  (v26fixes last, 16:16Z); since then scenario F: on 16:38Z, volatile 16:40Z, dyndoc 16:42Z (variants 1-12 of 20 by
  the cache folders). RSS 1.7 GiB, one CPU busy.

## 2026-12-25T16:53Z: 16:53Z final-report gate (user's order); B1b pytest's 7 instances fail
- abl262_finish.py f4956de10, abl262.py 8e988ba65, abl262_summary_1225.py 6b1de6486: abl262.py write and the summary
  refuse unless called by abl262_finish.py (tested: both print "not written", no file made); the finisher (tmux
  ablfinish, from 16:53Z) writes them once every lane has its finished mark (B1 x12, B3, B1b main, B1b part sympy, B1b
  rebuilt-22) and the B1b merge check passes; header with time and lanes, coverage section (covered/planned per set,
  timed-out items, the not-reproducible list). Check at 16:52Z: 9 of 12 B1 finished; the rest running.
- Found: all 7 B1b pytest instances end at once (single lane, 14:31Z and again 14:39Z on its restart) with
  RuntimeError "pytest: the original install's version for <commit> is not unique in uv's cache: []": no record. The
  merge check cannot pass while they are neither recorded nor listed: for the user. Nothing changed.

## 2026-12-25T16:54Z: 16:55Z deadline Sat 26 Dec 13:00Z (user): priorities, projection per lane
- Priority (user): (1) ablation lanes + ABLATION_V262.md, (2) STATS_FINAL.md (done, d74cd8cea, pushed), (3)
  AUDIT_1225.md (done, 767104bcc, pushed), (4) the rest; at 13:00Z push what exists and report per item.
- Projected ends (rate over each lane's last 8 records): B1 sympy 39/50 15.5 min/item ~19:45Z; B1 sqlalchemy 30/52
  15.0 min/item ~22:24Z; B3 171/374 1.3 min/item ~21:13Z; B1b part sympy 12/25 ~19:42Z; B1b rebuilt seaborn 6/6
  done, xarray 2/16 (minutes); B1b main lane done with its items, waiting for the parts. Report after the last lane,
  ~22:30Z, well before the deadline.
- B3 split: allowed by the user; not started (B3 ends before sqlalchemy anyway; least change). Revisited at each
  check if the projection moves past ~06:00Z.

## 2026-12-25T16:57Z: 16:58Z plan section 4; three-state merge check; B3 pytest
- ABLATION_V262_PLAN.md section 4 a50472f90 (the 7 B1b pytest instances not run, names listed) before the check
  change; abl262_finish.py 801d4b2d1 (three states, total 295, coverage per repository with a Not run column),
  bf81b8a6f (a check error is logged, the watch goes on; the first watch had ended on the error below);
  abl262_rebuilt.py 09bdc9173 (admission where a stored selection is the full suite, stored as none: equal only if
  both are). Finisher restarted 16:57Z (tmux ablfinish). Check: 149 recorded + 92 + 7 = 248 of 295 so far.
- Rebuilt 22, admission so far (dry): 9 of 9 admitted (seaborn 6, xarray 3), each rebuilt commit = map commit.
- B3 pytest: B3's code path has no install / uv-cache step, so the uv-cache error cannot occur there. But the lane
  passed the pytest cases at 16:39-16:40Z: 3 recorded, 5 ended at once with "base commit <X> is in no B3 worker
  tree" (pytest-11143, -11160, -11178, -11217, -8428): no record. Not covered by section 4 (another cause): for the
  user. No other B3 errors so far.

## 2026-12-25T17:07Z: 17:10Z B3 pytest 5: fetch from the clone not possible as ordered
- User's order (17:0xZ): fetch the 5 B3 pytest cases' base commits from the pytest clone by commit id. Checked
  read-only before any plan section or harness change: the 5 commits (bcc3eb3d3f, a8827a4f14, 37784b9174,
  e487371460, 8eec3da0ec) are not in the pytest clone (swe/repos/pytest-dev__pytest). B3's base_commit_tree is a
  commit the harness made (b3.base_tree: the SWE base commit + the reference test patch, committed with the base
  commit's date in a worker tree), not an upstream commit; the SWE base commits themselves are in the clone.
- Nothing written, nothing run. For the user (a rebuild, as for B1b's 22, would be a different rule).

## 2026-12-25T17:14Z: check 17:14Z
- Rebuilt 22: all run (seaborn 6, xarray 16, exit 0); admission 22 of 22 (rebuilt commit = map commit, default
  selection = stored default row); waiting for the single lane's merge.
- Projected ends: B1 sympy 40/50 ~19:46Z; B1 sqlalchemy 33/52 ~26.8 min/item ~01:44Z; B3 190/374 ~20:02Z; B1b part
  sympy 15/25 ~19:03Z. No timed-out item. MemAvailable 17.8 GiB, load 3.9, C: 48 GB.
- B3 pytest 5: waiting for the user (rebuild or not run).
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T17:20Z: 17:20Z B3 pytest 5 rebuilt (user's go, plan section 5)
- ABLATION_V262_PLAN.md section 5 3c3b52178 (dated 2026-12-26, 5 names, rebuild steps, both conditions, time bound)
  before use; abl262_b3rebuilt.py d5d60f155, 7fcec00d0; lanes/abl262_b3rebuilt.sh 1b215ab69 (tmux ablb3r);
  abl262_itemlimit.py b6a3cacfd; abl262_finish.py 9f3d8a4cc (B3 rebuilt-5 lane, time bound, B3 states, 374 items /
  322 cases). Watchdog and finisher restarted 17:17Z.
- First test 17:17Z failed on a harness fault (KeyError instance_id: the B3 case dict, not the SWE instance), before
  any rebuild; fixed (7fcec00d0) and the test rerun: the rebuild ran.
- Result: pytest-8428 rebuilt commit a8827a4f14 = base commit -> run, default selection equal to the stored row ->
  admitted (merged after the B3 lane ends). pytest-11143, -11160, -11178, -11217: rebuilt commit id differs from the
  stored base commit -> "not reproducible: the rebuilt commit id differs"; no second try.

## 2026-12-25T17:44Z: check 17:44Z
- Projected ends: B1 sympy 42/50 ~19:34Z; B1 sqlalchemy 37/52 19.1 min/item ~22:30Z; B3 208/374 ~22:33Z; B1b part
  sympy 22/25 ~17:53Z (then the single lane merges). B1b rebuilt 22 and B3 rebuilt 5 done, waiting for merges. No
  timed-out item, no lane failure. MemAvailable 16.5 GiB, load 5.2, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T18:09Z: 18:09Z B1b complete
- Part lane sympy 25/25; the single lane merged it (174 records, no instance in two sources), exit 0, committed
  d017db35d; the 22 admitted rebuilt instances merged (196 records, none in two sources), committed 91a670cf2. B1b:
  196 recorded + 92 not reproducible + 7 not run = 295. Split runner and rebuilt lane ended.

## 2026-12-25T18:14Z: check 18:14Z
- Projected ends: B1 sympy 46/50 ~19:00Z; B1 sqlalchemy 43/52 (5.8 min/item lately) ~19:06Z; B3 227/374 ~20:09Z
  (then the B3 rebuilt case merge, then the finisher). B1b done. No timed-out item, no failure. MemAvailable 18.3
  GiB, load 2.1, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T18:19Z: 18:19Z B3 rebuilt-5 outcomes in the report (user)
- abl262_finish.py c517a3bd7: the coverage section lists each of the 5 with its outcome (admitted; not reproducible:
  commit id differs / default selection differs; not run). Now: 8428 admitted (merge after the B3 lane), 11143,
  11160, 11178, 11217 not reproducible (rebuilt commit id differs).
- abl262_finish.py 3bd14267d: found while testing: when B3 ends, the finisher's time bound could have closed the
  rebuilt lane before its own merge (both poll every 2 min), listing the admitted 8428 as not run. Now, once the
  other lanes have ended and every case has its outcome, the finisher merges the admitted ones itself and commits;
  the time bound closes only cases still pending. Finisher restarted 18:19Z.

## 2026-12-25T18:44Z: check 18:44Z
- Projected ends: B1 sympy 49/50 ~18:54Z; B1 sqlalchemy 49/52 ~19:00Z; B3 246/374 1.8 min/item lately ~22:32Z (the
  last lane; no split: under the 06:00Z line). No timed-out item, no failure. MemAvailable 17.5 GiB, load 3.1, C: 49 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T19:14Z: check 19:14Z
- B1 sympy 50/50 done (process ended; its records are committed by abl262_lanes.sh after the last lane, as before).
  B1 sqlalchemy 51/52 ~19:20Z. B3 252/374: now in sympy (its last repository, 122 cases left), 4.7 min/item lately
  -> ~04:50Z, under the 06:00Z line. A B3 split is no longer possible in any case: splits take whole repositories and
  the lane is on its last one. No timed-out item, no failure. MemAvailable 19.3 GiB, load 2.3, C: 49 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T19:45Z: check 19:44Z
- B1 sqlalchemy 52/52 done (exit 0, committed 2db1cb6b8 at 19:14Z). All B1 lanes and B1b done; B3 256/374 (sympy,
  4.9 min/item lately) ~05:25Z, the last lane. No timed-out item, no failure. MemAvailable 20.3 GiB, load 0.8, C: 49 GB.
- Priority (4) beside B3 on the idle CPUs, lowest priority: ORDERING_FOLLOWUP regeneration with the re-recorded
  testmon rows in both parts (helper, stored data only, kept copies first). The cause-file update and the older cloud
  file list: what they should hold is not written down here; asked.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T20:06Z: ORDERING_FOLLOWUP.md regenerated with testmon's 24 Dec re-recorded selections
- 2026-12-25T20:00Z ordering_followup_tmcg_1226.py committed (643110344) after its tests below: runs ordering_followup.py unchanged; in part 1 the 81 re-recorded B1b cases (sphinx, pylint-4339) get testmon's re-recorded entry and selection side file (paper_numbers_20261224.TM_SEL), as ordering_tmcg_1225.py did for ordering.json. Stored data only, nice 19 / ionice idle.
- 2026-12-25T19:51Z check-old (same path, old inputs, ordering.pre-tmcg-20261225.json): ORDERING_FOLLOWUP.md and ordering_followup.json byte-identical to c9bb63b92 / 8f2b45377. Base durations and run_all totals equal the paper row's in 81 of 81.
- 2026-12-25T19:57Z check (new inputs): part 1's T1 equals ordering.json's (testmon O1, ValueRTS O2, file and test) in 696 of 696, so the two parts agree.
- 2026-12-25T20:00Z kept copies ORDERING_FOLLOWUP.pre-tmcg-20261226.md (0e202f338) and ordering_followup.pre-tmcg-20261226.json (45e35e659); 2026-12-25T20:06Z new ORDERING_FOLLOWUP.md (a71a220d2) and ordering_followup.json (2901386ed); pushed. Moves of more than 0.5 points: B1b sphinx testmon D@5% file/test 17/59 to 32/68; flip cases 80 to 74; B1b McNemar (test granularity) p 2.98e-08 to 1.45e-04. Part 3 does not change.

## 2026-12-25T20:14Z: check 20:14Z
- B3 258/374, the last lane, in sympy (its last repository): 111 cases left over 48 instances. Sympy so far: ~8 min
  per new instance, mean 6 min per further case (some cases ~15 min) -> about 13 h -> ~09:15Z; the last-8 rate (8.6
  min/item) gives ~12:50Z. Both pass the 06:00Z line set for a B3 split, and the upper one is near the 13:00Z
  deadline. A split as agreed (whole repositories from the end of the order) is not possible: the lane is on its
  last repository. A split by whole sympy instances is a new condition: asked, not done (least change meanwhile:
  the one lane goes on). Load 1.0, MemAvailable 20.6 GiB, C: 48 GB; no timed-out item, no failure.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T20:44Z: check 20:44Z
- B3 263/374 (sympy: 106 cases over 45 instances left), 7.6 min/item lately -> ~10:50Z; the per-case estimate gives
  ~08:00Z. Still past the 06:00Z line and before 13:00Z. Split by sympy instance still asked (no answer); one lane
  goes on. Load 1.6, MemAvailable 20.4 GiB, C: 48 GB; no timed-out item, no failure.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T21:14Z: check 21:14Z, B3 split under way (user's go)
- ABLATION_V262_PLAN.md section 6 2f46def59 (split by whole sympy instance, claims, lanes by the memory guard, merge
  check); abl262_b3split.py 00e129f68; abl262.py 97c6f2bf1; lanes/abl262_b3split.sh 0c6b64d6c (tmux ablb3s);
  abl262_itemlimit.py d338e80a5; abl262_finish.py c2743852c; watchdog and finisher restarted 21:02Z.
- Test since 21:02Z: sympy__sympy-20741::test/20240620_sweagent_claude3.5sonnet run again by the part runner (tree
  abl262s0), still running; no part lane before its result is in the plan.
- B3 single lane 266/374 meanwhile. Load 3.1, MemAvailable 19.7 GiB, C: 48 GB. Cloud: still unreachable.

## 2026-12-25T21:18Z: 21:16Z B3 split test DIFFER: split dropped, single lane kept
- Test 21:02:52Z-21:16:19Z on sympy__sympy-20741::test/20240620_sweagent_claude3.5sonnet: compare exit 1; result and
  time appended to the plan (c1fcb878e). Per the rule the split is dropped; no queue written, the single lane was not
  held or restarted and goes on untouched.
- The only differing fields: e2e_pct of every variant (e.g. proviso 111.01 vs 109.28, snapshot 0.68 vs 0.66). b3.py
  line 938: e2e_pct = 100 * (sel_s + test_s) / universe_s, i.e. it carries the selection's wall time; the compare
  ignores only at and selection_s. Selected sets, missed and missed_visible, checks: identical. Asked the user whether
  e2e_pct counts as a clock field (then the test is EQUAL and the split can go ahead); not acted on.

## 2026-12-25T21:44Z: check 21:44Z
- B3 single lane 269/374 (sympy: 100 cases over 43 instances left). Last 8 at 10.0 min/item -> ~15:20Z, after the
  13:00Z deadline; the per-case estimate (new instance 7.7 min, further case 7.1 min) gives ~09:55Z. The split stays
  dropped (test DIFFER on e2e_pct only); the question whether e2e_pct counts as a clock field is still open.
- No timed-out item, no failure. Load 0.9, MemAvailable 20.7 GiB, C: 48 GB. Cloud: still unreachable.

## 2026-12-25T22:14Z: check 22:14Z
- B3 single lane 275/374, last 8 at 7.1 min/item -> ~10:00Z; per-case estimate 11.2 h -> ~09:25Z. Split still
  dropped; the e2e_pct question still open. No timed-out item, no failure. Load 1.2, MemAvailable 20.3 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T22:44Z: check 22:44Z
- B3 single lane 276/374 (one case in 30 min), last 8 at 7.5 min/item -> ~11:00Z; per-case estimate 11.4 h ->
  ~10:10Z. Split still dropped; the e2e_pct question still open. No timed-out item, no failure. Load 1.1,
  MemAvailable 21.0 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T23:14Z: check 23:14Z
- B3 single lane 276/374: no case recorded since 22:26Z; the current case (sympy__sympy-21567::test/20240728_sweagent
  ...) has run 48 min, under the 2 h item limit (it fires at 00:26Z if still running). Projected end ~10:40Z to
  ~11:30Z. Split still dropped; the e2e_pct question still open. Load 0.9, MemAvailable 20.6 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-25T23:44Z: check 23:44Z
- B3 single lane 276/374: case sympy__sympy-21567::test/20240728_sweagent... since 22:26Z (78 min), working (an
  importstate subprocess at ~97% CPU); the 2 h item limit fires at 00:26Z if it is still running. Projected end
  ~11:00Z to ~12:00Z. Split still dropped; the e2e_pct question still open. MemAvailable 20.6 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T00:14Z: check 00:14Z
- B3 single lane 278/374: the long case sympy__sympy-21567::test/20240728_sweagent... ended under the 2 h limit (no
  timeout), one more case since. 96 cases left; the per-case estimate is now 15.2 h -> ~15:25Z, after the 13:00Z
  deadline (proj.py's "04:45Z" is wrong here: 96 x 17.8 min is ~28 h). Split still dropped; the e2e_pct question
  still open. If B3 is not finished at 13:00Z, what exists is pushed and the report gives how far it got (deadline
  rule). MemAvailable 20.8 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T00:44Z: check 00:44Z
- B3 single lane 281/374 (93 left); per-case estimate 15.0 h -> ~15:45Z, after the 13:00Z deadline. No timed-out
  item, no failure. Split still dropped; the e2e_pct question still open. MemAvailable 20.3 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T01:14Z: check 01:14Z
- B3 single lane: per-case estimate 14.9 h -> ~16:10Z, after the 13:00Z deadline. No timed-out item, no failure.
  Split still dropped; the e2e_pct question still open. MemAvailable 20.6 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T01:44Z: check 01:44Z
- B3 single lane 285/374 (89 left); per-case estimate 14.6 h -> ~16:20Z, after the 13:00Z deadline. No timed-out
  item, no failure. Split still dropped; the e2e_pct question still open. MemAvailable 20.3 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T02:14Z: check 02:14Z
- B3 single lane 291/374 (83 left; 6 in the last 30 min); per-case estimate 12.8 h -> ~15:00Z, after the 13:00Z
  deadline. No timed-out item, no failure. Split still dropped; the e2e_pct question still open. MemAvailable 20.9
  GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T02:44Z: check 02:44Z
- B3 single lane 293/374 (81 left); per-case estimate 12.8 h -> ~15:30Z, after the 13:00Z deadline. No timed-out
  item, no failure. Split still dropped; the e2e_pct question still open. MemAvailable 21.3 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T03:14Z: check 03:14Z
- B3 single lane 299/374 (75 left); per-case estimate 11.2 h -> ~14:25Z, after the 13:00Z deadline. No timed-out
  item, no failure. Split still dropped; the e2e_pct question still open. MemAvailable 21.1 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T03:44Z: check 03:44Z
- B3 single lane 301/374 (73 left); per-case estimate 11.3 h -> ~15:00Z, after the 13:00Z deadline. No timed-out
  item, no failure. Split still dropped; the e2e_pct question still open. MemAvailable 20.2 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T04:14Z: check 04:14Z
- B3 single lane 305/374 (69 left); per-case estimate 10.2 h -> ~14:25Z, after the 13:00Z deadline. No timed-out
  item, no failure. Split still dropped; the e2e_pct question still open. MemAvailable 20.2 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T04:44Z: check 04:44Z
- B3 single lane 308/374 (66 left); per-case estimate 9.8 h -> ~14:30Z, after the 13:00Z deadline. No timed-out
  item, no failure. Split still dropped; the e2e_pct question still open. MemAvailable 20.5 GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T05:14Z: check 05:14Z
- B3 single lane 315/374 (59 left; 7 in the last 30 min); per-case estimate 8.3 h -> ~13:30Z, just after the 13:00Z
  deadline. No timed-out item, no failure. Split still dropped; the e2e_pct question still open. MemAvailable 20.9
  GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T05:44Z: check 05:44Z
- B3 single lane 321/374 (53 left; 6 in the last 30 min); per-case estimate 7.0 h -> ~12:45Z, just before the 13:00Z
  deadline. No timed-out item, no failure. Split still dropped; the e2e_pct question still open. MemAvailable 20.2
  GiB, C: 48 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T06:06Z: 06:05Z B3 split started (user: e2e_pct is a clock field)
- Plan section 6: clock fields at, selection_s, e2e_pct (903359c9e; time corrected 7ec040194). The 21:02Z test run
  compared again (compare only, 05:49Z): e2e_pct recomputed from selection_s + stored test_s / stored universe_s
  equals the record in 20/20 variants (and the stored one's), 0 non-clock differences: EQUAL.
  abl262_b3split.py de06f4e4a, lanes/abl262_b3split.sh 6246e55fe, abl262_finish.py 267584970 (header: "taken with
  parallel lanes; not a timing").
- Single lane held at its gate, queue written (20 sympy instances), stopped 06:05:16Z and restarted by
  abl262_lanes.sh (try 2, its one restart) in split mode: claims from the front (22914, then 23117). Part lane 1
  started 06:05:35Z (MemAvailable 21.2 GiB), claims from the back (24909). Further lanes 10 min apart while
  MemAvailable >= 11.5 GiB; none once it is seen under 6 GiB.

## 2026-12-26T06:14Z: check 06:14Z
- B3 split: single lane (main) claimed 22914, 23117, 23191; part lane 1 on 24909; part lane 2 due 06:15Z
  (MemAvailable 18.0 GiB, over 11.5). B3 records 330 (+5 pytest cases in their section 5 states); 39 cases over 18
  instances left. At ~7 min per case: ~4.5 lane-hours -> with 2 lanes ~08:30Z, with more lanes earlier (each
  instance stays with one lane). No timed-out item, no failure. C: 49 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T06:44Z: check 06:44Z
- B3 split: part lanes 1-5 started 06:05, 06:15, 06:24, 06:34, 06:44Z (MemAvailable at start 21.2, 19.7, 17.0, 16.6,
  13.9 GiB); lane 6 due 06:54Z if MemAvailable >= 11.5 GiB (14.1 now). Records: main 334, parts 9. 26 cases over 13
  instances left (13 cases in the last 30 min) -> ~07:45Z to ~08:00Z, then the merge, the rebuilt case's merge and
  the finisher. No timed-out item, no failure. Load 5.1, C: 49 GB.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T07:14Z: check 07:14Z
- B3 split: lane 6 started 06:53Z (MemAvailable 14.4 GiB); the 6-lane cap reached, the memory floor never touched.
  Part lanes 2, 3, 1 ended (exit 0; 5, 6, 8 records) at 07:07, 07:11, 07:12Z, nothing left to claim. Records: main
  337, parts 28; 4 cases over 3 instances left, on main and lanes 4-6 -> ~07:40Z, then the single lane's merge, the
  rebuilt pytest case's merge and the finisher's write. No timed-out item, no failure.
- Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T07:38Z: 07:37Z ablation finished; ABLATION_V262.md written; replay started
- B3 split ended: part lanes 1-6 exit 0 (32 records), merged by the single lane (no case in two sources, every part
  record in the merged file); lane b3 exit 0 07:31:04Z, committed 8efc2584f; the admitted pytest-8428 merged
  1c7dfd2a8; B1 sympy records committed 9968218b5.
- abl262_finish.py: every lane finished, B1b merge check 196+92+7 = 295, B3 check 370+4+0 = 374 items (322/322
  cases); report written 07:32Z (120971b2b). The report did not say how the lanes ran (split, rebuild lanes):
  abl262_finish.py 16e01db53 adds that paragraph to the coverage section; rewritten 07:35Z: ABLATION_V262.md
  53e9b468b, ablation_v262_summary.json 1b40ecb4a, ABLATION_V262_SUMMARY.md f5c0ef0e3. No timed-out item in any lane.
- Order-in-file replay: v262.resume 07:36Z; abl262_lanes.sh started v262_rerun.py b1 sphinx 07:36:58Z (then xarray,
  dask, sqlalchemy, the 6 held-out projects, b1b, b3, orderinfile_cmp.py).
- Items 2 (CAUSES_ALL_TOOLS, 3 ValueRTS B1 sphinx cases to "test fails while recorded (established)") and 3 (the
  2,298 unpulled cloud files listed) started beside the replay as stored-data helpers (least change: they need no
  lane and do not wait on the replay).

## 2026-12-26T07:41Z: CAUSES_ALL_TOOLS: ValueRTS 3 B1 cases moved to "test fails while recorded (established)"
- 2026-12-26T07:40Z causes_update_1226.py (58fc5bf79) write: ValueRTS v2.6.0 B1 sphinx S 1156555fcc63, dcfaa98e8072, fdf5411c1c32 (test_import_native_module_stubs) moved from "not diagnosed" to "test fails while recorded (established)"; cited ORDER_DEPENDENT.md, RECORDER_ONLY_FAILURES.md, CALLFAIL_ALWAYS_REPLAY.md.
- Previous files kept: CAUSES_ALL_TOOLS.pre-20261226.md (5d8b4a555), explore_part8_causes.namerts_final.pre-20261226.json (61f49f688); new md 9170a7f66, json b53dfc7d8; pushed.
- Diff old vs new: only the 3 cases, ValueRTS not-diagnosed total 3 -> 0, one new per-cause row, and the dated note. Not diagnosed overall 108 -> 105 of 226 cases. Exploratory, stored data only.

## 2026-12-26T07:43Z: CLOUD_FILES_UNPULLED_1226 written (user's request of 26 Dec, item 3)
- Copies are on the PC: ~/proviso-work/cloud-results-1225, 2,298 files (cloud/trace10 1,084, cloud/design_audit 995, cloud/jobs 201, cloud_equiv 16, cloud/warm_pairs2 2), 830.8 MB; read only, none moved, changed or committed. Cloud not reached.
- 2 of the 2,298 (b1ct-sqlalchemy r62/r63 nrek job records) are byte-identical to files already committed 12-25 03:03Z; 2,296 are in no form in the repo.
- Newer row for the same pair and tool (per-kind definition in the md): 164 yes (133 nriso set-aside records, 16 old cloud_equiv runs, 7 design_audit smoke1, 6 trace10 identity-sqlalchemy, 2 b1ct datasette no-venv), 1,950 no, 184 n/a (183 trace10 identity caches + STOPPED_SPLIT marker).
- cloud_unpulled_1226.py e6fcef148, results/CLOUD_FILES_UNPULLED_1226.md 0c39f303d; pushed.

## 2026-12-26T07:44Z: check 07:44Z
- Order-in-file replay (one lane): B1 sphinx 13/50 since 07:36:58Z, ~50 s per item, checks equal -> sphinx ~08:15Z;
  then xarray, dask, sqlalchemy, 6 held-out, b1b, b3, orderinfile_cmp.py. Per-project ends given as each starts.
- Items 2 and 3 done: CAUSES_ALL_TOOLS.md 9170a7f66 (json b53dfc7d8, wrapper 58fc5bf79, kept copies 5d8b4a555,
  61f49f688); CLOUD_FILES_UNPULLED_1226.md 0c39f303d (script e6fcef148), 2,298 files on the PC, 2 already in the
  repo byte-identical.
- MemAvailable 22.1 GiB, C: 49 GB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T13:44Z: check 13:44Z, deadline report (13:00Z)
- The 13:00Z push and report were not made on time: no check ran between 07:44Z and 13:44Z. Everything finished by
  then had been pushed by its own lane; only the replay's partial B1b rows were not on the branch (pushed now).
- Items (1) ablation, (2) STATS_FINAL, (3) AUDIT_1225: done. (4): ORDERING_FOLLOWUP, cause file, cloud file list done;
  order-in-file replay not done: B1 and the 6 held-out projects done (exit 0, committed by 12:51Z), B1b at item
  221/295 (100 rows), B3 not started. 1,104 of 1,104 checks equal.
- B1b replay: 121 items without a row, the same three groups as the ablation (93 xarray + 21 seaborn: map's fixed
  commit in no worker tree; 7 pytest: original install not in uv's cache). The replay does not use the 22 exact
  rebuilds or the rebuilt pytest-8428 (B3), so its coverage will be lower than the ablation's; recorded, not acted on.
- MemAvailable 22.2 GiB, load 1.4, C: 50 GB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T14:14Z: check 14:14Z
- Order-in-file replay: B1b at item 276/295 (155 rows, all in the ablation's covered set; 121 without a row, reasons
  unchanged), sympy now, 19 left -> ~14:45Z; then B3 (374 items) and orderinfile_cmp.py. 1,159 of 1,159 checks equal.
- Open question to the user: whether the replay also runs the 22 B1b exact rebuilds and pytest-8428 (B3). Not done.
- MemAvailable 21.2 GiB, C: 50 GB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T14:41Z: 14:37Z order-in-file replay of the 23 rebuilt cases (user's go): all 23 not run
- The user's rule: reuse the admitted trees; a tree that is gone -> not run, no second rebuild. Checked before any run:
  all gone (the ablation's own lane scripts, abl262_rebuilt.sh and abl262_b3rebuilt.sh, deleted each tree after its
  run; no tree left is at one of the 23 commits). ABLATION_V262_PLAN.md section 7 baedaa0ac, dated, before any run.
- orderinfile_cmp.py 8b018a465: coverage per set (recorded, not reproducible, not run, in no group), equal rows per
  set, every differing row by name. Tested on copies: B1 608 of 608 and held-out 300 of 300 equal, B1b 161 of 161 so
  far, 0 differ. B1b ends at 174 + 92 + 29 = 295; B3 at 369 + 4 + 1 = 374.
- B3 has 366 stored order-in-file rows for 374 items: 8 flask cases (not counted) have no stored row to compare with.

## 2026-12-26T14:44Z: check 14:44Z
- Order-in-file replay: B1b at item 285/295 (164 rows, 10 sympy left, ~3 min each lately) -> ~15:15Z, then B3 (374
  items), then orderinfile_cmp.py. 1,168 of 1,168 checks equal, no new error. End watcher running.
- MemAvailable 21.7 GiB, C: 50 GB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T15:14Z: check 15:14Z
- Order-in-file replay: B1b ended 14:59Z (174 rows as expected, exit without a new error, committed 67f62daf2). B3
  started 14:59:37Z: 48/374 rows, no error. Rough end ~21:00Z: ~200 non-sympy cases at ~0.5 min (~1.7 h) and 123
  sympy cases at ~2 min as in B1b's sympy (~4 h). Then orderinfile_cmp.py. 1,226 of 1,226 checks equal.
- MemAvailable 22.0 GiB, C: 47 GB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T15:44Z: check 15:44Z
- Order-in-file replay: B3 110/374, no error (~2 cases per min); sympy (123 cases) not reached; rough end still ~21:00Z.
- orderinfile_cmp.py left out selection_s and selection_cold_s but still compared e2e_pct and e2e_cold_pct (B3's
  summary), which carry them: 101 of 102 B3 rows would have been listed as differing on those two fields only. Both
  are clock fields by the user's rule (plan section 6), so they are left out now, before the final comparison.
- One B3 row (xarray-6744, verified/20241001_nfactorial) has its check against v2.5.1 not equal (time_share, test_s;
  selection equal); the stored order-in-file row has the same check with the same values, so the rows are equal.
- MemAvailable 21.9 GiB, C: 47 GB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T16:14Z: check 16:14Z
- Order-in-file replay: B3 152/374 (seaborn, flask, xarray done; pylint 20/27), 42 in the last 30 min, no error; 144
  compared, 0 differ. Left: 7 pylint, 8 pytest, 84 sphinx (~17:25Z at this rate), 123 sympy (~2 min each as in B1b)
  -> ~21:30Z.
- MemAvailable 21.9 GiB, C: 46 GB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T16:44Z: check 16:44Z
- Order-in-file replay: B3 at item 238/374 (pylint done, sphinx 74/84), 233 rows then 236 a moment later; 228 compared
  with the stored rows, 0 differ. New errors: the 5 pytest cases whose base commit is in no B3 worker tree (11143,
  11160, 11178, 11217 = the 4 not reproducible; 8428 = the 1 not run), as expected. Left: 10 sphinx, 123 sympy
  (~2 min each as in B1b) -> ~21:00Z.
- MemAvailable 22.0 GiB, C: 46 GB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T17:14Z: check 17:14Z
- Order-in-file replay: B3 at item 261/374 (256 rows; 5 expected pytest errors), sphinx done, sympy started. Sympy's
  speed measured: ~5 min for an instance's first case, ~10 s for its others. left 113 cases, 48 instances, 261 min -> 21:35Z.
- 248 rows compared with the stored order-in-file rows, 0 differ. 9 rows have a v2.5.1 check that is not equal (8 on
  test_s/time_share only; sphinx-11445 enginelabs selects 445 instead of 444); the stored rows hold the same check with
  the same values, 9 of 9.
- MemAvailable 21.1 GiB, C: 46 GB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T17:22Z: RECORDING_PROCESSES.md updated (user; documentation only)
- 764ef6d3c: Track F recordings (4 processes, 23 of 23), final B1c counts per project (each pair's latest row: 362 pairs at 31, 295 at
  11), pylint and sympy all at 11; dated note at the top. No result row changed.

## 2026-12-26T17:25Z: request queued: disk inventory (user, 2026-12-27)
- After the replay and its comparison are pushed, and with nothing running: read-only inventory of disk use in WSL (free
  space, 30 largest folders with size and group 1-5) -> results/DISK_INVENTORY_1227.md, then stop. Nothing deleted.

## 2026-12-26T17:45Z: check 17:44Z: replay paused by its disk guard, C: 11.4 GB free
- C: fell from 46 GB (17:22Z) to 11.4 GB (17:45Z). Cause, seen read-only: VALORANT's files written 17:23-17:38Z under
  C:\Riot Games (33.13 GB in the last 75 min). Not WSL: no file over 200 MB written there in 45 min. No longer falling.
- v262_rerun.py waits by its own rule (C: 12.5 GiB or less) since 17:40:43Z, before sympy-21286 autocoderover; B3 at
  270/374 (265 rows; 257 compared, 0 differ). It goes on by itself above 12.5. Nothing deleted, nothing on Windows
  changed (user's item). Space freed inside WSL does not come back to C: without compaction, which is not allowed.
- Speed so far: 19 sympy cases, mean 156 s; 104 left -> ~4.5 h after it resumes. The disk inventory waits behind it.
- MemAvailable 21.7 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T18:14Z: check 18:14Z: replay running again, C: just above its limit
- C: 12.73 GiB free, so v262_rerun.py went on by itself (limit 12.5); B3 at item 271/374, 266 rows, 258 compared, 0
  differ. 103 sympy cases left at ~156 s -> ~22:45Z if it does not pause again; the margin is 0.23 GiB.
- Nothing changed on Windows. MemAvailable 21.5 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T18:44Z: check 18:44Z
- Order-in-file replay: B3 at item 280/374 (275 rows), no new error, no pause since 18:13Z; 267 compared, 0 differ.
  94 sympy cases left at ~161 s (the pause left out) -> ~22:55Z.
- C: steady at 12.73 GiB (limit 12.5). MemAvailable 20.7 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T19:14Z: check 19:14Z
- Order-in-file replay: B3 at item 284/374 (279 rows), no new error or pause; 271 compared, 0 differ. sympy-21567
  sweagent_gpt4o took 23 min; not a fault: its stored run took 36 min.
- Projection now from the stored run time of each case left, scaled by this run's speed: 90 left, ratio 0.87 on 33, 176 min -> 26 Dec 22:10Z; longest 7 min sympy__sympy-24370::test/20240728_sweagent_gp, 7 min sympy__sympy-21847::verified/20250807_mini-v1, 7 min sympy__sympy-21627::lite/20250104_patched_cod.
- C: 18.1 GiB free (user: VALORANT stays). MemAvailable 21.3 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T19:44Z: check 19:44Z
- Order-in-file replay: B3 286 rows, no pause; 278 have a stored row. From stored times: 83 left, ratio 0.91 on 40, 160 min -> 26 Dec 22:24Z; longest 8 min sympy__sympy-24370::test/20240728_sweagent_gp, 8 min sympy__sympy-21847::verified/20250807_mini-v1, 7 min sympy__sympy-21932::test/20240620_sweagent_cl.
- C: 18G free. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T20:14Z: check 20:14Z
- Order-in-file replay: B3 299 rows, no pause; 291 have a stored row. From stored times: 70 left, ratio 0.89 on 53, 125 min -> 26 Dec 22:19Z; longest 8 min sympy__sympy-24370::test/20240728_sweagent_gp, 7 min sympy__sympy-24066::verified/20250720_mini-v0, 7 min sympy__sympy-22914::verified/20250720_mini-v0.
- C: 18G free. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T20:44Z: check 20:44Z
- Order-in-file replay: B3 308 rows, no pause; 300 have a stored row. From stored times: 61 left, ratio 0.94 on 62, 109 min -> 26 Dec 22:33Z; longest 8 min sympy__sympy-24370::test/20240728_sweagent_gp, 7 min sympy__sympy-24066::verified/20250720_mini-v0, 7 min sympy__sympy-22914::verified/20250720_mini-v0.
- C: 18G free. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T21:14Z: check 21:14Z
- Order-in-file replay: B3 330 rows, no pause; 322 have a stored row. From stored times: 39 left, ratio 0.96 on 84, 86 min -> 26 Dec 22:40Z; longest 8 min sympy__sympy-24370::test/20240728_sweagent_gp, 8 min sympy__sympy-24066::verified/20250720_mini-v0, 7 min sympy__sympy-23191::lite/20241207_kodu_sonnet.
- C: 18G free. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T21:44Z: check 21:44Z
- Order-in-file replay: B3 340 rows, no pause; 332 have a stored row. From stored times: 29 left, ratio 0.96 on 94, 60 min -> 26 Dec 22:44Z; longest 8 min sympy__sympy-24370::test/20240728_sweagent_gp, 8 min sympy__sympy-24066::verified/20250720_mini-v0, 7 min sympy__sympy-24909::test/20240728_sweagent_gp.
- C: 18G free. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T22:14Z: check 22:14Z
- Order-in-file replay: B3 356 rows, no pause; 348 have a stored row. From stored times: 13 left, ratio 0.98 on 110, 38 min -> 26 Dec 22:52Z; longest 8 min sympy__sympy-24370::test/20240728_sweagent_gp, 7 min sympy__sympy-24909::test/20240728_sweagent_gp, 6 min sympy__sympy-24661::verified/20241106_navie-2.
- C: 18G free. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T22:44Z: check 22:44Z
- Order-in-file replay: B3 366 rows, no pause; 358 have a stored row. From stored times: 3 left, ratio 0.97 on 120, 8 min -> 26 Dec 22:52Z; longest 7 min sympy__sympy-24909::test/20240728_sweagent_gp, 1 min sympy__sympy-24661::verified/20250726_mini-v1, 0 min sympy__sympy-24723::test/20240728_sweagent_gp.
- C: 18G free. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T22:54Z: order-in-file replay finished; disk inventory written
- Replay ended 22:51Z, committed and pushed: ORDERINFILE_V262.md 0484775a5, stats/orderinfile_v262.json eac0390ef, B3 rows
  8c8396f77. Equal to the stored rows: B1 608 of 608, held-out 300 of 300, B1b 174 of 174, B3 361 of 361; 0 differ.
  Coverage: B1b 174 + 92 not reproducible + 29 not run = 295; B3 369 + 4 + 1 = 374; no case in no group.
- 27 B3 rows have a v2.5.1 check not equal; the stored rows hold the same check with the same values, 27 of 27.
- Disk inventory (user, read-only, nothing deleted): DISK_INVENTORY_1227.md 0b5b87e51, script 2311e90a6. C: 17.0 GiB
  free; WSL uses 290.4 GiB, 212.5 of them result files not in the repository (among the 30 largest folders).
- No evaluation job is running or queued. Cloud: still unreachable at 22:44Z.

## 2026-12-26T23:14Z: check 23:14Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 17191M free, MemAvailable
  22.7 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-26T23:44Z: check 23:44Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 17198M free, MemAvailable
  22.7 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-27T00:14Z: check 00:14Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 17198M free, MemAvailable
  22.7 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-27T00:44Z: check 00:44Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 17206M free, MemAvailable
  22.6 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-27T01:14Z: check 01:14Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 17200M free, MemAvailable
  22.7 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-27T01:44Z: check 01:44Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 17203M free, MemAvailable
  22.7 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-27T02:14Z: check 02:14Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 17200M free, MemAvailable
  22.6 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-27T02:44Z: check 02:44Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 17199M free, MemAvailable
  22.6 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-27T03:14Z: check 03:14Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 17199M free, MemAvailable
  22.6 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-27T03:44Z: check 03:44Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 17198M free, MemAvailable
  22.6 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-27T03:53Z: testmon trial on B1b pytest-11125, scenario R (user, 2026-12-27)

- Run on an environment copy; recording complete (3,404 of 3,404 base tests), 16 of 16 failing tests selected under both rules, 98.3% of test time. results/b1b/testmon-11125-trial-20261227/README.md. No stored row, table or statistic changed.
- First start failed before any test (invalid PATH given to systemd, ours); started again once.

## 2026-12-27T04:08Z: final statistics with the pytest-11125 testmon entry (user, 2026-12-27)

- results/stats/STATS_FINAL_20261227.md/.json written; as expected (B1b testmon 172 of 175 breaking, 181 of 184; share mean 40.0%, median 25.3%; Holm 0.0008); no decision changes against STATS_FINAL. Control without the entry equals stats_final.json. Old files unchanged.
- pytest 6.3, 7.0, 7.1, 7.2 environments: 39 B1b instances, none counted (38 no outcomes, 1 install error).

## 2026-12-27T04:14Z: check 04:14Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 16868M free, MemAvailable
  22.7 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-27T04:44Z: check 04:44Z
- No evaluation job running or queued (order-in-file replay ended 22:51Z). C: 16870M free, MemAvailable
  22.6 GiB. Cloud: still unreachable (ssh connect timeout).

## 2026-12-27T04:56Z: run shut down (user, 2026-12-27)

- All evaluation loops, watchers and monitors on the PC stopped (34 tmux sessions); no evaluation, test, git or copy process was running. Heartbeats, monitoring logs and night-watch checks end here. WSL itself still running. No result changed.
- proviso-resume.service still enabled: on the next WSL start it runs resume_all.sh and brings the loops back.
