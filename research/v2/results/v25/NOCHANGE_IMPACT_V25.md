# No-change impact with v2.5 (sphinx, xarray, dask, sqlalchemy)

Same parents, same maps and same no-op change as results/b1/NOCHANGE_IMPACT.md (a comment line at the top of the package's `__init__.py`; nothing behaves differently). v2.5: the worktree of origin/v2.5-dev (408579e), with eval-pc's research scripts; run twice, default and with PROVISO_OFF=volatile. Each mode used its own tree and caches; the base snapshot was taken fresh in each run (its time below). `research/v2/nochange_impact.py`.

| Project | Mode | Tests | Always selected | Selected | % tests | % test time | Values still reported | Base snapshot (s) | Selection (s) |
|---|---|---|---|---|---|---|---|---|---|
| sphinx | v2.3.2 | 2308 | 3 (2.67% time) | 720 | 31.2 | 90.44 | 2 | - | - |
| sphinx | v2.5 | 2308 | 3 (2.67% time) | 438 | 18.98 | 49.62 | 0 | 41.0 | 37.1 |
| sphinx | v2.5, volatile off | 2308 | 3 (2.67% time) | 961 | 41.64 | 91.2 | 2 | 12.5 | 19.5 |
| sphinx | v2.3.2, plain checkout | 2308 | 3 (2.67% time) | 720 | 31.2 | 90.44 | 2 | 12.9 | 17.8 |
| sphinx | v2.5, plain checkout | 2308 | 3 (2.67% time) | 4 | 0.17 | 2.67 | 0 | 19.3 | 23.6 |
| sphinx | v2.5, volatile off, plain checkout | 2308 | 3 (2.67% time) | 720 | 31.2 | 90.44 | 2 | 9.9 | 36.5 |
| xarray | v2.3.2 | 20196 | 21 (3.06% time) | 1962 | 9.71 | 19.86 | 7 | - | - |
| xarray | v2.5 | 20196 | 21 (3.06% time) | 21 | 0.1 | 3.06 | 0 | 39.8 | 46.9 |
| xarray | v2.5, volatile off | 20196 | 21 (3.06% time) | 1962 | 9.71 | 19.86 | 7 | 15.3 | 38.9 |
| dask | v2.3.2 | 16029 | 214 (14.43% time) | 16029 | 100.0 | 100.0 | 5 | - | - |
| dask | v2.5 | 16029 | 214 (14.43% time) | 214 | 1.34 | 14.43 | 0 | 88.6 | 103.3 |
| dask | v2.5, volatile off | 16029 | 214 (14.43% time) | 16029 | 100.0 | 100.0 | 5 | 43.3 | 61.9 |
| sqlalchemy | v2.3.2 | 9355 | 27 (22.67% time) | 9355 | 100.0 | 100.0 | 6 | - | - |
| sqlalchemy | v2.5 | 9355 | 27 (22.67% time) | 27 | 0.29 | 22.67 | 0 | 61.9 | 46.6 |
| sqlalchemy | v2.5, volatile off | 9355 | 27 (22.67% time) | 9355 | 100.0 | 100.0 | 6 | 17.4 | 42.2 |

**sphinx, v2.5 rows: a checkout artifact, not import-time values.** v2.5 reports no value for sphinx; its remaining selection (447 tests besides the 3 always-selected ones, by the selection's own output) comes from two test data files, `tests/roots/test-root/wrongenc.inc` (440 readers) and `tests/roots/test-warnings/wrongenc.inc` (5), which git reports as modified in the v2.5 tree: sphinx's `.gitattributes` gives them `working-tree-encoding=latin-1`, and git cannot apply it (`failed to encode ... from UTF-8 to latin-1`), so depending on how a tree was checked out its status shows them changed or not (the v2.3.2 run's tree showed them clean). Without that artifact v2.5 would select only the always-selected tests here too. The same artifact could appear in sphinx's B1 worker trees (sphinx is held).

**Fixed in the harness (2026-11-28, `pipeline.plain_checkout`).** Before each checkout the harness's trees switch working-tree-encoding off, in their own `.git/info/attributes` (the project's files and the tool unchanged), for exactly the files git cannot convert (the attribute set on stored bytes that are not valid UTF-8; in sphinx the two wrongenc.inc files): those are written as before, byte for byte as stored, and now compared as stored; every other file is checked out as the project asks (sphinx's windows-1251 test file still converted). Rows "plain checkout" above: the same parent re-run in fresh trees (v2.3.2: this checkout; v2.5: a separate worktree at 408579e with eval-pc's research scripts). `git status` after checkout: v2.3.2, plain checkout: clean; v2.5, plain checkout: clean; v2.5, volatile off, plain checkout: clean. Data and shared files the selection reports as changed: v2.3.2, plain checkout: sphinx/__init__.py: 1 test(s) read it; v2.5, plain checkout: sphinx/__init__.py: 1 test(s) read it; v2.5, volatile off, plain checkout: sphinx/__init__.py: 1 test(s) read it (the no-op edit's own file, which one test reads; no data file). v2.3.2's selection is unchanged by the fix (its 718 tests come from the two import-time values listed below); v2.5's falls to the always-selected tests plus the one test that reads `sphinx/__init__.py`. `git status` at every sphinx parent (`research/v2/checkout_scan.py every sphinx`): see results/CHECKOUT_SCAN.md.

## Values still reported, with the tests each links

| Project | Mode | Value | Kind | Tests linked | % test time |
|---|---|---|---|---|---|
| sphinx | v2.3.2 | `sphinx.builders.gettext:timestamp` | module value | 718 | 90.43 |
| sphinx | v2.3.2 | `sphinx.writers.texinfo:TEMPLATE` | module value | 708 | 90.17 |
| sphinx | v2.5, volatile off | `sphinx.builders.gettext:timestamp` | module value | 718 | 90.43 |
| sphinx | v2.5, volatile off | `sphinx.writers.texinfo:TEMPLATE` | module value | 708 | 90.17 |
| sphinx | v2.3.2, plain checkout | `sphinx.builders.gettext:timestamp` | module value | 718 | 90.43 |
| sphinx | v2.3.2, plain checkout | `sphinx.writers.texinfo:TEMPLATE` | module value | 708 | 90.17 |
| sphinx | v2.5, volatile off, plain checkout | `sphinx.builders.gettext:timestamp` | module value | 718 | 90.43 |
| sphinx | v2.5, volatile off, plain checkout | `sphinx.writers.texinfo:TEMPLATE` | module value | 708 | 90.17 |
| xarray | v2.3.2 | `xarray.backends.h5netcdf_:HDF5_LOCK` | module value | 1960 | 19.63 |
| xarray | v2.3.2 | `xarray.backends.locks:HDF5_LOCK` | module value | 1960 | 19.63 |
| xarray | v2.3.2 | `xarray.backends.netCDF4_:HDF5_LOCK` | module value | 1960 | 19.63 |
| xarray | v2.3.2 | `xarray.backends.locks:NETCDFC_LOCK` | module value | 1949 | 19.07 |
| xarray | v2.3.2 | `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | module value | 1949 | 19.07 |
| xarray | v2.3.2 | `xarray.backends.netCDF4_:NETCDFC_LOCK` | module value | 1949 | 19.07 |
| xarray | v2.3.2 | `xarray.backends.locks:SerializableLock._locks` | class attribute | 28 | 1.21 |
| xarray | v2.5, volatile off | `xarray.backends.h5netcdf_:HDF5_LOCK` | module value | 1960 | 19.63 |
| xarray | v2.5, volatile off | `xarray.backends.locks:HDF5_LOCK` | module value | 1960 | 19.63 |
| xarray | v2.5, volatile off | `xarray.backends.netCDF4_:HDF5_LOCK` | module value | 1960 | 19.63 |
| xarray | v2.5, volatile off | `xarray.backends.locks:NETCDFC_LOCK` | module value | 1949 | 19.07 |
| xarray | v2.5, volatile off | `xarray.backends.netCDF4_:NETCDF4_PYTHON_LOCK` | module value | 1949 | 19.07 |
| xarray | v2.5, volatile off | `xarray.backends.netCDF4_:NETCDFC_LOCK` | module value | 1949 | 19.07 |
| xarray | v2.5, volatile off | `xarray.backends.locks:SerializableLock._locks` | class attribute | 28 | 1.21 |
| dask | v2.3.2 | `dask.threaded:main_thread` | module value | 16029 | 100.0 |
| dask | v2.3.2 | `dask.cli:cli` | module value | 248 | 1.38 |
| dask | v2.3.2 | `dask.dataframe.io.sql:_extra_deps` | module value | 28 | 0.54 |
| dask | v2.3.2 | `dask.dataframe.dask_expr.io.parquet:_gather_statistics` | module value | 17 | 0.08 |
| dask | v2.3.2 | `dask.array.core:ARRAY_TEMPLATE` | module value | 6 | 0.01 |
| dask | v2.5, volatile off | `dask.threaded:main_thread` | module value | 16029 | 100.0 |
| dask | v2.5, volatile off | `dask.cli:cli` | module value | 248 | 1.38 |
| dask | v2.5, volatile off | `dask.dataframe.io.sql:_extra_deps` | module value | 28 | 0.54 |
| dask | v2.5, volatile off | `dask.dataframe.dask_expr.io.parquet:_gather_statistics` | module value | 17 | 0.08 |
| dask | v2.5, volatile off | `dask.array.core:ARRAY_TEMPLATE` | module value | 6 | 0.01 |
| sqlalchemy | v2.3.2 | `sqlalchemy.event.registry:_collection_to_key` | module value | 9355 | 100.0 |
| sqlalchemy | v2.3.2 | `sqlalchemy.event.registry:_key_to_collection` | module value | 9355 | 100.0 |
| sqlalchemy | v2.3.2 | `sqlalchemy.orm.attributes:_NO_STATE_SYMBOLS` | module value | 41 | 7.3 |
| sqlalchemy | v2.3.2 | `sqlalchemy.orm.collections:InstrumentedList._sa_instrumented` | class attribute | 8 | 4.05 |
| sqlalchemy | v2.3.2 | `sqlalchemy.orm.collections:InstrumentedSet._sa_instrumented` | class attribute | 0 | 0.0 |
| sqlalchemy | v2.3.2 | `sqlalchemy.orm.mapped_collection:KeyFuncDict._sa_instrumented` | class attribute | 0 | 0.0 |
| sqlalchemy | v2.5, volatile off | `sqlalchemy.event.registry:_collection_to_key` | module value | 9355 | 100.0 |
| sqlalchemy | v2.5, volatile off | `sqlalchemy.event.registry:_key_to_collection` | module value | 9355 | 100.0 |
| sqlalchemy | v2.5, volatile off | `sqlalchemy.orm.attributes:_NO_STATE_SYMBOLS` | module value | 41 | 7.3 |
| sqlalchemy | v2.5, volatile off | `sqlalchemy.orm.collections:InstrumentedList._sa_instrumented` | class attribute | 8 | 4.05 |
| sqlalchemy | v2.5, volatile off | `sqlalchemy.orm.collections:InstrumentedSet._sa_instrumented` | class attribute | 0 | 0.0 |
| sqlalchemy | v2.5, volatile off | `sqlalchemy.orm.mapped_collection:KeyFuncDict._sa_instrumented` | class attribute | 0 | 0.0 |
