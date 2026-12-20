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

- B1 sympy NameRTS isolation: stopped, cannot run (each pair needs ~195 GB: one live process per test file); recorded
  as did not run, as on the PC on 12-05. Stored one-process rows unchanged.
- False done markers (10:23Z trace units; nriso_full / nriso_full_b3 with 8 failed B3 flask cases): set aside, causes
  fixed, units redone or queued.

## 4. Equivalence verdicts now

Passed: B1 pylint (19:00Z), B1 datasette, loguru, pvlib, pygments, seaborn, sphinx, sympy, xarray; SWE flask, pytest, seaborn, sphinx,
sympy, xarray; held-out all 6. Running again: sqlglot (PC CPU count and memory for DuckDB), sqlalchemy (PC Python build), dask (alone).
sqlglot: cause found (malloc arenas, see TOOL_ADJUSTMENTS.md), rerun with the PC's arena count. Still differs: SWE pylint 4175 (2 functional tests).

## 5. Running, estimates

- B3 sympy trace on the cloud: 103 of 123 rows at 19:15Z, all reproduced; last chunk (s2) ends about 19:30Z.
- B1 sqlalchemy trace: after its check passes.
- Cloud disk: 39 GB free (warning line 40 GB); finished logs compressed.
- PC datasette re-record: waits for the miss-causes unit (mc-b1b-251, since 16:12Z) to end.

## 6. Cloud hours and credit

To be filled.

## 7. Decisions taken for you

See results/NIGHT_WATCH_1221.md (each with its time and commit).
