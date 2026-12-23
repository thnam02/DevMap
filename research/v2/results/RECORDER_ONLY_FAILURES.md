# Map entries that pass in the plain run and fail under the recorder

Written 2026-12-24 by `research/v2/recorder_only_failures.py`. Read-only on stored maps, outcomes and source. No result,
tree or environment was changed, and nothing under results/b1c/ was read.

The confirming runs were short pytest runs in my own copies in /dev/shm/rof: a `git archive` of the map's base commit,
a `cp -a` of the SWE environment, and `git archive proviso-v2.6.2 src` for the recorder. They ran at nice 19 / ionice
idle, 1 to 25 s each. The sphinx runs used a private network namespace (`unshare -rn`), so port 7777 on the host was
never touched. The copies are deleted.

## The set

- **Maps.** The maps named by the Track E v2.6.0 rows (`rerun.map`) that have a `.skips` file beside
  `base_outcomes.json`. That is 176 maps: every B3 map (151) and the 25 B1b sympy maps. B1 and the other B1b projects
  have no skips file, so a call-phase skip cannot be told apart from a pass there.
- **Entry.** An entry counts when its map entry has `ok: false` and no `unrecorded`, and its plain-run outcome at the
  same base is passed and not a skip.
- **Count.** The script finds **75 entries**, the same number as the earlier scan (partial_records/report.md):
  - B3: 67 (pylint 26, sphinx 20, sympy 20, seaborn 1)
  - B1b sympy: 8
- **Effect on scoring.** None of the 75 is a missed failing test in any counted case. CAUSES_ALL_TOOLS.md has 27
  ValueRTS cases, and the only case-b missed test in B3 is `test_msgfmt`, which is a call-phase skip in the plain run.
  The partial records cost safety only in principle.

### How the two runs differ (source)

| | Plain run (defines outcomes) | Recorder (defines the map) |
|---|---|---|
| Processes | One pytest process for the whole target set: `pipeline.py:280-282`, args `PYTEST` at `pipeline.py:93` | One process per test file (`record.py:1-2`, `:7`). Each process is forked by `dc_engine.forkrec` from a server that has imported only pytest (`forkrec.py:21-36`, `:52`). Up to N files run at once (`record.py:193`, `:220`; v2.6.2: `:213`) |
| Collection | Every test module of the suite is imported at collection, before the first test runs | Only the file's own module and its conftests are imported |
| Order | Collection order of the whole suite | Within a file: the file's own order. Across files: longest file first (`record.py:215`; v2.6.2 `:235`). This does not matter, because no state crosses between files |
| Directory | `cwd=tree` (`pipeline.py:281`) | `cwd=root`, the same tree (`record.py:180`, `:191`; v2.6.2 `:200`, `:211`) |
| Args | `-p no:cacheprovider -p outcomes -p no:randomly --maxfail=1000000 --tb=no -q --continue-on-collection-errors` | `-p dc_engine.covplugin -p no:cacheprovider -q --tb=no -p no:randomly` (`record.py:165-166`; v2.6.2 `:185`) |
| Before-test hook | none | none for B1b and B3 (`b1b.py:107`, `b3.py:446`: `before_test: ""`) |

- **Tags.** `record.py` is blob 34af5ef36 in v2.5.1 and v2.6.0, and v2.6.2 only shifts its lines by 20. `forkrec.py`
  (8a83fb896) and `covplugin.py` (f1c68e908) are the same blob in all three tags.
- **`ok`.** It is the call phase's `report.passed` (covplugin.py:711, written at :689).
- **Directory.** The working directory is the same tree in both runs, so the directory is not a cause in any group.

## Groups

### 1. sympy `test_pinjoint_arbitrary_axis`: own process per file (module-level flag set by another test module). Established.

**Entries (28)**, all `sympy/physics/mechanics/tests/test_joint.py::test_pinjoint_arbitrary_axis`:
- B3, 20 maps: sympy__sympy-22080, 22098, 22236, 22402, 22456, 22706, 22714, 22740, 22773, 22840, 22914, 23117, 23191,
  23262, 23296, 23413, 23534, 23808, 23824, 23950.
- B1b, 8 maps: sympy__sympy-22098, 22706, 22934, 22969, 23117, 23191, 23262, 23824.
- Each record holds 1,023-1,049 functions and 5 fixture keys, so the body ran up to the failing assert.

**Mechanism:**
- **The flag.** `sympy/physics/vector/vector.py:25` has `simp = False`. With `Vector.simp` true, vector methods pass
  their results through `trigsimp` (vector.py:110-111).
- **Who sets it.** Six test modules set `Vector.simp = True` at import time:
  - `sympy/physics/mechanics/tests/test_functions.py:14`
  - `sympy/physics/vector/tests/test_vector.py:7`, `test_output.py:5`, `test_functions.py:10`, `test_frame.py:11`,
    `test_dyadic.py:6`
