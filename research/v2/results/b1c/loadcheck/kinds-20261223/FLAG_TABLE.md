# B1c ten projects: step-4 pairs flagged by kind B / kind C (31-worker recordings), after the PC test

Made 2026-12-23T14:54:59Z from kinds-20261223/PROJECT.jsonl (b1c_loadcheck.py 44bfc7684) and the PC's B1 artefacts of each project's first 3 B1 pairs (kindA_ref/PROJECT.json; 11 workers). A flagged test that has the same fault on all 3 PC B1 maps (kind B: no record there either; kind C: failed in the recording there too) recurs everywhere: reported, not a reason to rerun (user, 23 Dec). B = no record in this recording; C = failed in the recording, passed in the plain run. Counts are pairs; a pair can be flagged by both kinds. VR = ValueRTS, TM = testmon.

| Project | Rows | Flagged by B | Flagged by C | Flagged by neither | Recurring everywhere (tests) | Rerun done / running / held |
|---|---|---|---|---|---|---|
| datasette | 55 | 26 | 44 | 8 | - | 42 / 1 / 4 |
| loguru | 57 | 0 | 4 | 53 | - | 2 / 0 / 2 |
| pvlib | 55 | 0 | 0 | 55 | - | - |
| pygments | 57 | 0 | 0 | 57 | - | - |
| pylint | 52 | 0 | 12 | 40 | VR C 4 | 4 / 1 / 7 |
| seaborn | 51 | 0 | 0 | 51 | - | - |
| sphinx | 51 | 0 | 14 | 37 | VR C 1 | 5 / 3 / 6 |
| sqlalchemy | 56 | 56 | 56 | 0 | VR B 68, VR C 14 | 0 / 0 / 56 |
| sqlglot | 57 | 0 | 0 | 57 | - | - |
| xarray | 56 | 0 | 12 | 44 | - | 0 / 0 / 12 |

After the PC test the flagged set is unchanged (145 pairs): every pair flagged by B or C still has at least one test that does not recur on the PC. pylint 40 and sphinx 37 pairs are flagged only by recurring failures: not rerun (user, 23 Dec).

## Most frequent tests and files per kind (non-recurring only)

