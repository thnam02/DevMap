# Numbers for the paper (24 Dec 2026)

**Scoring:** the visible rule is the main scoring (`missed_visible`: a test file that fails to import or collect counts as caught when the tool's own run of its selection shows the error; results/SCORING_VISIBLE.md); the original rule (`missed`) is given beside it wherever a completeness figure appears.

Written 2026-12-24T16:01:07Z by `research/v2/paper_numbers_20261224.py` (numbers: `results/PAPER_NUMBERS_20261224.json`). Stored data only: no tool, test or recording run; no row changed; **no B1c row read**.

**Source rows** (every item, unless it names others): the paper's case set (stats_ab.load: B1 608, B1b 184, B3 322, held-out 300), one row per case: **ValueRTS** = the v2.6.0 default rows (Track E, `rerun-v2.6.0/rows.jsonl` per benchmark/project), which equal the final tool's selections (cases without a Track E row: none); **testmon** = the counted entries with the 24 Dec re-recordings substituted (`results/b1/datasette/testmon-cwdguard-20261224/rows.jsonl`, `results/b1b/testmon-cwdguard-20261224/rows.jsonl`, `results/b3/testmon-cwdguard-20261224/rows.jsonl`: B1 datasette 52, B1b sphinx-doc__sphinx 85, B1b pylint-dev__pylint 1, B3 sphinx-doc__sphinx 84; other fields differing from the counted row: 0; re-recorded rows not in the case set: 0; B1 dask's 2 short pairs not re-recorded, flagged "testmon recording short"); **NameRTS** = the final rows (namerts_final.py: isolated entry where the pair has one, `results/namerts_isolation_full.json` and `results/cloud/nriso/*.json`; else the stored single-process entry; isolated scenario entries used: B1 S 378, B1 F 378, B1b R 131, B3 A 173); **EkstaP, traditional rule, TDAD** = the counted entries (`rows.w*.jsonl`, B1b/B3 rows as stats_ab). Statistics: stats_ab.py's functions. **Main family** = stats_ab part_a's main family (visible rule; A1 and A2 share, every tool and benchmark, B3 per project) on these rows: 44 testable tests (original rule: own family, 28). End-to-end tests are not in it (Track E's selection times are timing_unusable; as PAPER_CHECKS.md of 20 Dec); item 7 uses Track F.

## 1. Complete cases and cases with no failing test selected

Breaking cases only (B1 S and held-out S: pairs with a failing test in S; B1b, B3: every counted case). *n*: cases where the tool has a scored entry. Complete: no failing test missed. No failing test selected: every failing test missed; its *n* leaves out cases whose stored `failing` list is empty (B1b: 9 cases, counted as complete by stats_ab, with no failing test to select). Visible rule, original rule in brackets.

| Benchmark | Tool | Complete / n (original) | No failing test selected / n (original) | No scored entry |
|---|---|---|---|---|
| B1 S (116 breaking of 608) | ValueRTS | 113 / 116 (97.4%; original 113 / 116) | 0 / 116 (original 0) | 0 |
| B1 S (116 breaking of 608) | testmon | 103 / 116 (88.8%; original 92 / 116) | 7 / 116 (original 15) | 0 |
| B1 S (116 breaking of 608) | NameRTS | 96 / 116 (82.8%; original 96 / 116) | 14 / 116 (original 14) | 0 |
| B1 S (116 breaking of 608) | EkstaP | 109 / 116 (94.0%; original 109 / 116) | 7 / 116 (original 7) | 0 |
| B1 S (116 breaking of 608) | traditional rule | 116 / 116 (100.0%; original 116 / 116) | 0 / 116 (original 0) | 0 |
| B1 S (116 breaking of 608) | TDAD | 17 / 99 (17.2%; original 17 / 99) | 70 / 99 (original 70) | 17 |
| B1b (184 breaking of 184) | ValueRTS | 184 / 184 (100.0%; original 184 / 184) | 0 / 175 (original 0) | 0 |
| B1b (184 breaking of 184) | testmon | 180 / 183 (98.4%; original 174 / 183) | 2 / 174 (original 6) | 1 |
| B1b (184 breaking of 184) | NameRTS | 155 / 167 (92.8%; original 155 / 167) | 11 / 159 (original 11) | 17 |
| B1b (184 breaking of 184) | EkstaP | 180 / 184 (97.8%; original 180 / 184) | 2 / 175 (original 2) | 0 |
| B1b (184 breaking of 184) | traditional rule | 184 / 184 (100.0%; original 184 / 184) | 0 / 175 (original 0) | 0 |
| B1b (184 breaking of 184) | TDAD | 59 / 159 (37.1%; original 59 / 159) | 93 / 150 (original 93) | 25 |
| B3 (322 breaking of 322) | ValueRTS | 298 / 322 (92.5%; original 298 / 322) | 0 / 322 (original 0) | 0 |
| B3 (322 breaking of 322) | testmon | 260 / 322 (80.7%; original 254 / 322) | 0 / 322 (original 4) | 0 |
| B3 (322 breaking of 322) | NameRTS | 255 / 314 (81.2%; original 243 / 314) | 17 / 314 (original 17) | 8 |
| B3 (322 breaking of 322) | EkstaP | 317 / 322 (98.4%; original 317 / 322) | 1 / 322 (original 1) | 0 |
| B3 (322 breaking of 322) | traditional rule | 302 / 322 (93.8%; original 302 / 322) | 0 / 322 (original 0) | 0 |
| B3 (322 breaking of 322) | TDAD | 42 / 199 (21.1%; original 42 / 199) | 79 / 199 (original 79) | 123 |
| held-out S (17 breaking of 300) | ValueRTS | 17 / 17 (100.0%; original 17 / 17) | 0 / 17 (original 0) | 0 |
| held-out S (17 breaking of 300) | testmon | 17 / 17 (100.0%; original 15 / 17) | 0 / 17 (original 2) | 0 |
| held-out S (17 breaking of 300) | NameRTS | 17 / 17 (100.0%; original 17 / 17) | 0 / 17 (original 0) | 0 |
| held-out S (17 breaking of 300) | EkstaP | 17 / 17 (100.0%; original 17 / 17) | 0 / 17 (original 0) | 0 |
| held-out S (17 breaking of 300) | traditional rule | 17 / 17 (100.0%; original 17 / 17) | 0 / 17 (original 0) | 0 |
| held-out S (17 breaking of 300) | TDAD | 2 / 17 (11.8%; original 2 / 17) | 14 / 17 (original 14) | 0 |

## 2. ValueRTS against testmon, A1 (complete cases; McNemar)

Family: stats_ab part_a main family on these rows (44 testable tests; original rule: its own family, 28 tests).

| Set | Visible rule (main) | Original rule |
|---|---|---|
| B1 | n 116: ValueRTS 113 (97.4%), testmon 103 (88.8%); only VR 10, only testmon 0; p 0.002, Holm 0.041 | n 116: ValueRTS 113 (97.4%), testmon 92 (79.3%); only VR 21, only testmon 0; p 9.5e-07, Holm 2.4e-05 |
| B1b | n 183: ValueRTS 183 (100.0%), testmon 180 (98.4%); only VR 3, only testmon 0; p 0.250, Holm 1.000 | n 183: ValueRTS 183 (100.0%), testmon 174 (95.1%); only VR 9, only testmon 0; p 0.004, Holm 0.074 |
| B3 | n 322: ValueRTS 298 (92.5%), testmon 260 (80.7%); only VR 47, only testmon 9; p 2.6e-07, Holm 8.2e-06 | n 322: ValueRTS 298 (92.5%), testmon 254 (78.9%); only VR 53, only testmon 9; p 1.1e-08, Holm 2.8e-07 |
| B3 mwaskom__seaborn | n 15: ValueRTS 15 (100.0%), testmon 13 (86.7%); only VR 2, only testmon 0; p 0.500, Holm 1.000 | n 15: ValueRTS 15 (100.0%), testmon 13 (86.7%); only VR 2, only testmon 0; p 0.500, Holm 1.000 |
| B3 pydata__xarray | n 74: ValueRTS 74 (100.0%), testmon 73 (98.6%); only VR 1, only testmon 0; p 1.000, Holm 1.000 | n 74: ValueRTS 74 (100.0%), testmon 68 (91.9%); only VR 6, only testmon 0; p 0.031, Holm 0.500 |
| B3 pylint-dev__pylint | n 18: ValueRTS 18 (100.0%), testmon 16 (88.9%); only VR 2, only testmon 0; p 0.500, Holm 1.000 | n 18: ValueRTS 18 (100.0%), testmon 16 (88.9%); only VR 2, only testmon 0; p 0.500, Holm 1.000 |
| B3 pytest-dev__pytest | n 8: ValueRTS 8 (100.0%), testmon 6 (75.0%); only VR 2, only testmon 0; p 0.500, Holm 1.000 | n 8: ValueRTS 8 (100.0%), testmon 6 (75.0%); only VR 2, only testmon 0; p 0.500, Holm 1.000 |
| B3 sphinx-doc__sphinx | n 84: ValueRTS 68 (81.0%), testmon 70 (83.3%); only VR 5, only testmon 7; p 0.774, Holm 1.000 | n 84: ValueRTS 68 (81.0%), testmon 70 (83.3%); only VR 5, only testmon 7; p 0.774, Holm 1.000 |
| B3 sympy__sympy | n 123: ValueRTS 115 (93.5%), testmon 82 (66.7%); only VR 35, only testmon 2; p 1e-08, Holm 3.4e-07 | n 123: ValueRTS 115 (93.5%), testmon 81 (65.9%); only VR 36, only testmon 2; p 5.4e-09, Holm 1.5e-07 |

B1 split by kind of change (results/b1/import_time_split.json classes; Holm over the main family plus these 2 split tests (46 tests); visible rule. The original-rule split is not adjusted (raw p).):

| B1 breaking pairs | Cases | Classes | Visible rule | Holm (extended) | Original rule |
|---|---|---|---|---|---|
| import-time (import-time only + both) | 93 | both 77, import-time only 16 | n 93: ValueRTS 90 (96.8%), testmon 81 (87.1%); only VR 9, only testmon 0; p 0.004 | 0.086 | n 93: ValueRTS 90 (96.8%), testmon 70 (75.3%); only VR 20, only testmon 0; p 1.9e-06 |
| other | 23 | function body only 23 | n 23: ValueRTS 23 (100.0%), testmon 22 (95.7%); only VR 1, only testmon 0; p 1.000 | 1.000 | n 23: ValueRTS 23 (100.0%), testmon 22 (95.7%); only VR 1, only testmon 0; p 1.000 |

## 3. Share of test time

B1 scenario S, every pair (608), per tool:

| Tool | n | Mean | Median |
|---|---|---|---|
| ValueRTS | 608 | 34.5% | 15.1% |
| testmon | 608 | 35.6% | 17.3% |
| NameRTS | 607 | 45.3% | 38.5% |
| EkstaP | 608 | 84.1% | 100.0% |
| traditional rule | 608 | 74.1% | 100.0% |
| TDAD | 538 | 3.9% | 0.5% |

ValueRTS against each tool (A2, Wilcoxon signed-rank; Holm: main family):

| Comparison | n | ValueRTS mean / median | other mean / median | VR lower / equal / higher | p | Holm p |
|---|---|---|---|---|---|---|
| B1 share ValueRTS vs testmon | 608 | 34.5% / 15.1% | 35.6% / 17.3% | 213 / 84 / 311 | 0.028 | 0.523 |
| B1 share ValueRTS vs NameRTS | 607 | 34.6% / 15.2% | 45.3% / 38.5% | 297 / 72 / 238 | 3.2e-10 | 1.1e-08 |
| B1 share ValueRTS vs EkstaP | 608 | 34.5% / 15.1% | 84.1% / 100.0% | 448 / 97 / 63 | 1.3e-71 | 5.6e-70 |
| B1 share ValueRTS vs traditional rule | 608 | 34.5% / 15.1% | 74.1% / 100.0% | 355 / 223 / 30 | 1.5e-62 | 6.5e-61 |
| B1b share ValueRTS vs testmon | 183 | 43.5% / 27.6% | 39.7% / 24.7% | 46 / 27 / 110 | 3.1e-05 | 0.00082 |
| B1b share ValueRTS vs NameRTS | 167 | 39.0% / 25.4% | 48.6% / 48.7% | 108 / 1 / 58 | 1.6e-06 | 5e-05 |
| B1b share ValueRTS vs EkstaP | 184 | 43.8% / 28.2% | 92.9% / 100.0% | 160 / 11 / 13 | 4.9e-25 | 1.9e-23 |
| B1b share ValueRTS vs traditional rule | 184 | 43.8% / 28.2% | 61.3% / 95.2% | 74 / 87 / 23 | 1.7e-12 | 6.4e-11 |
| B3 share ValueRTS vs testmon | 289 | 39.9% / 24.2% | 33.8% / 12.3% | 58 / 41 / 190 | 1e-11 | 3.7e-10 |
| B3 share ValueRTS vs NameRTS | 314 | 45.1% / 27.2% | 56.0% / 64.7% | 194 / 25 / 95 | 1.1e-09 | 3.8e-08 |
| B3 share ValueRTS vs EkstaP | 322 | 45.5% / 28.7% | 94.7% / 100.0% | 250 / 63 / 9 | 1.5e-40 | 6.4e-39 |
| B3 share ValueRTS vs traditional rule | 322 | 45.5% / 28.7% | 68.9% / 100.0% | 138 / 135 / 49 | 5.5e-21 | 2.1e-19 |
| held-out share ValueRTS vs testmon | 300 | 28.0% / 6.2% | 27.0% / 3.8% | 67 / 85 / 148 | 4.4e-06 | 0.00013 |
| held-out share ValueRTS vs NameRTS | 300 | 28.0% / 6.2% | 14.3% / 0.0% | 99 / 65 / 136 | 0.001 | 0.031 |
| held-out share ValueRTS vs EkstaP | 299 | 27.9% / 6.2% | 74.3% / 100.0% | 182 / 94 / 23 | 9.1e-31 | 3.7e-29 |
| held-out share ValueRTS vs traditional rule | 300 | 28.0% / 6.2% | 56.0% / 100.0% | 116 / 175 / 9 | 3.2e-21 | 1.2e-19 |

## 4. By kind of change, B1 scenario S, ValueRTS against testmon (share of test time)

Classes: results/b1/import_time_split.json (import_split.classify, rule f2fa346; regenerated 24 Dec d34c5e9d8, classes unchanged). p: Wilcoxon, raw (not in a Holm family; "all" is the main family's B1 test).

| Kind | n | ValueRTS mean / median | testmon mean / median | VR lower / equal / higher | p |
|---|---|---|---|---|---|
| import-time only | 115 | 22.1% / 2.7% | 21.4% / 5.2% | 69 / 5 / 41 | 0.209 |
| both | 257 | 48.1% / 33.7% | 52.7% / 54.6% | 118 / 11 / 128 | 0.371 |
| import-time (only + both) | 372 | 40.1% / 20.2% | 43.0% / 29.1% | 187 / 16 / 169 | 0.162 |
| function body only | 197 | 29.6% / 13.3% | 26.0% / 7.2% | 15 / 45 / 137 | 4.9e-15 |
| all | 608 | 34.5% / 15.1% | 35.6% / 17.3% | 213 / 84 / 311 | 0.028 |
| docstring/formatting only | 11 | 2.4% / 0.0% | 44.6% / 46.1% | 8 / 1 / 2 | 0.027 |
| no package source file | 28 | 7.6% / 0.0% | 1.0% / 0.0% | 3 / 22 / 3 | 0.344 |

## 5. Whole-suite shortcut: "your edited functions run in N% of the test time" (B1 S)

Rows whose v2.6.0 reason is the shortcut (PLAN.md 9 Part B; Track E rows' `reason`): **51** of 608 (dask 8, datasette 5, loguru 5, pylint 4, sphinx 2, sqlalchemy 9, sqlglot 10, xarray 8). ValueRTS's mean share 34.5%; these rows make up 24.3% of the summed share (mean without them 28.5%). testmon on the same rows: mean 86.7%, **median 96.1%**; under 50%: **7 of 51** (re-recorded testmon rows among them: 5).

## 6. Held-out

testmon rows re-recorded on held-out: 0 (none): testmon's and ValueRTS's held-out figures are those of 20 Dec (item 10 lists any change). NameRTS's final rows use isolated entries on held-out for S 0 and F 0 pairs (isolation go of 23 Dec), so held-out NameRTS figures can differ from 20 Dec.

| Comparison | n | ValueRTS mean / median | other mean / median | VR lower / equal / higher | p | Holm p |
|---|---|---|---|---|---|---|
| A2 held-out share ValueRTS vs testmon | 300 | 28.0% / 6.2% | 27.0% / 3.8% | 67 / 85 / 148 | 4.4e-06 | 0.00013 |
| A2 held-out share ValueRTS vs NameRTS | 300 | 28.0% / 6.2% | 14.3% / 0.0% | 99 / 65 / 136 | 0.001 | 0.031 |
| A2 held-out share ValueRTS vs EkstaP | 299 | 27.9% / 6.2% | 74.3% / 100.0% | 182 / 94 / 23 | 9.1e-31 | 3.7e-29 |
| A2 held-out share ValueRTS vs traditional rule | 300 | 28.0% / 6.2% | 56.0% / 100.0% | 116 / 175 / 9 | 3.2e-21 | 1.2e-19 |
| held-out cost (20 Dec item 5) S | 300 | 28.0% / 6.2% | 27.0% / 3.8% | 67 / 85 / 148 | 4.4e-06 | – |
| held-out cost (20 Dec item 5) S, without release merges | 230 | 14.4% / 5.5% | 15.0% / 0.7% | 65 / 85 / 80 | 0.513 | – |
| held-out cost (20 Dec item 5) S and F | 600 | 28.9% / 7.1% | 28.0% / 7.0% | 136 / 172 / 292 | 7.6e-12 | – |
| held-out cost (20 Dec item 5) S and F, without release merges | 460 | 15.6% / 5.6% | 16.3% / 1.5% | 132 / 172 / 156 | 0.272 | – |

## 7. End-to-end, Track F (B1 scenario S)

Source rows: results/trackf/rows.jsonl (+ rows_makeup.jsonl: testmon on pygments and sqlglot; rows_v262.jsonl for v2.6.2), the last rc-0 entry per item and setting (trackf_e2e.last_ok); `test_s` from the rows above (ValueRTS: Track E; testmon: re-recorded where re-recorded), `universe_s` as trackf_e2e.py. End-to-end share = (selection time + `test_s`) / `universe_s`. **Which testmon selection times are still from the old databases: all of them** (every testmon selection time is Track F's (timed before 24 Dec, on the databases then stored); for the re-recorded items (B1 datasette) it is the old database's selection time beside the new test_s; re-recorded items: 52, datasette). The last testmon row uses the re-recording's own selection time for those items (taken during the re-recording, not under Track F's timing conditions).

Items: 608 (missing: 0). The row "ValueRTS v2.6.2, first selection after recording (TRACKF_E2E_FINAL)" is TRACKF_E2E_FINAL.md's ValueRTS row (results/papercheck1224/e2e_final_rows.jsonl, `select.first_s`; 608 items), recomputed here with the same `test_s`/`universe_s`; the testmon rows are recomputed with the re-recorded rows.

| Setting | n | Median | Mean | Over 100% |
|---|---|---|---|---|
| ValueRTS v2.6.0, per change | 608 | 22.9% | 37.6% | 96 |
| ValueRTS v2.6.0, cold incl. base | 608 | 31.7% | 46.0% | 133 |
| ValueRTS v2.6.2, per change | 608 | 23.0% | 37.6% | 97 |
| ValueRTS v2.6.2, cold incl. base | 608 | 32.3% | 45.7% | 129 |
| ValueRTS v2.6.2, first selection after recording (TRACKF_E2E_FINAL) | 608 | 23.6% | 38.0% | 98 |
| testmon (re-recorded rows; Track F selection times) | 608 | 20.0% | 39.4% | 56 |
| testmon (old rows, as TRACKF_E2E.md) | 608 | 22.4% | 43.3% | 78 |
| testmon (re-recorded rows; datasette with the re-recording's selection time) | 608 | 20.0% | 39.3% | 56 |
| as stored in trackf_e2e_final.json: ValueRTS v2.6.2, first selection after recording (this run) | 608 | 23.6% | 38.0% | 98 |
| as stored in trackf_e2e_final.json: testmon | 608 | 22.4% | 43.3% | 78 |

Faster / slower than testmon (end-to-end time, same item):

| ValueRTS setting / testmon variant | n | Faster | Slower | Equal |
|---|---|---|---|---|
| ValueRTS v2.6.0, per change | testmon (re-recorded rows; Track F selection times) | 608 | 305 | 303 | 0 |
| ValueRTS v2.6.0, cold incl. base | testmon (re-recorded rows; Track F selection times) | 608 | 245 | 363 | 0 |
| ValueRTS v2.6.2, per change | testmon (re-recorded rows; Track F selection times) | 608 | 307 | 301 | 0 |
| ValueRTS v2.6.2, cold incl. base | testmon (re-recorded rows; Track F selection times) | 608 | 242 | 366 | 0 |
| ValueRTS v2.6.2, first selection after recording (TRACKF_E2E_FINAL) | testmon (re-recorded rows; Track F selection times) | 608 | 297 | 311 | 0 |
| ValueRTS v2.6.0, per change | testmon (old rows, as TRACKF_E2E.md) | 608 | 336 | 272 | 0 |
| ValueRTS v2.6.0, cold incl. base | testmon (old rows, as TRACKF_E2E.md) | 608 | 276 | 332 | 0 |
| ValueRTS v2.6.2, per change | testmon (old rows, as TRACKF_E2E.md) | 608 | 338 | 270 | 0 |
| ValueRTS v2.6.2, cold incl. base | testmon (old rows, as TRACKF_E2E.md) | 608 | 272 | 336 | 0 |
| ValueRTS v2.6.2, first selection after recording (TRACKF_E2E_FINAL) | testmon (old rows, as TRACKF_E2E.md) | 608 | 328 | 280 | 0 |
| ValueRTS v2.6.0, per change | testmon (re-recorded rows; datasette with the re-recording's selection time) | 608 | 305 | 303 | 0 |
| ValueRTS v2.6.0, cold incl. base | testmon (re-recorded rows; datasette with the re-recording's selection time) | 608 | 245 | 363 | 0 |
| ValueRTS v2.6.2, per change | testmon (re-recorded rows; datasette with the re-recording's selection time) | 608 | 307 | 301 | 0 |
| ValueRTS v2.6.2, cold incl. base | testmon (re-recorded rows; datasette with the re-recording's selection time) | 608 | 242 | 366 | 0 |
| ValueRTS v2.6.2, first selection after recording (TRACKF_E2E_FINAL) | testmon (re-recorded rows; datasette with the re-recording's selection time) | 608 | 297 | 311 | 0 |

By suite size (terciles of `universe_s`):

| Band | Items | Setting | Median | Mean | Over 100% |
|---|---|---|---|---|---|
| small (universe_s < 69.4 s) | 202 | ValueRTS v2.6.0, per change | 23.9% | 36.1% | 28 |
| small (universe_s < 69.4 s) | 202 | ValueRTS v2.6.0, cold incl. base | 47.2% | 57.3% | 56 |
| small (universe_s < 69.4 s) | 202 | ValueRTS v2.6.2, per change | 23.9% | 36.0% | 28 |
| small (universe_s < 69.4 s) | 202 | ValueRTS v2.6.2, cold incl. base | 47.2% | 56.5% | 50 |
| small (universe_s < 69.4 s) | 202 | ValueRTS v2.6.2, first selection after recording (TRACKF_E2E_FINAL) | 25.6% | 37.1% | 29 |
| small (universe_s < 69.4 s) | 202 | testmon (re-recorded rows; Track F selection times) | 19.6% | 35.7% | 24 |
| small (universe_s < 69.4 s) | 202 | testmon (old rows, as TRACKF_E2E.md) | 19.6% | 37.7% | 27 |
| small (universe_s < 69.4 s) | 202 | testmon (re-recorded rows; datasette with the re-recording's selection time) | 19.6% | 35.7% | 24 |
| middle (69.4 to 315.8 s) | 203 | ValueRTS v2.6.0, per change | 27.4% | 43.5% | 32 |
| middle (69.4 to 315.8 s) | 203 | ValueRTS v2.6.0, cold incl. base | 30.6% | 45.8% | 39 |
| middle (69.4 to 315.8 s) | 203 | ValueRTS v2.6.2, per change | 27.4% | 43.5% | 32 |
| middle (69.4 to 315.8 s) | 203 | ValueRTS v2.6.2, cold incl. base | 30.6% | 45.8% | 41 |
| middle (69.4 to 315.8 s) | 203 | ValueRTS v2.6.2, first selection after recording (TRACKF_E2E_FINAL) | 27.4% | 43.6% | 32 |
| middle (69.4 to 315.8 s) | 203 | testmon (re-recorded rows; Track F selection times) | 30.2% | 43.5% | 8 |
| middle (69.4 to 315.8 s) | 203 | testmon (old rows, as TRACKF_E2E.md) | 60.8% | 53.2% | 27 |
| middle (69.4 to 315.8 s) | 203 | testmon (re-recorded rows; datasette with the re-recording's selection time) | 30.2% | 43.3% | 8 |
| large (>= 315.8 s) | 203 | ValueRTS v2.6.0, per change | 12.1% | 33.2% | 36 |
| large (>= 315.8 s) | 203 | ValueRTS v2.6.0, cold incl. base | 14.2% | 34.9% | 38 |
| large (>= 315.8 s) | 203 | ValueRTS v2.6.2, per change | 12.1% | 33.3% | 37 |
| large (>= 315.8 s) | 203 | ValueRTS v2.6.2, cold incl. base | 14.0% | 34.9% | 38 |
| large (>= 315.8 s) | 203 | ValueRTS v2.6.2, first selection after recording (TRACKF_E2E_FINAL) | 12.2% | 33.3% | 37 |
| large (>= 315.8 s) | 203 | testmon (re-recorded rows; Track F selection times) | 15.7% | 39.0% | 24 |
| large (>= 315.8 s) | 203 | testmon (old rows, as TRACKF_E2E.md) | 15.7% | 39.0% | 24 |
| large (>= 315.8 s) | 203 | testmon (re-recorded rows; datasette with the re-recording's selection time) | 15.7% | 39.0% | 24 |

Per project, testmon median / mean (re-recorded rows, Track F times) against the old rows:

| Project | Items | ValueRTS v2.6.0 per change | ValueRTS v2.6.0 cold | testmon new | testmon old |
|---|---|---|---|---|---|
| dask | 50 | 25.0% / 43.0% | 26.5% / 44.1% | 21.5% / 43.3% | 21.5% / 43.3% |
| datasette | 52 | 87.4% / 62.3% | 88.9% / 65.4% | 50.0% / 52.0% | 98.8% / 97.5% |
| loguru | 50 | 16.6% / 39.5% | 17.0% / 39.9% | 82.7% / 57.5% | 82.7% / 57.5% |
| pvlib | 50 | 3.2% / 11.4% | 12.2% / 17.3% | 3.9% / 20.7% | 3.9% / 20.7% |
| pygments | 52 | 25.8% / 31.4% | 92.5% / 90.8% | 15.6% / 17.1% | 15.6% / 17.1% |
| pylint | 50 | 19.2% / 37.5% | 21.2% / 39.4% | 40.6% / 39.2% | 40.6% / 39.2% |
| seaborn | 50 | 12.6% / 32.9% | 14.1% / 34.4% | 27.3% / 35.3% | 27.3% / 35.3% |
| sphinx | 50 | 24.5% / 42.2% | 37.6% / 52.5% | 20.8% / 38.4% | 20.8% / 38.4% |
| sqlalchemy | 52 | 4.0% / 28.8% | 5.4% / 29.4% | 38.8% / 51.6% | 38.8% / 51.6% |
| sqlglot | 52 | 73.6% / 59.1% | 88.3% / 68.9% | 50.8% / 55.6% | 50.8% / 55.6% |
| sympy | 50 | 6.5% / 25.0% | 11.5% / 28.7% | 5.6% / 21.9% | 5.6% / 21.9% |
| xarray | 50 | 19.4% / 37.0% | 20.8% / 38.2% | 21.1% / 39.3% | 21.1% / 39.3% |

## 8. testmon's incomplete cases, with causes

stats_causes.py run unchanged (PLAN.md 8 and 8a; CAUSES_ALL_TOOLS.md's rules, stored diagnoses only) on these rows (B1 and held-out S and F, B1b R, B3 A; pair-scenarios, visible rule). Old: results/stats/explore_part8_causes.namerts_final.json (CAUSES_ALL_TOOLS.md, counted testmon rows). The new misses of the re-recorded cases have no stored diagnosis in CAUSES' sources; their causes as diagnosed on 24 Dec (results/NIGHT_WATCH_1221.md, 2026-12-24T08:01Z, item 1: the missed tests' records in the new databases, read only) are given beside.

| Cause | old: B1 / held-out / B1b / B3 | new: B1 / held-out / B1b / B3 |
|---|---|---|
| file read as data | 0 / 0 / 0 / 21 | 0 / 0 / 0 / 21 |
| file that fails to import or collect | 0 / 0 / 0 / 1 | 0 / 0 / 0 / 1 |
| import-time value | 5 / 0 / 0 / 0 | 5 / 0 / 0 / 0 |
| not diagnosed | 10 / 0 / 3 / 8 | 11 / 0 / 3 / 12 |
| removed or renamed name | 2 / 0 / 0 / 0 | 2 / 0 / 0 / 0 |
| state shared across test files | 0 / 0 / 0 / 5 | 0 / 0 / 0 / 5 |
| state shared within a test file | 0 / 0 / 0 / 18 | 0 / 0 / 0 / 18 |
| tool-specific (testmon: no record holds the changed block) | 0 / 0 / 0 / 5 | 0 / 0 / 0 / 5 |
| all incomplete | 17 / 0 / 3 / 58 | 18 / 0 / 3 / 62 |

Newly incomplete (re-recorded cases):

- B1 datasette `9bce2eec7c2b68dec545dcdd1810a5dcebf98d30` S: 1 missed visible (1 original); CAUSES class: not diagnosed; diagnosed 24 Dec: import-time value: tests/test_telemetry_registry.py::test_registry_matches_the_expected_names reads module-level values built at import (testmon's import-time blind spot); tests: tests/test_telemetry_registry.py::test_registry_matches_the_expected_names
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20241120_artemis_agent` A: 13 missed visible (13 original); CAUSES class: not diagnosed; diagnosed 24 Dec: test_versioning.py: the module fixture's coverage is credited to the file's first test (test_get_ratio, selected); test_setup_command.py runs setup.py in a subprocess; tests: tests/test_setup_command.py::test_build_sphinx, tests/test_setup_command.py::test_build_sphinx_multiple_builders, tests/test_setup_command.py::test_build_sphinx_warning_return_zero_status, tests/test_setup_command.py::test_build_sphinx_with_nonascii_path
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11445::verified/20250807_mini-v1.7.0_gpt-oss-120b` A: 9 missed visible (9 original); CAUSES class: not diagnosed; diagnosed 24 Dec: shared fixture credited to the first test (test_versioning.py module fixture); tests: tests/test_versioning.py::test_add_uids, tests/test_versioning.py::test_added, tests/test_versioning.py::test_deleted, tests/test_versioning.py::test_deleted_end
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11510::verified/20241212_epam-ai-run-claude-3-5-sonnet` A: 9 missed visible (9 original); CAUSES class: not diagnosed; diagnosed 24 Dec: shared fixture credited to the first test (test_versioning.py module fixture); tests: tests/test_versioning.py::test_add_uids, tests/test_versioning.py::test_added, tests/test_versioning.py::test_deleted, tests/test_versioning.py::test_deleted_end
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11544::test/20240728_sweagent_gpt4o` A: 9 missed visible (10 original); CAUSES class: not diagnosed; diagnosed 24 Dec: shared fixture credited to the first test (test_versioning.py module fixture); tests: tests/test_versioning.py::test_add_uids, tests/test_versioning.py::test_added, tests/test_versioning.py::test_deleted, tests/test_versioning.py::test_deleted_end

No longer incomplete (re-recorded cases):


Still incomplete, count or class changed:

- ['B3', 'sphinx-doc__sphinx-10451::lite/20240725_opendevin_codeact_v1.8_claude35sonnet', 'A']: [3, 'not diagnosed'] -> [6, 'not diagnosed']
- ['B3', 'sphinx-doc__sphinx-10673::verified/20250410_cortexa', 'A']: [248, 'state shared across test files'] -> [249, 'state shared across test files']

Every testmon incomplete case (new):

- B1 sphinx `1156555fcc63a065424ee5718ea037884745943a` S: 1 (2) -> not diagnosed
- B1 sympy `155ebb1e55809340e320dd892d5d7378d61f77e4` F: 1 (1) -> not diagnosed
- B1 sphinx `465b758a35f6cb5be066997ef970ad69fe879cf8` S: 1 (2) -> not diagnosed
- B1 pygments `4a8a7b2c28b4567fa124f7efb5272ab9403f9938` F: 1 (1) -> not diagnosed
- B1 pygments `4a8a7b2c28b4567fa124f7efb5272ab9403f9938` S: 1 (1) -> import-time value
- B1 sqlglot `5cc5ef046e8213dcb373c82f6c00fcf918fb4a5b` S: 1 (1) -> import-time value
- B1 pygments `7a45519e886fb5bda97830535720c7a56d9bf150` S: 1 (1) -> import-time value
- B1 pygments `7c1961504980a2a60a79e7aa84265ce4a2ca5f49` F: 1 (1) -> not diagnosed
- B1 pygments `7c1961504980a2a60a79e7aa84265ce4a2ca5f49` S: 1 (1) -> import-time value
- B1 sympy `8fcd3ac17435863ffe007ee62e7e8aca997e082b` F: 1 (1) -> not diagnosed
- B1 sympy `8fcd3ac17435863ffe007ee62e7e8aca997e082b` S: 1 (1) -> not diagnosed
- B1 datasette `9bce2eec7c2b68dec545dcdd1810a5dcebf98d30` S: 1 (1) -> not diagnosed; 24 Dec: import-time value: tests/test_telemetry_registry.py::test_registry_matches_the_expected_names reads module-level values built at import (testmon's import-time blind spot)
- B1 pygments `9c436b34ccafdf9376527f66c6e587ffe0d1b84c` S: 1 (1) -> import-time value
- B1 pvlib `ae7de9738e9714c5a87faece94f5f202486499ce` S: 1 (1) -> removed or renamed name
- B1 pvlib `c18c79670528172194608ca60f84e517350fb94e` S: 1 (1) -> removed or renamed name
- B1 sphinx `dcfaa98e80727418b3f5ad631ecdf82507180584` S: 1 (2) -> not diagnosed
- B1 sympy `f340d66ac76531c8d9e89c67cee6938d1d83f46c` F: 1 (1) -> not diagnosed
- B1 sphinx `fdf5411c1c329c8242eef939dfc639e03f1ba42c` S: 1 (12) -> not diagnosed
- B1b pylint-dev__pylint `pylint-dev__pylint-5136` R: 1 (1) -> not diagnosed
- B1b pytest-dev__pytest `pytest-dev__pytest-11148` R: 1 (1) -> not diagnosed
- B1b sympy__sympy `sympy__sympy-24353` R: 1 (1) -> not diagnosed
- B3 mwaskom__seaborn `mwaskom__seaborn-3187::verified/20250720_mini-v0.0.0-Llama-4` A: 12 (26) -> not diagnosed
- B3 mwaskom__seaborn `mwaskom__seaborn-3276::test/20240728_sweagent_gpt4o` A: 15 (21) -> not diagnosed
- B3 pydata__xarray `pydata__xarray-6857::test/20240728_sweagent_gpt4o` A: 1 (15) -> not diagnosed
- B3 pylint-dev__pylint `pylint-dev__pylint-4492::test/20240728_sweagent_gpt4o` A: 4 (4) -> not diagnosed
- B3 pylint-dev__pylint `pylint-dev__pylint-5136::test/20250131_amazon-q-developer-ag` A: 2 (2) -> not diagnosed
- B3 pytest-dev__pytest `pytest-dev__pytest-11148::lite/20241128_SWE-Fixer_Qwen2.5-7b` A: 1 (1) -> not diagnosed
- B3 pytest-dev__pytest `pytest-dev__pytest-11148::lite/20250214_agentless_lite_o3_mi` A: 1 (1) -> not diagnosed
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10323::verified/20250112_ugaiforge` A: 1 (1) -> state shared within a test file
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-` A: 27 (27) -> state shared across test files
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10449::verified/20241120_artemis_agent` A: 2 (2) -> state shared within a test file
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev` A: 2 (2) -> state shared within a test file
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10451::lite/20240725_opendevin_codeact_v1` A: 6 (19) -> not diagnosed
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20241120_artemis_agent` A: 13 (13) -> not diagnosed; 24 Dec: test_versioning.py: the module fixture's coverage is credited to the file's first test (test_get_ratio, selected); test_setup_command.py runs setup.py in a subprocess
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20250410_cortexa` A: 249 (249) -> state shared across test files; 24 Dec: test_versioning.py: the module fixture's coverage is credited to the file's first test (test_get_ratio, selected); test_setup_command.py runs setup.py in a subprocess
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm` A: 21 (21) -> state shared across test files; 24 Dec: test_versioning.py: the module fixture's coverage is credited to the file's first test (test_get_ratio, selected); test_setup_command.py runs setup.py in a subprocess
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11445::verified/20250807_mini-v1.7.0_gpt-` A: 9 (9) -> not diagnosed; 24 Dec: shared fixture credited to the first test (test_versioning.py module fixture)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11510::verified/20241212_epam-ai-run-clau` A: 9 (9) -> not diagnosed; 24 Dec: shared fixture credited to the first test (test_versioning.py module fixture)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11544::test/20240728_sweagent_gpt4o` A: 9 (10) -> not diagnosed; 24 Dec: shared fixture credited to the first test (test_versioning.py module fixture)
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9591::verified/20250528_patchpilot_Co-Pat` A: 198 (198) -> state shared across test files
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-20` A: 1 (1) -> state shared within a test file
- B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_ling` A: 198 (198) -> state shared across test files
- B3 sympy__sympy `sympy__sympy-20801::verified/20250627_agentless_MCTS-Refine-` A: 182 (250) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-21101::test/20241103_OpenHands-CodeAct-2.1-sonn` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-21101::test/20250131_amazon-q-developer-agent-2` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-21286::test/20250131_amazon-q-developer-agent-2` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-21370::test/20241121_autocoderover-v2.0-claude-` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-21379::lite/20240806_SuperCoder2.0` A: 103 (104) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-21379::verified/20241202_amazon-q-developer-age` A: 4 (4) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-21379::verified/20250726_mini-v1.0.0_gemini-2.5` A: 4 (4) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-21432::test/20240728_sweagent_gpt4o` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-21436::test/20241121_autocoderover-v2.0-claude-` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-21596::verified/20250117_wandb_programmer_o1_cr` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-21952::test/20241103_OpenHands-CodeAct-2.1-sonn` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-22080::verified/20240728_sweagent_gpt4o` A: 1 (1) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-22080::verified/20250405_amazon-q-developer-age` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-22080::verified/20250930_zai_glm4-6` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-22080::verified/20251110_frogboss-32b` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-22098::test/20240820_honeycomb` A: 876 (902) -> tool-specific (testmon: no record holds the changed block)
- B3 sympy__sympy `sympy__sympy-22236::test/20240820_honeycomb` A: 1 (1) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-22402::test/20241121_autocoderover-v2.0-claude-` A: 294 (295) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-22456::verified/20240620_sweagent_claude3.5sonn` A: 4 (15) -> file that fails to import or collect
- B3 sympy__sympy `sympy__sympy-22456::verified/20241016_epam-ai-run-gpt-4o` A: 194 (214) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-22714::lite/20241203_KortixAI-AgentPress-sonnet` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-22714::verified/20250527_amazon.nova-premier-v1` A: 842 (865) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-22840::lite/20241220_PatchKitty-0.9_claude-3.5-` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-22840::test/20241121_autocoderover-v2.0-claude-` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-22914::verified/20250720_mini-v0.0.0-Llama-4-Sc` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-23262::verified/20241002_lingma-agent_lingma-sw` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-23413::test/20240820_honeycomb` A: 5 (11) -> tool-specific (testmon: no record holds the changed block)
- B3 sympy__sympy `sympy__sympy-23413::verified/20240728_sweagent_gpt4o` A: 4 (9) -> tool-specific (testmon: no record holds the changed block)
- B3 sympy__sympy `sympy__sympy-23534::verified/20240920_solver` A: 2 (10) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-23808::test/20250131_amazon-q-developer-agent-2` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-23808::test/20250227_sweagent-claude-3-7-202502` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-23950::verified/20240918_lingma-agent_lingma-sw` A: 5 (5) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-24066::verified/20250720_mini-v0.0.0-Llama-4-Ma` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-24152::lite/20250515_codartai` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-24213::verified/20241016_epam-ai-run-gpt-4o` A: 893 (909) -> tool-specific (testmon: no record holds the changed block)
- B3 sympy__sympy `sympy__sympy-24562::verified/20250110_blackboxai_agent_v1.1` A: 1 (1) -> file read as data
- B3 sympy__sympy `sympy__sympy-24661::verified/20241106_navie-2-gpt4o-sonnet` A: 20 (21) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-24661::verified/20241212_google_jules_gemini_2.` A: 18 (240) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-24661::verified/20250110_blackboxai_agent_v1.1` A: 14 (15) -> state shared within a test file
- B3 sympy__sympy `sympy__sympy-24909::test/20240728_sweagent_gpt4o` A: 889 (911) -> tool-specific (testmon: no record holds the changed block)

testmon's affected-tests rows (AFFECTED_VS_FAILING.md's plain reference: safe by affected tests = `skipped_func` 0; safe by failing tests = no visible miss; pair-scenarios):

| Benchmark | Version | n | both safe | affected only | failing only | neither | breaking, safe by affected but incomplete |
|---|---|---|---|---|---|---|---|
| B1 | old | 881 | 626 | 2 | 247 | 6 | 2 of 90 |
| B1 | new | 881 | 607 | 2 | 265 | 7 | 2 of 90 |
| held-out | old | 598 | 535 | 0 | 63 | 0 | 0 of 17 |
| held-out | new | 598 | 535 | 0 | 63 | 0 | 0 of 17 |
| B1b | old | 111 | 89 | 0 | 22 | 0 | 0 of 107 |
| B1b | new | 130 | 81 | 0 | 49 | 0 | 0 of 125 |
| B3 | old | 283 | 189 | 21 | 37 | 36 | 21 of 283 |
| B3 | new | 280 | 173 | 20 | 47 | 40 | 20 of 280 |

Stored (AFFECTED_VS_FAILING, counted rows) for comparison: B1 n 881 both 626 affected only 2 failing only 247 neither 6; B1b n 111 both 89 affected only 0 failing only 22 neither 0; B3 n 283 both 189 affected only 21 failing only 37 neither 36; held-out n 598 both 535 affected only 0 failing only 63 neither 0

## 9. Recomputed with the new testmon rows

### 9a. Function-body audit (DESIGN_AUDIT_9f2, B1): rows where ValueRTS selects more

Function-body-only rows 243 (of 1216 audited). v2.6.0 selects more test time than testmon: old **130**, new **150**; not more: old 113, new 93. Only B1 datasette is re-recorded on B1; its rows are recomputed with design_audit.gap's rule (the audit's per-test attribution side files, the Track E selection, the re-recorded testmon selection, base durations from base_outcomes.json); every other row keeps its stored causes.

| Cause | old rows / share points | new rows / share points |
|---|---|---|
| E empty: v2.6.0's own selection adds no test over testmon's | 10 / 0.0 | 10 / 0.0 |
| (b) fixture or session target | 85 / 424.0 | 103 / 585.7 |
| (d) function-level against line-level | 13 / 99.0 | 15 / 129.1 |
| (e) other | 21 / 23.0 | 21 / 26.4 |
| (c) whole test file | 1 / 16.8 | 1 / 16.8 |

Datasette function-body rows recomputed: 20; v2.6.0 now selects more on 20:

- a8e13cc489 S: v2.6.0 8.4%, testmon 90.1% -> 0.2%; extra tests 11; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0799}
- 34a7c28ba3 S: v2.6.0 17.2%, testmon 90.1% -> 8.8%; extra tests 21; row's cause (b) fixture or session target; cause shares {'other': 0.0036, 'fixture_or_session': 0.0793}
- 5c9aa3e52a S: v2.6.0 27.7%, testmon 88.9% -> 19.5%; extra tests 16; row's cause (b) fixture or session target; cause shares {'other': 0.0029, 'fixture_or_session': 0.0777}
- 83cef452ea S: v2.6.0 16.5%, testmon 89.3% -> 8.4%; extra tests 21; row's cause (b) fixture or session target; cause shares {'other': 0.0035, 'fixture_or_session': 0.0772}
- d9f9ed5027 S: v2.6.0 27.1%, testmon 89.8% -> 19.5%; extra tests 11; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0758}
- caf238aac8 S: v2.6.0 82.8%, testmon 99.2% -> 72.4%; extra tests 215; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0958, 'function_vs_line': 0.0054, 'other': 0.0007, 'whole_file': 0.0003}
- d2098e9f84 S: v2.6.0 27.5%, testmon 92.3% -> 18.9%; extra tests 8; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.084}
- 926c6ed2cb S: v2.6.0 9.1%, testmon 90.0% -> 0.3%; extra tests 15; row's cause (b) fixture or session target; cause shares {'function_vs_line': 0.0021, 'fixture_or_session': 0.0847}
- 6dd5297b34 S: v2.6.0 57.1%, testmon 93.0% -> 47.1%; extra tests 14; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0901, 'other': 0.0081}
- faff4c8820 S: v2.6.0 15.2%, testmon 92.6% -> 5.2%; extra tests 10; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0967, 'other': 0.0019}
- 4bf30aaf8e S: v2.6.0 11.3%, testmon 90.0% -> 2.8%; extra tests 8; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0882}
- 4bf30aaf8e F: v2.6.0 11.3%, testmon 90.0% -> 2.8%; extra tests 8; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0882}
- 27b7240f30 S: v2.6.0 28.0%, testmon 89.8% -> 19.0%; extra tests 12; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0817, 'other': 0.0067}
- 27b7240f30 F: v2.6.0 28.0%, testmon 89.8% -> 19.0%; extra tests 12; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0817, 'other': 0.0067}
- 920adc6880 S: v2.6.0 39.9%, testmon 91.9% -> 31.2%; extra tests 8; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0852}
- 784695aea6 S: v2.6.0 92.5%, testmon 99.4% -> 84.2%; extra tests 8; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0818}
- f70edbfa60 S: v2.6.0 10.6%, testmon 91.7% -> 5.8%; extra tests 6; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.065}
- e429bd2efa S: v2.6.0 22.2%, testmon 78.5% -> 0.1%; extra tests 158; row's cause (d) function-level against line-level; cause shares {'function_vs_line': 0.147, 'fixture_or_session': 0.0696}
- e429bd2efa F: v2.6.0 22.2%, testmon 78.5% -> 0.1%; extra tests 158; row's cause (d) function-level against line-level; cause shares {'function_vs_line': 0.147, 'fixture_or_session': 0.0696}
- ceef351622 S: v2.6.0 94.0%, testmon 96.8% -> 92.5%; extra tests 15; row's cause (b) fixture or session target; cause shares {'fixture_or_session': 0.0649}

Check of the recomputation on 40 stored gap rows (old testmon selection): extra-test count equal on 40, cause shares equal on 10.

### 9b. Line-level estimate (LINE_LEVEL_ESTIMATE.md; borrows testmon's line data, not a ValueRTS result)

The estimate drops a test selected only because its record holds a changed function when testmon's selection does not hold it (trace10.line_level); for the re-recorded cases it is redone with the re-recorded selection (trace side files' `only_func`; time share less the dropped tests' base durations; a dropped failing test is a miss under both rules). Other rows as stored.

| Bench | Sc | Variant | complete visible (original) / n | ValueRTS mean / median | testmon mean / median | VR lower / equal / higher | p | stored (old testmon): testmon mean / median, l/e/h, p |
|---|---|---|---|---|---|---|---|---|
| B1 | F | default | 18 (18) / 18 | 38.0% / 20.0% | 38.6% / 20.4% | 206 / 80 / 322 | 0.013 | 42.2% / 26.4%, 235/81/292, 0.575 |
| B1 | F | main | 18 (18) / 18 | 38.0% / 20.0% | 38.6% / 20.4% | 206 / 80 / 322 | 0.013 | 42.2% / 26.4%, 235/81/292, 0.570 |
| B1 | F | strict | 18 (18) / 18 | 37.5% / 19.8% | 38.6% / 20.4% | 208 / 81 / 319 | 0.024 | 42.2% / 26.4%, 237/82/289, 0.412 |
| B1 | F | line | 18 (18) / 18 | 37.7% / 19.7% | 38.6% / 20.4% | 214 / 83 / 311 | 0.055 | 42.2% / 26.4%, 243/84/281, 0.256 |
| B1 | S | default | 113 (113) / 116 | 34.5% / 15.1% | 35.6% / 17.3% | 213 / 84 / 311 | 0.028 | 39.5% / 20.1%, 239/86/283, 0.322 |
| B1 | S | main | 113 (113) / 116 | 34.5% / 15.1% | 35.6% / 17.3% | 213 / 84 / 311 | 0.028 | 39.5% / 20.1%, 239/86/283, 0.317 |
| B1 | S | strict | 113 (113) / 116 | 34.0% / 14.9% | 35.6% / 17.3% | 215 / 85 / 308 | 0.049 | 39.5% / 20.1%, 241/87/280, 0.211 |
| B1 | S | line | 113 (113) / 116 | 34.2% / 14.7% | 35.6% / 17.3% | 221 / 88 / 299 | 0.110 | 39.5% / 20.1%, 248/90/270, 0.107 |
| B1b | R | default | 175 (175) / 175 | 43.5% / 27.6% | 39.7% / 24.7% | 46 / 27 / 110 | 3.1e-05 | 46.1% / 37.1%, 94/27/62, 0.007 |
| B1b | R | main | 175 (175) / 175 | 43.4% / 27.6% | 39.7% / 24.7% | 47 / 27 / 109 | 4.6e-05 | 46.1% / 37.1%, 95/27/61, 0.005 |
| B1b | R | strict | 175 (175) / 175 | 41.5% / 26.7% | 39.7% / 24.7% | 50 / 27 / 106 | 0.00093 | 46.1% / 37.1%, 99/27/57, 0.00047 |
| B1b | R | line | 175 (175) / 175 | 43.3% / 27.6% | 39.7% / 24.7% | 46 / 27 / 110 | 4.1e-05 | 46.1% / 37.1%, 96/27/60, 0.003 |
| B3 | A | default | 297 (294) / 321 | 40.0% / 23.5% | 33.9% / 12.0% | 65 / 24 / 199 | 2.1e-12 | 37.2% / 23.9%, 117/24/147, 0.131 |
| B3 | A | main | 297 (294) / 321 | 39.7% / 22.5% | 33.9% / 12.0% | 66 / 24 / 198 | 7.2e-12 | 37.2% / 23.9%, 118/24/146, 0.181 |
| B3 | A | strict | 296 (293) / 321 | 39.3% / 22.0% | 33.9% / 12.0% | 67 / 24 / 197 | 2.5e-11 | 37.2% / 23.9%, 120/24/144, 0.274 |
| B3 | A | line | 295 (292) / 321 | 39.5% / 20.3% | 33.9% / 12.0% | 68 / 25 / 195 | 4.9e-11 | 37.2% / 23.9%, 123/25/140, 0.607 |

Re-recorded trace rows: 273; line estimate changes the selection: old 34, new 15; failing tests dropped (new): 0. Check on 40 stored changed rows (old testmon selection): dropped count equal on 40, share within 0.1 pp on 37.

### 9c. Ordering analysis (ORDERING.md): testmon's rows

results/stats/ordering.json's cases, testmon's entry recomputed for the re-recorded breaking cases with ordering.py's own order/t1 (O0, O1, OR; files and tests) on the re-recorded selection; then ordering.report. Old lines first, new second.


## B1 (116 breaking cases)

| tool | ordering | D 1% | D 5% | D 10% | D 25% | T1 median | T1 mean | not detected |
|---|---|---|---|---|---|---|---|---|
| testmon (old) | O0 | 30 (26%) | 51 (44%) | 66 (57%) | 81 (70%) | 5.9% | 20.3% | 7 of 116 |
| testmon (new) | O0 | 30 (26%) | 51 (44%) | 66 (57%) | 81 (70%) | 5.9% | 20.2% | 7 of 116 |
| testmon (old) | O0 (tests) | 30 (26%) | 51 (44%) | 66 (57%) | 81 (70%) | 5.9% | 20.3% | 7 of 116 |
| testmon (new) | O0 (tests) | 30 (26%) | 51 (44%) | 66 (57%) | 81 (70%) | 5.9% | 20.2% | 7 of 116 |
| testmon (old) | O1 | 43 (37%) | 65 (56%) | 71 (61%) | 79 (68%) | 1.9% | 24.4% | 7 of 116 |
| testmon (new) | O1 | 44 (38%) | 66 (57%) | 73 (63%) | 79 (68%) | 1.8% | 24.2% | 7 of 116 |
| testmon (old) | O1 (tests) | 78 (67%) | 89 (77%) | 93 (80%) | 104 (90%) | 0.1% | 4.4% | 7 of 116 |
| testmon (new) | O1 (tests) | 78 (67%) | 89 (77%) | 93 (80%) | 104 (90%) | 0.1% | 4.4% | 7 of 116 |
| testmon (old) | OR | 92 (79%) | 102 (88%) | 104 (90%) | 107 (92%) | 0.1% | 1.5% | 7 of 116 |
| testmon (new) | OR | 92 (79%) | 102 (88%) | 104 (90%) | 107 (92%) | 0.1% | 1.5% | 7 of 116 |
| testmon (old) | OR (tests) | 108 (93%) | 109 (94%) | 109 (94%) | 109 (94%) | 0.0% | 0.1% | 7 of 116 |
| testmon (new) | OR (tests) | 108 (93%) | 109 (94%) | 109 (94%) | 109 (94%) | 0.0% | 0.1% | 7 of 116 |

## B1b (175 breaking cases)

| tool | ordering | D 1% | D 5% | D 10% | D 25% | T1 median | T1 mean | not detected |
|---|---|---|---|---|---|---|---|---|
| testmon (old) | O0 | 26 (15%) | 46 (26%) | 55 (31%) | 72 (41%) | 31.8% | 49.6% | 2 of 175 |
| testmon (new) | O0 | 26 (15%) | 48 (27%) | 57 (33%) | 81 (46%) | 29.2% | 46.3% | 2 of 175 |
| testmon (old) | O0 (tests) | 26 (15%) | 46 (26%) | 55 (31%) | 72 (41%) | 31.8% | 49.6% | 2 of 175 |
| testmon (new) | O0 (tests) | 26 (15%) | 48 (27%) | 57 (33%) | 81 (46%) | 29.2% | 46.3% | 2 of 175 |
| testmon (old) | O1 | 46 (26%) | 55 (31%) | 72 (41%) | 97 (55%) | 22.1% | 25.5% | 2 of 175 |
| testmon (new) | O1 | 51 (29%) | 70 (40%) | 79 (45%) | 112 (64%) | 17.0% | 21.5% | 2 of 175 |
| testmon (old) | O1 (tests) | 103 (59%) | 131 (75%) | 149 (85%) | 167 (95%) | 0.6% | 4.6% | 2 of 175 |
| testmon (new) | O1 (tests) | 110 (63%) | 141 (81%) | 154 (88%) | 167 (95%) | 0.5% | 4.0% | 2 of 175 |
| testmon (old) | OR | 127 (73%) | 159 (91%) | 163 (93%) | 172 (98%) | 0.2% | 2.1% | 2 of 175 |
| testmon (new) | OR | 129 (74%) | 161 (92%) | 163 (93%) | 172 (98%) | 0.2% | 2.0% | 2 of 175 |
| testmon (old) | OR (tests) | 172 (98%) | 173 (99%) | 173 (99%) | 173 (99%) | 0.0% | 0.1% | 2 of 175 |
| testmon (new) | OR (tests) | 172 (98%) | 173 (99%) | 173 (99%) | 173 (99%) | 0.0% | 0.1% | 2 of 175 |

## B3 (322 breaking cases)

| tool | ordering | D 1% | D 5% | D 10% | D 25% | T1 median | T1 mean | not detected |
|---|---|---|---|---|---|---|---|---|
| testmon (old) | O0 | 165 (51%) | 230 (71%) | 250 (78%) | 269 (84%) | 0.8% | 10.3% | 0 of 322 |
| testmon (new) | O0 | 165 (51%) | 230 (71%) | 252 (78%) | 270 (84%) | 0.8% | 10.2% | 0 of 322 |
| testmon (old) | O0 (tests) | 165 (51%) | 230 (71%) | 250 (78%) | 269 (84%) | 0.8% | 10.3% | 0 of 322 |
| testmon (new) | O0 (tests) | 165 (51%) | 230 (71%) | 252 (78%) | 270 (84%) | 0.8% | 10.2% | 0 of 322 |
| testmon (old) | O1 | 219 (68%) | 267 (83%) | 286 (89%) | 295 (92%) | 0.1% | 5.1% | 0 of 322 |
| testmon (new) | O1 | 225 (70%) | 279 (87%) | 288 (89%) | 295 (92%) | 0.1% | 4.7% | 0 of 322 |
| testmon (old) | O1 (tests) | 286 (89%) | 312 (97%) | 314 (98%) | 318 (99%) | 0.0% | 1.0% | 0 of 322 |
| testmon (new) | O1 (tests) | 289 (90%) | 313 (97%) | 314 (98%) | 318 (99%) | 0.0% | 0.9% | 0 of 322 |
| testmon (old) | OR | 284 (88%) | 312 (97%) | 315 (98%) | 318 (99%) | 0.0% | 1.0% | 0 of 322 |
| testmon (new) | OR | 284 (88%) | 312 (97%) | 315 (98%) | 318 (99%) | 0.0% | 1.0% | 0 of 322 |
| testmon (old) | OR (tests) | 322 (100%) | 322 (100%) | 322 (100%) | 322 (100%) | 0.0% | 0.0% | 0 of 322 |
| testmon (new) | OR (tests) | 322 (100%) | 322 (100%) | 322 (100%) | 322 (100%) | 0.0% | 0.0% | 0 of 322 |

## held-out (17 breaking cases)

| tool | ordering | D 1% | D 5% | D 10% | D 25% | T1 median | T1 mean | not detected |
|---|---|---|---|---|---|---|---|---|
| testmon (old) | O0 | 6 (35%) | 7 (41%) | 10 (59%) | 15 (88%) | 6.9% | 9.9% | 0 of 17 |
| testmon (new) | O0 | 6 (35%) | 7 (41%) | 10 (59%) | 15 (88%) | 6.9% | 9.9% | 0 of 17 |
| testmon (old) | O0 (tests) | 6 (35%) | 7 (41%) | 10 (59%) | 15 (88%) | 6.9% | 9.9% | 0 of 17 |
| testmon (new) | O0 (tests) | 6 (35%) | 7 (41%) | 10 (59%) | 15 (88%) | 6.9% | 9.9% | 0 of 17 |
| testmon (old) | O1 | 5 (29%) | 7 (41%) | 10 (59%) | 13 (76%) | 6.6% | 16.5% | 0 of 17 |
| testmon (new) | O1 | 5 (29%) | 7 (41%) | 10 (59%) | 13 (76%) | 6.6% | 16.5% | 0 of 17 |
| testmon (old) | O1 (tests) | 6 (35%) | 11 (65%) | 14 (82%) | 16 (94%) | 2.4% | 6.2% | 0 of 17 |
| testmon (new) | O1 (tests) | 6 (35%) | 11 (65%) | 14 (82%) | 16 (94%) | 2.4% | 6.2% | 0 of 17 |
| testmon (old) | OR | 9 (53%) | 11 (65%) | 14 (82%) | 17 (100%) | 0.4% | 4.7% | 0 of 17 |
| testmon (new) | OR | 9 (53%) | 11 (65%) | 14 (82%) | 17 (100%) | 0.4% | 4.7% | 0 of 17 |
| testmon (old) | OR (tests) | 17 (100%) | 17 (100%) | 17 (100%) | 17 (100%) | 0.0% | 0.1% | 0 of 17 |
| testmon (new) | OR (tests) | 17 (100%) | 17 (100%) | 17 (100%) | 17 (100%) | 0.0% | 0.1% | 0 of 17 |

Primary comparison (ValueRTS O2 against testmon O1, files, within 5%; exact McNemar, Holm over the benchmarks):

| Benchmark | old: n, VR only, testmon only, p, Holm | new |
|---|---|---|
| B1 | 116, 22, 14, 0.243, 0.486 | 116, 21, 14, 0.311, 0.621 |
| B1b | 175, 78, 1, 2.6e-22, 1.1e-21 | 175, 62, 0, 4.3e-19, 1.7e-18 |
| B3 | 322, 39, 11, 9e-05, 0.00027 | 322, 27, 11, 0.014, 0.042 |
| held-out | 17, 2, 1, 1.000, 1.000 | 17, 2, 1, 1.000, 1.000 |

Re-recorded breaking cases recomputed: 171. Check: the old selection recomputed the same way gives the stored T1 on 30 of 30 cases.

## 10. Figures that differ from PAPER_CHECKS.md of 20 Dec (old beside new)

Source: git 231b22cfb: results/paper_checks/paper_checks.json (PAPER_CHECKS.md of 20 Dec, 567c3e703); items 4a (Part A main family), 4b, 4c, 5 and 6. Proportions in percentage points (pp) where they are shares or complete rates.

### Over 0.5 percentage points

| Figure | 20 Dec | now | pp |
|---|---|---|---|
| A1 B1 ValueRTS vs testmon: other_complete share | 0.8966 | 0.8879 | -0.86 |
| A1 B1 ValueRTS vs NameRTS: other_complete share | 0.819 | 0.8276 | +0.86 |
| A1 B1b ValueRTS vs NameRTS: other_complete share | 0.9231 | 0.9281 | +0.51 |
| A1 B3 ValueRTS vs testmon: other_complete share | 0.8199 | 0.8075 | -1.24 |
| A1 B3 ValueRTS vs NameRTS: other_complete share | 0.8057 | 0.8121 | +0.64 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs testmon: other_complete share | 0.881 | 0.8333 | -4.76 |
| A1 B3 sphinx-doc__sphinx ValueRTS vs NameRTS: other_complete share | 0.7381 | 0.7619 | +2.38 |
| A2 B1 share ValueRTS vs testmon: other_median | 0.2005 | 0.1731 | -2.74 |
| A2 B1 share ValueRTS vs testmon: other_mean | 0.395 | 0.3561 | -3.89 |
| A2 B1b share ValueRTS vs testmon: other_median | 0.3712 | 0.2467 | -12.45 |
| A2 B1b share ValueRTS vs testmon: other_mean | 0.4613 | 0.3972 | -6.41 |
| A2 B1b share ValueRTS vs NameRTS: valuerts_median | 0.2109 | 0.2538 | +4.29 |
| A2 B1b share ValueRTS vs NameRTS: valuerts_mean | 0.3712 | 0.3898 | +1.86 |
| A2 B1b share ValueRTS vs NameRTS: other_median | 0.4779 | 0.4866 | +0.87 |
| A2 B3 share ValueRTS vs testmon: other_median | 0.2492 | 0.1233 | -12.59 |
| A2 B3 share ValueRTS vs testmon: other_mean | 0.372 | 0.338 | -3.40 |
| A2 B3 share ValueRTS vs NameRTS: other_median | 0.6108 | 0.6472 | +3.64 |
| by kind both: other_median | 0.5959 | 0.5456 | -5.03 |
| by kind both: other_mean | 0.5508 | 0.5272 | -2.36 |
| by kind docstring/formatting only: other_median | 0.7078 | 0.4612 | -24.66 |
| by kind docstring/formatting only: other_mean | 0.5248 | 0.4464 | -7.84 |
| by kind function body only: other_median | 0.0934 | 0.0725 | -2.09 |
| by kind function body only: other_mean | 0.3127 | 0.2601 | -5.26 |
| by kind import-time only: other_median | 0.0593 | 0.0524 | -0.69 |
| by kind import-time only: other_mean | 0.2691 | 0.2137 | -5.54 |
| by kind all: other_median | 0.2005 | 0.1731 | -2.74 |
| by kind all: other_mean | 0.395 | 0.3561 | -3.89 |
| 90% shortcut: testmon_mean_on_them | 0.8897 | 0.8671 | -2.26 |
| 90% shortcut: testmon_median_on_them | 0.9795 | 0.9609 | -1.86 |

### Other differences

| Figure | 20 Dec | now | pp |
|---|---|---|---|
| A1 B1 ValueRTS vs testmon: other_complete | 104 | 103 |  |
| A1 B1 ValueRTS vs testmon: valuerts_only | 9 | 10 |  |
| A1 B1 ValueRTS vs testmon: p | 0.00390625 | 0.001953125 |  |
| A1 B1 ValueRTS vs NameRTS: other_complete | 95 | 96 |  |
| A1 B1 ValueRTS vs NameRTS: valuerts_only | 18 | 17 |  |
| A1 B1 ValueRTS vs NameRTS: p | 7.62939453125e-06 | 1.52587890625e-05 |  |
| A1 B1b ValueRTS vs NameRTS: n | 143 | 167 |  |
| A1 B1b ValueRTS vs NameRTS: valuerts_complete | 143 | 167 |  |
| A1 B1b ValueRTS vs NameRTS: other_complete | 132 | 155 |  |
| A1 B1b ValueRTS vs NameRTS: valuerts_only | 11 | 12 |  |
| A1 B1b ValueRTS vs NameRTS: p | 0.0009765625 | 0.00048828125 |  |
| A1 B3 ValueRTS vs testmon: other_complete | 264 | 260 |  |
| A1 B3 ValueRTS vs testmon: valuerts_only | 43 | 47 |  |
| A1 B3 ValueRTS vs testmon: p | 2.0377698612961126e-06 | 2.571572048082338e-07 |  |
| A1 B3 ValueRTS vs NameRTS: other_complete | 253 | 255 |  |
| A1 B3 ValueRTS vs NameRTS: other_only | 15 | 17 |  |
| A1 B3 ValueRTS vs NameRTS: p | 6.4590727912378805e-06 | 2.9304321745456655e-05 |  |
| A1 B3 sphinx-doc__sphinx ValueRTS vs testmon: other_complete | 74 | 70 |  |
| A1 B3 sphinx-doc__sphinx ValueRTS vs testmon: valuerts_only | 1 | 5 |  |
| A1 B3 sphinx-doc__sphinx ValueRTS vs testmon: p | 0.0703125 | 0.7744140625 |  |
| A1 B3 sphinx-doc__sphinx ValueRTS vs NameRTS: other_complete | 62 | 64 |  |
| A1 B3 sphinx-doc__sphinx ValueRTS vs NameRTS: other_only | 10 | 12 |  |
| A1 B3 sphinx-doc__sphinx ValueRTS vs NameRTS: p | 0.32693958282470703 | 0.5715881884098053 |  |
| A2 B1 share ValueRTS vs testmon: lower | 239 | 213 |  |
| A2 B1 share ValueRTS vs testmon: equal | 86 | 84 |  |
| A2 B1 share ValueRTS vs testmon: higher | 283 | 311 |  |
| A2 B1 share ValueRTS vs testmon: p | 0.32150748106997507 | 0.027535735995323243 |  |
| A2 B1 share ValueRTS vs NameRTS: lower | 294 | 297 |  |
| A2 B1 share ValueRTS vs NameRTS: higher | 241 | 238 |  |
| A2 B1 share ValueRTS vs NameRTS: other_mean | 0.4495 | 0.4526 | +0.31 |
| A2 B1 share ValueRTS vs NameRTS: p | 7.189013552384137e-10 | 3.2169278099467076e-10 |  |
| A2 B1b share ValueRTS vs testmon: lower | 94 | 46 |  |
| A2 B1b share ValueRTS vs testmon: higher | 62 | 110 |  |
| A2 B1b share ValueRTS vs testmon: p | 0.006822506266772664 | 3.0997863103573815e-05 |  |
| A2 B1b share ValueRTS vs NameRTS: n | 143 | 167 |  |
| A2 B1b share ValueRTS vs NameRTS: lower | 99 | 108 |  |
| A2 B1b share ValueRTS vs NameRTS: higher | 43 | 58 |  |
| A2 B1b share ValueRTS vs NameRTS: other_mean | 0.4903 | 0.4862 | -0.41 |
| A2 B1b share ValueRTS vs NameRTS: p | 7.028131459934044e-08 | 1.6246308276383505e-06 |  |
| A2 B3 share ValueRTS vs testmon: lower | 110 | 58 |  |
| A2 B3 share ValueRTS vs testmon: higher | 138 | 190 |  |
| A2 B3 share ValueRTS vs testmon: p | 0.13795972543639282 | 1.0340814000495272e-11 |  |
| A2 B3 share ValueRTS vs NameRTS: other_mean | 0.5587 | 0.5604 | +0.17 |
| A2 B3 share ValueRTS vs NameRTS: p | 1.4329775813157566e-09 | 1.1188081535970011e-09 |  |
| by kind both: lower | 124 | 118 |  |
| by kind both: equal | 13 | 11 |  |
| by kind both: higher | 120 | 128 |  |
| by kind both: p | 0.027519107606017675 | 0.3712181756751497 |  |
| by kind docstring/formatting only: p | 0.013671875 | 0.02734375 |  |
| by kind function body only: lower | 32 | 15 |  |
| by kind function body only: higher | 120 | 137 |  |
| by kind function body only: p | 4.3996759878432973e-05 | 4.92896544417269e-15 |  |
| by kind import-time only: lower | 72 | 69 |  |
| by kind import-time only: higher | 38 | 41 |  |
| by kind import-time only: p | 0.02089954200047684 | 0.20873850572148833 |  |
| by kind all: lower | 239 | 213 |  |
| by kind all: equal | 86 | 84 |  |
| by kind all: higher | 283 | 311 |  |
| by kind all: p | 0.32150748106997507 | 0.027535735995323243 |  |
| NameRTS B1 S share (20 Dec: isolated substituted for 5 projects; now: final rows): mean | 0.4524 | 0.4526 | +0.02 |