- **What fails without it.** The test asserts `angle.xreplace({omega: 1}) == 0` (test_joint.py:219 at 22080), and that
  holds only on the simplified form.
- **Plain run.** Collection imports those modules, so the flag is on and the test passes.
- **Recorder.** It runs `test_joint.py` in its own process, where none of them is imported. The flag stays off and the
  assert fails.

**Evidence** (copy at sympy-22080's base cdb0407cb7, env sympy__sympy__1.10):
- File alone, plain args: `1 failed, 7 passed`. The failure is
  `assert acos(sqrt(2)*(sqrt(2)*(1/2 - cos(theta_J(t))/2)/2 + ...)) == 0` at test_joint.py:219.
- File alone with `Vector.simp = True` set first: passes.
- Each earlier file of the same directories, followed by the test:
  - passes after the six modules above;
  - fails after test_body.py, test_fieldfunctions.py, test_point.py and test_printing.py, which do not set the flag.
- With `SYMPY_USE_CACHE=no` the result is the same, so sympy's cache is not the cause.
- Both lines (mechanics/tests/test_functions.py `Vector.simp = True` and the assert) are present at the base of all 28
  maps (`git show`, column `source_check`).

### 2. pylint `test_wildcard_import_init` / `_non_init`: own process per file (sys.path entry added by another test module). Established.

**Entries (26):** `tests/checkers/unittest_imports.py::TestImportsChecker::test_wildcard_import_init` and
`::test_wildcard_import_non_init`, in 13 B3 maps each: pylint-dev__pylint-4339, 4398, 4492, 4669, 4970, 5136, 5175,
5231, 6059, 6358, 6386, 6412, 6556.

**Mechanism:**
- **The module needed.** Both tests ask astroid for `init_wildcard` / `wildcard` from `tests/regrtest_data`
  (unittest_imports.py:146, :153). The checker then resolves `from empty import *`.
- **Where `empty` comes from.** `empty` is found only if `tests/regrtest_data` is on `sys.path`.
- **Who adds it.** `tests/test_regr.py:31-32` adds it at import time (`sys.path.insert(1, REGR_DATA)`).
- **Plain run.** Collection imports test_regr.py before any test runs.
- **Recorder.** `unittest_imports.py` runs in its own process, where test_regr.py is never imported. The checker then
  adds an `import-error` message.
- **Agreement.** This matches the earlier finding of a sys.path dependence on test_regr.py before c0fe1c5cf.

**Evidence** (copy at pylint-4339's base 00b3d3aeb5, env pylint-dev__pylint__2.8):
- File alone: `2 failed, 4 passed`. Got `import-error` ('empty') plus `wildcard-import`, where `wildcard-import` alone
  was expected.
- `tests/test_regr.py` followed by `unittest_imports.py`, in one process: `24 passed`.
- Both lines are present at the base of all 13 maps.

### 3. seaborn `test_theme_params`: own process per file plus order (global colour codes set by earlier test files). Established.

**Entry (1):** B3 mwaskom__seaborn-2996 (row `::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022`),
`tests/_core/test_plot.py::TestPlotting::test_theme_params`.

**Mechanism:**
- **What `theme_context` does.** At this base, `theme_context` (seaborn/_core/plot.py:91-108) maps matplotlib's single
  letter colour codes to seaborn's "deep" colours while the plot is drawn. Afterwards it restores the codes it found.
- **What the test checks.** `same_color(facecolor, "r")` (test_plot.py:885), evaluated after the context has closed.
- **Plain run.** The plain run collects `tests/test_*.py` before `tests/_core/`. Tests in `tests/test_axisgrid.py`,
  `tests/test_rcmod.py` and `tests/test_utils.py` have by then left seaborn's colour codes installed globally, so the
  restored "r" equals the drawn colour and the test passes.
- **Recorder.** In its own process "r" is matplotlib's (1, 0, 0), and the drawn face (0.769, 0.306, 0.322) does not
  match.
- **Not collection.** This is state left by running tests, not by importing modules. The whole `tests` directory
  collected with only this test selected still fails.

**Evidence** (copy at base cae88409ee, env mwaskom__seaborn__0.12):
- Test alone: fails (1 run). File alone: fails in 3 of 3 runs with plain args and 3 of 3 with the recorder's args.
- Each of the 14 `tests/test_*.py` files followed by the test:
  - passes only after test_axisgrid.py, test_rcmod.py and test_utils.py;
  - fails after the other 11.
- Only 2996 (and B1b 2996 and 3010, outside this set because B1b seaborn has no skips file) show this. In the other
  nine B3 seaborn maps, and in the other B1b seaborn maps, the entry is `ok: true`. Their bases' code was not compared.

### 4. sphinx linkcheck, 19 entries: the same file in both runs; a leaked port-7777 socket, freed only by cyclic GC. Mechanism established; the process difference that changes GC timing is likely.

**Entries (19)**, all in `tests/test_build_linkcheck.py`. Each record has 0 functions and 13-15 fixture keys: the test
stopped before `app.build()`.

| B3 map | Row(s) | Tests |
|---|---|---|
| sphinx-doc__sphinx-9698 | 2 | test_TooManyRedirects_on_HEAD, test_too_many_requests_retry_after_int_delay, _HTTP_date, _without_header |
| sphinx-doc__sphinx-9828 | 2 | test_too_many_requests_retry_after_int_delay, _HTTP_date, _without_header, test_too_many_requests_user_timeout, test_get_after_head_raises_connection_error |
| sphinx-doc__sphinx-9829 | 1 | test_TooManyRedirects_on_HEAD, retry_after_int_delay, _HTTP_date, _without_header, user_timeout, test_get_after_head_raises_connection_error |
| sphinx-doc__sphinx-9902 | 2 | test_get_after_head_raises_connection_error |
| sphinx-doc__sphinx-9931 | 1 | retry_after_without_header, user_timeout, test_get_after_head_raises_connection_error |

**Mechanism:**
- **The leak.**
  - In these sphinx 4.x bases, `tests/utils.py:16` binds `HTTPServer(("localhost", 7777))` in the server object's
    `__init__`.
  - `HttpsServerThread.__init__` then calls `ssl.wrap_socket` (utils.py:30). That function no longer exists in the
    environments' Python 3.12.
  - The five `test_connect_to_selfsigned_*` tests therefore fail in both runs, with the port already bound.
  - The thread is never started and `terminate()` is never called, so the bound socket stays open.
- **Who holds it.** Pytest keeps the last failure in `sys.last_value` / `sys.last_traceback` (_pytest/runner.py:173,
  :176 of the environments' pytest 7.4.3), and the frames form reference cycles.
- **The victims.** The next tests that use `http_server` (port 7777) fail at the bind with `OSError: [Errno 98] Address
  already in use`, until a cyclic garbage collection frees the socket.
- **Why the sets differ.** Which tests fall victim depends on when the collector runs. That depends on the process's
  allocation history: the whole suite in one process in the plain run, one file in a forked child under the recorder.
  So the sets differ between the runs, and between bases.
- **The plain run has it too.** Its stored outcomes also lose victims: TooManyRedirects at 9828; five tests at 9902;
  TooManyRedirects, int_delay and HTTP_date at 9931. Those plain failures are not among the 75.
- **Not the other causes.** This is not cross-file state, order or directory. Both runs hit the same leak inside the same
  file.

**Evidence** (copy at 9828's base 81fb8024af, env sphinx-doc__sphinx__4.3, private network namespace):

| Run of test_build_linkcheck.py alone | Victims after the 5 https failures |
|---|---|
| plain args, 3 runs | TooManyRedirects, int_delay, HTTP_date (3 of 3 runs) |
| recorder args (v2.6.2 covplugin), 3 runs | none (3 of 3 runs) |
| plain args with `gc.disable()` | all six: TooManyRedirects, int_delay, HTTP_date, without_header, user_timeout, get_after_head |
| plain args with `gc.collect()` after each test | TooManyRedirects only (inferred: the last https failure's `sys.last_traceback` still holds the socket when it runs) |
| recorder args with `gc.collect()` after each test | TooManyRedirects only |

- **Port held by another process.** One test under the recorder's args fails with `OSError: [Errno 98]`, and its
  record is `ok: false, funcs 0, fx 15`. This is exactly the stored entry for
  `test_too_many_requests_retry_after_int_delay`.
- **Other bases.** The bind at utils.py:16 and the `ssl.wrap_socket` call are present at the bases of all five maps.
- **What stays open.** The GC timing inside the stored recordings cannot be reconstructed. That the recorder's process
  collected later there is inferred from the outcome, not measured.
- **Related entry.** ORDER_DEPENDENT.md already lists one of these tests, `test_too_many_requests_retry_after_int_delay`
  at sphinx-9829 honeycomb, as order-dependent, because it fails with its file alone. That is this same leak.

### 5. sphinx-11510 `test_connect_to_selfsigned_with_requests_env_var` (1 entry): not established

**Entry:** B3 sphinx-doc__sphinx-11510 (3 rows, e.g. `::verified/20241212_epam-ai-run-claude-3-5-sonnet`),
`tests/test_build_linkcheck.py::test_connect_to_selfsigned_with_requests_env_var`. The record has 289 functions, so the
build ran, and the failure came later.

**Findings:**
- **Not the group 4 leak.** At this sphinx 7.2 base, `tests/utils.py` uses `SSLContext.wrap_socket` and a file lock
  around each server (utils.py:36-50).
- **Reruns.** In my copy (base efeb8adfd1, env sphinx-doc__sphinx__7.2), the file alone gives `34 passed` with plain
  args twice and with the recorder's args twice.
- **Other maps.** In every other map whose base is sphinx-9982 or newer and that contains this test (22 B3 maps, 45 B1b
  maps), the entry is `ok: true`. In the 4.x maps before that, the entry also fails in the plain run (group 4's
  `ssl.wrap_socket`), so those maps are not in the set.
- **Likely cause, not shown.** Interference at recording time. `~/proviso-logs/b3.log` shows the 11510 map finishing at
  23:46:02 on 12-07 after a 75 s recording. In the same minutes the other B3 sphinx worker ran sphinx-11109 in another
  tree (testmon, NameRTS set-up, then its first case at 23:46-23:48). The tests use the fixed port 7777, and the lock
  file (`tests/test-server.lock`) is per tree, so it does not protect across trees. The map stores no message, so this
  stays unproven.

## test_import_native_module_stubs (B1 sphinx): is it the import-hook dependency in ORDER_DEPENDENT.md?

**Yes, it is the same dependency.** But ORDER_DEPENDENT.md itself does not describe an import hook.

**What ORDER_DEPENDENT.md says:**
- It lists the test under its heading `## Every order-dependent test` (line 28), in 5 rows (lines 32-36): b1 sphinx
  1156555fcc63, 465b758a35f6, dcfaa98e8072, f7b98a03c631, fdf5411c1c32.
- Its definition (line 3): a failing test is order-dependent "when it also fails with its test file run alone".
- **The hook is described elsewhere.**
  - results/b1/MISS_DIAGNOSIS_SPHINX.md, Summary (commit c49fd1af2), lines 17-22: `tests/test_ext_autodoc/test_ext_autodoc.py`
    lines 41-44 run `import pyximport; pyximport.install()` at import time. This adds `PyxImportMetaFinder` to
    `sys.meta_path`. Only with that finder does `find_spec('fish_licence.halibut')` find `halibut.pyx`, so that the
    stub `halibut.pyi` is loaded.
  - V26_GATE.md:223-225 repeats this and cites ORDER_DEPENDENT.md.
- **The source matches.** `git show 6083b5a550:tests/test_ext_autodoc/test_ext_autodoc.py`, lines 40-46: `try: import
  pyximport; pyximport.install() except ImportError: ...`, at module level.

**Why the recorder fails it the same way:**
- The recorder runs `test_ext_autodoc_importer.py` in its own process (record.py:1-2, :180/:191), where
  test_ext_autodoc.py is never imported. The finder is never installed, and the test fails exactly as it does alone.
- MISS_DIAGNOSIS_SPHINX.md section 5 recorded it fresh at the parent: file alone and test alone under the recorder both
  give `ok False`, 1 function. That is the stored record: `sphinx/ext/autodoc/importer.py:128`, 6 fixture keys.
- In the plain run, collection imports test_ext_autodoc.py first, and the test passes.
- So this is the same "own process per file" cause as groups 1 and 2, with an import hook instead of a flag or a
  sys.path entry.

**Count:**
- It is case b in **40 of the 50** B1 sphinx maps. Those 40 are every map whose test set contains it, each with 1 function
  and 0 classes in the scan.
- The other 10 maps (342b30e1de39 ... 046151a2d5ae) do not have the test at all.
- It is not among the 75, because B1 has no skips file.

## Summary

| Group | Entries | Cause class | Status |
|---|---|---|---|
| sympy test_pinjoint_arbitrary_axis | 28 (B3 20, B1b 8) | own process per file: `Vector.simp = True` set at import by other test modules | established |
| pylint test_wildcard_import_init / _non_init | 26 (B3) | own process per file: `sys.path.insert(1, REGR_DATA)` in test_regr.py at import | established |
| seaborn test_theme_params | 1 (B3) | own process per file plus order: colour codes left global by tests in earlier files | established |
| sphinx 4.x linkcheck | 19 (B3) | same file in both runs: leaked port-7777 socket freed only by cyclic GC; victims follow GC timing | mechanism established; the recorder-side timing is likely |
| sphinx-11510 requests_env_var | 1 (B3) | unknown; likely cross-tree port-7777 interference at recording time | not established |
| B1 sphinx test_import_native_module_stubs (outside the 75) | 40 B1 maps | own process per file: pyximport finder installed at import by test_ext_autodoc.py | established (MISS_DIAGNOSIS_SPHINX.md; ORDER_DEPENDENT.md lists the test) |

The directory is the same in every group.