- **datasette valuerts kind B**: 2 tests; most frequent tests (pairs): `tests/test_cli_serve_server.py::test_serve_localhost_http` (25), `tests/test_cli_serve_server.py::test_serve_unix_domain_socket` (3); files (pairs): `tests/test_cli_serve_server.py` (26)
- **datasette valuerts kind C**: 21 tests; most frequent tests (pairs): `tests/test_api.py::test_sql_time_limit` (12), `tests/test_html.py::test_sql_time_limit` (8), `tests/test_api.py::test_homepage_sort_by_relationships` (7); files (pairs): `tests/test_api.py` (19), `tests/test_html.py` (10), `tests/test_cli_serve_server.py` (3)
- **datasette testmon kind C**: 1 tests; most frequent tests (pairs): `tests/test_api.py::test_homepage_sort_by_relationships` (36); files (pairs): `tests/test_api.py` (36)
- **loguru valuerts kind C**: 2 tests; most frequent tests (pairs): `tests/test_add_option_catch.py::test_broken_sink_caught_keep_working[True]` (2), `tests/test_add_option_catch.py::test_broken_sink_not_caught_enqueue` (1); files (pairs): `tests/test_add_option_catch.py` (2)
- **loguru testmon kind C**: 2 tests; most frequent tests (pairs): `tests/test_add_option_catch.py::test_broken_sink_not_caught_enqueue` (1), `tests/test_add_option_catch.py::test_broken_sink_caught_keep_working[True]` (1); files (pairs): `tests/test_add_option_catch.py` (2)
- **pylint valuerts kind C**: 2 tests; most frequent tests (pairs): `tests/checkers/unittest_imports.py::TestImportsChecker::test_wildcard_import_init` (12), `tests/checkers/unittest_imports.py::TestImportsChecker::test_wildcard_import_non_init` (12); files (pairs): `tests/checkers/unittest_imports.py` (12)
- **sphinx valuerts kind C**: 12 tests; most frequent tests (pairs): `tests/test_builders/test_build_linkcheck.py::test_ignore_remote_redirection` (4), `tests/test_builders/test_build_linkcheck.py::test_anchors_ignored_for_url` (2), `tests/test_builders/test_build_linkcheck.py::test_invalid_ssl` (2); files (pairs): `tests/test_builders/test_build_linkcheck.py` (10)
- **sphinx testmon kind C**: 6 tests; most frequent tests (pairs): `tests/test_extensions/test_ext_intersphinx_cache.py::test_load_mappings_cache` (2), `tests/test_extensions/test_ext_intersphinx_cache.py::test_load_mappings_cache_revert_update` (2), `tests/test_extensions/test_ext_intersphinx_cache.py::test_load_mappings_cache_update` (2); files (pairs): `tests/test_builders/test_build_linkcheck.py` (2), `tests/test_extensions/test_ext_intersphinx_cache.py` (2)
- **sqlalchemy valuerts kind B**: 3257 tests; most frequent tests (pairs): `test/dialect/sqlite/test_dialect.py::AttachedDBTest_sqlite+pysqlite_3_54_1::test_col_targeting` (56), `test/dialect/sqlite/test_dialect.py::AttachedDBTest_sqlite+pysqlite_3_54_1::test_col_targeting_union` (56), `test/dialect/sqlite/test_dialect.py::AttachedDBTest_sqlite+pysqlite_3_54_1::test_column_names` (56); files (pairs): `test/dialect/sqlite/test_dialect.py` (56), `test/dialect/test_suite.py` (56), `test/engine/test_execute.py` (56)
- **sqlalchemy valuerts kind C**: 27 tests; most frequent tests (pairs): `test/base/test_concurrency.py::GreenletImportTests::test_concurrency_fn[greenlet_not_imported-_exclusions_00]` (56), `test/base/test_concurrency.py::GreenletImportTests::test_concurrency_fn[greenlet_setup_in_ext-_exclusions_01]` (56), `test/base/test_concurrency.py::GreenletImportTests::test_concurrency_fn[greenlet_setup_on_call-_exclusions_02]` (56); files (pairs): `test/base/test_concurrency.py` (56), `test/dialect/test_suite.py` (56), `test/engine/test_execute.py` (56)
- **xarray valuerts kind C**: 3 tests; most frequent tests (pairs): `xarray/tests/test_strategies.py::TestReduction::test_mean` (10), `xarray/tests/test_strategies.py::TestVariablesStrategy::test_given_fixed_dim_names` (3), `xarray/tests/test_strategies.py::TestVariablesStrategy::test_given_nothing` (1); files (pairs): `xarray/tests/test_strategies.py` (12)

## datasette: what flagged 47 of its 55 pairs

- **Kind B, ValueRTS (26 pairs):** `tests/test_cli_serve_server.py::test_serve_localhost_http` (25 pairs) and
  `::test_serve_unix_domain_socket` (3) have no record. Both use a session fixture that starts a real datasette server
  in a subprocess (`subprocess.Popen([sys.executable, "-m", "datasette", ...])` on a free port) and waits until it
  answers (conftest.py ~224-235); recorded and passing on all 3 PC B1 maps. Not established why there is no record;
  a setup that fails or times out is what the recorder marks unrecorded (b1c_loadcheck.py docstring).
- **Kind C, ValueRTS (27 pairs):** 21 tests, mostly `tests/test_api.py::test_sql_time_limit` (12) and
  `tests/test_html.py::test_sql_time_limit` (8), which assert a query is stopped by a short SQL time limit (timing
  dependent), and `tests/test_api.py::test_homepage_sort_by_relationships` (7). All pass on the PC's maps.
- **Kind C, testmon (36 pairs):** one test, `tests/test_api.py::test_homepage_sort_by_relationships`, failed in
  testmon's recording in 36 pairs; it passes in the plain run and on all 3 PC B1 DBs. Not established why.
- Together these flag 47 pairs (some by more than one); 8 pairs have none. 42 of the 47 have been rerun at 11
  workers already, 1 is running, 4 are held; the reruns are not yet checked.

