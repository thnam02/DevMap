# Morning report 2026-12-21 (night watch; kept current through the night)

Last updated: see the commit time. Details and the time of every decision: results/NIGHT_WATCH_1221.md.

## 0. Now (18:10Z, 23 December)

- Cloud tiers in force (B1C_PREREG.md 40d59ebd2). Tier 1 left: dask 49 of 58 pairs, sympy 47 of 52 (both at 11 workers),
  xarray 12 and pylint 4 flagged-tool reruns, the sqlalchemy trial, the 40-pair 11-against-31 comparison. Projected run-hours:
  tier 1 ~146 (+ up to 75 if the sqlalchemy losses vanish), tier 2 ~18-26, tier 3 ~219 (NameRTS ~119, EkstaP ~100), tier 4 ~27-52.
- Tier 3: the declared NameRTS inclusion rule (B1C_PREREG.md lines 30-35, applied 22 Dec) admits all 12 projects; none is "not run (cost)".
- sqlalchemy trial done (ValueRTS only, 11 workers, CPUs 30,31): kind B 77 -> 12 (rank 31) and 2302 -> 12 (rank 3), the same
  12 tests on both; kind C 32 -> 23 and 36 -> 21, mostly the same tests; GreenletImportTests 0 on both. Losses remain: no
  conclusion; rank 31 is repeated once dask and sympy have no run active (tmux sqlrepeat).
- pylint wildcard-import tests: fail whenever unittest_imports.py runs without tests/test_regr.py in the process (it puts
  tests/regrtest_data on sys.path), at pylint commits before upstream c0fe1c5cf (20 Sep 2024); the PC's maps are all post-fix.
- datasette test_homepage_sort_by_relationships: kind A (declared flaky); checker e7d32269c.
- C: disk (user, 23 Dec ~17:50Z): pulls rows-only (run outputs stay on the cloud), paused under 8 GiB free; ~6.9 GB of
  temporary trees, caches and cloud-verified copies deleted inside WSL (reused, C: does not rise); vhdx 334.18 GiB,
  +14.3 GiB since the 20 Dec compaction; the user turns hibernation off (powercfg /h off).
- PC: ablation and order-in-file replay with v2.6.2 written (v262_rerun.py, abl262.py, orderinfile_cmp.py, lanes/v262_jobs.sh),
  waiting in tmux v262jobs for C: above 12.5 GiB (now 12.39 GiB); nothing run yet.

## 1. Stop items waiting for you

None. Your 01:40Z decisions are carried out (night-watch log, "User decisions 2026-12-21"): mc-b1b-251 stopped and the
datasette re-record done (exit 0); the miss-causes loop no longer holds a unit while waiting; B1 xarray NameRTS
restarted two chunks at a time, with five SWE NameRTS jobs beside it and a deadlock rule in memguard; dask pinned to 12
CPUs and its check rerun. Open question for you: PLAN.md sections 10 and 10b fix no stop rule for the variants (see
section 2a).

## 2. Finished overnight

- Trace rows (all reproduced unless said): B1 on the PC: datasette 104, loguru 100, pvlib 100, pygments 104, pylint 100,
  seaborn 100, sphinx 100, sqlglot 104, dask 100, sqlalchemy 6 (3 pairs, identity rows); B1b on the PC: flask 10, pylint
  40; B3 on the PC: flask 8 (stored missing: no Track E selection), pylint 27. On the cloud: B1 sympy 100, B1 xarray
  100, B1b sympy 25, B1b seaborn 21, sphinx 85, xarray 107, pytest 7; B3 seaborn 31, sphinx 84 (83
  reproduced; 1 kept aside), xarray 93, pytest 8.
