# Morning report 2026-12-21 (night watch; kept current through the night)

Last updated: see the commit time. Details and the time of every decision: results/NIGHT_WATCH_1221.md.

## 1. Stop items waiting for you

None of the listed stop items. Two things wait for your go:
- PC: stopping the idle miss-causes unit mc-b1b-251 (it only waits behind the v2.5.1 ablation, not set up); the
  datasette re-record block and the paused PC lanes wait on it. The session's permission check refused the stop.
- Cloud: B1 xarray NameRTS (4 chunks, 109 GiB) frozen since 21:27Z by the 15 GiB floor; nothing killed. One job at a
  time is thawed when 16 GiB is free. Since 22:07Z it has not happened: the four chunks hold 105 GiB (anon, all
  mid-pair), 15.7 GiB is free, and the cloud is idle (credit spent without work). A lower floor, or stopping chunks
  mid-pair and rerunning B1 xarray's NameRTS one chunk at a time, is your call.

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

To be filled.

## 7. Decisions taken for you

See results/NIGHT_WATCH_1221.md (each with its time and commit).
