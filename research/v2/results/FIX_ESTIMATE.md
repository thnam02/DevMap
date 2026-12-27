# Fix estimate: what fixing ValueRTS's known limitations would take (read-only, 2026-12-16)

**Scoring rule: the visible rule (`visible/2026-12-03`, `missed_visible`) is the main count everywhere below; the
original rule is given beside it where it differs.**

User request, 2026-12-15. This is an estimate, to decide whether a fix round is worth it. ValueRTS stays frozen at
v2.5.1 (6de5486): no src change, no environment change, no stored result changed, no test run. The work read stored
rows, maps, selections, rerun files and testmon databases, as side jobs (CPU 5, idle priority, 2 GB, the memory guard
before each item), not while the second window was open.

- Script: `research/v2/fix_estimate.py`, committed before it produced numbers. The numbers come from:
  - 9adcc5fc: what-if B1 and B3;
  - 6ee77517: what-if held-out and B1b, and the sympy diagnoses. No counted held-out or B1b row has a missed test,
    and the diagnoses do not use the match, so the later change to it (9adcc5fc) cannot change these numbers;
  - e5529d99: cost;
  - 9af6086f: summary.

  Commits 047b222c to 6ee77517 fixed memory, the B1 row source and patches without a final newline before any number
  was used. 9adcc5fc made "caught" follow the visible rule exactly: a selected parameter variant no longer counts for
  another, which had made 3 sphinx cases look complete with no test added.
- Data: `results/fix_estimate/` — `sympy_diag.json` (Part 1), `whatif_{b1,heldout,b1b,b3}.json` (Part 3, one entry
  per scenario row), `summary.json` (Part 3 totals), `cost.json` (Part 4).
- Every Part 3 number is a **simulation**, marked (sim). Where a fix cannot be simulated from stored data, the table
  says so and gives no number.

## Part 1. Diagnoses

### 1a. ValueRTS's 8 incomplete sympy cases in B3

Counted B3 sympy cases: 123. ValueRTS misses at least one broken test in 8 (original rule: 9), 449 tests in all
(original rule: 11,005; the difference is session-level collection failures, which the visible rule scores once).

Method (`fix_estimate.py sympy`). For each missed test, the case's base map (the instance's `covmap.json`) is read for:
- whether the test's own record holds a function the patch changes (functions are taken by their recorded first line,
  the decorator line where there is one);
- whether an **earlier** test of the same test file, in recording order, holds it;
- whether the test ran any other code of the changed file;
- the case's reruns (`rerun_A0-2`, `rerun_PA0-2`): how often the test failed after the patch and at the base.

The missed tests' failure messages are not stored for sympy (b3_missdiag's run mode was never run for sympy), and no
test may run now. So the mechanism below is read from the records, not from tracebacks.

**One cause covers 7 of the 8 cases: sympy's cache.** `sympy/conftest.py` has a module-scoped autouse fixture that
calls `clear_cache()` once per test file (MISS_DIAGNOSIS_B3.md, 45 package files use `@cacheit`). Within a file, the
first test that computes a cached result records the function; later tests of the same file get the cached result and
never run it, so their records do not hold it. After the patch, the cache is built by the patched code, and those later
tests fail. Every missed test in these 7 cases has an earlier test in its own file whose record holds a changed function.
Each failed 3 of 3 times after the patch and 0 of 3 at the base, so none is flaky.

| Case | What the patch changes | Broken / missed | Missed tests (files) | Why not linked |
|---|---|---|---|---|
| 21379 amazon-q-developer (verified) | `polytools.py` `_parallel_poly_from_expr`, `gcd`, `poly`; `polyutils.py` 2 functions; function bodies | 192 / 3 | 3 in `combinatorics/tests/test_permutations.py` | cache: `test_Permutation` ran the changed code first; the 3 ran nothing of the changed files |
| 24661 navie-2 (verified) | `relational.py` `Relational.__new__`, `Equality.__new__`, `Unequality.__new__`; bodies | 1,491 / 19 | 19 in 10 files (`test_hyperbolic.py` 5, `test_manual.py` 3, `test_hyperexpand.py` 3, …) | cache: 12 ran nothing of `relational.py`, 7 ran other code of it |
| 23950 lingma-7b (verified) | `contains.py` `Contains.eval`, `Contains.as_set`; bodies | 35 / 5 | `stats/tests/test_finite_rv.py` 4, `test_rv.py` 1 | cache: `test_discreteuniform` / `test_H` ran it first |
| 23534 solver (verified) | `symbol.py` `symbols` (body and signature) | 793 / 32 | 32 in 17 files (`test_riccati.py` 8, `test_matexpr.py` 5, …) | **mixed**: cache 13; not linked, with no earlier holder in the file, 14; file-level ids (the test file no longer imports or collects) 5 |
| 21379 SuperCoder2.0 (lite) | `hyperbolic.py`: 87 functions (bodies, a signature) | 479 / 81 | 81 in 20 files (`test_integrals.py` 13, `test_hyperexpand.py` 11, `test_sums_products.py` 10, …) | cache 80; 1 (`test_hyperbolic.py::test_tanh_fdiff`) has a changed function in its own record and was still not selected: not traced |
| 22402 OpenHands-CodeAct-2.1 (test) | `complexes.py` `arg.eval` (body and signature) | 70 / 16 | 16 in 7 files (`test_holonomic.py` 4, `test_solveset.py` 4, …) | cache: all 16 ran other code of `complexes.py`, not `arg.eval` |
| 21932 sweagent-claude3.5 (test) | `fancysets.py` `Range.__new__`, `Range.__bool__`, a class attribute, a method added | 79 / 1 | `integrals/tests/test_integrals.py` 1 | cache: `test_issue_12677` ran it first |
| 22402 autocoderover-v2.0 (test) | `complexes.py` `arg.eval`; body | 862 / 292 | 292 in 59 files (`test_integrals.py` 35, `test_heurisch.py` 20, `test_wester.py` 20, `test_args.py` 18, …) | cache: 253 ran other code of `complexes.py`, 39 ran none of it |

