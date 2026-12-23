# B1c recordings: lost tests (b1c_loadcheck.py, 2026-12-23T12:27:23Z)

A test is lost if it passed in the pair's plain run at the parent (not skipped in its body, not flaky there) and is absent from, failed in, or (ValueRTS) unrecorded in the tool's recording. Recurrent: lost (same tool, same kind) in >= half of the project's checked pairs (>= 3): a harness/isolation difference, not load; 'sporadic' = a pair with at least one non-recurrent lost test. Flags are not changed by this split. since=-, machine=cloud.

## datasette

- tool rows: {'rows': 78, 'superseded': 23}; pairs checked: 55; flagged: 47 (r0, r2, r3, r4, r5 ...); sporadic: 37 (r0, r2, r3, r4, r5 ...)
- record_processes: {31: 55}; concurrent test jobs (median): flagged sporadic 16, others 17
- valuerts: checked 55; recorded minus collected: min 0, median 0, max 0
- testmon: checked 55; recorded minus collected: min 10, median 41, max 42
  - testmon_failed: 36 pairs, sporadic 0; e.g. r0 (1), r2 (1), r3 (1), r4 (1), r5 (1)
  - valuerts_failed: 27 pairs, sporadic 27; e.g. r0 (1), r2 (1), r3 (2), r4 (3), r5 (1)
  - valuerts_unrecorded: 26 pairs, sporadic 26; e.g. r0 (1), r10 (1), r12 (1), r19 (1), r22 (1)
- recurrent lost tests: 1; e.g. testmon failed tests/test_api.py::test_homepage_sort_by_relationships (36/55)
- most frequent non-recurrent lost tests: valuerts unrecorded tests/test_cli_serve_server.py::test_serve_localhost_http (25); valuerts failed tests/test_api.py::test_sql_time_limit (12); valuerts failed tests/test_html.py::test_sql_time_limit (8); valuerts failed tests/test_api.py::test_homepage_sort_by_relationships (7)

## loguru

- tool rows: {'rows': 58, 'superseded': 1}; pairs checked: 57; flagged: 4 (r19, r23, r39, r42); sporadic: 4 (r19, r23, r39, r42)
- record_processes: {31: 57}; concurrent test jobs (median): flagged sporadic 18, others 17
- valuerts: checked 57; recorded minus collected: min 0, median 0, max 71
- testmon: checked 57; recorded minus collected: min 0, median 27, max 50
  - testmon_failed: 2 pairs, sporadic 2; e.g. r23 (1), r39 (1)
  - valuerts_failed: 2 pairs, sporadic 2; e.g. r19 (2), r42 (1)
- most frequent non-recurrent lost tests: valuerts failed tests/test_add_option_catch.py::test_broken_sink_caught_keep_working[True] (2); valuerts failed tests/test_add_option_catch.py::test_broken_sink_not_caught_enqueue (1); testmon failed tests/test_add_option_catch.py::test_broken_sink_not_caught_enqueue (1); testmon failed tests/test_add_option_catch.py::test_broken_sink_caught_keep_working[True] (1)

## pvlib

- tool rows: {'rows': 56, 'superseded': 1}; pairs checked: 55; flagged: 0; sporadic: 0
- record_processes: {31: 55}; concurrent test jobs (median): flagged sporadic -, others 18
- valuerts: checked 55; recorded minus collected: min 0, median 0, max 0
- testmon: checked 55; recorded minus collected: min 58, median 59, max 63

## pygments

- tool rows: {'rows': 59, 'superseded': 2}; pairs checked: 57; flagged: 57 (r0, r1, r2, r3, r4 ...); sporadic: 0
- record_processes: {31: 57}; concurrent test jobs (median): flagged sporadic -, others 23
- valuerts: checked 57; recorded minus collected: min 4, median 4, max 4
- testmon: checked 57; recorded minus collected: min -25, median -25, max -25
  - testmon_absent: 57 pairs, sporadic 0; e.g. r0 (32), r1 (32), r2 (32), r3 (32), r4 (32)
  - valuerts_unrecorded: 57 pairs, sporadic 0; e.g. r0 (3), r1 (3), r2 (3), r3 (3), r4 (3)
