# ValueRTS's dunder blind spot (read-only, 2026-12-05)

User request, 2026-12-05. The tool is not changed. Nothing stored is changed, and no test was run: only selection on
the stored maps, in scratch trees. Side-lane rules applied.

- Script: `dunder_gap.py` (modes `scan`, `tests`, `links`).
- Data: `dunder_scan.json`, `dunder_links.json`, `dunder_tests.json`.
- Tool: ValueRTS v2.5.1 (6de5486), run from the frozen worktree's src.

## a. The rule, what is not compared, and the experiment

**The rule.** `importstate.py` line 601, in the module walk of `_snapshot_main`:

```python
if k.startswith("__") and k.endswith("__"): continue
```

Every module-level name that starts and ends with two underscores is skipped in every snapshotted module. Its value is
never fingerprinted, so a change to it is never a changed import-time value. Values that are computed from it at
import are still compared; for example, datasette's click command `cli` is built from `__version__`.

**What is not compared** (details in `heldout/DIAG_PACKAGING_R1.md`, "How wide the blind spot is"):

1. Module-level dunder names in every module (line 601).
   - Examples: `__version__`, `__all__`, `__author__`, `__license__`, a module's `__doc__`, `__path__`.
   - Also module-level `__getattr__` / `__dir__` as values. A change to their code is still a changed function when a
     test's record names it.
2. Whole modules outside the snapshot. The snapshot covers only files with recorded code (`impact.map_files`), so a
   module imported only before recording starts, or touched by no recorded code, has none of its values compared.
3. Class-level names in `IGNORED_CLASS_KEYS`: `__dict__`, `__weakref__`, `__doc__` (except DYNDOC), `__module__`,
   `__qualname__`, `__annotations__` and the other annotation and bookkeeping names, and `_abc_impl`.
4. Module attributes that are modules named `version` / `_version`, or generated modules from files outside the
   snapshot (`generated_module`).
5. Values of modules the base did not have (new files), by design.

**The experiment** (`DIAG_PACKAGING_R1.md` e, held-out packaging 56402fd89388):
- Setup:
  - a scratch tree at the parent;
  - a committed test `assert packaging.__version__ == "26.4"`, recorded on its own and merged into a copy of the pair's
    map, with the map's base moved to that commit;
  - then the commit's change to `src/packaging/__init__.py`.
- Result:
  - the test fails;
  - ValueRTS v2.5.1 selects 0 tests: no changed functions, no changed import-time values, no agent tests. **The
    failing test is missed.**
  - The traditional mode selects every test.

## b. Pairs that change a module-level dunder value

**Method:**
- Every `ok` pair of B1 (532), B1b (271) and the held-out result rows (networkx's 6; the other held-out projects have
  no result rows yet), 809 in all.
- The change is the pair's source change: the B1 commit's non-test `.py` files; for B1b, the reference fix reversed on F.
- A pair counts when a module-level statement binding or mutating a dunder name differs, compared on the AST. That
  includes statements inside module-level `if` / `try` / `with`, augmented assignments, `__all__.extend` / `append`,
  and module-level `def __getattr__`. Comment-only edits do not count.

**25 of 809 pairs** change a module-level dunder value:

| Name | Pairs | Where |
|---|---|---|
| `__version__` | 9 | B1 datasette 3, seaborn 3, loguru 1, pygments 1, sqlalchemy 1 |
| `__all__` | 16 | B1 dask 2, pygments 2, sphinx 3, xarray 1; B1b xarray 4, pylint 4 |
| other dunders | 0 | — |

The held-out networkx has none.

**13 of them have failing tests** (5 B1, 8 B1b). The other 12 have none (no miss possible). ValueRTS v2.5.1 selected
every failing test (stored v2.5.1 rows, confirmed by the selection rerun) **except one**:
`tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs` in sphinx dcfaa98e8072 and
1156555fcc63. That is the order-dependent test of `MISS_DIAGNOSIS_SPHINX.md`. Every tool missed it, it passes only
after an earlier test file, and it is unrelated to `__all__`.

