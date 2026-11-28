# ValueRTS-only redo: universe, testmon, TDAD, environments, time on all cores (2026-11-29)

Prepared, not run. `research/v2/valuerts_only.py`, from the frozen tool checkout chosen for the redo.

## Universe: P's plain run

Decision 2026-11-29, after `results/UNIVERSE_AUDIT.md` (0 ground-truth errors; the map only ever has extra tests).
The universe is the set of tests with an outcome in P's plain run (`base_outcomes.json`), minus tests failing (or in
files failing to collect) at P (`b1.universe_at(..., "plain")`). Universe tests that the map lacks count as selected by
ValueRTS and its variants. The row lists them in `universe_map_missing`. Every row records its definition in `universe_def`
(a row without the field is "map").

| Rows | Universe until the redo | Why |
|---|---|---|
| B1 sqlglot, pygments, datasette, loguru, pvlib, pylint | map | finished before the decision |
| B1 seaborn | map | started 2026-11-28 17:01Z on the old code, so it keeps one definition for the project |
| B1 sympy, and the held sphinx, xarray, dask, sqlalchemy | plain | first project boundary after the decision is sympy |
| B1b, all seven repositories | map | instances are taken round-robin over (repository, version) groups, and all seven repositories had rows, so no repository boundary was left |

The B1 and B1b reports (`results/b1/report.md`, `results/b1b/report.md`) state each project's definition until every
row is redone.

**In the redo**, every row is scored on the plain-run universe, whatever the stored row used (the stored definition and
size are kept in `universe_stored`):
- The reproduction check (rerun selection gives the stored selected count, files and missed tests) runs on the stored
  universe.
- A tool that passes gets its numbers on the plain-run universe (selected, files, time, missed, SafeR). Where they
  differ, the stored numbers stay beside them (`stored`).
- A tool that fails keeps its stored numbers, marked with the universe they are on (`numbers_universe`).
- Confirmed failures are cut to the new universe (any outside it are listed in `failing_outside_universe`). A failing
  test inside it that the stored row had left out as a "new test" is listed in `failing_unconfirmed` and not counted,
  since no test is run. The audit predicts none.

Checks, no test run:
- **sqlglot, 2 pairs** (maps from the self-test; `valuerts-v2.3.2-plainu/rows.jsonl`): universes identical (1321,
  1320). Everything matches the self-test, and the counts per tool are the same.
- **pygments, 1 pair**, on its stored map (a logic check only; `valuerts-check-plainu-stored/rows.jsonl`): the universe
  drops from 5343 to 5339 (the 4 snippet ids).
  - ValueRTS selects 3 instead of 4: one of its tests was a map-only id.
  - run_all, NameRTS and EkstaP are re-scored on 5339.
  - TDAD is not re-scored: its files went from 5 to 4 on the stored universe, which is the nondeterminism below.
  - testmon is not re-scored (environment, below).
  - No confirmed failure falls outside the universe.

## testmon: not re-scored where its data cannot be reproduced

`results/TESTMON_ENV_CHECK.md` compares each pair's stored testmon environment with the current one of the interpreter
the pair ran with. Nothing is run and nothing is recorded anew.

