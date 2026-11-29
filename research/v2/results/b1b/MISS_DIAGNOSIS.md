# B1b: the two ValueRTS misses in excluded instances

Two B1b rows have a confirmed failing test that ValueRTS does not select. Both instances are excluded by the inclusion
rule (over 10% of tests fail at base), which is why every main table shows 0 missed. The B1b report now lists them
under the pydata__xarray main table ("ValueRTS misses in the instances the inclusion rule excludes").

| Instance | Column(s) that miss | Missed failing test | Excluded because |
|---|---|---|---|
| pydata__xarray-4758 | proviso (v2.3.1, commit 9e6e45f) and proviso-v2.3.2 (offline) | `xarray/tests/test_missing.py` (the whole file) | 12% of tests fail at base |
| pydata__xarray-4911 | proviso (this row's main column is v2.3.2 itself, commit a36ffe0) | `xarray/tests/test_duck_array_ops.py::test_docs` | 11% of tests fail at base |

**Verdict.**
- **4758: an environment effect on the scoring, with a real gap underneath.**
  - v2.3.2's own selection contains 17 tests of `test_missing.py`, linked through the changed `cftime_range` and the readers of `_FREQUENCIES`.
  - All 17 fail at base in this environment (pandas 2.1.3 has no `Index.is_monotonic`). So they are outside the universe, and once the selection is cut to the universe no test of the file is left.
  - In an environment where they pass, the selection would run the file and its ImportError would be caught.
  - The gap underneath: no rule links a test file to a name removed from a module that another test module imports.
- **4911: a tool blind spot by design.** The test compares `DataArray.sum.__doc__` with a literal string. That docstring is built at import from the changed `_MINCOUNT_DOCSTRING`, but the import-time snapshot never compares `__doc__`, and the code that reads `_MINCOUNT_DOCSTRING` runs only at import.
- **Neither switch shows the real dependency.** `PROVISO_OFF=callers` and `PROVISO_OFF=bindings` each bring the test back only through a coincidence: selecting the whole universe, or a shared name.
- **Neither pattern recurs as a miss.** The search over every finished B1 pair-scenario and B1b instance finds the 4758 pattern in no other item. The 4911 pattern occurs in 3 other xarray instances without a miss.

Environment: pydata__xarray 0.12 environment (`swe/envs/pydata__xarray__0.12`), Python 3.12.16, pandas 2.1.3, numpy
1.26.2. Every check here is read-only on the frozen tool:
- Reproductions ran in a scratch clone (`~/proviso-scratch/missdiag`).
- Selections came from the saved maps (`rescore_v232.py select` under its own tags).
- The link traces called the tool's selection with two of its methods wrapped to record (`research/v2/miss_trace_links.py`).

No environment was changed.

## pydata__xarray-4758

### 1. What fails and how

At R (the fixed version with the reference fix's source changes undone), the whole file fails at collection:

```
ImportError while importing test module 'xarray/tests/test_missing.py'.
xarray/tests/test_missing.py:26: in <module>
    from xarray.tests.test_cftime_offsets import _CFTIME_CALENDARS
xarray/tests/test_cftime_offsets.py:8: in <module>
    from xarray.coding.cftime_offsets import (
E   ImportError: cannot import name 'Microsecond' from 'xarray.coding.cftime_offsets'
```

It is a collection (import) error of the whole file. The name is `Microsecond`; `Millisecond` is in the same import
statement. Both come from `xarray.coding.cftime_offsets`.

`test_missing.py` does not import them itself. It imports another test module, `xarray/tests/test_cftime_offsets.py`, for its
`_CFTIME_CALENDARS`, and that module imports the removed classes. `test_cftime_offsets.py` fails at collection the
same way. ValueRTS selects that file, because it names `Microsecond` itself (the test-name rule). The row's other failures
are 18 parametrisations of `test_coding_times.py` (cftime_range with "L"/"U"); ValueRTS selects them.

### 2. What the reversed fix changes

- `xarray/coding/cftime_offsets.py`:
  - Removes the classes `Millisecond` and `Microsecond`, with their `_freq`, `as_timedelta` and `__apply__`.
  - Removes the entries "L", "ms", "U" and "us" from the module-level `_FREQUENCIES`.
  - Edits the docstring of `cftime_range`.
- `xarray/coding/times.py`:
  - Removes `timedelta` from `from datetime import datetime, timedelta` (an import binding).
  - Removes the module-level `_US_PER_TIME_DELTA`, `_NETCDF_TIME_UNITS_CFTIME` and `_NETCDF_TIME_UNITS_NUMPY`.
  - Removes the functions `_unit_timedelta_cftime` and `_unit_timedelta_numpy`.
  - Rewrites `_infer_time_units_from_diff` and `infer_datetime_units`, and puts the `.astype(float)` back in `decode_cf_datetime`.
- ValueRTS v2.3.2 finds 9 changed functions:
  - `cftime_offsets.py`: lines 582, 585, 592, 595.
  - `times.py`: lines 203, 283, 287, 292, 322.
- It finds 34 changed import-time values:
  - 15 of them are lock objects of the backends (`HDF5_LOCK`, `NETCDFC_LOCK`, ...) whose value varies between runs; v2.5 no longer reports them.
  - The other 19 are the removed classes and their attributes, `_FREQUENCIES`, `_FREQUENCY_CONDITION`, `_PATTERN`, the three removed tables, the two removed functions, and `times:timedelta`.

### 3. Why ValueRTS does not select it

- **The file in the map and in the universe.** The map has 68 tests of `test_missing.py`. 14 are in the universe; the other 54 fail at base.
- **What ValueRTS selects.** v2.3.2's selection (before the cut to the universe) contains 17 of them:
  - `test_get_clean_interp_index_cf_calendar[*]` (8)
  - `test_get_clean_interp_index_dt[*]` (2)
  - `test_get_clean_interp_index_potential_overflow`
  - `test_interpolate_na_max_gap_time_specifier[*-cftime_range]` (6)

  They are linked as a changed function (`cftime_offsets.py:802`, `cftime_range`) and as code that reads the changed `_FREQUENCIES`/`_PATTERN` (`cftime_offsets.py:677`, `to_offset`, and 802).
- **Why they do not count.** All 17 fail at base, so none is in the universe, and the score cuts the selection to the universe. A failing id for a whole file counts as caught only if a selected universe test belongs to that file, and none does.
- **The 14 universe tests.** These are `test_ffill*`, `test_bfill*`, `test_interpolate_2d_coord_raises`, `test_interpolate_na_2d[None]`, `test_interpolate_no_dim_raises`, `test_interpolate_pd_compat_polynomial` and `test_interpolators`.
  - They run none of the changed code and read none of the changed values.
  - Their only link to the change is the module-level import chain `test_missing.py` → `test_cftime_offsets.py` → `from xarray.coding.cftime_offsets import Microsecond`.
  - No rule follows that chain. The test-name rule reads only the names in the test file itself, and `test_missing.py` names neither class. The coverage map holds no per-test record of imports made while collecting.
- **The rule that drops the link.** None. The link is not dropped, it is never made.

**Each switch, with the exact link it adds** (offline from the saved map; v2.3.2 as is selects 3933 tests, identical to the stored selection):

| Selection | Selected (universe 9044) | `test_missing.py` tests selected (in the universe) | The link that brings them in |
|---|---|---|---|
| v2.3.2 | 3933 | 0 of 14 | (none) |
| `PROVISO_OFF=callers` | 9044 (all) | 14 of 14 | Special methods that read a changed value (see below) seed the caller step. Callers are matched by name, so every function that calls `__init__` becomes a reader, among them `xarray/core/variable.py:2500` (`IndexVariable.__init__`, which calls `super().__init__`). Every test reaches it through the session fixture. |
| `PROVISO_OFF=bindings` | 9044 (all) | 14 of 14 | The removed import binding `xarray.coding.times:timedelta` counts as a value read anywhere. Its readers are every function that names `timedelta`, for example `xarray/core/variable.py:189` (`as_compatible_data`), which nearly every test runs. |

The special methods behind the `callers` row read the run-varying lock values:
- `xarray/backends/cfgrib_.py:53 __init__` reads `ECCODES_LOCK`.
- `h5netcdf_.py:98 __init__` reads `HDF5_LOCK`.
- `netCDF4_.py:307 __init__` reads `NETCDF4_PYTHON_LOCK`.
- `pynio_.py:60 __init__` reads `PYNIO_LOCK`.

The `__apply__` methods of `cftime_offsets.py` add to these.

Both switches restore the file only by selecting the whole universe. Neither follows the real link.

### 4. Tool defect or environment effect

- **The failure itself:** environment-independent. It is an ImportError of a removed name, and it fails the same way in any environment (reproduced: rc 2, "1 error during collection").
- **The miss:** an environment effect. The 17 selected tests fail at base with `AttributeError: 'CFTimeIndex' object has no attribute 'is_monotonic'` (`xarray/core/missing.py:265`); pandas 2.0 removed `Index.is_monotonic`, and the environment has pandas 2.1.3.
  - Where `is_monotonic` exists, they pass at base and are in the universe.
  - ValueRTS selects them, and running them runs `test_missing.py`, so the collection error is caught.
  - The same pandas incompatibility is a large part of why 12% of the instance's tests fail at base, which is why the instance is excluded.
- **The gap underneath:** a real tool gap, masked in a healthy environment. A test file that fails only through a test module it imports is not linked to the removed name. Section 7 counts how often that happens.
- **Universe and base:** the failing id is the file itself, not a test. 14 of the file's tests are in the universe and all 14 passed at base; the other 54 failed at base.

### 5. v2.3.1 against v2.3.2

This row's main column is v2.3.1 (commit 9e6e45f), and the offline v2.3.2 column misses the same file. From the same map:
- v2.3.1 (checkout `~/proviso-v231`) selects the same 3933 tests as v2.3.2.
- The earlier offline records `rescore/v2.3.1` and `rescore/v2.3.2` agree.

### 6. v2.5-dev at 28cdcbe (same map, `PROVISO_OFF=mprecord`)

It selects 3288 tests, with 19 changed values: the 15 lock values are no longer reported. It does not select
`test_missing.py`: 0 of the 14 universe tests. The 17 cftime tests are linked as before but are outside the universe.
v2.5-dev at 408579e (Task 3) gives the same 3288.

## pydata__xarray-4911

### 1. What fails and how

One test fails with an assertion, not a collection error:

```
xarray/tests/test_duck_array_ops.py:731: in test_docs
    assert actual == expected
E   AssertionError: assert 'Reduce this ...s) removed.\n' == 'Reduce this ...s) removed.\n'
E     - operation. If
E     + operation.
E     -     fewer than min_count non-NA values are present the result will be
E     +     If fewer than min_count non-NA values are present the result will...
```

`actual = DataArray.sum.__doc__`. `expected` is the docstring text written out in the test, with the fix's new
`min_count` paragraph ("Only used if skipna ... Changed in version 0.17.0 ..."). With the fix undone, the docstring has
the old paragraph.

### 2. What the reversed fix changes

- `xarray/core/ops.py`: the module-level string `_MINCOUNT_DOCSTRING`, back to the old wording.
- `xarray/core/nanops.py`:
  - Removes `where` from `from .duck_array_ops import (...)`, an import binding.
  - Puts back the old body of `_maybe_null_out`, the one changed function.
- `xarray/core/dtypes.py`: the module-level `NAT_TYPES`, from a set of dtypes back to a tuple of NaT scalars.

v2.3.2 reports 18 changed import-time values: the 15 run-varying lock values, `dtypes:NAT_TYPES`, `nanops:where` and
`ops:_MINCOUNT_DOCSTRING`. v2.5 reports the last 3.

### 3. Why ValueRTS does not select it

- **Map and universe.** The test is in the map (1 node) and in the universe. It passed at base.
- **How the docstring is built.** `DataArray.sum.__doc__` is built while the package is imported:
  - `dataarray.py:4341` (module level) calls `ops.inject_all_ops_and_reduce_methods(DataArray, ...)`.
  - That calls `inject_reduce_methods` (`ops.py:252`).
  - It formats each reduce method's docstring with `_MINCOUNT_DOCSTRING` (`ops.py:265`).
- **The value ValueRTS sees changed:** `_MINCOUNT_DOCSTRING`. Its readers are `inject_reduce_methods` and `inject_all_ops_and_reduce_methods`. Both run only at import, so no test's record contains them. `test_duck_array_ops.py` does not name `_MINCOUNT_DOCSTRING`, so the test-name rule does not fire either.
- **The value the test reads:** `DataArray.sum.__doc__`. It is not in the snapshot:
  - `importstate.py` lists `__doc__` in `IGNORED_CLASS_KEYS`.
  - A function's fingerprint is its qualified name, plus its code, defaults and closure for closures and wrappers, and never its `__doc__`.

  So no attribute of `DataArray` is reported changed, and the class rule (tests that use a class one of whose attributes changed) does not fire.
- **The rule that drops the link:** leaving docstrings out of the import-time comparison. It is a precision choice: a docstring does not change behaviour, except for a test that checks it.

**Each switch, with the exact link it adds** (v2.3.2 as is selects 1474 of 9161, identical to the stored selection):

| Selection | Selected (universe 9161) | `test_docs` selected | The link that brings it in |
|---|---|---|---|
| v2.3.2 | 1474 | no | (none) |
| `PROVISO_OFF=callers` | 9161 (all) | yes | The same as 4758. The backends' `__init__` methods read the run-varying lock values, the caller step matches every `__init__` call by name, and `xarray/core/variable.py:2500` (`IndexVariable.__init__`) is reached by every test through the session fixture. |
| `PROVISO_OFF=bindings` | 4749 | yes | The binding `xarray.core.nanops:where` counts as a value read anywhere, and its name joins the test-name rule. `test_duck_array_ops.py` names `where`, so all 816 of its tests are selected, `test_docs` among them, although `test_docs` does not use `where`. |

Both switches bring the test back through a coincidence, not through the docstring.

### 4. Tool defect or environment effect

This is a tool blind spot (by design), not an environment effect. The test compares two strings and fails the same way in any
environment (reproduced: passes at F, fails at R). It is in the universe and passed at base. The instance is excluded
for an unrelated reason: 11% of its tests fail at base in this environment.

### 5. Why v2.3.2 selects it and v2.3.1 does not

It does not: neither version selects it.
- **Why the row has no separate v2.3.2 entry.** This row was run after the change of tool version, so its main column `proviso` is v2.3.2 itself (row `proviso.commit` a36ffe0eb513, tag proviso-v2.3.2). That is why the row has no separate `proviso-v2.3.2` entry, and why the miss shows under "proviso" only.
- **Offline from the same map:**
  - v2.3.2 selects 1474 tests, without `test_docs` (identical to the stored selection and to the Task 3 `v232k` record).
  - v2.3.1 (checkout `~/proviso-v231`) selects the same 1474.
- **What the two versions change.** v2.3.2 changes only the fingerprints of pathlib paths and pydantic ids, which are not involved here.

### 6. v2.5-dev at 28cdcbe (same map, `PROVISO_OFF=mprecord`)

It selects 424 tests, with 3 changed values (`NAT_TYPES`, `nanops:where`, `_MINCOUNT_DOCSTRING`). It does not select
`test_docs`. v2.5-dev at 408579e (Task 3) gives the same 424.

## 7. The same patterns in every finished B1 pair and B1b instance

`research/v2/miss_pattern_search.py`, read-only. It reads git objects through a temporary index, the saved outcomes and the
saved selections. Its output is `results/b1b/miss_pattern.jsonl`.

**Pattern A (4758)** is a test file T that fails only through a module it imports:
- The changed module removes or renames a module-level name.
- T itself does not import or name it.
- T imports, explicitly or implicitly, a test-side module M that takes that name from the changed module (`from <module> import <name>`, or `<module alias>.<name>`). Implicit imports are T's package `__init__.py` files and the `conftest.py` files above it.
- The search follows imports up to four levels.

**Pattern B (4911)** is a module-level value whose text changes and which code in the changed file writes into a `__doc__` at import.

| Set | Items | Items where the change removes a module-level name | Pattern A | Pattern B |
|---|---|---|---|---|
| B1 (datasette, loguru, pvlib, pygments, pylint, seaborn 46 pairs, sqlglot; S and F) | 704 pair-scenarios | 90 | 0 | 0 |
| B1b (all six repositories that ran; sympy paused) | 266 instances | 94 | 1: pydata__xarray-4758 | 4 |

- **Pattern A.** The one item is 4758 itself: T = `test_missing.py`, through `test_cftime_offsets.py`, names `Microsecond` and `Millisecond`. T fails and is not selected (in the universe-cut selection). No other item has it, so the gap has cost nothing elsewhere in this data.
  - A looser search that matches by name only, the way the test-name rule does, flags 32 B1b items.
  - All but 4758 are coincidences: M names `np`, `pd`, `warnings`, `where` and so on for its own reasons.
  - In none of those 31 items does T fail.
- **Pattern B.** The 4 B1b items:
  - pydata__xarray-2922 (`weighted.py`: `_SUM_OF_WEIGHTS_DOCSTRING`, `_WEIGHTED_REDUCE_DOCSTRING_TEMPLATE`)
  - pydata__xarray-4510 (`rolling.py`: `_ROLLING_REDUCE_DOCSTRING_TEMPLATE`)
  - pydata__xarray-4911 (`ops.py`: `_MINCOUNT_DOCSTRING`)
  - pydata__xarray-7052 (`plot/dataset_plot.py`: `F`; a heuristic false positive)

  4911 is the only one where ValueRTS misses a failing test (`test_docs`). It misses nothing in the other three.
- **Where selections came from.** Per item: B1b from the saved per-instance selection where there is one, else the offline v2.3.2 selection (`rescore/v232k`). B1 seaborn from its saved selections. B1 sqlglot, pygments, loguru and datasette from `rescore/v232k`. For pvlib and pylint no selection is saved, and none was needed: they have no pattern item.

Questions for you (no change made; src, rules and thresholds untouched):
- Should a test file's imports of other test modules join the test-name rule, so that T is linked to the names M imports?
- Should docstrings built at import from a changed value be compared?
