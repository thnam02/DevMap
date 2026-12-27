# gaps_eval: v2.5-dev 64bf9e0 (the B1b gaps) against 28cdcbe

Written 2026-11-29 16:41Z by `research/v2/gaps_eval.py write` (tag `g64bf9e0`). Selection only, from the saved maps, `PROVISO_OFF=mprecord` throughout (the maps are v2.3.x). Each tag has its own tree and base snapshot cache. A whole-file entry in a selection is expanded to that file's universe tests before scoring.

## Part 1: the two misses

### pydata__xarray-4758

Universe 9044 tests; 20 failing: `xarray/tests/test_cftime_offsets.py`, `xarray/tests/test_coding_times.py::test_encode_cf_datetime_defaults_to_correct_dtype[cftime_range-L-days]`, `xarray/tests/test_coding_times.py::test_encode_cf_datetime_defaults_to_correct_dtype[cftime_range-L-hours]`, `xarray/tests/test_coding_times.py::test_encode_cf_datetime_defaults_to_correct_dtype[cftime_range-L-microseconds]` and 16 more

Target: universe tests of `xarray/tests/test_missing.py` (14 in the universe).

| Tool | Selected (in the universe, whole files expanded) | Raw entries | Target tests selected | Failing tests missed |
|---|---|---|---|---|
| 28cdcbe | 3288 (36.36%) | 3889 | 0 of 14 | none |
| 5967dab (testimports, dyndoc) | 3302 (36.51%) | 3940 | 14 of 14 | none |
| 64bf9e0, all switches on | 3302 (36.51%) | 3940 | 14 of 14 | none |
| 64bf9e0, dyndoc off | 3302 (36.51%) | 3940 | 14 of 14 | none |
| 64bf9e0, clsnames off | 3302 (36.51%) | 3940 | 14 of 14 | none |
| 64bf9e0, testimports off | 3288 (36.36%) | 3889 | 0 of 14 | none |

Link (64bf9e0): the test-side files `xarray/tests/test_missing.py` imports that name a changed value the file itself does not name:

- `xarray/tests/test_cftime_offsets.py`: `Microsecond`, `Millisecond`

### pydata__xarray-4911

Universe 9161 tests; 60 failing: `xarray/tests/test_dtypes.py::test_nat_types_membership`, `xarray/tests/test_duck_array_ops.py::test_docs`, `xarray/tests/test_duck_array_ops.py::test_min_count[True-False-None-prod-True-bool_-1]`, `xarray/tests/test_duck_array_ops.py::test_min_count[True-False-None-prod-True-bool_-2]` and 56 more

Target: `xarray/tests/test_duck_array_ops.py::test_docs` (1 in the universe).

| Tool | Selected (in the universe, whole files expanded) | Raw entries | Target tests selected | Failing tests missed |
|---|---|---|---|---|
| 28cdcbe | 424 (4.63%) | 521 | 0 of 1 | `xarray/tests/test_duck_array_ops.py::test_docs` |
| 5967dab (testimports, dyndoc) | 5377 (58.69%) | 6419 | 0 of 1 | `xarray/tests/test_duck_array_ops.py::test_docs` |
| 64bf9e0, all switches on | 2107 (23.0%) | 2273 | 1 of 1 | none |
| 64bf9e0, dyndoc off | 424 (4.63%) | 521 | 0 of 1 | `xarray/tests/test_duck_array_ops.py::test_docs` |
| 64bf9e0, clsnames off | 2107 (23.0%) | 2273 | 1 of 1 | none |
| 64bf9e0, testimports off | 2107 (23.0%) | 2273 | 1 of 1 | none |

Changed import-time values at 64bf9e0 (21; 18 end in `.__doc__`; bare `DataArray.sum` absent):

