## Summary (2026-12-07)

Five B3 cases, four of them counted, where ValueRTS (v2.5.1, frozen) did not select every broken test. In each one the
broken tests were confirmed: they failed in all 3 reruns after the patch and passed in all 3 at the base. None is
order-dependent at the base: every missed test passes with its file run alone at the base.

- **Every test whose saved record contains a changed function was selected, in all five cases**: pylint-6358 755 of
  755, sphinx-10673 (blackboxai) 433 of 433, (cortexa) 132 of 132, (glm-4.6) 185 of 185, sphinx-9698 13 of 13. The
  missed tests are exactly those whose own records, and their fixtures' records, have none of the changed functions.
  So the misses come from the recording: the map has no link from these tests to the change, and the selection rule
  followed the map.
- **sphinx (4 cases, 465 missed tests): work that sphinx does once and caches across tests.**
  - 395 of the 465 missed tests are marked as shared builds (`@pytest.mark.test_params(shared_result=...)`), and 394
    are `tests/test_build_html.py` parametrisations. The build runs once, in the first test that uses it, so only
    that test's record holds the build's functions. ValueRTS selected that test, often another parametrisation of
    the same function, and not the ones that reuse the cached result. Their records hold 4-6 functions, all assertion
    helpers.
  - The tests that are not marked shared look the same. Example: `tests/test_build.py::test_build_all[text]` (sphinx-9698)
    has 927 functions in its record but not `PyProperty.get_index_text`, while `test_build_all[dirhtml]` has it.
    The test root's source tree and its pickled environment are shared between the tests of a session, so the
    documents are read, and the changed directive code runs, only in the first build (lines below).
  - Failure messages:
    - sphinx-9698: `TypeError: not all arguments converted during string formatting`, from the patch's
      `_('%s property') % (attrname, clsname)`.
    - sphinx-10673: missing xpath nodes in the built HTML (toctree and caption numbers), plus `RecursionError` in
      glm-4.6's toctree resolution.
- **pylint-6358 (not counted: inclusion rule; 2 missed tests): a failure caused by other tests of the same file.**
  - The patch deletes `self.name = name` in `LineSet.__init__`. So `checker.close()` of the similarity checker crashes
    (`AttributeError: 'LineSet' object has no attribute 'name'`) in the tests that lint more than one module, and
    ValueRTS selected those.
  - The two missed tests, `test_functionality[func_i0013.py]` and `[func_i0014.py]`, pass when run alone after the
    patch. They fail only after those crashes, because the shared linter keeps the crashed run's messages (two extra
    `W:  8: Using a conditional statement with a constant value`, or a fatal-error line), and they then appear in the
    next test's output.
  - So this is a failure that depends on test order after the patch. The base-alone rule does not catch it, because
    at the base nothing crashes.
- **Other tools.** Traditional and testmon miss the same tests in every case where ValueRTS misses many (sphinx-9698
  196 and 194, cortexa 244 and 244, glm-4.6 21 and 21). They also record per test, so they see the same missing link.
  In the blackboxai case they miss none. NameRTS misses 0-3 of them, EkstaP none (it selects the whole suite in these
  cases), and TDAD most. Per case and tool, with the shared-build tests among the misses: the table "Broken tests each
  tool missed" below.

**The mechanism in sphinx's test code (2026-12-07).**
Line numbers are for sphinx 4.3 (sphinx-9698's base c44c295); sphinx 5.2 (sphinx-10673's base 6366162) has the same
code, with its line numbers in brackets.

1. One build directory per session.
   - `sphinx/testing/fixtures.py` `app_params`, line 103 [90]:
     `kwargs['srcdir'] = srcdir = sphinx_test_tempdir / kwargs.get('srcdir', testroot)`.
   - `sphinx_test_tempdir` (lines 232-238 [217]) is session-scoped: pytest's base temporary directory.
   - The test root is copied there only if that directory does not exist yet (lines 106-108 [93-95]).
   - So every test with the same test root uses the same directory for the whole session. Its build directory is
     `_build` (`sphinx/testing/util.py` lines 113-120 [115-120]: `builddir = srcdir / '_build'`,
     `doctreedir = builddir.joinpath('doctrees')`).
