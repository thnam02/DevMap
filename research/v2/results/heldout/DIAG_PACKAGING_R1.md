# Packaging pair rank 1 (8fb1b46edad1): ValueRTS selects 0, its traditional mode all (read-only diagnosis, 2026-12-05)

Pair: parent 19a13d0652ab, commit 8fb1b46edad1 ("Bump for development", 2026-11-23). Check-mode row in
`results/heldout/check/b1/packaging/rows.w0.jsonl` (side lane, Proviso v2.5.1 6de5486). Read-only: the selections and
their reasons were recomputed from the pair's saved map on a scratch tree (`heldout/check/packaging/trees/diag-r1`), and
two probes ran on a scratch tree (`trees/probe-tm`); nothing in the pair's folder or in the row was changed. The tool
is not changed.

## What the commit changes

`CHANGELOG.rst` (5 lines added) and one line of `src/packaging/__init__.py`, module-level code outside any function:
`__version__ = "26.4"` -> `__version__ = "26.5.dev0"`. No test reads `__version__` (`git grep __version__ -- tests` at
the parent: no file).

## What ValueRTS v2.5.1 reports (scenario S, recomputed)

- changed files: `src/packaging/__init__.py`; changed functions: none; changed import-time values: none
  (`import_state_changed` empty, `import_state_n` 0); selected: 0 of 64,206.
- Why no test links to the change: the map (64,206 tests) names `src/packaging/__init__.py` nowhere: in no test's
  record, no fixture's, and not in `__global__` (code that runs at import). Its import-time snapshot covers the map's 21
  package files, so `__init__.py`'s values (`__version__`) are not compared, and the change is not seen as a changed
  value.
- Why the map does not name it: pytest itself imports the package under test before any test runs. packaging's
  `pyproject.toml` sets `minversion = "6.2"`; pytest checks it at start-up with `from packaging.version import Version`
  (`_pytest/config/__init__.py`, line 1627), and with the tree's `src` first on PYTHONPATH that is the pair tree's own
  `packaging/__init__.py` and `packaging/version.py` (`-X importtime` on a collect-only run: `packaging`, then
  `packaging.version`, imported right after pytest reads the config, before the plugins and any test module). The
  module body of `__init__.py` (only assignments, no functions) therefore runs once, before recording, and never again.
  (`version.py` is in the map through the functions tests call.)

## What the traditional mode reports

Selected: all (selection `null`, which b1.py counts as every test), reason "code that runs at import changed
(traditional mode)": a module-level change, which the traditional mode answers with the whole suite.

## Test ids, outcomes

- The map's test ids and the plain run's are the same 64,206 ids, exactly (no test only in one of them): no tree-path
  problem.
- The changed line runs in every test process (pytest's start-up import above), so every test "executes" it. All
  64,206 tests pass at the parent (plain run), in S and in F: no failing test, so no selection could miss one.

## In short

A version-string bump in the package's `__init__.py`, which pytest itself imports before recording starts.
ValueRTS reports no changed value because the file is not in its map; no test reads the value, and nothing fails. The
traditional mode runs everything because the change is module-level. Reported, not changed.

## Follow-up: why `packaging.__version__` is not a changed import-time value (read-only, 2026-12-05)

The user's questions a-e, answered with probes on scratch trees (`heldout/check/packaging/trees/diag-ver`,
`.../datasette/trees/diag-verkeys`, `.../pygments/trees/diag-verkeys`), using Proviso v2.5.1's own `importstate`
functions (`base_snapshot`, `snapshot`, `diff`) with each project's B1 interpreter. Nothing in a pair folder or a row
was changed; the tool is not changed.

**a. Is `packaging:__version__` a key?** No, in neither snapshot.

- With the pair's snapshot files (the map's 21 package files, `__init__.py` not among them): base 1,543 keys, current
  1,543 keys, no key from module `packaging` at all and none with `__version__`; diff empty (changed, added, errors,
  covered: none).
- With `src/packaging/__init__.py` added to the snapshot files: base and current 1,562 keys; module `packaging` is now
  walked and gives 19 keys, all of them its submodule attributes (`packaging:specifiers`, `packaging:tags`, ...,
  identical fingerprints in base and current), but still no `packaging:__version__`; diff still empty.

So two separate things keep the value out, either one enough: the file is not in the snapshot (point b of the first
part: pytest imports it before recording), and even when it is, the name is skipped (c).

**b. Where do the snapshot processes import packaging from?** From their own copy of the code, so base and current
can differ for this project:

- base snapshot (export of the parent, as `base_snapshot` makes it): `/tmp/dc-base-.../src/packaging/__init__.py`,
  `__version__` 26.4;
