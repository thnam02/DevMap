# Held-out projects: selection by a fixed rule

> **Final, confirmed by the user on 2026-12-02**: networkx, boto3, packaging, urllib3, s3transfer, fsspec, in that order. From this commit on the list and the criteria do not change. Held-out runs start only after B1 sqlalchemy and xarray, on the main slice, in list order, with the B1 protocol (50 pairs, scenarios S and F, all six tools, plain-run universe, v2.5.1); before the first one, the no-change check and the "every tool ran" check are run on it and reported. A miss or cost problem on a held-out project is diagnosed and reported; the tool is not changed.

Written 2026-12-02 15:11Z by `research/v2/heldout_select.py` (walk) and `heldout_write.py`. Plain test suites only: no ValueRTS, testmon, NameRTS, EkstaP or TDAD run on any candidate, no map recorded; a candidate's source was read only for the criteria (language bytes, build and pytest configuration, test file names, test dependency declarations). Fixed date: 2026-12-01T00:00:00Z; commits, releases and dependencies (`uv --exclude-newer`) are taken before it.

## Rule as applied

- **C1** Python is the language with the most bytes among tracked source-code files; pytest is configured (pyproject `[tool.pytest]`, pytest.ini, setup.cfg `[tool:pytest]`, tox.ini), or there is a conftest.py, or the noxfile or a CI workflow runs pytest.
- **C2** Every wheel of the latest release before the fixed date is `none-any`. Otherwise: a build backend that always compiles (meson-python, maturin, scikit-build-core, setuptools-rust, py-build-cmake) fails; any other backend has a wheel built from the default branch at the fixed date with no build options, and passes only if that wheel is `none-any`.
- **C3** At least 20 test files (pytest's default names `test_*.py`, `*_test.py`); the plain suite at the newest qualifying commit, offline, takes over 30 s here (side slice, nice 19).
- **C4** The suite runs at the newest qualifying commit online and offline (a network namespace with loopback only). A test that passes online and fails offline with a network error (DNS, connection, URL errors) fails C4.
- **C5** The repository is not in the exclusion list below, and the package is not pytest, a pytest-dev project or a pytest plugin (name `pytest-*`, or the classifier `Framework :: Pytest`).
- **C6** Python 3.12. The 50 most recent qualifying commits: first-parent history of the default branch before the fixed date, each with its first parent, changing at least one non-test `.py` file (a test path: a `test`/`tests`/`testing` directory, `test_*.py`, `*_test.py`, `conftest.py`). One environment, built at the newest of them: the project editable with its test extras (`test`, `tests`, `testing`), dependency groups of those names and requirements files with `test` in the name, plus pytest; if it declares none of these, its `dev` ones. At the newest and at the oldest commit (the project reinstalled there, same environment) it installs, pytest collects tests, and at most 10% of the tests that ran fail (failed + errors over passed + failed + errors), offline. `pytest -p no:cacheprovider -p no:randomly --continue-on-collection-errors` with the project's own configuration, serial unless that configuration says otherwise, limit 3600 s. "Building" was checked at the two ends; the pairs between are checked by the later runs (step 4).
- **C7** (added 2026-12-02 by the user, applied to every candidate from then on) The plain suite finishes within 3600 s at the newest and at the oldest qualifying commit, offline. Reason: feasibility on one machine; decided before any tool ran on any candidate. setuptools (rank 10) is excluded by it.
- **C8** (added 2026-12-02 by the user, decided before any tool ran on any candidate) The project's build configuration (pyproject.toml, setup.py or setup.cfg) is at the root of its repository; source in a subfolder (src/, lib/) is fine. A project that is one directory of a larger repository fails C8: the tool's documented limit since v2.2 is that the project is the whole git repository.
- **Order** (2026-12-02): the criteria are evaluated in order, C1 to C8, before any judgement call; the first that fails is recorded (the suite runs for C3's time, C4, C6 and C7 happen only for a candidate that passes the cheap ones). Candidates checked before that date keep the result recorded then.
- **C0** (added 2026-12-02 by the user, decided before any tool ran on any candidate) The package's PyPI metadata names a source repository; without one no criterion can be checked (protobuf, rank 32, fails it).
- **Test dependencies** (2026-12-02): a lock file next to its source file (`requirements-dev-lock.txt` beside `requirements-dev.txt`) is not installed together with it, since the two can pin different versions; the source file is used.
- **Judgement calls**: none remain (2026-12-02). A check that could not be carried out at all stops the walk with its error.

## C5: exclusion list

Built from the repository: every GitHub repository named in `research/` by URL or as an instance id (`owner__repo-N`), B1 (`b1.PROJECTS`), B1b (`results/b1b-*`), NameRTS's benchmark (`nrbench.py` and the paper's list); plus pytest, pytest-dev projects and pytest plugins.

| Repository | Why | Named in (first files) |
|---|---|---|
| dask/dask | repository URL in research/; NameRTS's benchmark (paper/main.tex); NameRTS's benchmark (nrbench.py); B1 | `research/v2/nrbench.py`, `paper/main.tex` |
| delgan/loguru | repository URL in research/; NameRTS's benchmark (paper/main.tex); NameRTS's benchmark (nrbench.py); B1 | `research/v2/namerts_repro.py`, `research/v2/nrbench.py` |
| matplotlib/matplotlib | NameRTS's benchmark (paper/main.tex) | `paper/main.tex` |
| mwaskom/seaborn | instance id in research/; repository URL in research/; NameRTS's benchmark (paper/main.tex); NameRTS's benchmark (nrbench.py); B1; B1b | `research/agent/results-gate-haiku/cases.jsonl`, `research/agent/results-gate/cases.jsonl` |
| pallets/flask | instance id in research/; B1b | `research/agent/results-swe-pilot/results.jsonl`, `research/v2/results/b1b/BASE_FAILURES.md` |
| pepealonso95/tdad | repository URL in research/ | `research/v2/run_overnight.sh`, `research/v2/tdad_select.py` |
| psf/requests | instance id in research/ | `research/v2/results/importtime_agent_all.jsonl`, `research/v2/results/swe/container_probe/probe.jsonl` |
| pvlib/pvlib-python | repository URL in research/; NameRTS's benchmark (paper/main.tex); NameRTS's benchmark (nrbench.py); B1 | `research/v2/nrbench.py`, `paper/main.tex` |
| pydata/xarray | instance id in research/; repository URL in research/; NameRTS's benchmark (paper/main.tex); NameRTS's benchmark (nrbench.py); B1; B1b | `research/agent/results-gate-haiku/cases.jsonl`, `research/agent/results-gate-haiku/rejected.tsv` |
| pygments/pygments | repository URL in research/; B1 | `research/v2/pipeline.py`, `research/v2/results/b1/pygments` |
| pylint-dev/pylint | instance id in research/; repository URL in research/; NameRTS's benchmark (paper/main.tex); NameRTS's benchmark (nrbench.py); B1; B1b | `research/agent/results-gate-haiku/cases.jsonl`, `research/agent/results-gate-haiku/rejected.tsv` |
| pytest-dev/pytest | instance id in research/; B1b | `research/agent/results-gate-haiku/cases.jsonl`, `research/agent/results-gate/cases.jsonl` |
| scikit-learn/scikit-learn | NameRTS's benchmark (paper/main.tex) | `paper/main.tex` |
| simonw/datasette | repository URL in research/; B1 | `research/v2/pipeline.py`, `research/v2/results/b1/datasette` |
| simonw/datasette-render-markdown | repository URL in research/ | `research/v2/results/datasette/ablate-off-snapshot.w5.jsonl`, `research/v2/results/datasette/ablate-off-snapshot.w6.jsonl` |
| sphinx-doc/sphinx | instance id in research/; repository URL in research/; NameRTS's benchmark (paper/main.tex); NameRTS's benchmark (nrbench.py); B1; B1b | `research/agent/results-gate-haiku/cases.jsonl`, `research/agent/results-gate-haiku/rejected.tsv` |
| sqlalchemy/sqlalchemy | repository URL in research/; B1 | `research/v2/pipeline.py`, `research/v2/results/b1/sqlalchemy` |
| swe-bench/experiments | repository URL in research/ | `research/v2/swe_regressions.py` |
| sympy/sympy | repository URL in research/; instance id in research/; NameRTS's benchmark (paper/main.tex); NameRTS's benchmark (nrbench.py); B1; B1b | `research/v2/namerts_repro.py`, `research/v2/nrbench.py` |
| tobymao/sqlglot | repository URL in research/; B1 | `research/agent/eval/tasks/03744a2a83-fix-hive-spark-parse-alter-table-replace.json`, `research/agent/eval/tasks/1e6c6c58e1-fix-tsql-stop-json-query-json-value-doub.json` |
| zju-ctag/namerts | repository URL in research/ | `research/v2/namerts_driver.py`, `research/v2/nrbench.py` |

Not excluded: a project named in `research/` only by its bare package name (a dependency pin, a requirements line, a test or module name, prose), not by its repository or as an instance id. For the plan's candidates and the projects taken:

- networkx: `research/v2/heldout_select.py`, `research/v2/heldout_write.py`, `research/v2/namerts_driver.py`, `research/v2/requirements-namerts.txt`, `research/v2/results/env_check/PC_SETUP.md`, `research/v2/results/env_check/pc_bin/dask_round4.sh` and 4 more
- mypy: `research/agent/results/interception.json`, `research/v2/heldout_select.py`, `research/v2/heldout_write.py`, `research/v2/results/env_check/PC_SETUP.md`, `research/v2/results/env_check/pc_bin/pin_round2.sh`, `research/v2/results/env_check/pc_bin/pin_xarray.sh` and 8 more
- astropy: `research/agent/nocode_tasks.py`, `research/v2/heldout_select.py`
- hypothesis: `research/v2/heldout_select.py`, `research/v2/namerts_repro.py`, `research/v2/results/b1/XARRAY_SEGFAULT.md`, `research/v2/results/env_check/pc_bin/build_venvs.sh`, `research/v2/results/env_check/pc_bin/setup_round3.sh`, `research/v2/run_all.sh` and 3 more
- black: `research/v2/heldout_select.py`
- pandas: `research/agent/results-gate-haiku/cases.jsonl`, `research/agent/results-gate/cases.jsonl`, `research/agent/results-nocode-haiku/rejected.tsv`, `research/agent/results-nocode-haiku/results.jsonl`, `research/agent/results-nocode/rejected.tsv`, `research/agent/results-nocode/results.jsonl` and 39 more
- boto3: `research/agent/fetch_patches.py`, `research/agent/replay_tasks.py`, `research/v2/heldout_write.py`, `research/v2/results/env_check/PC_SETUP.md`, `research/v2/results/env_check/pc_bin/dask_round4.sh`, `research/v2/results/env_check/pc_bin/dask_round5.sh` and 1 more
- packaging: `research/v2/heldout_select.py`, `research/v2/heldout_write.py`, `research/v2/pipeline.py`, `research/v2/results/importtime_agent_all.jsonl`
- urllib3: `research/v2/heldout_write.py`, `research/v2/requirements-namerts.txt`, `research/v2/results/importtime_agent_all.jsonl`
- s3transfer: `research/v2/heldout_write.py`
- fsspec: `research/v2/heldout_write.py`

## Step 1: the plan's six candidates

| Candidate | Repository | Result | Test files | Suite s (newest, offline) | Tests | Failing, newest | Failing, oldest |
|---|---|---|---|---|---|---|---|
| networkx | https://github.com/networkx/networkx | **pass** | 269 | 77.0 | 9729 | 0 of 8613 (0.0%) | 0 of 8435 (0.0%) |
| mypy | https://github.com/python/mypy | fail C4: 20 test(s) pass online and fail offline with a network error, e.g. mypy.test.testpep561.PEP561Suite.pep561.test::testMissingPytypedFlag | 44 | 1603.0 | 15220 | 22 of 14842 (0.1%) | 21 of 14715 (0.1%) |
| astropy | https://github.com/astropy/astropy | fail C2: built astropy-9.0.0.dev13+g7cd83da4e-cp312-cp312-linux_x86_64.whl | 387 | - | - | - | - |
| hypothesis | https://github.com/hypothesisworks/hypothesis | fail C5: a pytest plugin (classifier Framework :: Pytest) | - | - | - | - | - |
| black | https://github.com/psf/black | fail C3: 15 test files (< 20) | 15 | - | - | - | - |
| pandas | https://github.com/pandas-dev/pandas | fail C2: build backend mesonpy compiles extensions | 994 | - | - | - | - |

mypy: 20 of 15,220 tests fail offline with a network error; the rule was fixed before probing and is applied as written (user, 2026-12-02).

## Step 2: replacements from the top PyPI packages

List: hugovk/top-pypi-packages release `2026.10.1` (published 2026-10-01T12:45:12Z, the release closest before 2026-11-01; data of 2026-10-01 12:40:51), https://raw.githubusercontent.com/hugovk/top-pypi-packages/2026.10.1/top-pypi-packages.min.json (https://github.com/hugovk/top-pypi-packages/releases/tag/2026.10.1). Walked from rank 1; every package looked at is listed, up to the last one taken.

| Rank | Package | Repository | Result | Test files | Suite s | Tests | Failing, newest | Failing, oldest |
|---|---|---|---|---|---|---|---|---|
| 1 | boto3 | https://github.com/boto/boto3 | **pass** | 52 | 566.0 | 1627 | 89 of 1604 (5.5%) | 89 of 1601 (5.6%) |
| 2 | packaging | https://github.com/pypa/packaging | **pass** | 35 | 40.9 | 64207 | 0 of 64204 (0.0%) | 0 of 63591 (0.0%) |
| 3 | typing-extensions | https://github.com/python/typing_extensions | fail C3: 1 test files (< 20) | 1 | - | - | - | - |
| 4 | idna | https://github.com/kjd/idna | fail C3: 10 test files (< 20) | 10 | - | - | - | - |
| 5 | urllib3 | https://github.com/urllib3/urllib3 | **pass** | 31 | 55.7 | 3047 | 0 of 2401 (0.0%) | 1 of 1974 (0.1%) |
| 6 | certifi | https://github.com/certifi/python-certifi | fail C3: 1 test files (< 20) | 1 | - | - | - | - |
| 7 | requests | https://github.com/psf/requests | fail C5: excluded: instance id in research/ (research/v2/results/importtime_agent_all.jsonl) | - | - | - | - | - |
| 8 | charset-normalizer | https://github.com/jawah/charset_normalizer | fail C3: 15 test files (< 20) | 15 | - | - | - | - |
| 9 | cryptography | https://github.com/pyca/cryptography | fail C2: build backend maturin compiles extensions | 96 | - | - | - | - |
| 10 | setuptools | https://github.com/pypa/setuptools | fail C7: the plain suite did not finish within 3600 s offline (oldest_offline, e7b80848f1). Seen without further runs: a hang at exit, not a slow suite: its 1,093 tests finished in 233 s (JUnit report written 4 min in: 28 failures, 23 errors), then the process did not exit until the limit; at the newest commit pytest ran no tests at all (0.4 s), which C6 would also reject | 81 | 0.4 | - | - | - |
| 11 | cffi | https://github.com/python-cffi/cffi | fail C2: the wheel build failed: hint: This error likely indicates that you need to install a library that provides `ffi.h` for `cffi@2.2.0.dev0` | 36 | - | - | - | - |
| 12 | pygments | https://github.com/pygments/pygments | fail C5: excluded: repository URL in research/, B1 (research/v2/pipeline.py) | - | - | - | - | - |
| 13 | pyyaml | https://github.com/yaml/pyyaml | fail C2: built pyyaml-7.0.0.dev0-cp312-cp312-linux_x86_64.whl | 24 | - | - | - | - |
| 14 | python-dateutil | https://github.com/dateutil/dateutil | fail C3: 17 test files (< 20) | 17 | - | - | - | - |
| 15 | six | https://github.com/benjaminp/six | fail C3: 1 test files (< 20) | 1 | - | - | - | - |
| 16 | pluggy | https://github.com/pytest-dev/pluggy | fail C3: 9 test files (< 20) | 9 | - | - | - | - |
| 17 | botocore | https://github.com/boto/botocore | fail C4: 52 test(s) pass online and fail offline with a network error, e.g. tests.integration.test_client.TestClientErrors::test_raises_general_client_error_for_non_modeled_exception | 185 | 505.6 | 85370 | 260 of 85234 (0.3%) | 260 of 80983 (0.3%) |
| 18 | pydantic | https://github.com/pydantic/pydantic | fail C6: pytest collected no tests at the oldest commit (exit 4: pydantic-core/python/pydantic_core/__init__.py:8: in <module> |     from ._pydantic_core import ( | E   ImportError: cannot import name 'ArgsKwargs' from 'pydantic_core._pydantic_core' (unknown locati) | 260 | 46.2 | 11604 | 1 of 10504 (0.0%) | - |
| 19 | pycparser | https://github.com/eliben/pycparser | fail C1: no pytest configuration, conftest.py or pytest in nox/CI | - | - | - | - | - |
| 20 | click | https://github.com/pallets/click | fail C3: the plain suite takes 5.4 s (<= 30 s) | 43 | 5.4 | 2653 | 0 of 2628 (0.0%) | 1 of 1423 (0.1%) |
| 21 | pydantic-core | https://github.com/pydantic/pydantic | fail C6: pytest collected no tests at the oldest commit (exit 4: pydantic-core/python/pydantic_core/__init__.py:8: in <module> |     from ._pydantic_core import ( | E   ImportError: cannot import name 'ArgsKwargs' from 'pydantic_core._pydantic_core' (unknown locati) | 260 | 40.1 | 11604 | 1 of 10504 (0.0%) | - |
| 22 | anyio | https://github.com/agronholm/anyio | fail C4: 311 test(s) pass online and fail offline with a network error, e.g. tests.test_sockets.TestConnectedUDPSocket::test_aclose_in_cancelled_scope_raises_cancelled_exc[asyncio+eager-ipv4] | 29 | 120.5 | 4908 | 381 of 3653 (10.4%) | 294 of 3195 (9.2%) |
| 23 | numpy | https://github.com/numpy/numpy | fail C2: build backend mesonpy compiles extensions | 184 | - | - | - | - |
| 24 | pytest | https://github.com/pytest-dev/pytest | fail C5: pytest or a pytest plugin (pytest) | 123 | - | - | - | - |
| 25 | iniconfig | https://github.com/pytest-dev/iniconfig | fail C3: 2 test files (< 20) | 2 | - | - | - | - |
| 26 | annotated-types | https://github.com/annotated-types/annotated-types | fail C3: 3 test files (< 20) | 3 | - | - | - | - |
| 27 | h11 | https://github.com/python-hyper/h11 | fail C3: 9 test files (< 20) | 9 | - | - | - | - |
| 28 | typing-inspection | https://github.com/pydantic/typing-inspection | fail C3: 4 test files (< 20) | 4 | - | - | - | - |
| 29 | attrs | https://github.com/python-attrs/attrs | fail C3: the plain suite takes 9.4 s (<= 30 s) | 26 | 9.4 | 1432 | 0 of 1421 (0.0%) | 0 of 1340 (0.0%) |
| 30 | s3transfer | https://github.com/boto/s3transfer | **pass** | 31 | 35.0 | 820 | 57 of 739 (7.7%) | 45 of 661 (6.8%) |
| 31 | aiobotocore | https://github.com/aio-libs/aiobotocore | fail C6: 14.2% of tests fail at the oldest commit (80 failed, 73 errors of 1078) | 51 | 64.5 | 1764 | 7 of 1302 (0.5%) | 153 of 1078 (14.2%) |
| 32 | protobuf | - | fail C0: no GitHub source repository in the package's PyPI metadata | - | - | - | - | - |
| 33 | httpx | https://github.com/encode/httpx | fail C3: the plain suite takes 6.3 s (<= 30 s) | 31 | 6.3 | 1418 | 3 of 1417 (0.2%) | 4 of 852 (0.5%) |
| 34 | markupsafe | https://github.com/pallets/markupsafe | fail C3: 5 test files (< 20) | 5 | - | - | - | - |
| 35 | httpcore | https://github.com/encode/httpcore | fail C3: 17 test files (< 20) | 17 | - | - | - | - |
| 36 | python-dotenv | https://github.com/theskumar/python-dotenv | fail C3: 10 test files (< 20) | 10 | - | - | - | - |
| 37 | pyjwt | https://github.com/jpadilla/pyjwt | fail C3: 10 test files (< 20) | 10 | - | - | - | - |
| 38 | platformdirs | https://github.com/tox-dev/platformdirs | fail C3: 10 test files (< 20) | 10 | - | - | - | - |
| 39 | fsspec | https://github.com/fsspec/filesystem_spec | **pass** | 58 | 67.2 | 3753 | 1 of 3510 (0.0%) | 1 of 3273 (0.0%) |

Checked again because the first rejection was a reason of our tooling, not of the project (2026-12-02):

- cffi (rank 11): fails C2 because the wheel build needs the system header ffi.h, which this machine lacks (a system package was not installed); the outcome would be C2 anyway: the repository builds a C extension (src/c/_cffi_backend.c), so its wheel cannot be none-any; result: fail C2: the wheel build failed: hint: This error likely indicates that you need to install a library that provides `ffi.h` for `cffi@2.2.0.dev0`
- botocore (rank 17): first check failed C6 because our test-dependency rule installed requirements-dev.txt together with its lock file (packaging 24.1 / 25.0); checked again with the lock file left out; result: fail C4: 52 test(s) pass online and fail offline with a network error, e.g. tests.integration.test_client.TestClientErrors::test_raises_general_client_error_for_non_modeled_exception
- aiobotocore (rank 31): first check failed C6 on our uv (0.13.10; the project requires uv >=0.8.4,<0.10); checked again with a separate uv in that range, for this probe only (the installed uv and every environment untouched); result: fail C6: 14.2% of tests fail at the oldest commit (80 failed, 73 errors of 1078)
- httpx (rank 33): first check failed C6: pytest stopped before collecting (PytestConfigWarning: Failed to import filter module 'trio', raised as an error by the project's own filterwarnings = ["error", ...] in pyproject.toml). trio was absent because our test-dependency rule found no test or dev requirements and installed none; the project's own scripts/install, run by its CI, installs the root requirements.txt, which pins trio 0.31.0 and pytest 8.4.1 at the fixed date. So the failure was ours, not the project's; checked again with the root requirements.txt as the rule's last step (only httpx reaches that step); result: fail C3: the plain suite takes 6.3 s (<= 30 s)

## Accepted projects

| Project | Repository | Tests (newest commit, offline) | Suite seconds | Maintained by |
|---|---|---|---|---|
| networkx | https://github.com/networkx/networkx | 9729 | 77.0 | NetworkX developers (networkx org) |
| boto3 | https://github.com/boto/boto3 | 1627 | 566.0 | Amazon Web Services (boto org) |
| packaging | https://github.com/pypa/packaging | 64207 | 40.9 | Python Packaging Authority (pypa) |
| urllib3 | https://github.com/urllib3/urllib3 | 3047 | 55.7 | urllib3 maintainers (urllib3 org) |
| s3transfer | https://github.com/boto/s3transfer | 820 | 35.0 | Amazon Web Services (boto org) |
| fsspec | https://github.com/fsspec/filesystem_spec | 3753 | 67.2 | fsspec maintainers (fsspec org) |

## Step 3: final order

Surviving plan candidates in the plan's order, then replacements in rank order.

### 1. networkx

Repository https://github.com/networkx/networkx (branch `origin/main`); suite 77.0 s and 9729 tests at the newest commit (offline); test dependencies: {'rule': 'test extras/groups/requirements', 'extras': ['test'], 'groups': [], 'requirements': ['requirements/test-extras.txt', 'requirements/test.txt']}; 24 pinned packages (selection.json).

Pairs (commit / parent), newest first: `892de25b36`/`e33fa19ae7`, `8452f83512`/`3739ec9b18`, `2e0ae8ad95`/`ada19dd800`, `6855cd5869`/`5f9d15fb7e`, `5f9d15fb7e`/`c32b376b53`, `c32b376b53`/`d42ee47c09`, `d42ee47c09`/`010548255c`, `010548255c`/`e59d71890e`, `e59d71890e`/`6561ca28db`, `6561ca28db`/`e178cad23b`, `9d866a5f44`/`a2c859eb56`, `a2c859eb56`/`971eee9bd4`, `971eee9bd4`/`abf2feda22`, `abf2feda22`/`6da4704cbf`, `92f497e2eb`/`c1ebe046ec`, `c1ebe046ec`/`9f6079c012`, `9f6079c012`/`4a72b69adc`, `4a72b69adc`/`bbc0dfcd35`, `141985b49f`/`e925a69809`, `f1baf03185`/`b69beb2c4f`, `b69beb2c4f`/`49ca2290b8`, `49ca2290b8`/`bd45cfe38f`, `fee1ebc14f`/`4106c33b2a`, `4106c33b2a`/`083e47255d`, `083e47255d`/`8977f1cfba`, `4e74880b0d`/`c94928ed94`, `c94928ed94`/`9ec50e8477`, `9ec50e8477`/`eb92c282bd`, `56c7b0d0b6`/`9058e2f302`, `9058e2f302`/`31ab6fd7e1`, `31ab6fd7e1`/`675034adb1`, `675034adb1`/`caa3b60b52`, `caa3b60b52`/`0db8227000`, `0db8227000`/`5377a1bd53`, `5377a1bd53`/`9979772bb5`, `68206456ba`/`301b9a9381`, `301b9a9381`/`cc8987fd86`, `8da1628bfa`/`6f39270c57`, `6f39270c57`/`8e0b38e1a1`, `8e0b38e1a1`/`c279073cc3`, `c279073cc3`/`0e3f58edd8`, `0e3f58edd8`/`73cb92bbae`, `73cb92bbae`/`a7d049b499`, `a7d049b499`/`3abb1a9c0b`, `3abb1a9c0b`/`39f3ffae93`, `39f3ffae93`/`39c1671bbc`, `39c1671bbc`/`853bb2c8ca`, `853bb2c8ca`/`e8981d0308`, `e8981d0308`/`d66d81f54f`, `d66d81f54f`/`0c0c31bc54`

### 2. boto3

Repository https://github.com/boto/boto3 (branch `origin/develop`); suite 566.0 s and 1627 tests at the newest commit (offline); test dependencies: {'rule': 'no test extra/group/requirements: dev extras/groups/requirements', 'extras': [], 'groups': [], 'requirements': ['requirements-dev.txt']}; 18 pinned packages (selection.json).

Pairs (commit / parent), newest first: `8367ea9380`/`1ed03968e7`, `1ed03968e7`/`c810942ef9`, `c810942ef9`/`52040c72bf`, `52040c72bf`/`90060c7df7`, `a0eb97d2bd`/`b0ef46593f`, `b0ef46593f`/`7c4ea12f13`, `7c4ea12f13`/`51cc771b0f`, `51cc771b0f`/`22ba32b4b0`, `22ba32b4b0`/`589452046d`, `7910982073`/`c5b893f63a`, `b227dd1631`/`6240ee14da`, `af133c5551`/`3755d3acd7`, `3755d3acd7`/`f87bd41580`, `f87bd41580`/`5f71de5799`, `5f71de5799`/`9b4cfdaff5`, `9b4cfdaff5`/`e56de7bb59`, `024beed3da`/`cad6fc2479`, `cad6fc2479`/`1dcbb0fb91`, `ed37b7307d`/`6b6c175381`, `6b6c175381`/`6b03fe3f84`, `6b03fe3f84`/`fa83b4c2a1`, `8497462b46`/`f0464ef1e8`, `f0464ef1e8`/`807ecf8232`, `807ecf8232`/`bb4b50f165`, `117bf30473`/`3fa3f507d5`, `3fa3f507d5`/`41e4d29823`, `c0c0756bdd`/`69e35c33ec`, `ea13634873`/`cfa48089b7`, `fd4bd17d95`/`ca7458baca`, `ca7458baca`/`3701f39273`, `899bd858c1`/`3abaa49c8b`, `3abaa49c8b`/`f5581ba376`, `f5581ba376`/`3557491c6c`, `3557491c6c`/`9b19947c3c`, `9b19947c3c`/`76f85a723a`, `1a2fc5c27d`/`97c94267be`, `97c94267be`/`65340debb6`, `65340debb6`/`c2a321bb8a`, `fac0859a53`/`82c6dbe501`, `82c6dbe501`/`f2605d9b8b`, `f2605d9b8b`/`378d6705ec`, `378d6705ec`/`76d6266fbb`, `76d6266fbb`/`931d5a2314`, `931d5a2314`/`50dcfb23f7`, `9506482f32`/`399bd00bf6`, `399bd00bf6`/`79f46cc4d5`, `79f46cc4d5`/`fba1e41a69`, `fba1e41a69`/`bc6248938c`, `bc6248938c`/`238d6ecf82`, `238d6ecf82`/`2d18ca8b7b`

### 3. packaging

Repository https://github.com/pypa/packaging (branch `origin/main`); suite 40.9 s and 64207 tests at the newest commit (offline); test dependencies: {'rule': 'test extras/groups/requirements', 'extras': [], 'groups': ['test'], 'requirements': []}; 11 pinned packages (selection.json).

Pairs (commit / parent), newest first: `38b09627c2`/`8fb1b46eda`, `8fb1b46eda`/`19a13d0652`, `19a13d0652`/`20de131f39`, `56402fd893`/`641a31f7ef`, `641a31f7ef`/`efc0071b27`, `efc0071b27`/`a6308d48ab`, `a6308d48ab`/`126bc239ab`, `126bc239ab`/`3be01d3d5b`, `b8ecefd3f4`/`dbddf5b012`, `dbddf5b012`/`98f4f0222b`, `98f4f0222b`/`1ea6d93143`, `1ea6d93143`/`cf2cdf0993`, `cf2cdf0993`/`f91ea7931f`, `f91ea7931f`/`dec6213e56`, `6a69a83d8d`/`2a23b52ea9`, `2a23b52ea9`/`f1c57155f9`, `f1c57155f9`/`0efe21aa39`, `0efe21aa39`/`46167dcdb1`, `46167dcdb1`/`ecf963ad0d`, `ecf963ad0d`/`72f951fde6`, `72f951fde6`/`72475e5f85`, `72475e5f85`/`882c95dccf`, `882c95dccf`/`f4c6fa754a`, `f4c6fa754a`/`3a124d720d`, `3a124d720d`/`1a62128470`, `1a62128470`/`154b7c8759`, `154b7c8759`/`5a7d3386d2`, `5a7d3386d2`/`a00861f4cb`, `a00861f4cb`/`4d7875f85e`, `4d7875f85e`/`7f97c25756`, `7f97c25756`/`a48d678b3c`, `a48d678b3c`/`8b564133a5`, `8b564133a5`/`8efde605cc`, `8efde605cc`/`8e21512a57`, `8e21512a57`/`268e4549b5`, `268e4549b5`/`799d70f457`, `799d70f457`/`71de7cb379`, `71de7cb379`/`5fc2cf50f2`, `5fc2cf50f2`/`284ff8900e`, `284ff8900e`/`b32ed54d81`, `b32ed54d81`/`20d631af92`, `20d631af92`/`d53a4f8886`, `d53a4f8886`/`ba519f1305`, `ba8c80de88`/`7d0611d420`, `7d0611d420`/`491af5d517`, `491af5d517`/`a03bde12d5`, `a03bde12d5`/`cd91074b05`, `cd91074b05`/`15d3516502`, `15d3516502`/`8c37b0476f`, `8c37b0476f`/`7f843b213b`

### 4. urllib3

Repository https://github.com/urllib3/urllib3 (branch `origin/main`); suite 55.7 s and 3047 tests at the newest commit (offline); test dependencies: {'rule': 'test extras/groups/requirements', 'extras': [], 'groups': ['test'], 'requirements': []}; 42 pinned packages (selection.json).

Pairs (commit / parent), newest first: `d9f9b0ad5b`/`01f386e3fa`, `6da1f82193`/`6ddeb83d01`, `6ddeb83d01`/`a35bf900be`, `a35bf900be`/`fdbc9b7007`, `fdbc9b7007`/`c5347bbd39`, `2aa7e9c352`/`5feb993421`, `5feb993421`/`96449eb1ac`, `96449eb1ac`/`8883fd9000`, `8883fd9000`/`d07367de92`, `257a7dfa16`/`5a2177893d`, `5a2177893d`/`c284372e2e`, `c284372e2e`/`ef8b211bc9`, `ef8b211bc9`/`01cd60b539`, `01cd60b539`/`e349d97f2b`, `a37bc93b65`/`e1d8025ee2`, `b066a98bb5`/`5ebe9bf9f6`, `5ebe9bf9f6`/`25edc55a15`, `a164d79c8c`/`089176c179`, `089176c179`/`3ce7096bf5`, `796d200d30`/`8a26020bc5`, `8a26020bc5`/`8b05e57c47`, `ed0ed075c6`/`48113e7a5f`, `48113e7a5f`/`a0cab2d084`, `911bc94d22`/`12acc92da6`, `56b546f495`/`57a4c07326`, `09217b75d5`/`b1d30ab61f`, `9101f581a8`/`cd770b059b`, `cd770b059b`/`ea2ad7b21a`, `ea2ad7b21a`/`0716e31534`, `0716e31534`/`43c68c8b43`, `308b279b3f`/`53fa0731b2`, `c34a8bec65`/`10794eabe1`, `10794eabe1`/`9a97e7b945`, `3f587c61a1`/`9a209d2108`, `9a209d2108`/`adde463f32`, `adde463f32`/`a5d70ebfd6`, `278d98d7bf`/`7a802a49bb`, `7a802a49bb`/`26fceebd6b`, `7bf6c6c728`/`546f5d2419`, `0cb21c7b2c`/`c5d9a29182`, `52dfb19e05`/`824d97bb1e`, `ba8b97b0df`/`f5a5dae331`, `f5a5dae331`/`bb77aad298`, `bb77aad298`/`627636551e`, `627636551e`/`6e42ff11a1`, `07408cec79`/`e6cc4bf157`, `e6cc4bf157`/`6a8536b6e1`, `13fa1e033b`/`470374abd4`, `8f5c1b4638`/`4e5ce63872`, `e18a0d1a15`/`c420e267ac`

### 5. s3transfer

Repository https://github.com/boto/s3transfer (branch `origin/develop`); suite 35.0 s and 820 tests at the newest commit (offline); test dependencies: {'rule': 'no test extra/group/requirements: dev extras/groups/requirements', 'extras': [], 'groups': [], 'requirements': ['requirements-dev.txt']}; 19 pinned packages (selection.json).

Pairs (commit / parent), newest first: `3f46a178ef`/`cddafab89e`, `cddafab89e`/`0ab921d7a0`, `077dddd830`/`43e29784c0`, `43e29784c0`/`992085b116`, `30b8295ba1`/`9be530df91`, `9be530df91`/`314b559c55`, `0adbd15052`/`7386d40e11`, `7386d40e11`/`8cba86bedc`, `7b476f7a09`/`69136db4bb`, `69136db4bb`/`700d5b1110`, `700d5b1110`/`6a428faef3`, `6a428faef3`/`3aef34e5d2`, `3aef34e5d2`/`a392251381`, `e4aecdbd60`/`6e147eb3ee`, `6e147eb3ee`/`bf4262882b`, `9281a7c9a5`/`fb16ad371f`, `127fc61600`/`1c927ba2b6`, `5c1cedc75e`/`3d602128ee`, `3d602128ee`/`2d09805478`, `2d09805478`/`dd5ba2a1e7`, `dd5ba2a1e7`/`1461069ce3`, `5454d970c3`/`5dbc94dea9`, `5dbc94dea9`/`44a8fb2909`, `c3bc3c0103`/`54cdf1dc47`, `54cdf1dc47`/`6234b47394`, `6234b47394`/`623a61490a`, `a7e4a61585`/`f4341ad2ce`, `f4341ad2ce`/`5f876effa4`, `5f876effa4`/`f030a390d1`, `d637c121d5`/`860ecf9fa9`, `860ecf9fa9`/`0bdf38af3b`, `0bdf38af3b`/`8fdaa347ce`, `8fdaa347ce`/`e6a2ac3ebd`, `e6a2ac3ebd`/`87f7c6a7a6`, `87f7c6a7a6`/`ed9afc51b6`, `e62ef2bf73`/`0b00ce1cb2`, `0b00ce1cb2`/`67f9820d43`, `67f9820d43`/`e4c1f404a2`, `e4c1f404a2`/`a2037b3e08`, `a2037b3e08`/`1cf8b4d478`, `1cf8b4d478`/`9b1b8e1dbc`, `136b3c2b5e`/`bc23c928b5`, `bc23c928b5`/`cb67175a34`, `cb67175a34`/`c4d0f878c3`, `c4d0f878c3`/`136d00a525`, `136d00a525`/`d03ee7d213`, `d03ee7d213`/`7b8a5cdb0b`, `7b8a5cdb0b`/`f250895265`, `f6e0cf3b5f`/`0d7a87f8c1`, `0d7a87f8c1`/`da68b50bb5`

### 6. fsspec

Repository https://github.com/fsspec/filesystem_spec (branch `origin/master`); suite 67.2 s and 3753 tests at the newest commit (offline); test dependencies: {'rule': 'test extras/groups/requirements', 'extras': ['test'], 'groups': [], 'requirements': []}; 33 pinned packages (selection.json).

Pairs (commit / parent), newest first: `06f0a251c1`/`601d6221e2`, `601d6221e2`/`8d90f41a27`, `8d90f41a27`/`ffe25dae8e`, `ffe25dae8e`/`d2976be444`, `d2976be444`/`a2c1deed3c`, `a2c1deed3c`/`4c89729433`, `4c89729433`/`df7208decf`, `df7208decf`/`bf64bdf40c`, `9557b405b0`/`8e34330484`, `8e34330484`/`cf6f1e7dc3`, `cf6f1e7dc3`/`1b7b27461d`, `1b7b27461d`/`31b8ea8989`, `31b8ea8989`/`3909ada63b`, `3909ada63b`/`9b5f9f0d17`, `9b5f9f0d17`/`10e3167776`, `289287f8c0`/`1d1a786bac`, `1d1a786bac`/`53264a4ced`, `53264a4ced`/`51e838fe80`, `51e838fe80`/`baeaac93e2`, `baeaac93e2`/`b9af96a854`, `b9af96a854`/`a229362845`, `a229362845`/`9fa501a4e5`, `9fa501a4e5`/`94422ebb7b`, `94422ebb7b`/`14caf74fcd`, `14caf74fcd`/`f515dd9d71`, `f515dd9d71`/`6278e1e488`, `6278e1e488`/`ca4684ef5c`, `ca4684ef5c`/`02445cb18c`, `02445cb18c`/`a9b970f4fa`, `a9b970f4fa`/`e87faad370`, `e87faad370`/`60fdb39595`, `60fdb39595`/`3b81b1b542`, `3b81b1b542`/`3b32e8ff46`, `3b32e8ff46`/`ee067dc09b`, `ee067dc09b`/`995c16b687`, `995c16b687`/`f906a5012a`, `f906a5012a`/`2289743aeb`, `2289743aeb`/`0cb6da13ca`, `0cb6da13ca`/`594d254a03`, `594d254a03`/`290ce94cb1`, `290ce94cb1`/`e05e025bed`, `e05e025bed`/`5fa73770cb`, `5fa73770cb`/`4c2e6538eb`, `4c2e6538eb`/`70cec57e52`, `70cec57e52`/`ddbf75dcb2`, `ddbf75dcb2`/`c8638eb2db`, `c8638eb2db`/`1c509bf267`, `1c509bf267`/`35e0ed4f81`, `35e0ed4f81`/`12c823bc90`, `12c823bc90`/`b13312fc1f`

## Step 4 (for the later runs)

A pair that fails the inclusion rule (over 10% failing at the parent) is skipped like any other. If fewer than 40 of a project's 50 pairs are usable, the project is dropped and the next package in the ranking takes its place, decided from plain runs only.

**Clarification of Step 4 (2026-12-02, decided before any tool ran on any held-out project):**

1. Step 4 is applied once, before any tool runs, and never afterwards, as a pre-check of plain setup only (side slice, low priority, one CPU, no RTS tool and no map): for each of the six projects, at each of the 50 pairs' parents, does the project install in its environment and does pytest collect tests (collect-only, offline). Usable pairs per project are recorded in USABLE_PAIRS.md (`research/v2/heldout_precheck.py`).
2. A project with fewer than 40 usable pairs in this pre-check is replaced by the next package in the ranking that passes C0 to C8 and the same pre-check. The replacement is reported before it is made.
3. Once the pre-check is committed, the list is locked. From the first tool run on, no project is replaced for any reason: a project that ends below 40 usable pairs stays, and its count and the reasons are reported.
4. The pre-check runs when the side slice is free and never beside a timed main-slice job with more than one CPU of its own (it is held to one CPU).


## Note (2026-12-06, user): the held-out runs are offline

The held-out runs (B1 protocol, `heldout_b1.py`) run each project's suite and every tool offline, in the probe's own
network namespace (loopback only, as C4's and C3's offline runs), for every project except networkx.

Reason: boto3's suite takes 2,708 s online against 556 s offline at its newest qualifying commit, with identical
outcomes test by test. Online, its three check pairs timed out at the parent. Each project was accepted on its offline
suite.

This was decided before any tool's result on boto3 existed: the online check pairs stopped at the plain run, so no tool
had run on it. networkx's rows ran online, before this note, and stay.

C4's two runs, compared test by test:
- identical for networkx, boto3, packaging and s3transfer;
- urllib3: 32 tests pass online and skip themselves offline. (Corrected 2026-12-06, below: the namespace caused the
  skips, not a need for the outside network.)
- fsspec: 1 test (`test_async_cat_file_ranges`) passes online and fails offline. ~~Its error (`ReferenceNotReachable`,
  an https fetch) is not among C4's network errors, so fsspec passed C4 as the rule is written.~~ Wrong; corrected
  2026-12-06 below: the error is a DNS failure, and fsspec fails C4 as written.

Details: `results/b1b/ENV_NOTES.md`, section "Network".


## Correction (2026-12-06, user): fsspec fails criterion C4 as written; it stays on the list

**What was found.** The probe did not classify `fsspec/implementations/tests/test_reference.py::test_async_cat_file_ranges`'s
offline failure as a network error. The test passes online and fails offline in the probe's C4 runs at fsspec's
newest qualifying commit. Its offline error text (`c4_recheck.json`):

```
fsspec.implementations.reference.ReferenceNotReachable: Reference "reference_time/0" failed to fetch target https://noaa-nwm-retro-v2-0-pds.s3.amazonaws.com/full_physics/2017/201704010000.CHRTOUT_DOMAIN1.comp
...
E       socket.gaierror: [Errno -3] Temporary failure in name resolution
...
E           aiohttp.client_exceptions.ClientConnectorDNSError: Cannot connect to host noaa-nwm-retro-v2-0-pds.s3.amazonaws.com:443 ssl:default [Temporary failure in name resolution]
```

That is a DNS error, one of C4's network errors. The probe (`heldout_select.py`) matched its network pattern against
the last 2,000 characters of the stored error text only. The failure text is 10,418 characters long, and the DNS error
lies 8,259 characters before its end, so the probe missed it and recorded fsspec as passing C4. **Under C4 as written,
fsspec fails.**

**Why it stays.** The list was locked on 2 Dec (Step 4, clarification 3), before this was found, and no tool had run
on fsspec when it was found (fsspec is last in the order; on 2026-12-06 the held-out runs had reached boto3). The list
stays as locked and nothing is replaced.

**What changes.** Only the reporting: the held-out report (`HELDOUT_REPORT.md`, section "Pooled over the held-out
projects, with and without fsspec") gives every pooled number with and without fsspec. fsspec's own runs go ahead
offline like the other held-out projects; its test that fails offline at a pair's parent is outside the universe for
every tool, like any test failing at the parent.

**Every other candidate checked again** (`C4_RECHECK.md`, `research/v2/c4_recheck.py`, read-only): every candidate
that reached C4, accepted or rejected, with each test that passes online and does not pass offline, its error text and
how the probe classified it. fsspec is the only candidate whose C4 result changes when the pattern is matched on the
whole error text. anyio, botocore and mypy (rejected at C4) and httpx (rejected at C3) stay rejected.

**urllib3** (also corrected): its 32 tests that pass online and skip offline did not need the outside network. The
probe's namespace had no name resolution for `localhost.` (the host resolves it through systemd-resolved, not
reachable inside the namespace: 5 tests, "Can't resolve localhost.") and no route at all (urllib3's `requires_network`
connects to the non-routable 240.0.0.0 and expects a timeout; with no route the connect fails at once with "network
is unreachable": 27 tests). C4 counts failures, not skips, so urllib3 passes C4 either way. From packaging on, the
held-out namespace resolves `localhost.` on loopback and has a route that drops packets; there urllib3's suite gives
the same outcome for every test as online (`NETNS2_VERIFY.md`). Details: `results/b1b/ENV_NOTES.md`, section
"Network".
