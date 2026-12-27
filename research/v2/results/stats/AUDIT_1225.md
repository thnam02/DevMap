Scoring rule: missed_visible (visible rule) is the main rule; the original rule (missed) is given beside it in brackets. Items 2, 3c, 5 and 6 report no completeness, so the rule applies to item 4 only.

# Paper audit follow-ups, 25 Dec 2026 (items 2-6)

Written 2026-12-25T14:20:39Z by `research/v2/audit_1225.py` from stored rows, maps, selection side files and databases (opened read-only). No tool or test run, no row changed, no src change. Numbers: results/stats/audit_1225_<part>.json.

## 2. X3 compile check on the v2.6.0 default rows (rerun-v2.6.0)

Check: stats_explore.classify_one (full=True), STATS.md X3's code, unchanged; the frame is the B1 pair-scenarios whose v2.6.0 ValueRTS entry has skipped_func > 0; the selection is the stored v2.6.0 list (selections_rerun, key v2.6.0); the map is the one the rerun used (row rerun.map). dc_engine read from /home/thnam/proviso-dev/src/dc_engine/impact.py (ValueRTS's own verdict, _func_code).

| | expected | now (v2.6.0 rows) | earlier X3 (v2.5.1 rows, 2026-12-17) |
|---|---|---|---|
| pair-scenarios in the frame | 130 | 130 | 131 |
| classified (errors) | | 130 (0) | 131 |
| skipped tests, stored skipped_func | 119,146 | 119,146 | |
| skipped tests, recomputed | | 119,146 | 119,151 |
| recomputed = stored, pair-scenarios | | 130 of 130 | 129 of 131 |
| every modified function a skipped test reached unchanged after compilation: pair-scenarios | | 130 of 130 | 131 |
| same: tests | | 119,146 of 119,146 | 119,151 |
| failing tests among the skipped | | 0 | 0 |
| pair-scenarios with a confirmed failing test | | 25 | 25 |
| ValueRTS verdict vs independent check, functions disagreeing | | 0 | 0 |

Frame against the earlier run: only in the earlier frame: sphinx f3e8999a5336 S; only now: none.

| Project | pair-scenarios now / earlier | skipped now (stored) / earlier | all unchanged now | with a failing test |
|---|---|---|---|---|
| dask | 10 / 10 | 20,802 (20,802) / 20,802 | 20,802 | 0 |
| datasette | 10 / 10 | 643 (643) / 643 | 643 | 2 |
| loguru | 21 / 21 | 14,939 (14,939) / 14,939 | 14,939 | 1 |
| pvlib | 20 / 20 | 1,019 (1,019) / 1,019 | 1,019 | 6 |
| pygments | 2 / 2 | 342 (342) / 342 | 342 | 0 |
| pylint | 11 / 11 | 565 (565) / 565 | 565 | 1 |
| seaborn | 14 / 14 | 2,682 (2,682) / 2,685 | 2,682 | 4 |
| sphinx | 9 / 10 | 3,871 (3,871) / 3,872 | 3,871 | 1 |
| sqlalchemy | 7 / 7 | 48,601 (48,601) / 48,601 | 48,601 | 1 |
| sqlglot | 6 / 6 | 2,640 (2,640) / 2,640 | 2,640 | 1 |
| sympy | 15 / 15 | 2,421 (2,421) / 2,421 | 2,421 | 8 |
| xarray | 5 / 5 | 20,621 (20,621) / 20,622 | 20,621 | 0 |

## 3. pygments 4a8a7b2c28b4, scenario S

(a) The three changed import-time values account for 237 of the 240 selected tests: 235 read `pygments.styles:STYLES` and `pygments.styles:_STYLE_NAME_TO_MODULE_MAP`; 2 are selected for the new source file (a text match on `__import__` in two data files) and 3 are always-run tests with no map record (scratchpad PYGMENTS_EXAMPLE_4a8a7b2c.md, a rebuilt attribution, not stored reasons).

(b) The stored changed values: `pygments.styles:STYLES`, `pygments.styles:STYLE_MAP`, `pygments.styles:_STYLE_NAME_TO_MODULE_MAP` (STYLE_MAP has no package-side reader).