- recurrent lost tests: 35; e.g. testmon absent tests/examplefiles/hexdump/hexdump_hexdump:: (57/57); testmon absent tests/examplefiles/twig/twig_test:: (57/57); valuerts unrecorded tests/examplefiles/python/switch_case.py:: (57/57)

## pylint

- tool rows: {'rows': 53, 'superseded': 1}; pairs checked: 52; flagged: 52 (r0, r1, r2, r3, r4 ...); sporadic: 12 (r40, r41, r42, r43, r44 ...)
- record_processes: {31: 52}; concurrent test jobs (median): flagged sporadic 22, others 23
- valuerts: checked 52; recorded minus collected: min 0, median 0, max 0
- testmon: checked 52; recorded minus collected: min 194, median 194, max 194
  - valuerts_failed: 52 pairs, sporadic 12; e.g. r40 (6), r41 (6), r42 (6), r43 (6), r44 (6)
  - valuerts_unrecorded: 52 pairs, sporadic 0; e.g. r0 (30), r1 (30), r2 (30), r3 (30), r4 (30)
- recurrent lost tests: 34; e.g. valuerts unrecorded tests/config/test_functional_config_loading.py::test_functional_config_loading[toml/issue_3122/toml_with_missing_comma.toml] (52/52); valuerts unrecorded tests/config/test_functional_config_loading.py::test_functional_config_loading[toml/unknown_msgid/enable_unknown_msgid.toml] (52/52); valuerts unrecorded tests/config/test_functional_config_loading.py::test_functional_config_loading[ini/pylintrc_with_quoted_init_hook.ini] (52/52)
- most frequent non-recurrent lost tests: valuerts failed tests/checkers/unittest_imports.py::TestImportsChecker::test_wildcard_import_init (12); valuerts failed tests/checkers/unittest_imports.py::TestImportsChecker::test_wildcard_import_non_init (12)

## seaborn

- tool rows: {'rows': 52, 'superseded': 1}; pairs checked: 51; flagged: 0; sporadic: 0
- record_processes: {31: 51}; concurrent test jobs (median): flagged sporadic -, others 28
- valuerts: checked 51; recorded minus collected: min 0, median 0, max 0
- testmon: checked 51; recorded minus collected: min 5, median 8, max 16

## sphinx

- tool rows: {'rows': 51}; pairs checked: 51; flagged: 51 (r0, r1, r2, r3, r4 ...); sporadic: 14 (r1, r2, r7, r9, r14 ...)
- record_processes: {31: 51}; concurrent test jobs (median): flagged sporadic 24, others 25
- valuerts: checked 51; recorded minus collected: min 0, median 0, max 0
- testmon: checked 51; recorded minus collected: min 23, median 23, max 26
  - testmon_failed: 4 pairs, sporadic 4; e.g. r1 (1), r23 (3), r32 (3), r40 (2)
  - valuerts_failed: 51 pairs, sporadic 10; e.g. r2 (5), r7 (4), r9 (2), r14 (3), r19 (2)
- recurrent lost tests: 1; e.g. valuerts failed tests/test_extensions/test_ext_autodoc_importer.py::test_import_native_module_stubs (51/51)
- most frequent non-recurrent lost tests: valuerts failed tests/test_builders/test_build_linkcheck.py::test_ignore_remote_redirection (4); valuerts failed tests/test_builders/test_build_linkcheck.py::test_anchors_ignored_for_url (2); valuerts failed tests/test_builders/test_build_linkcheck.py::test_invalid_ssl (2); valuerts failed tests/test_builders/test_build_linkcheck.py::test_defaults (2)

## sqlalchemy

