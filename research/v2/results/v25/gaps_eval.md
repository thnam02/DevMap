# gaps_eval: v2.5-dev 5967dab (the two B1b gaps closed) against 28cdcbe

Written 2026-11-29 07:55Z by `research/v2/gaps_eval.py write`. Selection only, from the saved maps, `PROVISO_OFF=mprecord` throughout (the maps are v2.3.x). Each tag has its own tree and base snapshot cache. A whole-file entry in a selection is expanded to that file's universe tests before scoring.

## Part 1: the two misses

### pydata__xarray-4758

Universe 9044 tests; 20 failing: `xarray/tests/test_cftime_offsets.py`, `xarray/tests/test_coding_times.py::test_encode_cf_datetime_defaults_to_correct_dtype[cftime_range-L-days]`, `xarray/tests/test_coding_times.py::test_encode_cf_datetime_defaults_to_correct_dtype[cftime_range-L-hours]`, `xarray/tests/test_coding_times.py::test_encode_cf_datetime_defaults_to_correct_dtype[cftime_range-L-microseconds]` and 16 more

Target: universe tests of `xarray/tests/test_missing.py` (14 in the universe).

| Tool | Selected (in the universe, whole files expanded) | Raw entries | Target tests selected | Failing tests missed |
|---|---|---|---|---|
| 28cdcbe | 3288 (36.36%) | 3889 | 0 of 14 | none |
| 5967dab, both switches on | 3302 (36.51%) | 3940 | 14 of 14 | none |
| 5967dab, testimports off | 3288 (36.36%) | 3889 | 0 of 14 | none |
| 5967dab, dyndoc off | 3302 (36.51%) | 3940 | 14 of 14 | none |

Link (5967dab): the test-side files `xarray/tests/test_missing.py` imports that name a changed value the file itself does not name:

- `xarray/tests/test_cftime_offsets.py`: `Microsecond`, `Millisecond`

### pydata__xarray-4911

Universe 9161 tests; 60 failing: `xarray/tests/test_dtypes.py::test_nat_types_membership`, `xarray/tests/test_duck_array_ops.py::test_docs`, `xarray/tests/test_duck_array_ops.py::test_min_count[True-False-None-prod-True-bool_-1]`, `xarray/tests/test_duck_array_ops.py::test_min_count[True-False-None-prod-True-bool_-2]` and 56 more

Target: `xarray/tests/test_duck_array_ops.py::test_docs` (1 in the universe).

| Tool | Selected (in the universe, whole files expanded) | Raw entries | Target tests selected | Failing tests missed |
|---|---|---|---|---|
| 28cdcbe | 424 (4.63%) | 521 | 0 of 1 | `xarray/tests/test_duck_array_ops.py::test_docs` |
| 5967dab, both switches on | 5377 (58.69%) | 6419 | 0 of 1 | `xarray/tests/test_duck_array_ops.py::test_docs` |
| 5967dab, testimports off | 5377 (58.69%) | 6419 | 0 of 1 | `xarray/tests/test_duck_array_ops.py::test_docs` |
| 5967dab, dyndoc off | 424 (4.63%) | 521 | 0 of 1 | `xarray/tests/test_duck_array_ops.py::test_docs` |

Changed import-time values with dyndoc on and not without it (18):

`xarray.core.dataarray:DataArray.prod`, `xarray.core.dataarray:DataArray.sum`, `xarray.core.dataset:Dataset.prod`, `xarray.core.dataset:Dataset.sum`, `xarray.core.groupby:DataArrayGroupBy.prod`, `xarray.core.groupby:DataArrayGroupBy.sum`, `xarray.core.groupby:DatasetGroupBy.prod`, `xarray.core.groupby:DatasetGroupBy.sum`, `xarray.core.resample:DataArrayResample.prod`, `xarray.core.resample:DataArrayResample.sum`, `xarray.core.resample:DatasetResample.prod`, `xarray.core.resample:DatasetResample.sum`, `xarray.core.rolling:DataArrayCoarsen.prod`, `xarray.core.rolling:DataArrayCoarsen.sum`, `xarray.core.rolling:DatasetCoarsen.prod`, `xarray.core.rolling:DatasetCoarsen.sum`, `xarray.core.variable:Variable.prod`, `xarray.core.variable:Variable.sum`

All changed values at 5967dab: 21.

## Part 2: the other pattern B instances

| Instance | 28cdcbe selected | 5967dab selected | Change (% tests) | Failing tests missed 28cdcbe / 5967dab |
|---|---|---|---|---|
| pydata__xarray-2922 | 954 | 954 | +0.0 | 0 / 0 |
| pydata__xarray-4510 | 1043 | 1043 | +0.0 | 0 / 0 |
| pydata__xarray-7052 | 9638 | 10719 | +9.21 | 0 / 0 |

