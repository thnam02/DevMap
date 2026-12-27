# B1: the ValueRTS miss in pylint b0c50ba7bc (scenario F), and every ValueRTS miss in B1 and B1b

One B1 row has confirmed failing tests that ValueRTS is scored as missing:

| Pair | Scenario | Column that misses | Missed failing tests |
|---|---|---|---|
| pylint b0c50ba7bc (parent 25a0f9e03d) | F (the whole commit on P) | proviso (v2.3.2, commit a36ffe0) | 4 parametrisations of `tests/test_functional.py::test_functional`: `alternative_union_syntax_error`, `deprecated_methods_py39`, `deprecated_module_py39`, `deprecated_module_py39_earlier_pyversion` |

**Verdict.**
- **Not a tool miss: a scoring defect in the harness.**
  - ValueRTS selects the whole test file `tests/test_functional.py`, which contains all 4 tests. Its data rule sees that the changed `.rc` files are read while that test module is collected (the parametrisation comes from files).
  - It returns the file as one whole-file entry, `tests/test_functional.py`, and drops that file's individual test ids (`impact.py`, the `data_whole` branch: new or renamed cases have no id yet).
  - The harness cuts every selection to the universe with `set(sel) & universe` (`research/v2/b1.py::_proviso`, and the same in `rescore_v232.py::_sel`). The universe holds test ids only, so the whole-file entry is discarded.
  - Run as the tool intends, the selection would run all 854 universe tests of `test_functional.py`, the 4 failing ones among them.
- **The failures are real.** They come from the commit's own test-data edits, which make 4 previously skipped tests run on Python 3.13 and fail. Upstream fixed them in a later commit (a964b20b3, "Update functional test output"), itself a B1 pylint pair.
- **The row's numbers are wrong in the other direction too.** "selected 116" understates what ValueRTS would run, which is 116 + 854 = 970 of 2041. The time share is understated the same way.
- **v2.5-dev selects the file too.** v2.5-dev at 408579e and at 28cdcbe (`PROVISO_OFF=mprecord`) return the identical selection, with the same whole-file entry. The harness cut would score them with the same 4 misses.
- **No other miss in B1 or B1b beyond the two already diagnosed.** Over every finished B1 pair and B1b instance, ValueRTS misses a confirmed failing test in 3 rows: this one, and B1b pydata__xarray-4758 and -4911 (`results/b1b/MISS_DIAGNOSIS.md`).
- **The same scoring defect affects 6 more B1 pylint F rows without a miss.** In each, a changed data file is read while a test module is collected; the rows have no failing tests, so only their selected counts are understated. Details in section 8.

Environment: B1 pylint venv (`nrbench-venvs/pylint`), Python 3.13.18, astroid 4.0.0b0 (the pair's
`pyproject.toml` asks for `astroid>=4.0.0a0,<=4.1.0.dev0`). Every check here is read-only on the frozen tool:
- Scratch clones of the project at `~/proviso-scratch/missdiag-b1` (`tree-v232`, `tree-v25`, `tree-v25mps` in the F state, `tree-P` at the parent).
- Selections from the pair's saved map (`~/proviso-work/v2/pylint/b1/b0c50ba7bc2e/covmap.json`), run under the side slice.
- The tool was only called, with `_data_readers` and `_DepView.reaches` wrapped to record (`~/proviso-scratch/missdiag-b1/sel.py`; the records are `sel-*.json` there).
- The RQ2 ablation was on pvlib, not pylint, when pytest ran in the pylint venv. Nothing was installed or changed.

## pylint b0c50ba7bc, scenario F

### 1. What fails and how

All 4 are functional tests that pass (by being skipped) at P and fail at F. At P each test's `.rc` file has
`[testoptions] max_pyver=3.10`, so on Python 3.13 it is skipped:

```
SKIPPED [4] pylint/testutils/lint_module_test.py:114: Test cannot run with Python 3.13.18.
4 skipped, 854 deselected
```

The commit removes `max_pyver=3.10` (it drops Python 3.9 support), so at F the 4 tests run, and fail
(reproduced: `4 failed, 854 deselected`):

```
test_functional[alternative_union_syntax_error]
E   AssertionError: Wrong output for "alternative_union_syntax_error.txt":
E   - Missing lines:
E   OutputLine(symbol='unsupported-binary-operation', lineno=26, column=6, end_lineno=26, end_column=22, ...)
E   OutputLine(symbol='unsupported-binary-operation', lineno=26, column=6, end_lineno=26, end_column=15, ...)

test_functional[deprecated_methods_py39]
E   AssertionError: Wrong message(s) raised for "deprecated_methods_py39.py":
E   Expected in testdata:   4: deprecated-method (times 1)
E   Unexpected in testdata: 4: no-member (times 1)

test_functional[deprecated_module_py39]
E   AssertionError: Wrong message(s) raised for "deprecated_module_py39.py":
E   Unexpected in testdata: 4: import-error (times 1)

test_functional[deprecated_module_py39_earlier_pyversion]
E   AssertionError: Wrong message(s) raised for "deprecated_module_py39_earlier_pyversion.py":
E   Unexpected in testdata: 6: import-error (times 1)
```