2. shared_result tests share one directory per key and skip the build.
   - Tests marked `@pytest.mark.test_params(shared_result=KEY)` get `srcdir = KEY` instead of the test root
     (fixtures.py lines 92-98 [79-83]).
   - `make_app` wraps their app in `SphinxTestAppWrapperForSkipBuilding` (lines 195-196 [179-180]). Its `build()` runs
     only `if not self.app.outdir.listdir()` (util.py lines 170-173 [171-172]).
   - So the first test of a key builds, and the others read the HTML it wrote.
   - `SharedResult` (fixtures.py lines 43-62 [35]) also replays the first test's status and warning text. Its cache is
     cleared once per module (lines 210-212 [195-196]).
3. Tests without shared_result still reuse the first build's environment.
   - Sphinx loads the pickled environment from `_build/doctrees/environment.pickle` (`sphinx/application.py`
     `_init_env`, lines 300-309).
   - A later build reads only the documents that are outdated (`sphinx/builders/__init__.py` `read`, line 375:
     `added, changed, removed = self.env.get_outdated_files(updated)`).
   - So the reading phase runs only in the first build of a test root in the session. That phase includes the
     directives: the changed `PyProperty.get_index_text` and `TocTree.parse_content`. Example:
     `test_build_all[dirhtml]` has the changed function in its record, while `test_build_all[text]` does not.