**The one case that is not only the cache: 23534.** Its patch changes `symbols()`, which sympy's own test modules call
at module level (`x, y = symbols('x y')`). That code runs when pytest imports the test module, at collection, before
any test starts, so no test's record holds it. Of its 32 missed tests:
- 13 are the cache;
- 14 belong to test files where no test's record holds `symbols` (e.g. `test_riccati.py` 7, `test_quaternion.py`,
  `test_tensorproduct.py` 2);
- 5 are file-level ids: the test module itself fails at import (`test_applyfunc.py`, `test_determinant.py`,
  `test_system.py`, `test_fieldfunctions.py`, `test_arrayexpr_derivatives.py`).

The import-time reading of these 19 comes from where `symbols` is called. It is not confirmed by a traceback.

**Do they share one cause?** Yes for 7 of 8 cases and 429 of 449 tests: sympy's per-file cache makes a test's record
depend on which earlier test of its file warmed the cache. The other 20 tests are 23534's test-module import-time use of
the changed function (19) and one test not traced (1).

### 1b. The traditional rule's 8 incomplete sympy cases

Not the same cases, except one. Traditional misses at least one broken test in 8 cases (original rule: 9), 12 tests
(original: 10,570).
- **7 cases, 1 test each, all the same test: `sympy/testing/tests/test_code_quality.py::test_files`.** It reads every
  source file as text and runs none of their code. The cases are 23808 sweagent-claude-3-7, 23262 lingma-72b,
  21432 sweagent-gpt4o, 22714 KortixAI, 22840 autocoderover and 22840 PatchKitty, and 22080 amazon-q. ValueRTS selects
  this test in all 7 (its rule for code read as data).
- **1 case: 23950 lingma-7b, the same 5 tests as ValueRTS** (the cache, 1a). Traditional uses the same map.

The overlap with ValueRTS is that one case.

### 1c. testmon's 41 incomplete sympy cases

testmon misses at least one broken test in 41 cases (original rule: 42), 4,376 tests (original: 4,808). Method: each
case's testmon database (the instance's `testmondata`) is read with testmon's own block parser
(`testmon_why.py`). For each missed test, the check is whether its record holds a checksum of a block the patch removes
or changes. The causes, with counts (a case can have several; 16 do):