`xarray.core.dataarray:DataArray.prod.__doc__`, `xarray.core.dataarray:DataArray.sum.__doc__`, `xarray.core.dataset:Dataset.prod.__doc__`, `xarray.core.dataset:Dataset.sum.__doc__`, `xarray.core.dtypes:NAT_TYPES`, `xarray.core.groupby:DataArrayGroupBy.prod.__doc__`, `xarray.core.groupby:DataArrayGroupBy.sum.__doc__`, `xarray.core.groupby:DatasetGroupBy.prod.__doc__`, `xarray.core.groupby:DatasetGroupBy.sum.__doc__`, `xarray.core.nanops:where`, `xarray.core.ops:_MINCOUNT_DOCSTRING`, `xarray.core.resample:DataArrayResample.prod.__doc__`, `xarray.core.resample:DataArrayResample.sum.__doc__`, `xarray.core.resample:DatasetResample.prod.__doc__`, `xarray.core.resample:DatasetResample.sum.__doc__`, `xarray.core.rolling:DataArrayCoarsen.prod.__doc__`, `xarray.core.rolling:DataArrayCoarsen.sum.__doc__`, `xarray.core.rolling:DatasetCoarsen.prod.__doc__`, `xarray.core.rolling:DatasetCoarsen.sum.__doc__`, `xarray.core.variable:Variable.prod.__doc__`, `xarray.core.variable:Variable.sum.__doc__`

Of these, present only with dyndoc on: 18.

## Part 2: the other pattern B instances

| Instance | 28cdcbe selected | 5967dab selected | 64bf9e0 selected | Change vs 28cdcbe (% tests) | Failing tests missed 28cdcbe / 5967dab / 64bf9e0 |
|---|---|---|---|---|---|
| pydata__xarray-2922 | 954 | 954 | 954 | +0.0 | 0 / 0 / 0 |
| pydata__xarray-4510 | 1043 | 1043 | 2419 | +19.13 | 0 / 0 / 0 |
| pydata__xarray-7052 | 9638 | 10719 | 10758 | +9.54 | 0 / 0 / 0 |

## Part 3: precision cost, 64bf9e0 against 28cdcbe