- tool rows: {'rows': 56}; pairs checked: 56; flagged: 56 (r0, r1, r2, r3, r4 ...); sporadic: 49 (r0, r1, r2, r3, r4 ...)
- record_processes: {31: 56}; concurrent test jobs (median): flagged sporadic 81, others 34
- valuerts: checked 56; recorded minus collected: min -844, median -18, max -18
- testmon: checked 56; recorded minus collected: min 17127, median 17219, max 17274
  - valuerts_absent: 56 pairs, sporadic 10; e.g. r2 (293), r3 (821), r9 (76), r20 (846), r21 (128)
  - valuerts_failed: 56 pairs, sporadic 45; e.g. r0 (37), r1 (37), r2 (38), r3 (36), r4 (38)
  - valuerts_unrecorded: 56 pairs, sporadic 36; e.g. r0 (1509), r1 (1502), r2 (1503), r3 (1503), r4 (1502)
- recurrent lost tests: 1467; e.g. valuerts unrecorded test/dialect/test_suite.py::TableViaSelectTest_sqlite+pysqlite_3_54_1::test_without_metadata[plain1] (56/56); valuerts failed test/engine/test_execute.py::SchemaTranslateTest_sqlite+pysqlite_3_54_1::test_crud (56/56); valuerts unrecorded test/dialect/sqlite/test_dialect.py::AttachedDBTest_sqlite+pysqlite_3_54_1::test_table_names_system (56/56)
- most frequent non-recurrent lost tests: valuerts failed test/dialect/test_suite.py::ComponentReflectionTestExtra_sqlite+pysqlite_3_54_1::test_check_constraint_inline[True-MyInline] (27); valuerts failed test/aaa_profiling/test_memusage.py::MemUsageTest::test_registry_dispose_releases_classes[orm_index] (21); valuerts failed test/aaa_profiling/test_memusage.py::MemUsageTest::test_registry_dispose_releases_classes[plain] (21); valuerts failed test/orm/test_mapper.py::RegistryConfigDisposeTest::test_dispose_releases_classes_w_orm_index (21)

## sqlglot

- tool rows: {'rows': 57}; pairs checked: 57; flagged: 0; sporadic: 0
- record_processes: {31: 57}; concurrent test jobs (median): flagged sporadic -, others 25
- valuerts: checked 57; recorded minus collected: min 0, median 0, max 0
- testmon: checked 57; recorded minus collected: min 0, median 0, max 0

## xarray

- tool rows: {'rows': 58, 'superseded': 2}; pairs checked: 56; flagged: 12 (r4, r10, r13, r30, r32 ...); sporadic: 12 (r4, r10, r13, r30, r32 ...)
- record_processes: {31: 56}; concurrent test jobs (median): flagged sporadic 21, others 49
- valuerts: checked 56; recorded minus collected: min 0, median 0, max 0
- testmon: checked 56; recorded minus collected: min 1413, median 1416, max 1441
  - valuerts_failed: 12 pairs, sporadic 12; e.g. r4 (2), r10 (2), r13 (1), r30 (1), r32 (1)
- most frequent non-recurrent lost tests: valuerts failed xarray/tests/test_strategies.py::TestReduction::test_mean (10); valuerts failed xarray/tests/test_strategies.py::TestVariablesStrategy::test_given_fixed_dim_names (3); valuerts failed xarray/tests/test_strategies.py::TestVariablesStrategy::test_given_nothing (1)

## Later rounds (item 4)

- datasette ekstap: {'not checkable: cache kept, but it holds no per-test record (dynamic_deps = files with run-': 39, 'row: selection made': 39}
- datasette impacted: {'static, runs no test: nothing recorded, nothing to lose': 55}
- datasette namerts: {'not checkable: cache kept, but it holds no per-test record (dynamic_deps = files with run-': 39, 'row: selection made': 39}
- datasette nrek rows before the pair's step-4 row (not counted): {'1 row(s)': 21}
- datasette order: {'selects on the step-4 map: covered by the ValueRTS check': 55}
