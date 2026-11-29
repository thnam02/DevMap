# Safety re-score with v2.5's snapshot comparison (PROVISO_OFF=mprecord) against v2.3.2

Selections of `v25` against the stored `v232k` ones, from each item's saved map (selection only). `research/v2/rescore_v232.py vreport`.

| Set | Project | Items (pair x scenario) | Identical | Differ | Tests added (sum) | Tests removed (sum) | Missed failing tests, v232k | Missed, v25 | Errors |
|---|---|---|---|---|---|---|---|---|---|
| b1 | datasette | 104 | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | loguru | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | pvlib | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | pygments | 104 | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1 | pylint | 100 | 100 | 0 | 0 | 0 | 4 | 4 | 0 |
| b1 | sqlglot | 104 | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1b | mwaskom__seaborn | 21 | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1b | pallets__flask | 10 | 6 | 4 | 0 | 299 | 0 | 0 | 0 |
| b1b | pydata__xarray | 107 | 69 | 38 | 0 | 10542 | 2 | 2 | 0 |
| b1b | pylint-dev__pylint | 40 | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1b | pytest-dev__pytest | 7 | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| b1b | sphinx-doc__sphinx | 85 | 47 | 38 | 0 | 28870 | 0 | 0 | 0 |

Reproduction (v232k recomputed = the row's stored v2.3.2 size): 0 mismatches

## Superseded records (6)

Records replaced by a rerun of the same item; the old record is kept, the tables use the new one. Some were frozen during run. The freezes were caused by a guard that counted page cache, not by memory pressure.

| Tag | Item | Old record (scenario: n_raw, selected in the universe, reason) | Why superseded | Replaced by |
|---|---|---|---|---|
| v232k | sphinx-doc__sphinx-8719 | R: None, 0, 'could not compare import-time state' | frozen during run: the side-slice memory guard froze the unit 03:57:29Z-04:27:05Z while this item's import-time snapshot ran; the snapshot's 300 s timeout expired, so the tool fell back to selecting all (could not compare import-time state) | rerun 2026-11-29 ~06:20Z, same frozen tool: 1113 selected in the universe (n_raw 1256, 22.5 s) = the row's stored 1113 |
| v25 | 3b352617b673568dbb745ba8bd5e24f94e7b6e54 | S: 10, 10, None; F: 11, 10, None | frozen during run: the old side guard froze the unit for 5 min or more inside this item's timed run (2026-11-29) | rerun of the same item (see the record at the old path) |
| v25 | 47b8df2ad5fc2e54c1e5d6bc6e667a30deb2eabd | S: 155, 155, None; F: 157, 155, None | frozen during run: the old side guard froze the unit for 5 min or more inside this item's timed run (2026-11-29) | rerun of the same item (see the record at the old path) |
| v25 | 5be6b7f7a02f6cff8125b6b49bc5f8eef654f939 | S: 18, 18, None; F: 19, 18, None | frozen during run: the old side guard froze the unit for 5 min or more inside this item's timed run (2026-11-29) | rerun of the same item (see the record at the old path) |
| v25 | pylint-dev__pylint-5613 | R: 967, 827, None | frozen during run: the old side guard froze the unit for 5 min or more inside this item's timed run (2026-11-29) | rerun of the same item (see the record at the old path) |
| v25 | sphinx-doc__sphinx-10207 | R: 526, 514, None | frozen during run: the old side guard froze the unit for 5 min or more inside this item's timed run (2026-11-29) | rerun of the same item (see the record at the old path) |

## Blockers: a confirmed failing test not selected by v25 (2)

| Set | Project | Pair | Scenario | Failing tests not selected | Values reported by the old comparison only |
|---|---|---|---|---|---|
| b1 | pylint | b0c50ba7bc | F | `tests/test_functional.py::test_functional[alternative_union_syntax_error]`, `tests/test_functional.py::test_functional[deprecated_methods_py39]`, `tests/test_functional.py::test_functional[deprecated_module_py39]`, `tests/test_functional.py::test_functional[deprecated_module_py39_earlier_pyversion]` | - |
| b1b | pydata__xarray | pydata__xa | R | `xarray/tests/test_duck_array_ops.py::test_docs` | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` |

## Items whose selection differs (80)

| Set | Project | Pair | Scenario | Tests added | Tests removed | Values only in the old comparison | Values only in the new | Changed values old / new | Reason old / new |
|---|---|---|---|---|---|---|---|---|---|
| b1b | pallets__flask | pallets__f | R | 0 | 95 | `flask.app:_request_ctx_stack`, `flask.ctx:_app_ctx_stack`, `flask.ctx:_request_ctx_stack`, `flask.globals:_app_ctx_stack`, `flask.globals:_request_ctx_stack`, `flask.helpers:_app_ctx_stack` | - | 17 / 5 | None / None |
| b1b | pallets__flask | pallets__f | R | 0 | 20 | `flask.app:_app_ctx_stack`, `flask.app:_request_ctx_stack`, `flask.ctx:_app_ctx_stack`, `flask.ctx:_request_ctx_stack`, `flask.globals:_app_ctx_stack`, `flask.globals:_request_ctx_stack` | - | 19 / 7 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 22 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 17 / 2 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 20 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 36 / 21 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 21 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 16 / 1 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 24 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 22 / 7 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 695 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 70 / 55 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 24 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 22 / 7 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 1147 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 16 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 28 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 7 / 4 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 958 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 5 / 2 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 977 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 3 / 0 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 802 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 26 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 16 / 13 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 804 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 6 / 3 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1080 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 3 / 0 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 27 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1065 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 7 / 4 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 812 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1101 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 5 / 2 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 922 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1023 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1104 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1236 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 10 / 7 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 29 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 6 / 3 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1328 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 5 / 2 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 903 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 10 / 7 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1297 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 13 / 10 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1197 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1231 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 36 | `sphinx.builders.gettext:ctime`, `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE` | - | 5 / 2 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 513 | `sphinx.builders.gettext:local_time`, `sphinx.builders.gettext:timestamp`, `sphinx.builders.gettext:utc_time`, `sphinx.writers.texinfo:TEMPLATE` | - | 5 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 426 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE` | - | 9 / 7 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 22 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 17 / 2 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 22 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 21 / 6 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 50 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 15 / 0 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 1049 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 16 / 1 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 1159 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 15 / 0 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1088 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1105 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1152 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 7 / 4 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1292 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1286 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 15 / 12 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 31 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 5 / 2 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 29 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 4 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1226 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 3 / 0 | None / None |
| b1b | pallets__flask | pallets__f | R | 0 | 93 | `flask.app:_request_ctx_stack`, `flask.ctx:_app_ctx_stack`, `flask.ctx:_request_ctx_stack`, `flask.globals:_app_ctx_stack`, `flask.globals:_request_ctx_stack`, `flask.helpers:_app_ctx_stack` | - | 18 / 6 | None / None |
| b1b | pallets__flask | pallets__f | R | 0 | 91 | `flask.app:_request_ctx_stack`, `flask.ctx:_app_ctx_stack`, `flask.ctx:_request_ctx_stack`, `flask.globals:_app_ctx_stack`, `flask.globals:_request_ctx_stack`, `flask.helpers:_app_ctx_stack` | - | 13 / 1 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 20 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 18 / 3 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 250 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 17 / 2 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 785 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 16 / 1 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 80 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 17 / 2 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 20 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 15 / 0 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 21 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 26 / 11 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 22 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 21 / 6 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 22 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 17 / 2 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 22 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 16 / 1 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 21 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 24 / 9 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 20 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 16 / 1 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 22 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 15 / 0 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 22 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 20 / 5 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 22 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 17 / 2 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 22 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 16 / 1 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 645 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 34 / 19 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 20 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 24 / 9 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 20 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 27 / 12 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 1050 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 17 / 2 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 47 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 16 / 1 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 967 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 17 / 2 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 1050 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 18 / 3 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 21 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 19 / 4 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 1053 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 16 / 1 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 20 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 16 / 1 | None / None |
| b1b | pydata__xarray | pydata__xa | R | 0 | 23 | `xarray.backends.cfgrib_:ECCODES_LOCK`, `xarray.backends.h5netcdf_:HDF5_LOCK`, `xarray.backends.locks:HDF5_LOCK`, `xarray.backends.locks:NETCDFC_LOCK`, `xarray.backends.netCDF4_:HDF5_LOCK`, `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | - | 19 / 4 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 1109 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 6 / 3 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 28 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 26 / 23 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 935 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE`, `sphinx:ret` | - | 5 / 2 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 294 | `sphinx.builders.gettext:timestamp`, `sphinx.writers.texinfo:TEMPLATE` | - | 3 / 1 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 185 | `sphinx.builders.gettext:local_time`, `sphinx.builders.gettext:timestamp`, `sphinx.builders.gettext:utc_time`, `sphinx.writers.texinfo:TEMPLATE` | - | 7 / 3 | None / None |
| b1b | sphinx-doc__sphinx | sphinx-doc | R | 0 | 185 | `sphinx.builders.gettext:local_time`, `sphinx.builders.gettext:timestamp`, `sphinx.builders.gettext:utc_time`, `sphinx.writers.texinfo:TEMPLATE` | - | 4 / 0 | None / None |
