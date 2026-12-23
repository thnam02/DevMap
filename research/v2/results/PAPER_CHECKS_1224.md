# Paper checks for the draft audit of 24 Dec

Written 2026-12-23 ~18:50Z (PC clock; the request is dated 24 Dec) by Claude for the user. Stored data only except item 1
(a toy run, allowed). No B1c row was read. Every script was committed before the numbers it produced; temporary trees
(the toy and its venv, in /dev/shm/pc1224) are deleted. Runs: nice 19, ionice idle, a 6 GB user scope; no timing
block was active before any step (no trackf-* unit; trackffinal and warmtiming idle shells). C: stayed at 12.23 GiB
free throughout.

Files: scripts `research/v2/papercheck1224_toy.py`, `papercheck1224_item2.py`, `papercheck1224_checks.py`,
`trackf_e2e.py`; outputs `results/papercheck1224/toy_result.json`, `results/papercheck1224/checks.json`,
`results/stats/papercheck1224_item2.json`, `results/TRACKF_E2E.md` + `results/trackf_e2e.json`, and the regenerated
`results/stats/CAUSES_ALL_TOOLS.md`, `AFFECTED_VS_FAILING.md` (19 Dec versions kept as `*_20261219.md`).

## 1. The other tools on an import-time change (measured, toy)

Toy (`papercheck1224_toy.py`, output `results/papercheck1224/toy_result.json`): `toyfmt/fmt.py` with `_iso`, `_us`,
`_us_v2`, `FORMATS = {"iso": _iso, "us": _us}`, `render()` reading `FORMATS`, `plain()`; tests
`tests/test_render.py` (test_render_iso, test_render_us: call render), `tests/test_plain.py` (calls plain only),
`tests/test_unrelated.py` (imports nothing). **Change A**: `"us": _us_v2` (module level only). Control **change B**: the
body of `_us`. After either change only `test_render_us` fails. Tools run as the harness runs them: testmon 2.2.0
(pytest 9.1.1, coverage 7.10.7) via pipeline.testmon's record command and pipeline.testmon_select's `--co --testmon
-p collected`; NameRTS (f1acdae) via namerts_driver.py with NAMERTS_WORKERS=2 (its own isolation mode); EkstaP via
ekstap_driver.py. Throwaway Python 3.12 venv with the packages copied from ~/proviso-work/venv (no download), deps
`nr-deps-3.12` read only.

| Tool | Change A (FORMATS) selects | Change B (body of _us) selects |
|---|---|---|
| testmon 2.2.0 | test_render_us, test_render_iso, **test_plain** (3 of 4 tests) | test_render_us |
| NameRTS (own mode) | tests/test_render.py (both its tests) | tests/test_render.py |
| EkstaP | tests/test_render.py, **tests/test_plain.py** | tests/test_render.py, tests/test_plain.py |

Why, from each tool's source:
- **testmon** (site-packages/testmon, 2.2.0): `process_code.py` 149-151 turn every function body *and the module body*
  into blocks; 178-184 a block runs from its first statement to `end`; 202 the module is dumped with `end = len(lines)`,
  so the module block spans the whole file and its code is the module's top level with function bodies replaced
  (here it holds `Assign(Name('FORMATS') ... Name('_us'))`). `create_fingerprint` 297-302 puts a block into a test's
  fingerprint when a covered line lies inside it, so **every test that ran any line of fmt.py carries the module
  block**; `match_fingerprint` 280-283 calls the test affected when any recorded checksum is gone; `testmon_core.py`
  360-361 takes those as the affected tests. The toy's records: test_plain has 2 blocks of fmt.py (module + plain);
  change A alters only the module block (`blocks_changed_A`), change B only `_us`'s.
- **NameRTS** (`NameRTS/src/namebdp.py`): 717 candidates are EkstaziP's file-level selection; 806 module and class
  local variables (here `FORMATS`) get their own checksums; 819 the modified elements are the new checksums not in the
  cache; 881 a test file is selected when the checksums it reaches by name propagation meet them (config.py 83:
  `SELECT_USE_PARALLEL = False`, so 881 not 867). Its log for A: modified element `toyfmt/fmt.py <module>
  local_variables FORMATS`; test_render.py reaches it through `render`'s body name `FORMATS` (6 of 17 checksums),
  test_plain.py does not (2 of 17). For B: `_us`, reached from test_render.py through FORMATS's names.