| Cause asked about | Cases | Tests | Evidence |
|---|---|---|---|
| testmon's own run crashed and showed no error | **0** | 0 | All 41 statuses are `select: true, collect: true` with an empty message. In 15 cases, testmon's run lists collection errors: test files the patch broke, shown by testmon's own run. |
| Its recording does not link the test: sympy's cache (an earlier test of the file holds the changed block) | 17 | 1,705 | The same mechanism as ValueRTS in 1a |
| Its recording does not link the test: no record holds the changed block, and no earlier test of the file does | 15 | 2,306 | 2,236 of them are in 5 cases where testmon selected 2 to 307 tests and missed 194 to 893 (24213, 24909, 22714 nova-premier, 22098, 22456 epam). In each of these, and in 23413, **the patch makes a module fail to import**: ValueRTS's stored reason is "module `sympy.core.trace` / `sympy.codegen` / `sympy.parsing.latex._parse_latex_antlr` / `sympy.combinatorics.fp_groups` no longer imports", and it ran the full suite (traditional too). |
| Its recording does not link the test: the test reads files as text (`test_code_quality.py::test_files`) | 26 | 26 | In 21 cases it is the only miss. testmon tracks executed blocks only. |
| The test failure is a file-level id: the test module no longer imports, and testmon selected no test of that file | 10 | 339 | Per-test records cannot hold a module that fails to import |
| The selection left out a test although its record links the change | **0** | 0 | — |
| Our set-up (noslow, one-process recording, limits, testmon's cache) | **no evidence** | — | See below |

**Testmon's behaviour or our set-up?** As far as the stored data shows, **it is testmon's own behaviour on sympy, not
our set-up**:
- Slow-marked tests are left out of every tool's universe and recording alike (noslow), and the tool check on the first
  sympy instance passed.
- testmon records in one pytest session, which is how it is normally used.
- None of the 41 rows hit the suite limit.
- The testmon database is fresh for each instance. The "cache" in the table is sympy's in-process cache, which shapes
  any per-test recording made in one session.

**The 2,306 "no record holds it" tests are mostly testmon's model, not a recording fault.** In the 6 cases that hold
2,236 of them, the patch makes a module fail to import. The tests fail because that import fails, not because they ran
the changed block. testmon selects by the checksums of blocks each test ran, and has no notion of "this module no longer
imports", so it cannot link them. ValueRTS's import-time comparison reports the broken import and falls back to the full
suite. Where the changed block is only module-level code (23413: `normalforms.py` `<module>`), it also runs when sympy
is imported at collection, before the first test, so no test's record holds it. That part is read from the records,
not traced. What I **cannot tell** without running tests is the mechanism of the remaining 70 such tests, and why some
of the broken tests (e.g. `test_query.py::test_Add_queries` in 24213) fail at all: no tracebacks are stored for sympy.

**Five cases chosen by a seeded rule** (`random.Random(20261216).sample(sorted case ids, 5)`):

| Case | testmon selected / universe | What the patch changes (blocks testmon sees as gone) | Missed | Evidence |
|---|---|---|---|---|
| 21370 autocoderover-v2.0 (test) | 224 / 9,848 | `numberfields.py`: `<module>`, `_choose_factor` | 1 | `test_code_quality.py::test_files`: in testmon's database with 5 files recorded, none of them `numberfields.py`; it reads files as text. ValueRTS selects it. |
| 23413 sweagent-gpt4o (verified) | **0** / 10,438 | `matrices/normalforms.py`: `<module>` only | 4 | 3 tests (e.g. `test_pc_groups.py::test_exponent_vector`, 22 files recorded) have no `normalforms.py` module block in their record, and nor does any test of their file. The block runs at import. 1 file-level id (`test_rewriting.py`, which no longer imports). testmon's own run lists 5 collection errors (`test_coset_table.py`, …). ValueRTS: "module `sympy.combinatorics.fp_groups` no longer imports", full suite, 0 missed. |
| 22080 amazon-q-developer (verified) | 1 / 10,142 | `printing/pycode.py`: `_print_Mod` | 1 | `test_code_quality.py::test_files`, as 21370 |
| 24213 epam-ai-run-gpt-4o (verified) | **2** / 10,640 | `physics/units/dimensions.py`: `<module>` and many methods | 893 | 718 have records but none holds a changed block and no earlier test of their file does (e.g. `assumptions/tests/test_query.py::test_Add_queries`, 81 files recorded); 97 are the cache (e.g. `test_args.py::test_sympy__physics__control__lti__TransferFunction`); 78 are file-level ids (e.g. `core/tests/test_expr.py`). 17 collection errors are shown by testmon's own run. ValueRTS: "module `sympy.core.trace` no longer imports", full suite, 0 missed. |
| 24066 mini-Llama-4-Maverick (verified) | 27 / 10,622 | `physics/units/unitsystem.py`: `_collect_factor_and_dimension`, `get_dimensional_expr` | 1 | `test_code_quality.py::test_files`, as 21370 |

## Part 2. One row per limitation

"Selection" means `impact.py` and what it calls at selection time, including `importstate.py`'s snapshots, which are
taken when selecting. "Recorder" means `covplugin.py`, `record.py`, `forkrec.py` and the map they write. Line numbers
are v2.5.1's.

| # | Limitation | Where in the code | Smallest change that would fix it | Recorder or selection | Risk: new misses / cost | Confidence |
|---|---|---|---|---|---|---|
| 1 | pylint base-copy defect (`PYLINTRC`, `MANAGER` differ between the recorded copy and the working tree) | `importstate.base_snapshot` (importstate.py:867–955): `git archive rev <tops>` (:879) exports the package directories only, so the root `pylintrc` is missing and PYLINTRC is `None` in the base. `UNKNOWN` (:617): a value over the budget is always "changed", so `MANAGER` always counts. Called from `impact._import_state_effect` (impact.py:723). | (a) Export the repository root's top-level files with the package directories, so the base snapshot sees the same config files as the tree. (b) For `<unknown>` on both sides, compare the type and a bounded summary instead of always counting it changed. | Selection (the snapshot is taken at selection time) | Misses: (a) none expected, since it makes the base copy more faithful; (b) a real change inside a large value could be missed, so (b) needs care. Cost: down. Stored probe (V251_EVAL.md 6a, COST_BREAKDOWN.md 6): 12 of 40 B1b pylint rows drop from the full suite to 6–652 tests; 5 B3 pylint cases from 100% to 3.1–8.9% of time. The probe did not score misses: B1b pylint has no incomplete counted row, and for the 5 B3 cases whether the reduced selection still holds every broken test was not stored. | High on the cause (both values were checked). Medium on (b). |
| 2 | Changes outside function bodies: changed signature, method added or removed, class attribute read only by an outside library, module that fails on a later import | `impact._selection` (impact.py:1027–1046) sends any changed line outside a function to `module_level`; its effect is then read only from the import-time comparison (`_import_state_effect`, :723–790; readers by name, :1110–1180, over map files only). A change that alters no compared value, or a value read only by code outside the map (a library), selects nothing beyond the changed functions. | When a file has statement-level edits and the import-time comparison ties none of its changed values, add the tests whose recording ran code of that file. The code already exists as the `_off("snapshot")` branch (impact.py:1084–1090), used there **instead of** the snapshot; here it would be used **in addition**. About 10 lines. | Selection | Misses: none (it only adds). Cost: up, see Part 3. The simulated rule (R2) is an upper bound: it adds the tests for every file with a change outside function bodies, whether or not the snapshot tied it, because stored rows keep changed-value counts per row, not per file. | High that it only adds; medium on how much the narrower rule saves against R2 |
| 3 | Dunder names not compared | `importstate._snapshot_main`, importstate.py:601: `if k.startswith("__") and k.endswith("__"): continue`; class-level `IGNORED_CLASS_KEYS` | Compare module-level dunders except a short deny-list of per-run values (`__file__`, `__cached__`, `__loader__`, `__spec__`, `__builtins__`, `__path__`) | Selection (snapshot) | Misses: none. Cost: up where a widely read dunder changes (`__version__` read in a conftest selects every test). 25 of 809 pairs change a module-level dunder (DUNDER_GAP.md b). Known misses it would fix: the packaging experiment (DUNDER_GAP.md a) and B1b xarray-4911 (`__doc__`, an excluded instance). **Not simulated**: the snapshot's values are not stored per name, so the change in selection cannot be computed honestly without new snapshots. | Medium |
| 4 | sympy (Part 1a): records depend on sympy's per-file cache; 23534's test-module import-time calls | Not a code defect: the map records what ran in each test, and sympy's cache makes that order-dependent. The selection side is `impact._selection` / `_DepView.reaches` (impact.py:252–290). | (a) Selection: when a test holds a changed function, also select the other tests of its test file (R4, simulated, sympy only). (b) Recorder: clear sympy's cache before every test while recording, so every record holds what the test needs. (c) For 23534's kind: select test files that call a changed function at module level (name-based, as `_Naming` already does for test-support code). | (a), (c) selection; (b) recorder | (a) Misses: none. Cost: up (Part 3). As written it is sympy-specific; applied to every project its cost was not simulated. (b) needs every sympy map recorded again, recording slows, and it cannot be simulated. | High on the cause (7 of 8 cases); medium on the fix's cost outside sympy |
| 5 | Selection memory on large maps (sqlalchemy, about 11.6 GB) | The map is read whole with `json.load` (impact.py:74, `_asset`) and walked through `_DepView` (impact.py:252). The 11.6 GB (SQLALCHEMY_OOM.md) is the B1 worker's peak while it runs **all six tools'** selection in one process; ValueRTS's own share was not measured. | Load the map into a compact form: intern file names, and keep each test's functions as integer ids into one shared table. Selection-side loader only, the same sets as today; or write that form at recording time (recorder, plus a one-off deterministic conversion of stored maps, no re-recording). | Selection (loader) or recorder (format) | Misses: none (same sets). Cost: memory down; latency about the same. | Medium: the saving is not measured (loading the 760 MB map needs more than the 2 GB a side job may use) |
| 6 | Tests that share work (sphinx shared builds, saved build environments) | Not one function. The recorder credits a shared build's work to the first test that builds it (`shared_result` / testroot session directories); later tests reuse the built environment, so their records lack that code (MISS_DIAGNOSIS_B3.md: 1,226 of 1,715 sphinx missed tests). | (a) Selection: when one test of a build group is selected, select the whole group (R6, simulated; groups from sphinx's own markers, `b3_missdiag.group_of`). (b) Recorder: record with shared builds turned off, so each test builds its own. | (a) selection, but it needs knowledge of sphinx's markers (a project hook); (b) recorder | (a) Misses: none; cost up a lot (Part 3). (b) every sphinx map recorded again; recording slower; not simulated. | High on the cause; medium on (a) as a general rule |
| 7 | Other cheap items seen in the results (not searched for) | (i) `testimports` name collision: any test-side file reachable from `conftest.py` that names `cli` makes a change to `datasette.cli:cli` select every test (DATASETTE_V25.md); `impact._test_side_imports` / `_helper_names`. (ii) The full-suite shortcut depends on recorded durations (`EARLY_FULL_SHARE`, impact.py:1059–1066): a pair near 90% flips between recordings. (iii) Recorder: forked workers end with `os._exit` and skip the tests' exit handlers, leaving temp files (13 GB in datasette's TMPDIR); `forkrec.py`. (iv) Recorder: it waits on its workers with no time limit (`PROVISO_RECORD_FILE_TIMEOUT` unset; a 4 h 45 min hang); `forkrec.main`, `record.forked`. | (i) Resolve a name to the module it is imported from before matching it. (ii) None needed for safety; report it. (iii) Run the exit handlers before `os._exit`. (iv) A default per-file time limit, marking an unfinished file's tests as always selected. | (i), (ii) selection; (iii), (iv) recorder | (i) Cost down, no new misses if the resolution falls back to today's match when unsure. (iii) None on results. (iv) A slow file gets more tests selected. | (i) medium; (iii), (iv) high |