- **`alternative_union_syntax_error`.** The commit comments out line 26 of the input (`var2: int | str | None`, now marked "false-negative") but leaves the two line-26 lines in the expected `.txt`. It fails on any interpreter that runs it.
- **The three `*_py39` tests.** They check `binhex` and `binascii.b2a_hqx`, which Python 3.11 removed. On 3.13 pylint reports `import-error` and `no-member` instead of the deprecation messages. They fail on any Python from 3.11.
- **Confirmed.** The row's three reruns at F fail and at P pass (`rerun_F0..2`, `rerun_PF0..2`).

### 2. What the commit changes

"Remove PY310_PLUS constant" (21 files):
- `pylint/constants.py`: removes the module-level `PY310_PLUS`.
- `pylint/checkers/typecheck.py`:
  - Removes the import binding `PY310_PLUS`.
  - Drops the `PY310_PLUS and` guard in `_is_invalid_isinstance_type` (two conditions).
- **Functional test data (not Python modules of the suite, but inputs read by `tests/test_functional.py`).**
  - `.rc` files of 9 tests: `max_pyver=3.10` removed, some gain `py-version=3.x`.
  - Input `.py` files of 4 tests.
  - Expected `.txt` files of 3 tests (one deleted).
- CI workflow files and `requirements_test.txt` (pytest-xdist 3.6 → 3.7).

ValueRTS v2.3.2 finds 1 changed function (`typecheck.py:797`) and 2 changed import-time values
(`pylint.constants:PY310_PLUS`, `pylint.checkers.typecheck:PY310_PLUS`).

### 3. Why ValueRTS is scored as not selecting them

- **Map and universe.** Each of the 4 tests is in the map and in the universe (2041), and passed (was skipped) at base.
- **What the map records for them.** Each test's record lists the test's own `.rc` file as a file it read, for example `tests/functional/a/alternative/alternative_union_syntax_error.rc`.
- **The `<import>@tests/test_functional.py` record also lists the `.rc` files.** `test_functional.py` builds its parameter list from the functional directory while it is imported.
- **The data rule (`_data_readers`).** For each changed `.rc` file it notes "1 test(s) read it, read while collecting `tests/test_functional.py`". It returns `tests/test_functional.py` as a test file to run whole. A file read while a test module is imported means new or renamed cases may have no id yet, so the whole file runs.
- **What `_selection` does with it.**
  - It adds `tests/test_functional.py` to the returned list as one entry.
  - It removes every `tests/test_functional.py::…` id from the id part of the selection (`impact.py`, the `if data_whole:` block).
- **The raw selection (offline, v2.3.2).** 123 entries:
  - 118 test ids;
  - the 4 changed functional input `.py` files (listed as edited test files);
  - `tests/test_functional.py`.
- **The rule that drops the link: the harness's cut to the universe, not a tool rule.**
  - `b1.py::_proviso` returns `set(sel) & universe`. The universe is a set of test ids, so `tests/test_functional.py` and its 854 universe tests are lost.
  - The scorer adds back universe tests of test files the commit edited (`edited_tests`). `test_functional.py` itself is not edited, only its data, so it is not added back.
  - The scored selection is 116 ids, with none of the 4.
- **No coverage link either.** The coverage step adds none of the 4. They executed no changed function, and read neither `PY310_PLUS` value while recorded: they were skipped before linting.

The offline v2.3.2 selection gives 116 tests in the universe, identical to the stored row.

### 4. Tool defect or environment effect

- **The tool: no defect.** It selects the test file that contains the failing tests, for the right reason (the changed test data is read while that file is collected).
- **The harness: a scoring defect.** Whole-file entries in ValueRTS's selection are dropped by the cut to the universe, instead of being expanded to the file's universe tests. Where else this happens is in section 8.
- **The failures: real, and partly environment-dependent.**
  - `alternative_union_syntax_error` fails on any interpreter that runs it.
  - The `*_py39` three fail on Python from 3.11.
  - At P all 4 are skipped on Python above 3.10. The commit's own `.rc` edits make them run.
  - Upstream repaired the expected outputs in a964b20b3 ("Update functional test output"), the next B1 pylint pair that touches these files.

### 5. Task 3 records for this pair

None exist. The Task 3 lane was stopped before its pylint pass (`swe/rescore`-style records for B1 pylint would be
`~/proviso-work/v2/pylint/rescore/<tag>/b0c50ba7bc2e.json`; there is no such directory). The Task 3 scoring
(`rescore_v232.py::_sel`) cuts to the universe the same way, so it would score the same 4 misses.

### 6. v2.5-dev (same map, `PROVISO_OFF=mprecord`)

