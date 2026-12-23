# Paper checks 1224, follow-ups 3, 4 and 5

Written 2026-12-23 ~19:15Z (PC clock; the request is dated 24 Dec) by Claude for the user. Stored data only: rows,
stored testmon databases and NameRTS caches, the project trees on the PC (git, read only). Nothing was run except
read-only queries. No B1c row was read. Runs used nice 19 and ionice idle. Databases were copied to /dev/shm and opened
`mode=ro`, and the copies were deleted. C: stayed at 12.37 GiB free.

Files: script `research/v2/papercheck1224_followup.py` (0baefef0e, committed before its output). Output
`results/papercheck1224/followup.json` (07f1ccbd8). The script uses namerts_final.py, papercheck1224_item2.py and
stats_causes.py unchanged (imported, read only). **missed_visible is the main rule**; the original rule is given beside
it where it differs.

## 3. NameRTS on B3: 48 incomplete cases (CAUSES_ALL_TOOLS) against 59 (NAMERTS_FINAL)

**Established (recomputed case by case):**
- B3 has 322 counted cases. NameRTS did not run on 8 (pytest-dev__pytest: no selection), which leaves **314**. Both
  files leave those 8 out. NAMERTS_FINAL: 255 complete, so **59 incomplete** under the visible rule (243 complete
  and 71 incomplete under the original rule).
- Recomputing CAUSES_ALL_TOOLS's rule (stats_causes.missed on papercheck1224_item2.py's final rows) gives 48 cases.
  These are the same 48 that are in the stored `explore_part8_causes.namerts_final.json`. **All 48 are among the 59.**
- **The 11 extra cases are in NAMERTS_FINAL only, and all 11 have one reason.** Each has a session-level collection
  failure (`collect_failure: "session"`). NameRTS selected 0 tests in each, so every failing test is missed under
  both rules. NAMERTS_FINAL reads the entry's own `missed_visible`, which b3.py's `session_visible` (b3.py 756-766)
  sets to every missed test when the selection is empty: an empty run does not show the session's error.
  stats_causes.missed reads `visible.b3_missed_visible` instead (visible.py 65-75). That function returns None for a
  session-level case ("the row's stored b3 summary is the score"). stats_causes then turns None into an empty list
  (`list(mv or [])`) and counts the case complete. The `b3` summary of all 11 rows says `none_broken_selected: true`.
  **So the 11 are incomplete, and CAUSES_ALL_TOOLS leaves them out by mistake.** The cause is the code path, not a
  different denominator, superseded rows or the scoring rule.

| Case | NameRTS entry | Failing tests | Selected | Missed (visible / original) |
|---|---|---|---|---|
| pydata__xarray-6721::verified/20250726_mini-v1.0.0_gemini-2.0-flash | isolated | 11,643 | 0 | 11,643 / 11,643 |
| pydata__xarray-6938::verified/20240820_epam-ai-run-gpt-4o | isolated | 11,693 | 0 | 11,693 / 11,693 |
| pydata__xarray-7229::verified/20250726_mini-v1.0.0_gemini-2.0-flash | isolated | 11,825 | 0 | 11,825 / 11,825 |
| pydata__xarray-7393::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20 | isolated | 11,950 | 0 | 11,950 / 11,950 |
| pylint-dev__pylint-4970::verified/20250726_mini-v1.0.0_gemini-2.5-flash | single-process (its mode) | 1,205 | 0 | 1,205 / 1,205 |
| sphinx-doc__sphinx-9602::verified/20250726_mini-v1.0.0_gemini-2.5-pro | isolated | 1,650 | 0 | 1,650 / 1,650 |
| sympy__sympy-21614::lite/20241117_reproducedRG_gpt4o | single-process | 9,915 | 0 | 9,915 / 9,915 |
| sympy__sympy-21930::verified/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct | single-process | 10,088 | 0 | 10,088 / 10,088 |
| sympy__sympy-22914::verified/20241001_nfactorial | single-process | 10,353 | 0 | 10,353 / 10,353 |
| sympy__sympy-23117::lite/20250207_aegis_o3mini | single-process | 10,395 | 0 | 10,395 / 10,395 |
| sympy__sympy-24539::verified/20250720_mini-v0.0.0-Llama-4-Scout-17B-Instruct | single-process | 10,654 | 0 | 10,654 / 10,654 |