(c) Universe 5,295 (base_outcomes.json, every test passed at the parent) against 5,270 test names in testmon's stored database `pygments/b1/4a8a7b2c28b4/testmondata` (metadata tests_all 5270; pygments was not re-recorded on 24 Dec). The 25 is a net figure: **32 universe tests are not in the database** and **7 database tests are not in the universe** (5,295 - 32 + 7 = 5,270).

- 32 not run under testmon (data-file tests of files without an extension): all are tests/examplefiles data-file items whose file name has no dot (32 of 32). The harness leaves these files out of testmon's recording (pipeline.py, pygments `testmon_ignore_noext`: `--ignore=` for each, because pytest-testmon 2.2.0 raises IndexError in SourceTree.get_file, `filename.rsplit('.', 1)[1]`), and counts them as always selected by testmon: 32 of them are in the pair's testmon_always_added list (32 entries). Examples: `tests/examplefiles/antlr/antlr_throws::`, `tests/examplefiles/asc/id_ecdsa::`, `tests/examplefiles/control/control::`, `tests/examplefiles/doscon/session::`.
- 7 skipped at the parent by a mark, so the plain run's universe (passed tests) leaves them out while testmon's database keeps skipped tests: `tests/test_guess.py::test_filename_matching[srcinfo/c-intercal.SRCINFO]` (srcinfo example files: skip mark in all_example_files()); `tests/test_guess.py::test_filename_matching[srcinfo/compiler-rt.SRCINFO]` (srcinfo example files: skip mark in all_example_files()); `tests/test_guess.py::test_filename_matching[srcinfo/hunspell.SRCINFO]` (srcinfo example files: skip mark in all_example_files()); `tests/test_guess.py::test_filename_matching[srcinfo/thunderbird.SRCINFO]` (srcinfo example files: skip mark in all_example_files()); `tests/test_guess.py::test_guess_lexer_fsharp` (its function has @pytest.mark.skip(reason="This is identified as T-SQL")); `tests/test_guess.py::test_guess_lexer_hybris` (its function has @pytest.mark.skip(reason="This is identified as Python")); `tests/test_guess.py::test_guess_lexer_matlab` (its function has @pytest.mark.skip(reason="This is identified as MIME")).
- Parametrised ids that differ between the runs, tests erroring at collection: none (every other id matches by name).

## 4. LINE_LEVEL_ESTIMATE with testmon's 24 Dec re-recorded entries

_An estimate that borrows testmon's line data; not a ValueRTS result (PLAN.md 10b). Exploratory._

Re-recorded cases: B1 datasette, B1b sphinx and pylint-4339, B3 sphinx; 273 traced scenarios of them ({'B1 datasette: exact (side file)': 62, 'B1 datasette: no func-only tests': 42, 'B1b pylint-dev__pylint: no func-only tests': 1, 'B1b sphinx-doc__sphinx: bounded (side file not on this machine)': 57, 'B1b sphinx-doc__sphinx: no func-only tests': 28, 'B3 sphinx-doc__sphinx: bounded (side file not on this machine)': 65, 'B3 sphinx-doc__sphinx: no func-only tests': 18}); case scenarios whose testmon entry was replaced: {'B1 datasette S': 52, 'B1 datasette F': 52, 'B1b sphinx-doc__sphinx R': 85, 'B1b pylint-dev__pylint R': 1, 'B3 sphinx-doc__sphinx A': 84}. The trace's scoring context is not stored, so the dropped tests are re-scored from the trace row's v2.6.0 entry (script docstring). **Uncertain: the B1b and B3 sphinx traces ran on the cloud and their per-test side files (only_func) are not on this machine** (results/cloud/trace10 holds the rows only; ssh to the cloud did not answer), so for those rows the estimate is a range: **new** = the stored drop's tests the new testmon selection lacks (certainly dropped), **new, upper** = at most only_func-count tests dropped from the candidates, failing ones first, then the longest: the largest effect possible. B1 datasette and B1b pylint-4339 are exact (side files here). Check of the re-scoring on the 34 stored line entries that changed: selected equal 34, missed equal 34, missed_visible equal 34, largest time-share difference 0.0032 (B3 sphinx-doc__sphinx-9602::test/ A: stored 0.2221, re-scored 0.2253, ushare 43.77, plain 1677; B3 sphinx-doc__sphinx-9602::verif A: stored 0.2342, re-scored 0.2373, ushare 43.77, plain 1677). Rows whose line entry moved: 132. LINE_LEVEL_ESTIMATE.md is not regenerated (a re-scoring, not sim10's run); 'old' below is sim10's tables recomputed here on the stored rows (equal to the committed md).

