# v2.5.1 (6de5486) against v2.5 (91cdb64) and v2.3.2: selection only

Written 2026-12-01 00:43Z by `research/v2/v251_eval.py write` (`v251_write.py`). v2.5.1 makes one change in `src/dc_engine/impact.py`: the names an imported test-side file binds itself (a `def`, a class, an assignment, a parameter) no longer count as reads of the package (`PROVISO_OFF=helpernames` restores 2.5). Both commits selected on the same map, each from its own checkout and its own tree and cache: a B1 pair's v2.5 redo map where the ValueRTS-only redo has a row for it, else its stored map; a B1b instance's stored map. v2.3.2: its offline selection on the stored map (rescore_v232, whole-file entries kept). Scoring, the same for all three: the plain-run universe; whole-file entries expanded; universe tests the map lacks count as selected; tests of edited test files added (F).

## Verdict

- 1 (datasette): no failing test lost; table in section 1.
- 2 (xarray-4758, xarray-4911): ok.
- 3 (equal or subset; failing tests lost against v2.5 and v2.3.2): clean.
- 4 (per-project medians): the table in section 4.
- 5 (no-change values): 0.

Items scored: 1066 (796 B1 pair-scenarios, 270 B1b instances); errors: 0.

## 1. datasette, all pairs

| Scenario | Version | Median % tests | Mean % tests | Median % time | Mean % time | Full suite |
|---|---|---|---|---|---|---|
| S | v2.3.2 | 28.8 | 40.4 | 63.7 | 58.1 | 6 of 52 |
| S | v2.5 (91cdb64) | 57.2 | 43.8 | 86.6 | 60.8 | 9 of 52 |
| S | v2.5.1 (6de5486) | 28.8 | 40.4 | 63.7 | 58.1 | 6 of 52 |
| F | v2.3.2 | 46.5 | 44.4 | 76.7 | 60.6 | 10 of 52 |
| F | v2.5 (91cdb64) | 58.6 | 47.8 | 90.6 | 63.2 | 13 of 52 |
| F | v2.5.1 (6de5486) | 46.5 | 44.3 | 76.7 | 60.6 | 10 of 52 |

Pair-scenarios where v2.5.1 still selects tests v2.3.2 does not: 9 of 104.

| Pair | Sc | v2.3.2 % tests | v2.5 | v2.5.1 | Tests beyond v2.3.2 | Name behind them (test-side file: names, test files linked) | Changed values |
|---|---|---|---|---|---|---|---|
| a8e13cc489 | F | 1.55 | 1.58 | 1.58 | 1 | always selected in that map: 1 |  |
| a8e13cc489 | S | 0.42 | 0.46 | 0.46 | 1 | always selected in that map: 1 |  |
| d334539a1e | F | 90.79 | 100.0 | 100.0 | 223 | `tests/conftest.py`: pm (10 test files) | `datasette.app:DEFAULT_PLUGINS`, `datasette.app:pm`, `datasette.cli:pm`, `datasette.plugins:DEFAULT_PLUGINS` ... |
| d334539a1e | S | 90.79 | 100.0 | 100.0 | 223 | `tests/conftest.py`: pm (10 test files) | `datasette.app:DEFAULT_PLUGINS`, `datasette.app:pm`, `datasette.cli:pm`, `datasette.plugins:DEFAULT_PLUGINS` ... |
| df4c0fde0f | F | 63.25 | 63.29 | 63.29 | 1 | no test-side helper link: the test files' own names, or recorded code | `datasette.utils.asgi:_RequestHeaders`, `datasette.utils.asgi:_RequestHeaders.__contains__`, `datasette.utils.asgi:_RequestHeaders.__getitem__`, `datasette.utils.asgi:_RequestHeaders.__mro__` ... |
| df4c0fde0f | S | 62.91 | 62.95 | 62.95 | 1 | no test-side helper link: the test files' own names, or recorded code | `datasette.utils.asgi:_RequestHeaders`, `datasette.utils.asgi:_RequestHeaders.__contains__`, `datasette.utils.asgi:_RequestHeaders.__getitem__`, `datasette.utils.asgi:_RequestHeaders.__mro__` ... |
| e1a4e03635 | S | 58.02 | 61.25 | 61.25 | 92 | no test-side helper link: the test files' own names, or recorded code | `datasette.events:AlterTableEvent.__dataclass_fields__`, `datasette.events:AlterTableEvent.__init__`, `datasette.events:CreateTableEvent.__dataclass_fields__`, `datasette.events:CreateTableEvent.__init__` ... |
| e429bd2efa | F | 6.71 | 6.75 | 6.75 | 1 | no test-side helper link: the test files' own names, or recorded code |  |
| e429bd2efa | S | 6.71 | 6.75 | 6.75 | 1 | no test-side helper link: the test files' own names, or recorded code |  |