## Part 3. What-if numbers (all simulations, from stored maps and selections)

**How it is simulated.** For each scenario row with a stored v2.5.1 ValueRTS selection, the script takes:
- the stored selection, cut to the row's universe by the pipeline's own rule (`PL.within`);
- the row's map and base outcomes (test times);
- the commit's or patch's changed Python files.

It then adds the tests a rule would add, and scores the row again by the visible rule against the row's own stored
missed tests. A rule only adds tests, so **no row can become incomplete; none did.** The rules:
- **R2** (row 2): for every source file with a change outside function bodies (`testmon_why.kinds_of_change`), every
  test whose record ran code of that file. This is an **upper bound** of the proposed rule, because it does not test
  "cannot be tied to a compared value".
- **R4** (row 4a): sympy rows only. The other tests of every test file in which some test's record holds a changed
  function.
- **R6** (row 6a): sphinx rows only. Every test in the build group (`b3_missdiag.group_of`, from sphinx's own markers)
  of a selected test.
- **R2+R4**: the selection-only round without the sphinx rule. **All three**: the union.

**Rows simulated:**
- B1: 1,048 scenario rows, all v2.5.1, from 11 projects.
  - dask, sphinx and xarray come from their own rows; the other 8 come from the ValueRTS-only redo.
  - sympy has 18 of 50 pairs so far, because its redo is still running.
  - sqlalchemy's 104 scenario rows are **not simulated**: its maps (718–769 MB) need more than the 2 GB a side job may
    use.
- held-out: 600 scenario rows.
- B1b: 270 rows, 159 counted (sympy has no B1b rows).
- B3: 419 rows, 322 counted.

**Check of the reconstruction.** The cut selection has the stored size in:
- every B1b row and every B3 row;
- 570 of 600 held-out rows (the other 30 are urllib3 scenario F, where the cut has fewer tests);
- 889 of 1,048 B1 rows.

Where it differs:
- dask: 81 rows, a median 302 tests fewer and 7.6 points of time lower than stored; not traced.
- pylint: 78 rows, 10–11 tests fewer: the ids that name another tree (TREE_PATH_IDS.md).

None of these rows is incomplete, so completeness is not affected. There the added share may be slightly overstated,
because a test the stored count already held can be counted as added. All shares below are in the reconstructed frame,
before and after alike.

### Completeness (counted rows, visible rule) (sim)

| Benchmark | Rows | Incomplete now | Made complete by R2 | by R4 | by R6 | by R2+R4 | by all three | Made incomplete |
|---|---|---|---|---|---|---|---|---|
| B1 | 1,048 | 3 (sphinx S: fdf5411c1c32, dcfaa98e8072, 1156555fcc63) | 0 | — (no sympy miss) | 3 | 0 | 3 | 0 |
| held-out | 600 | 0 | — | — | — | — | — | 0 |
| B1b | 159 | 0 | — | — | — | — | — | 0 |
| B3 | 322 | 24 (sympy 8, sphinx 16) | 9 | 7 of sympy's 8 | 12 of sphinx's 16 | **15** | **23** | 0 |

B3 missed tests: 2,164 now; 1,094 left with R2; 690 left with R2+R4; 1 left with all three (sphinx-10673 cortexa).

Case by case in B3:
- **R2** completes 7 sphinx cases (10323 gpt-4o, 10449 lingma-72b, 10673 blackbox, 10807 sweagent and autocoderover,
  11510 glm-4.5, 9902 honeycomb) and 2 sympy cases (21932 sweagent, 22402 OpenHands). These are the cases whose patch
  changes something outside function bodies. The 9 sphinx cases whose patches change only function bodies, the
  shared-build cases, are untouched.
- **R4** completes every sympy case but 23534. 23534 is complete with R2+R4: R4 leaves 7 tests, R2 leaves 6.
- The B1 sphinx miss in 1156555fcc63 is the order-dependent test that every tool misses (MISS_DIAGNOSIS_SPHINX.md). R6
  "completes" it only by selecting 100% of the time.

### Cost: share of test time and of tests (sim)

Mean over rows, with the median in brackets; percent of the universe's test time.

| Benchmark | Time now | R2 | R2+R4 | All three | Tests now → R2+R4 → all three |
|---|---|---|---|---|---|
| B1 | 36.9 (19.5) | 45.7 (29.6) | 45.8 (29.6) | 48.2 (43.3) | 29.0 → 37.4 → 41.1 |
| held-out | 12.1 (2.1) | 32.1 (9.5) | 32.1 (9.5) | 32.1 (9.5) | 8.4 → 19.3 → 19.3 |
| B1b | 48.3 (34.1) | 56.1 (55.3) | 56.1 (55.3) | 63.5 (65.2) | 32.5 → 43.2 → 63.0 |
| B3 | 45.2 (27.5) | 50.0 (41.3) | 52.7 (48.6) | 56.0 (54.5) | 34.6 → 44.0 → 52.9 |

Where the cost lands (mean share of time now → with every applicable rule):
- **R2:**
  - held-out boto3 2.0 → 91.5 (its commits often touch module-level code that every test ran);
  - networkx 3.5 → 12.3, urllib3 21.2 → 28.7, fsspec 14.2 → 23.5;
  - B1 loguru 42.6 → 57.4, pvlib 10.0 → 20.6, sqlglot 56.0 → 66.1, dask 36.4 → 47.2, pylint 41.3 → 51.1;
  - B1b xarray 36.6 → 47.1.
- **R4** (sympy rows): B3 sympy 36.2 → 45.4 (median 3.4 → 22.3); B1 sympy 33.1 → 38.7 (median 3.4 → 5.3).
- **R6** (sphinx rows): B1 sphinx 39.9 → 71.7 (median 20.5 → 62.0); B1b sphinx 45.4 → 63.3; B3 sphinx 49.7 → 65.3.
  2 of B1 sphinx's 3 incomplete rows reach 100%.

**What this says.** R2 completes 9 of the 24 incomplete B3 cases. It completes nothing on B1, held-out or B1b, where
nothing is incomplete outside sphinx, and it costs 5 to 20 points of mean test time there. The narrower rule (only
files whose change the snapshot cannot tie to a value) would cost less, by an amount not simulated. R4 is the cheapest
completeness gain: 7 sympy cases for about 9 points of sympy's time. R6 makes sphinx selections close to the full
suite.

**Not simulated (no number given):**
- sqlalchemy (the map's size);
- row 1 beyond the stored probes in Part 2;
- row 3 (dunders);
- row 5 (memory);
- the recorder variants of rows 4 and 6;
- R4 on projects other than sympy;
- the narrower R2.

## Part 4. Cost of a fix round

Assumed: one new version with the selection-only fixes of Part 2. These are rows 1, 2 (the narrower rule), 3, 4a,
5 (the loader) and 7(i). Machine time only: writing and testing the version is not estimated here.

### Machine time to rerun selection from the stored recordings

Stored ValueRTS selection time on the v2.5.1 rows (`cost.json`; `selection_cold_s` includes the import-time snapshots,
which a new snapshot rule could not reuse):

| Benchmark | Rows | Selection time, cold (stored sum) | Notes |
|---|---|---|---|
| B1 | 574 rows, 12 projects | 2.4 h | sympy: 16 of 50 pairs in the sum; all 50 ≈ +0.7 h. sqlalchemy 0.3 h, but not on the side slice (below). |
| held-out | 300 rows | 0.2 h | |
| B1b | 270 rows | 0.8 h | sympy not run yet |
| B3 | 443 rows | 2.1 h | sympy 1.6 h of it |
| **All** | | **≈ 6.2 h** | |

Wall time:
- The v2.5.1 ablation, which re-selects from stored maps on the side slice, took 42 min for pvlib's 50 pairs × 11
  variants × 2 scenarios. It reuses each pair's base snapshot across variants. A rerun with a changed snapshot rule
  pays the cold time once per scenario.
- Estimate: **7–10 h on the side slice** (1 CPU, idle) for everything but sqlalchemy and the sympy maps, or 2–3 h on the
  main slice with 3–4 workers.
- sympy: B1's v2.5.1 sympy redo runs on the main slice. Its selections were not tried under 2 GB, so plan them on the
  main slice: about 2.5 h.
- **sqlalchemy** needs a quiet window with about 14 GB free. B1's worker peaked at 11.6–12.4 GB, and the ablation's
  6 GB unit was killed today. Its selections take about 0.5 h plus map loads, so allow about 1 h.
- Regenerating the reports: about 1–2 h, mostly side. That covers B1, B1b, held-out and B3, MISS_CAUSES,
  FILE_LEVEL_SCORING, IMPORT_TIME_SPLIT and COST_BREAKDOWN.

### What must be recorded again, and what cannot be reused

- **Recorded again: nothing** for the selection-only fixes. Maps, plain runs and confirmed failures stay.
- **Not reusable:**
  - every stored ValueRTS selection and its scores (new rows; the v2.5.1 rows stay as the frozen version's results);
  - the base-snapshot caches (rows 1 and 3 change the snapshot); rebuilding them is inside the cold time above;
  - ValueRTS's selection timings in END_TO_END and TOOL_COST.
- **The RQ2 ablation describes v2.5.1.** Either it is redone on the new version, or it is kept as v2.5.1's ablation
  with a note.
  - Redoing it costs roughly 12–15 h of side time for 11 projects (each project's v2.5.1 run took 8 min to 4 h).
  - sqlalchemy's ablation is still unrun: its 6 GB unit was killed at 17:23Z on 12-15.
- **Reused as they are:** testmon, NameRTS, EkstaP and TDAD rows; the traditional mode's selections, provided the new
  rules stay out of that mode (it returns the full suite before the import-time comparison, impact.py:1082).

### The queue (2026-12-15 19:30Z) and when a round could run

| Item | State | Expected end |
|---|---|---|
| Second window | closed; its follow-ups done (FINISH_CHECK_TIME be82e1eb, MISS_CAUSES 80616429) | — |
| B1 sympy ValueRTS-only redo (main slice) | 18 of 50 pairs | about 12-16 05:00Z |
| sqlalchemy tool rerun (`sqlarerun1p`, ranks 0–14: 15 pairs) | 5 of 15 by 19:17Z, about 1 h each (NameRTS and EkstaP set-up) | about 12-16 05:30Z |
| RQ2 ablation | done except sqlalchemy (unit killed at its 6 GB cap) | waits for a decision |
| NameRTS isolation (`nrisom-xarray-1`) | waiting for 18 GB free | after the sympy redo or the sqlalchemy rerun frees memory |
| **B1b sympy (v2.5.1, 25 instances)** | **did not run.** All 3 workers crashed at start on 12-15 13:12Z in `b1.skip_alarm` (`PL.WORK` is None: the path is reached only without `B1B_IDS`, which every earlier v2.5.1 B1b run set). The queue marked it done with 0 rows. | needs a harness fix, then about 10 h on the main slice |

**Selection-only round.** Say the new version is tagged at T0.
- The side-slice reruns can start at once, beside the sympy redo and the sqlalchemy rerun, and end about T0 + 10 h.
- sympy selections go on the main slice once the sympy redo ends (from about 12-16 05:00Z): about 2.5 h.
- sqlalchemy waits for the sqlalchemy rerun to end (about 12-16 05:30Z) and a quiet window: about 1 h. Then the
  reports: +2 h.
- With T0 = 12-16 12:00Z, the round ends about **12-17 00:00Z**, set by the side-slice reruns.
- B1b sympy is better run once, on the new version, than on v2.5.1 and then again.
- If the ablation is redone, add 12–15 h of side time, overlapping the above.

**With row 6 (sphinx) in the round:**
- **As the selection rule R6:** no extra machine time, but the cost in Part 3 (sphinx at 63–72% of the time).
- **As a recorder fix** (record without shared builds), every sphinx map is recorded again from the stored trees and
  environments. At the stored recording times:
  - B1 sphinx: 50 pairs, 1.4 h;
  - B1b sphinx: 85 instances, 2.2 h;
  - B3 sphinx: 56 instances, about 1.3 h at 84 s per row.
  - That is **≈ 5 h of recording on the main slice**. It can start after the sympy redo, so it adds about 5 h on the main
    slice beside the side-slice reruns. Recording with fresh builds will be slower than these stored
    times, by an amount not measured.
- **Row 4 as a recorder fix** (sympy's cache cleared before each test) would mean recording every sympy map again:
  - B1: 50 maps, 9–17 h at v2.5.1 and v2.3 recording times;
  - B3: 53 instances, about 39 h at the stored mean of 2,674 s;
  - **≈ 50–56 h**, which does not fit beside the queue this week. R4 (selection) gives 7 of the 8 sympy cases without
    it.

## Part 5. v2.6 Track A: F2 and F4 as written, and two narrower variants (SIMULATION, 2026-12-16)

**This is a simulation, not the real code.** It uses `fix_estimate.py whatif26` / `summary26`: F2 and F4 as written
are from 1fe4eaca, and the variants F2n and F4n were added in 8b396a47. Outputs: results/fix_estimate/whatif26_{b1,b1b,b3}.json
and summary26.json (as written: 8d9fe883, 13938fc6, 30232444, 8140dd01; with the variants: 1694946f, f9a600b0,
9b39c61b, 38e19d96). The method is Part 3's: each rule's tests are added to the stored v2.5.1 selection, and the row is
scored again by the visible rule. Held-out projects are not used (V26_ROUND.md).

**Rows simulated:**
- B1: 1,112 rows from 11 projects. sympy now has all 50 pairs. sqlalchemy's rows are not simulated: its maps are too
  large for the 2 GB side limit.
- B1b: 159 counted rows.
- B3: 322 counted rows, 24 of them incomplete before.

**The rules:**
- **F2 as written.** In each test file, the tests after the first test whose record holds a changed function.
- **F2n.** F2's tests, but only those whose record holds code of a module that holds a changed function.
- **F4 as written.** A changed signature or a removed function: the function's holders. A method added or removed, a
  class attribute, bases or decorators changed, or a class removed: the tests that ran the class's code. Module-level
  statements, or a top-level function or class added: the tests that ran the file's code.
- **F4n.** F4 without the file target for changed module-level statements. Those are left to the readers that the
  import-time comparison finds, which are already in the stored selection.

Shares are the mean share of test time per row, before → after, with the change in percentage points (pp). Ship rule
(b) allows at most +3 pp alone on the B1 development projects, and +5 pp for the version as a whole.

| Rule | B1 time share | B1b time share | B3 time share | B3 cases completed (of 24) | Complete cases made incomplete |
|---|---|---|---|---|---|
| F2 | 35.9 → 46.4 (+10.5) | 48.3 → 58.6 (+10.3) | 45.2 → 55.1 (+9.9) | 19 (sphinx 12, sympy 7) | 0 |
| F2n | 35.9 → 42.1 (+6.2) | 48.3 → 54.9 (+6.7) | 45.2 → 51.1 (+5.9) | 14 (sphinx 12, sympy 2) | 0 |
| F4 | 35.9 → 42.5 (+6.6) | 48.3 → 51.4 (+3.1) | 45.2 → 47.3 (+2.1) | 1 | 0 |
| F4n | 35.9 → 39.3 (+3.4) | 48.3 → 49.4 (+1.1) | 45.2 → 45.7 (+0.5) | 1 | 0 |
| F2 + F4 | 35.9 → 51.1 (+15.2) | 48.3 → 61.0 (+12.7) | 45.2 → 56.6 (+11.4) | 20 | 0 |
| F2n + F4n | 35.9 → 44.7 (+8.8) | 48.3 → 55.9 (+7.6) | 45.2 → 51.5 (+6.3) | 15 | 0 |

Medians on B1, in the same order: 18.8 → 46.4, 25.0, 25.3, 20.6, 55.6 and 29.5.

**Per B1 project (pp):**
- **F2:** dask +11.8, datasette +11.0, loguru +14.6, pvlib +1.6, pygments +0.6, pylint +12.9, seaborn +9.2,
  sphinx +26.9, sqlglot +6.1, sympy +13.9, xarray +7.5.
- **F2n:** dask +10.3, datasette +6.2, loguru +13.7, pvlib +1.4, pygments +0.1, pylint +10.0, seaborn +6.0,
  sphinx +4.3, sqlglot +4.1, sympy +4.9, xarray +7.1.
- **F4:** dask +8.9, datasette +6.2, loguru +9.9, pvlib +7.1, pygments +3.9, pylint +8.7, seaborn +5.0, sphinx +7.1,
  sqlglot +9.9, sympy +2.1, xarray +3.5.
- **F4n:** dask +3.8, datasette +2.2, loguru +7.8, pvlib +2.8, pygments +3.6, pylint +2.2, seaborn +2.4, sphinx +1.4,
  sqlglot +9.9, sympy +0.2, xarray +1.5.

**What it shows:**
- **No variant meets rule (b)'s 3 pp alone on B1.** F4n is the closest at +3.4 pp; F2n is +6.2 pp.
- **F2 completes cases in two projects.** 12 sphinx cases (tests sharing a build folder) and 7 sympy cases (the cache).
- **F2n keeps the sphinx cases but loses 5 of the 7 sympy cases.** In sympy, the later test that took a cached result
  does not run code of the changed module.
- **F4 and F4n each complete 1 B3 case.**
- **No rule makes a complete case incomplete.** These rules only add tests.
- **The real code may differ.** Track C measures the real code.
