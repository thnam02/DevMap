# Morning report 2026-12-21 (night watch; kept current through the night)

Last updated: see the commit time. Details and the time of every decision: results/NIGHT_WATCH_1221.md.

## 1. Stop items waiting for you

None so far.

## 2. Finished overnight

- Trace rows (all reproduced unless said): B1 on the PC: datasette 104, loguru 100, pvlib 100, pygments 104, pylint 100,
  seaborn 100, sphinx 100, sqlglot 104, dask 100, sqlalchemy 6 (3 pairs, identity rows); B1b on the PC: flask 10, pylint
  40; B3 on the PC: flask 8 (stored missing: no Track E selection), pylint 27. On the cloud: B1 sympy 100, B1 xarray
  100, B1b sympy 25, B1b seaborn 21, sphinx 85, xarray 107, pytest 7; B3 seaborn 31, sphinx 84 (83
  reproduced; 1 kept aside), xarray 93, pytest 8.
- Checks passed tonight: datasette (on the PC's Python build), flask (normaliser).
- Shared-state smoke: case 1 of 3 done (see 7).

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

## 5. Running, estimates

- B3 sympy trace complete on the cloud (123, all reproduced). B1 sqlalchemy trace on the cloud since 19:44Z (49 pairs,
  3 chunks; its 3 PC pairs identical on the cloud). The trace merge and both cost simulations start when it ends.
- B1 sqlalchemy trace: after its check passes.
- Cloud disk: 39 GB free (warning line 40 GB); finished logs compressed.
- PC datasette re-record: its block waits for the miss-causes unit mc-b1b-251, which only waits behind the v2.5.1
  ablation (not set up) and will not end by itself. Stopping that idle unit needs your go.

## 6. Cloud hours and credit

To be filled.

## 7. Decisions taken for you

See results/NIGHT_WATCH_1221.md (each with its time and commit).