**Links.**
- **"changed function"**: a changed function is in the test's own record or its fixtures' records.
- **"several links"**: no single rule turned off (`PROVISO_OFF` part, or the traditional mode) drops the test, and no
  changed function is in its record. It is reached by changed import-time values and test-side names through more
  than one rule.
- **"file entry"**: a failing test file that did not collect. Its tests are selected.

| Pair | Dunder change | Failing (scenario) | Selected | Link |
|---|---|---|---|---|
| B1 pygments 4a8a7b2c28b4 | `__all__` in a new file `pygments/styles/night_owl.py` | 1 (S), same 1 (F) | 1 | several links (3 changed import-time values) |
| B1 seaborn d00a27df7501 | `seaborn/__init__.py` `__version__` | 2 (S), 2 (F) | all | S: 1 changed function, 1 file entry (`tests/_core/test_properties.py`); F: 2 changed function |
| B1 sphinx de745a9eaa2c | `sphinx/ext/autodoc/__init__.py` `__all__` | 185 (S) | all | 184 changed function (183 also through fixtures), 1 file entry |
| B1 sphinx dcfaa98e8072 | same file `__all__` | 2 (S) | 1 | 1 file entry; the other is the order-dependent miss above |
| B1 sphinx 1156555fcc63 | same file `__all__` | 105 (S) | 104 | 103 changed function, 1 file entry; the order-dependent miss |
| B1b xarray-5365 | `xarray/__init__.py` `__all__` | 14 (R) | all | 14 changed function |
| B1b xarray-6971 | `__all__` of `xarray/indexes/__init__.py`, which R deletes | 9 (R) | all | 9 changed function (2 also through fixtures) |
| B1b xarray-5233 | `xarray/__init__.py` `__all__` | 71 (R) | all | 17 changed function, 49 several links, 5 file entries |
| B1b xarray-3733 | `xarray/__init__.py` `__all__` | 1 (R) | all | 1 file entry (`test_duck_array_ops.py`) |
| B1b pylint-5136 | `pylint/message/__init__.py` `__all__` | 1 (R) | all | several links |
| B1b pylint-4492 | `pylint/reporters/__init__.py` `__all__` | 1 (R) | all | whole suite ("your edited functions run in 90% of the test time") |
| B1b pylint-8898 | `pylint/utils/__init__.py` `__all__` | 2 (R) | all | 2 changed function |
| B1b pylint-8929 | `pylint/reporters/__init__.py` `__all__` | 3 (R) | all | 1 changed function, 2 file entries |

The changed `__all__` or `__version__` itself never appears among a pair's changed import-time values (line 601). In
no pair is it the link.

## c. Would the dunder change alone have been missed?

For each of the 13 pairs, a second scratch tree has **only** the statements binding the changed dunder names changed,
and every other change left out. ValueRTS v2.5.1 then selects on the same stored map. The tree is the parent with the
dunder statements of the commit (B1), or F with the dunder statements of the base (B1b). The diff each time is the
`__all__` entries or the version string only (`dunder_links.json`, `dunder_only_diff`).

- **Not separable (2 pairs):** pygments 4a8a7b2c28b4 (`__all__` is in a file the commit adds) and xarray-6971 (R
  deletes the file).
- **Dunder-only selects 0 tests (7 pairs):** seaborn d00a27df7501, sphinx ×3, xarray-5365, -5233 and -3733. Every
  failing test of these pairs that ValueRTS selected was **selected only thanks to the other changes in the same
  commit**:
  - seaborn 2 (S) and 2 (F);
  - sphinx 184 + 1 + 104;
  - xarray 14 + 71 + 1.
- **pylint-8898 and -8929:** dunder-only selects 24 and 23 tests, with no changed function and no changed import-time
  value. Which rule selects them was not looked into.
  - 8898: both failing tests are not among them.
  - 8929: 1 of 3 is (the file entry `tests/test_self.py`); the other 2 are selected only thanks to the other changes.
- **pylint-5136 and -4492:** dunder-only selects 1,338 and 1,364 tests, including the failing one. They are selected
  through two changed import-time values that are not the dunder: `pylint.config:PYLINTRC` and
  `pylint.lint.pylinter:MANAGER`. These two values differ between the base snapshot and the tree even though only
  `__all__` was edited. Why was not looked into; probably the values depend on where the code is imported from. So
  these two would have been "selected" without the dunder being seen.

