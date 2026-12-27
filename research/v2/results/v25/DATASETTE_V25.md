# datasette: why ValueRTS v2.5 selects more than v2.3.2 (diagnosis, 2026-11-30)

Read-only diagnosis of the phase 2 numbers for B1 datasette (`results/b1/VALUERTS_V25.md`): median selection 28.8% →
57.2% of tests and 63.7% → 86.6% of time (S). The tool was not changed. Selections were rerun from the frozen tag
(`~/devmap-tag-v2.5`, src clean) on the saved maps; five pairs were re-recorded with v2.5. Scripts:
`research/v2/ds25_*.py`; their outputs are in `~/proviso-work/v2/diag-ds/`.

## Answer

- **Worker-process recording is not involved.** datasette starts no worker process that v2.5 records: its processes
  are `subprocess.Popen` launches of `python -m datasette` and of pytest, which v2.3.2 and v2.5 handle the same way
  (the tests that start them are always selected). The v2.5 maps of all 52 pairs have no worker group and no sign of a
  leak; they have the same always-selected tests as the v2.3.2 maps, except one unrecorded test in one pair. Turning
  the worker recording off at recording time (`PROVISO_OFF=mpshare`, `PROVISO_OFF=mprecord`) leaves the selection
  unchanged on all 5 re-recorded pairs (Q7).
- **The universe is not involved.** The map universe and the plain-run universe are the same set in all 52 pairs.
  The whole rise remains on the same universe (Q1).
- **43 of 52 pairs (S) select exactly the same tests in both versions.** The median jumps because the distribution
  has two clusters with almost nothing between them: 25 pairs at or below 21% of tests, 24 at or above 57%. The median
  falls in that gap. Two pairs moving from about 20% to 100% shift it from the low cluster to the high one. The mean
  moves only from 40.4% to 43.8% of tests, and from 58.1% to 60.8% of time.
- **The selection step adds the tests, not the recording.** v2.5's selection on the stored v2.3.2 map gives the same
  result as on the v2.5 map in 8 of 10 pairs; the 2 exceptions are recording side effects that go the other way or
  add 1 test (Q2).