| Tool | Raw selection | In the universe after the cut | Whole-file entry `tests/test_functional.py` | The 4 failing tests |
|---|---|---|---|---|
| v2.3.2 (a36ffe0, `~/proviso-dev`) | 123 | 116 | yes | in the file, cut away |
| v2.5-dev 408579e (`~/devmap-v25`, Task 3's) | 123 | 116 | yes | in the file, cut away |
| v2.5-dev 28cdcbe (`~/devmap-v25-mps`) | 123 | 116 | yes | in the file, cut away |

All three report the same changed function and the same 2 changed values. v2.5-dev selects the tests as v2.3.2 does
(through the whole file), and is scored as missing them for the same reason.

## 7. Every B1 or B1b row where ValueRTS misses a confirmed failing test

From the stored rows (columns `proviso` and `proviso-v2.3.2`; B1 rows have only `proviso`, the B1 run's version per
row, v2.3.2 for pylint), every scenario, included or excluded:

| Set | Project | Row | Scenario | Inclusion | Column(s) | Missed failing tests | Diagnosis |
|---|---|---|---|---|---|---|---|
| B1 | pylint | b0c50ba7bc | F | (B1 has no inclusion rule) | proviso (v2.3.2) | the 4 `test_functional` cases above | this file: the whole-file entry is cut away by the harness, the tool selects them |
| B1b | pydata__xarray | pydata__xarray-4758 | R | excluded (12% fail at base) | proviso (v2.3.1, 9e6e45f) and proviso-v2.3.2 | `xarray/tests/test_missing.py` | `results/b1b/MISS_DIAGNOSIS.md`: environment effect (the selected tests fail at base under pandas 2.1.3), real gap underneath |
| B1b | pydata__xarray | pydata__xarray-4911 | R | excluded (11% fail at base) | proviso (v2.3.2) | `xarray/tests/test_duck_array_ops.py::test_docs` | `results/b1b/MISS_DIAGNOSIS.md`: by-design blind spot (`__doc__` not compared) |

What was searched:
- **B1:** 359 rows, all with status ok: datasette 52, loguru 50, pvlib 50, pygments 52, pylint 50, seaborn 50, sqlglot 52, sympy 3 so far. That is 718 pair-scenarios (S and F). dask, sphinx, sqlalchemy and xarray have no B1 rows (held).
- **B1b:** 271 rows with status ok, 270 scored scenarios (R): seaborn 21, flask 10, xarray 108, pylint 40, pytest 7, sphinx 85.
- **Left out:** 89 B1b rows without tool results (76 skip, 13 error: 8 sympy, 4 pylint, 1 pytest; see `results/OVERNIGHT_1129.md`). No ValueRTS column in an ok row has an error or "tool did not run".

**New, undiagnosed misses: none.**

## 8. The same scoring defect elsewhere (whole-file entries cut away)

**Where the harness drops whole-file entries:**
- **Mechanism.** A test file whose collection reads a changed file is returned by ValueRTS as a whole-file entry. The harness drops it in `b1.py::_proviso` and `rescore_v232.py::_sel`.
- **Saved raw selections (rows since 2026-11-28; 106 B1 and 63 B1b scenarios).**
  - 42 B1 F scenarios hold whole test files: seaborn 39, sympy 3.
  - All of them are test files the commit edits, which the scorer adds back (`edited_tests`). None is lost.
  - No B1b saved selection has a whole-file entry.
- **Rows without saved selections.** Every B1 F row was checked for a changed non-Python file that the map records as read while a test module is collected (an `<import>@<test file>` record). That is exactly the condition for the whole-file entry. 7 rows have it, all pylint:

| Row | Test file run whole by the tool, cut away by the harness | Scored selected | Failing tests |
|---|---|---|---|
| b0c50ba7bc | `tests/test_functional.py` | 116 | 4 (the miss above) |
| d69d13a459 | `tests/test_functional.py` | 27 | 0 |
| 58092f5273 | `tests/test_functional.py` | 153 | 0 |
| 553fd50d7c | `tests/test_functional.py` | 193 | 0 |
| a964b20b3a | `tests/test_functional.py` | 22 | 0 |
| 2bb1a44948 | `tests/pyreverse/test_pyreverse_functional.py` | 117 | 0 |
| 44740e5e5c | `tests/test_functional.py` | 2043 (full suite for another reason) | 0 |

- **Effect on misses:** no other miss. The other 6 rows have no failing tests.
- **Effect on selected counts:** for 5 of those 6 rows the selected count and time share are understated by the file's universe tests (854 for `test_functional.py`). 44740e5e5c already counts the full suite.
- **S rows:** not affected. S applies only source files, so no test data changes.
- **Not checked:** B1b rows without saved selections. Their scoring cuts the same way; a check needs each instance's map and change.

Questions for you (no change made; src, rules, thresholds and the harness untouched):
- Should the harness expand a whole-file entry in ValueRTS's selection to that file's universe tests before the cut, in `b1.py::_proviso` and `rescore_v232.py::_sel`? Then the 7 pylint F rows above would be re-scored from their maps: b0c50ba7bc loses its 4 misses, and 5 rows' selected counts rise.
- If yes, should B1b rows without saved selections be checked for the same condition?
