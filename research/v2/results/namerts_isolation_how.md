## How the set-up ran (user, 2026-12-05)

NameRTS's set-up is its initial instrumented run of the suite at the base, `NameBDP.get_tests_to_run(init=True)` and
then `run_and_update`. It runs pytest through `EkstaziP.run_and_catch_dep` (src/framework.py):

```python
if self.use_isolation and self.pool_size != 1:
    pool_size = min(self.pool_size, len(tests_to_run))
    subprocess_run([f"cd {self.project_path} && "
                    f"conda run -n {self.conda_env_name} bash -c 'xargs -a {tests_to_run_file} {test_command} -n {pool_size} --dist=isolation'"])
else:
    subprocess_run([f"cd {self.project_path} && "
                    f"conda run -n {self.conda_env_name} bash -c 'xargs -a {tests_to_run_file} {test_command}'"])
```

`test_command` comes from `get_test_command` (src/config.py) and depends on the repository path:
- seaborn: `pytest -k "not test_load_datasets and not test_load_cached_datasets"`;
- sphinx: `pytest -k "not test_build_linkcheck"`;
- every other project: `pytest`.

**In our harness.**
- `namerts_driver.py` builds NameBDP with `use_isolation=True` and `n=NAMERTS_WORKERS`.
- Every run script sets `NAMERTS_WORKERS=1`: b1run_v25.sh, b1b_run_v25.sh, heldout_lane.sh and every side or rerun
  script. So `pool_size != 1` is false, and every set-up took the second branch: **one pytest process, no
  pytest-xdist, no isolation**.
- NameRTS logs each command. Every "Running" line in every project's `nr-logs` is of this form: 0 isolated runs among
  B1, B1b, held-out networkx and the held-out checks. For example, dask (B1):
  ```
  Running cd /home/thnam/proviso-work/v2/dask/trees/b1-nr-w0 && conda run -n local bash -c 'xargs -a tests_to_run.txt pytest'.
  ```
  and sphinx (B1 and B1b; the path contains "sphinx", so NameRTS's own `-k` filter applied):
  ```
  Running cd /home/thnam/proviso-work/v2/sphinx/trees/b1-nr-w2 && conda run -n local bash -c 'xargs -a tests_to_run.txt pytest -k "not test_build_linkcheck"'.
  ```
- `conda run -n local` is our stand-in (`nrts-bin/conda`); it runs the command directly in the project's environment.
- Seaborn's runs got NameRTS's own `-k` filter in the same way.
- EkstaP uses the same `EkstaziP` class and the same `NAMERTS_WORKERS`, so its set-up was one process too.

**NameRTS's own scripts.**
- `python -m src.evaluate --approach namerts` (readme) calls `test_all`, which passes `n = ISOLATION_MULTIPROC_N[repo]`
  and NameBDP's default `use_isolation=True`. Each project's set-up is therefore:
  ```
  cd <repo> && conda run -n <env> bash -c 'xargs -a tests_to_run.txt <test_command> -n <min(n, test files)> --dist=isolation'
  ```
- The pool n per project (src/config.py):

  | Project | NameRTS's n | NameRTS's own set-up | Ours (all stored runs) |
  |---|---|---|---|
  | sympy | 50 | `pytest -n 50 --dist=isolation` | `pytest` |
  | dask, xarray, loguru | 40 | `pytest -n 40 --dist=isolation` | `pytest` |
  | sphinx | 30 | `pytest -k "not test_build_linkcheck" -n 30 --dist=isolation` | `pytest -k "not test_build_linkcheck"` |
  | seaborn | 30 | `pytest -k "not test_load_datasets and not test_load_cached_datasets" -n 30 --dist=isolation` | the same without `-n 30 --dist=isolation` |
  | pvlib | 30 | `pytest -n 30 --dist=isolation` | `pytest` |
  | pylint | 1 | `pytest` (no isolation: n = 1) | `pytest` (**the same**) |
  | sklearn, mpl | 40 | (not in our benchmarks) | — |
  | datasette, pygments, sqlalchemy, sqlglot; B1b flask, pytest; held-out (networkx, boto3, packaging, urllib3, s3transfer, fsspec) | not configured | NameBDP's default `n=60`: `pytest -n 60 --dist=isolation` | `pytest` |

- `--dist=isolation` is NameRTS's own pytest-xdist scheduler (`src/pytest-xdist-isolation`, `IsolatedScheduler`).
  Each test file runs in a worker process of its own, and the worker is shut down when that file is done. A
  replacement worker is started (it collects the test list again), and the other workers wait pre-started so that the
  next file can start at once.
- Files therefore run one after another, each in a fresh process. The pool size sets how many workers are pre-started,
  not which process runs a file.

**Why it matters for NameRTS's results.**
- NameRTS records a test file's dependencies while that file runs (`use_critical`, `dynamic_deps`).
- In one process, a module that an earlier test file already imported is not imported again. So a later file can
  record fewer dependencies than it has.
- With isolation, every file starts from a fresh interpreter.

**The pilot.**
- `NAMERTS_WORKERS=2`: the smallest pool that takes the isolation branch. The side lane has 1 CPU and 2 GB; NameRTS's
  30-50 pre-started workers would not fit.
- Pylint is not in the pilot: NameRTS's own configuration runs it without isolation, exactly as our runs did.
