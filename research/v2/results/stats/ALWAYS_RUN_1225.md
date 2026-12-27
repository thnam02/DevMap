# ValueRTS's "always-run for other reasons" tests: loguru, pylint, datasette

**Exploratory (PLAN.md section 17; user, 23 Dec).** Stored data only: no test runs, no row changed. Scoring rule (visible rule main, original beside) does not apply: this file reports selected tests and test time, not completeness.

Written 2026-12-24T21:27:54Z by `research/v2/always_run_1225.py`. Rows: results/b1/<project>/rerun-v2.6.0/rows.jsonl (Track E, v2.6.0), scenarios S and F with a selection; the row's map; the v2.6.0 selection; the plain run's base durations. Share = summed base seconds of selected tests that passed in the plain run over the row's universe_s (a full-suite selection counts 0, as item 4 of 23 Dec), mean / median over scenarios.

Kinds: **own** = the test's own map entry is marked always (the recorder marks it when the test started a subprocess running project code or whose arguments it could not read, launched a process, forked, or a worker record could not be merged; the map does not store which, so the sub-kind is read from the test file at the parent commit and is *likely*, not established); **fixture** = one of its fixtures is marked always; own + fixture = item 4's column. Beside the column, also always run because the map does not know them: **nomap-param** (no entry, a parametrised id whose function has entries with other parameters: ids that differ between runs), **nomap-gen** (no entry for the function at all: generated at collection or not seen at record), **nomap-other**. The sub-kind is read per commit, so a test whose file changed between commits can appear under two sub-kinds (its distinct count in each). **Deviation from PLAN.md 17, recorded:** PLAN.md 17 reads the test file only; the conftest.py files above it were added after the first run (in /dev/shm, before this file) showed datasette tests in tests/test_cli_serve_server.py whose file shows no process use at some commits while their server fixture lives in a conftest.py.

## loguru

100 scenarios (18 full-suite). Column (own + fixture): mean / median 8.436% / 11.546% of suite time (item 4, 23 Dec: 8.436% / 11.546%).

| kind | distinct tests | share mean / median % | groups | three largest groups (mean share %) |
|---|---|---|---|---|
| own: subprocess (likely: the test file starts processes) | 107 | 8.436 / 11.546 | 5 | `tests/test_exceptions_formatting.py::test_exception_others` 2.398; `tests/test_exceptions_formatting.py::test_backtrace` 2.249; `tests/test_exceptions_formatting.py::test_diagnose` 1.541 |

Three largest groups of the column: `tests/test_exceptions_formatting.py::test_exception_others` 2.398%; `tests/test_exceptions_formatting.py::test_backtrace` 2.249%; `tests/test_exceptions_formatting.py::test_diagnose` 1.541%.

Tests in every non-full selection of the project: 0.

## pylint

100 scenarios (10 full-suite). Column (own + fixture): mean / median 6.722% / 7.885% of suite time (item 4, 23 Dec: 6.722% / 7.885%).

| kind | distinct tests | share mean / median % | groups | three largest groups (mean share %) |
|---|---|---|---|---|
| nomap-param | 27 | 0.101 / 0.0 | 2 | `tests/testutils/test_lint_module_output_update.py::test_update_of_functional_output` 0.092; `tests/test_self.py::TestRunTC::test_stdin` 0.009 |
| own: subprocess (likely: the test file starts processes) | 18 | 6.722 / 7.885 | 8 | `tests/test_self.py::TestCallbackOptions::test_output_of_callback_options` 2.607; `tests/test_self.py::TestCallbackOptions::test_help_msg` 1.457; `tests/test_self.py::TestCallbackOptions::test_generate_toml_config` 0.777 |

Three largest groups of the column: `tests/test_self.py::TestCallbackOptions::test_output_of_callback_options` 2.607%; `tests/test_self.py::TestCallbackOptions::test_help_msg` 1.457%; `tests/test_self.py::TestCallbackOptions::test_generate_toml_config` 0.777%.

Tests in every non-full selection of the project: 0.

## datasette

104 scenarios (10 full-suite). Column (own + fixture): mean / median 6.882% / 7.605% of suite time (item 4, 23 Dec: 6.882% / 7.605%).

| kind | distinct tests | share mean / median % | groups | three largest groups (mean share %) |
|---|---|---|---|---|
| fixture | 2 | 0.026 / 0.026 | 2 | `tests/test_cli_serve_server.py::test_serve_unix_domain_socket` 0.014; `tests/test_cli_serve_server.py::test_serve_localhost_http` 0.011 |
| own: subprocess (likely: a conftest.py fixture above the test file starts processes) | 3 | 0.648 / 0.0 | 3 | `tests/test_cli_serve_server.py::test_startup_hook_background_task_runs_on_serving_loop` 0.324; `tests/test_cli_serve_server.py::test_startup_error_fails_fast_before_port_binds` 0.291; `tests/test_telemetry_testing_kit.py::test_kit_module_itself_never_imports_the_sdk` 0.033 |
| own: subprocess (likely: the test file starts processes) | 10 | 6.208 / 7.381 | 10 | `tests/test_pytest_autoclose_plugin.py::test_opt_out_via_ini` 1.467; `tests/test_pytest_autoclose_plugin.py::test_fixture_scoped_instance_is_not_closed` 1.456; `tests/test_cli_serve_server.py::test_sigint_runs_shutdown_hooks` 0.808 |

Three largest groups of the column: `tests/test_pytest_autoclose_plugin.py::test_opt_out_via_ini` 1.467%; `tests/test_pytest_autoclose_plugin.py::test_fixture_scoped_instance_is_not_closed` 1.456%; `tests/test_cli_serve_server.py::test_startup_hook_background_task_runs_on_serving_loop` 1.051%.

Always-marked fixture keys met (scenario-test count): `tests::ds_unix_domain_socket_server@[0]` 93; `tests::ds_localhost_http_server@[0]` 62.

Tests in every non-full selection of the project: 0.

