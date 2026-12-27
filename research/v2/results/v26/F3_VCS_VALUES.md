# F3 and values derived from version control (user, 2026-12-18)

Read-only study; no tool code changed. Code read: `src/dc_engine/importstate.py` (base_snapshot, snapshot, diff) and
`src/dc_engine/impact.py` (_import_state_effect, readers_of) at the v26-round head 72496f9be0. Experiments:
`research/v2/f3real.py` (c6f4f726, run by `lanes/f3real.sh` 0b6f65b8), results in
`<PROVISO_WORK>/v26eval/f3real.jsonl`; dask versions in an export and a clone measured by hand (below).

## a. How the trees are built, and what the version values are in them

- **Track C's tree**: `git clone --shared --no-checkout` of the project's repository, `git checkout -f P` (pipeline.make_tree,
  b1.to_parent). Scenario S writes the commit's non-test files over P (HEAD stays at P, the tree is dirty); scenario F
  puts the whole commit on P (NameRTS's put_current). The tree has a `.git`.
- **The base snapshot** (importstate.base_snapshot): `git archive <map commit> <package dirs>` into three temporary
  folders (no `.git`), plus, for the run-varying check, a sparse `git clone --shared` checkout of the same commit (a
  `.git`). The first export is the base; the others are samples. A key whose value differs between samples is compared
  only where the samples agree (its "pattern").
- **The working tree** is snapshotted in place (with its `.git`).
- **dask** (`dask/__init__.py`: versioneer's `get_versions()`; `dask/_version.py` is tracked; no `.gitattributes`, so
  `git archive` does not expand its keywords). Measured at 46dcabb0ee (parent of 7751beb218):

  | Where | `__version__` | `__git_revision__` |
  |---|---|---|
  | export (base) | `0+unknown` | `None` |
  | clone at P | `2025.7.0+1.g46dcabb0e` | `46dcabb0ee…` |
  | clone at P with the commit's files (S) | `2025.7.0+1.g46dcabb0e.dirty` | `46dcabb0ee…` |

- **Why `__git_revision__` counts as changed and `__version__` does not**: both differ between the export samples and the
  git sample, so both are run-varying. `__version__` is a string in every sample, its pattern is "a string", and the
  working tree's string fits it: covered, not compared. `__git_revision__` is `None` in the exports and a string in the git
  sample; no pattern spans both, so the key has none and every working-tree value counts as changed.
- **Why it shows in 20 dask pairs and not the other 30**: the import-time snapshot is taken only when a change edits
  module-level or class-level statements (or a function that runs at import) and the edited functions do not already
  reach the early full-suite share. In the 20 pairs where it was taken, `dask:__git_revision__` is flagged in every one
  (both scenarios); in the other 30 no snapshot was taken. Its readers by name: none (only its own assignment in
  `dask/__init__.py`), so it adds **no test** in any of the 20 pairs: F3's selection equals off's in 19 of them, and in
  7751beb218 the 7,280 added tests come from `dask.dataframe.utils:__annotations__` (the commit adds the annotated
  module-level `_simple_fake_mapping: dict[str, Any]`), whose readers by name are the functions of `dask/_task_spec.py`
  that read `__annotations__` of other objects, and their callers.

## b. An ordinary developer checkout

A real clone (`git clone --no-local`, own objects), the pair's own map (recorded at P). State 1: HEAD at P with the
commit's non-test files written (uncommitted work). State 2: `git checkout` of the commit (HEAD at C, test files too).
Every switch off, then F3, cold caches each time.

| Project, pair | Change | State | Selected, off → F3 | Dunders F3 flags | Run-varying (not compared) | Versions in the tree |
|---|---|---|---|---|---|---|
| dask 035e05a330e7 | one function body | uncommitted | 51 → 51 | none (no snapshot) | – | `2025.7.0+4.g9f2d9046a.dirty` |
| | | committed | 52 → 52 | none (no snapshot) | – | `2025.7.0+5.g035e05a33` |
| dask 14f5a90e5628 | class body + functions | uncommitted | 137 → 137 | `__git_revision__` | `__version__` (2 modules) | `2025.3.0+24.g0194ef495.dirty` |
| | | committed | 137 → 137 | `__git_revision__` | `__version__` (2 modules) | `2025.3.0+25.g14f5a90e5` |
| sphinx 245dea0911d5 | methods added to a class | uncommitted | 457 → 457 | none | `__display_version__` (7 modules) | `8.3.0+/e3175f447` |
| | | committed | 458 → 458 | none | `__display_version__` (7 modules) | `8.3.0+/245dea091` |
| sphinx ad3f3cc062ed | module- and class-level | uncommitted | 799 → 799 | `__annotations__` (sphinx.util.typing) | `__display_version__` (7 modules) | `8.3.0+/8923f0867` |
| | | committed | 803 → 803 | `__annotations__` (sphinx.util.typing) | `__display_version__` (7 modules) | `8.3.0+/ad3f3cc06` |

(Committed selects 1 to 4 tests more than uncommitted in both settings: the commit's own test edits.)

**F3 does not select on every commit in a real checkout.** A change to function bodies takes no import-time snapshot, so
F3 compares nothing. When the snapshot is taken, dask's `__git_revision__` is flagged in both states, every time, but
nothing reads it, so the selection is off's. Values that are strings on both sides (dask's `__version__`, sphinx's
`__display_version__`, which appends `git rev-parse --short HEAD`) are caught by the run-varying check.

**Which B1 projects compute a version from git at import time**: dask (versioneer runs `git` for `__version__` and
`__git_revision__`) and sphinx (`__display_version__ += '+/' + git rev-parse --short HEAD` while `_in_development`).
The others: a literal string in a tracked file (datasette, loguru, pygments, pylint, seaborn, sphinx's `__version__`,
sqlalchemy, sympy); the installed distribution's metadata (pvlib, xarray: fixed when installed, not per commit); a file
setuptools_scm writes at install (sqlglot's `_version.py`, untracked, which F3 already leaves out).

## c. The four sqlalchemy pairs (F3 about 100 → 5,900 tests)

All four (3e4da2348053, 7b95e267c867, 8b3f58444cfc, a4ceb755ab60), and a fifth with a smaller increase (e8d9f495b637), are
the commits "Version 2.1.n placeholder": each edits the tracked line `__version__ = "2.1.n"` in
`lib/sqlalchemy/__init__.py` (2.1.3→2.1.4, 2.1.5→2.1.6, 2.1.4→2.1.5, 2.1.6→2.1.7). The changed dunder is
`sqlalchemy:__version__`, a real change. The 5,900 tests come from how F3 finds a changed module value's readers: **by
name**. Every function that names `__version__` is a reader, and its callers too: the dialects'
`_dbapi_version` (`getattr(dbapi, "__version__", None)` in the mssql, mysql, postgresql and sqlite drivers),
`engine/interfaces.py`'s `dbapi.__version__`, which read the database driver's version, not sqlalchemy's, and run in
the tests that create an engine (test/sql/test_types.py 3,135, test/dialect/postgresql/test_types.py 687, ...). The
one place that reads sqlalchemy's own value at import, `exc._version_token = "".join(__version__.split(".")[0:2])`,
gives "21" before and after. The same name match makes dask 7751beb218's `__annotations__` select 7,280 tests (a).

## d. Every dunder F3 found changed in B1 (Track C's F3 records, `dunder_keys`)

1,216 scenario rows; 104 with a changed dunder. A pair counts once whatever its scenarios; "rows with an increase": F3
selects more than off in that scenario row.

| Dunder | Pairs | Scenario rows | Pairs by project | Rows with an increase |
|---|---|---|---|---|
| `__git_revision__` | 20 | 40 | dask 20 | 2 (both 7751beb218, from its `__annotations__`) |
| `__version__` | 13 | 26 | datasette 3, loguru 1, pygments 1, seaborn 3, sqlalchemy 5 | 24 |
| `__annotations__` | 9 | 18 | dask 1, pylint 1, sphinx 4, sqlglot 1, sympy 2 | 12 |
| `__all__` | 7 | 14 | pygments 1, sphinx 3, xarray 3 | 11 |
| `__doc__` | 5 | 10 | datasette 1, loguru 3, pvlib 1 | 2 |
| `__version_info__` | 3 | 6 | datasette 3 | 6 |

Every `__version__` and `__version_info__` pair is a pair whose own diff edits a tracked `__version__` assignment
(results/v26/f3_version.json: F3 count = diff count in every project).