- **One v2.5 selection rule, `testimports`, accounts for all the large additions.** Under this rule, a test file also
  "names" everything named in the test-side files it imports, including `conftest.py` and the modules that imports. In
  datasette, `tests/conftest.py` imports `tests/fixtures.py`, so every name in either file counts for every test file
  under `tests/`.
  - In 3 pairs the matching name is a **name collision**. The change alters the import-time value
    `datasette.cli:cli` (datasette's click command group). `tests/fixtures.py` defines its own, unrelated
    `def cli(...)`, a click command that builds the fixture databases (line 446). So every test is selected.
  - In 1 pair the name is genuine. `tests/conftest.py` imports `datasette.plugins.pm` and registers a plugin on it,
    and the change alters `pm` and `DEFAULT_PLUGINS`.
  - In 1 pair, `testimports` and `clsnames` together add 92 tests. `conftest.py` subclasses `Event`, whose dataclass
    fields changed.
- **No failing test is missed either way.** Every difference is extra selection.

## Q1: same universe for both

v2.3.2: the v2.3.2 selection (whole-file entries kept, `rescore/v232w`) cut to the plain-run universe, with universe
tests the map lacks counted as selected, as the v2.5 rows count them. v2.5: the redo rows.

| Scenario | v2.3.2, stored universe: median % tests / % time | v2.3.2, plain-run universe | v2.5, plain-run universe | Mean % tests v2.3.2 / v2.5 | Pairs: same tests / v2.5 more / v2.5 fewer |
|---|---|---|---|---|---|
| S | 28.9 / 63.7 | 28.9 / 63.7 | 57.2 / 86.6 | 40.4 / 43.8 | 43 / 7 / 1 |
| F | 46.5 / 76.7 | 46.5 / 76.7 | 58.6 / 90.7 | 44.4 / 47.8 | 44 / 6 / 1 |

(28.9 here against 28.8 in VALUERTS_V25.md: the same rows; the difference is rounding.)

The recomputed v2.3.2 medians are identical on the plain-run universe, so none of the rise comes from the universe.
Sorted % tests (S), values 23 to 32 of 52; the median is the mean of the 26th and 27th values:

- v2.3.2: 19.1, 19.7, 20.3, 23.2, **34.5, 56.5**, 57.9, 58.0, 58.4, 58.6 (median 28.9)
- v2.5: 19.1, 23.2, 34.5, 56.5, **57.9, 58.4**, 58.6, 58.6, 58.8, 59.3 (median 57.2)

Pairs whose selection differs by more than 1 point of tests: S 6, F 5 (Q2 and Q6). With those pairs put back at
their v2.3.2 values, the v2.5 median is 28.9 (S) and 46.5 (F) again.

## Q2: recording against selection (10 pairs)

The 10 pairs are the 6 that moved, the pair with a different always-selected test (a8e13cc489), and 3 unchanged pairs
spread over the ranks (d9457d782e, 926c6ed2cb, 0c31778580). Each cell gives % tests / % time on the plain-run
universe. "v2.5 on the stored v2.3.2 map" is v2.5's selection code on the map v2.3.2 recorded: v2.3.2's recording
(no worker recording, as with `PROVISO_OFF=mprecord`) plus v2.5's selection. The next columns switch off, at
selection time, each of the four selection rules new in v2.5 (`PROVISO_OFF`, evaluation switches).

| Pair (rank) | Sc | v2.3.2 | v2.5 on the stored v2.3.2 map | v2.5 on the v2.5 map | v2.5 map, testimports off | v2.5 map, clsnames off | v2.5 map, volatile off | v2.5 map, dyndoc off | v2.5 map, all four off | stored map, all four off |
|---|---|---|---|---|---|---|---|---|---|---|
| aa8c2e36f7 (9) | S | 79.5 / 98.5 | 100.0 / 100.0 | 100.0 / 100.0 | 79.5 / 98.5 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 79.5 / 98.5 | 79.5 / 98.5 |
| aa8c2e36f7 (9) | F | 79.5 / 98.5 | 100.0 / 100.0 | 100.0 / 100.0 | 79.5 / 98.5 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 79.5 / 98.5 | 79.5 / 98.5 |
| 2eb2571fee (23) | S | 19.7 / 32.6 | 100.0 / 100.0 | 100.0 / 100.0 | 19.7 / 32.6 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 19.7 / 32.6 | 19.7 / 32.6 |
| 2eb2571fee (23) | F | 19.7 / 32.6 | 100.0 / 100.0 | 100.0 / 100.0 | 19.7 / 32.6 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 19.7 / 32.6 | 19.7 / 32.6 |
| 5e7cdaabbd (41) | S | 20.3 / 31.6 | 100.0 / 100.0 | 100.0 / 100.0 | 20.3 / 31.6 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 20.3 / 31.6 | 20.3 / 31.6 |
| 5e7cdaabbd (41) | F | 20.3 / 31.6 | 100.0 / 100.0 | 100.0 / 100.0 | 20.3 / 31.6 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 20.3 / 31.6 | 20.3 / 31.6 |
| d334539a1e (46) | S | 90.8 / 99.8 | 100.0 / 100.0 | 100.0 / 100.0 | 90.9 / 99.8 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 90.9 / 99.8 | 90.8 / 99.8 |
| d334539a1e (46) | F | 90.8 / 99.8 | 100.0 / 100.0 | 100.0 / 100.0 | 90.9 / 99.8 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 90.9 / 99.8 | 90.8 / 99.8 |
| 266eaddb73 (26) | S | 100.0 / 100.0 | 100.0 / 100.0 | 84.8 / 99.6 | 84.8 / 99.6 | 84.8 / 99.6 | 84.8 / 99.6 | 84.8 / 99.6 | 84.8 / 99.6 | 100.0 / 100.0 |
| 266eaddb73 (26) | F | 100.0 / 100.0 | 100.0 / 100.0 | 85.2 / 99.6 | 85.2 / 99.6 | 85.2 / 99.6 | 85.2 / 99.6 | 85.2 / 99.6 | 85.2 / 99.6 | 100.0 / 100.0 |
| e1a4e03635 (4) | S | 58.0 / 90.9 | 61.3 / 91.9 | 61.3 / 91.9 | 58.0 / 90.9 | 58.0 / 90.9 | 61.3 / 91.9 | 61.3 / 91.9 | 58.0 / 90.9 | 58.0 / 90.9 |
| e1a4e03635 (4) | F | 61.9 / 91.9 | 61.9 / 91.9 | 61.9 / 91.9 | 61.9 / 91.9 | 61.9 / 91.9 | 61.9 / 91.9 | 61.9 / 91.9 | 61.9 / 91.9 | 61.9 / 91.9 |
| a8e13cc489 (0) | S | 0.4 / 8.4 | 0.4 / 8.4 | 0.5 / 8.4 | 0.5 / 8.4 | 0.5 / 8.4 | 0.5 / 8.4 | 0.5 / 8.4 | 0.5 / 8.4 | 0.4 / 8.4 |
| a8e13cc489 (0) | F | 1.5 / 11.5 | 1.5 / 11.5 | 1.6 / 11.5 | 1.6 / 11.5 | 1.6 / 11.5 | 1.6 / 11.5 | 1.6 / 11.5 | 1.6 / 11.5 | 1.5 / 11.5 |
| d9457d782e (14) | S | 0.4 / 7.2 | 0.4 / 7.2 | 0.4 / 7.2 | 0.4 / 7.2 | 0.4 / 7.2 | 0.4 / 7.2 | 0.4 / 7.2 | 0.4 / 7.2 | 0.4 / 7.2 |
| d9457d782e (14) | F | 1.0 / 7.2 | 1.0 / 7.2 | 1.0 / 7.2 | 1.0 / 7.2 | 1.0 / 7.2 | 1.0 / 7.2 | 1.0 / 7.2 | 1.0 / 7.2 | 1.0 / 7.2 |
| 926c6ed2cb (27) | S | 0.8 / 9.1 | 0.8 / 9.1 | 0.8 / 9.1 | 0.8 / 9.1 | 0.8 / 9.1 | 0.8 / 9.1 | 0.8 / 9.1 | 0.8 / 9.1 | 0.8 / 9.1 |
| 926c6ed2cb (27) | F | 1.9 / 9.2 | 1.9 / 9.2 | 1.9 / 9.2 | 1.9 / 9.2 | 1.9 / 9.2 | 1.9 / 9.2 | 1.9 / 9.2 | 1.9 / 9.2 | 1.9 / 9.2 |
| 0c31778580 (38) | S | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 |
| 0c31778580 (38) | F | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 |

- **The selection step adds the tests.** In the 5 pairs where v2.5 selects more (aa8c2e, 2eb257, 5e7cda, d33453,
  e1a4e0 S), v2.5 on the stored v2.3.2 map already gives the full v2.5 result. With the v2.5-only rules off, v2.5 on
  either map gives v2.3.2's result. The one exception is 3 tests in d334539a1e, from a map difference.
- **The recording step makes 2 differences, neither from worker processes.**
  - **266eaddb73 selects less, not more.** Both versions use the same full-suite shortcut: run everything when the
    edited functions reach at least 90% of the test time recorded in the map. The edited functions reach 91.2% of the
    map time in the v2.3.2 map (126.8 of 139.2 s), so v2.3.2 and v2.5-on-that-map run the full suite. They reach 88.1%
    in the v2.5 map (140.2 of 159.1 s), so v2.5 selects 84.8%. The same 2,251 tests reach the edited functions in both
    maps; only the recorded durations differ. The v2.5 recording ran on the side slice, where the `datasette serve`
    tests took longer: up to 3.9 s each in the v2.5 map, against up to 1.5 s in the v2.3.2 map.
  - **a8e13cc489 adds 1 test.** `tests/test_telemetry_registry.py::test_every_registered_metric_attribute_is_emitted`
    has no record in the v2.5 map ("unrecorded": its body did not run during the recording), so it is always selected.
- volatile and dyndoc add nothing in any of the 10 pairs.

## Q3: the maps, v2.3.2 against v2.5 (all 52 pairs)

- **Always-selected tests.** There are 9 per pair (7 to 12) in v2.3.2 and 9 (7 to 13) in v2.5. They take 9.0% of
  suite time (median) in both versions. The set is the same in 51 of 52 pairs; a8e13cc489 has the one unrecorded
  test above. Two more pairs have 1 unrecorded test in v2.5 (266eaddb73: `test_serve_localhost_http`, which was
  already always selected through its server fixture).
  - In 05ca128c02, for example, 9 tests are always selected on their own:
    - `test_cli_serve_server.py`: 4 tests;
    - `test_pytest_autoclose_plugin.py`: 3 tests;
    - `test_http_span.py::test_no_provider_takes_the_fast_path`;
    - `test_telemetry.py::test_datasette_package_never_imports_the_sdk`.
  - 2 more are always selected through a fixture record: `test_serve_localhost_http` and
    `test_serve_unix_domain_socket`, through the session fixtures `ds_localhost_http_server` and
    `ds_unix_domain_socket_server`.
  - All of them start a subprocess that runs datasette or Python. Both versions mark such a test always selected
    (covplugin: a `subprocess.Popen` whose program can run project code).
- **Shared worker groups.** There are none, in any of the 52 v2.5 maps.
- **Fixture records that gained functions.** 41 pairs have 1 to 3 fixture records that gained 1 to 12 functions, but
  35 pairs also have records that lost 1 to 9. These are mostly `<setup/teardown>@<test file>`, `perms_ds`,
  `<session>` and `tmp_path`.
  - Per-test records differ the same way: about 65 to 98 tests gain functions (mostly in `datasette/app.py` and
    `database.py`), and about 50 lose some.
  - None of these gains can come from a worker process, since datasette starts none.
  - A normal v2.5 re-recording of the same commit differs from the redo map by about the same amount: 99 to 124
    tests whose functions differ (Q7). So this is variation between recordings: which test first runs code that is
    then cached, and how pytest-xdist distributes the tests.
- **Leak.** The map does not store a leak marker. A leak (a worker outliving its test) would make every later test of
  that pytest process always selected. The always-selected tests are the same in both versions, so there was no leak.
  Here it could not occur, since no worker process is started (Q5).

The 10 pairs of Q2:

| Pair | Always v2.3.2 / v2.5 (own + via fixture) | Always share of suite time v2.3.2 / v2.5 | Worker groups v2.3.2 / v2.5 | Unrecorded v2.3.2 / v2.5 | Fixture records gaining / losing functions (functions) | Tests gaining functions (functions) |
|---|---|---|---|---|---|---|
| aa8c2e36f73b | 10+2 / 10+2 | 8.0% / 8.0% | 0 / 0 | 0 / 0 | 1 (1) / 1 (6) | 97 (265) |
| 2eb2571fee3d | 7+2 / 7+2 | 10.1% / 10.1% | 0 / 0 | 0 / 0 | 1 (7) / 0 (0) | 75 (196) |
| 5e7cdaabbdda | 5+2 / 5+2 | 8.0% / 8.0% | 0 / 0 | 0 / 0 | 1 (6) / 1 (6) | 75 (216) |
| d334539a1e2d | 5+2 / 5+2 | 7.7% / 7.7% | 0 / 0 | 0 / 0 | 2 (6) / 0 (0) | 81 (207) |
| 266eaddb7370 | 7+2 / 8+1 | 11.8% / 11.8% | 0 / 0 | 0 / 1 | 1 (6) / 1 (5) | 78 (207) |
| e1a4e036355d | 10+2 / 10+2 | 9.3% / 9.3% | 0 / 0 | 0 / 0 | 3 (9) / 0 (0) | 77 (187) |
| a8e13cc489b4 | 10+2 / 11+2 | 10.1% / 10.1% | 0 / 0 | 0 / 1 | 2 (3) / 2 (2) | 85 (201) |
| d9457d782e0f | 10+2 / 10+2 | 8.3% / 8.3% | 0 / 0 | 0 / 0 | 1 (5) / 1 (1) | 89 (216) |
| 926c6ed2cbc7 | 7+2 / 7+2 | 9.9% / 9.9% | 0 / 0 | 0 / 0 | 1 (1) / 1 (6) | 81 (210) |
| 0c317785806d | 5+2 / 5+2 | 7.7% / 7.7% | 0 / 0 | 0 / 0 | 0 (0) / 0 (0) | 90 (234) |

## Q4: why v2.5 adds each test

Each test v2.5 (v2.5 map) selects and v2.3.2 does not is attributed as follows:

- "always": the test is always selected in the v2.5 map;
- a rule name: the test drops out of the selection when that v2.5-only rule is switched off;
- both rule names: the test drops out when either rule is off;
- "all four off": the test is still selected with all four rules off.

"Supplying file" is the test-side file that contains the changed name, among those `testimports` reads for the test's
file. No added test is explained by a worker group, or by a fixture record or changed function reached through
worker-recorded code.

| Pair | Sc | Tests v2.5 adds | By reason | Changed values (import time) | Changed functions | Supplying file |
|---|---|---|---|---|---|---|
| aa8c2e36f7 | S, F | 581 | testimports: 581 | `cli` (datasette.cli), `meter`, `tracer` (datasette.telemetry) | 0 | tests/fixtures.py (581): its own `def cli` |
| 2eb2571fee | S, F | 2162 | testimports: 2162 | `cli` | 0 | tests/fixtures.py (2162): its own `def cli` |
| 5e7cdaabbd | S, F | 2029 | testimports: 2029 | `cli` | 0 | tests/fixtures.py (2029): its own `def cli` |
| d334539a1e | S, F | 223 | testimports: 220; all four off: 3 (map difference) | `pm`, `DEFAULT_PLUGINS` | 0 | tests/conftest.py (220): `from datasette.plugins import pm`, `pm.register(...)` |
| e1a4e03635 | S | 92 | testimports + clsnames: 92 | `Event` subclasses' `__init__`, `__dataclass_fields__` (datasette.events) | 6 | tests/conftest.py (92): `class OneEvent(Event)` |
| a8e13cc489 | S, F | 1 | always: 1 (unrecorded) | none | 1 | |
| 266eaddb73 | S, F | 0 (406 / 395 fewer) | full-suite shortcut not reached (Q2) | `MultipartParser.close` | 7 | |

**A typical pair: 2eb2571fee (S).**

- The change edits no function body. It alters datasette's `cli` command group (an import-time value).
- v2.3.2 selects 531 tests (19.7%): those whose recorded code, or whose own test file, reads `cli`. 9 test files
  drive datasette's CLI through `CliRunner`.
- v2.5 adds the other 2,162 tests, all through `testimports`. Each test file's own names do not include `cli`, but
  its test-side imports do:
  - `tests/conftest.py` lies above every test file, and imports from `.fixtures`;
  - `tests/fixtures.py` contains a function named `cli`.
- `testimports` matches by name and does not check which `cli` a file means. The `cli` in `fixtures.py` is fixtures'
  own command and never reads `datasette.cli.cli`.

## Q5: what starts datasette's processes

datasette's test suite has no `multiprocessing`, `os.fork` or process pool (its source uses a `ThreadPoolExecutor`:
threads). Its processes come from `subprocess`:

| Started by | What it launches | Lives | Tests |
|---|---|---|---|
| `ds_localhost_http_server` (conftest.py, session fixture) | `python -m datasette --memory -p 8041` | from its first user to the end of the pytest session (in that worker), stopped at session teardown | `test_cli_serve_server.py::test_serve_localhost_http` |
| `ds_unix_domain_socket_server` (conftest.py, session fixture) | `python -m datasette --memory --uds <tmp>/datasette-<pid>.sock` | the same | `test_serve_unix_domain_socket` |
| `serve_with_plugins` (conftest.py, function fixture) | `python -m datasette --memory --plugins-dir <tmp> -h 127.0.0.1 -p <free port>` | the test; terminated at its teardown (some tests send SIGTERM / SIGINT to it themselves) | 4 tests in `test_cli_serve_server.py` |
| `test_pytest_autoclose_plugin.py` (`subprocess.run`) | a pytest session | inside the test (waited for) | 3 tests |
| `test_http_span.py`, `test_telemetry.py` (one test each, `subprocess.run`) | a Python subprocess | inside the test (waited for) | 2 tests |
| `test_playwright.py::datasette_server` | `python -m datasette ...` | the test | none in the runs (not collected here) |

- **Fork or spawn: neither, in v2.5's sense.** `subprocess.Popen` starts a new program through `_posixsubprocess`
  (fork and exec in C). Python's `os.register_at_fork` handlers do not run for it, and the child is a fresh
  interpreter without the recorder. v2.5's worker recording (a forked child, or a multiprocessing spawn through its
  `sitecustomize`) is therefore never engaged for datasette.