- Checks passed tonight: datasette (on the PC's Python build), flask (normaliser).
- Shared-state smoke: case 1 of 3 done (see 7).

## 2a. Trace complete (20:46Z) and the two cost simulations (safety tables first)

Trace rows by machine: results/trace10/MACHINES.md (all reproduced except: B3 sphinx-11503, kept aside; 8 B3 flask rows
without a stored Track E selection). sim10.py over 1,884 scenarios, 8 left out (0.42%).

Complete cases (missed_visible main; original rule in PRECISE_READERS_SAFETY.md):

| Bench | Scenario | Breaking cases | v2.6.0 default | main | strict | line-level estimate |
|---|---|---|---|---|---|---|
| B1 | F | 18 | 18 | 18 | 18 | 18 |
| B1 | S | 116 | 113 | 113 | 113 | 113 |
| B1b | R | 175 | 175 | 175 | 175 | 175 |
| B3 | A | 321 | 297 | 297 | 296 | 295 |

Failing tests dropped against v2.6.0 default: main 0; strict 6 (B3 sphinx, test_domain_cpp); line-level estimate 17
(all B3, testmon missed every one too). Reports: PRECISE_READERS.md, LINE_LEVEL_ESTIMATE.md.

## 3. Failed or retried

- B1b sympy NameRTS isolation: stopped 19:47Z for the same reason (65 GiB after init, 0 records).
- B1 sympy NameRTS isolation: stopped, cannot run (each pair needs ~195 GB: one live process per test file); recorded
  as did not run, as on the PC on 12-05. Stored one-process rows unchanged.
- False done markers (10:23Z trace units; nriso_full / nriso_full_b3 with 8 failed B3 flask cases): set aside, causes
  fixed, units redone or queued.

## 4. Equivalence verdicts now

sqlalchemy: ids match (identity rows identical, trace moved), 1 timing test differs.
Passed: B1 sqlglot (20:08Z, PC CPU count, memory and malloc arena count), B1 pylint (19:00Z), B1 datasette, loguru, pvlib, pygments, seaborn, sphinx, sympy, xarray; SWE flask, pytest, seaborn, sphinx,
sympy, xarray; held-out all 6. Running again: sqlalchemy (PC Python build), dask (alone). Still differs: SWE pylint 4175 (2 functional tests).

- dask (22:07Z, rerun with the arena setting): ids match on both pairs; pair 001f4d0a identical, pair 0194ef49 has 3
  thread tests failing only on the cloud ("can't start new thread"; limits compared, cause not found). DIFFERED; dask
  stays on the PC, where its trace is complete.

## 5. Running, estimates

- Trace complete 20:46Z; merged; both cost simulations done (section 2a).
- B1 sqlalchemy trace: after its check passes.
- Cloud disk: 39 GB free (warning line 40 GB); finished logs compressed.
- PC datasette re-record: its block waits for the miss-causes unit mc-b1b-251, which only waits behind the v2.5.1
  ablation (not set up) and will not end by itself. Stopping that idle unit needs your go.

## 6. Cloud hours and credit

B1c step-3 estimate (22 Dec ~13:00Z, results/b1c/ESTIMATE.md, b1c_estimate.py). Machine: c2d-standard-32 at USD 1.4528
per hour on demand (machine only; disk extra).
- ValueRTS + testmon: 163 cloud run-hours, about 13.8 cloud wall-hours (~USD 20). The PC adds about 30 wall-hours for
  dask and sympy (provisional: their lists are not frozen). That is about 1.3 days on the slower machine.
- Everything (with NameRTS, EkstaP, pytest-impacted and order-in-file): about 24 cloud wall-hours (~USD 35) and 54 PC
  wall-hours, about 2.2 days.
- Both are inside the stop rule (5 / 10 days). Step 4 runs on all pairs of the 10 frozen cloud projects from 12:59Z.

## 7. Decisions taken for you

See results/NIGHT_WATCH_1221.md (each with its time and commit).

## 8. Disks (user's questions, 2026-12-21 ~02:00Z)

- Cloud: enlargement to 500 GB pending in the console; cloud/diskgrow.sh grows the partition and filesystem online as
  soon as lsblk shows it. Use of the 206 GB: copied per-pair inputs 155 GiB, environments 15 GiB, job trees 8.7 GiB,
  NameRTS logs 3.9 GiB, the rest small.
- PC: C: went from 67.8 GB (your 17:13Z reading) to 30 GB by 17:48Z and stayed there. The WSL disk had only 5 GiB
  written since 15:34Z, and no other large file on C: changed. The WSL virtual disk is 319.9 GiB for 262 GiB of files
  (about 58 GiB free inside it). Removing files inside WSL would not return space to C: without a compaction.

## 9. Shared-state prototype (02:52Z)

Not adopted under the 12a rule; the 40 cases were not run (results/statedeps/SUMMARY.md).
- The closure and V1 are complete on smoke cases 1-2 but select 95% of the test time, more than order in file.
- V2-V4 lose case 2, and V4 loses case 1 as well. V3 is complete on case 1 at 85.5%, still above order in file (84.2%).
- Every missed failing test is reached in one hop, through hub cells written by sphinx's set-up code
  (SharedResult.cache, the domains' roles tables). The changed functions do not write those cells.
- Overhead: +31-33% against the 25% limit. About 20% looks reachable on sphinx with three changes that keep the
  record the same.
- Case 3 (sympy) hit the OOM limit at 2G during the normal recorder's run. Running it needs a higher limit.

## 10. Cloud priority, environment copies, sympy NameRTS, ordering (04:05Z)

- Audit and ordering before NameRTS (user ~03:40Z): cloud/loadguard.sh holds new NameRTS jobs while an audit job
  waits, pauses (freezes, nothing killed) the youngest NameRTS unit, then the youngest audit unit, while CPU demand
  stays over 16, and resumes audit units first. slot.sh gates on CPU demand (tasks running or ready), not the load
  average, which also counts disk waits. At 04:00Z all six NameRTS units were paused and the audit units alone made a
  demand of ~32 (each declares 1 CPU and uses about 3).
- Environment copies: second work root on the cloud, test ids equal on one pair per repository (TOOL_ADJUSTMENTS.md).
- Sympy NameRTS: B1 sympy blocked by memory (~195 GB per pair, 125 GiB machine). B1b sympy, then B3 sympy, first
  among NameRTS jobs once no audit job waits and 80 GiB is free; ~1.5 h per instance (72-min init measured once):
  B1b ~1.5-2 days, B3 sympy several days.
- Estimates: audit Part B and 9f-1: all but B3 sympy ~07:00Z, complete ~10:00-11:00Z. Ordering D table: B1 now, all
  but B3 sympy ~07:30Z, complete with the audit. NameRTS without sympy: ~20:00Z 12-21 to ~02:00Z 12-22.
- Ordering smoke (5 B1 cases, pvlib) sent; O2 from the trace and the stored maps for B1 (95 of 100 cases).

### Update 05:50Z (cloud)
- Design audit: 16 of 20 cloud units done, all exit 0; running B1 sqlalchemy c0, B1 sympy c0, B1b sympy, B3 sympy.
  PC: all 12 units done (exit 0; B3 flask 8 rows stored missing, kept aside as in the trace); held-out O2 runs started.
- B1b sympy NameRTS running since 05:46Z (it waited 05:20-05:46Z behind a hold marker; fixed). B3 sympy NameRTS
  follows it (cloud/sympy_next.sh). B1 sympy NameRTS: not started (memory, ~195 GB per pair vs 125 GiB); waits for
  your answer.
- NameRTS hold lifted 05:48Z (no audit job waits): the dask chunks and paused units resume by the load/memory rules.
- (user, ~05:55Z) B1 sympy NameRTS isolation: did not run (memory: 610 test files x ~320 MB, ~195 GB per pair, machine
  125 GiB); NameRTS's B1 sympy result is the stored single-process rows, labelled so. The paper reports isolated vs
  single-process where both ran (complete cases, no-failing-test-selected cases, test-time share).

### Update 06:15Z
- Design audit first part sent (results/audit/DESIGN_AUDIT.md): no candidate passes the bar (provisional, 4 projects
  pending). NameRTS isolated vs single-process: results/stats/NAMERTS_ISOLATED_VS_ONEPROCESS.md (partial).
- Held-out O2 rows: own folder results/ordering_heldout; 5 offline projects rerun after a hook fault (no stored row
  touched).
- 06:20Z: design audit regenerated with all projects but B3 sympy; still no candidate passes. NameRTS B1 dask chunk 3
  OOM-killed (machine-wide), retried once with a 24 GiB reserve.
- 06:50Z: held-out O2 rows complete (600); B1 dask NameRTS chunks 1 and 3 OOM-killed, each retried once; B3 sympy audit 84/123.
- 07:45Z: cost audit complete for Part B, 9f-1, 9f-3: no candidate passes. B1 dask NameRTS chunk 3 OOM-killed twice: failed, kept aside. ORDERING (all) running.
- 08:15Z: cloud NameRTS memory-bound (all 8 units frozen, 111 GiB held); dask chunk 1 stopped by the deadlock rule and requeued; ordering (all) still running.
- 08:45Z: ORDERING.md done and sent (primary: B1b and B3 significant after Holm, B1 and held-out not). Cloud memory recovered; NameRTS running.
- 11:25Z: B1c (confirmation set) declared (B1C_PREREG.md, pushed before any run); its plain runs started on the cloud
  11:20Z (10 units, waiting for NameRTS's memory to be released). Warm-base: PC replays done (1,168 rows, all
  identical); cloud replays running. C: 22 GB free; the PC's heavy writer (the replay lane) moved to the cloud.
- 11:50Z: B1c 5 of 10 cloud units running (memory held by frozen NameRTS); no row yet. Warm-base: B1b pylint and flask replays done on the cloud.
- 12:15Z: NameRTS stopped for B1c (user); B1c 8 of 10 running, CPU-bound; sympy B1c held (suite limit question to the user); no finished B1c pair yet besides 2 sympy timeouts.
- 12:50Z: B1c new starts stopped (projection over 3 days: cloud at least 2.1x slower per run as loaded; warm-base replays use 11 of 16 CPUs); 8 runs in flight continue; user asked.
- 13:05Z: B1c split (user): sqlalchemy, dask, sympy on the PC (6 at once), the nine others on the cloud (after the replays, 8 busy cores); earlier timeout/crash rows superseded.
- 13:20Z: NameRTS restarted through a gap in the cloud hold (3 jobs, 13:01-13:14Z); gap closed, stopped and requeued. B1c: PC 6 runs; cloud waiting for the replays.
- 13:50Z: cloud B1c blocked by 4 void runs of the moved projects (asked the user); xarray test_push_dask crashes at two commits on the cloud; PC 6 runs, no row yet.
- 14:05Z: leftover cloud runs stopped (sympy r0, r1; sqlalchemy r3, r4 had already timed out); nine cloud projects started (seaborn, xarray pinned).
- 14:20Z: PC B1c 4 rows (sympy 2 ok, 1 breaking; dask 2 ok), base times within 6% of B1; cloud 6 B1c runs, 1 candidate finished.
- 14:50Z: B1c rows: PC 8 (all eligible, 1 breaking), cloud 4 of the nine (all eligible); xarray pinned reruns still running.
- 15:20Z: xarray pinned reruns pass (crash was load; xarray stays on the cloud). pylint env-check fault (B1's astroid sync) fixed, 13 error rows superseded, pylint one at a time. Rows: PC 10, cloud 9-project 9.
- Correction 15:25Z: cloud rows of the nine at 15:20Z: 8, not 9.
- 15:55Z: slowdown cloud vs PC 1.8-2.8x (datasette 14.5x, asked); projection plain runs PC 27-108 h (~69 h at current breaking rates), cloud 27-108 h; step-3 estimate pending.
- 16:20Z: rows PC 16 (2 breaking), cloud 16 of the nine (5 breaking); datasette question open.
- 16:50Z: cloud stopped cleanly for c2d-standard-32 (RESUME_C2D.md); datasette TMPDIR fault fixed; 21 old-machine plain runs superseded. Warm-base: the two differing rows are explained (sphinx-11503 does not reproduce in v2.6.0 itself; pylint-4492 was a harness path fault of the cloud replay); 20 pylint rows being replayed; B3 sympy 10 rows left.
- 17:45Z: cloud runs again (c2d-standard-32, NameRTS held); warm-base evidence complete, waits for the user's decision; projection in NIGHT_WATCH_1221.md 17:45Z.
- 12-22 22:45Z: B1c step 4 (ValueRTS + testmon): cloud 8 of 10 projects complete, sqlalchemy 34/56, xarray 31/56, 130 h;
  PC (dask, sympy, lists frozen 12-22) first two pairs each ok, dask 2/58 and sympy 2/52. Later rounds (order-in-file,
  pytest-impacted, NameRTS, EkstaP) off since 20:30Z (nrek round overwrote 46 datasette selection files; rerun of the
  21 pairs asked). NameRTS isolation left out (three-stop rule): B1b sympy, B1 dask, B1 xarray, B3 sympy; their
  NameRTS result is the stored single-process rows (NAMERTS_ISOLATED_VS_ONEPROCESS.md). Track F V262 complete.
- 12-23 02:44Z: dask and sympy move to the cloud (user, amendment in B1C_PREREG.md): PC holds new starts since 02:20Z;
  sympy's 52 plain runs being redone on the cloud (8 running); dask's check on the c2d machine running (dask moves only
  if it passes). datasette's 21 overwritten pairs queued for rerun. Reports sent: PAIR_LISTS.md, NameRTS table, V262.md.
- 12-23 03:14Z: dask's check on the c2d machine EQUAL (03:10Z); dask and sympy both moved, 102 plain runs to redo on the
  cloud. PC runs no B1c pairs. Cloud step 4: 7 of 10 projects complete, datasette reruns under way.
- 12-23 03:45Z: cloud at the 16-run cap; sympy plain runs due ~04:00Z; datasette reruns 20 of 21 done; no faults.
- 12-23 04:17Z: sympy plain r0-r7 equal to the PC walk (breaking 2 of 8 on both), ~20% slower; second CPU set for the moved
  projects once the last 4 long runs end. datasette reruns done; cloud step 4: 8 of 10 projects complete.
- 12-23 04:44Z: cloud step 4 for the ten cloud projects at 649/650 (sqlalchemy r63 running); xarray complete. dask/sympy
  plain runs: 8 running, 94 queued; set B opens when r63 ends (~05:00-05:20Z).
- correction to the line above: 546 of 547 pairs (657 less dask 58 and sympy 52), not 649/650.
- 12-23 05:15Z: cloud step 4 complete for the ten cloud projects (547/547, 04:52Z). dask/sympy plain runs: 16 redone, all
  equal to the PC walk; 16 running, 78 to start; done ~10:30-11:00Z, then their ValueRTS + testmon. NameRTS queue empty.
