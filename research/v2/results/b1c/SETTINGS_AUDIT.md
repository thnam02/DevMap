# B1c: B1's per-project settings against the B1c driver (2026-12-21, user)

Read from B1's launchers on the PC (`b1run.sh`, `b1run_v25.sh`, `capped.sh`), `b1.py` and `pipeline.py`, and from the
environment and limits of the B1c processes running on the cloud at 16:33Z. `pipeline.env` builds the test runs'
environment from scratch (PATH, HOME, PYTHONDONTWRITEBYTECODE, PROVISO_PY, PYTHONPATH, TMPDIR), so no other variable
(locale, time zone, thread counts) of either machine reaches a test.

| Setting | B1 on the PC | B1c on the cloud, before | Projects | Action |
|---|---|---|---|---|
| TMPDIR | datasette: `/dev/shm/proviso-tmp-datasette/w<i>` (tmpfs) | `/tmp/proviso-tmp-b1c-datasette/r<rank>` (disk) | datasette | **Fixed** (b1c.py): `/dev/shm/proviso-tmp-datasette/r<rank>`; the run stops if that is not tmpfs. 2 rows superseded |
| TMPDIR | `/tmp/proviso-tmp-b1-<project>/w<i>` (disk) | `/tmp/proviso-tmp-b1c-<project>/r<rank>` (disk) | the other 8 | same (one folder per run) |
| One CPU per run | xarray: `B1_BIND_xarray=1`, each worker its own CPU | pinned, but ranks 3 and 6 were both on CPU 0 from 15:58Z (the scheduler forgot its pins when restarted) | xarray | **Fixed** (b1c_sched.py): pins read from the running jobs. Rank 3's row stands (its result does not depend on speed; base 1,404 s was measured before rank 6 started); rank 6 runs again |
| Malloc arenas | 96 (12 CPUs) | `MALLOC_ARENA_MAX=96` set on the unit but not passed to the tests | sqlglot | **Fixed** (b1c_sched.py, through `cloud/envpass.py`, as its equivalence check). No sqlglot run had started |
| Visible CPUs | 12 | 16 (12 by quota for sqlglot) | the 8 not pinned | **Fixed**: 12 CPUs allowed per run (6 cores). `os.cpu_count()` still reads the machine's count: not changed; the equivalence checks passed with 16 |
| Open files | 65,536 | 65,536 | all nine | same |
| Targets, pytest arguments, plugins, address-space cap, per-commit astroid | `b1.PROJECTS`, `pipeline.py` | the same code, imported unchanged | all nine | same |
| Packages | B1's hash | equal, checked at every pair | all nine | same |
| Python build | 3.12.16 / 3.13.18, SQLite 3.54.1, OpenSSL 3.5.9 | pygments, sqlglot, datasette, pylint: the PC's build. loguru, pvlib, seaborn, xarray, sphinx: the cloud's build of the same version (SQLite 3.55.0) | 5 projects | known difference, listed 2026-12-20; each project's equivalence check against B1 passed on it. Not changed |
| Suite limit | 1,800 s | 3,600 s | all nine | declared (B1C_PREREG.md) |
| Memory | 24 GiB for the whole unit | no unit limit (sqlglot: the PC's 24.3 GiB) | the other 8 | no run came near it (the job records' peak_gib); not changed |

PC (sqlalchemy, dask, sympy), same check: the B1c units ran at 1,024 open files (B1: 65,536). No output names "too many
open files" (24 pair folders) and test and failure counts match B1's, so the rows stand; b1c.py now raises the limit
itself, from each next run on. TMPDIR, CPUs (12) and suite limits are B1's.

From here on every row carries the settings in force (`settings`: tmpdir and its file system, open files, CPUs allowed,
CPU model).