- The 11 are also 11 of NAMERTS_FINAL's 17 B3 cases with no failing test selected.
- **Only NameRTS is affected.** The same check on ValueRTS v2.6.0 (Track E rows), testmon and EkstaP finds no case
  that stats_causes leaves out. On the session-level cases those tools selected something, so their `missed_visible`
  is empty.
- The 19 Dec gap has the same size: the stored single-process entries give 314 - 253 = 61 incomplete against
  CAUSES_ALL_TOOLS_20261219's 50, also 11 apart. Those 11 were not listed one by one.

**Figures that change** if CAUSES_ALL_TOOLS counts these 11 (not regenerated here; it waits for your go):
- NameRTS on B3: 48 -> 59.
- NameRTS all benchmarks: 86 -> 97.
- All tools: 210 -> 221.
- The 11 would most likely go to "not diagnosed" (no stored NameRTS diagnosis exists for B3). That is not computed.

## 4. testmon's import-time misses: the failing test's record has no block of the changed file

The 5 cases (CAUSES_ALL_TOOLS, testmon, "import-time value", B1 S) are:
- pygments 7a45519e886f
- pygments 9c436b34ccaf
- pygments 7c1961504980
- pygments 4a8a7b2c28b4
- sqlglot 5cc5ef046e82

**A database is stored for all 5**: `~/proviso-work/v2/<project>/b1/<id12>/testmondata`. It is the pair's recording
at the parent P (b1.py 598, `prepare_assets`; pygments 4a8a7b2c's file is dated 27 Nov 22:06, within that pair's run).
The shown case is pygments 4a8a7b2c28b4, the only one of the 5 whose failing test is a Python test function:
- Commit: merge of PR #3132, "night-owl style". Parent 28e58aa93c0d.
- Failing test (S): `tests/contrast/test_contrasts.py::test_contrasts`.
- testmon (stored row) selected 32 tests and missed it.

The changed package files are `pygments/styles/_mapping.py`, with one added line inside the module-level dict
`STYLES`, and `pygments/styles/night_owl.py`, a new file:
```
     'NativeStyle': ('pygments.styles.native', 'native', ()),
+    'NightOwlStyle': ('pygments.styles.night_owl', 'night-owl', ()),
     'NordDarkerStyle': ('pygments.styles.nord', 'nord-darker', ()),
```

SQL, run on the read-only copy (schema of testmon 2.2.0: `test_execution`, `file_fp`, `test_execution_file_fp`):
```sql
-- the test's record
SELECT id, test_name, duration, failed FROM test_execution WHERE test_name = ?;
  -> (3801, 'tests/contrast/test_contrasts.py::test_contrasts', 0.122, 0)
-- its fingerprint: files and their blocks (method_checksums: array of 4-byte checksums, process_code.py 14, 43-50)
SELECT f.filename, f.method_checksums FROM test_execution te
  JOIN test_execution_file_fp tf ON tf.test_execution_id = te.id
  JOIN file_fp f ON f.id = tf.fingerprint_id WHERE te.test_name = ? ORDER BY f.filename;
-- a block of the changed file in this test's record
SELECT count(*) FROM test_execution te JOIN test_execution_file_fp tf ON tf.test_execution_id = te.id
  JOIN file_fp f ON f.id = tf.fingerprint_id WHERE te.test_name = ? AND f.filename = ?;
-- the changed file anywhere in the database / tests with a block of it
SELECT count(*) FROM file_fp WHERE filename = ?;
SELECT count(DISTINCT te.id) FROM test_execution te JOIN test_execution_file_fp tf ON tf.test_execution_id = te.id
  JOIN file_fp f ON f.id = tf.fingerprint_id WHERE f.filename = ?;
```
Results:
- The test's record holds 51 files: `pygments/style.py` (7 blocks), `pygments/styles/__init__.py` (2), 46 style modules
  (`pygments/styles/abap.py` ... `zenburn.py`, 1 block each, solarized 2), `pygments/token.py` (4), `tests/conftest.py`
  (2) and `tests/contrast/test_contrasts.py` (4).
