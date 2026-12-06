# B3 runner self-test: pytest-dev__pytest-11178

B3's runner (`research/v2/b3.py selftest`) on B1b instance pytest-dev__pytest-11178, with its reversed reference fix as the "agent patch" on the fixed version F (B1b's base), against B1b's stored row (results/b1b rows, Proviso 2.3 a36ffe0, format 23/2.3). B3 runs Proviso 2.5.1 6de5486.

| Field | B1b | B3 runner | Equal |
|---|---|---|---|
| base_tests | 3421 | 3421 | yes |
| base_failing | 2 | 2 | yes |
| universe_def | plain | plain | yes |
| universe | 3419 | 3419 | yes |
| universe_map_missing | 0 | 0 | yes |
| failing after the change (confirmed) | ['testing/python/approx.py::TestApprox::test_error_messages_native_dtypes'] | ['testing/python/approx.py::TestApprox::test_error_messages_native_dtypes'] | yes |
| flaky after the change | 0 | 0 | yes |
| changed files | ['src/_pytest/python_api.py'] | ['src/_pytest/python_api.py'] | yes |
| run_all: selected | 3419 | 3419 | yes |
| run_all: missed | [] | [] | yes |
| proviso: selected | 195 | 192 | **no** |
| proviso: missed | [] | [] | yes |
| proviso: full selection (side files) | 196 | 193 (3 only in B1b, 0 only in B3) | **no** |
| traditional: selected | 193 | 190 | **no** |
| traditional: missed | [] | [] | yes |
| traditional: full selection (side files) | 194 | 191 (3 only in B1b, 0 only in B3) | **no** |
| testmon: selected | 2 | 2 | yes |
| testmon: missed | [] | [] | yes |
| testmon: full selection (side files) | 3 | 3 | yes |
| namerts: selected | error: RuntimeError('NameRTS\'s own test run recorded nothing (dynamic_deps empty): d f | error: RuntimeError('NameRTS\'s own test run recorded nothing (dynamic_deps empty): ed  | **no** |
| namerts: missed | [] | [] | yes |
| ekstap: selected | 2816 | 2816 | yes |
| ekstap: missed | ['testing/python/approx.py::TestApprox::test_error_messages_native_dtypes'] | ['testing/python/approx.py::TestApprox::test_error_messages_native_dtypes'] | yes |
| ekstap: full selection (side files) | 99 | 62 (37 only in B1b, 0 only in B3) | **no** |
| tdad: selected | 59 | 59 | yes |
| tdad: missed | [] | [] | yes |
| tdad: full selection (side files) | 50 | 50 | yes |

No B1b v2.5.1 ValueRTS-only redo row found for this instance.

Steps (B3 runner): plain run (base) 113.8 s, PSS 277 MB, cgroup 358 MB; recording (ValueRTS map) 69.9 s, PSS 373 MB, cgroup 679 MB; testmon set-up (recording) 205.5 s, PSS 1026 MB, cgroup 1398 MB; NameRTS set-up 8.4 s, PSS 529 MB, cgroup 918 MB; NameRTS init 8.4 s, PSS 529 MB, cgroup 918 MB; EkstaP set-up 9.7 s, PSS 549 MB, cgroup 956 MB; TDAD index 3.5 s, PSS 541 MB, cgroup 1043 MB; apply patch 0.0 s, PSS 693 MB, cgroup 1282 MB; traditional select 2.2 s, PSS 831 MB, cgroup 1420 MB; ValueRTS select 0.9 s, PSS 832 MB, cgroup 1423 MB; testmon select 0.6 s, PSS 557 MB, cgroup 1145 MB; TDAD select 1.1 s, PSS 723 MB, cgroup 1232 MB; EkstaP select 1.2 s, PSS 814 MB, cgroup 1393 MB; full run (ground truth) 112.5 s, PSS 900 MB, cgroup 1544 MB; reruns (confirm, 3 after the patch and 3 at the base) 3.8 s, PSS 758 MB, cgroup 1425 MB

## The differences explained (checked 2026-12-06)

Everything that does not depend on the tool version or on rules added after B1b ran is equal: the universe, the failing test, the changed files, run_all, testmon, TDAD, EkstaP's scored selection and its miss. The 4 differences have 2 causes, and neither is in the B3 runner.

1. **ValueRTS 195 vs 192 and traditional 193 vs 190 (the same 3 tests): the tool version.** The 3 tests are the only ones selected in B1b and not in B3:
   - `testing/_py/test_local.py::TestLocalPath::test_make_numbered_dir_multiprocess_safe`
   - `testing/test_assertion.py::test_exception_handling_no_traceback`
   - `testing/test_reports.py::TestReportSerialization::test_chained_exceptions_no_reprcrash`

   All 3 use multiprocessing. In B1b's map (Proviso 2.3) each has `always: true`, so it is selected for every change. In B3's map (2.5.1) each has `always: false` and records the functions run in its workers instead (for example 100 functions vs 64 for the first test). That is v2.5 commit 6cb22a9, "record inside multiprocessing workers (fork and spawn) instead of always selecting their test" (`PROVISO_OFF=mprecord` restores 2.3). None of the 3 reaches the changed function, so 2.5.1 leaves them out. All 3 pass after the change, so neither tool misses anything. The maps' `always` counts are 192 (2.3) and 189 (2.5.1); their `ok: false` counts are equal (94). Traditional is built from the same map, so it shows the same 3. There is no B1b ValueRTS-only 2.5.1 redo row for this instance (results/b1b/valuerts-v2.5.1 has no row for it).
2. **EkstaP's full selection 99 vs 62 files, and the NameRTS error text: the configuration-exclusion rule.** TOOL_ADJUSTMENTS.md's general rule (29e11fd, 2026-12-05 18:45) says that test files the project's configuration excludes are not passed to any tool by name. B1b's pytest rows ran before that rule. All 37 files only in B1b are under `testing/example_scripts/`, which pytest's own configuration does not collect. B3's `config_excluded.json` records "99 candidates, 37 excluded" for both EkstaP's and NameRTS's caches. The scored EkstaP selection (2816 tests) and its miss are identical, because none of the 37 files is in the universe. NameRTS fails the same way in both ("NameRTS's own test run recorded nothing (dynamic_deps empty)"). The 2 texts differ only because the quoted log says "Tests to run: 99/99" in B1b and "62/62" in B3, which moves the cut-off of the quoted tail.

So the B3 runner reproduces B1b's row for this instance; every difference comes from Proviso 2.3 → 2.5.1 or from the configuration-exclusion rule that B3 applies like any B1b run after 2026-12-05.