- **EkstaP** (`NameRTS/src/framework.py`): 296 changed files by checksum; 368 each test file's dependency files from
  its import graph and the dynamic import record; 378-380 a test file is affected when any dependency file changed;
  383 the selection. fmt.py changed, both importing files run.

**Why testmon runs more test time than ValueRTS on B1's import-time commits.** The draft's figures are found:
`results/b1/import_time_split.json`, every B1 change that touches import-time code (372), scenario S, median share
ValueRTS 20.1% against testmon 36.1% (means 39.2% / 46.4%); on IMPORT_TIME_SPLIT.md's common set (328) the medians
are 20.4% / 46.5% (`checks.json` "1b"). From testmon's source: an import-time change edits the module block, and the
module block is in the fingerprint of every test that executed any line of that file (lines 202, 297-302 above), so
testmon re-runs every test that ran any code of a changed module, whether or not it reads the changed value; ValueRTS
selects the tests that read the changed value. Testmon's block code also carries its index (`str(self.counter)`,
line 181), so adding or removing a function changes every later block (results/b3/TESTMON_WHY.md).

## 2. CAUSES_ALL_TOOLS.md and AFFECTED_VS_FAILING.md with NameRTS's final rows (recomputed)

`papercheck1224_item2.py` runs stats_causes.py and stats_affected.py unchanged (PART8_PLAIN=1, as on 19 Dec; the fair
pass's file is not on this machine) with NameRTS's entry replaced by the isolated one where namerts_final.py uses it
(378 B1 S, 378 B1 F, 131 B1b, 173 B3 pair-scenarios; 30+30 B1 isolated runs gave no selection and keep the stored
entry). Check first: the same pipeline without the replacement reproduces both 19 Dec files exactly, except the
reconciliation's "r1 isolated" column (the PC's isolation file now also holds seaborn and sphinx). Kept: 
`CAUSES_ALL_TOOLS_20261219.md` (fc4f94fb9), `AFFECTED_VS_FAILING_20261219.md` (c2f58601b); the 19 Dec JSONs untouched,
the new ones `explore_part8_*.namerts_final.json`.

Incomplete cases (visible rule) and diagnosed (= incomplete less "not diagnosed"):

| Tool | B1 | held-out | B1b | B3 | All (19 Dec) | Diagnosed (19 Dec) |
|---|---|---|---|---|---|---|
| ValueRTS v2.6.0 | 3 | 0 | 0 | 24 | 27 (27) | 24 (24) |
| testmon | 17 | 0 | 3 | 58 | 78 (78) | 57 (57) |
| NameRTS | 26 (27) | 0 | 12 (11) | 48 (50) | **86 (88)** | 13 (13) |
| EkstaP | 10 | 0 | 4 | 5 | 19 (19) | 5 (5) |
| all | | | | | 210 (212) | 99 (99) |

NameRTS's new incomplete cases have no stored diagnosis (73 not diagnosed, was 75).

Affected-tests rows for NameRTS (per test = per file for NameRTS, which selects files; 2x2 tables of
AFFECTED_VS_FAILING.md): **B1: 994 pair-scenarios, safe by both 739, affected only 15, failing only 234, neither 6, not
computable 220** (19 Dec: 1150 / 745 / 15 / 379 / 11 / 64). B3: 274 / 199 / 13 / 33 / 29 / 40 (306 / 203 / 13 / 54 / 36
/ 8). B1b: 24 / 20 / 1 / 1 / 2 / 143 (119 n/c). **Breaking pair-scenarios safe by affected tests and still missing a
failing test, B1: 15 / 98 = 15.3%** (19 Dec 15 / 120 = 12.5%).

**Not established**: the affected-tests measure for isolated entries. It needs `skipped_func` (tests of ValueRTS's map
reference the tool skips); the isolated entries do not carry it and the rows store only reference counts. It is
inferred where the selections allow (same files 254+255 B1, 134 B3; superset of a safe selection 49 B1, 1 B3; subset of
an unsafe one 4 B1) and otherwise not computable (156 B1, 32 B3 "files differ"; 38 B1, 131 B1b, 6 B3 without a
single-process count). Computing it needs the fair pass (maps decoded), not run.

