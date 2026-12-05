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