- **The recorder handles these processes by its subprocess rule, which is unchanged since v2.3.** A test whose
  subprocess may run project code is always selected; that gives the 7 to 13 always-selected tests above.

## Q6: the extra full-suite pairs

VALUERTS_V25.md counts S full-suite pairs as 6 (v2.3.2) and 9 (v2.5). That net +3 is 4 pairs newly full and 1 pair no
longer full. F goes from 10 to 13, with the same pairs.

| Pair | Full suite v2.3.2 → v2.5 | Reason given |
|---|---|---|
| 2eb2571fee | no → yes (S, F) | no full-suite reason: v2.5 selects all 2,693 tests through `testimports`, `cli` via tests/fixtures.py (name collision) |
| 5e7cdaabbd | no → yes (S, F) | the same: all 2,545 tests, `cli` via tests/fixtures.py |
| aa8c2e36f7 | no → yes (S, F) | the same: all 2,836 tests, `cli` via tests/fixtures.py (with `tracer`, `meter`, which no test-side file names) |
| d334539a1e | no → yes (S, F) | all 2,420 tests through `testimports`: `pm` / `DEFAULT_PLUGINS`, named and used in tests/conftest.py |
| 266eaddb73 | yes → no (S, F) | v2.3.2: "your edited functions run in 91% of the test time" (full-suite shortcut); v2.5 map: 88.1%, under the 90% threshold, so 84.8% / 85.2% selected |