Figures moving more than 0.5 points against 19 Dec (all NameRTS; ValueRTS, testmon, EkstaP unchanged): B1 breaking
safe-by-affected-and-incomplete 12.5% -> 15.3%; B3 4.2% -> 4.7%; incomplete cases safe by affected tests B1 57.7% ->
71.4% (15/26 -> 15/21), B3 26.5% -> 30.9%; NameRTS on B1 safe pair-scenarios F all 67.3% -> 77.1%, S all 64.9% -> 74.6%,
S breaking 50.0% -> 62.2% (F breaking 81.2% unchanged); reconciliation r1 isolated column 100/100 -> 219/222 (98.6%).
Most of these moves come from the smaller denominators (isolated entries not computable), not from changed verdicts.

## 3. NameRTS's own ground truth: 89.7% of 399, 99.5%, sphinx 25 -> 47 (recomputed)

- "89.7% of 399" = r1 one process, pooled 358/399, and "99.5%" = r2 published 398/400: the reconciliation table of
  `results/stats/AFFECTED_VS_FAILING_20261219.md` (stats_affected.py reconcile, B1 F, NameRTS's 8 projects, its
  ground truth `NameRTS/ground truth/gt_*.json`, its published selections `results/rq1/namerts/*.json`).
- "sphinx from 25 to 47 of 50" = `results/stats/NRISO_SPHINX.md` (r1, F: one process 25/50, isolated 47/50).
- On the final rows (`results/stats/papercheck1224_item2.json` "r1_final": the isolated F selection where usable,
  else the stored single-process one): **382 / 399 = 95.7%** (222 isolated, 219 safe; 177 single-process, 163 safe; one
  dask commit has no stored selection). Published: 398 / 400 = 99.5% (unchanged). Per project: dask 46/49, loguru 50/50,
  pvlib 50/50, pylint 49/50 (one process is its own mode), seaborn 50/50, **sphinx 47/50** (all isolated; unsafe
  342b30e1de39, c76c2ad63c17, f578eedb106f), sympy 43/50 (single-process, isolation not run for memory), xarray 47/50
  (the 3 unsafe are single-process). The 89.7% stays correct as a figure for the single-process runs only.

## 4. datasette: testmon's 29.3 s and 31.2 s recordings against the 74 s suite (stored)

Source: `results/trackf/recordings.jsonl`, the kept pytest output of the 31.2 s run, the 20 Dec diagnosis databases
(`checks.json` "4").
- **31.2 s** (block R20261221T031333Z): pytest exit 3, INTERNALERROR after **500 tests run** (1 failed, 494 passed,
  2 skipped, 3 xpassed; progress 15-17% of 2,853 collected): `FileNotFoundError` in coverage's restart
  (`testmon_core.get_batch_coverage_data` -> `cov.start()` -> `os.path.abspath`), the process's working directory
  having been removed by a test. **Recorded**: testmon writes coverage per batch of 250 tests (`TEST_BATCH_SIZE = 250`;
  saved in `pytest_runtest_logreport` when a batch closes); the failure is in the restart at the second batch's
  close, so by its source the first 250 were written and tests 251-500 lost. The database was not kept (Track F removes
  the block's work folder), so the recorded count is **not established from data**.
- **29.3 s** (block R20261220T115631Z, open-file limit 1024): no pytest output kept (the keep rule came on 21 Dec);
  tests run and recorded are **not stored**. NIGHT_WATCH_1221 (03:25Z) calls it "of the same kind".
- **Plain suite 74 s** (R20261220T191943Z, 73.9 s): 2,798 tests counted (2 failed, 2,775 passed, 6 xfailed, 15 xpassed;
  55 skipped not counted), one process.
- Difference: both testmon recordings are truncated runs (about 500 of 2,853 tests), not recordings of the suite. A full
  testmon recording exists only from the diagnosis (`ds_suite_diag.py`, same tree, 20 Dec): 2,853 test executions
  (= 2,798 + 55 skipped), 1 failed, at open-file limits 1024 and 10240; its time is not stored.

## 5. Track F end-to-end figures (recomputed; report committed)

`results/TRACKF_E2E.md` (25b5f3528) from `trackf_e2e.py` (11eb7ded8): Track F rows.jsonl (+ rows_makeup.jsonl for
testmon on pygments and sqlglot, rows_v262.jsonl), 608 B1 S items, test_s and universe_s from the counted rows (Track E
v2.6.0 rows for ValueRTS, stored v2.5.1 rows for testmon). All draft figures reproduce, **with ValueRTS's per-change
time** (`per_change_s`, the cold call less its per-base parts):

| | ValueRTS v2.6.0 per change | ValueRTS v2.6.0 cold incl. base | testmon |
|---|---|---|---|
| median / mean end-to-end share | **23.0% / 37.6%** | 31.7% / 46.0% | **22.4% / 43.3%** |
| commits over 100% | **96** | 133 | **78** |
| selection median / mean, s | 1.840 / 3.332 | 5.787 / 10.977 | 1.930 / 17.962 |
| faster / slower than testmon | **336 / 272** | 276 / 332 | |

PLAN.md ("Cost") says the end-to-end share uses the cold incl. base variant; on that variant ValueRTS is slower than
testmon on more commits (332 of 608). v2.6.2 gives the same picture (23.0% / 37.6%, 97 over 100%; cold 32.3% / 45.7%).
Split by suite size (terciles of universe_s: < 69.4 s, 69.4-315.8 s, >= 315.8 s), median per change / cold / testmon:
23.9 / 47.2 / 19.6%; 27.4 / 30.6 / 60.8%; 12.1 / 14.2 / 15.7%; per project in the report.

## 6. B1 pairs from NameRTS's published list (confirmed, file)

`results/papercheck1224/checks.json` "6": **8 of the 12 B1 projects** (dask, loguru, pvlib, pylint, seaborn, sphinx,
sympy, xarray): all 50 counted pairs of each are in NameRTS's `dataset/commit_pairs_<project>.json`, in its published
selections (`results/rq1/namerts/NameBDP_RTSTest_*.json`) and its ground truth, and our parent equals its
`true_parent` on 50 of 50. The other 4 (datasette, pygments, sqlalchemy, sqlglot, 52 pairs each) are not NameRTS
projects.

## 7. Reconciliations (recomputed, `checks.json` "7")

- B3 45.5% vs 40.0%: 45.5% is ValueRTS v2.6.0's mean over all 322 counted cases (V26_RESULTS.md B3 table, the
  order-in-file comparison; PAPER_CHECKS A2); 40.0% is LINE_LEVEL_ESTIMATE.md / PRECISE_READERS.md, paired with testmon,
  only the 288 cases where testmon has a share and the trace reproduced (289 with a testmon share give 39.9%).