**So: 383 failing tests in 9 pairs were selected only thanks to another changed value** (seaborn 2 S + 2 F; sphinx 289;
xarray 86; pylint 4). Had the dunder change been the whole commit, ValueRTS would have selected none of them, or only
tests unrelated to the change (pylint).

Whether any of those failures would occur with the dunder change alone cannot be told without running tests, which
this report does not do. Nothing points that way:
- None of the failing tests' files names the changed dunder or uses `import *`.
- The one exception: sphinx's `test_ext_autodoc_events.py` and `test_ext_autosummary.py` name `__all__`. That is the
  `__all__` of the test-root modules they document (autodoc honours a documented module's `__all__`), not
  `sphinx.ext.autodoc.__all__`.

So in these 25 pairs the dunder change never caused a miss. The blind spot shows only when a test reads the dunder
itself, as in experiment a.

## d. Tests that name `__version__` or `__all__`

The figures are test functions whose source names the name / test files that name it anywhere. They are counted at
each repository's HEAD (B1b: the SWE repository checkout). The test-file pattern is the same as the harness's: `tests/`,
`testing/`, `test_*.py`, `*_test.py`, `conftest.py`.

| Project | Test functions | `__version__` | `__all__` |
|---|---|---|---|
| B1 dask | 4,066 | 10 / 16 | 2 / 2 |
| B1 datasette | 1,932 | 7 / 7 | 0 / 0 |
| B1 loguru | 766 | 0 / 0 | 0 / 0 |
| B1 pvlib | 1,003 | 1 / 2 | 0 / 0 |
| B1 pygments | 294 | 0 / 1 | 0 / 0 |
| B1 pylint | 1,255 | 0 / 6 | 2 / 18 |
| B1 seaborn | 1,599 | 1 / 1 | 0 / 0 |
| B1 sphinx | 1,566 | 3 / 5 | 7 / 14 |
| B1 sqlalchemy | 13,357 | 15 / 8 | 1 / 12 |
| B1 sqlglot | 1,707 | 0 / 0 | 0 / 0 |
| B1 sympy | 13,460 | 12 / 8 | 0 / 1 |
| B1 xarray | 4,196 | 7 / 10 | 0 / 3 |
| B1b mwaskom__seaborn | 1,599 | 1 / 1 | 0 / 0 |
| B1b pallets__flask | 405 | 0 / 0 | 0 / 0 |
| B1b pydata__xarray | 4,196 | 7 / 10 | 0 / 3 |
| B1b pylint-dev__pylint | 1,255 | 0 / 6 | 2 / 18 |
| B1b pytest-dev__pytest | 3,590 | 10 / 6 | 1 / 1 |
| B1b sphinx-doc__sphinx | 1,566 | 3 / 5 | 7 / 14 |
| held-out networkx | 4,522 | 3 / 2 | 1 / 1 |
| held-out boto3 | 562 | 2 / 2 | 0 / 0 |
| held-out packaging | 1,560 | 0 / 0 | 0 / 0 |
| held-out urllib3 | 865 | 0 / 0 | 0 / 0 |
| held-out s3transfer | 637 | 0 / 0 | 0 / 0 |
| held-out fsspec | 1,286 | 2 / 4 | 0 / 0 |

- Naming a name is not reading the package's own dunder. Many hits are other objects' `__version__` (numpy, a
  dependency) or test fixtures' `__all__`. These are upper bounds.
- A file can name the dunder outside test functions, which is why the file count can exceed the function count.
- B1b sympy__sympy also has a work folder but no B1b rows; it is left out.
- Held-out packaging has none: the experiment in a used a test written for the purpose.

## Limits

- The held-out projects are scanned only where result rows exist (networkx). The scan can be re-run when the lane
  ends: `dunder_gap.py scan`, then `links`.
- (c) is about selection only. It shows what ValueRTS would select for the dunder edit alone, not whether that edit
  alone would break the tests.