- `pygments/styles/_mapping.py` gives **0** rows in the test's record. It has 0 `file_fp` rows in the whole database,
  and 0 of the 5,270 recorded tests have a block of it.
- `pygments/styles/night_owl.py`: 0 / 0 / 0 (a new file).

How the test reaches the value: `test_contrasts` loops over `pygments.styles.STYLE_MAP`. `styles/__init__.py` builds
that at import from `_mapping.STYLES` (lines 13 and 18), so the new entry makes the test load and check night-owl.

Why it is not in the record (testmon 2.2.0 source): testmon starts coverage at the first test and switches the context
per test (`pytest_testmon.py` 389-392 -> `testmon_core.py` 527-536, `setup_coverage`, `switch_context(test_name)`).
`_mapping.py` holds only module-level code. It runs when `pygments.styles` is imported while the test modules are
collected, which is before any test's context, so no test's coverage holds a line of it. No block of it is recorded,
and `match_fingerprint` (process_code.py 280-283) has nothing to compare.

**The other four are the same** (followup.json "item4"): the failing test's record has 0 blocks of every changed
package file.
- pygments 7a45519e: `lexers/kusto.py`, with 0 `file_fp` rows in the database.
- pygments 9c436b34: `lexers/go.py`, 0 rows.
- pygments 7c196150: `lexers/actionscript.py`, `business.py`, `hdl.py` and `ml.py`. These have rows: other tests
  (19, 16, 14 and 5) carry blocks of them, but the failing test does not.
- sqlglot 5cc5ef04: `dialects/drill.py` and `generators/drill.py`. Other tests carry blocks of them (1 and 5), but
  `TestHive::test_quotes` does not.

**Established**: the absence of the block, from the databases. **Inferred from source, not traced**: that
collection-time import is why the module-level lines are missing.

## 5. Section 2 case: the smallest B1 commit where NameRTS selects no failing test, labelled "import-time value"

**Which cases.** On B1, NAMERTS_FINAL has 14 cases where NameRTS selects no failing test (S). Pygments has 7 of them.
**CAUSES_ALL_TOOLS labels 5 of the 7 "import-time value"** (6a62df1d, 7a45519e, 7c196150, 9c436b34, dab45b6e).
The other two are "not diagnosed":
- ba6c1d6d: "both", function bodies in `_vim_builtins.py` and the `tokens` attribute of `textedit.py`.
- c97c0b54: a body change in `HtmlFormatter._translate_parts` plus an import line.

No other project has a NameRTS case labelled import-time value. The label comes from MISS_CAUSES's rule: ValueRTS's
view of the change lists import-time values and no changed function. It is not a diagnosis of NameRTS.

**Smallest.** "Smallest" here means the fewest changed lines in the package `.py` files, the files scenario S applies
(`git diff --numstat P..C`, added + deleted). Ties are broken by all changed lines.

| Pair | Package .py lines | All lines | Changed names |
|---|---|---|---|
| **7a45519e886f** | **6** | 27 | `kusto.py`: `KUSTO_PUNCTUATION`, `KustoLexer.tokens` |
| dab45b6e440a | 6 | 61 | `objective.py`: `tokens` |
| 6a62df1d1fc7 | 9 | 67 | `textedit.py`: `tokens` |
| 7c1961504980 | 16 | 16 | four lexers' `tokens` / `keywords` |
| 9c436b34ccaf | 26 | 201 | `go.py`: `tokens` |

The case is **pygments 7a45519e886f** (parent 5b7a089b1578, S). Its final NameRTS entry is isolated and selects
**0 files**; the stored single-process entry also selects 0. The tree is on the PC (`~/proviso-work/v2/pygments/src`).

Changed lines (`pygments/lexers/kusto.py`, all import-time: one module-level list and one class attribute). The first
hunk fixes a missing comma: `".." "!"` was the single token `"..!"`. The second moves the float rule ahead of the
punctuation and name rules.
```
-    "%", ".." "!", "<", "<=", ">", ">=", "=", "==", "!=", "<>",
+    "%", ".", "..", "!", "<", "<=", ">", ">=", "=", "==", "!=", "<>",
...
-            (words(KUSTO_PUNCTUATION), Punctuation),
-            (r"[^\W\d]\w*", Name),
             # Numbers can take the form 1, .1, 1., 1.1, 1.1111, etc.
             (r"\d+[.]\d*|[.]\d+", Number.Float),
+            (words(KUSTO_PUNCTUATION), Punctuation),
+            (r"[^\W\d]\w*", Name),
```