- B1 1,216 vs 1,166: 1,216 = 608 pairs x 2 scenarios (S, F); 1,166 = those with an affected-tests reference for
  ValueRTS (AFFECTED_VS_FAILING: 50 not computable: 48 scored without a reference, 2 pairs' new map missing).
- B1b 147 of 158 vs 155 of 167: NAMERTS_FINAL counts breaking cases: 147 complete of 159 breaking cases where NameRTS
  ran (175 breaking less 16 not run; one of the 17 not-run cases is not breaking, so "158" should be 159). NAMERTS_PAIRED's
  A1 counts every case both tools ran, 167 = 159 breaking + 8 not breaking, and a case with no failing test is complete:
  155 = 147 + 8.

## 8. Status (stored)

- **The six B3 testmon rows (xarray-6744 x4, sphinx-9602, sphinx-10757): rerun not done.** lanes/b3tm_after.sh ran
  b3_testmon_rerun.py twice; both exited 1 with nothing applied (18 Dec 13:13Z; 20 Dec 07:24Z: `AttributeError:
  'NoneType' object has no attribute 'step'` in b3.base_tree). No results/b3/testmon_rerun.jsonl, no row with
  `testmon_rescored`, none in b3/superseded.jsonl. The rows stand as stored: the four xarray-6744 cases select all
  11,666 tests; sphinx-9602 (gemini-2.5-pro) and sphinx-10757 have testmon selection errors counted as caught by the
  session rule.
- **TDAD (v2.5.1 rows, as run with its cap 50, visible rule): complete rows only on held-out** (S and F, 300 of 300).
  Elsewhere sympy is missing everywhere (TDAD's test linking out of memory, over 23 GB) and 20 B1 sphinx pairs
  (OSError 28, no space left on device).

| Benchmark | Cases with TDAD / counted | Complete / breaking with TDAD (breaking) | Share of test time mean / median |
|---|---|---|---|
| B1 S | 538 / 608 | 17 / 99 (116) | 3.9% / 0.5% |
| B1 F | 538 / 608 | 3 / 11 (18) | 8.0% / 1.9% |
| B1b R | 159 / 184 | 50 / 150 (175) | 4.52% / 2.25% |
| B3 A | 199 / 322 | 42 / 199 (322) | 5.4% / 2.8% |
| held-out S | 300 / 300 | 2 / 17 (17) | 2.45% / 0.08% |
| held-out F | 300 / 300 | no breaking case | 4.7% / 0.1% |