**Failing tests lost against 28cdcbe: 0**.
**Failing tests lost against v2.3.2 (the rows' own v2.3.2 column, 1000 items): 0**.


| Set | Project | Items | Identical | Differ | Errors | Median change, % tests | Max | Median change, % time | Max |
|---|---|---|---|---|---|---|---|---|---|
| b1 | datasette | 104 | 95 | 9 | 0 | +0.0 | +80.28 | +0.0 | +68.43 |
| b1 | loguru | 100 | 100 | 0 | 0 | +0.0 | +0.0 | +0.0 | +0.0 |
| b1 | pvlib | 100 | 42 | 58 | 0 | +0.355 | +3.98 | +0.0 | +1.87 |
| b1 | pygments | 104 | 92 | 12 | 0 | +0.0 | +58.77 | +0.0 | +9.44 |
| b1 | pylint | 100 | 98 | 2 | 0 | +0.0 | +0.15 | +0.0 | +0.01 |
| b1 | seaborn | 100 | 85 | 15 | 0 | +0.0 | +0.31 | +0.0 | +0.01 |
| b1 | sqlglot | 104 | 96 | 8 | 0 | +0.0 | +1.31 | +0.0 | +0.04 |
| b1 | sympy | 18 | 18 | 0 | 0 | +0.0 | +0.0 | +0.0 | +0.0 |
| b1b | mwaskom__seaborn | 21 | 20 | 1 | 0 | +0.0 | +0.77 | +0.0 | +0.0 |
| b1b | pallets__flask | 10 | 10 | 0 | 0 | +0.0 | +0.0 | +0.0 | +0.0 |
| b1b | pydata__xarray | 107 | 98 | 9 | 0 | +0.0 | +20.51 | +0.0 | +48.88 |
| b1b | pylint-dev__pylint | 40 | 25 | 15 | 0 | +0.0 | +21.75 | +0.0 | +0.48 |
| b1b | pytest-dev__pytest | 7 | 7 | 0 | 0 | +0.0 | +0.0 | +0.0 | +0.0 |
| b1b | sphinx-doc__sphinx | 85 | 83 | 2 | 0 | +0.0 | +2.23 | +0.0 | +0.01 |

### clsnames alone (g64bf9e0-offcn against g64bf9e0, every item)

1000 items compared; clsnames changes 26; added tests where it changes something: median 11.0, maximum 3140.

### The three largest increases per project

Each with the selection when one switch is off (the switch whose removal undoes the increase causes it).

**b1 datasette**
- 2eb2571fee3d S: 531 -> 2693 (+80.28% tests, +67.41% time); testimports off: 531, dyndoc off: 2693, clsnames off: 2693 (caused by testimports); test-side imports: `tests/test_actions_sql.py` via `tests/fixtures.py` (cli); `tests/test_actor_restriction_bug.py` via `tests/fixtures.py` (cli); `tests/test_allowed_many.py` via `tests/fixtures.py` (cli)
- 2eb2571fee3d F: 531 -> 2693 (+80.28% tests, +67.41% time); testimports off: 531, dyndoc off: 2693, clsnames off: 2693 (caused by testimports); test-side imports: `tests/test_actions_sql.py` via `tests/fixtures.py` (cli); `tests/test_actor_restriction_bug.py` via `tests/fixtures.py` (cli); `tests/test_allowed_many.py` via `tests/fixtures.py` (cli)
- 5e7cdaabbdda S: 516 -> 2545 (+79.72% tests, +68.43% time); testimports off: 516, dyndoc off: 2545, clsnames off: 2545 (caused by testimports); test-side imports: `tests/test_actions_sql.py` via `tests/fixtures.py` (cli); `tests/test_actor_restriction_bug.py` via `tests/fixtures.py` (cli); `tests/test_allowed_many.py` via `tests/fixtures.py` (cli)

**b1 pvlib**
- 49528aa33d2b F: 9 -> 64 (+3.98% tests, +1.87% time); testimports off: 14, dyndoc off: 59, clsnames off: 64 (caused by testimports, dyndoc); test-side imports: `tests/test_location.py` via `tests/iotools/test_epw.py` (parse_epw); values only at 64bf9e0: `pvlib.iotools.epw:parse_epw.__doc__`, `pvlib.iotools.solargis:ParameterMap.__doc__`, `pvlib.iotools.solcast:ParameterMap.__doc__`, `pvlib.iotools:parse_epw.__doc__`
- 56911eea9905 S: 33 -> 38 (+0.37% tests, +0.0% time); testimports off: 38, dyndoc off: 33, clsnames off: 38 (caused by dyndoc); values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__`, `pvlib.iotools.solcast:ParameterMap.__doc__`
- 56911eea9905 F: 42 -> 47 (+0.37% tests, +0.01% time); testimports off: 47, dyndoc off: 42, clsnames off: 47 (caused by dyndoc); values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__`, `pvlib.iotools.solcast:ParameterMap.__doc__`

**b1 pygments**
- bd225771e856 S: 632 -> 3772 (+58.77% tests, +9.44% time); testimports off: 2888, dyndoc off: 3772, clsnames off: 632 (caused by testimports, clsnames); gained files: `tests/test_basic_api.py`, `tests/test_cmdline.py`, `tests/test_groff_formatter.py`, `tests/test_guess.py`
- bd225771e856 F: 632 -> 3772 (+58.77% tests, +9.44% time); testimports off: 2888, dyndoc off: 3772, clsnames off: 632 (caused by testimports, clsnames); gained files: `tests/test_basic_api.py`, `tests/test_cmdline.py`, `tests/test_groff_formatter.py`, `tests/test_guess.py`
- 857e46ae5bf7 S: 34 -> 718 (+12.92% tests, +1.26% time); testimports off: 34, dyndoc off: 718, clsnames off: 34 (caused by testimports, clsnames); gained files: `tests/test_guess.py`

**b1 pylint**
- f98805e130f5 S: 1236 -> 1239 (+0.15% tests, +0.01% time); testimports off: 1239, dyndoc off: 1239, clsnames off: 1236 (caused by clsnames); gained files: `tests/checkers/unittest_base_checker.py`
- f98805e130f5 F: 1236 -> 1239 (+0.15% tests, +0.01% time); testimports off: 1239, dyndoc off: 1239, clsnames off: 1236 (caused by clsnames); gained files: `tests/checkers/unittest_base_checker.py`

**b1 seaborn**
- 3d3d715989d1 S: 1273 -> 1280 (+0.31% tests, +0.01% time); testimports off: 1280, dyndoc off: 1278, clsnames off: 1275 (caused by dyndoc, clsnames); test-side imports: `tests/test_docstrings.py` via `tests/conftest.py` (map); values only at 64bf9e0: `seaborn._base:HueMapping.map.__doc__`, `seaborn._base:SemanticMapping.map.__doc__`, `seaborn._base:SizeMapping.map.__doc__`, `seaborn._base:StyleMapping.map.__doc__`
- af613f1db95e S: 1052 -> 1057 (+0.22% tests, +0.0% time); testimports off: 1057, dyndoc off: 1057, clsnames off: 1052 (caused by clsnames); gained files: `tests/test_base.py`
- 67a777a54dd1 S: 935 -> 938 (+0.13% tests, +0.0% time); testimports off: 938, dyndoc off: 935, clsnames off: 938 (caused by dyndoc); values only at 64bf9e0: `seaborn.categorical:barplot.__doc__`, `seaborn.categorical:boxenplot.__doc__`, `seaborn.categorical:boxplot.__doc__`, `seaborn.categorical:countplot.__doc__`, `seaborn.categorical:pointplot.__doc__`

**b1 sqlglot**
- a6698b765b00 S: 575 -> 592 (+1.31% tests, +0.04% time); testimports off: 575, dyndoc off: 592, clsnames off: 592 (caused by testimports); test-side imports: `tests/dialects/test_databricks.py` via `tests/dialects/test_dialect.py` (FUNCTIONS); `tests/dialects/test_duckdb.py` via `tests/dialects/test_dialect.py` (FUNCTIONS); `tests/dialects/test_exasol.py` via `tests/dialects/test_dialect.py` (FUNCTIONS)
- a6698b765b00 F: 575 -> 592 (+1.31% tests, +0.04% time); testimports off: 575, dyndoc off: 592, clsnames off: 592 (caused by testimports); test-side imports: `tests/dialects/test_databricks.py` via `tests/dialects/test_dialect.py` (FUNCTIONS); `tests/dialects/test_duckdb.py` via `tests/dialects/test_dialect.py` (FUNCTIONS); `tests/dialects/test_exasol.py` via `tests/dialects/test_dialect.py` (FUNCTIONS)
- 818483464bf5 S: 161 -> 165 (+0.3% tests, +0.01% time); testimports off: 161, dyndoc off: 165, clsnames off: 165 (caused by testimports); test-side imports: `tests/dialects/test_databricks.py` via `tests/dialects/test_dialect.py` (FUNCTIONS); `tests/dialects/test_spark.py` via `tests/dialects/test_dialect.py` (FUNCTIONS)

**b1b mwaskom__seaborn**
- mwaskom__sea R: 55 -> 60 (+0.77% tests, +0.0% time); testimports off: 60, dyndoc off: 55, clsnames off: 60 (caused by dyndoc); values only at 64bf9e0: `seaborn.regression:lmplot.__doc__`, `seaborn:lmplot.__doc__`

**b1b pydata__xarray**
- pydata__xarr R: 286 -> 2215 (+20.51% tests, +22.8% time); testimports off: 2215, dyndoc off: 286, clsnames off: 2215 (caused by dyndoc); values only at 64bf9e0: `xarray.core.accessor_dt:DatetimeAccessor.date.__doc__`
- pydata__xarr R: 1043 -> 2419 (+19.13% tests, +30.16% time); testimports off: 2419, dyndoc off: 1043, clsnames off: 2419 (caused by dyndoc); values only at 64bf9e0: `xarray.core.rolling:Rolling.argmax.__doc__`, `xarray.core.rolling:Rolling.argmin.__doc__`, `xarray.core.rolling:Rolling.count.__doc__`, `xarray.core.rolling:Rolling.max.__doc__`, `xarray.core.rolling:Rolling.mean.__doc__`
- pydata__xarr R: 424 -> 2107 (+18.37% tests, +17.53% time); testimports off: 2107, dyndoc off: 424, clsnames off: 2107 (caused by dyndoc); values only at 64bf9e0: `xarray.core.dataarray:DataArray.prod.__doc__`, `xarray.core.dataarray:DataArray.sum.__doc__`, `xarray.core.dataset:Dataset.prod.__doc__`, `xarray.core.dataset:Dataset.sum.__doc__`, `xarray.core.groupby:DataArrayGroupBy.prod.__doc__`

**b1b pylint-dev__pylint**
- pylint-dev__ R: 1079 -> 1379 (+21.75% tests, +0.42% time); testimports off: 1079, dyndoc off: 1379, clsnames off: 1379 (caused by testimports); test-side imports: `tests/checkers/base/unittest_base.py` via `tests/conftest.py` (PYLINTRC); `tests/checkers/base/unittest_name_preset.py` via `tests/conftest.py` (PYLINTRC); `tests/checkers/unittest_similar.py` via `tests/conftest.py` (PYLINTRC)
- pylint-dev__ R: 1011 -> 1289 (+21.57% tests, +0.48% time); testimports off: 1011, dyndoc off: 1289, clsnames off: 1289 (caused by testimports); test-side imports: `tests/checkers/unittest_strings.py` via `tests/conftest.py` (PYLINTRC); `tests/checkers/unittest_unicode/unittest_functions.py` via `tests/conftest.py` (PYLINTRC); `tests/checkers/unittest_utils.py` via `tests/conftest.py` (PYLINTRC); values only at 64bf9e0: `pylint.constants:DeletedMessage.__doc__`, `pylint.constants:DeletedMessage.__new__.__doc__`, `pylint.constants:DeletedMessage._make.__doc__`, `pylint.constants:DeletedMessage._replace.__doc__`
- pylint-dev__ R: 1019 -> 1295 (+21.31% tests, +0.2% time); testimports off: 1019, dyndoc off: 1295, clsnames off: 1295 (caused by testimports); test-side imports: `tests/checkers/unittest_base_checker.py` via `tests/conftest.py` (PYLINTRC); `tests/checkers/unittest_strings.py` via `tests/conftest.py` (PYLINTRC); `tests/checkers/unittest_unicode/unittest_functions.py` via `tests/conftest.py` (PYLINTRC)

**b1b sphinx-doc__sphinx**
- sphinx-doc__ R: 29 -> 68 (+2.23% tests, +0.01% time); testimports off: 68, dyndoc off: 68, clsnames off: 29 (caused by clsnames); gained files: `tests/test_util_inspect.py`
- sphinx-doc__ R: 21 -> 23 (+0.12% tests, +0.0% time); testimports off: 23, dyndoc off: 23, clsnames off: 21 (caused by clsnames); gained files: `tests/test_ext_autodoc_mock.py`

## Part 4: no-change check at 64bf9e0

One pair per B1 project, at its parent. (a) A comment appended to one package module the snapshot imports: import-time values reported (must be 0). (b) Two imports of the same code: computed docstrings that differ.

| Project | Pair | Edited module | (a) values reported | (b) values compared | (b) differ | Computed docstrings that differ |
|---|---|---|---|---|---|---|
| datasette | a8e13cc489 | `datasette/__init__.py` | 0 | 4 | 0 | none |
| loguru | 940b7cfea0 | `loguru/__init__.py` | 0 | 4 | 0 | none |
| pvlib | b4916e11dd | `pvlib/__init__.py` | 2 (`pvlib.iotools.solargis:ParameterMap.__doc__`, `pvlib.iotools.solcast:ParameterMap.__doc__`) | 4 | 1 | none |
| pygments | a43b45dcf0 | `pygments/__init__.py` | 0 | 4 | 1 | `state` |
| pylint | 0a1044b1d0 | `pylint/__init__.py` | 0 | 4 | 1 | none |
| seaborn | 2386036581 | `seaborn/__init__.py` | 0 | 4 | 0 | none |
| sqlglot | 7f1cf60c88 | `sqlglot/__init__.py` | 0 | 4 | 1 | none |
| sympy | d854b099d0 | `sympy/__init__.py` | 0 | 4 | 2 | none |

## Part 5: pylint b0c50ba7bc, scenario F, with the whole-file expansion

| Tool | Whole-file entries | Added by the expansion | Selected | Failing tests selected |
|---|---|---|---|---|
| v2.3.2 | `tests/functional/a/alternative/alternative_union_syntax_error.py`, `tests/functional/d/deprecated/deprecated_class_py33.py`, `tests/functional/r/regression/regression_4439.py`, `tests/functional/w/wrong_exception_operation_py37.py`, `tests/test_functional.py` | 854 | 970 | 4 of 4 |
| 64bf9e0 | `tests/functional/a/alternative/alternative_union_syntax_error.py`, `tests/functional/d/deprecated/deprecated_class_py33.py`, `tests/functional/r/regression/regression_4439.py`, `tests/functional/w/wrong_exception_operation_py37.py`, `tests/test_functional.py` | 854 | 970 | 4 of 4 |

## Part 6: 59dc1e8 against 64bf9e0

Written 2026-11-29 20:13Z by `research/v2/gaps_eval.py write6` (tag `g59dc1e8` against `g64bf9e0`). 59dc1e8 changes only how computed docstrings are fingerprinted: dataclass signature docstrings are excluded and addresses are stripped. Same scoring as above (selection only, saved maps, `PROVISO_OFF=mprecord`, whole-file entries expanded); its own tree and base snapshot cache.

**Failing tests lost against 64bf9e0: 0**.
**Failing tests lost against v2.3.2 (the rows' own v2.3.2 column, 1000 items): 0**.

### 6.1 No-change check at 59dc1e8

One pair per B1 project, at its parent. (a) A comment appended to one package module the snapshot imports: import-time values reported (must be 0). (b) Two imports of the same code: computed docstrings that differ.

| Project | Pair | Edited module | (a) values reported | (b) values compared | (b) differ | Computed docstrings that differ |
|---|---|---|---|---|---|---|
| datasette | a8e13cc489 | `datasette/__init__.py` | 0 | 4 | 0 | none |
| loguru | 940b7cfea0 | `loguru/__init__.py` | 0 | 4 | 0 | none |
| pvlib | b4916e11dd | `pvlib/__init__.py` | 0 | 4 | 0 | none |
| pygments | a43b45dcf0 | `pygments/__init__.py` | 0 | 4 | 1 | `state` |
| pylint | 0a1044b1d0 | `pylint/__init__.py` | 0 | 4 | 1 | none |
| seaborn | 2386036581 | `seaborn/__init__.py` | 0 | 4 | 0 | none |
| sqlglot | 7f1cf60c88 | `sqlglot/__init__.py` | 0 | 4 | 1 | none |
| sympy | d854b099d0 | `sympy/__init__.py` | 0 | 4 | 2 | none |

Values reported in (a): 0.

### 6.2 pvlib, every item, against 64bf9e0

100 items: 60 identical, 40 smaller, 0 larger, 0 the same size with other tests, 0 errors.

- b1 pvlib 56911eea9905 S: 38 -> 33 (-0.37% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 56911eea9905 F: 47 -> 42 (-0.37% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib b4916e11dd9a S: 148 -> 143 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib b4916e11dd9a F: 164 -> 159 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 7e34a320c450 S: 49 -> 44 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 7e34a320c450 F: 49 -> 44 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 496b56819977 S: 65 -> 60 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 496b56819977 F: 68 -> 63 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 5be6b7f7a02f S: 23 -> 18 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 5be6b7f7a02f F: 24 -> 19 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 59d2e8ed7d7a S: 5 -> 0 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 59d2e8ed7d7a F: 5 -> 0 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 2aa17b4f0bfd S: 45 -> 40 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 2aa17b4f0bfd F: 46 -> 41 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 432c3b32bb7f S: 20 -> 15 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 432c3b32bb7f F: 21 -> 16 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 1428b6b33b65 S: 5 -> 0 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 1428b6b33b65 F: 8 -> 3 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 2093264f6f5e S: 8 -> 3 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 2093264f6f5e F: 39 -> 34 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib c1633dfcc4b4 S: 110 -> 105 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib c1633dfcc4b4 F: 127 -> 122 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 665a076ca7a9 S: 5 -> 0 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 665a076ca7a9 F: 7 -> 2 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 47b8df2ad5fc S: 160 -> 155 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 47b8df2ad5fc F: 440 -> 435 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib a89e3c46ca27 S: 470 -> 465 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib a89e3c46ca27 F: 470 -> 465 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 3b352617b673 S: 15 -> 10 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 3b352617b673 F: 15 -> 10 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 3bc67a23898f S: 441 -> 436 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 3bc67a23898f F: 441 -> 436 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 908d3da1f898 S: 121 -> 116 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 908d3da1f898 F: 121 -> 116 (-0.36% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 90af1f286f6e S: 5 -> 0 (-0.35% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 90af1f286f6e F: 65 -> 60 (-0.35% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib b70fb0f70d0a S: 5 -> 0 (-0.35% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib b70fb0f70d0a F: 5 -> 0 (-0.35% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 5953f82f30df S: 40 -> 35 (-0.35% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)
- b1 pvlib 5953f82f30df F: 222 -> 217 (-0.35% tests); explained: values only at 64bf9e0: `pvlib.iotools.solargis:ParameterMap.__doc__` (dataclass), `pvlib.iotools.solcast:ParameterMap.__doc__` (dataclass)

### 6.3 The five xarray instances of parts 1 and 2

| Instance | 64bf9e0 selected | 59dc1e8 selected | Check | Failing tests missed 64bf9e0 / 59dc1e8 |
|---|---|---|---|---|
| pydata__xarray-4758 | 3302 (36.51%) | 3302 (36.51%) | 14 of 14 target tests (ok) | 0 / 0 |
| pydata__xarray-4911 | 2107 (23.0%) | 2107 (23.0%) | `test_docs` selected (ok) | 0 / 0 |
| pydata__xarray-2922 | 954 (15.64%) | 954 (15.64%) |  | 0 / 0 |
| pydata__xarray-4510 | 2419 (33.63%) | 2419 (33.63%) |  | 0 / 0 |
| pydata__xarray-7052 | 10758 (91.62%) | 10758 (91.62%) |  | 0 / 0 |

### 6.4 Every other project, against 64bf9e0

An item may differ only where a computed docstring with an address or a dataclass signature docstring was involved: every value only at the earlier commit is a computed docstring and no value is new. A dataclass is read from the module source (a class with a `dataclass` decorator); for another computed docstring the address is inferred, since stripping addresses is the only change to its fingerprint.

| Set | Project | Items | Identical | Smaller | Larger | Same size, other tests | Errors | Explained | Not explained |
|---|---|---|---|---|---|---|---|---|---|
| b1 | datasette | 104 | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | loguru | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | pygments | 104 | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | pylint | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | seaborn | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | sqlglot | 104 | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | sympy | 18 | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1b | mwaskom__seaborn | 21 | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1b | pallets__flask | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1b | pydata__xarray | 107 | 107 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1b | pylint-dev__pylint | 40 | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1b | pytest-dev__pytest | 7 | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1b | sphinx-doc__sphinx | 85 | 85 | 0 | 0 | 0 | 0 | 0 | 0 |