**Points of share saved on function-body commits** (by-kind table, 'function body only': default mean minus line-level mean):

| Bench Sc | n | old: default / line / saved | new: line / saved | new, upper: line / saved |
|---|---|---|---|---|
| B1 F | 197 | 31.6% / 31.2% / 0.37 pp | 31.2% / 0.45 pp | 31.2% / 0.45 pp |
| B1 S | 197 | 29.6% / 29.2% / 0.39 pp | 29.2% / 0.47 pp | 29.2% / 0.47 pp |
| B1b R | 95 | 30.4% / 30.1% / 0.24 pp | 30.1% / 0.24 pp | 26.4% / 4.00 pp |

Mean test-time share, all rows (sim10's cost table; ValueRTS default -> line, testmon beside; p: A2's Wilcoxon, line variant):

| Bench Sc | old: ValueRTS / testmon / p | new: ValueRTS / testmon / p | new, upper: ValueRTS / p |
|---|---|---|---|
| B1 F | 38.0% -> 37.8% / 42.2% / 0.2563 | 38.0% -> 37.7% / 38.6% / 0.0551 | 37.7% / 0.0551 |
| B1 S | 34.5% -> 34.3% / 39.5% / 0.1074 | 34.5% -> 34.2% / 35.6% / 0.1104 | 34.2% / 0.1104 |
| B1b R | 43.5% -> 43.3% / 46.1% / 0.0033 | 43.5% -> 43.3% / 39.7% / 0.0000 | 40.5% / 0.2527 |
| B3 A | 40.0% -> 39.5% / 37.2% / 0.6071 | 40.0% -> 39.5% / 33.9% / 0.0000 | 37.7% / 0.0000 |

**Failing tests dropped**: 17 -> 17 (upper 18).

- new: no longer dropped: none; newly dropped: none
- new, upper: no longer dropped: none; newly dropped: B3 sphinx-doc__sphinx sphinx-doc__ A: tests/test_toctree.py::test_relations (testmon missed it too)

**Cases made incomplete** (counted breaking cases complete under v2.6.0 default minus those complete under the line-level estimate) [original rule in brackets]:

| Bench Sc | breaking | old | new | new, upper |
|---|---|---|---|---|
| B1 F | 18 | 0 [0] | 0 [0] | 0 [0] |
| B1 S | 116 | 0 [0] | 0 [0] | 0 [0] |
| B1b R | 175 | 0 [0] | 0 [0] | 0 [0] |
| B3 A | 321 | 2 [2] | 2 [2] | 2 [2] |

testmon entry validity in the trace rows: old {'valid': 1839, 'testmon entry not valid: error': 37}; new {'valid': 1839, 'testmon entry not valid: error': 37}.

Rows whose line entry moved (first 12):

