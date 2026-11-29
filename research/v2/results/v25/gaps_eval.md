# gaps_eval: v2.5-dev 64bf9e0 (the B1b gaps) against 28cdcbe

Written 2026-11-29 08:49Z by `research/v2/gaps_eval.py write` (tag `g64bf9e0`). Selection only, from the saved maps, `PROVISO_OFF=mprecord` throughout (the maps are v2.3.x). Each tag has its own tree and base snapshot cache. A whole-file entry in a selection is expanded to that file's universe tests before scoring.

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