- current snapshot (working tree with the change): the pair tree's `src/packaging/__init__.py`, 26.5.dev0;
- the B1 interpreter on its own (no PYTHONPATH) would import the editable install from `heldout/packaging/b1-env-src`
  (26.5.dev0, pytest's dependency); the snapshot's PYTHONPATH puts the tree (or export) and its `src` first, so that
  copy is never used in a snapshot. No snapshot process imports pytest.

**c. The rule that leaves the key out.** `importstate.py` line 601, in the module walk of `_snapshot_main`:
`if k.startswith("__") and k.endswith("__"): continue`. Every module-level name that starts and ends with two
underscores is skipped, in every snapshotted module. Nothing specific to version strings or to strings: string values
are fingerprinted like any other value (packaging's `_manylinux` and `tags` keys include strings), and the run-varying
mechanism is not involved (`covered` empty; the key does not exist, so there is nothing to cover).

**d. B1 projects with a version-only source change** (every `ok` B1 row; source `.py` changes whose changed lines all
mention a version, comment-only changes and `sys.version_info` checks set apart):

| Project | Pair | Change | ValueRTS: changed import-time values | Selected (S) | Failing |
|---|---|---|---|---|---|
| pygments | a43b45dcf081 (rank 0) | `pygments/__init__.py` `__version__` 2.20.0 -> 2.21.0 | 0 (recomputed: `__init__.py` is among the 332 snapshot files, diff empty) | 4 | 0 |
| sqlalchemy | a4ceb755ab60 (rank 2) | `lib/sqlalchemy/__init__.py` `__version__` 2.1.6 -> 2.1.7 | 0 (row; the recompute was stopped by the probe's 3 GB limit loading the map, not retried beside three lanes) | 61 | 0 |
| datasette | aa8c2e36f73b (rank 9) | `datasette/version.py` `__version__` 1.0a40 -> 1.0a41 | 5: `datasette.app:tracer`, `datasette.cli:cli`, `datasette.database:tracer`, `datasette.telemetry:meter`, `datasette.telemetry:tracer` | 2,255 | 0 |
| datasette | 2eb2571fee3d (rank 23) | same file, 1.0a39 -> 1.0a40 | 1: `datasette.cli:cli` | 531 | 0 |
| datasette | 5e7cdaabbdda (rank 41) | same file, 1.0a38 -> 1.0a39 | 1 (row) | 516 | 0 |
| pygments | d8f14cb39502 (rank 1) | class attribute `version_added` '2.19' -> '2.21' in a lexer | 1 (row; not a dunder name) | 8 | 0 |

Same as packaging in pygments and sqlalchemy: the `__version__` of the package's `__init__.py` is never compared (in
pygments the file is snapshotted, so the dunder rule alone hides it). In datasette the dunder itself is not compared
either, but values built from it at import are (the click command `cli`, the tracer and meter objects; how each uses the
version was not looked into), so the change is seen through them. No failing test in any of these pairs, so no miss.

**e. Experiment.** On a scratch tree at the parent, a committed test file `tests/test_zz_version_probe.py` with
`assert packaging.__version__ == "26.4"`, recorded on its own (its record: no function, only its import, setup and
session fixtures) and merged into a copy of the pair's map with the map's base moved to that commit (otherwise the new
test file counts as an agent-written test and is selected for that reason alone, which the first try showed). Then the
commit's change to `src/packaging/__init__.py`:

- the probe test fails (`1 failed`);
- ValueRTS v2.5.1 selects 0 tests (changed functions none, changed import-time values none, agent tests none): the
  failing test is **missed**;
- the traditional mode selects all ("code that runs at import changed (traditional mode)").

**How wide the blind spot is.** Import-time values ValueRTS v2.5.1 does not compare:

1. Module-level dunder names in every module (`importstate.py` line 601): `__version__`, `__all__`, `__author__`,
   `__license__`, a module's `__doc__`, `__path__`, and module-level `__getattr__` / `__dir__` as values (a change to
   their code is still a changed function when a test's record names it). A test that reads such a name directly, as
   in e, is missed; values computed from them at import are compared (datasette).
2. Whole modules outside the snapshot: the snapshot covers only files with recorded code (`impact.map_files`: tests',
   fixtures' and the global record's functions). A module whose code runs only before recording starts (here: the
   package's `__init__.py`, imported by pytest's `minversion` check), or that no recorded code touches, has none of
   its values compared.
3. Class-level names in `IGNORED_CLASS_KEYS`: `__dict__`, `__weakref__`, `__doc__` (except docstrings built at import,
   DYNDOC), `__module__`, `__qualname__`, `__annotations__`, `__firstlineno__`, `__static_attributes__`,
   `__annotate__`, `__annotate_func__`, `__annotations_cache__`, `_abc_impl`. Other class dunders (`__slots__`,
   `__match_args__`, methods) are compared.
4. Module attributes that are modules named `version` / `_version`, or modules from files not in the snapshot inside
   the tree (`generated_module`: setuptools-scm's written version files). Such a module's own values are compared
   only if the module is itself among the snapshot files.
5. Values of modules the base did not have (new files): by design, since no existing code reads them.

Not a gap: values too large to fingerprint count as changed (UNKNOWN), and run-varying values are compared by their
stable parts, with an edit to the binding statement counting as changed.
