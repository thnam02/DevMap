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