4. Which test's record holds the change.
   - Each case's section below lists, per build directory of the missed tests, the tests of that directory whose own
     record holds a changed function.
   - For 14 of the 16 shared_result keys with missed tests, one test holds it: the first one that built. The other
     two (glm-4.6's `test_intl_basic` and `test_environment_toctree_basic`) have 4 and 5. Examples:
     - `test_build_html.py::test_html5_output[images.html-expect0]` for `test_build_html_output`;
     - `test_numfig_with_numbered_toctree_warn` for `test_build_html_numfig_on`;
     - `test_intl.py::test_text_emit_warnings` for `test_intl_basic`.
   - ValueRTS selected every one of them. The later tests of the same key or test root have records of 4-6 assertion
     helpers.
   - The first test's own assertions do not always fail: in 9 of the 16 groups every test that holds the change
     passes after the patch.
     - Example: cortexa's `test_html5_output[images.html-expect0]` checks `images.html`, which the patch does not
       change. The later tests check other pages of the same build (caption numbers in `foo.html` and `bar.html`), and
       those fail.
     - So in sphinx-10673 the broken output is written in one test and found in others.
     - In sphinx-9698 the build itself raises (`TypeError`), so the first test fails too. Nothing is cached, and the
       later tests fail in their own builds.
   - Run alone after the patch, a later test builds for itself and fails: every missed test failed with only the
     missed tests run (table "The missed tests alone after the patch" in each case), except pylint-6358's two.

**Could the "always select" marking or another existing ValueRTS rule have applied? No** (answer only; the tool is
not changed).
- **Always select.** The recorder marks a test always selected only when its own recording cannot see what ran:
  - a subprocess that can run the project's code;
  - a multiprocessing or forked worker whose record cannot be merged, or that outlives its test;
  - a recording that timed out or crashed (`covplugin.py` lines 58, 355, 369, 442, 453, 649; `record.py` line 118).

  The shared-build tests run in-process and are recorded normally. Their records are complete for what ran in them,
  and the build did not run in them.
- **The fixture rule.** A test is linked to its fixtures' records. The build is not done in a fixture: `app` only
  creates the application, and the test calls `app.build()`. `app`'s record is per test, so it holds no build either.
- **The data-file rule** (v2.3, `impact._data_readers`). It links tests to the files they open, but only files in the
  project tree. The reused output and the pickled environment live in pytest's temporary directory. Besides, the
  changed files are `.py` files, which go through the coverage rules and not the data rule.
- **The import-state rule.** It covers import-time values. The changed code here is function bodies.
- So no existing rule links the later tests to the change. NameRTS (by name) and EkstaP (by file, here the whole
  suite) select them.

**How exposed sphinx is** (table "How exposed sphinx is" below, from every sphinx instance's saved map, B3 13
instances and B1b 85):
- In every version, 74-76% of the tests build through the `app` or `make_app` fixture, and so reuse the session's
  directory per test root.
- 24-33% are marked shared_result: 481-485 tests, which skip the build whenever the output exists.
- Pooled: B3 has 17,169 app tests (75%) and 6,297 shared-build tests (28%) of 22,744 tests over its instances. B1b
  has 110,396 (75%) and 41,093 (28%) of 146,538.
- A change to code that runs only while sphinx reads or builds documents is linked only to the first test of each
  test root or key. Every other test that checks that output depends on the first one's build.

**The other repositories: a cache shared between tests in the same way?**
This is a scan of the test helpers (conftest files, testing utilities, `tests/__init__.py`) at one commit per
repository, read-only, 2026-12-07. Other versions may differ. The commits: flask f736514, xarray 83b8ff0, pylint
ece593c, pytest 535a415, seaborn d47a3aa, sympy 6673d94.

None has sphinx's mechanism of a skip-if-built wrapper or build output reused on disk.

- **sympy: yes, the closest.** The cache is in memory, per test file.
  - `sympy/series/tests/test_fourier.py:16` puts `@lru_cache()` on `_get_examples()`, which calls `fourier_series`
    three times. Several tests of the file use it (`test_FourierSeries` and the operations tests), so a change in
    `sympy/series/fourier.py` runs only in the first of them.
  - More broadly, sympy's `@cacheit` (`sympy/core/cache.py`, an `lru_cache` wrapper) is on functions in 45 package
    files. The module-scoped autouse fixture `file_clear_cache` (`sympy/conftest.py:62-64`) clears it once per test
    file. So within a file, a cached function body runs only in the first test that calls it with the same
    arguments, and only that test's record holds it.
  - Sympy has no B3 rows yet (its measurement waits for your go), and B1b's sympy results are in B1b's report.
- **pylint: partly.**
  - `pylint/testutils/global_test_linter.py:20` creates `linter = create_test_linter()` at import time, shared by
    `tests/test_func.py` and `tests/checkers/unittest_variables.py`.
    - The linter's and checkers' constructors run once, while the first of those test modules is imported.
    - ValueRTS links that module import's record (`<import>@file`) to that module's tests only, not to the other
      module's.
  - `lru_cache` on node-keyed helpers (`pylint/checkers/utils.py`: `safe_infer`, `infer_all`) is never cleared, so
    results for nodes shared across tests (astroid's module cache, the standard library) are computed only the first
    time.
  - pylint-6358's miss is a different mechanism (a crashed run's messages kept in the shared linter, above). It is
    of the same family: state that one test leaves for the next.
- **xarray: partly, minor.** `xarray/backends/plugins.py:96` puts `functools.lru_cache(maxsize=1)` on
  `list_engines()` for the whole session. A change in the backend-plugin discovery (`build_engines`, `sort_backends`)
  runs only in the first test that opens a file. `core/formatting_html.py:16` caches the static files.
- **pytest: no.** `testing/code/test_source.py:78,110` build `Source(...)` once per class in `setup_class`. That is
  covered by the fixture rule (next point). The outer pytest is itself project code, so its collection and hook code
  runs outside every test. That is a known property of pytest as a subject, not a cache.
- **seaborn: no.** The only shared values are a class attribute palette in `tests/test_matrix.py:741`, computed at
  import.
- **flask: no.** The `test_apps` fixture even removes the modules a test imported.
- **Covered by the fixture rule, so not this problem.** Module-, session- and class-scoped pytest fixtures (pylint 13,
  pytest 9, seaborn 2, sympy 2, flask 1, xarray 1) are recorded in their own records and linked to every test that
  uses them. Pytest turns `setup_module`/`setup_class` into hidden autouse fixtures, so those are recorded the same
  way. sphinx's saved map has them, e.g. `tests/test_api_translator.py::setup_module`.

**Why the miss watcher and the morning report said that no tool missed a test.**
- misswatch.sh read only B1 and B1b rows; B3 rows were never read. The morning report took its line from
  misswatch and the held-out lane's `HELDOUT MISS`, so B3 was not checked.
- My overnight relay also looked for "ValueRTS miss", while misswatch logs `V25 MISS`. No B1 or B1b miss was lost
  by that: the only V25 MISS lines are the three known sphinx ones of 2026-12-01.
- Fixed 2026-12-07 02:10Z: misswatch.sh now reports every B3 case where ValueRTS's "every broken test selected" is
  false, one line per case, at once. The relay looks for `V25 MISS`.
- Of the five cases, sphinx-9698 (lingma) was written before the night of 2026-12-06/07, pylint-6358 during it, and
  the three sphinx-10673 cases after the morning report.

The base tree that the order-dependence check builds differs from the rows' base commit only in the tool's own
`.dc-engine/` state files (`import_funcs.json`, `record_times.json`). The source and test files are identical.