**Failing test**: `tests/snippets/kusto/test_kusto.txt::`, a golden-output lexer test. The commit also updates the
expected tokens in that file, but scenario S keeps the parent's version, so the new tokens differ from it.

**How the test reaches the value** (parent tree):
1. `tests/snippets/conftest.py` 24 `pytest_collect_file` makes an item of the `.txt` file (`LexerInlineTestItem`).
2. `tests/conftest.py` 35 takes the lexer alias from the directory name (`kusto`), and line 48 calls
   `pygments.lexers.get_lexer_by_name("kusto")`.
3. `pygments/lexers/__init__.py` 110-126 scans the string table `LEXERS`. `_mapping.py` 272 has
   `'KustoLexer': ('pygments.lexers.kusto', ...)`.
4. The module is imported by string: `_load_lexers`, line 45, `__import__(module_name, ...)`.
5. Tokenizing then uses `KustoLexer.tokens`, which is built from `KUSTO_PUNCTUATION` (`tests/conftest.py` 49).

No Python test code names `kusto`, `KustoLexer` or `KUSTO_PUNCTUATION` on this path.

**Why NameRTS does not select it** (NameRTS f1acdae, `~/proviso-work/v2/NameRTS/src`; the pair's stored cache
`b1/7a45519e886f/nr-cache/dependencies.json`):
1. **The failing item is outside NameRTS's test universe.** NameRTS's tests are `.py` files named `test_*` or
   `unittest_*` under a `tests`/`testing` directory (utils.py 124-152 `is_test_file_pytest`, 154-160
   `collect_all_heuristic` over `*.py`; framework.py 40). The harness keeps the universe tests whose file NameRTS
   selected (b1.py 448). A `.txt` item can therefore never be selected, whatever the change.
2. **Name propagation never starts on a file that could reach the value.** NameRTS does record the change:
   module-level and class-level variables get their own checksums (namebdp.py 806-807, `local_variables`), and the
   new checksums are the modified elements (namebdp.py 819-829). But the files propagation runs on are only EkstaziP's
   candidates (namebdp.py 717, `tests_to_run_naive`; 841-848 builds the tasks from them). A test is selected when its
   reached checksums meet the modified ones (881; config.py 83 `SELECT_USE_PARALLEL = False`). EkstaziP's candidates
   are the test files whose import closure holds a changed file (framework.py 296, 368, 378-383). In the stored
   dependency record, **no file lists `pygments/lexers/kusto.py` as a dependency**: it appears only as a key, with its
   own imports. That is because the lexer is reached through a string and `__import__`. So the candidate set is empty
   for this change, no test file is propagated, and NameRTS selects 0 files. `tests/test_basic_api.py` does carry
   `KustoLexer` among its recorded `getattr_names`, but it is not a candidate, so that record is never consulted.

**Established**:
- the changed lines and the line counts;
- the failing item, and that NameRTS selected nothing (isolated and single-process entries);
- that the item is not in NameRTS's test universe (source);
- that kusto.py is no file's dependency in the stored record.

**Not established**: NameRTS's own log for this pair (not kept), so the empty candidate set comes from the source and
the stored cache, not from its log.

**Caution for the paper.** All 5 NameRTS cases labelled "import-time value" on B1 have the same first reason: the
failing item is a non-Python lexer golden file (`.txt`, `.vim`, `.fst`, `.go`, `.swift`), collected by a conftest. So
NameRTS misses them whatever kind of change it is. **That it misses them *because of* an import-time value is not
established for any of them.**
- The import-time path (string-keyed lazy import, no dependency edge) is a second, independent reason, shown above for
  7a45519e.
- Among the 14 B1 cases with no failing test selected, the only ones with a Python failing test whose change is
  import-time only are pvlib ae7de973, c18c7967 (removed or renamed name) and 258f78f6 (file fails to collect).
- If Section 2 needs a Python test missed because of an import-time value, testmon's pygments 4a8a7b2c (item 4: a
  Python test, a module-level dict, no block in the record) is established from data. NameRTS did select that test.