- B1 datasette 7deb302aea0f S (exact (side file)): dropped 0 -> 9 (upper 9); share 90.4% -> 90.4% (upper 90.4%)
- B1 datasette 7deb302aea0f F (exact (side file)): dropped 0 -> 9 (upper 9); share 90.9% -> 90.9% (upper 90.9%)
- B1 datasette caf238aac86e S (exact (side file)): dropped 14 -> 205 (upper 205); share 82.6% -> 80.5% (upper 80.5%)
- B1 datasette caf238aac86e F (exact (side file)): dropped 14 -> 205 (upper 205); share 82.8% -> 80.8% (upper 80.8%)
- B1 datasette 266eaddb7370 S (exact (side file)): dropped 43 -> 857 (upper 857); share 99.0% -> 77.1% (upper 77.1%)
- B1 datasette 266eaddb7370 F (exact (side file)): dropped 0 -> 67 (upper 67); share 99.6% -> 99.5% (upper 99.5%)
- B1 datasette 926c6ed2cbc7 S (exact (side file)): dropped 0 -> 7 (upper 7); share 9.1% -> 8.9% (upper 8.9%)
- B1 datasette 926c6ed2cbc7 F (exact (side file)): dropped 0 -> 7 (upper 7); share 9.2% -> 9.0% (upper 9.0%)
- B1 datasette 15388328307d S (exact (side file)): dropped 0 -> 9 (upper 9); share 91.8% -> 91.8% (upper 91.8%)
- B1 datasette 15388328307d F (exact (side file)): dropped 0 -> 9 (upper 9); share 91.8% -> 91.8% (upper 91.8%)
- B1 datasette e429bd2efa5c S (exact (side file)): dropped 26 -> 149 (upper 149); share 21.2% -> 8.5% (upper 8.5%)
- B1 datasette e429bd2efa5c F (exact (side file)): dropped 26 -> 149 (upper 149); share 21.2% -> 8.5% (upper 8.5%)

## 5. B1c reruns per project and tool (FREEZE_20261224.md and the rows it names)