None of the 4 new ones is a full-suite shortcut: the reason field is empty, and every test is selected one by one.

## Q7: recording with the worker parts switched off (5 pairs)

Each pair was re-recorded three times at its parent with v2.5 (`PROVISO_WORKERS=4`, side slice):

- normally, as a control for variation between recordings;
- with `PROVISO_OFF=mpshare`;
- with `PROVISO_OFF=mprecord`.

The switch applied at recording time only. v2.5's selection then ran with no switch.

| Pair | Recording | Tests | Always | Worker groups | Unrecorded | Tests whose functions differ from the redo map | S selected | F selected |
|---|---|---|---|---|---|---|---|---|
| 2eb2571fee | redo map | 2695 | 9 | 0 | 0 | | 2693 | 2693 |
| | again, normal | 2695 | 9 | 0 | 1 | 99 | 2693 | 2693 |
| | PROVISO_OFF=mpshare | 2695 | 9 | 0 | 1 | 93 | 2693 | 2693 |
| | PROVISO_OFF=mprecord | 2695 | 9 | 0 | 1 | 90 | 2693 | 2693 |
| aa8c2e36f7 | redo map | 2840 | 12 | 0 | 0 | | 2836 | 2836 |
| | again, normal | 2840 | 12 | 0 | 1 | 113 | 2836 | 2836 |
| | PROVISO_OFF=mpshare | 2840 | 12 | 0 | 1 | 113 | 2836 | 2836 |
| | PROVISO_OFF=mprecord | 2840 | 12 | 0 | 1 | 118 | 2836 | 2836 |
| d334539a1e | redo map | 2422 | 7 | 0 | 0 | | 2420 | 2420 |
| | again, normal | 2422 | 7 | 0 | 1 | 124 | 2420 | 2420 |
| | PROVISO_OFF=mpshare | 2422 | 7 | 0 | 0 | 129 | 2420 | 2420 |
| | PROVISO_OFF=mprecord | 2422 | 7 | 0 | 0 | 117 | 2420 | 2420 |
| e1a4e03635 | redo map | 2849 | 12 | 0 | 0 | | 1742 | 1760 |
| | again, normal | 2849 | 12 | 0 | 0 | 108 | 1742 | 1760 |
| | PROVISO_OFF=mpshare | 2849 | 12 | 0 | 0 | 93 | 1742 | 1760 |
| | PROVISO_OFF=mprecord | 2849 | 12 | 0 | 0 | 116 | 1742 | 1760 |
| 926c6ed2cb | redo map | 2650 | 9 | 0 | 0 | | 22 | 50 |
| | again, normal | 2650 | 9 | 0 | 0 | 109 | 22 | 50 |
| | PROVISO_OFF=mpshare | 2650 | 9 | 0 | 0 | 102 | 22 | 50 |
| | PROVISO_OFF=mprecord | 2650 | 9 | 0 | 0 | 104 | 22 | 50 |

