# B3: cases where ValueRTS did not select every broken test

Written 2026-12-08 02:17Z by `research/v2/b3_missdiag.py` (read-only; the tool is not changed). Per case: the broken tests ValueRTS missed, their failure messages (the missed tests run once on the patched tree, plain pytest), what the patch changes, the missed tests' records in the instance's saved map, the other tools, and for each missed test its file alone at the base (orderdep.py run b3) and the 3 reruns after the patch and 3 at the base that confirmed it. Every test: `results/b3/miss_diagnosis_b3.json`.


## Update (2026-12-08): 10 more sphinx cases, by-cause line over all 17

Ten more B3 cases where ValueRTS did not select every broken test came in on 2026-12-07/08, all sphinx and all counted
(section H). With them, 17 cases: 16 sphinx (1,715 missed tests) and pylint-6358 (2).

**By cause, all 1,715 sphinx missed tests:**
- **Shared-build reuse: 1,226.**
  - 1,103 are marked `shared_result` (the 409 of the first six cases and 694 new).
  - 123 reuse a test root's built environment without the mark (79 and 44).
- **Cross-file state: 7.** These tests pass alone and with their own file after the patch and fail only in the
  full session:
  - lingma-7b's 2 apidoc tests (section F);
  - Co-PatcheR's 2 apidoc tests (the same mechanism, not run again);
  - 3 `test_markup.py` tests in lingma-72b (mechanism not traced).
- **Name lookup: 482.**
  - gpt-4o's 3 `*_warnings` tests (section G).
  - 478 in lingma-72b: an import-time `NameError` (section H). Its patch adds a parameter annotated `Config` to
    `augment_descriptions_with_types` in `sphinx/ext/autodoc/typehints.py`, which never imports `Config`. So the module
    fails to import, and every app that loads `sphinx.ext.autodoc` fails in its setup.
  - glm-4.5's `test_html_translator` (section H): `SeeAlso` changed its base class and gained its own `run`.
- **Unexplained: 0.**

**Second axis: the kind of change (2026-12-08, `research/v2/testmon_why.py`, `results/b3/TESTMON_WHY.md`).**

Each case's patch is classified from the base and patched source, package files only. The kinds are:
- function body;
- signature;
- function or method added or removed;
- class attribute;
- module fails on later import (a changed `def`'s annotation, default or decorator names something the module does not
  bind when it is imported);
- other: base classes, classes added or removed, module-level statements.

Missed tests by cause and by whether the case's patch changes only function bodies:

| Cause | Function body only (9 cases) | Also a change outside function bodies (7 cases) | All |
|---|---|---|---|
| Shared build, marked | 602 | 501 | 1,103 |
| Shared build, unmarked | 84 | 39 | 123 |
| Cross-file state | 4 | 3 | 7 |
| Name lookup | 0 | 482 | 482 |
| **All** | 690 | 1,025 | 1,715 |

The kinds of change in the 7 cases:
- signature: lingma-72b and honeycomb;
- function or method added or removed: gpt-4o, blackboxai, sweagent and glm-4.5;
- class attribute: sweagent, autocoderover and glm-4.5;
- module fails on later import: lingma-72b;
- other: blackboxai (module constants and an import) and glm-4.5 (`SeeAlso`'s base class).

**The 7 cases with a change outside function bodies are exactly the 7 where testmon misses no broken test.**
- testmon keeps one block per file for everything outside function bodies. Every test that ran a line of that file holds
  that block. Each of these patches changes it, so testmon selects every test that touched the file: 48-88% of the
  suite, against ValueRTS's 3-45%.
- That block is what links ValueRTS's missed tests in testmon's stored records, in all 7 cases. The exception is
  lingma-72b: for 49 of its tests, testmon's reason is not recorded, because its stored record for each holds only the
  test's own file.
- In the 9 cases that change only function bodies, testmon misses tests too (1 to 248 per case).

**Of ValueRTS's missed tests in the 7, how many reused a build made by an earlier test**, by the build's structure
(marked + unmarked):
- gpt-4o: 24 of 27;
- lingma-72b: 469 of 481;
- blackboxai: 4 of 4;
- sweagent: 193 of 193;
- autocoderover: 1 of 1;
- glm-4.5: 197 of 198;
- honeycomb: 121 of 121.

So in 6 of the 7, the shared-build limit and the change outside function bodies act together. The change outside
function bodies is what testmon catches; the shared build is why ValueRTS's records hold no changed function. In
lingma-72b the build structure is the same, but every missed test fails first on the import-time error.

**Every test whose own record holds a function the patch really changes was selected**, in all 17 cases. In 3 new
cases the diagnosis's list of changed functions also names a function that only a hunk's context lines touch:
- lingma-72b `typehints.setup`;
- artemis `Documenter.add_directive_header`;
- sweagent `ModuleDocumenter.__init__`.

ValueRTS correctly did not count those as changed. This is a limit of the diagnosis script's hunk-to-function mapping,
not of the tool. Its "holders" line counts them.

## Summary (2026-12-07)

Seven B3 cases, six of them counted, where ValueRTS (v2.5.1, frozen) did not select every broken test. In each one the
broken tests were confirmed: they failed in all 3 reruns after the patch and passed in all 3 at the base. For the first
five, none is order-dependent at the base: every missed test passes with its file run alone at the base. The two
sphinx-10323 cases (added 2026-12-07 ~10:50Z, section G) have not had that check: it needs a run, and their misses are
explained without one.

- **Every test whose saved record contains a changed function was selected, in all seven cases**: pylint-6358 755 of
  755, sphinx-10673 (blackboxai) 433 of 433, (cortexa) 132 of 132, (glm-4.6) 185 of 185, sphinx-9698 13 of 13,
  sphinx-10323 (ugaiforge) 42 of 42, (mini-v0.0.0-gpt-4o) 45 of 45. The missed tests are exactly those whose own
  records, and their fixtures' records, have none of the changed functions. So the misses come from the recording: the
  map has no link from these tests to the change, and the selection rule followed the map.
- **sphinx (6 cases, 493 missed tests): work that sphinx does once and caches across tests.**
  - 409 of the 493 missed tests are marked as shared builds (`@pytest.mark.test_params(shared_result=...)`), and 407
    are `tests/test_build_html.py` parametrisations. The build runs once, in the first test that uses it, so only
    that test's record holds the build's functions. ValueRTS selected that test, often another parametrisation of
    the same function, and not the ones that reuse the cached result. Their records hold 4-6 functions, all assertion
    helpers.
  - The tests that are not marked shared look the same. Example: `tests/test_build.py::test_build_all[text]` (sphinx-9698)
    has 927 functions in its record but not `PyProperty.get_index_text`, while `test_build_all[dirhtml]` has it.
    The test root's source tree and its pickled environment are shared between the tests of a session, so the
    documents are read, and the changed directive code runs, only in the first build (lines below).
  - **By cause, all 493:** 488 are shared-build reuse: 409 marked shared_result (blackboxai 4, cortexa 192, glm-4.6
    21, lingma 178, ugaiforge 1, gpt-4o 13) and 79 that reuse a test root's built environment without the mark
    (cortexa 52, lingma 16, gpt-4o 11). The other 5 are not shared builds: 2 are state left by another test file
    (lingma's 2 apidoc tests, through `autodoc_target` in `sys.modules`, section F), and 3 are a method the patch
    removed, looked up by name in code the tests ran but never run in them at the base (gpt-4o's 3 `*_warnings`
    tests, section G).
  - Failure messages:
    - sphinx-9698: `TypeError: not all arguments converted during string formatting`, from the patch's
      `_('%s property') % (attrname, clsname)`.
    - sphinx-10673: missing xpath nodes in the built HTML (toctree and caption numbers), plus `RecursionError` in
      glm-4.6's toctree resolution.
    - sphinx-10323: not captured (the missed tests were not run again; section G gives the failure from the code).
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
  - sphinx-9698's 2 apidoc tests are of the same kind, but across test files: they fail after the patch only because
    an earlier file left `autodoc_target` in `sys.modules`, and they pass alone (section F).
- **Other tools.** Traditional and testmon miss the same tests in every case where ValueRTS misses many (sphinx-9698
  196 and 194, cortexa 244 and 244, glm-4.6 21 and 21). They also record per test, so they see the same missing link.
  In the blackboxai case they miss none. In sphinx-10323 traditional misses the same tests as ValueRTS (ugaiforge 1,
  gpt-4o 27); testmon misses ugaiforge's 1 but none of gpt-4o's 27: it selected 1,525 tests there. That patch
  changes `LiteralIncludeReader`'s class body, which testmon fingerprints as a block; it keeps no per-test reason. NameRTS misses 0-3 of them, EkstaP
  none (it selects the whole suite in these cases), and TDAD most. Per case and tool, with the shared-build tests among the misses: the table "Broken tests each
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

**A. sphinx-10673 (blackboxai): why traditional and testmon select the 4 shared-build tests and ValueRTS does not.**
The 4 tests are `test_html5_output[index.html-expect142]`, `[index.html-expect143]`, `[objects.html-expect106]` and
`[objects.html-expect107]`. All are in `shared_result=test_build_html_output`.

- **Where the change ran.** That directory's build ran in `test_html5_output[images.html-expect0]`. ValueRTS selected
  it, and it passes after the patch.
- **The 4 tests' records.** Each has 4 functions, all assertion helpers. Their `app` fixture record (284 functions)
  holds the `BuildEnvironment` code that loads the pickled environment (`sphinx/environment/__init__.py` lines
  194-501), but none of the changed functions.
- **The patch also changes code that runs at import.**
  - `environment/adapters/toctree.py` gains `SPECIAL_PAGES` and three new functions.
  - `environment/collectors/toctree.py` gains `from sphinx.builders.html import StandaloneHTMLBuilder` and
    `SPECIAL_PAGES`.
  - `BuildEnvironment` gains a method.
- **traditional selected them through its import-time rule, not through a link.** Code that runs at import changed,
  and its rule for that is "code that runs at import changed (traditional mode)" (`impact.py` lines 1080-1082). So it
  ran the full suite, 1,803 of 1,803 tests.
- **testmon selected 1,554 tests, including the 4.** It keeps fingerprints per file and block for the code each test
  ran, setup included. Its database lists `sphinx/environment/__init__.py` and
  `sphinx/environment/collectors/toctree.py` for the 4 tests: they ran code of both while the `app` fixture loaded the
  environment. Both files' module-level or class-body blocks changed. testmon keeps no per-test reason, so this is
  read from its stored fingerprints.
- **ValueRTS selected 814 tests, in two steps (`impact._selection`).**
  1. Function edits: the tests whose own or fixture records reach a changed function, 433 of them. The 4 do not.
  2. Module-level edits. Instead of traditional's full suite, ValueRTS compares the import-time state with the base.
     - New top-level definitions are left out, because no existing code reads them (line 737).
     - `BuildEnvironment`'s new method counts as a class change only when code looks attributes up by a computed name
       (lines 773-781).
     - 3 import-time values changed. The row keeps their number, not their names.
     - The tests whose records reach code that names a changed value are added (lines 1119-1198). The 4 reach none.

  So the step that left them out is the import-time comparison, which takes the place of traditional's full-suite
  rule.
- **Same cause.** It is the same shared-build cause: no test of that directory except the first ran the changed code.
  Traditional and testmon picked the 4 up through coarser rules (the whole suite, and file-level fingerprints taken
  during fixture setup), not through a link to the build. In cortexa and glm-4.6 the changes are in function bodies
  only, and traditional and testmon missed the same tests as ValueRTS.

**B. Why B1 sphinx (50 commits) and B1b sphinx (85 instances) show no shared-build miss.**
Source: `research/v2/sphinx_shared.py`, which reads the existing rows and saved maps only (ValueRTS v2.5.1 for both)
and writes `results/b3/sphinx_shared.json`. A test that builds read the documents itself when its own record has
`Builder.read_doc`. It built in a reused directory when its record has `Builder.build` but no `read_doc`.

| | Breaking scenarios | Failing tests in the map | Marked shared_result | Through app/make_app | Read documents itself | Built in a reused directory, read none | Never built in the test |
|---|---|---|---|---|---|---|---|
| B1 sphinx (S, F) | 16 | 784 | 0 | 778 | 1 | 0 | 777 |
| B1b sphinx (R) | 80 | 165 | 0 | 113 | 34 | 19 | 60 |

- **B1.** The failing tests are autodoc and autosummary tests: 772 of the 778 are in `tests/test_ext_autodoc/`, and 5
  more are autosummary tests. They use the `app` fixture but never build. All 778 were selected through their own
  record.
- **B1b.** Of the 19 tests that built in a reused directory, 18 were selected through their own record and 1 through
  the fallback to the full suite (sphinx-8509: "your edited functions run in 92% of the test time").
  - The 18 are in sphinx-10191, -10207 and -9999 (LaTeX footnotes and show_urls), -10048 and -8599 (HTML permalinks),
    and -8707 and -8721 (viewcode, epub).
  - In each, the fix's code runs while sphinx writes the output, which every build does. It does not run while sphinx
    reads the documents, which only the first build does.
  - Over all 113 failing app tests: own record 103, a fixture's record 7, full-suite fallback 2, import-time readers
    or name rules 1.
- **Mechanism or luck?** Luck in where the changes fall, not a mechanism. No B1 or B1b failing test was a
  shared_result test, and the 19 tests that reused a directory were linked only because the changed code runs in the
  writing phase. A change in the reading phase (directives, as in sphinx-9698 and -10673) would have left them
  unlinked, as in B3.

**C. The missed tests not marked shared_result, by cause.**
- **cortexa: all 52 are pickled-environment reuse.** Their builds read no document, and another test of the same
  directory did.
  - 51 are reuse through their own test root: numfig 36, toctree-maxdepth 6, root 5, footnotes 3, ext-math 1.
  - 1, `test_latex_table_custom_template_caseA`, is reuse through the shared_result key `latex-table`. That key names
    the same directory as the test root `latex-table`. `test_latex_table_tabulars`, which is shared, built first and
    read the documents.
- **lingma: 16 of 18 are environment reuse.**
  - 11 through their test root: root 7, domain-py 4.
  - 5 are partial reuse: `test_build_all[linkcheck|pseudoxml|singlehtml|text|xml]`.
    - Their `nonascii_srcdir` fixture (`tests/test_build.py` lines 29-43) copies the test root once per session into
      `sphinx_test_tempdir/test_build_all/...`, which all parametrisations share.
    - `[dirhtml]` built first. Its record has 79 functions of `sphinx/domains/python.py`, `PyProperty.get_index_text`
      among them.
    - The later ones re-read only the documents that were outdated. `[text]`'s record has 10 python.py functions and
      none of `PyProperty`.
  - 2 are something else and not resolved from the saved data: `test_ext_apidoc.py::test_simple` and
    `::test_multibyte_parameters`.
    - They build documents that apidoc generates into a fresh per-test directory (the `apidoc` fixture, lines 23-31),
      so there is no reuse.
    - Their records at the base hold no `PyProperty` function, yet after the patch they fail with the patch's
      `TypeError`.
    - Explained by a small run in section F: a module cached by an earlier test file in the same session.

**D. sympy, before the measurement.** In B1 sympy (50 commits, 24 breaking scenarios, 39 failing tests), no failing
test was selected only through a fallback.
- No scenario ran the full suite, and none of the 37 failing tests in the map is marked always selected.
- The other 2 are a file-level collection failure (`sympy/ntheory/tests/test_qs.py`).
- These rows are ValueRTS v2.3.2: B1 sympy has no v2.5.1 rows, and B1b has no sympy rows.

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

**F. sphinx-9698 (lingma): the 2 apidoc tests, `test_ext_apidoc.py::test_simple` and `::test_multibyte_parameters`.**
- **The run.** It ran on 2026-12-07 at 04:05:51Z in the B3 lane, between two cases: worker 0 stopped at its case
  boundary, the run used B3's cores (2,4) under its memory cap (4 GB), and worker 0 started again at 04:06:09Z. It
  ran the two tests under a call tracer (`b3_missdiag.py trace`, output `b3missdiag/<case>.trace.json`) in three
  ways: alone at the base, with their whole file at the base, and alone after the patch. All three passed (2, 24 and
  2 tests). The failure itself comes from the earlier rerun of all 196 failing tests in one session (junit kept beside
  it).
- **Where the TypeError is raised.** The traceback below is identical for both tests:
  `tests/test_ext_apidoc.py:56 test_simple: app.build()` → `builders/__init__.py:475 read_doc` → `io.py:189` →
  `ext/autodoc/directive.py:173 run` (the `automodule:: autodoc_target` that apidoc wrote) → `directives/__init__.py:208`
  (nested content) → `directives/__init__.py:200 run` → `domains/python.py:558 add_target_and_index` →
  `domains/python.py:939 PyProperty.get_index_text`: `return _('%s property') % (attrname, clsname)`.
  The patch's only change is on that line: it turns `'%s (%s property)'` into `'%s property'` but still passes two
  arguments.
- **The changed function on the stack** is `PyProperty.get_index_text` (sphinx/domains/python.py:927 at the base). It
  runs for every property that autodoc documents.
- **Why it is absent from the two base records: a module cache shared between test files.** It is not a subprocess,
  and it is not code that ran before the recording started.
  - apidoc writes a `conf.py` without `sys.path.insert` (`--append-syspath` is off), so in a fresh interpreter
    `autodoc_target` cannot be imported. The automodule then documents nothing, and no property's index text is made.
    The trace shows this. Alone, and with their file, the two tests call only `python.py`'s class bodies and
    `PythonDomain` setup, never `get_index_text`. Their base records hold the same 28 `python.py` entries, all at
    import or setup time.
  - In a session that runs the whole suite, an earlier test file builds the test root `root` first, for example
    `test_environment.py::test_object_inventory`, the test just before them in the rerun. That root's `conf.py` appends
    its directory to `sys.path` (line 9), and its `autodoc.txt` imports `autodoc_target`.
    `SphinxTestApp.cleanup()` (`sphinx/testing/util.py`, around line 143) restores `sys.path`, but it removes only
    `autodoc_fodder` from `sys.modules`. So `autodoc_target` stays in `sys.modules`, and autodoc's `import_module`
    (`importer.py:70`, `importlib.import_module`) returns it in the apidoc tests. Its properties (lines 93, 167 and
    174) are then documented, which calls the changed function.
  - The recorder runs one fresh interpreter per test file (`src/dc_engine/record.py`, line 1: so that results cached by
    one file's tests cannot hide another file's dependencies). The base records therefore show these tests as they
    behave in their own interpreter, where nothing is cached. The scored run after the patch (`pipeline.run_tests`)
    is one pytest session for the whole suite, where the module is cached. The dependency exists only through state
    left by another file.
- **Did any ValueRTS rule apply as written?** No.
  - Function edits: the changed function is not in either test's record, nor in a record of its fixtures (`apidoc`,
    `make_app`, `tempdir`).
  - Import-state comparison: the patch changes one function body, so the import-time state is the same.
  - Always select: that rule covers what the recorder cannot see (subprocesses, unmerged or leaked workers, timeouts),
    and none of these happened. The tests ran in-process and their recording is complete for their own interpreter.
  - Data files: `tests/roots/test-root/autodoc_target.py` is unchanged and never read in these tests' records.
  - Name index: no reader of the changed name is in these tests.
  - So the miss is a difference in execution model between recording (an interpreter per file) and the scored run (one
    session), not a rule that failed to fire. Like pylint-6358, these are failures that depend on test order after
    the patch: they pass alone after the patch. The order-dependence check does not mark them, because it tests the
    base.

**G. sphinx-10323 (2026-12-07, ugaiforge and mini-v0.0.0-gpt-4o).** Both counted. Read-only, from the rows, the
instance's saved map and the base tree; no run (the missed tests' failure messages are not captured, and their files
alone at the base were not checked). Both patches change `sphinx/directives/code.py` `LiteralIncludeReader`
(`prepend_filter`, and `append_filter` or `end_filter`), which runs while sphinx reads a document with a
`literalinclude`.
- **ugaiforge: 1 of 2 broken tests missed**, `test_html5_output[includes.html-expect21]`. It is marked
  `shared_result=test_build_html_output`: the build ran in `test_html5_output[images.html-expect0]`, which ValueRTS
  selected; the missed test's record has 4 functions, none of `LiteralIncludeReader`. Shared-build reuse, marked.
  Traditional, testmon and TDAD miss it too; NameRTS and EkstaP do not.