- **Not reproducible:**
  - B1 sqlglot (52 of 52 pairs) and B1 pygments (52 of 52).
  - The shared venv gained httpx 0.29 and httpcore 1.0 after they recorded (installed for datasette's re-run), so
    testmon would select the whole suite.
  - testmon stays "not re-scored" there in the redo.
- **Reproducible:**
  - B1 datasette, loguru, pvlib, pylint and seaborn (so far).
  - Every B1b repository: seaborn, flask, xarray, pylint, pytest, sphinx.
  - Two B1b instances have no saved testmon data.
  - In B1b only the project's own editable version differs from the interpreter's current state; the redo builds the
    instance's tree again.

## TDAD

Re-scored where the re-indexed selection matches the stored row on selected count, files and missed tests. The row then
says that membership could not be verified test by test. Otherwise TDAD is "not re-scored" for that pair, and the pair
is listed.

TDAD's selection is not deterministic at its cap of 50: indexing the same commit twice gave identical selections in 5 of
10 pair-scenarios (`VALUERTS_ONLY_SELFTEST.md`).

## Environments: one per project

| Project | Interpreter | Own environment? |
|---|---|---|
| sqlglot, pygments, datasette (finished) | shared `proviso-work/venv` (Python 3.12) | no; this is where the httpx install changed the environment |
| loguru, pvlib, pylint, seaborn (finished or running) | `nrbench-venvs/<project>` (Python 3.13) | yes |
| sympy | `nrbench-venvs/sympy` | yes, already |
| sphinx, xarray, dask (held) | `nrbench-venvs/<project>` | yes, already |
| sqlalchemy (held) | was the shared venv; now `nrbench-venvs/sqlalchemy` (Python 3.12.16) | yes, since 2026-11-29 (see below) |
| B1b | `swe/envs/<repo>__<version>` | yes, one per (repository, version) |

**sqlalchemy:**
- The new venv is a package-for-package clone of the shared venv's 87 packages. Its freeze and testmon's environment
  string are identical to the shared venv's.
- The B1 launcher (`~/proviso-logs/bin/b1run.sh`) now points sqlalchemy at it. The file was replaced atomically; the
  running B1 chain keeps reading its own copy.
- Nothing else uses this venv.

**Constraints on the redo:**
- No interpreter has Proviso installed (it comes from the checkout on the path), so switching the tool version changes
  no environment.
- **pylint:** the per-pair sync step installs the commit's pinned astroid into the pylint venv. So the redo of pylint must
  not run while any other job uses that venv.
- **B1b:** the redo installs nothing; the instance's tree comes first on the path, as in `rescore_v232`.

## Time for the full redo on all 12 cores

Per pair:
- a new map recording (as measured in the row, with 4 cores per recording);
- a TDAD re-index;
- every tool's selection step for each scenario (ValueRTS cold and warm, its ablation variants, traditional, testmon,
  NameRTS, EkstaP, TDAD);
- about 30 s for trees and copies (60 s in B1b, which rebuilds the fixed commit).

No test runs. The times come from the stored rows. Those were measured with B1, B1b and the ablation sharing the
machine, so take them as ±30%.

A lane is one `valuerts_only.py` process with `PROVISO_WORKERS=4`. Three lanes fill the 12 cores (projects in separate
lanes; the tool's work folders are per project).

| Benchmark | Project | Pairs | Recording (h) | Selections + TDAD index + trees (h) | Lane time (h) |
|---|---|---|---|---|---|
| B1 | sqlglot | 52 | 1.64 | 1.16 | 2.8 |
| B1 | pygments | 52 | 3.74 | 0.87 | 4.6 |
| B1 | datasette | 52 | 1.26 | 1.14 | 2.4 |
| B1 | loguru | 50 | 0.46 | 0.55 | 1.0 |
| B1 | pvlib | 50 | 0.74 | 0.68 | 1.4 |
| B1 | pylint | 50 | 1.35 | 0.73 | 2.1 |
| B1 | seaborn (projected from 6 pairs to 50) | 50 | 2.0 | 0.8 | 2.8 |
| B1b | seaborn | 21 | 1.12 | 0.41 | 1.5 |
| B1b | flask | 10 | 0.01 | 0.18 | 0.2 |
| B1b | xarray | 107 | 2.30 | 2.52 | 4.8 |
| B1b | pylint | 36 | 0.74 | 0.78 | 1.5 |
| B1b | pytest (7 finished so far) | 7 | 0.11 | 0.14 | 0.3 |
| B1b | sphinx (34 finished so far) | 34 | 0.55 | 0.71 | 1.3 |

- **Total:** about 27 lane-hours, so about 9 to 10 hours of wall time in three lanes on all 12 cores.
- **Not included:**
  - sympy (B1, and B1b's 85 instances);
  - B1b's other unfinished instances;
  - the held projects, which will run on the plain-run universe from the start and need no redo.
- **pylint:** its redo needs the pylint venv to itself (above).