(Selected counts are tests in the plain-run universe. The unrecorded test in the re-recordings is one already always
selected, a server test, so the always counts stay the same.)

- On all 5 pairs, both scenarios, all three recordings give the same selection as the redo map.
- Switching off either worker part changes neither the always-selected tests nor the worker groups (none).
- They differ from the redo map in per-test functions no more than a normal re-recording does.

## Q8: the other redone projects

Always-selected tests (own, or through a fixture record) and worker groups per pair, stored v2.3.2 map against the
v2.5 redo map:

| Project | Pairs | Always tests per pair, median (min-max) v2.3.2 / v2.5 | Their share of suite time, median v2.3.2 / v2.5 | Pairs with more / fewer always tests in v2.5 | Pairs with worker groups v2.3.2 / v2.5 | Groups per pair | Tests listing a group | Functions per group | Groups marked always |
|---|---|---|---|---|---|---|---|---|---|
| datasette | 52 | 9 (7-12) / 9 (7-13) | 9.0% / 9.0% | 1 / 0 | 0 / 0 | - | - | - | 0 |
| pvlib | 50 | 0 / 0 | 0.0% / 0.0% | 0 / 0 | 0 / 0 | - | - | - | 0 |
| pygments | 52 | 4 / 3 | 0.0% / 0.0% | 0 / 52 | 0 / 0 | - | - | - | 0 |
| loguru | 50 | 122 (118-128) / 93 (89-95) | 23.5% / 11.4% | 0 / 50 | 0 / 0 | - | - | - | 0 |
| sqlglot | 52 | 4 (4-25) / 1 | 48.5% / 0.4% | 0 / 52 | 0 / 47 | 0 or 1 | 86-87 | 1382-1383 | 0 |