- **mini-v0.0.0-gpt-4o: 27 of 49 missed.** The patch re-indents `prepend_filter` one level, so it becomes a function
  defined inside `end_filter` after its `return`. The class no longer has `prepend_filter`.
  - 13 marked shared_result: 12 `test_html5_output[includes.html-*]` and `[subdir/includes.html-*]`
    (`test_build_html_output`, built in `[images.html-expect0]`, selected), and `test_intl.py::test_gettext_literalblock`
    (`test_intl_gettext`, built in `test_gettext_section`, selected).
  - 11 unmarked, pickled-environment reuse: `tests/test_directive_code.py` tests of the test root `directive-code`
    (`test_literal_include`, `test_linenothreshold`, `test_literalinclude_*` and others). Their builds read no document;
    the first reader of that root was `test_build_manpage.py::test_captioned_code_block`, which ValueRTS selected.
  - 3 not shared builds: `test_build_html.py::test_html_warnings`, `test_build_latex.py::test_latex_warnings`,
    `test_build_texinfo.py::test_texinfo_warnings` (test root `warnings`; each read the documents itself).
    - `tests/roots/test-warnings/index.rst` has `.. literalinclude:: wrongenc.inc` with `:language: none`, and the tests
      expect the warning "file '.../wrongenc.inc' seems to be wrong, try giving an :encoding: option".
    - At the base, `LiteralIncludeReader.read` (code.py lines 219-234) builds its list of bound filter methods,
      `self.prepend_filter` among them (line 227), and then calls `read_file`, which raises on the encoding. So no
      filter runs. The 3 records hold `read` and `read_file`, and none of the filters.
    - After the patch, `self.prepend_filter` raises `AttributeError` at line 227, before `read_file`.
      `LiteralInclude.run` (line 447-448) turns any exception into a warning, so the expected warning is replaced by
      the `AttributeError` text and the 3 tests fail.
    - So the tests depend on the method's name, through an attribute lookup in code they ran, not on the method's
      body. The function-edit rule links tests whose records hold the removed function; these never ran it. The
      import-state comparison counted no changed value (the row's `import_state_changed` is 0), and a method is not
      a value it compares. No rule as written applies.
  - Traditional misses the same 27. testmon, NameRTS and EkstaP miss none. TDAD misses 17: 16 of these (the 13 marked
    and the 3 warnings tests) and `test_ext_viewcode.py::test_local_source_files`.

**H. Ten more sphinx cases (2026-12-08).** All counted. Read-only from the rows, the saved maps and the base trees
(`b3_missdiag.py write`, `sphinx_shared.py`). Two cases also had a small run: the missed tests run once on the patched
tree (`b3_missdiag.py run`, 2026-12-08 01:55-01:57Z, CPU 9, while no B3 sphinx case ran). That was lingma-72b and
glm-4.5, the two cases with misses the saved data could not explain.

The table gives, per case, the broken tests each tool missed (ValueRTS / traditional / testmon / NameRTS / EkstaP),
then ValueRTS's misses by cause:
- *marked*: shared build, `shared_result`;
- *unmarked*: shared build, test-root reuse;
- *cross-file*: state left by another test file;
- *name*: name lookup.

| Case | Broken | Missed: V / trad / testmon / NR / EkstaP | Marked | Unmarked | Cross-file | Name | Unexplained |
|---|---|---|---|---|---|---|---|
| sphinx-10435 mini-v1.7.0 gpt-5-nano | 81 | 27 / 27 / 27 / 0 / 0 | 27 | 0 | 0 | 0 | 0 |
| sphinx-10449 lingma-swe-gpt-72b | 600 | 481 / 485 / 0 / 5 / 0 | 0 | 0 | 3 | 478 | 0 |
| sphinx-10449 artemis | 119 | 2 / 2 / 2 / 0 / 0 | 2 | 0 | 0 | 0 | 0 |
| sphinx-10451 marscode | 147 | 2 / 2 / 2 / 17 / 0 | 2 | 0 | 0 | 0 | 0 |
| sphinx-10807 sweagent claude3.5 | 286 | 193 / 0 / 0 / 3 / 0 | 177 | 16 | 0 | 0 | 0 |
| sphinx-10807 autocoderover-v2.0 | 150 | 1 / 0 / 0 / 0 / 0 | 1 | 0 | 0 | 0 | 0 |
| sphinx-11510 mini-v1.9.1 glm-4.5 | 225 | 198 / 0 / 0 / 0 / 0 | 185 | 12 | 0 | 1 | 0 |
| sphinx-9591 patchpilot Co-PatcheR | 208 | 196 / 196 / 198 / 7 / 0 | 178 | 16 | 2 | 0 | 0 |
| sphinx-9591 mini-v1.0.0 o3 | 24 | 1 / 1 / 1 / 0 / 0 | 1 | 0 | 0 | 0 | 0 |
| sphinx-9902 honeycomb | 163 | 121 / 121 / 0 / 0 / 0 | 121 | 0 | 0 | 0 | 0 |
| **all 10** | 2,003 | 1,222 / 834 / 230 / 32 / 0 | 694 | 44 | 5 | 479 | 0 |

**lingma-72b: an import-time name error, not shared builds.**
- 478 of its 481 missed tests fail with `NameError: name 'Config' is not defined`, 462 of them already in setup.
- The patch changes the signature of `augment_descriptions_with_types` to `config: Config`. `typehints.py` imports
  `Config` nowhere and has no postponed annotations, so the `def` raises when the module is imported.
- `sphinx.ext.autodoc` loads `sphinx.ext.autodoc.typehints` as an extension. Every app whose `conf.py` or test marker
  loads autodoc therefore fails when it is created, whether it would build or reuse a build.
- The 177 marked shared_result tests among them fail for this reason, not because of shared builds, so they are
  counted under name lookup here. The 7 apidoc tests fail the same way, for the same reason.
- **Why ValueRTS did not see it.**
  - The row has `changed_functions` 2 and `import_state_changed` 0, and ValueRTS did not run the full suite.
  - The function-edit rule selected every test whose record holds `ClassDocumenter.add_content` (118),
    `ClassDocumenter.document_members` (113) or `augment_descriptions_with_types` (4).
  - The import-state comparison found no changed value. A module that no longer imports is not a value it compares,
    and no existing rule as written selects on it.
  - Traditional misses 485, because its import-time rule does not fire on a signature change. testmon misses none,
    because it fingerprints the `def` line's block.
- **The other 3** (`test_markup.py::test_inline[verify-...glossary...]`, `test_inline[verify-::...]`,
  `test_inline_for_unicode_latex_engine[verify-::...]`) pass when only the missed tests run and pass with their whole
  file. They fail only in the full session, so they are cross-file state. Which earlier file leaves the state was not
  traced.

**glm-4.5: shared builds, plus one name lookup.**
- 192 of the 198 missed tests fail with `AttributeError: 'TabularColumns' object has no attribute
  'parse_column_spec'`. The patch rewrites `TabularColumns.run`.
- At the base, those tests reused a build that another test had read, so their records hold no `TabularColumns` code.
  After the patch, the first build fails while reading, so nothing is cached and each later test reads, and fails, in
  its own build.
- 185 of them are marked shared_result. The 12 unmarked are 9 test-root reuses and 3 `latex-table` tests. For the
  `latex-table` tests, the first reader of that directory is `test_latex_table_tabulars` (shared, 440 functions in its
  record, selected), as cortexa's `test_latex_table_custom_template_caseA` in section C.
- `test_build_html.py::test_html_translator` reads its documents itself and fails with `assert 9 == 10`
  (`depart_with_node`).
  - Its test root `build-html-translator` has a `.. seealso::`.
  - At the base, `SeeAlso` is `class SeeAlso(BaseAdmonition)` with only `node_class`, so its `run` is docutils' and
    the record holds no project function of `SeeAlso`.
  - The patch makes it a `SphinxDirective` with its own `run`, which builds a different node.
  - So the test depends on which `run` attribute lookup finds on the class, not on a function it ran. A changed base
    class or a newly defined method is not a value the import-state comparison compares (section A), and no rule as
    written applies.

**The other 8 cases.**
- gpt-5-nano, artemis, marscode, autocoderover, o3 and honeycomb: every missed test is a shared_result test of a
  build that another, selected test made.
- sweagent and Co-PatcheR have 16 unmarked reuses each: 11 through their own test root, and 5 `test_build_all[...]`
  partial reuses (the `nonascii_srcdir` copy, as lingma-7b's in section C).
- Co-PatcheR's 2 apidoc tests change `PyProperty` (here `handle_signature`), as in lingma-7b. They are counted as the
  section F mechanism (`autodoc_target` left in `sys.modules`) without a new run.
- The failure messages of these 8 cases were not captured. They are counted by structure: the marks, the test root
  and the first reader of each directory in the saved map.
- In sweagent the patch also changes `ModuleDocumenter`'s class body (`option_spec`) and adds an `add_content`. So
  traditional runs the full suite and misses none, and testmon misses none.

## Cases

| Case | Counted | Broken | ValueRTS missed | Same tests missed by: traditional / testmon / NameRTS / EkstaP / TDAD |
|---|---|---|---|---|
| pylint-dev__pylint-6358::test/20240728_sweagent_gpt4o | no | 51 | 2 | 2 / 2 / 0 / 0 / 2 |
| sphinx-doc__sphinx-10323::verified/20250112_ugaiforge | yes | 2 | 1 | 1 / 1 / 0 / 0 / 1 |
| sphinx-doc__sphinx-10323::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20 | yes | 49 | 27 | 27 / 0 / 0 / 0 / 16 |
| sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano | yes | 81 | 27 | 27 / 27 / 0 / 0 / 27 |
| sphinx-doc__sphinx-10449::verified/20240918_lingma-agent_lingma-swe-gpt-72b | yes | 600 | 481 | 481 / 0 / 5 / 0 / 460 |
| sphinx-doc__sphinx-10449::verified/20241120_artemis_agent | yes | 119 | 2 | 2 / 2 / 0 / 0 / 2 |
| sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev | yes | 147 | 2 | 2 / 2 / 0 / 0 / 2 |
| sphinx-doc__sphinx-10673::verified/20250110_blackboxai_agent_v1.1 | yes | 17 | 4 | 0 / 0 / 0 / 0 / 4 |
| sphinx-doc__sphinx-10673::verified/20250410_cortexa | yes | 279 | 244 | 244 / 244 / 2 / 0 / 190 |
| sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm-4.6 | yes | 35 | 21 | 21 / 21 / 0 / 0 / 18 |
| sphinx-doc__sphinx-10807::test/20240620_sweagent_claude3.5sonnet | yes | 286 | 193 | 0 / 0 / 1 / 0 / 185 |
| sphinx-doc__sphinx-10807::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 | yes | 150 | 1 | 0 / 0 / 0 / 0 / 1 |
| sphinx-doc__sphinx-11510::verified/20250822_mini-v1.9.1_glm-4.5 | yes | 225 | 198 | 0 / 0 / 0 / 0 / 196 |
| sphinx-doc__sphinx-9591::verified/20250528_patchpilot_Co-PatcheR | yes | 208 | 196 | 196 / 194 / 3 / 0 / 192 |
| sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16 | yes | 24 | 1 | 1 / 1 / 0 / 0 / 1 |
| sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_lingma-swe-gpt-7b | yes | 209 | 196 | 196 / 194 / 3 / 0 / 192 |
| sphinx-doc__sphinx-9902::test/20240820_honeycomb | yes | 163 | 121 | 121 / 0 / 0 / 0 / 121 |

### Broken tests each tool missed, and how many of them are shared-build tests

Each cell: missed / of which shared-build (sphinx `@pytest.mark.test_params(shared_result=...)`), of the case's broken tests. "-": the tool did not run (its error is in the row).

| Case | Broken | ValueRTS | traditional | testmon | NameRTS | EkstaP |
|---|---|---|---|---|---|---|
| pylint-dev__pylint-6358::test/20240728_sweagent_gpt4o | 51 | 2 / 0 | 2 / 0 | 3 / 0 | 1 / 0 | 0 / 0 |
| sphinx-doc__sphinx-10323::verified/20250112_ugaiforge | 2 | 1 / 1 | 1 / 1 | 1 / 1 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx-10323::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20 | 49 | 27 / 13 | 27 / 13 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano | 81 | 27 / 27 | 27 / 27 | 27 / 27 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx-10449::verified/20240918_lingma-agent_lingma-swe-gpt-72b | 600 | 481 / 177 | 485 / 177 | 0 / 0 | 5 / 0 | 0 / 0 |
| sphinx-doc__sphinx-10449::verified/20241120_artemis_agent | 119 | 2 / 2 | 2 / 2 | 2 / 2 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev | 147 | 2 / 2 | 2 / 2 | 2 / 2 | 17 / 0 | 0 / 0 |
| sphinx-doc__sphinx-10673::verified/20250110_blackboxai_agent_v1.1 | 17 | 4 / 4 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx-10673::verified/20250410_cortexa | 279 | 244 / 192 | 244 / 192 | 248 / 192 | 3 / 0 | 0 / 0 |
| sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm-4.6 | 35 | 21 / 21 | 21 / 21 | 21 / 21 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx-10807::test/20240620_sweagent_claude3.5sonnet | 286 | 193 / 177 | 0 / 0 | 0 / 0 | 3 / 0 | 0 / 0 |
| sphinx-doc__sphinx-10807::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 | 150 | 1 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx-11510::verified/20250822_mini-v1.9.1_glm-4.5 | 225 | 198 / 185 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx-9591::verified/20250528_patchpilot_Co-PatcheR | 208 | 196 / 178 | 196 / 178 | 198 / 178 | 7 / 0 | 0 / 0 |
| sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16 | 24 | 1 / 1 | 1 / 1 | 1 / 1 | 0 / 0 | 0 / 0 |
| sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_lingma-swe-gpt-7b | 209 | 196 / 178 | 196 / 178 | 198 / 178 | 7 / 0 | 0 / 0 |
| sphinx-doc__sphinx-9902::test/20240820_honeycomb | 163 | 121 / 121 | 121 / 121 | 0 / 0 | 0 / 0 | 0 / 0 |

### How exposed sphinx is: tests that build in a reused directory, per version

Per sphinx version of B3 and B1b (one line per version; the instances' saved maps): *tests*, tests in the map; *app*, tests whose record links sphinx's `app` or `make_app` fixture (they build in `sphinx_test_tempdir/<testroot>`, which later tests of the session reuse with its `_build`); *shared*, tests marked `shared_result` (they also skip the build when the output directory has files). Ranges over the version's instances.

| Kind | Version | Instances | Tests | App (share) | Shared build (share) |
|---|---|---|---|---|---|
| B3 | 4.2 | 3 | 1675-1677 | 1274-1276 (76%) | 484 (29%) |
| B3 | 4.3 | 9 | 1681-1688 | 1280-1285 (76%) | 484 (29%) |
| B3 | 4.4 | 7 | 1735-1747 | 1302-1313 (75%) | 484 (28%) |
| B3 | 5.0 | 14 | 1743-1767 | 1309-1326 (75%) | 467-485 (27%-28%) |
| B3 | 5.1 | 5 | 1758-1769 | 1321-1328 (75%) | 485 (27%-28%) |
| B3 | 5.2 | 4 | 1813-1817 | 1339-1343 (74%) | 485 (27%) |
| B3 | 5.3 | 1 | 1820 | 1346 (74%) | 485 (27%) |
| B3 | 6.2 | 3 | 1822-1827 | 1353-1359 (74%-75%) | 485 (27%) |
| B3 | 7.1 | 5 | 1856-1890 | 1405-1439 (76%) | 485 (26%) |
| B3 | 7.2 | 5 | 1892-2028 | 1436-1502 (74%-76%) | 485 (24%-26%) |
| B3 | all | 56 | 99501 | 74861 (75%) | 27120 (27%) |
| B1b | 3.5 | 18 | 1580-1610 | 1192-1220 (75%-76%) | 481-484 (30%) |
| B1b | 4.0 | 5 | 1478-1598 | 1119-1210 (75%-76%) | 481 (30%-33%) |
| B1b | 4.2 | 3 | 1675-1677 | 1274-1276 (76%) | 484 (29%) |
| B1b | 4.3 | 12 | 1681-1688 | 1280-1285 (76%) | 484 (29%) |
| B1b | 4.4 | 7 | 1735-1747 | 1302-1313 (75%) | 484 (28%) |
| B1b | 5.0 | 16 | 1743-1767 | 1309-1326 (75%) | 467-485 (27%-28%) |
| B1b | 5.1 | 5 | 1758-1769 | 1321-1328 (75%) | 485 (27%-28%) |
| B1b | 5.2 | 4 | 1813-1817 | 1339-1343 (74%) | 485 (27%) |
| B1b | 5.3 | 1 | 1820 | 1346 (74%) | 485 (27%) |
| B1b | 6.2 | 3 | 1822-1827 | 1353-1359 (74%-75%) | 485 (27%) |
| B1b | 7.1 | 5 | 1856-1890 | 1405-1439 (76%) | 485 (26%) |
| B1b | 7.2 | 6 | 1892-2029 | 1436-1503 (74%-76%) | 485 (24%-26%) |
| B1b | all | 85 | 146538 | 110396 (75%) | 41093 (28%) |

## pylint-dev__pylint-6358::test/20240728_sweagent_gpt4o

- **Case.** pylint-dev__pylint-6358, submission `20240728_sweagent_gpt4o`; not counted (inclusion rule). 51 broken tests; ValueRTS selected 655 of 1382 and missed 2.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `pylint/checkers/similar.py:549 stripped_lines`, `pylint/checkers/similar.py:652 LineSet.__init__`, `pylint/checkers/similar.py:902 Run`; module level: `sim/b.py` new file, `sim/c.py` new file.

```diff

diff --git a/pylint/checkers/similar.py b/pylint/checkers/similar.py
index 43bbf9bba..ef3cb012b 100644
--- a/pylint/checkers/similar.py
+++ b/pylint/checkers/similar.py
@@ -564,6 +564,8 @@ def stripped_lines(
     """
     if ignore_imports or ignore_signatures:
         tree = astroid.parse("".join(lines))
+        print(f"ignore_imports: {ignore_imports}")
+        tree = astroid.parse("".join(lines))
     if ignore_imports:
         node_is_import_by_lineno = (
             (node.lineno, isinstance(node, (nodes.Import, nodes.ImportFrom)))
@@ -658,7 +660,7 @@ class LineSet:
         ignore_imports: bool = False,
         ignore_signatures: bool = False,
     ) -> None:
-        self.name = name
+        print(f"LineSet initialized with ignore_imports: {ignore_imports}")
         self._real_lines = lines
         self._stripped_lines = stripped_lines(
             lines, ignore_comments, ignore_docstrings, ignore_imports, ignore_signatures
@@ -900,7 +902,6 @@ def usage(status=0):
 
 
 def Run(argv=None):
-    """Standalone command line access point."""
     if argv is None:
         argv = sys.argv[1:]
 
@@ -933,7 +934,7 @@ def Run(argv=None):
         elif opt in {"--ignore-signatures"}:
             ignore_signatures = True
     if not args:
-        usage(1)
+        print(f"ignore_imports in Similar: {ignore_imports}")
     sim = Similar(
         min_lines, ignore_comments, ignore_docstrings, ignore_imports, ignore_signatures
     )
diff --git a/sim/b.py b/sim/b.py
new file mode 100644
index 000000000..c0f50e183
--- /dev/null
+++ b/sim/b.py
@@ -0,0 +1,5 @@
+import os
+import sys
+import argparse
+import random
+import math
diff --git a/sim/c.py b/sim/c.py
new file mode 100644
index 000000000..c0f50e183
--- /dev/null
+++ b/sim/c.py
@@ -0,0 +1,5 @@
+import os
+import sys
+import argparse
+import random
+import math
```

- **Missed tests by file:** `tests/test_func.py` 2.
- **Failure messages** (missed tests run once on the patched tree, 2026-12-07T02:37:14Z):
  - 1 x `AssertionError: Wrong output for '/home/thnam/proviso-work/v2/b3-pylint-dev__pylint/trees/wmd/tests/messages/func_i0013.txt':`
  - 1 x `AssertionError: Wrong output for '/home/thnam/proviso-work/v2/b3-pylint-dev__pylint/trees/wmd/tests/messages/func_i0014.txt':`
- **The missed tests' records in the saved map:**
  - 1 x its record (99 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (100 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 0 of 2 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 2 of 2, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 755, of which ValueRTS selected 755 (e.g. `tests/checkers/unittest_similar.py::test_get_map_data`, `tests/checkers/unittest_similar.py::test_help`, `tests/checkers/unittest_similar.py::test_ignore_comments`, `tests/checkers/unittest_similar.py::test_ignore_docstrings`).
- **Other tools** (same missed tests / their own misses): traditional 2 / 2; testmon 2 / 3; NameRTS 0 / 1; EkstaP 0 / 0; TDAD 2 / 38.
- **The missed tests alone after the patch** (only the missed tests run): passes alone; fails with the rest of its file 2.
- **File alone at the base:** passes alone 2 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 2 tests; at the base, failed 0 of 3: 2 tests. Flaky after the patch (case-wide): 0; at the base: 0.

| Missed test | Failure | Record vs change | Also missed by | Alone at base | Reruns failed (patch / base) |
|---|---|---|---|---|---|
| `tests/test_func.py::test_functionality[func_i0013.py]` | AssertionError: Wrong output for '/home/thnam/proviso-work/v2/b3-pylint-dev__pylint/trees/wmd/tests/messages/func_i0013. | its record (99 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_func.py::test_functionality[func_i0014.py]` | AssertionError: Wrong output for '/home/thnam/proviso-work/v2/b3-pylint-dev__pylint/trees/wmd/tests/messages/func_i0014. | its record (100 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |

## sphinx-doc__sphinx-10323::verified/20250112_ugaiforge

- **Case.** sphinx-doc__sphinx-10323, submission `20250112_ugaiforge`; counted. 2 broken tests; ValueRTS selected 46 of 1739 and missed 1.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/directives/code.py:343 LiteralIncludeReader.prepend_filter`, `sphinx/directives/code.py:350 LiteralIncludeReader.append_filter`.

```diff
diff --git a/sphinx/directives/code.py b/sphinx/directives/code.py
index 2bf31d0..ee3a365 100644
--- a/sphinx/directives/code.py
+++ b/sphinx/directives/code.py
@@ -343,14 +343,26 @@ class LiteralIncludeReader:
     def prepend_filter(self, lines: List[str], location: Tuple[str, int] = None) -> List[str]:
         prepend = self.options.get('prepend')
         if prepend:
-            lines.insert(0, prepend + '\n')
+            # Find indentation from first non-empty line
+            indent = ''
+            for line in lines:
+                if line.strip():
+                    indent = re.match(r'^\s*', line).group()
+                    break
+            lines.insert(0, indent + prepend + '\n')
 
         return lines
 
     def append_filter(self, lines: List[str], location: Tuple[str, int] = None) -> List[str]:
         append = self.options.get('append')
         if append:
-            lines.append(append + '\n')
+            # Find indentation from last non-empty line
+            indent = ''
+            for line in reversed(lines):
+                if line.strip():
+                    indent = re.match(r'^\s*', line).group()
+                    break
+            lines.append(indent + append + '\n')
 
         return lines
```

- **Missed tests by file:** `tests/test_build_html.py` 1.
- **Failure messages** (missed tests run once on the patched tree: not run yet):
  - 1 x `no message captured`
- **The missed tests' records in the saved map:**
  - 1 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 1 of 1 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 1 of 1, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 42, of which ValueRTS selected 42 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_gettext.py::test_build_gettext`, `tests/test_build_gettext.py::test_gettext_disable_index_entries`, `tests/test_build_gettext.py::test_gettext_index_entries`).
  - 1 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
- **Other tools** (same missed tests / their own misses): traditional 1 / 1; testmon 1 / 1; NameRTS 0 / 0; EkstaP 0 / 0; TDAD 1 / 1.
- **The missed tests alone after the patch** (only the missed tests run): not run 1.
- **File alone at the base:** not checked yet 1 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 1 tests; at the base, failed 0 of 3: 1 tests. Flaky after the patch (case-wide): 0; at the base: 0.

| Missed test | Failure | Record vs change | Also missed by | Alone at base | Reruns failed (patch / base) |
|---|---|---|---|---|---|
| `tests/test_build_html.py::test_html5_output[includes.html-expect21]` | - | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | not checked yet | 3 of 3 / 0 of 3 |

## sphinx-doc__sphinx-10323::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20

- **Case.** sphinx-doc__sphinx-10323, submission `20250720_mini-v0.0.0-gpt-4o-2024-11-20`; counted. 49 broken tests; ValueRTS selected 49 of 1739 and missed 27.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/directives/code.py:316 LiteralIncludeReader.end_filter`, `sphinx/directives/code.py:343 LiteralIncludeReader.prepend_filter`; module level: `conf.py` new file, `test_literalinclude.py` new file.

```diff
diff --git a/conf.py b/conf.py
new file mode 100644
index 000000000..909ed1c01
--- /dev/null
+++ b/conf.py
@@ -0,0 +1,4 @@
+# Minimal Sphinx configuration
+project = 'Test Project'
+extensions = []
+master_doc = 'index'
diff --git a/sphinx/directives/code.py b/sphinx/directives/code.py
index dc44ed314..a3a6f6861 100644
--- a/sphinx/directives/code.py
+++ b/sphinx/directives/code.py
@@ -340,10 +340,12 @@ class LiteralIncludeReader:
 
         return lines
 
-    def prepend_filter(self, lines: List[str], location: Tuple[str, int] = None) -> List[str]:
-        prepend = self.options.get('prepend')
-        if prepend:
-            lines.insert(0, prepend + '\n')
+        def prepend_filter(self, lines: List[str], location: Tuple[str, int] = None) -> List[str]:
+            prepend = self.options.get("prepend")
+            if prepend:
+                leading_whitespace = len(lines[0]) - len(lines[0].lstrip())
+                lines.insert(0, " " * leading_whitespace + prepend + "\n")
+            return lines
 
         return lines
 
diff --git a/test_literalinclude.py b/test_literalinclude.py
new file mode 100644
index 000000000..9a46a978f
--- /dev/null
+++ b/test_literalinclude.py
@@ -0,0 +1,89 @@
+from sphinx.application import Sphinx
+from sphinx.util.docutils import new_document
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.source = "test_doc.rst"
+document["source"] = "test_doc.rst"
+from sphinx.environment import BuildEnvironment
+from docutils.parsers.rst import Parser
+from docutils.frontend import OptionParser
+from docutils.utils import new_document
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.settings.source = "test_doc.rst"
+document.source = "test_doc.rst"
+document["source"] = "test_doc.rst"
+
```

- **Missed tests by file:** `tests/test_build_html.py` 13, `tests/test_directive_code.py` 11, `tests/test_build_latex.py` 1, `tests/test_build_texinfo.py` 1, `tests/test_intl.py` 1.
- **Failure messages** (missed tests run once on the patched tree: not run yet):
  - 27 x `no message captured`
- **The missed tests' records in the saved map:**
  - 11 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
  - 3 x its record (258 functions, ok True) and its fixtures' records have none of the changed functions
  - 3 x its record (134 functions, ok True) and its fixtures' records have none of the changed functions
  - 2 x its record (5 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (740 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (602 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 13 of 27 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 12 of 27, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 45, of which ValueRTS selected 45 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_gettext.py::test_build_gettext`, `tests/test_build_gettext.py::test_gettext_disable_index_entries`, `tests/test_build_gettext.py::test_gettext_index_entries`).
  - 12 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
  - 11 missed tests build in `testroot=directive-code`; tests of that directory whose record holds the change: 2 (selected 2): `tests/test_build_manpage.py::test_captioned_code_block`, `tests/test_directive_code.py::test_code_block`.
  - 3 missed tests build in `testroot=warnings`; tests of that directory whose record holds the change: 0 (selected 0).
  - 1 missed tests build in `shared_result=test_intl_gettext`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_intl.py::test_gettext_section`.
- **Other tools** (same missed tests / their own misses): traditional 27 / 27; testmon 0 / 0; NameRTS 0 / 0; EkstaP 0 / 0; TDAD 16 / 17.
- **The missed tests alone after the patch** (only the missed tests run): not run 27.
- **File alone at the base:** not checked yet 27 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 27 tests; at the base, failed 0 of 3: 27 tests. Flaky after the patch (case-wide): 0; at the base: 0.

## sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano

- **Case.** sphinx-doc__sphinx-10435, submission `20250807_mini-v1.7.0_gpt-5-nano`; counted. 81 broken tests; ValueRTS selected 350 of 1747 and missed 27.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/transforms/post_transforms/code.py:70 HighlightLanguageVisitor.visit_literal_block`, `sphinx/transforms/post_transforms/code.py:107 TrimDoctestFlagsTransform.is_pyconsole`, `sphinx/writers/html.py:444 HTMLTranslator.visit_literal_block`, `sphinx/writers/html.py:502 HTMLTranslator.visit_literal`, `sphinx/writers/html.py:706 HTMLTranslator.visit_Text`, `sphinx/writers/html5.py:403 HTML5Translator.visit_literal_block`, `sphinx/writers/html5.py:461 HTML5Translator.visit_literal`, `sphinx/writers/html5.py:650 HTML5Translator.visit_Text`, `sphinx/writers/latex.py:587 LaTeXTranslator.visit_title`, `sphinx/writers/latex.py:800 LaTeXTranslator.depart_seealso`, `sphinx/writers/latex.py:803 LaTeXTranslator.visit_rubric`, `sphinx/writers/latex.py:942 LaTeXTranslator.visit_entry`, `sphinx/writers/latex.py:1512 LaTeXTranslator.visit_raw`, `sphinx/writers/latex.py:1635 LaTeXTranslator.depart_literal_strong`, `sphinx/writers/latex.py:1638 LaTeXTranslator.visit_abbreviation`, `sphinx/writers/latex.py:1695 LaTeXTranslator.visit_literal`, `sphinx/writers/latex.py:1746 LaTeXTranslator.depart_captioned_literal_block`, `sphinx/writers/latex.py:1749 LaTeXTranslator.visit_literal_block`, `sphinx/writers/latex.py:1885 LaTeXTranslator.depart_option_list_item`, `sphinx/writers/latex.py:1888 LaTeXTranslator.visit_option_string`, `sphinx/writers/latex.py:1980 LaTeXTranslator.encode_uri`, `sphinx/writers/latex.py:1989 LaTeXTranslator.visit_Text`, `sphinx/writers/latex.py:1993 LaTeXTranslator.depart_Text`, `sphinx/writers/latex.py:2009 LaTeXTranslator.visit_math`, `sphinx/writers/latex.py:2016 LaTeXTranslator.visit_math_block`, `sphinx/writers/manpage.py:237 ManualPageTranslator.visit_rubric`, `sphinx/writers/manpage.py:293 ManualPageTranslator.visit_reference`, `sphinx/writers/manpage.py:412 ManualPageTranslator.visit_title`, `sphinx/writers/manpage.py:432 ManualPageTranslator.visit_raw`, `sphinx/writers/manpage.py:437 ManualPageTranslator.visit_meta`, `sphinx/writers/texinfo.py:210 TexinfoTranslator.init_settings`, `sphinx/writers/texinfo.py:552 TexinfoTranslator.depart_document`, `sphinx/writers/texinfo.py:556 TexinfoTranslator.visit_Text`, `sphinx/writers/texinfo.py:625 TexinfoTranslator.depart_title`, `sphinx/writers/texinfo.py:628 TexinfoTranslator.visit_rubric`, `sphinx/writers/texinfo.py:677 TexinfoTranslator.visit_reference`, `sphinx/writers/texinfo.py:743 TexinfoTranslator.visit_number_reference`, `sphinx/writers/texinfo.py:748 TexinfoTranslator.visit_title_reference`, `sphinx/writers/texinfo.py:848 TexinfoTranslator.depart_collected_footnote`, `sphinx/writers/texinfo.py:852 TexinfoTranslator.visit_footnote_reference`, `sphinx/writers/texinfo.py:1167 TexinfoTranslator.visit_raw`, `sphinx/writers/texinfo.py:1173 TexinfoTranslator.visit_figure`, `sphinx/writers/texinfo.py:1254 TexinfoTranslator.visit_system_message`, `sphinx/writers/texinfo.py:1260 TexinfoTranslator.visit_comment`, `sphinx/writers/texinfo.py:1341 TexinfoTranslator.depart_start_of_file`, `sphinx/writers/texinfo.py:1345 TexinfoTranslator.visit_centered`, `sphinx/writers/texinfo.py:1466 TexinfoTranslator.visit_desc_parameter`, `sphinx/writers/texinfo.py:1483 TexinfoTranslator.visit_desc_annotation`, `sphinx/writers/texinfo.py:1502 TexinfoTranslator.depart_inline`, `sphinx/writers/texinfo.py:1505 TexinfoTranslator.visit_abbreviation`, `sphinx/writers/texinfo.py:1544 TexinfoTranslator.depart_pending_xref`, `sphinx/writers/texinfo.py:1547 TexinfoTranslator.visit_math`, `sphinx/writers/texinfo.py:1551 TexinfoTranslator.visit_math_block`, `sphinx/writers/text.py:486 TextTranslator.visit_title`, `sphinx/writers/text.py:603 TextTranslator.visit_desc_parameter`, `sphinx/writers/text.py:611 TextTranslator.visit_desc_optional`, `sphinx/writers/text.py:1110 TextTranslator.depart_superscript`, `sphinx/writers/text.py:1113 TextTranslator.visit_footnote_reference`, `sphinx/writers/text.py:1117 TextTranslator.visit_citation_reference`, `sphinx/writers/text.py:1121 TextTranslator.visit_Text`, `sphinx/writers/text.py:1124 TextTranslator.depart_Text`, `sphinx/writers/text.py:1153 TextTranslator.visit_system_message`, `sphinx/writers/text.py:1166 TextTranslator.visit_raw`.

```diff
diff --git a/sphinx/transforms/post_transforms/code.py b/sphinx/transforms/post_transforms/code.py
index 3c3f54328..3b8ee17ae 100644
--- a/sphinx/transforms/post_transforms/code.py
+++ b/sphinx/transforms/post_transforms/code.py
@@ -73,7 +73,7 @@ class HighlightLanguageVisitor(nodes.NodeVisitor):
             node['language'] = setting.language
             node['force'] = setting.force
         if 'linenos' not in node:
-            lines = node.astext().count('\n')
+            lines = node.astext().strip().count('\n')
             node['linenos'] = (lines >= setting.lineno_threshold - 1)
 
 
@@ -105,7 +105,7 @@ class TrimDoctestFlagsTransform(SphinxTransform):
 
     @staticmethod
     def is_pyconsole(node: nodes.literal_block) -> bool:
-        if node.rawsource != node.astext():
+        if node.rawsource != node.astext().strip():
             return False  # skip parsed-literal node
 
         language = node.get('language')
diff --git a/sphinx/writers/html.py b/sphinx/writers/html.py
index b0d442aef..aa972b48b 100644
--- a/sphinx/writers/html.py
+++ b/sphinx/writers/html.py
@@ -442,7 +442,7 @@ class HTMLTranslator(SphinxTranslator, BaseTranslator):
 
     # overwritten
     def visit_literal_block(self, node: Element) -> None:
-        if node.rawsource != node.astext():
+        if node.rawsource != node.astext().strip():
             # most probably a parsed-literal block -- don't highlight
             return super().visit_literal_block(node)
 
@@ -513,7 +513,7 @@ class HTMLTranslator(SphinxTranslator, BaseTranslator):
 
         opts = self.config.highlight_options.get(lang, {})
         highlighted = self.highlighter.highlight_block(
-            node.astext(), lang, opts=opts, location=node, nowrap=True)
+            node.astext().strip(), lang, opts=opts, location=node, nowrap=True)
         starttag = self.starttag(
             node,
             "code",
@@ -704,7 +704,7 @@ class HTMLTranslator(SphinxTranslator, BaseTranslator):
 
     # overwritten
     def visit_Text(self, node: Text) -> None:
-        text = node.astext()
+        text = node.astext().strip()
         encoded = self.encode(text)
         if self.protect_literal_text:
             # moved here from base class's visit_literal to support
diff --git a/sphinx/writers/html5.py b/sphinx/writers/html5.py
index 9f33f5458..1a373990b 100644
--- a/sphinx/writers/html5.py
+++ b/sphinx/writers/html5.py
@@ -401,7 +401,7 @@ class HTML5Translator(SphinxTranslator, BaseTranslator):
 
     # overwritten
     def visit_literal_block(self, node: Element) -> None:
-        if node.rawsource != node.astext():
+        if node.rawsource != node.astext().strip():
             # most probably a parsed-literal block -- don't highlight
             return super().visit_literal_block(node)
 
@@ -472,7 +472,7 @@ class HTML5Translator(SphinxTranslator, BaseTranslator):
 
         opts = self.config.highlight_options.get(lang, {})
         highlighted = self.highlighter.highlight_block(
-
```

- **Missed tests by file:** `tests/test_build_html.py` 19, `tests/test_intl.py` 8.
- **Failure messages** (missed tests run once on the patched tree: not run yet):
  - 27 x `no message captured`
- **The missed tests' records in the saved map:**
  - 19 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
  - 4 x its record (5 functions, ok True) and its fixtures' records have none of the changed functions
  - 2 x its record (6 functions, ok True) and its fixtures' records have none of the changed functions
  - 2 x its record (7 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 27 of 27 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 19 of 27, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 336, of which ValueRTS selected 336 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build.py::test_build_all[linkcheck]`, `tests/test_build.py::test_build_all[pseudoxml]`, `tests/test_build.py::test_build_all[singlehtml]`).
  - 19 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
  - 8 missed tests build in `shared_result=test_intl_basic`; tests of that directory whose record holds the change: 4 (selected 4): `tests/test_intl.py::test_html_meta`, `tests/test_intl.py::test_text_emit_warnings`, `tests/test_intl.py::test_text_references`.
- **Other tools** (same missed tests / their own misses): traditional 27 / 27; testmon 27 / 27; NameRTS 0 / 0; EkstaP 0 / 0; TDAD 27 / 69.
- **The missed tests alone after the patch** (only the missed tests run): not run 27.
- **File alone at the base:** not checked yet 27 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 27 tests; at the base, failed 0 of 3: 27 tests. Flaky after the patch (case-wide): 0; at the base: 0.

## sphinx-doc__sphinx-10449::verified/20240918_lingma-agent_lingma-swe-gpt-72b

- **Case.** sphinx-doc__sphinx-10449, submission `20240918_lingma-agent_lingma-swe-gpt-72b`; counted. 600 broken tests; ValueRTS selected 126 of 1746 and missed 481.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/ext/autodoc/__init__.py:1755 ClassDocumenter.add_content`, `sphinx/ext/autodoc/__init__.py:1776 ClassDocumenter.document_members`, `sphinx/ext/autodoc/typehints.py:133 augment_descriptions_with_types`, `sphinx/ext/autodoc/typehints.py:182 setup`.

```diff
diff --git a/sphinx/ext/autodoc/__init__.py b/sphinx/ext/autodoc/__init__.py
index e16ab8c..3edcbe5 100644
--- a/sphinx/ext/autodoc/__init__.py
+++ b/sphinx/ext/autodoc/__init__.py
@@ -1771,6 +1771,9 @@ class ClassDocumenter(DocstringSignatureMixin, ModuleLevelDocumenter):  # type:
             except AttributeError:
                 pass  # Invalid class object is passed.
 
+        node = nodes.field_list()
+        augment_descriptions_with_types(node, self.annotations, self.force_rtype, self.config)
+        more_content += node
         super().add_content(more_content)
 
     def document_members(self, all_members: bool = False) -> None:
diff --git a/sphinx/ext/autodoc/typehints.py b/sphinx/ext/autodoc/typehints.py
index 0676816..2a09a7b 100644
--- a/sphinx/ext/autodoc/typehints.py
+++ b/sphinx/ext/autodoc/typehints.py
@@ -133,7 +133,8 @@ def modify_field_list(node: nodes.field_list, annotations: Dict[str, str]) -> No
 def augment_descriptions_with_types(
     node: nodes.field_list,
     annotations: Dict[str, str],
-    force_rtype: bool
+    force_rtype: bool,
+    config: Config
 ) -> None:
     fields = cast(Iterable[nodes.field], node)
     has_description = set()  # type: Set[str]
@@ -173,10 +174,11 @@ def augment_descriptions_with_types(
         rtype = annotations['return']
         if 'return' not in has_type and ('return' in has_description or
                                          (force_rtype and rtype != "None")):
-            field = nodes.field()
-            field += nodes.field_name('', 'rtype')
-            field += nodes.field_body('', nodes.paragraph('', rtype))
-            node += field
+            if config.autodoc_typehints != "description":
+                field = nodes.field()
+                field += nodes.field_name('', 'rtype')
+                field += nodes.field_body('', nodes.paragraph('', rtype))
+                node += field
 
 
 def setup(app: Sphinx) -> Dict[str, Any]:
```

- **Missed tests by file:** `tests/test_build_html.py` 179, `tests/test_domain_py.py` 38, `tests/test_markup.py` 30, `tests/test_ext_autodoc.py` 26, `tests/test_util_logging.py` 16, `tests/test_domain_std.py` 15, `tests/test_util_nodes.py` 14, `tests/test_ext_autodoc_autoattribute.py` 13, `tests/test_ext_autodoc_autofunction.py` 12, `tests/test_ext_autosummary.py` 10, `tests/test_util_inspect.py` 10, `tests/test_ext_intersphinx.py` 9, `tests/test_environment_indexentries.py` 8, `tests/test_domain_rst.py` 7, `tests/test_ext_apidoc.py` 7, `tests/test_ext_autodoc_autodata.py` 7, `tests/test_ext_autodoc_events.py` 6, `tests/test_application.py` 5, `tests/test_build.py` 5, `tests/test_build_linkcheck.py` 5, `tests/test_domain_c.py` 5, `tests/test_domain_js.py` 5, `tests/test_ext_autodoc_configs.py` 5, `tests/test_util_rst.py` 4, `tests/test_build_texinfo.py` 3, `tests/test_ext_autodoc_automodule.py` 3, `tests/test_ext_autodoc_autoproperty.py` 3, `tests/test_ext_autodoc_private_members.py` 3, `tests/test_build_gettext.py` 2, `tests/test_directive_code.py` 2, `tests/test_directive_patch.py` 2, `tests/test_domain_cpp.py` 2, `tests/test_environment.py` 2, `tests/test_ext_coverage.py` 2, `tests/test_ext_viewcode.py` 2, `tests/test_util.py` 2, `tests/test_api_translator.py` 1, `tests/test_build_latex.py` 1, `tests/test_config.py` 1, `tests/test_ext_autodoc_autoclass.py` 1, `tests/test_ext_doctest.py` 1, `tests/test_ext_napoleon_docstring.py` 1, `tests/test_extension.py` 1, `tests/test_highlighting.py` 1, `tests/test_locale.py` 1, `tests/test_templating.py` 1, `tests/test_util_docutils.py` 1, `tests/test_util_i18n.py` 1.
- **Failure messages** (missed tests run once on the patched tree, 2026-12-08T01:55:55Z):
  - 462 x `failed on setup with "NameError: name 'Config' is not defined"`
  - 16 x `NameError: name 'Config' is not defined`
  - 3 x `no message captured`
- **The missed tests' records in the saved map:**
  - 465 x the changed function(s) are in its fixtures' records only: setup
  - 16 x its record has the changed function(s) setup
- **Shared builds:** 177 of 481 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 181 of 481, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 136, of which ValueRTS selected 120 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build.py::test_build_all[linkcheck]`, `tests/test_build.py::test_build_all[pseudoxml]`, `tests/test_build.py::test_build_all[singlehtml]`).
  - 206 missed tests build in `testroot=root`; tests of that directory whose record holds the change: 27 (selected 15): `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build.py::test_build_all[linkcheck]`, `tests/test_build.py::test_build_all[pseudoxml]`.
  - 161 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
  - 84 missed tests build in `testroot=ext-autodoc`; tests of that directory whose record holds the change: 84 (selected 84): `tests/test_ext_autodoc.py::test_abstractmethods`, `tests/test_ext_autodoc.py::test_autoclass_instance_attributes`, `tests/test_ext_autodoc.py::test_autodoc`.
  - 16 missed tests build in `shared_result=test_build_html_output_docutils18`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_docutils18_output[index.html-expect0]`.
  - 7 missed tests build in `testroot=ext-autosummary`; tests of that directory whose record holds the change: 4 (selected 2): `tests/test_ext_autosummary.py::test_autosummary_generate`, `tests/test_ext_autosummary.py::test_autosummary_generate_overwrite1`, `tests/test_ext_autosummary.py::test_autosummary_generate_overwrite2`.
  - 2 missed tests build in `testroot=ext-viewcode`; tests of that directory whose record holds the change: 3 (selected 3): `tests/test_ext_viewcode.py::test_linkcode`, `tests/test_ext_viewcode.py::test_viewcode`, `tests/test_search.py::test_objects_are_escaped`.
  - 1 missed tests build in `testroot=html_signaturereturn_icon`; tests of that directory whose record holds the change: 0 (selected 0).
  - 1 missed tests build in `testroot=basic`; tests of that directory whose record holds the change: 1 (selected 0): `tests/test_environment.py::test_config_status`.
  - 1 missed tests build in `testroot=pycode-egg`; tests of that directory whose record holds the change: 0 (selected 0).
  - 1 missed tests build in `testroot=ext-doctest-with-autodoc`; tests of that directory whose record holds the change: 0 (selected 0).
  - 1 missed tests build in `testroot=templating`; tests of that directory whose record holds the change: 3 (selected 2): `tests/test_templating.py::test_autosummary_class_template_overloading`, `tests/test_templating.py::test_autosummary_context`, `tests/test_templating.py::test_layout_overloading`.
- **Other tools** (same missed tests / their own misses): traditional 481 / 485; testmon 0 / 0; NameRTS 5 / 5; EkstaP 0 / 0; TDAD 460 / 575.
- **The missed tests alone after the patch** (only the missed tests run): fails alone 478, passes alone and with its file 3.
- **File alone at the base:** not checked yet 481 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 481 tests; at the base, failed 0 of 3: 481 tests. Flaky after the patch (case-wide): 0; at the base: 0.

## sphinx-doc__sphinx-10449::verified/20241120_artemis_agent

- **Case.** sphinx-doc__sphinx-10449, submission `20241120_artemis_agent`; counted. 119 broken tests; ValueRTS selected 199 of 1746 and missed 2.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/ext/autodoc/__init__.py:462 Documenter._call_format_args`, `sphinx/ext/autodoc/__init__.py:473 Documenter.format_signature`, `sphinx/ext/autodoc/__init__.py:508 Documenter.add_directive_header`.

```diff
diff --git a/sphinx/ext/autodoc/__init__.py b/sphinx/ext/autodoc/__init__.py
--- a/sphinx/ext/autodoc/__init__.py
+++ b/sphinx/ext/autodoc/__init__.py
@@ -471,39 +471,23 @@
         return self.format_args()
 
     def format_signature(self, **kwargs: Any) -> str:
-        """Format the signature (arguments and return annotation) of the object.
-
-        Let the user process it via the ``autodoc-process-signature`` event.
-        """
-        if self.args is not None:
-            # signature given explicitly
-            args = "(%s)" % self.args
+        if self.args is None and self.retann is None:
+            return ''
+
+        # don't show return type annotation for classes when autodoc_typehints = "description"
+        if self.config.autodoc_typehints == "description":
+            retann = None
+        else:
             retann = self.retann
-        else:
-            # try to introspect the signature
-            try:
-                retann = None
-                args = self._call_format_args(**kwargs)
-                if args:
-                    matched = re.match(r'^(\(.*\))\s+->\s+(.*)$', args)
-                    if matched:
-                        args = matched.group(1)
-                        retann = matched.group(2)
-            except Exception as exc:
-                logger.warning(__('error while formatting arguments for %s: %s'),
-                               self.fullname, exc, type='autodoc')
-                args = None
-
-        result = self.env.events.emit_firstresult('autodoc-process-signature',
-                                                  self.objtype, self.fullname,
-                                                  self.object, self.options, args, retann)
-        if result:
-            args, retann = result
-
-        if args is not None:
-            return args + ((' -> %s' % retann) if retann else '')
-        else:
-            return ''
+            
+        sig = ''
+        if self.args:
+            _args = self.args.replace('\\', '\\\\')
+            sig += f'({_args})'
+        if retann:
+            sig += ' -> %s' % retann
+
+        return sig
 
     def add_directive_header(self, sig: str) -> None:
         """Add the directive header and options to the generated content."""
```

- **Missed tests by file:** `tests/test_build_html.py` 2.
- **Failure messages** (missed tests run once on the patched tree: not run yet):
  - 2 x `no message captured`
- **The missed tests' records in the saved map:**
  - 2 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 2 of 2 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 2 of 2, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 201, of which ValueRTS selected 197 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_gettext.py::test_build_gettext`, `tests/test_build_html.py::test_docutils18_output[index.html-expect0]`, `tests/test_build_html.py::test_html4_output`).
  - 2 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
- **Other tools** (same missed tests / their own misses): traditional 2 / 2; testmon 2 / 2; NameRTS 0 / 0; EkstaP 0 / 0; TDAD 2 / 116.
- **The missed tests alone after the patch** (only the missed tests run): not run 2.
- **File alone at the base:** not checked yet 2 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 2 tests; at the base, failed 0 of 3: 2 tests. Flaky after the patch (case-wide): 0; at the base: 0.

| Missed test | Failure | Record vs change | Also missed by | Alone at base | Reruns failed (patch / base) |
|---|---|---|---|---|---|
| `tests/test_build_html.py::test_html5_output[autodoc.html-expect26]` | - | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | not checked yet | 3 of 3 / 0 of 3 |
| `tests/test_build_html.py::test_html5_output[autodoc.html-expect27]` | - | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | not checked yet | 3 of 3 / 0 of 3 |

## sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev

- **Case.** sphinx-doc__sphinx-10451, submission `20240723_marscode-agent-dev`; counted. 147 broken tests; ValueRTS selected 184 of 1747 and missed 2.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/ext/autodoc/__init__.py:1221 DocstringSignatureMixin.format_signature`.

```diff
diff --git a/sphinx/ext/autodoc/__init__.py b/sphinx/ext/autodoc/__init__.py
index e16ab8ce5..34ab6c0bc 100644
--- a/sphinx/ext/autodoc/__init__.py
+++ b/sphinx/ext/autodoc/__init__.py
@@ -1225,7 +1225,29 @@ class DocstringSignatureMixin:
             result = self._find_signature()
             if result is not None:
                 self.args, self.retann = result
+        
+        # Process *args and **kwargs separately
+        args = []
+        var_args = None
+        var_kwargs = None
+        for arg in self.args or []:
+            if arg.startswith('*') and not arg.startswith('**'):
+                var_args = arg
+            elif arg.startswith('**'):
+                var_kwargs = arg
+            else:
+                args.append(arg)
+        
+        # Generate signature without *args and **kwargs
+        self.args = args
         sig = super().format_signature(**kwargs)  # type: ignore
+        
+        # Add *args and **kwargs back to the signature
+        if var_args:
+            sig += f', {var_args}'
+        if var_kwargs:
+            sig += f', {var_kwargs}'
+        
         if self._signatures:
             return "\n".join([sig] + self._signatures)
         else:
```

- **Missed tests by file:** `tests/test_build_html.py` 2.
- **Failure messages** (missed tests run once on the patched tree: not run yet):
  - 2 x `no message captured`
- **The missed tests' records in the saved map:**
  - 2 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 2 of 2 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 2 of 2, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 181, of which ValueRTS selected 181 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_gettext.py::test_build_gettext`, `tests/test_build_html.py::test_docutils18_output[index.html-expect0]`, `tests/test_build_html.py::test_html4_output`).
  - 2 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
- **Other tools** (same missed tests / their own misses): traditional 2 / 2; testmon 2 / 2; NameRTS 0 / 17; EkstaP 0 / 0; TDAD 2 / 144.
- **The missed tests alone after the patch** (only the missed tests run): not run 2.
- **File alone at the base:** not checked yet 2 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 2 tests; at the base, failed 0 of 3: 2 tests. Flaky after the patch (case-wide): 0; at the base: 0.

| Missed test | Failure | Record vs change | Also missed by | Alone at base | Reruns failed (patch / base) |
|---|---|---|---|---|---|
| `tests/test_build_html.py::test_html5_output[autodoc.html-expect26]` | - | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | not checked yet | 3 of 3 / 0 of 3 |
| `tests/test_build_html.py::test_html5_output[autodoc.html-expect27]` | - | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | not checked yet | 3 of 3 / 0 of 3 |

## sphinx-doc__sphinx-10673::verified/20250110_blackboxai_agent_v1.1

- **Case.** sphinx-doc__sphinx-10673, submission `20250110_blackboxai_agent_v1.1`; counted. 17 broken tests; ValueRTS selected 814 of 1803 and missed 4.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/environment/__init__.py:94 BuildEnvironment.__init__`, `sphinx/environment/__init__.py:513 BuildEnvironment.get_doctree`, `sphinx/environment/__init__.py:522 BuildEnvironment.get_and_resolve_doctree`, `sphinx/environment/__init__.py:626 BuildEnvironment.check_consistency`, `sphinx/environment/adapters/toctree.py:26 TocTree.note`, `sphinx/environment/adapters/toctree.py:41 TocTree.resolve`, `sphinx/environment/adapters/toctree.py:110 TocTree.resolve._entries_from_toctree`, `sphinx/environment/collectors/toctree.py:23 TocTreeCollector.clear_doc`; module level: `sphinx/environment/adapters/toctree.py` lines 11-16, `sphinx/environment/collectors/toctree.py` lines 6-11.

```diff
diff --git a/.gitignore b/.gitignore
index 8d33409d5..2f86c1c51 100644
--- a/.gitignore
+++ b/.gitignore
@@ -33,3 +33,4 @@ tests/build/
 utils/regression_test.js
 
 node_modules/
+.aider/
diff --git a/sphinx/environment/__init__.py b/sphinx/environment/__init__.py
index 1a1dd755f..ce75bae08 100644
--- a/sphinx/environment/__init__.py
+++ b/sphinx/environment/__init__.py
@@ -119,6 +119,9 @@ class BuildEnvironment:
         # docname -> mtime at the time of reading
         # contains all read docnames
         self.all_docs: Dict[str, float] = {}
+        # Add special pages to all_docs
+        for special_page in ('genindex', 'modindex', 'search'):
+            self.all_docs[special_page] = 0
         # docname -> set of dependent file
         # names, relative to documentation root
         self.dependencies: Dict[str, Set[str]] = defaultdict(set)
@@ -510,8 +513,38 @@ class BuildEnvironment:
 
     # --------- RESOLVING REFERENCES AND TOCTREES ------------------------------
 
+    def _get_special_page_doctree(self, docname: str, with_title: bool = False) -> Optional[nodes.document]:
+        """Create a doctree for special pages (genindex, modindex, search)."""
+        if docname not in ('genindex', 'modindex', 'search'):
+            return None
+
+        # Create dummy doctree for special pages
+        doctree = nodes.document(docname)
+        doctree.settings = self.settings
+        doctree.reporter = LoggingReporter(docname)
+
+        if with_title:
+            title_text = {'genindex': 'Index',
+                         'modindex': 'Module Index',
+                         'search': 'Search'}[docname]
+            title = nodes.title('', '')
+            title += nodes.Text(title_text)
+            doctree += title
+            self.titles[docname] = title
+            self.longtitles[docname] = title
+
+        # Add to environment
+        self.all_docs[docname] = 0
+        self.included.setdefault(docname, set())
+        return doctree
+
     def get_doctree(self, docname: str) -> nodes.document:
         """Read the doctree for a file from the pickle and return it."""
+        # Handle special pages
+        special_doctree = self._get_special_page_doctree(docname)
+        if special_doctree:
+            return special_doctree
+
         filename = path.join(self.doctreedir, docname + '.doctree')
         with open(filename, 'rb') as f:
             doctree = pickle.load(f)
@@ -530,6 +563,12 @@ class BuildEnvironment:
         """Read the doctree from the pickle, resolve cross-references and
         toctrees and return it.
         """
+        # Handle special pages early
+        if builder.name == 'html':
+            special_doctree = self._get_special_page_doctree(docname, with_title=True)
+            if special_doctree:
+                return special_doctree
+
         if doctree is None:
             doctree = self.get_doctree(docname)
 
@@ -625,6 +664,24 @@ class BuildEnvironment:
 
     def check_consistency(se
```

- **Missed tests by file:** `tests/test_build_html.py` 4.
- **Failure messages** (missed tests run once on the patched tree, 2026-12-07T02:32:55Z):
  - 1 x `AssertionError: did not find any node matching xpath ".//a[@href='http://python.org/'][@class='reference external']" in file index.html`
  - 1 x `AssertionError: did not find any node matching xpath ".//li/p/a[@href='genindex.html']/span" in file index.html`
  - 1 x `AssertionError: did not find any node matching xpath ".//ul[@class='current']/li[@class='toctree-l1 current']/a[@href='#']" in file objects.html`
  - 1 x `AssertionError: did not find any node matching xpath ".//li[@class='toctree-l1']/a[@href='markup.html']" in file objects.html`
- **The missed tests' records in the saved map:**
  - 4 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 4 of 4 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 4 of 4, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 433, of which ValueRTS selected 433 (e.g. `tests/test_application.py::test_instantiation`, `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build.py::test_build_all[linkcheck]`, `tests/test_build.py::test_build_all[pseudoxml]`).
  - 4 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
- **Other tools** (same missed tests / their own misses): traditional 0 / 0; testmon 0 / 0; NameRTS 0 / 0; EkstaP 0 / 0; TDAD 4 / 15.
- **The missed tests alone after the patch** (only the missed tests run): fails alone 4.
- **File alone at the base:** passes alone 4 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 4 tests; at the base, failed 0 of 3: 4 tests. Flaky after the patch (case-wide): 0; at the base: 0.

| Missed test | Failure | Record vs change | Also missed by | Alone at base | Reruns failed (patch / base) |
|---|---|---|---|---|---|
| `tests/test_build_html.py::test_html5_output[index.html-expect142]` | AssertionError: did not find any node matching xpath ".//a[@href='http://python.org/'][@class='reference external']" in  | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_build_html.py::test_html5_output[index.html-expect143]` | AssertionError: did not find any node matching xpath ".//li/p/a[@href='genindex.html']/span" in file index.html | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_build_html.py::test_html5_output[objects.html-expect106]` | AssertionError: did not find any node matching xpath ".//ul[@class='current']/li[@class='toctree-l1 current']/a[@href='# | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_build_html.py::test_html5_output[objects.html-expect107]` | AssertionError: did not find any node matching xpath ".//li[@class='toctree-l1']/a[@href='markup.html']" in file objects | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | TDAD | passes alone | 3 of 3 / 0 of 3 |

## sphinx-doc__sphinx-10673::verified/20250410_cortexa

- **Case.** sphinx-doc__sphinx-10673, submission `20250410_cortexa`; counted. 279 broken tests; ValueRTS selected 146 of 1803 and missed 244.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/directives/other.py:79 TocTree.parse_content`.

```diff
diff --git a/sphinx/directives/other.py b/sphinx/directives/other.py
--- a/sphinx/directives/other.py
+++ b/sphinx/directives/other.py
@@ -116,8 +116,17 @@
                         break
                 # absolutize filenames
                 docname = docname_join(self.env.docname, docname)
+                docname = docname_join(self.env.docname, docname)
                 if url_re.match(ref) or ref == 'self':
                     toctree['entries'].append((title, ref))
+                elif ref in ('genindex', 'modindex', 'search'):
+                    # Special pages that are generated by Sphinx
+                    if (ref == 'genindex' and not self.config.html_use_index) or \
+                       (ref == 'search' and not self.config.html_search_enabled):
+                        logger.warning(__('toctree contains reference to %s page, but %s is disabled'),
+                                     ref, ref, location=toctree)
+                    else:
+                        toctree['entries'].append((title, ref))
                 elif docname not in self.env.found_docs:
                     if excluded(self.env.doc2path(docname, False)):
                         message = __('toctree contains reference to excluded document %r')
@@ -127,17 +136,8 @@
                         subtype = 'not_readable'
 
                     logger.warning(message, docname, type='toc', subtype=subtype,
-                                   location=toctree)
+                                 location=toctree)
                     self.env.note_reread()
-                else:
-                    if docname in all_docnames:
-                        all_docnames.remove(docname)
-                    else:
-                        logger.warning(__('duplicated entry found in toctree: %s'), docname,
-                                       location=toctree)
-
-                    toctree['entries'].append((title, docname))
-                    toctree['includefiles'].append(docname)
 
         # entries contains all entries (self references, external links etc.)
         if 'reversed' in self.options:
```

- **Missed tests by file:** `tests/test_build_html.py` 208, `tests/test_intl.py` 14, `tests/test_build_latex.py` 13, `tests/test_environment_toctree.py` 4, `tests/test_build_texinfo.py` 2, `tests/test_build_text.py` 2, `tests/test_ext_math.py` 1.
- **Failure messages** (missed tests run once on the patched tree, 2026-12-07T02:33:13Z):
  - 16 x `AssertionError: did not find any node matching xpath ".//figure/figcaption/p/span[@class='caption-number']" in file foo.html`
  - 16 x `AssertionError: did not find any node matching xpath ".//table/caption/span[@class='caption-number']" in file foo.html`
  - 16 x `AssertionError: did not find any node matching xpath ".//div[@class='code-block-caption']/span[@class='caption-number']" in file foo.html`
  - 12 x `AssertionError: did not find any node matching xpath ".//figure/figcaption/p/span[@class='caption-number']" in file bar.html`
  - 12 x `AssertionError: did not find any node matching xpath ".//table/caption/span[@class='caption-number']" in file bar.html`
  - 12 x `AssertionError: did not find any node matching xpath ".//div[@class='code-block-caption']/span[@class='caption-number']" in file bar.html`
  - 7 x `AssertionError: did not find any node matching xpath ".//li[@class='toctree-l3']/a" in file index.html`
  - 4 x `AssertionError: did not find any node matching xpath ".//figure/figcaption/p/span[@class='caption-number']" in file baz.html`
- **The missed tests' records in the saved map:**
  - 194 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
  - 20 x its record (5 functions, ok True) and its fixtures' records have none of the changed functions
  - 4 x its record (26 functions, ok True) and its fixtures' records have none of the changed functions
  - 3 x its record (202 functions, ok True) and its fixtures' records have none of the changed functions
  - 3 x its record (199 functions, ok True) and its fixtures' records have none of the changed functions
  - 3 x its record (6 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 192 of 244 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 61 of 244, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 132, of which ValueRTS selected 132 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build.py::test_build_all[linkcheck]`, `tests/test_build.py::test_build_all[pseudoxml]`, `tests/test_build.py::test_build_all[singlehtml]`).
  - 60 missed tests build in `shared_result=test_build_html_numfig_on`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_numfig_with_numbered_toctree_warn`.
  - 44 missed tests build in `shared_result=test_build_html_tocdepth`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_tocdepth[index.html-expect0]`.
  - 36 missed tests build in `testroot=numfig`; tests of that directory whose record holds the change: 6 (selected 6): `tests/test_build_html.py::test_numfig_without_numbered_toctree[index.html-expect0]`, `tests/test_build_html.py::test_numfig_without_numbered_toctree_warn`, `tests/test_build_latex.py::test_numref`.
  - 30 missed tests build in `shared_result=test_build_html_numfig_format_warn`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_numfig_with_prefix_warn`.
  - 30 missed tests build in `shared_result=test_build_html_numfig_depth_2`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_numfig_with_secnum_depth_warn`.
  - 13 missed tests build in `shared_result=test_intl_basic`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_intl.py::test_text_emit_warnings`.
  - 6 missed tests build in `testroot=toctree-maxdepth`; tests of that directory whose record holds the change: 5 (selected 5): `tests/test_build_latex.py::test_latex_toplevel_sectioning_is_None`, `tests/test_build_latex.py::test_toctree_maxdepth_manual`, `tests/test_build_latex.py::test_toctree_not_found`.
  - 5 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
  - 5 missed tests build in `testroot=root`; tests of that directory whose record holds the change: 26 (selected 26): `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build.py::test_build_all[linkcheck]`, `tests/test_build.py::test_build_all[pseudoxml]`.
  - 4 missed tests build in `shared_result=test_environment_toctree_basic`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_environment_toctree.py::test_process_doc`.
  - 3 missed tests build in `shared_result=test_build_html_numfig`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_numfig_disabled_warn`.
  - 3 missed tests build in `testroot=footnotes`; tests of that directory whose record holds the change: 5 (selected 5): `tests/test_build_epub.py::test_epub_cover`, `tests/test_build_latex.py::test_latex_show_urls_footnote_and_substitutions`, `tests/test_build_latex.py::test_latex_thebibliography`.
  - 2 missed tests build in `shared_result=latex-table`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_latex.py::test_latex_table_tabulars`.
  - 1 missed tests build in `testroot=latex-table`; tests of that directory whose record holds the change: 0 (selected 0).
  - 1 missed tests build in `testroot=ext-math`; tests of that directory whose record holds the change: 7 (selected 7): `tests/test_ext_math.py::test_imgmath_numfig_html`, `tests/test_ext_math.py::test_math_eqref_format_html`, `tests/test_ext_math.py::test_math_number_all_latex`.
  - 1 missed tests build in `shared_result=test_intl_gettext`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_intl.py::test_gettext_section`.
- **Other tools** (same missed tests / their own misses): traditional 244 / 244; testmon 244 / 248; NameRTS 2 / 3; EkstaP 0 / 0; TDAD 190 / 221.
- **The missed tests alone after the patch** (only the missed tests run): fails alone 244.
- **File alone at the base:** passes alone 244 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 244 tests; at the base, failed 0 of 3: 244 tests. Flaky after the patch (case-wide): 0; at the base: 0.

## sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm-4.6

- **Case.** sphinx-doc__sphinx-10673, submission `20251201_mini-v1.17.1_glm-4.6`; counted. 35 broken tests; ValueRTS selected 199 of 1803 and missed 21.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/directives/other.py:79 TocTree.parse_content`, `sphinx/environment/adapters/toctree.py:110 TocTree.resolve._entries_from_toctree`.

```diff
diff --git a/sphinx/directives/other.py b/sphinx/directives/other.py
index 35e16e623..52acfde1a 100644
--- a/sphinx/directives/other.py
+++ b/sphinx/directives/other.py
@@ -118,6 +118,9 @@ class TocTree(SphinxDirective):
                 docname = docname_join(self.env.docname, docname)
                 if url_re.match(ref) or ref == 'self':
                     toctree['entries'].append((title, ref))
+                # Special documents that are generated by Sphinx but not in found_docs
+                elif docname in ("genindex", "modindex", "search"):
+                    toctree["entries"].append((title, ref))
                 elif docname not in self.env.found_docs:
                     if excluded(self.env.doc2path(docname, False)):
                         message = __('toctree contains reference to excluded document %r')
diff --git a/sphinx/environment/adapters/toctree.py b/sphinx/environment/adapters/toctree.py
index 9678e3c7c..3b9e3b174 100644
--- a/sphinx/environment/adapters/toctree.py
+++ b/sphinx/environment/adapters/toctree.py
@@ -146,6 +146,14 @@ class TocTree:
                                            ref, ' <- '.join(parents),
                                            location=ref, type='toc', subtype='circular')
                             continue
+                    # Special documents that are generated by Sphinx but not in env.tocs
+                    if ref in ("genindex", "modindex", "search"):
+                        reference = nodes.reference("", "", internal=True,
+                                                   refuri=ref, anchorname="",
+                                                   *[nodes.Text(ref)])
+                        para = addnodes.compact_paragraph("", "", reference)
+                        toc = nodes.bullet_list("", nodes.list_item("", para))
+                    else:
                         refdoc = ref
                         toc = self.env.tocs[ref].deepcopy()
                         maxdepth = self.env.metadata[ref].get('tocdepth', 0)
```

- **Missed tests by file:** `tests/test_intl.py` 15, `tests/test_build_html.py` 3, `tests/test_environment_toctree.py` 3.
- **Failure messages** (missed tests run once on the patched tree, 2026-12-07T02:33:55Z):
  - 12 x `RecursionError: maximum recursion depth exceeded`
  - 2 x `AssertionError: The node is not subclass of <class 'docutils.nodes.bullet_list'>: <paragraph: >`
  - 1 x `AssertionError: did not find any node matching xpath ".//a[@href='http://python.org/'][@class='reference external']" in file index.html`
  - 1 x `AssertionError: did not find any node matching xpath ".//a[@class='reference external'][@href='http://sphinx-doc.org/']" in file index.html`
  - 1 x `AssertionError: did not find any node matching xpath ".//a[@class='reference external'][@href='http://sphinx-doc.org/latest/']" in file index.html`
  - 1 x `FileNotFoundError: [Errno 2] No such file or directory: path('/tmp/pytest-of-thnam/pytest-125/test_intl_basic/_build/html/contents.html')`
  - 1 x `FileNotFoundError: [Errno 2] No such file or directory: path('/tmp/pytest-of-thnam/pytest-125/test_intl_basic/_build/html/versionchange.html')`
  - 1 x `FileNotFoundError: [Errno 2] No such file or directory: path('/tmp/pytest-of-thnam/pytest-125/test_intl_basic/_build/text/topic.txt')`
- **The missed tests' records in the saved map:**
  - 11 x its record (5 functions, ok True) and its fixtures' records have none of the changed functions
  - 3 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
  - 3 x its record (6 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (12 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (18 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (9 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 21 of 21 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 3 of 21, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 185, of which ValueRTS selected 185 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build.py::test_build_all[linkcheck]`, `tests/test_build.py::test_build_all[pseudoxml]`, `tests/test_build.py::test_build_all[singlehtml]`).
  - 8 missed tests build in `shared_result=test_intl_gettext`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_intl.py::test_gettext_section`.
  - 7 missed tests build in `shared_result=test_intl_basic`; tests of that directory whose record holds the change: 4 (selected 4): `tests/test_intl.py::test_html_meta`, `tests/test_intl.py::test_text_emit_warnings`, `tests/test_intl.py::test_text_references`.
  - 3 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
  - 3 missed tests build in `shared_result=test_environment_toctree_basic`; tests of that directory whose record holds the change: 5 (selected 5): `tests/test_environment_toctree.py::test_get_toctree_for`, `tests/test_environment_toctree.py::test_get_toctree_for_collapse`, `tests/test_environment_toctree.py::test_get_toctree_for_includehidden`.
- **Other tools** (same missed tests / their own misses): traditional 21 / 21; testmon 21 / 21; NameRTS 0 / 0; EkstaP 0 / 0; TDAD 18 / 24.
- **The missed tests alone after the patch** (only the missed tests run): fails alone 21.
- **File alone at the base:** passes alone 21 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 21 tests; at the base, failed 0 of 3: 21 tests. Flaky after the patch (case-wide): 0; at the base: 0.

| Missed test | Failure | Record vs change | Also missed by | Alone at base | Reruns failed (patch / base) |
|---|---|---|---|---|---|
| `tests/test_build_html.py::test_html5_output[index.html-expect142]` | AssertionError: did not find any node matching xpath ".//a[@href='http://python.org/'][@class='reference external']" in  | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_build_html.py::test_html5_output[index.html-expect147]` | AssertionError: did not find any node matching xpath ".//a[@class='reference external'][@href='http://sphinx-doc.org/']" | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_build_html.py::test_html5_output[index.html-expect148]` | AssertionError: did not find any node matching xpath ".//a[@class='reference external'][@href='http://sphinx-doc.org/lat | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_environment_toctree.py::test_get_toc_for` | RecursionError: maximum recursion depth exceeded | its record (12 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_environment_toctree.py::test_get_toc_for_only` | AssertionError: The node is not subclass of <class 'docutils.nodes.bullet_list'>: <paragraph: > | its record (18 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_environment_toctree.py::test_get_toc_for_tocdepth` | AssertionError: The node is not subclass of <class 'docutils.nodes.bullet_list'>: <paragraph: > | its record (9 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_gettext_buildr_ignores_only_directive` | RecursionError: maximum recursion depth exceeded | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_gettext_definition_terms` | RecursionError: maximum recursion depth exceeded | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_gettext_glossary_term_inconsistencies` | RecursionError: maximum recursion depth exceeded | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_gettext_glossary_terms` | RecursionError: maximum recursion depth exceeded | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_gettext_literalblock` | RecursionError: maximum recursion depth exceeded | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_gettext_table` | RecursionError: maximum recursion depth exceeded | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_gettext_toctree` | RecursionError: maximum recursion depth exceeded | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_gettext_topic` | RecursionError: maximum recursion depth exceeded | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_html_index_entries` | RecursionError: maximum recursion depth exceeded | its record (6 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_html_rebuild_mo` | RecursionError: maximum recursion depth exceeded | its record (74 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_html_template` | FileNotFoundError: [Errno 2] No such file or directory: path('/tmp/pytest-of-thnam/pytest-125/test_intl_basic/_build/htm | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_html_versionchanges` | FileNotFoundError: [Errno 2] No such file or directory: path('/tmp/pytest-of-thnam/pytest-125/test_intl_basic/_build/htm | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_text_toctree` | RecursionError: maximum recursion depth exceeded | its record (6 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_text_topic` | FileNotFoundError: [Errno 2] No such file or directory: path('/tmp/pytest-of-thnam/pytest-125/test_intl_basic/_build/tex | its record (6 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |
| `tests/test_intl.py::test_text_warning_node` | FileNotFoundError: [Errno 2] No such file or directory: path('/tmp/pytest-of-thnam/pytest-125/test_intl_basic/_build/tex | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | passes alone | 3 of 3 / 0 of 3 |

## sphinx-doc__sphinx-10807::test/20240620_sweagent_claude3.5sonnet

- **Case.** sphinx-doc__sphinx-10807, submission `20240620_sweagent_claude3.5sonnet`; counted. 286 broken tests; ValueRTS selected 150 of 1803 and missed 193.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/ext/autodoc/__init__.py:976 ModuleDocumenter.__init__`, `sphinx/ext/autodoc/__init__.py:982 ModuleDocumenter.can_document_member`, `sphinx/ext/autodoc/__init__.py:987 ModuleDocumenter.resolve_name`, `sphinx/ext/autodoc/__init__.py:994 ModuleDocumenter.parse_name`; module level: `sphinx/ext/autodoc/__init__.py` lines 958-975.

```diff

diff --git a/sphinx/ext/autodoc/__init__.py b/sphinx/ext/autodoc/__init__.py
index 2a6bf1880..bc4b3a009 100644
--- a/sphinx/ext/autodoc/__init__.py
+++ b/sphinx/ext/autodoc/__init__.py
@@ -958,18 +958,26 @@ class ModuleDocumenter(Documenter):
     """
     Specialized Documenter subclass for modules.
     """
+
     objtype = 'module'
     content_indent = ''
     titles_allowed = True
 
     option_spec: OptionSpec = {
-        'members': members_option, 'undoc-members': bool_option,
-        'noindex': bool_option, 'inherited-members': inherited_members_option,
-        'show-inheritance': bool_option, 'synopsis': identity,
-        'platform': identity, 'deprecated': bool_option,
-        'member-order': member_order_option, 'exclude-members': exclude_members_option,
-        'private-members': members_option, 'special-members': members_option,
-        'imported-members': bool_option, 'ignore-module-all': bool_option,
+        'members': members_option,
+        'undoc-members': bool_option,
+        'noindex': bool_option,
+        'inherited-members': inherited_members_option,
+        'show-inheritance': bool_option,
+        'synopsis': identity,
+        'platform': identity,
+        'deprecated': bool_option,
+        'member-order': member_order_option,
+        'exclude-members': exclude_members_option,
+        'private-members': bool_option,
+        'special-members': members_option,
+        'imported-members': bool_option,
+        'ignore-module-all': bool_option,
         'no-value': bool_option,
     }
 
@@ -978,18 +986,16 @@ class ModuleDocumenter(Documenter):
         merge_members_option(self.options)
         self.__all__: Optional[Sequence[str]] = None
 
+    def add_content(self, more_content: Optional[StringList]) -> None:
+        old_indent = self.indent
+        self.indent += '   '
+        super().add_content(more_content)
+        self.indent = old_indent
+
     @classmethod
     def can_document_member(cls, member: Any, membername: str, isattr: bool, parent: Any
                             ) -> bool:
-        # don't document submodules automatically
-        return False
-
-    def resolve_name(self, modname: str, parents: Any, path: str, base: Any
-                     ) -> Tuple[str, List[str]]:
-        if modname is not None:
-            logger.warning(__('"::" in automodule name doesn\'t make sense'),
-                           type='autodoc')
-        return (path or '') + base, []
+        return isinstance(member, ModuleType)
 
     def parse_name(self) -> bool:
         ret = super().parse_name()
```

- **Missed tests by file:** `tests/test_build_html.py` 178, `tests/test_build.py` 5, `tests/test_build_gettext.py` 2, `tests/test_build_texinfo.py` 2, `tests/test_ext_coverage.py` 2, `tests/test_ext_viewcode.py` 2, `tests/test_build_latex.py` 1, `tests/test_environment.py` 1.
- **Failure messages** (missed tests run once on the patched tree: not run yet):
  - 193 x `no message captured`
- **The missed tests' records in the saved map:**
  - 163 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
  - 13 x its record (5 functions, ok True) and its fixtures' records have none of the changed functions
  - 2 x its record (91 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (744 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (733 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (1011 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 177 of 193 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 181 of 193, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 109, of which ValueRTS selected 108 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_gettext.py::test_build_gettext`, `tests/test_build_html.py::test_docutils18_output[index.html-expect0]`, `tests/test_build_html.py::test_html4_output`).
  - 161 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
  - 16 missed tests build in `shared_result=test_build_html_output_docutils18`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_docutils18_output[index.html-expect0]`.
  - 14 missed tests build in `testroot=root`; tests of that directory whose record holds the change: 21 (selected 20): `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_gettext.py::test_build_gettext`, `tests/test_build_html.py::test_html4_output`.
  - 2 missed tests build in `testroot=ext-viewcode`; tests of that directory whose record holds the change: 3 (selected 3): `tests/test_ext_viewcode.py::test_linkcode`, `tests/test_ext_viewcode.py::test_viewcode`, `tests/test_search.py::test_objects_are_escaped`.
- **Other tools** (same missed tests / their own misses): traditional 0 / 0; testmon 0 / 0; NameRTS 1 / 3; EkstaP 0 / 0; TDAD 185 / 273.
- **The missed tests alone after the patch** (only the missed tests run): not run 193.
- **File alone at the base:** not checked yet 193 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 193 tests; at the base, failed 0 of 3: 193 tests. Flaky after the patch (case-wide): 1; at the base: 0.

## sphinx-doc__sphinx-10807::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022

- **Case.** sphinx-doc__sphinx-10807, submission `20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022`; counted. 150 broken tests; ValueRTS selected 207 of 1803 and missed 1.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/ext/autodoc/__init__.py:571 Documenter.add_content`; module level: `sphinx/domains/python.py` lines 967-973.

```diff
diff --git a/sphinx/domains/python.py b/sphinx/domains/python.py
index b83e22b8f..7e6a9d3ae 100644
--- a/sphinx/domains/python.py
+++ b/sphinx/domains/python.py
@@ -967,7 +967,7 @@ class PyModule(SphinxDirective):
     Directive to mark description of a new module.
     """
 
-    has_content = False
+    has_content = True
     required_arguments = 1
     optional_arguments = 0
     final_argument_whitespace = False
diff --git a/sphinx/ext/autodoc/__init__.py b/sphinx/ext/autodoc/__init__.py
index 2a6bf1880..4ea35daae 100644
--- a/sphinx/ext/autodoc/__init__.py
+++ b/sphinx/ext/autodoc/__init__.py
@@ -570,6 +570,10 @@ class Documenter:
 
     def add_content(self, more_content: Optional[StringList]) -> None:
         """Add content from docstrings, attribute documentation and user."""
+        # Increase indentation for module content
+        old_indent = self.indent
+        self.indent += '   '
+        
         docstring = True
 
         # set sourcename and add content from attribute documentation
```

- **Missed tests by file:** `tests/test_build_html.py` 1.
- **Failure messages** (missed tests run once on the patched tree: not run yet):
  - 1 x `no message captured`
- **The missed tests' records in the saved map:**
  - 1 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 1 of 1 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 1 of 1, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 205, of which ValueRTS selected 205 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_gettext.py::test_build_gettext`, `tests/test_build_html.py::test_docutils18_output[index.html-expect0]`, `tests/test_build_html.py::test_html4_output`).
  - 1 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
- **Other tools** (same missed tests / their own misses): traditional 0 / 0; testmon 0 / 0; NameRTS 0 / 0; EkstaP 0 / 0; TDAD 1 / 150.
- **The missed tests alone after the patch** (only the missed tests run): not run 1.
- **File alone at the base:** not checked yet 1 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 1 tests; at the base, failed 0 of 3: 1 tests. Flaky after the patch (case-wide): 0; at the base: 0.

| Missed test | Failure | Record vs change | Also missed by | Alone at base | Reruns failed (patch / base) |
|---|---|---|---|---|---|
| `tests/test_build_html.py::test_html5_output[autodoc.html-expect28]` | - | its record (4 functions, ok True) and its fixtures' records have none of the changed functions | TDAD | not checked yet | 3 of 3 / 0 of 3 |

## sphinx-doc__sphinx-11510::verified/20250822_mini-v1.9.1_glm-4.5

- **Case.** sphinx-doc__sphinx-11510, submission `20250822_mini-v1.9.1_glm-4.5`; counted. 225 broken tests; ValueRTS selected 154 of 2008 and missed 198.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/directives/other.py:83 TocTree.parse_content`, `sphinx/directives/other.py:179 Author.run`, `sphinx/directives/other.py:219 TabularColumns.run`, `sphinx/directives/other.py:236 Centered.run`, `sphinx/directives/other.py:258 Acks.run`, `sphinx/directives/other.py:282 HList.run`, `sphinx/directives/other.py:371 Include.run`; module level: `conf.py` new file, `my-extension.py` new file.

```diff
diff --git a/conf.py b/conf.py
new file mode 100644
index 000000000..b9d42863e
--- /dev/null
+++ b/conf.py
@@ -0,0 +1,8 @@
+import sys
+import os
+
+sys.path.insert(0, '/testbed')
+
+extensions = [
+        'my-extension'
+]
diff --git a/index.rst b/index.rst
new file mode 100644
index 000000000..f2dec1395
--- /dev/null
+++ b/index.rst
@@ -0,0 +1,6 @@
+This is a test
+==============
+
+.. include:: something-to-include.rst
+
+&REPLACE_ME;
diff --git a/my-extension.py b/my-extension.py
new file mode 100644
index 000000000..4c8e93b19
--- /dev/null
+++ b/my-extension.py
@@ -0,0 +1,23 @@
+#!/usr/bin/env python3
+
+from sphinx.application import Sphinx
+
+
+__version__ = "1.0"
+
+
+def subst_vars_replace(app: Sphinx, docname, source):
+    result = source[0]
+    result = result.replace("&REPLACE_ME;", "REPLACED")
+    source[0] = result
+
+
+def setup(app: Sphinx):
+
+    app.connect("source-read", subst_vars_replace)
+
+    return dict(
+        version=__version__,
+        parallel_read_safe=True,
+        parallel_write_safe=True
+    )
diff --git a/something-to-include.rst b/something-to-include.rst
new file mode 100644
index 000000000..e63253568
--- /dev/null
+++ b/something-to-include.rst
@@ -0,0 +1,4 @@
+Testing
+=======
+
+&REPLACE_ME;
diff --git a/sphinx/directives/other.py b/sphinx/directives/other.py
index 19f7c0a8d..608e821b9 100644
--- a/sphinx/directives/other.py
+++ b/sphinx/directives/other.py
@@ -131,44 +131,29 @@ class TocTree(SphinxDirective):
 
             # absolutise filenames
             docname = docname_join(current_docname, docname)
-            if url_match or ref == 'self':
+            if url_match:
+                # this is a direct URL
                 toctree['entries'].append((title, ref))
-                continue
-
-            if docname not in frozen_all_docnames:
-                if excluded(self.env.doc2path(docname, False)):
-                    message = __('toctree contains reference to excluded document %r')
-                    subtype = 'excluded'
-                else:
-                    message = __('toctree contains reference to nonexisting document %r')
-                    subtype = 'not_readable'
-
-                logger.warning(message, docname, type='toc', subtype=subtype,
-                               location=toctree)
-                self.env.note_reread()
-                continue
-
-            if docname in all_docnames:
-                all_docnames.remove(docname)
+            elif docname in frozen_all_docnames:
+                if docname in generated_docnames:
+                    # don't include generated documents in toctree
+                    continue
+                all_docnames.remove(docname)  # don't include it again
+                toctree['entries'].append((title, docname))
+                toctree['includefiles'].append(docname)
+            elif excluded(docname):
+                logger.warning(__('toctree contains reference to excluded document %r'),
+
```

- **Missed tests by file:** `tests/test_build_html.py` 179, `tests/test_build_latex.py` 7, `tests/test_environment_toctree.py` 4, `tests/test_build_gettext.py` 2, `tests/test_build_texinfo.py` 2, `tests/test_ext_coverage.py` 2, `tests/test_environment.py` 1, `tests/test_intl.py` 1.
- **Failure messages** (missed tests run once on the patched tree, 2026-12-08T01:57:25Z):
  - 192 x `AttributeError: 'TabularColumns' object has no attribute 'parse_column_spec'`
  - 4 x `AssertionError: The node has 3 child nodes, not 4`
  - 1 x `AssertionError: assert 9 == 10`
  - 1 x `assert '12. I18N WIT...hort text 2\n' == '12. I18N WIT...LONG TEXT 2\n'`
- **The missed tests' records in the saved map:**
  - 178 x its record (2 functions, ok True) and its fixtures' records have none of the changed functions
  - 4 x its record (29 functions, ok True) and its fixtures' records have none of the changed functions
  - 3 x its record (260 functions, ok True) and its fixtures' records have none of the changed functions
  - 2 x its record (259 functions, ok True) and its fixtures' records have none of the changed functions
  - 2 x its record (106 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (378 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 185 of 198 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 176 of 198, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 146, of which ValueRTS selected 146 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build.py::test_build_all[linkcheck]`, `tests/test_build.py::test_build_all[pseudoxml]`, `tests/test_build.py::test_build_all[singlehtml]`).
  - 161 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
  - 16 missed tests build in `shared_result=test_build_html_output_docutils18`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_docutils_output[index.html-expect0]`.
  - 9 missed tests build in `testroot=root`; tests of that directory whose record holds the change: 28 (selected 28): `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build.py::test_build_all[linkcheck]`, `tests/test_build.py::test_build_all[pseudoxml]`.
  - 4 missed tests build in `shared_result=test_environment_toctree_basic`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_environment_toctree.py::test_process_doc`.
  - 3 missed tests build in `shared_result=latex-table`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_latex.py::test_latex_table_tabulars`.
  - 3 missed tests build in `testroot=latex-table`; tests of that directory whose record holds the change: 0 (selected 0).
  - 1 missed tests build in `testroot=build-html-translator`; tests of that directory whose record holds the change: 0 (selected 0).
  - 1 missed tests build in `shared_result=test_intl_basic`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_intl.py::test_text_emit_warnings`.
- **Other tools** (same missed tests / their own misses): traditional 0 / 0; testmon 0 / 0; NameRTS 0 / 0; EkstaP 0 / 0; TDAD 196 / 215.
- **The missed tests alone after the patch** (only the missed tests run): fails alone 198.
- **File alone at the base:** not checked yet 198 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 198 tests; at the base, failed 0 of 3: 198 tests. Flaky after the patch (case-wide): 0; at the base: 0.

## sphinx-doc__sphinx-9591::verified/20250528_patchpilot_Co-PatcheR

- **Case.** sphinx-doc__sphinx-9591, submission `20250528_patchpilot_Co-PatcheR`; counted. 208 broken tests; ValueRTS selected 19 of 1649 and missed 196.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/domains/python.py:859 PyProperty.handle_signature`.

```diff
diff --git a/sphinx/domains/python.py b/sphinx/domains/python.py
index 38aeecb..b07a73c 100644
--- a/sphinx/domains/python.py
+++ b/sphinx/domains/python.py
@@ -859,9 +859,30 @@ class PyProperty(PyObject):
     def handle_signature(self, sig: str, signode: desc_signature) -> Tuple[str, str]:
         fullname, prefix = super().handle_signature(sig, signode)
 
+        # Add type annotation from 'type' option if provided
         typ = self.options.get('type')
         if typ:
             signode += addnodes.desc_annotation(typ, ': ' + typ)
+        
+        # If not from option, try to get type annotation from the signature
+        if not typ:
+            # Get the property object from the environment
+            env = self.env
+            modname = signode['module']
+            objpath = fullname.split('.')
+            if len(objpath) > 1:
+                objname = objpath.pop()
+                modpath = '.'.join(objpath)
+                parent = env.temp_data.get('autodoc:docpath', modpath)
+                if parent in env.modindex_cache:
+                    obj = env.modindex_cache[parent].get(objname)
+                    if obj and callable(obj) and hasattr(obj, '__annotations__'):
+                        if 'return' in obj.__annotations__:
+                            return_type = obj.__annotations__['return']
+                            # If autodoc_type_aliases is set, we need to stringify the type
+                            if env.config.autodoc_type_aliases:
+                                return_type = typing.stringify(return_type)
+                            signode += addnodes.desc_annotation(return_type, ': ' + return_type)
 
         return fullname, prefix
```

- **Missed tests by file:** `tests/test_build_html.py` 179, `tests/test_build.py` 5, `tests/test_domain_py.py` 4, `tests/test_build_gettext.py` 2, `tests/test_ext_apidoc.py` 2, `tests/test_ext_coverage.py` 2, `tests/test_build_latex.py` 1, `tests/test_environment.py` 1.
- **Failure messages** (missed tests run once on the patched tree: not run yet):
  - 196 x `no message captured`
- **The missed tests' records in the saved map:**
  - 164 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
  - 13 x its record (5 functions, ok True) and its fixtures' records have none of the changed functions
  - 2 x its record (199 functions, ok True) and its fixtures' records have none of the changed functions
  - 2 x its record (91 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (736 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (726 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 178 of 196 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 182 of 196, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 13, of which ValueRTS selected 13 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_gettext.py::test_build_gettext`, `tests/test_build_html.py::test_html4_output`, `tests/test_build_html.py::test_html5_output[images.html-expect0]`).
  - 178 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
  - 14 missed tests build in `testroot=root`; tests of that directory whose record holds the change: 10 (selected 10): `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_gettext.py::test_build_gettext`, `tests/test_build_html.py::test_html4_output`.
  - 4 missed tests build in `testroot=domain-py`; tests of that directory whose record holds the change: 2 (selected 2): `tests/test_domain_py.py::test_domain_py_canonical`, `tests/test_domain_py.py::test_domain_py_xrefs`.
- **Other tools** (same missed tests / their own misses): traditional 196 / 196; testmon 194 / 198; NameRTS 3 / 7; EkstaP 0 / 0; TDAD 192 / 202.
- **The missed tests alone after the patch** (only the missed tests run): not run 196.
- **File alone at the base:** not checked yet 196 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 196 tests; at the base, failed 0 of 3: 196 tests. Flaky after the patch (case-wide): 0; at the base: 0.

## sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16

- **Case.** sphinx-doc__sphinx-9591, submission `20250726_mini-v1.0.0_o3-2025-04-16`; counted. 24 broken tests; ValueRTS selected 89 of 1649 and missed 1.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/domains/python.py:425 PyObject.handle_signature`, `sphinx/domains/python.py:859 PyProperty.handle_signature`.

```diff
diff --git a/sphinx/domains/python.py b/sphinx/domains/python.py
index e8330e81c..74181ba32 100644
--- a/sphinx/domains/python.py
+++ b/sphinx/domains/python.py
@@ -476,7 +476,7 @@ class PyObject(ObjectDescription[Tuple[str, str]]):
             nodetext = modname + '.'
             signode += addnodes.desc_addname(nodetext, nodetext)
 
-        signode += addnodes.desc_name(name, name)
+            signode += addnodes.desc_name(name, name)
         if arglist:
             try:
                 signode += _parse_arglist(arglist, self.env)
@@ -861,7 +861,10 @@ class PyProperty(PyObject):
 
         typ = self.options.get('type')
         if typ:
-            signode += addnodes.desc_annotation(typ, ': ' + typ)
+            # Parse the annotation to generate proper cross-references,
+            # mimicking the behaviour of PyAttribute.handle_signature.
+            annotations = _parse_annotation(typ, self.env)
+            signode += addnodes.desc_annotation(typ, "", nodes.Text(": "), *annotations)
 
         return fullname, prefix
```

- **Missed tests by file:** `tests/test_intl.py` 1.
- **Failure messages** (missed tests run once on the patched tree: not run yet):
  - 1 x `no message captured`
- **The missed tests' records in the saved map:**
  - 1 x its record (5 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 1 of 1 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 0 of 1, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 85, of which ValueRTS selected 85 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_changes.py::test_build`, `tests/test_build_changes.py::test_no_changes`, `tests/test_build_epub.py::test_epub_cover`).
  - 1 missed tests build in `shared_result=test_intl_basic`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_intl.py::test_text_emit_warnings`.
- **Other tools** (same missed tests / their own misses): traditional 1 / 1; testmon 1 / 1; NameRTS 0 / 0; EkstaP 0 / 0; TDAD 1 / 4.
- **The missed tests alone after the patch** (only the missed tests run): not run 1.
- **File alone at the base:** not checked yet 1 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 1 tests; at the base, failed 0 of 3: 1 tests. Flaky after the patch (case-wide): 0; at the base: 0.

| Missed test | Failure | Record vs change | Also missed by | Alone at base | Reruns failed (patch / base) |
|---|---|---|---|---|---|
| `tests/test_intl.py::test_text_docfields` | - | its record (5 functions, ok True) and its fixtures' records have none of the changed functions | traditional, testmon, TDAD | not checked yet | 3 of 3 / 0 of 3 |

## sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_lingma-swe-gpt-7b

- **Case.** sphinx-doc__sphinx-9698, submission `20240918_lingma-agent_lingma-swe-gpt-7b`; counted. 209 broken tests; ValueRTS selected 20 of 1661 and missed 196.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/domains/python.py:927 PyProperty.get_index_text`.

```diff
diff --git a/sphinx/domains/python.py b/sphinx/domains/python.py
index cd02eaa..b9cace7 100644
--- a/sphinx/domains/python.py
+++ b/sphinx/domains/python.py
@@ -936,7 +936,7 @@ class PyProperty(PyObject):
             else:
                 return name
 
-        return _('%s (%s property)') % (attrname, clsname)
+        return _('%s property') % (attrname, clsname)
 
 
 class PyDecoratorMixin:
```

- **Missed tests by file:** `tests/test_build_html.py` 179, `tests/test_build.py` 5, `tests/test_domain_py.py` 4, `tests/test_build_gettext.py` 2, `tests/test_ext_apidoc.py` 2, `tests/test_ext_coverage.py` 2, `tests/test_build_latex.py` 1, `tests/test_environment.py` 1.
- **Failure messages** (missed tests run once on the patched tree, 2026-12-07T02:36:27Z):
  - 195 x `TypeError: not all arguments converted during string formatting`
  - 1 x `sphinx.errors.SphinxParallelError: TypeError: not all arguments converted during string formatting`
- **The missed tests' records in the saved map:**
  - 164 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
  - 13 x its record (5 functions, ok True) and its fixtures' records have none of the changed functions
  - 2 x its record (199 functions, ok True) and its fixtures' records have none of the changed functions
  - 2 x its record (91 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (736 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (726 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 178 of 196 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 182 of 196, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 13, of which ValueRTS selected 13 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_gettext.py::test_build_gettext`, `tests/test_build_html.py::test_html4_output`, `tests/test_build_html.py::test_html5_output[images.html-expect0]`).
  - 178 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
  - 14 missed tests build in `testroot=root`; tests of that directory whose record holds the change: 10 (selected 10): `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build_gettext.py::test_build_gettext`, `tests/test_build_html.py::test_html4_output`.
  - 4 missed tests build in `testroot=domain-py`; tests of that directory whose record holds the change: 2 (selected 2): `tests/test_domain_py.py::test_domain_py_canonical`, `tests/test_domain_py.py::test_domain_py_xrefs`.
- **Other tools** (same missed tests / their own misses): traditional 196 / 196; testmon 194 / 198; NameRTS 3 / 7; EkstaP 0 / 0; TDAD 192 / 202.
- **The missed tests alone after the patch** (only the missed tests run): fails alone 196.
- **File alone at the base:** passes alone 196 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 196 tests; at the base, failed 0 of 3: 196 tests. Flaky after the patch (case-wide): 1; at the base: 4.

## sphinx-doc__sphinx-9902::test/20240820_honeycomb

- **Case.** sphinx-doc__sphinx-9902, submission `20240820_honeycomb`; counted. 163 broken tests; ValueRTS selected 101 of 1707 and missed 121.
- **What the patch changes** (agent patch as run: reference test edits dropped, install-step hunks removed): `sphinx/domains/python.py:1270 PythonDomain.merge_domaindata`, `sphinx/domains/python.py:1279 PythonDomain.find_obj`, `sphinx/domains/python.py:1335 PythonDomain.resolve_xref`, `sphinx/domains/python.py:1382 PythonDomain.resolve_any_xref`.

```diff
diff --git a/sphinx/domains/python.py b/sphinx/domains/python.py
index b932a9ea5..3a5ca1290 100644
--- a/sphinx/domains/python.py
+++ b/sphinx/domains/python.py
@@ -1277,10 +1277,13 @@ class PythonDomain(Domain):
                 self.modules[modname] = mod
 
     def find_obj(self, env: BuildEnvironment, modname: str, classname: str,
-                 name: str, type: str, searchmode: int = 0
-                 ) -> List[Tuple[str, ObjectEntry]]:
+                 name: str, type: str, searchmode: int = 0,
+                 consider_local_import: bool = False) -> List[Tuple[str, ObjectEntry]]:
         """Find a Python object for "name", perhaps using the given module
         and/or classname.  Returns a list of (name, object entry) tuples.
+
+        If consider_local_import is True, this method will also search for locally
+        imported names when no match is found in the global namespace.
         """
         # skip parens
         if name[-2:] == '()':
@@ -1328,18 +1331,36 @@ class PythonDomain(Domain):
             elif modname and classname and \
                     modname + '.' + classname + '.' + name in self.objects:
                 newname = modname + '.' + classname + '.' + name
-        if newname is not None:
-            matches.append((newname, self.objects[newname]))
-        return matches
+            if newname is not None:
+                matches.append((newname, self.objects[newname]))
+
+            if consider_local_import and not matches:
+                # Search for local imports
+                local_name = name.split('.')[-1]  # Get the last part of the name
+                local_matches = []
+                for oname, obj in self.objects.items():
+                    if oname.endswith('.' + local_name):
+                        local_matches.append((oname, obj))
+                # If we found local imports, prefer the shortest (most likely to be the correct local import)
+                if local_matches:
+                    local_matches.sort(key=lambda x: len(x[0]))
+                    matches.append(local_matches[0])  # Add the best local match to the matches list
+
+            return matches
 
     def resolve_xref(self, env: BuildEnvironment, fromdocname: str, builder: Builder,
-                     type: str, target: str, node: pending_xref, contnode: Element
-                     ) -> Optional[Element]:
+                     type: str, target: str, node: pending_xref, contnode: Element,
+                     consider_local_import: bool = False) -> Optional[Element]:
         modname = node.get('py:module')
         clsname = node.get('py:class')
         searchmode = 1 if node.hasattr('refspecific') else 0
         matches = self.find_obj(env, modname, clsname, target,
-                                type, searchmode)
+                                type, searchmode, consider_local_import=False)
+
+        if not matches:
+            # Try again with local imports
+            matches = self.
```

- **Missed tests by file:** `tests/test_build_html.py` 121.
- **Failure messages** (missed tests run once on the patched tree: not run yet):
  - 121 x `no message captured`
- **The missed tests' records in the saved map:**
  - 114 x its record (4 functions, ok True) and its fixtures' records have none of the changed functions
  - 6 x its record (5 functions, ok True) and its fixtures' records have none of the changed functions
  - 1 x its record (6 functions, ok True) and its fixtures' records have none of the changed functions
- **Shared builds:** 121 of 121 missed tests are sphinx shared-result tests (`shared_result`: the build runs once, in the first test that uses it). For 120 of 121, ValueRTS selected another parametrisation of the same test function.
- **Tests whose own record holds a changed function:** 86, of which ValueRTS selected 86 (e.g. `tests/test_build.py::test_build_all[dirhtml]`, `tests/test_build.py::test_build_all[linkcheck]`, `tests/test_build.py::test_build_all[pseudoxml]`, `tests/test_build.py::test_build_all[singlehtml]`).
  - 121 missed tests build in `shared_result=test_build_html_output`; tests of that directory whose record holds the change: 1 (selected 1): `tests/test_build_html.py::test_html5_output[images.html-expect0]`.
- **Other tools** (same missed tests / their own misses): traditional 121 / 121; testmon 0 / 0; NameRTS 0 / 0; EkstaP 0 / 0; TDAD 121 / 155.
- **The missed tests alone after the patch** (only the missed tests run): not run 121.
- **File alone at the base:** not checked yet 121 ("fails alone" = order-dependent).
- **Reruns:** after the patch, failed 3 of 3: 121 tests; at the base, failed 0 of 3: 121 tests. Flaky after the patch (case-wide): 0; at the base: 0.