The name behind each, checked by hand:

- **e1a4e03635 S (92 tests):** the testimports and clsnames rules. `tests/conftest.py` imports `Event` from `datasette.events` and subclasses it (`class OneEvent(Event)`); the changed values are the `Event` subclasses' `__init__` and `__dataclass_fields__`. `Event` is imported, not bound by conftest, so v2.5.1 keeps it; its record links `tests/conftest.py`: `Event` for 33 test files (DATASETTE_V25.md Q4).
- **d334539a1e (223 tests):** 220 through `tests/conftest.py`: `from datasette.plugins import pm` and `pm.register(...)`, a real use of the package; 3 from a map difference (DATASETTE_V25.md Q4).
- **df4c0fde0f and e429bd2efa (1 test each, `tests/test_html.py::test_sql_time_limit`):** a recording difference, no helper name. In the stored map (v2.3.2's) the test's recording failed (`ok` false, 55 functions); in the v2.5 redo map it records 246 and 224 functions, including the changed one (`datasette/utils/asgi.py:113`, `datasette/views/database.py:707`).
- **a8e13cc489 (1 test):** unrecorded in the v2.5 redo map, so always selected (DATASETTE_V25.md Q2).

## 2. The two xarray cases (B1b)

Universe here: the map universe, as in gaps_eval (its 14 tests of test_missing.py).

| Instance | Target | v2.5 | v2.5.1 | Check |
|---|---|---|---|---|
| pydata__xarray-4758 | `xarray/tests/test_missing.py` (14 tests) | 14 of 14 | 14 of 14 | ok |
| pydata__xarray-4911 | `xarray/tests/test_duck_array_ops.py::test_docs` (1 tests) | 1 of 1 | 1 of 1 | ok |

## 3. Every item: v2.5.1 against v2.5

**Items where v2.5.1's selection is not equal to or a subset of v2.5's: 0.**
**Failing tests lost against v2.5: 0.**
**Failing tests lost against v2.3.2 (1066 items with a v2.3.2 selection): 0.**

| Set | Project | Items | Equal | Subset (smaller) | Not a subset | Errors | Selection on | Median tests dropped (raw) | Max |
|---|---|---|---|---|---|---|---|---|---|
| b1 | datasette | 104 | 98 | 6 | 0 | 0 | v2.5 redo 104 | 2000.0 | 2000 |
| b1 | loguru | 100 | 100 | 0 | 0 | 0 | v2.5 redo 100 | 0 | 0 |
| b1 | pvlib | 100 | 100 | 0 | 0 | 0 | v2.5 redo 100 | 0 | 0 |
| b1 | pygments | 104 | 94 | 10 | 0 | 0 | v2.5 redo 104 | 684.0 | 884 |
| b1 | pylint | 100 | 100 | 0 | 0 | 0 | stored 14, v2.5 redo 86 | 0 | 0 |
| b1 | seaborn | 100 | 100 | 0 | 0 | 0 | stored 100 | 0 | 0 |
| b1 | sqlglot | 104 | 104 | 0 | 0 | 0 | v2.5 redo 104 | 0 | 0 |
| b1 | sympy | 84 | 84 | 0 | 0 | 0 | stored 84 | 0 | 0 |
| b1b | all repositories | 270 | 270 | 0 | 0 | 0 | stored 270 | 0 | 0 |

Items where v2.5.1 selects fewer (the helper names behind the dropped tests, from v2.5's record):

- b1 datasette 2eb2571fee3d F: 2695 -> 532 raw (100.0% -> 19.72% of tests); `tests/fixtures.py`: cli (60 test files)
- b1 datasette 2eb2571fee3d S: 2695 -> 532 raw (100.0% -> 19.72% of tests); `tests/fixtures.py`: cli (60 test files)
- b1 datasette 5e7cdaabbdda F: 2547 -> 517 raw (100.0% -> 20.28% of tests); `tests/fixtures.py`: cli (59 test files)
- b1 datasette 5e7cdaabbdda S: 2547 -> 517 raw (100.0% -> 20.28% of tests); `tests/fixtures.py`: cli (59 test files)
- b1 datasette aa8c2e36f73b F: 2840 -> 2259 raw (100.0% -> 79.51% of tests); `tests/fixtures.py`: cli (25 test files)
- b1 datasette aa8c2e36f73b S: 2840 -> 2259 raw (100.0% -> 79.51% of tests); `tests/fixtures.py`: cli (25 test files)
- b1 pygments 312dd03fafbb F: 46 -> 44 raw (13.78% -> 13.74% of tests); no helper link recorded
- b1 pygments 312dd03fafbb S: 44 -> 42 raw (0.83% -> 0.79% of tests); no helper link recorded
- b1 pygments 857e46ae5bf7 F: 720 -> 37 raw (13.61% -> 0.7% of tests); no helper link recorded
- b1 pygments 857e46ae5bf7 S: 717 -> 33 raw (13.55% -> 0.62% of tests); no helper link recorded
- b1 pygments 8cc5e980a06f F: 1075 -> 391 raw (20.28% -> 7.38% of tests); no helper link recorded
- b1 pygments 8cc5e980a06f S: 1075 -> 391 raw (20.28% -> 7.38% of tests); no helper link recorded
- b1 pygments bd225771e856 F: 3771 -> 2887 raw (70.63% -> 54.07% of tests); no helper link recorded
- b1 pygments bd225771e856 S: 3771 -> 2887 raw (70.63% -> 54.07% of tests); no helper link recorded
- b1 pygments fa42af4eba48 F: 824 -> 140 raw (15.56% -> 2.64% of tests); no helper link recorded
- b1 pygments fa42af4eba48 S: 824 -> 140 raw (15.56% -> 2.64% of tests); no helper link recorded

Checked by hand:

- **pygments, all 10 items:** the changed values are lexer classes' `tokens` (e.g. `MatlabLexer.tokens`, `CLexer.tokens`). The dropped tests run or name the lexer class, and the attribute name `tokens` came only from `tests/conftest.py`, where it is conftest's own parameter and local variable (`_prettyprint_tokens(cls, tokens)`, `tokens = list(lexer.get_tokens(...))`). None of the dropped test files names `tokens` itself (checked at the pair's commit for `test_markup.py`). v2.5.1 no longer counts it. Where the trace did record a link, it is the same: `tests/conftest.py`: tokens.

## 4. The paper's medians, per project, on the same universe

% tests / % time, median over the project's items; full suite: items that select every test.

| Set | Project | Sc | Items | v2.3.2 | v2.5 (91cdb64) | v2.5.1 (6de5486) | Full suite v2.3.2 / v2.5 / v2.5.1 |
|---|---|---|---|---|---|---|---|
| b1 | sqlglot | F | 52 | 16.4 / 78.2 | 21.6 / 71.7 | 21.6 / 71.7 | 10 / 10 / 10 |
| b1 | sqlglot | S | 52 | 12.3 / 74.5 | 15.5 / 70.9 | 15.5 / 70.9 | 10 / 10 / 10 |
| b1 | pygments | F | 52 | 0.5 / 2.2 | 0.5 / 2.2 | 0.5 / 2.2 | 6 / 6 / 6 |
| b1 | pygments | S | 52 | 0.3 / 1.9 | 0.3 / 1.9 | 0.3 / 1.9 | 1 / 1 / 1 |
| b1 | datasette | F | 52 | 46.5 / 76.7 | 58.6 / 90.6 | 46.5 / 76.7 | 10 / 13 / 10 |
| b1 | datasette | S | 52 | 28.8 / 63.7 | 57.2 / 86.6 | 28.8 / 63.7 | 6 / 9 / 6 |
| b1 | loguru | F | 50 | 15.3 / 43.0 | 14.0 / 36.3 | 14.0 / 36.3 | 12 / 12 / 12 |
| b1 | loguru | S | 50 | 12.2 / 30.0 | 10.3 / 16.2 | 10.3 / 16.2 | 10 / 10 / 10 |
| b1 | pvlib | F | 50 | 1.4 / 0.9 | 1.7 / 1.0 | 1.7 / 1.0 | 2 / 2 / 2 |
| b1 | pvlib | S | 50 | 0.7 / 0.3 | 0.8 / 0.3 | 0.8 / 0.3 | 2 / 2 / 2 |
| b1 | pylint | F | 50 | 40.6 / 51.3 | 39.0 / 49.3 | 39.0 / 49.3 | 5 / 5 / 5 |
| b1 | pylint | S | 50 | 10.2 / 28.8 | 8.4 / 19.4 | 8.4 / 19.4 | 5 / 5 / 5 |
| b1 | seaborn | F | 50 | 25.8 / 25.1 | 25.8 / 25.1 | 25.8 / 25.1 | 3 / 3 / 3 |
| b1 | seaborn | S | 50 | 10.2 / 12.1 | 10.2 / 12.1 | 10.2 / 12.1 | 3 / 3 / 3 |
| b1 | sympy | F | 42 | 0.8 / 3.4 | 0.8 / 3.4 | 0.8 / 3.4 | 5 / 5 / 5 |
| b1 | sympy | S | 42 | 0.8 / 2.9 | 0.8 / 2.9 | 0.8 / 2.9 | 5 / 5 / 5 |
| b1b | mwaskom__seaborn | R | 21 | 5.5 / 3.8 | 5.5 / 3.8 | 5.5 / 3.8 | 0 / 0 / 0 |
| b1b | pallets__flask | R | 10 | 49.3 / 87.5 | 4.9 / 74.4 | 4.9 / 74.4 | 4 / 0 / 0 |
| b1b | pydata__xarray | R | 107 | 7.0 / 14.0 | 4.6 / 11.8 | 4.6 / 11.8 | 21 / 21 / 21 |
| b1b | pylint-dev__pylint | R | 40 | 85.1 / 99.8 | 100.0 / 100.0 | 100.0 / 100.0 | 12 / 27 / 27 |
| b1b | pytest-dev__pytest | R | 7 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 4 / 4 / 4 |
| b1b | sphinx-doc__sphinx | R | 85 | 35.1 / 90.1 | 8.6 / 35.1 | 8.6 / 35.1 | 1 / 1 / 1 |

## 5. No-change check at 6de5486

One pair per B1 project, at its parent: a comment appended to one package module the snapshot imports; the import-time values the tool reports must be 0 (gaps_eval.py nochange).

| Project | Pair | Edited module | Values reported |
|---|---|---|---|
| sqlglot | 7f1cf60c88 | `sqlglot/__init__.py` | 0 |
| pygments | a43b45dcf0 | `pygments/__init__.py` | 0 |
| datasette | a8e13cc489 | `datasette/__init__.py` | 0 |
| loguru | 940b7cfea0 | `loguru/__init__.py` | 0 |
| pvlib | b4916e11dd | `pvlib/__init__.py` | 0 |
| pylint | 0a1044b1d0 | `pylint/__init__.py` | 0 |
| seaborn | 2386036581 | `seaborn/__init__.py` | 0 |
| sympy | d854b099d0 | `sympy/__init__.py` | 0 |

Values reported: 0.

## Identical at 2.5.1

Sets whose every item has the same raw selection at v2.5.1 as at v2.5:

b1 loguru, b1 pvlib, b1 pylint, b1 seaborn, b1 sqlglot, b1 sympy, b1b all repositories

Sets with a difference: b1 datasette, b1 pygments.

## 6. B1b pylint: the instances that run the full suite at v2.5.1 and not at v2.3.2

Written 2026-12-02 05:42Z by `research/v2/b1b_pylint_full.py` (read-only; the tool is not changed). For each B1b pylint instance that selects every test at v2.5.1 (6de5486) and not at v2.3.2: the reason the selection reports, the changed import-time values, the names that link the tests v2.5.1 adds to them (the test file's own names, or a test-side file it imports, such as tests/conftest.py, through the testimports rule), and which v2.5 part makes it full: the instance selected again on the same map with one part off at a time (PROVISO_OFF=testimports, clsnames, volatile, dyndoc, helpernames).

| Instance | Universe | v2.3.2 selects | Reason reported (v2.5.1) | Off-switch that ends the full suite | Tests added / files | Names behind the added tests (top files) |
|---|---|---|---|---|---|---|
| pylint-dev__pylint-4330 | 1167 | 1035 | none (selection by values and names) | testimports | 132 / 19 | `tests/checkers/unittest_utils.py` (34): via `tests/conftest.py`: PYLINTRC; `tests/message/unittest_message_definition_store.py` (17): via `tests/conftest.py`: PYLINTRC; `tests/extensions/test_check_docs_utils.py` (14): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-4339 | 1191 | 1059 | none (selection by values and names) | testimports | 132 / 19 | `tests/checkers/unittest_utils.py` (34): via `tests/conftest.py`: PYLINTRC; `tests/message/unittest_message_definition_store.py` (17): via `tests/conftest.py`: PYLINTRC; `tests/extensions/test_check_docs_utils.py` (14): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-4421 | 1207 | 1074 | none (selection by values and names) | testimports | 133 / 19 | `tests/checkers/unittest_utils.py` (34): via `tests/conftest.py`: PYLINTRC; `tests/message/unittest_message_definition_store.py` (17): via `tests/conftest.py`: PYLINTRC; `tests/extensions/test_check_docs_utils.py` (14): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-4551 | 1281 | 1147 | none (selection by values and names) | testimports | 134 / 20 | `tests/checkers/unittest_utils.py` (34): via `tests/conftest.py`: PYLINTRC; own: astroid; `tests/message/unittest_message_definition_store.py` (17): via `tests/conftest.py`: PYLINTRC; `tests/extensions/test_check_docs_utils.py` (14): via `tests/conftest.py`: PYLINTRC; own: astroid |
| pylint-dev__pylint-4604 | 1285 | 1122 | none (selection by values and names) | testimports | 163 / 21 | `tests/checkers/unittest_utils.py` (34): via `tests/conftest.py`: PYLINTRC; `tests/message/unittest_message_definition_store.py` (17): via `tests/conftest.py`: PYLINTRC; `tests/unittest_pyreverse_writer.py` (16): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-4661 | 1308 | 1145 | none (selection by values and names) | testimports | 163 / 21 | `tests/checkers/unittest_utils.py` (34): via `tests/conftest.py`: PYLINTRC; `tests/message/unittest_message_definition_store.py` (17): via `tests/conftest.py`: PYLINTRC; `tests/unittest_pyreverse_writer.py` (16): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-4858 | 1376 | 1192 | none (selection by values and names) | testimports | 184 / 25 | `tests/checkers/unittest_utils.py` (34): via `tests/conftest.py`: PYLINTRC; `tests/message/unittest_message_definition_store.py` (17): via `tests/conftest.py`: PYLINTRC; `tests/pyreverse/test_utils.py` (17): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-5136 | 1214 | 1028 | none (selection by values and names) | testimports | 186 / 24 | `tests/checkers/unittest_utils.py` (36): via `tests/conftest.py`: PYLINTRC, PyLinter, disable, enable; own: name; `tests/pyreverse/test_utils.py` (18): via `tests/pyreverse/conftest.py`: Optional, via `tests/conftest.py`: PYLINTRC, PyLinter, disable, enable; own: name; `tests/message/unittest_message_definition_store.py` (17): via `tests/conftest.py`: PYLINTRC, PyLinter, disable, enable; own: name, symbol |
| pylint-dev__pylint-5175 | 1226 | 1037 | none (selection by values and names) | testimports | 189 / 25 | `tests/checkers/unittest_utils.py` (37): via `tests/conftest.py`: PYLINTRC; `tests/pyreverse/test_utils.py` (18): via `tests/conftest.py`: PYLINTRC; `tests/message/unittest_message_definition_store.py` (17): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-5231 | 1248 | 1066 | none (selection by values and names) | testimports | 182 / 25 | `tests/checkers/unittest_utils.py` (37): via `tests/conftest.py`: PYLINTRC; `tests/pyreverse/test_utils.py` (18): via `tests/conftest.py`: PYLINTRC; `tests/message/unittest_message_definition_store.py` (17): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-5613 | 1012 | 827 | none (selection by values and names) | testimports | 185 / 26 | `tests/checkers/unittest_utils.py` (38): via `tests/conftest.py`: PYLINTRC; `tests/pyreverse/test_utils.py` (18): via `tests/pyreverse/conftest.py`: Optional, via `tests/conftest.py`: PYLINTRC; `tests/message/unittest_message_definition_store.py` (17): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-5730 | 1295 | 1019 | none (selection by values and names) | testimports | 276 / 26 | `tests/checkers/unittest_unicode/unittest_functions.py` (92): via `tests/conftest.py`: PYLINTRC; `tests/checkers/unittest_utils.py` (38): via `tests/conftest.py`: PYLINTRC; `tests/pyreverse/test_utils.py` (18): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-5839 | 1289 | 1011 | none (selection by values and names) | testimports | 278 / 28 | `tests/checkers/unittest_unicode/unittest_functions.py` (92): via `tests/conftest.py`: PYLINTRC; `tests/checkers/unittest_utils.py` (38): via `tests/conftest.py`: PYLINTRC; `tests/pyreverse/test_utils.py` (18): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-5951 | 1302 | 1044 | none (selection by values and names) | testimports | 258 / 24 | `tests/checkers/unittest_unicode/unittest_functions.py` (92): via `tests/conftest.py`: PYLINTRC; `tests/checkers/unittest_utils.py` (38): via `tests/conftest.py`: PYLINTRC; `tests/pyreverse/test_utils.py` (22): via `tests/conftest.py`: PYLINTRC |
| pylint-dev__pylint-6196 | 1379 | 1079 | none (selection by values and names) | testimports | 300 / 33 | `tests/checkers/unittest_unicode/unittest_functions.py` (92): via `tests/conftest.py`: PYLINTRC; `tests/checkers/unittest_utils.py` (38): via `tests/conftest.py`: PYLINTRC; `tests/pyreverse/test_utils.py` (22): via `tests/pyreverse/conftest.py`: Callable, via `tests/conftest.py`: PYLINTRC |

Count by cause: testimports: 15.

Changed import-time values per instance (first 6; new against v2.3.2's keys marked *):

- pylint-dev__pylint-4330: 27 keys (0 not in v2.3.2's): `pylint.checkers.spelling:CODE_FLANKED_IN_BACKTICK_REGEX`, `pylint.checkers.spelling:CamelCasedWord.__mro__`, `pylint.checkers.spelling:CamelCasedWord._skip`, `pylint.checkers.spelling:ForwardSlashChunkder`, `pylint.checkers.spelling:ForwardSlashChunkder.__mro__`, `pylint.checkers.spelling:ForwardSlashChunkder._next`; changed functions 5
- pylint-dev__pylint-4339: 3 keys (0 not in v2.3.2's): `pylint.config:PYLINTRC`, `pylint.lint.pylinter:MANAGER`, `pylint.lint.run:Run.cb_set_output`; changed functions 2
- pylint-dev__pylint-4421: 5 keys (0 not in v2.3.2's): `pylint.__pkginfo__:Tuple`, `pylint.__pkginfo__:get_numversion_from_version`, `pylint.__pkginfo__:numversion`, `pylint.config:PYLINTRC`, `pylint.lint.pylinter:MANAGER`; changed functions 1
- pylint-dev__pylint-4551: 9 keys (0 not in v2.3.2's): `pylint.config:PYLINTRC`, `pylint.lint.pylinter:MANAGER`, `pylint.pyreverse.utils:Optional`, `pylint.pyreverse.utils:Union`, `pylint.pyreverse.utils:astroid`, `pylint.pyreverse.utils:get_annotation`; changed functions 7
- pylint-dev__pylint-4604: 4 keys (0 not in v2.3.2's): `pylint.config:PYLINTRC`, `pylint.constants:IS_PYPY`, `pylint.constants:platform`, `pylint.lint.pylinter:MANAGER`; changed functions 1
- pylint-dev__pylint-4661: 5 keys (0 not in v2.3.2's): `pylint.config:PYLINTRC`, `pylint.config:PYLINT_HOME`, `pylint.config:appdirs`, `pylint.config:old_home`, `pylint.lint.pylinter:MANAGER`; changed functions 0
- pylint-dev__pylint-4858: 3 keys (0 not in v2.3.2's): `pylint.checkers.similar:NodeNG`, `pylint.config:PYLINTRC`, `pylint.lint.pylinter:MANAGER`; changed functions 1
- pylint-dev__pylint-5136: 38 keys (3 not in v2.3.2's): `pylint.checkers.misc:ByIdManagedMessagesChecker._clear_by_id_managed_msgs`, `pylint.checkers.misc:ByIdManagedMessagesChecker._get_by_id_managed_msgs`, `pylint.checkers.misc:List`, `pylint.checkers.misc:ManagedMessage`, `pylint.config:PYLINTRC`, `pylint.lint.pylinter:MANAGER`; changed functions 11
- pylint-dev__pylint-5175: 5 keys (0 not in v2.3.2's): `pylint.config:PYLINTRC`, `pylint.extensions._check_docs_utils:GoogleDocstring.re_param_line`, `pylint.extensions._check_docs_utils:NumpyDocstring.re_param_line`, `pylint.extensions._check_docs_utils:SphinxDocstring.re_param_raw`, `pylint.lint.pylinter:MANAGER`; changed functions 1
- pylint-dev__pylint-5231: 6 keys (0 not in v2.3.2's): `pylint.config:PYLINTRC`, `pylint.extensions._check_docs_utils:NumpyDocstring.match_param_docs`, `pylint.extensions._check_docs_utils:NumpyDocstring.re_param_line`, `pylint.extensions._check_docs_utils:Set`, `pylint.extensions._check_docs_utils:Tuple`, `pylint.lint.pylinter:MANAGER`; changed functions 1
- pylint-dev__pylint-5613: 4 keys (0 not in v2.3.2's): `pylint.config:PYLINTRC`, `pylint.lint.pylinter:MANAGER`, `pylint:List`, `pylint:Optional`; changed functions 3
- pylint-dev__pylint-5730: 2 keys (0 not in v2.3.2's): `pylint.config:PYLINTRC`, `pylint.lint.pylinter:MANAGER`; changed functions 1
- pylint-dev__pylint-5839: 28 keys (4 not in v2.3.2's): `pylint.checkers.unsupported_version:UnsupportedVersionChecker.msgs`, `pylint.config:PYLINTRC`, `pylint.constants:DELETED_MESSAGES`, `pylint.constants:DELETED_MSGID_PREFIXES`, `pylint.constants:DeletedMessage`, `pylint.constants:DeletedMessage.__doc__`*; changed functions 0
- pylint-dev__pylint-5951: 8 keys (0 not in v2.3.2's): `pylint.config:PYLINTRC`, `pylint.lint.pylinter:MANAGER`, `pylint.pyreverse.main:DIRECTLY_SUPPORTED_FORMATS`, `pylint.pyreverse.main:OPTIONS`, `pylint.pyreverse.main:Run.options`, `pylint.pyreverse.main:check_if_graphviz_supports_format`; changed functions 4
- pylint-dev__pylint-6196: 8 keys (0 not in v2.3.2's): `pylint.checkers.utils:AstCallback`, `pylint.checkers.utils:BaseChecker`, `pylint.checkers.utils:Callable`, `pylint.checkers.utils:CheckerT`, `pylint.checkers.utils:only_required_for_messages`, `pylint.config.environment_variable:PYLINTRC`; changed functions 2


### 6a. `pylint.config:PYLINTRC` and `pylint.lint.pylinter:MANAGER`: why they differ on every change (user, 2026-12-05)

Read-only. Nothing stored was changed and no test was run. The work was selection on the stored maps, in scratch trees,
as a side job.

- Script: `research/v2/pylint_rc_probe.py`, with modes `values` and `count`.
- Data: `pylint_rc_values.json` and `pylint_rc_count.json` (this folder).
- Tool: v2.5.1 (6de5486), from the frozen worktree's src.

**Both values in each snapshot.** The pairs are B1b pylint-5136 (pylint 2.11) and -4492 (2.8). The tree is F with only
the `__all__` edit of `DUNDER_GAP.md` c. Both pairs agree:

| Value | Base snapshot (export of the package dirs) | Tree snapshot (the tree's root) |
|---|---|---|
| `pylint.config:PYLINTRC`: as fingerprinted | `None` (fingerprint e3597eb9c4fcef5d) | `'<root>/pylintrc'` (fingerprint d7a8ed964d0e1c1d) |
| `pylint.config:PYLINTRC`: as pylint computes it | `None` | `'/home/thnam/proviso-work/v2/b1b-pylint-dev__pylint/trees/dunder-gap/pylintrc'` |
| `pylint.lint.pylinter:MANAGER`: as fingerprinted | `<unknown>` | `<unknown>` |
| `pylint.lint.pylinter:MANAGER`: contents | `astroid.manager.AstroidManager`: `astroid_cache` 2 modules (`builtins`, `''`), 2 import hooks, `_mod_file_cache` empty, `always_load_extensions` False, `optimize_ast` False | identical, except the objects' addresses |

**What each value is.**

1. **PYLINTRC.** It is not the tree's location, not an environment variable and not object identity. It is a file that
   one snapshot can see and the other cannot.
   - At import, pylint (`config/find_default_config_files`) looks for `pylintrc` or `.pylintrc` in the current
     directory, then for the `PYLINTRC` environment variable, then for `~/.pylintrc`.
   - The tree snapshot runs with the current directory at the tree's root. The repository's own `pylintrc` is there,
     so PYLINTRC is that path. The snapshot already replaces the location by `<root>`, so the tree's location is not
     what differs.
   - The base snapshot runs in an export of the package directories only (`pylint/`). The repo-root `pylintrc`,
     `setup.cfg` and `tox.ini` are not exported, so PYLINTRC is `None`.
   - The snapshot's environment has only PATH, PYTHONPATH and HOME, so the `PYLINTRC` variable plays no part. There is
     no `~/.pylintrc`.
   - The value therefore differs on every pylint change, whatever the change touches.
   - From pylint 2.14 on, `pylint.config.environment_variable:PYLINTRC` holds the same value and differs the same way.
2. **MANAGER.** It is astroid's module manager. Its value is over the value budget (200,000), because `astroid_cache`
   holds the parsed `builtins` module. So both snapshots record it as `<unknown>`. The rule is that an unknown value
   always counts as changed. Apart from the stripped addresses, its contents are the same in both snapshots, so it is
   object identity at most, and the snapshot already ignores identity.

**Why the run-varying mechanism does not cover them.**

- That mechanism leaves out values that differ between repeated base snapshots, together with their patterns.
- PYLINTRC is `None` in every base snapshot, because every base run uses the same kind of export, so it never varies
  there. Its difference is systematic: base export against tree root. Repeating the base cannot show it.
- MANAGER is `<unknown>`. Unknown values are left out of the varying set and of the patterns by design, and always
  count as changed.

**How many instances these two alone push to the full suite or over half.**

Method:
- Candidates are every B1b pylint v2.5.1 row (25 of 40) and every B1 pylint v2.5.1 row scenario (5 pairs, S and F)
  where the import state changed and ValueRTS selected the full suite or over half the universe.
- ValueRTS v2.5.1 selects twice on the row's own map and tree: once as is, and once with the changed-value list
  stripped of these keys (`PYLINTRC`, `MANAGER`, and from 2.14 the `environment_variable` PYLINTRC). Nothing else
  changes.
- Both selections are cut to the row's universe.
- "Alone" means: over half with the keys, and half or under without them.

| | Rows | Over half or full only because of these keys | Over half without them too | Other |
|---|---|---|---|---|
| B1b pylint (v2.5.1 rows) | 25 candidates of 40 | **12**: 4339, 4421, 4516, 4551, 4604, 4661, 4858, 5175, 5231, 5613, 5730, 6357 | 9: 4330, 5201, 5595, 5839, 5951, 6059, 6196, 6358, 6528 | 4492: the whole-suite time rule (90% of test time), with or without the keys; 5136: same selection without them; 8898, 8929: the keys are not among their changed values |
| B1 pylint (v2.5.1 rows) | 5 pairs (10 scenarios) | **0** | — | none of the 5 has these keys among its changed values |

Each of the 12 B1b rows selected the whole universe. Without the keys they select these numbers of universe tests:

| Instance | Universe | With the keys | Without them |
|---|---|---|---|
| 4339 | 1,191 | 1,182 | 67 |
| 4421 | 1,207 | 1,198 | 16 |
| 4516 | 1,243 | 1,234 | 582 |
| 4551 | 1,281 | 1,272 | 42 |
| 4604 | 1,285 | 1,276 | 229 |
| 4661 | 1,308 | 1,299 | 131 |
| 4858 | 1,376 | 1,367 | 487 |
| 5175 | 1,226 | 1,220 | 237 |
| 5231 | 1,248 | 1,246 | 54 |
| 5613 | 1,012 | 1,010 | 9 |
| 5730 | 1,295 | 1,293 | 6 |
| 6357 | 1,383 | 1,381 | 652 |

Notes on the counts:
- 4516 and 6357 are close to half without the keys: 47% each.
- Of the 9 rows that stay over half without the keys, 6196, 6528, 6358, 6059 and 5839 are only just over: 52–56%.
- The probe's "with" selection is 2–9 tests short of the stored rows' full selection. These are the tests whose ids
  contain the tree's path (`TREE_PATH_IDS.md`): the probe ran in a scratch tree and did not rename them to the pair's
  tree. testmon's B1b pylint rerun (`TESTMON_DEACTIVATED.md`) fell short by the same count in each row (5136: 4,
  5175: 6, 5231: 2, 4339: 9) until those ids were renamed. The gap does not affect the with/without comparison.

**What links these keys to so many tests.** `tests/conftest.py` imports PYLINTRC (the "via `tests/conftest.py`:
PYLINTRC" links in the table above). Every test under that conftest uses a changed import-time value, so ValueRTS
selects it. This is the "testimports" cause of all 15 instances in section 6.

Read the 12 rows as follows: in them, v2.5.1's selection is an artefact of how the base snapshot is taken. The export
lacks the repository's root files. It is not a property of the change. ValueRTS stays safe there, but its B1b pylint
selection sizes overstate what the change requires. The tool is not changed (frozen).