- **Where v2.5's worker recording applies, it does what it was built for: fewer always-selected tests.**
  - loguru: its multiprocessing tests are recorded instead of being always selected, so the always-selected share of
    time halves.
  - sqlglot: one shared group (the `TestOptimizer` pool) in 47 of 52 pairs, listed by 86 or 87 tests, with about
    1,380 functions and never marked always. Always-selected time falls from 48.5% to 0.4%.
  - pygments: one test fewer is always selected (`tests/snippets/pycon/multiple_tb.txt`).
- **No project has more always-selected tests in v2.5, and none has a group marked always.**
- **datasette is the only project where v2.5 selects clearly more.** Its rise comes from the `testimports` rule (Q4),
  which Q8 does not measure. Whether the rule adds tests elsewhere depends on the project's test-side files; that is
  not checked here.

## What this means (reported, not fixed: v2.5 is frozen)

- **The rise is real but narrow.**
  - 4 pairs (S) select every test, where v2.3.2 selected 20 to 91%.
  - 1 pair selects 3 points more; 1 pair selects 15 points less; 1 pair adds 1 test.
  - Every other pair is identical.
- **The headline median overstates it.** Because the distribution is split into two clusters, the median is not a
  stable summary for datasette. The mean (+3.4 points of tests, +2.7 points of time) is closer to the effect.
- **3 of the 4 new full-suite pairs come from a name collision in `testimports`.** Any test-side file reachable from
  `conftest.py` that names `cli` makes a change to `datasette.cli:cli` select every test. The rule cannot tell
  datasette's `cli` from `tests/fixtures.py`'s own `cli`. In the 4th pair (`pm`), conftest.py really uses the changed
  object.
- **The full-suite shortcut depends on recorded durations.** A pair close to the 90% threshold can fall either side
  between recordings (266eaddb73: 91.2% against 88.1%).
- **No failing test is missed in any of these pairs** (VALUERTS_V25.md: 0 misses for datasette).

The B1 runs of sphinx, xarray, dask and sqlalchemy on v2.5 are held until the user answers this report
(`overnight/queue/hold-b1v25-full`).