From results/b1c/freeze_20261224.json (2026-12-24T15:43:17Z); rule: B1C_PREREG.md, 'Which B1c row scoring reads' (user, 24 Dec 2026 ~07:55Z). Per pair and tool: **flag rerun** = the scored row replaced an earlier one after a flag (tools_pertool.jsonl / tools_superseded.jsonl kind [flag]; the md's 'scored rerun rows'); **after a harness fault** = an earlier row was superseded for a harness fault ([harness]); a pair can have both. Test-set (plain-run) reruns: results/b1c/<p>/superseded.jsonl, lines and distinct pairs.

| project | pairs | ValueRTS: flag rerun / after harness fault / any | testmon: flag rerun / after harness fault / any | plain run superseded: lines (pairs) |
|---|---|---|---|---|
| datasette | 55 | 37 / 21 / 45 | 46 / 21 / 48 | 2 (2) |
| loguru | 57 | 2 / 1 / 3 | 3 / 1 / 4 | 0 (0) |
| pvlib | 55 | 0 / 1 / 1 | 0 / 1 / 1 | 0 (0) |
| pygments | 57 | 0 / 2 / 2 | 0 / 2 / 2 | 0 (0) |
| pylint | 52 | 52 / 1 / 52 | 0 / 1 / 1 | 20 (10) |
| seaborn | 51 | 0 / 1 / 1 | 0 / 1 / 1 | 8 (8) |
| sqlglot | 57 | 0 / 0 / 0 | 0 / 0 / 0 | 0 (0) |
| sympy | 52 | 4 / 0 / 4 | 0 / 0 / 0 | 61 (56) |
| xarray | 56 | 12 / 2 / 14 | 0 / 2 / 2 | 8 (6) |
| dask | 58 | 12 / 0 / 12 | 5 / 0 / 5 | 103 (98) |
| sqlalchemy | 56 | 56 / 0 / 56 | 0 / 0 / 0 | 15 (8) |
| sphinx | 51 | 10 / 0 / 10 | 4 / 0 / 4 | 0 (0) |
| all | 657 | 185 / 29 / 200 | 58 / 29 / 68 | 217 (188) |

Why (pairs per recorded reason, all projects):

**ValueRTS**:

- 129: [flag] rerun per tool
- 40: [flag] pylint fails the 11 vs 31 rule
- 21: [harness] selection files overwritten: the NameRTS/EkstaP round
- 10: [harness] per-pair check read the CPU quota as raw text
- 4: [flag] sympy's 4 standing 31-worker ValueRTS rows were not among the compared projects
- 4: [flag] recorded with 31 workers under overload
- 4: [flag] overload check kind C
- 3: [flag] kind C, ValueRTS
- 1: [flag] kind C
- 1: [flag] correction of the line at 02:14:31Z

**testmon**:

- 47: [flag] testmon's recording short
- 42: [flag] rerun per tool
- 21: [harness] selection files overwritten: the NameRTS/EkstaP round
- 10: [harness] per-pair check read the CPU quota as raw text
- 4: [flag] recorded with 31 workers under overload
- 1: [flag] kind C

**Plain run (test set)**, per project:

- datasette: 2x TMPDIR=/tmp/... on the disk, not /dev/shm/proviso-tmp-datasette
- pylint: 13x harness fault: the environment check failed because B1's harness had installed the previous commit's pinned as; 7x machine type changed: run on the cloud's earlier machine
- seaborn: 8x machine type changed: run on the cloud's earlier machine
- sympy: 56x written on the pc; sympy moved to the cloud; 5x written on the cloud; the project runs on the pc
- xarray: 6x machine type changed: run on the cloud's earlier machine; 2x crashed twice
- dask: 98x written on the pc; dask moved to the cloud; 5x written on the cloud; the project runs on the pc
- sqlalchemy: 8x the project moves from the PC to the cloud; 7x written on the cloud; the project runs on the pc

## 6. B1: test time added by always-run tests whose body never ran in recording

How the map records them (covplugin.py v2.6.2, pytest_sessionfinish, about line 725): a test whose set-up failed (`_setup_failed`: a setup report that failed) or that was collected but never reported gets `{"funcs": [], "always": true, "ok": false, "unrecorded": true}`; impact.py's `dep.always` then selects it on any change. The map does not keep which of the two happened, so the figure below is **set-up failed or not reported** (uncertain split). ALWAYS_RUN_1225.md (always_run_1225.py) skips these entries (`unrecorded` -> continue); its share rule is used here: base seconds of selected tests that passed in the plain run over the row's universe_s, a full-suite selection counting 0; rows results/b1/<p>/rerun-v2.6.0 (v2.6.0 default), scenarios S and F; the row's rerun map.

| project | scenarios (full suite) | mean share | max share (at) | mean, non-full only | scenarios with any | unrecorded entries per map, mean / max | distinct tests selected |
|---|---|---|---|---|---|---|---|
| dask | 100 (18) | 0.000% | 0.000% (8639b6e7edbb S) | 0.000% | 82 | 35 / 35 | 35 |
| datasette | 104 (10) | 0.005% | 0.033% (c435a8003069 S) | 0.005% | 31 | 0.3 / 1 | 1 |
| loguru | 100 (18) | 0.000% | 0.000% (940b7cfea0be S) | 0.000% | 0 | 0 / 0 | 0 |
| pvlib | 100 (4) | 0.000% | 0.000% (b4916e11dd9a S) | 0.000% | 0 | 0 / 0 | 0 |
| pygments | 104 (5) | 0.017% | 0.029% (760627e5455f S) | 0.018% | 99 | 3 / 3 | 3 |
| pylint | 100 (10) | 0.692% | 1.521% (c23674554a7f S) | 0.769% | 60 | 22.8 / 30 | 30 |
| seaborn | 100 (6) | 0.000% | 0.000% (238603658164 S) | 0.000% | 0 | 0 / 0 | 0 |
| sphinx | 100 (6) | 0.000% | 0.000% (342b30e1de39 S) | 0.000% | 0 | 0 / 0 | 0 |
| sqlalchemy | 104 (18) | 0.023% | 0.189% (fe060eb8c4d4 S) | 0.028% | 86 | 401.1 / 1742 | 1746 |
| sqlglot | 104 (20) | 0.000% | 0.000% (7f1cf60c8848 S) | 0.000% | 0 | 0 / 0 | 0 |
| sympy | 100 (0) | 0.000% | 0.000% (d854b099d01c S) | 0.000% | 0 | 0 / 0 | 0 |
| xarray | 100 (16) | 0.000% | 0.000% (None) | 0.000% | 0 | 0 / 0 | 0 |

Entries found in the raw map text that did not decode as an unrecorded entry: 0.

