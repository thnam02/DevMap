# Audit of the evaluation: harness faults that change numbers without an error (2026-12-17)

**Scoring:** the visible rule is the main scoring (`missed_visible`; results/SCORING_VISIBLE.md). The original rule (`missed`) is shown beside it. The B3 visible rule includes the session-level case rule.

A check of the evaluation, not a new experiment. Parts 1 and 3 read stored data only. They ran on the side slice (CPU 5, SCHED_IDLE, nice 19, idle IO, MemoryMax 2G, no swap). No tool code, harness code or scoring code was changed, and no row was touched. Every fault below is reported for the user's decision; none is fixed.

| Part | State | Script (commit) | Output (commit) |
|---|---|---|---|
| 1. Count reconciliation, v2.5.1 results | done | research/v2/audit_part1.py (2ff0c841, 32a1ab5e, 09596902) | results/audit/part1.json (eea19d0f) |
| 2. Fresh-run spot check | sample drawn and committed; runs wait for Track E and Track F | research/v2/audit_sample.py (43176cd9) | results/audit/sample.json (898d52ef) |
| 3. Independent re-scoring, every counted row | done: 17,032 entries agree, 0 disagree | research/v2/audit_rescore.py (0ec16f8c, 092deb9a, 9945e781) | results/audit/part3.json (52871f12) |
| Tables | rendered from the outputs | research/v2/audit_tables.py (17295fb4, 2964bbe6) | this file |

Part 1 is repeated for the v2.6.0 results after Track E.

## Findings

### Faults that change committed numbers without an error

**A1. VALUERTS_V25.md counts NameRTS entries whose own run did not run as runs.**
- `vo_report._stats` keeps every entry without `error` (vo_report.py:78). Every other report leaves `did_not_run` entries out of that tool's numbers, as b1b/report.md states ("never counted as a miss"). Those reports are b1b.py, b3.py, visible.py:383, end_to_end.py:155 and import_split.py:469.
- B1b (ValueRTS-only redo, scenario R), NameRTS:
  - the report gives 263 instances, 45 with a miss and 1,130 failing tests missed;
  - without the did_not_run entries it is 224 instances, 17 with a miss and 1,073 tests;
  - the 39 did_not_run entries bring 28 instances with a miss and 57 tests.
- B1 sqlalchemy, NameRTS: 52 pairs against 51 in S and in F. That entry has no miss; the miss columns also differ there, by S1 below.
- Only NameRTS rows of VALUERTS_V25.md are affected. ValueRTS, its traditional mode and the other tools never carry `did_not_run` (Part 1 per-tool tables).

**A2. b1b/report.md leaves pydata__xarray-7179 out of every count.**
- Its row (results/b1b/rows.w1.jsonl:19) has:
  - status ok;
  - `inclusion.included` true;
  - `R.timeout` true and no `R.tools`.
- The report counts only rows with `R.tools`. The xarray header therefore says 37 counted + 70 excluded by inclusion + 1 skipped + 0 errors = 108, while 109 instances are planned. The instance is in no bucket and no reason is given.
- B1 names a timed-out scenario as excluded. B1b has no such line.
- No tool's numbers change; one case is missing from the reconciliation.

**A3. SCORING_VISIBLE.md has no held-out and no B3 rows, though its text says they are added when they run.**
- `visible.sources()` globs `results/heldout/*/rows.w*.jsonl`. The held-out rows are at `results/heldout/b1/<project>/rows.w*.jsonl`, so the glob matches nothing, and there is no B3 source at all.
- The held-out and B3 reports score the visible rule from the rows themselves; Part 3 agrees with every counted entry of both. Only this summary file is incomplete.

**A4. Two committed B1b views count different instance sets without saying so.**
- VALUERTS_V25.md's B1b section counts all 270 redo rows ("270 rows on v2.5.1 (of 270 stored)"), with the inclusion rule not applied and not mentioned.
- b1b/report.md counts the instances the inclusion rule keeps: 159 at its 2026-12-09 commit, 169 now with 10 sympy.
- Neither table is wrong by itself, but a B1b figure quoted from VALUERTS_V25.md is over a different set. Which one to cite, or whether to label it, is the user's call.

### Not a number change: re-run entries whose selection is not stored

Some tool entries were replaced by a later re-run:
- EkstaP option (a), 2026-11-28;
- testmon with an adjusted setting, 2026-12-05;
- TDAD static re-run, 2026-12-08;
- NameRTS and EkstaP in one process, sqlalchemy ranks 0-14, 2026-12-16.

These re-runs stored their counts and missed lists, but not their selections. The selection side file still holds the earlier run's selection. Their verdicts cannot be re-scored from stored raw outputs (Part 3, "entry from a later re-run").

Re-scored against the earlier side file instead, the verdict still matches for 126 of 133 such entries. The 7 that differ are expected, because those re-runs changed the selection. Only a fresh run checks them (Part 2). namerts_rerun.py is the one re-run that keeps its selection (`selection_raw`); Part 3 uses it.

### Stale reports (the rows changed after the report was committed; the recount matches the rows)
- **S1.** b1/report.md (c8d51efb, 2026-12-15 13:12Z), sqlalchemy:
  - the report has NameRTS and EkstaP on 37 pairs;
  - since ec3dda87 (2026-12-16 06:07Z, the one-process re-run of ranks 0-14) the rows have 51 and 52;
  - the visible columns differ accordingly, for example EkstaP S 0/4 against 0/5 breaking pairs.
- **S2.** VALUERTS_V25.md (b6a33737, 2026-12-16 03:10Z): sqlalchemy NameRTS also predates ec3dda87, on top of A1.
- **S3.** b1b/report.md (564296e5, 2026-12-09) has no sympy section. 10 sympy instances are counted now; B1b sympy is running, with 15 of its 25 not run yet.

These reports are regenerated with the gate tables. The audit found no fault in their computation beyond A1 to A4.

### Queued jobs marked done with 0 rows
- **B1 xarray, 2026-12-01** (~/proviso-logs/b1.log): "exit 0 after 4549 s", "committed xarray (0 ok, 50 skip, 0 error)". The job finished without an error and with no counted pair. Those 50 rows were superseded on 2026-12-03 and xarray was run again; the current 50 rows come from that run. Already handled; listed as asked.
- **B1b sympy v2.5.1, first start** (~/proviso-logs/b1b.log): "committed B1b sympy__sympy (0 v2.5.1 rows ...)". A start-up crash, known (FIX_ESTIMATE.md); it restarted on 2026-12-16 and is running.
- Done flags of jobs that write benchmark rows have their full row counts:
  - b3: 449 of 449;
  - heldout: 300 of 300;
  - sqla, sqla_rerun and sqla_rerun1p: 52 pairs; the 15 one-process pairs appear as 30 EkstaP and 28 NameRTS re-run entries;
  - dask3 and dask_window: 50 pairs.
- The other done flags mark measurements, not benchmark rows, and were not checked here.

### Cases with more than one stored row
- B1 has 208 such cases, B1b 199 and B3 24.
- Every one is a single live row plus superseded rows; no case has two live rows. The live row is used in each, as each benchmark's reader does (last row wins).
- The full list, with the row used and the reasons, is in the tables below.

### Counts add up
- **B1**: 706 ids with a row. 608 are counted and 98 are datasette rows superseded for a missing httpx. There is no frozen planned list, because B1 walks candidates until 50 pairs are ok. Four projects have 52 pairs (3 workers overshoot 50), and the report counts all 52.
- **B1-H**: 300 of 300.
- **B1b**: 377 planned and 362 run. The 15 not run are sympy, in flight. Every case is in one bucket; xarray-7179 is the "status ok but no tools" bucket (A2).
- **B3**: 449 of 449, with 322 counted. The report's counted table has 191 cases, the 322 less those where TDAD (123) or NameRTS (8) has no result (its "every tool on the same cases" rule); the recount matches it.
- No case is in two buckets.

### Part 3 in short
The independent re-scoring imports nothing from the harness and rebuilds the universe from the stored base outcomes and map keys. It agrees with the stored verdict on every counted entry it could re-score: 17,032 entries (visible and original rule both), 0 disagreements. That includes every counted B1-H entry (4,198) and every counted B3 entry (2,123). The counts per benchmark and tool are in the Part 3 tables.

Not re-scorable (10,107 entries), with reasons:
- older rows without a selection side file: the v2.3.2-era rows of 8 B1 projects, 89 B1b instances, and the ablation columns;
- tools whose stored numbers were kept from an earlier scoring (`rescore_status: not re-scored`);
- the re-run entries above.

21 testmon entries (pylint, B1 redo, and B1b redo) store a selected count about 9 higher than the recount from the side file. The verdict agrees on all 21. The extra tests are not the tree-path rename and are not explained by the stored data.

Corrections to the audit's own script during the work, each against a documented rule, each committed before its numbers:
- B3 session-level cases are scored the same way under both rules (b3/report.md);
- the redo's missing tests come from the scenario's `new_map_missing`, because the new map is not kept;
- re-run entries are taken from `selection_raw`, or not re-scored;
- a B3 session case whose tool run crashed on the collection error needs no stored selection.

## Part 2: time estimate for the sample (before any run)
- **Source:** the stored per-case times, `secs` and B3's `instance_setup_s` once per instance, of the 81 sampled cases. They are about 68 h serial per tool version:
  - B1: 17.4 h, of which sympy 8.6 h;
  - B1-H: 7.3 h;
  - B1b: 16.6 h, of which sympy 12.4 h;
  - B3: 27.1 h, of which sympy 23.8 h.
- **Sympy** is 45 of the 68 h. The longest single case is a B3 sympy case of about 5 h.
- **Both versions:** about 137 h serial for v2.5.1 and v2.6.0.
- **Wall clock:** with 3 workers where memory allows (4 GB per sympy worker), about 1 to 1.5 days per version, so about 2.5 to 3 days for both.
- **Without the sympy cases:** about 24 h serial per version.
- **Caveat:** the stored times were partly measured on contended slices, so these are estimates, not commitments.

## Part 1 tables

### B1: cases (pairs)

| Project | Planned | With a live row | counted (status ok) | excluded: superseded: superseded 2026-11-28: environment lacked httpx (older datasette commi… | Sum | Adds up |
|---|---|---|---|---|---|---|
| pvlib | 50 | 50 | 50 | 0 | 50 | yes |
| pygments | 52 | 52 | 52 | 0 | 52 | yes |
| loguru | 50 | 50 | 50 | 0 | 50 | yes |
| datasette | 150 | 52 | 52 | 98 | 150 | yes |
| sqlglot | 52 | 52 | 52 | 0 | 52 | yes |
| pylint | 50 | 50 | 50 | 0 | 50 | yes |
| seaborn | 50 | 50 | 50 | 0 | 50 | yes |
| sympy | 50 | 50 | 50 | 0 | 50 | yes |
| sphinx | 50 | 50 | 50 | 0 | 50 | yes |
| xarray | 50 | 50 | 50 | 0 | 50 | yes |
| dask | 50 | 50 | 50 | 0 | 50 | yes |
| sqlalchemy | 52 | 52 | 52 | 0 | 52 | yes |
| **all** | 706 | 608 | 608 | 98 | 706 | yes |

Planned list: no frozen planned list for B1 (b1.candidates walks git/NameRTS lists until 50 ok rows): every id with a row (rows files or superseded.jsonl).

### B1: per tool and scenario, over the planned cases

Scenario S:

| Tool | counted | excluded: case not ok | excluded: tool did not run | excluded: tool error | Sum | Planned (projects with the tool) | Adds up | Projects |
|---|---|---|---|---|---|---|---|---|
| proviso | 608 | 98 | 0 | 0 | 706 | 706 | yes | all |
| traditional | 608 | 98 | 0 | 0 | 706 | 706 | yes | all |
| testmon | 608 | 98 | 0 | 0 | 706 | 706 | yes | all |
| namerts | 606 | 98 | 1 | 1 | 706 | 706 | yes | all |
| ekstap | 608 | 98 | 0 | 0 | 706 | 706 | yes | all |
| tdad | 538 | 98 | 0 | 70 | 706 | 706 | yes | all |
| run_all | 608 | 98 | 0 | 0 | 706 | 706 | yes | all |
| proviso-fallbacks | 356 | 98 | 0 | 0 | 454 | 454 | yes | pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn |
| proviso-files | 356 | 98 | 0 | 0 | 454 | 454 | yes | pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn |
| proviso-nameindex | 356 | 98 | 0 | 0 | 454 | 454 | yes | pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn |
| proviso-nofixattr | 356 | 98 | 0 | 0 | 454 | 454 | yes | pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn |
| proviso-snapshot | 356 | 98 | 0 | 0 | 454 | 454 | yes | pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn |
| proviso-v2.3.2 | 154 | 0 | 0 | 0 | 154 | 154 | yes | pygments, loguru, sqlglot |

Scenario F:

| Tool | counted | excluded: case not ok | excluded: tool did not run | excluded: tool error | Sum | Planned (projects with the tool) | Adds up | Projects |
|---|---|---|---|---|---|---|---|---|
| proviso | 608 | 98 | 0 | 0 | 706 | 706 | yes | all |
| traditional | 608 | 98 | 0 | 0 | 706 | 706 | yes | all |
| testmon | 608 | 98 | 0 | 0 | 706 | 706 | yes | all |
| namerts | 606 | 98 | 1 | 1 | 706 | 706 | yes | all |
| ekstap | 608 | 98 | 0 | 0 | 706 | 706 | yes | all |
| tdad | 538 | 98 | 0 | 70 | 706 | 706 | yes | all |
| run_all | 608 | 98 | 0 | 0 | 706 | 706 | yes | all |
| proviso-fallbacks | 356 | 98 | 0 | 0 | 454 | 454 | yes | pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn |
| proviso-files | 356 | 98 | 0 | 0 | 454 | 454 | yes | pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn |
| proviso-nameindex | 356 | 98 | 0 | 0 | 454 | 454 | yes | pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn |
| proviso-nofixattr | 356 | 98 | 0 | 0 | 454 | 454 | yes | pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn |
| proviso-snapshot | 356 | 98 | 0 | 0 | 454 | 454 | yes | pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn |
| proviso-v2.3.2 | 154 | 0 | 0 | 0 | 154 | 154 | yes | pygments, loguru, sqlglot |

### B1-H: cases (pairs)

| Project | Planned | With a live row | counted (status ok) | Sum | Adds up |
|---|---|---|---|---|---|
| boto3 | 50 | 50 | 50 | 50 | yes |
| fsspec | 50 | 50 | 50 | 50 | yes |
| networkx | 50 | 50 | 50 | 50 | yes |
| packaging | 50 | 50 | 50 | 50 | yes |
| s3transfer | 50 | 50 | 50 | 50 | yes |
| urllib3 | 50 | 50 | 50 | 50 | yes |
| **all** | 300 | 300 | 300 | 300 | yes |

Planned list: results/heldout/selection.json (frozen 2026-12-02).

### B1-H: per tool and scenario, over the planned cases

Scenario S:

| Tool | counted | excluded: tool error | Sum | Planned (projects with the tool) | Adds up | Projects |
|---|---|---|---|---|---|---|
| proviso | 300 | 0 | 300 | 300 | yes | all |
| traditional | 300 | 0 | 300 | 300 | yes | all |
| testmon | 300 | 0 | 300 | 300 | yes | all |
| namerts | 300 | 0 | 300 | 300 | yes | all |
| ekstap | 299 | 1 | 300 | 300 | yes | all |
| tdad | 300 | 0 | 300 | 300 | yes | all |
| run_all | 300 | 0 | 300 | 300 | yes | all |

Scenario F:

| Tool | counted | excluded: tool error | Sum | Planned (projects with the tool) | Adds up | Projects |
|---|---|---|---|---|---|---|
| proviso | 300 | 0 | 300 | 300 | yes | all |
| traditional | 300 | 0 | 300 | 300 | yes | all |
| testmon | 300 | 0 | 300 | 300 | yes | all |
| namerts | 300 | 0 | 300 | 300 | yes | all |
| ekstap | 299 | 1 | 300 | 300 | yes | all |
| tdad | 300 | 0 | 300 | 300 | yes | all |
| run_all | 300 | 0 | 300 | 300 | yes | all |

### B1b: cases

Planned 377 (results/b1b/sample_list.txt, sympy cut to its first 25 (b1b.SUBSET)); with a live row 362; rows not in the planned list 6.

| Bucket | Cases |
|---|---|
| counted | 169 |
| excluded: skip: no outcomes | 76 |
| excluded: inclusion rule (11% of tests fail at base (> 10%)) | 37 |
| excluded: inclusion rule (12% of tests fail at base (> 10%)) | 16 |
| excluded: not run yet (no row) | 15 |
| excluded: inclusion rule (13% of tests fail at base (> 10%)) | 12 |
| excluded: inclusion rule (14% of tests fail at base (> 10%)) | 12 |
| excluded: inclusion rule (31% of tests fail at base (> 10%)) | 9 |
| excluded: inclusion rule (36% of tests fail at base (> 10%)) | 7 |
| excluded: skip: does not build/install here | 5 |
| excluded: inclusion rule (15% of tests fail at base (> 10%)) | 3 |
| excluded: inclusion rule (44% of tests fail at base (> 10%)) | 2 |
| excluded: inclusion rule (70% of tests fail at base (> 10%); universe takes …) | 2 |
| excluded: inclusion rule (76% of tests fail at base (> 10%); universe takes …) | 2 |
| excluded: inclusion rule (77% of tests fail at base (> 10%); universe takes …) | 2 |
| excluded: inclusion rule (79% of tests fail at base (> 10%); universe takes …) | 2 |
| excluded: inclusion rule (80% of tests fail at base (> 10%); universe takes …) | 2 |
| excluded: inclusion rule (18% of tests fail at base (> 10%)) | 1 |
| excluded: inclusion rule (30% of tests fail at base (> 10%)) | 1 |
| excluded: inclusion rule (35% of tests fail at base (> 10%)) | 1 |
| excluded: status ok but R has no tools (R.timeout=True) — no named reason in the report | 1 |
| **sum** | 377 (planned 377: adds up) |

B1b: per tool, over the 169 counted cases

| Tool | counted | excluded: no entry for the tool | excluded: tool did not run | excluded: tool error |
|---|---|---|---|---|
| proviso | 169 | 0 | 0 | 0 |
| traditional | 169 | 0 | 0 | 0 |
| testmon | 168 | 0 | 0 | 1 |
| namerts | 128 | 0 | 34 | 7 |
| ekstap | 168 | 0 | 0 | 1 |
| tdad | 159 | 0 | 0 | 10 |
| run_all | 169 | 0 | 0 | 0 |
| proviso-v2.3.2 | 16 | 153 | 0 | 0 |

### B3: cases

Planned 449 (results/swe/sample.json (181 instances)); with a live row 449; rows not in the planned list 0.

| Bucket | Cases |
|---|---|
| counted | 322 |
| excluded: not reproduced (the patch breaks no test here) | 43 |
| excluded: inclusion rule (11% of tests fail at base (> 10%)) | 12 |
| excluded: not reproduced (the patch has no change of its own once SWE-bench'…) | 11 |
| excluded: not reproduced (the suite timed out after the patch) | 10 |
| excluded: inclusion rule (12% of tests fail at base (> 10%)) | 9 |
| excluded: inclusion rule (36% of tests fail at base (> 10%)) | 7 |
| excluded: inclusion rule (35% of tests fail at base (> 10%)) | 5 |
| excluded: not_runnable | 5 |
| excluded: inclusion rule (10% of tests fail at base (> 10%)) | 4 |
| excluded: inclusion rule (14% of tests fail at base (> 10%)) | 3 |
| excluded: inclusion rule (37% of tests fail at base (> 10%)) | 3 |
| excluded: inclusion rule (70% of tests fail at base (> 10%); universe takes …) | 3 |
| excluded: inclusion rule (76% of tests fail at base (> 10%); universe takes …) | 3 |
| excluded: not reproduced (the patch does not apply here: agent patch does no…) | 3 |
| excluded: error | 1 |
| excluded: inclusion rule (30% of tests fail at base (> 10%)) | 1 |
| excluded: inclusion rule (77% of tests fail at base (> 10%); universe takes …) | 1 |
| excluded: inclusion rule (79% of tests fail at base (> 10%); universe takes …) | 1 |
| excluded: not reproduced (the patch breaks no test here (1 failing test(s) a…) | 1 |
| excluded: not reproduced (the patch breaks no test here (1 failing test(s) w…) | 1 |
| **sum** | 449 (planned 449: adds up) |

B3: per tool, over the 322 counted cases

| Tool | counted | excluded: no result for the tool (RuntimeError('NameRTS\'s own test run re…) | excluded: no result for the tool (did not complete: TDAD's test linking ra…) |
|---|---|---|---|
| proviso | 322 | 0 | 0 |
| traditional | 322 | 0 | 0 |
| testmon | 322 | 0 | 0 |
| namerts | 314 | 8 | 0 |
| ekstap | 322 | 0 | 0 |
| tdad | 199 | 0 | 123 |
| run_all | 322 | 0 | 0 |

### Cases with more than one stored row

Rows: live rows (rows.w*.jsonl) and superseded rows (superseded.jsonl) of the same case. The row used is the last live row in the rows files (each benchmark's own reader), named file:line.

B1: 208 cases.

| Case | Rows | Row used | Why |
|---|---|---|---|
| pygments/312dd03fafbb | 2 | b1/pygments/rows.w0.jsonl:17 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family… |
| pygments/d3441d00a334 | 2 | b1/pygments/rows.w1.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family… |
| pygments/82e3442fa3c7 | 2 | b1/pygments/rows.w1.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family… |
| loguru/a486a6c00459 | 2 | b1/loguru/rows.w1.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family… |
| datasette/a8e13cc489b4 | 2 | b1/datasette/rows.w0.jsonl:1 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/d0836ddedc50 | 2 | b1/datasette/rows.w0.jsonl:2 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/8e17729ff3cd | 2 | b1/datasette/rows.w0.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/aa8c2e36f73b | 2 | b1/datasette/rows.w0.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/d9f9ed50276f | 2 | b1/datasette/rows.w0.jsonl:5 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/25886343588b | 2 | b1/datasette/rows.w0.jsonl:6 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/05ca128c0286 | 2 | b1/datasette/rows.w0.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/daf1989ebe95 | 2 | b1/datasette/rows.w0.jsonl:8 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/caf238aac86e | 2 | b1/datasette/rows.w0.jsonl:9 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/926c6ed2cbc7 | 2 | b1/datasette/rows.w0.jsonl:10 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/faff4c8820b2 | 2 | b1/datasette/rows.w0.jsonl:11 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/82ed8d47f9c4 | 2 | b1/datasette/rows.w0.jsonl:12 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/784695aea6dc | 2 | b1/datasette/rows.w0.jsonl:13 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/15388328307d | 2 | b1/datasette/rows.w0.jsonl:14 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/92c7d4b60888 | 2 | b1/datasette/rows.w0.jsonl:15 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/3f8d8417f6ac | 2 | b1/datasette/rows.w0.jsonl:16 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/506c4bb522e8 | 2 | b1/datasette/rows.w0.jsonl:17 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/c435a8003069 | 2 | b1/datasette/rows.w1.jsonl:1 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/e1a4e036355d | 2 | b1/datasette/rows.w1.jsonl:2 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/90f2f1910f26 | 2 | b1/datasette/rows.w1.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/5c9aa3e52ae3 | 2 | b1/datasette/rows.w1.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/287e8ba3b298 | 2 | b1/datasette/rows.w1.jsonl:5 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/b80535c48a21 | 2 | b1/datasette/rows.w1.jsonl:6 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/8614bb777992 | 2 | b1/datasette/rows.w1.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/9cdf95ac2c47 | 2 | b1/datasette/rows.w1.jsonl:8 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/d2098e9f84f3 | 2 | b1/datasette/rows.w1.jsonl:9 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/6dd5297b3429 | 2 | b1/datasette/rows.w1.jsonl:10 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/4bf30aaf8e83 | 2 | b1/datasette/rows.w1.jsonl:11 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/920adc6880c0 | 2 | b1/datasette/rows.w1.jsonl:12 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/cca08d288640 | 2 | b1/datasette/rows.w1.jsonl:13 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/b338c6f5f6b3 | 2 | b1/datasette/rows.w1.jsonl:14 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/f70edbfa6001 | 2 | b1/datasette/rows.w1.jsonl:15 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/d334539a1e2d | 2 | b1/datasette/rows.w1.jsonl:16 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/e429bd2efa5c | 2 | b1/datasette/rows.w1.jsonl:17 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/95dc7f90701e | 2 | b1/datasette/rows.w2.jsonl:1 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/7deb302aea0f | 2 | b1/datasette/rows.w2.jsonl:2 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/34a7c28ba38b | 2 | b1/datasette/rows.w2.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/83cef452ea76 | 2 | b1/datasette/rows.w2.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/d9457d782e0f | 2 | b1/datasette/rows.w2.jsonl:5 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/29a2e6605d5f | 2 | b1/datasette/rows.w2.jsonl:6 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/9bce2eec7c2b | 2 | b1/datasette/rows.w2.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/2eb2571fee3d | 2 | b1/datasette/rows.w2.jsonl:8 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/266eaddb7370 | 2 | b1/datasette/rows.w2.jsonl:9 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/df4c0fde0f96 | 2 | b1/datasette/rows.w2.jsonl:10 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/27b7240f3048 | 2 | b1/datasette/rows.w2.jsonl:11 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/374b194ff51b | 2 | b1/datasette/rows.w2.jsonl:12 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/0c317785806d | 2 | b1/datasette/rows.w2.jsonl:13 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/5e7cdaabbdda | 2 | b1/datasette/rows.w2.jsonl:14 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/e036907fc38f | 2 | b1/datasette/rows.w2.jsonl:15 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/628cec8f0cd4 | 2 | b1/datasette/rows.w2.jsonl:16 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/c6ba7b3298a5 | 2 | b1/datasette/rows.w2.jsonl:17 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| datasette/ceef35162265 | 2 | b1/datasette/rows.w2.jsonl:18 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-28: environment lacked httpx (older datas… |
| pylint/0a1044b1d06c | 2 | b1/pylint/rows.w0.jsonl:1 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/1e0844804b87 | 2 | b1/pylint/rows.w0.jsonl:2 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/5f26f32c8eac | 2 | b1/pylint/rows.w0.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/e6cbd41e9322 | 2 | b1/pylint/rows.w0.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/9a6168d3041b | 2 | b1/pylint/rows.w0.jsonl:5 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/cd7c012ea726 | 3 | b1/pylint/rows.w0.jsonl:6 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/7422cf32b1cf | 2 | b1/pylint/rows.w0.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/77481a6e36fa | 3 | b1/pylint/rows.w0.jsonl:8 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/a0c180dbb02b | 2 | b1/pylint/rows.w0.jsonl:9 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/eb0cf8af6fbb | 2 | b1/pylint/rows.w0.jsonl:10 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/d69d13a459d7 | 3 | b1/pylint/rows.w0.jsonl:11 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/cb3f1a456d06 | 2 | b1/pylint/rows.w0.jsonl:12 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/eb1658e7efa6 | 2 | b1/pylint/rows.w0.jsonl:13 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/31cf98e81f24 | 2 | b1/pylint/rows.w0.jsonl:14 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/d9927e4c1471 | 2 | b1/pylint/rows.w0.jsonl:15 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/ba26b715e1cf | 3 | b1/pylint/rows.w0.jsonl:16 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/d363fca11072 | 2 | b1/pylint/rows.w0.jsonl:17 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/38b63ac1d9c1 | 2 | b1/pylint/rows.w1.jsonl:1 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/2bb1a4494899 | 3 | b1/pylint/rows.w1.jsonl:2 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/512c8bee6cd2 | 3 | b1/pylint/rows.w1.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/bf9056e22741 | 2 | b1/pylint/rows.w1.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/f98805e130f5 | 2 | b1/pylint/rows.w1.jsonl:5 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/48473141e7bd | 3 | b1/pylint/rows.w1.jsonl:6 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/6faf5b4da54f | 2 | b1/pylint/rows.w1.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/1812899d04b5 | 3 | b1/pylint/rows.w1.jsonl:8 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/0e406c1fa7a9 | 2 | b1/pylint/rows.w1.jsonl:9 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/ad14b5bf9f2e | 2 | b1/pylint/rows.w1.jsonl:10 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/25a0f9e03dac | 2 | b1/pylint/rows.w1.jsonl:11 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/58092f5273a8 | 3 | b1/pylint/rows.w1.jsonl:12 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/8a041aa9574b | 2 | b1/pylint/rows.w1.jsonl:13 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/d4ef72cf2f90 | 2 | b1/pylint/rows.w1.jsonl:14 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/8d4c687fc411 | 3 | b1/pylint/rows.w1.jsonl:15 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/44740e5e5cdd | 2 | b1/pylint/rows.w1.jsonl:16 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/945880e00d06 | 2 | b1/pylint/rows.w1.jsonl:17 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/c66868215665 | 2 | b1/pylint/rows.w2.jsonl:1 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/553fd50d7c9b | 3 | b1/pylint/rows.w2.jsonl:2 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/78666e488de1 | 2 | b1/pylint/rows.w2.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/21cf77eb4e4c | 2 | b1/pylint/rows.w2.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/c23674554a7f | 3 | b1/pylint/rows.w2.jsonl:5 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/447124279d69 | 2 | b1/pylint/rows.w2.jsonl:6 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/7d6f3f230e03 | 3 | b1/pylint/rows.w2.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/d396616db599 | 2 | b1/pylint/rows.w2.jsonl:8 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/3356e5eac652 | 2 | b1/pylint/rows.w2.jsonl:9 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/ed5963235706 | 3 | b1/pylint/rows.w2.jsonl:10 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/b0c50ba7bc2e | 3 | b1/pylint/rows.w2.jsonl:11 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/a964b20b3a50 | 3 | b1/pylint/rows.w2.jsonl:12 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/7f5e9965f01a | 3 | b1/pylint/rows.w2.jsonl:13 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-11-30: whole-file entries in ValueRTS-family…; superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/52cad2e91896 | 2 | b1/pylint/rows.w2.jsonl:14 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/85c8f50f7803 | 2 | b1/pylint/rows.w2.jsonl:15 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| pylint/9e72867c1ac4 | 2 | b1/pylint/rows.w2.jsonl:16 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T04:55:20Z: re-scored with test ids ren… |
| sympy/cf7fec37fe80 | 2 | b1/sympy/rows.w0.jsonl:17 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sympy/d10bf4a174b2 | 3 | b1/sympy/rows.w1.jsonl:17 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful…; superseded 2026-11-30: whole-file entries in ValueRTS-family… |
| sphinx/342b30e1de39 | 2 | b1/sphinx/rows.w0.jsonl:1 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/c76c2ad63c17 | 2 | b1/sphinx/rows.w0.jsonl:2 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/f578eedb106f | 2 | b1/sphinx/rows.w0.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/046151a2d5ae | 2 | b1/sphinx/rows.w0.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/99e5ccb22f60 | 2 | b1/sphinx/rows.w0.jsonl:5 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/10a7a6c56919 | 2 | b1/sphinx/rows.w0.jsonl:6 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/e281d26b5e7f | 2 | b1/sphinx/rows.w0.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/2e8cedb8b616 | 2 | b1/sphinx/rows.w0.jsonl:8 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/a4a8accbd5c5 | 2 | b1/sphinx/rows.w0.jsonl:9 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/b5870e6904d4 | 2 | b1/sphinx/rows.w0.jsonl:10 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/f265d50a14e9 | 2 | b1/sphinx/rows.w1.jsonl:1 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/9664829e1baa | 2 | b1/sphinx/rows.w1.jsonl:2 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/44a98961b281 | 2 | b1/sphinx/rows.w1.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/5e0b3ef9e17b | 3 | b1/sphinx/rows.w1.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful…; superseded 2026-12-07T18:47:44Z: TDAD's stored entry was OSE… |
| sphinx/8923f086769e | 3 | b1/sphinx/rows.w1.jsonl:5 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful…; superseded 2026-12-07T18:47:44Z: TDAD's stored entry was OSE… |
| sphinx/f224e043bc42 | 2 | b1/sphinx/rows.w1.jsonl:6 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/f1941789674e | 3 | b1/sphinx/rows.w1.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful…; superseded 2026-12-07T18:47:44Z: TDAD's stored entry was OSE… |
| sphinx/dcfaa98e8072 | 3 | b1/sphinx/rows.w1.jsonl:8 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful…; superseded 2026-12-07T18:47:44Z: TDAD's stored entry was OSE… |
| sphinx/ff3e1d23e308 | 3 | b1/sphinx/rows.w1.jsonl:9 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful…; superseded 2026-12-07T18:47:44Z: TDAD's stored entry was OSE… |
| sphinx/11a0ddca44fe | 2 | b1/sphinx/rows.w2.jsonl:1 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/8dd7a23feceb | 2 | b1/sphinx/rows.w2.jsonl:2 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/2b5c693c86cf | 2 | b1/sphinx/rows.w2.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/f3e8999a5336 | 2 | b1/sphinx/rows.w2.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/ad3f3cc062ed | 2 | b1/sphinx/rows.w2.jsonl:5 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/4c89a82c1db1 | 3 | b1/sphinx/rows.w2.jsonl:6 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful…; superseded 2026-12-07T18:47:44Z: TDAD's stored entry was OSE… |
| sphinx/c58caeffd71a | 2 | b1/sphinx/rows.w2.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/3dec8620aea3 | 2 | b1/sphinx/rows.w2.jsonl:8 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful… |
| sphinx/1156555fcc63 | 3 | b1/sphinx/rows.w2.jsonl:9 | last row in the rows files wins (b1.rows); superseded rows: {'why': 'map recorded while /dev/shm was at or above 90% ful…; superseded 2026-12-07T18:47:44Z: TDAD's stored entry was OSE… |
| xarray/97fb90b2711c | 2 | b1/xarray/rows.w0.jsonl:1 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/f95bd2d3bc55 | 2 | b1/xarray/rows.w0.jsonl:2 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/5c396407ef01 | 2 | b1/xarray/rows.w0.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/8796d55a8506 | 2 | b1/xarray/rows.w0.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/f1738a0d276b | 2 | b1/xarray/rows.w0.jsonl:5 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/c19aa4faf678 | 2 | b1/xarray/rows.w0.jsonl:6 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/4d0300e00c5f | 2 | b1/xarray/rows.w0.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/24e83ac253d2 | 2 | b1/xarray/rows.w0.jsonl:8 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/99a1ad2144cf | 2 | b1/xarray/rows.w0.jsonl:9 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/5f47a0398665 | 2 | b1/xarray/rows.w0.jsonl:10 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/c12edb2bc2ab | 2 | b1/xarray/rows.w0.jsonl:11 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/df42715238c0 | 2 | b1/xarray/rows.w0.jsonl:12 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/28a6b63a0c8b | 2 | b1/xarray/rows.w0.jsonl:13 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/5e4e18f15477 | 2 | b1/xarray/rows.w0.jsonl:14 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/7a654ad54af9 | 2 | b1/xarray/rows.w0.jsonl:15 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/6a7844eecba7 | 2 | b1/xarray/rows.w0.jsonl:16 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/293297d23abf | 2 | b1/xarray/rows.w0.jsonl:17 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/0d81d7a2b450 | 2 | b1/xarray/rows.w0.jsonl:18 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/94a79577d7af | 2 | b1/xarray/rows.w0.jsonl:19 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/3a75f6f9266d | 2 | b1/xarray/rows.w0.jsonl:20 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/129d9af573e9 | 2 | b1/xarray/rows.w0.jsonl:21 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/e71bb1234a74 | 2 | b1/xarray/rows.w0.jsonl:22 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/5d5bc5b25739 | 2 | b1/xarray/rows.w0.jsonl:23 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/7ea28b17bce0 | 2 | b1/xarray/rows.w0.jsonl:24 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/55dc766fbee1 | 2 | b1/xarray/rows.w0.jsonl:25 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/f77862414d7d | 2 | b1/xarray/rows.w0.jsonl:26 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/e243e2bee8d8 | 2 | b1/xarray/rows.w0.jsonl:27 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/516ec07ef222 | 2 | b1/xarray/rows.w0.jsonl:28 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/0a4b378b70ab | 2 | b1/xarray/rows.w0.jsonl:29 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/ad258338eaf9 | 2 | b1/xarray/rows.w0.jsonl:30 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/c1928469e177 | 2 | b1/xarray/rows.w0.jsonl:31 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/a8de733b0ab9 | 2 | b1/xarray/rows.w0.jsonl:32 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/e2842aa6c56d | 2 | b1/xarray/rows.w0.jsonl:33 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/29b9f5a6e9c1 | 2 | b1/xarray/rows.w0.jsonl:34 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/4de728171e72 | 2 | b1/xarray/rows.w0.jsonl:35 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/90ee30943aed | 2 | b1/xarray/rows.w0.jsonl:36 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/edf47aa3e3ed | 2 | b1/xarray/rows.w0.jsonl:37 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/1a734b783972 | 2 | b1/xarray/rows.w0.jsonl:38 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/35f34a5c0d6b | 2 | b1/xarray/rows.w0.jsonl:39 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/3679a5df71cc | 2 | b1/xarray/rows.w0.jsonl:40 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/d85185bc8cf2 | 2 | b1/xarray/rows.w0.jsonl:41 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/c43a3749b3ae | 2 | b1/xarray/rows.w0.jsonl:42 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/30743945538c | 2 | b1/xarray/rows.w0.jsonl:43 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/02e3ca2d0f6b | 2 | b1/xarray/rows.w0.jsonl:44 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/57b3c175452e | 2 | b1/xarray/rows.w0.jsonl:45 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/fa03b5b4ae95 | 2 | b1/xarray/rows.w0.jsonl:46 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/fb49a3b0a832 | 2 | b1/xarray/rows.w0.jsonl:47 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/5ce69b2b9938 | 2 | b1/xarray/rows.w0.jsonl:48 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/d6fae2e860f1 | 2 | b1/xarray/rows.w0.jsonl:49 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| xarray/63b0742c4fc8 | 2 | b1/xarray/rows.w0.jsonl:50 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-03T06:06:09Z: the 2026-12-01 run: every p… |
| dask/c68e71d204b3 | 2 | b1/dask/rows.w1.jsonl:17 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-10T21:33:47Z: run again under the plain-r… |
| dask/bd14af0a9757 | 2 | b1/dask/rows.w2.jsonl:15 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-10T21:33:47Z: run again under the plain-r… |
| dask/46751674abfc | 2 | b1/dask/rows.w2.jsonl:16 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-10T21:33:47Z: run again under the plain-r… |
| sqlalchemy/10f4d1e2d706 | 2 | b1/sqlalchemy/rows.w0.jsonl:1 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/69e49c9c07e4 | 2 | b1/sqlalchemy/rows.w0.jsonl:2 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/a4ceb755ab60 | 2 | b1/sqlalchemy/rows.w0.jsonl:3 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/cab7d900f624 | 2 | b1/sqlalchemy/rows.w0.jsonl:4 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/6721d16d5ff2 | 2 | b1/sqlalchemy/rows.w0.jsonl:5 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/ca87553c6aa3 | 2 | b1/sqlalchemy/rows.w0.jsonl:6 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/8301becbe64b | 2 | b1/sqlalchemy/rows.w0.jsonl:7 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/cf951a246eab | 2 | b1/sqlalchemy/rows.w0.jsonl:8 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/93b3ac6aba15 | 2 | b1/sqlalchemy/rows.w0.jsonl:9 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/c106d6c487b1 | 2 | b1/sqlalchemy/rows.w0.jsonl:10 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/092caa5d1b80 | 2 | b1/sqlalchemy/rows.w0.jsonl:11 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/ac3deaea1e2f | 2 | b1/sqlalchemy/rows.w0.jsonl:12 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/2f1c80e3cde1 | 2 | b1/sqlalchemy/rows.w0.jsonl:13 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/a38c6af9ca88 | 2 | b1/sqlalchemy/rows.w0.jsonl:14 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/91c835abb27b | 2 | b1/sqlalchemy/rows.w0.jsonl:15 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-16T06:07:39Z: NameRTS and EkstaP re-run (… |
| sqlalchemy/8b3f58444cfc | 2 | b1/sqlalchemy/rows.w0.jsonl:24 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-10: a suite run hit the 1800 s limit; the… |
| sqlalchemy/3c5e31f76855 | 2 | b1/sqlalchemy/rows.w0.jsonl:25 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-10: a suite run hit the 1800 s limit; the… |
| sqlalchemy/baff8f671c24 | 2 | b1/sqlalchemy/rows.w0.jsonl:26 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-10: a suite run hit the 1800 s limit; the… |
| sqlalchemy/6dfabf42c6de | 2 | b1/sqlalchemy/rows.w0.jsonl:29 | last row in the rows files wins (b1.rows); superseded rows: superseded 2026-12-10: a suite run hit the 1800 s limit; the… |

B1b: 199 cases.

| Case | Rows | Row used | Why |
|---|---|---|---|
| pydata__xarray-6598 | 3 | b1b/rows.w2.jsonl:68 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-4421 | 4 | b1b/rows.w0.jsonl:45 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| sphinx-doc__sphinx-9797 | 3 | b1b/rows.w1.jsonl:70 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4493 | 3 | b1b/rows.w2.jsonl:5 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-4703 | 3 | b1b/rows.w1.jsonl:26 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| pydata__xarray-4683 | 3 | b1b/rows.w2.jsonl:6 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-5839 | 4 | b1b/rows.w1.jsonl:28 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old pylint 2.13 commits imp…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| sphinx-doc__sphinx-9591 | 2 | b1b/rows.w0.jsonl:92 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pallets__flask-4045 | 2 | b1b/rows.w2.jsonl:3 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pydata__xarray-5187 | 3 | b1b/rows.w2.jsonl:7 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-5175 | 5 | b1b/rows.w0.jsonl:41 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc…; superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| mwaskom__seaborn-2813 | 2 | b1b/rows.w0.jsonl:34 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: B1b's test target `tests` d… |
| pydata__xarray-3151 | 4 | b1b/rows.w2.jsonl:27 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-8898 | 3 | b1b/rows.w2.jsonl:92 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pytest-dev__pytest-11160 | 3 | b1b/rows.w0.jsonl:123 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T02:23:01Z: scenario R ran wi…; superseded 2026-12-05T17:11:37Z: testmon re-scored… |
| pydata__xarray-3095 | 4 | b1b/rows.w2.jsonl:28 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-4339 | 5 | b1b/rows.w0.jsonl:46 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc…; superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| sphinx-doc__sphinx-8284 | 3 | b1b/rows.w1.jsonl:54 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-7105 | 3 | b1b/rows.w0.jsonl:19 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-4175 | 3 | b1b/rows.w2.jsonl:76 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| pydata__xarray-3364 | 3 | b1b/rows.w2.jsonl:29 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi… |
| pylint-dev__pylint-6528 | 4 | b1b/rows.w2.jsonl:81 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pydata__xarray-6394 | 3 | b1b/rows.w2.jsonl:69 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-5446 | 5 | b1b/rows.w1.jsonl:29 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old pylint 2.13 commits imp…; superseded 2026-11-30: namerts and ekstap re-run r…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| sphinx-doc__sphinx-8599 | 2 | b1b/rows.w0.jsonl:74 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| mwaskom__seaborn-2576 | 2 | b1b/rows.w0.jsonl:35 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: B1b's test target `tests` d… |
| pydata__xarray-4248 | 2 | b1b/rows.w2.jsonl:8 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pylint-dev__pylint-4330 | 4 | b1b/rows.w0.jsonl:47 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| sphinx-doc__sphinx-8633 | 2 | b1b/rows.w0.jsonl:75 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-4423 | 3 | b1b/rows.w2.jsonl:9 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-5730 | 5 | b1b/rows.w1.jsonl:30 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old pylint 2.13 commits imp…; superseded 2026-11-30: namerts and ekstap re-run r…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| sphinx-doc__sphinx-8620 | 3 | b1b/rows.w0.jsonl:76 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc… |
| pydata__xarray-4075 | 3 | b1b/rows.w2.jsonl:10 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-4970 | 4 | b1b/rows.w2.jsonl:77 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| pydata__xarray-6857 | 3 | b1b/rows.w0.jsonl:20 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-4858 | 3 | b1b/rows.w2.jsonl:78 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| pydata__xarray-7003 | 3 | b1b/rows.w0.jsonl:21 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-4492 | 3 | b1b/rows.w0.jsonl:48 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| mwaskom__seaborn-2389 | 2 | b1b/rows.w0.jsonl:36 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: B1b's test target `tests` d… |
| pydata__xarray-7052 | 3 | b1b/rows.w0.jsonl:22 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-6358 | 3 | b1b/rows.w2.jsonl:82 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pydata__xarray-4879 | 3 | b1b/rows.w2.jsonl:11 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-6196 | 4 | b1b/rows.w2.jsonl:83 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pydata__xarray-6992 | 2 | b1b/rows.w0.jsonl:23 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pylint-dev__pylint-5136 | 5 | b1b/rows.w0.jsonl:42 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc…; superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| pydata__xarray-3239 | 4 | b1b/rows.w2.jsonl:30 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-4516 | 3 | b1b/rows.w0.jsonl:49 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| pydata__xarray-7347 | 2 | b1b/rows.w1.jsonl:13 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pylint-dev__pylint-5595 | 4 | b1b/rows.w1.jsonl:31 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old pylint 2.13 commits imp…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pydata__xarray-3305 | 3 | b1b/rows.w2.jsonl:31 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi… |
| pylint-dev__pylint-4661 | 3 | b1b/rows.w2.jsonl:79 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| mwaskom__seaborn-2457 | 2 | b1b/rows.w0.jsonl:37 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: B1b's test target `tests` d… |
| pydata__xarray-7147 | 3 | b1b/rows.w1.jsonl:14 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-5201 | 5 | b1b/rows.w0.jsonl:43 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc…; superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| sphinx-doc__sphinx-9602 | 2 | b1b/rows.w0.jsonl:93 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-5731 | 3 | b1b/rows.w1.jsonl:10 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-5951 | 5 | b1b/rows.w1.jsonl:32 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old pylint 2.13 commits imp…; superseded 2026-11-30: namerts and ekstap re-run r…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pydata__xarray-5580 | 3 | b1b/rows.w0.jsonl:15 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-4551 | 3 | b1b/rows.w1.jsonl:27 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| sphinx-doc__sphinx-8621 | 3 | b1b/rows.w0.jsonl:77 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc… |
| pydata__xarray-3156 | 4 | b1b/rows.w2.jsonl:32 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-6517 | 4 | b1b/rows.w2.jsonl:84 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pydata__xarray-6798 | 3 | b1b/rows.w0.jsonl:24 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-6059 | 3 | b1b/rows.w2.jsonl:85 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| sphinx-doc__sphinx-8707 | 2 | b1b/rows.w0.jsonl:78 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-6599 | 3 | b1b/rows.w2.jsonl:70 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-6357 | 4 | b1b/rows.w2.jsonl:86 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pydata__xarray-4094 | 3 | b1b/rows.w2.jsonl:12 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-8713 | 3 | b1b/rows.w1.jsonl:56 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-6971 | 3 | b1b/rows.w0.jsonl:25 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-4669 | 3 | b1b/rows.w1.jsonl:36 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| pydata__xarray-3649 | 4 | b1b/rows.w2.jsonl:33 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-5231 | 4 | b1b/rows.w0.jsonl:44 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| sphinx-doc__sphinx-8719 | 2 | b1b/rows.w0.jsonl:79 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-3631 | 4 | b1b/rows.w2.jsonl:34 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-6412 | 3 | b1b/rows.w2.jsonl:87 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pytest-dev__pytest-11148 | 3 | b1b/rows.w0.jsonl:125 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T02:23:01Z: scenario R ran wi…; superseded 2026-12-05T17:11:37Z: testmon re-scored… |
| sphinx-doc__sphinx-8729 | 2 | b1b/rows.w0.jsonl:80 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-5180 | 4 | b1b/rows.w2.jsonl:35 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: network failure at install;…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-6556 | 3 | b1b/rows.w2.jsonl:88 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pytest-dev__pytest-11178 | 2 | b1b/rows.w0.jsonl:121 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T02:23:01Z: scenario R ran wi… |
| sphinx-doc__sphinx-7961 | 2 | b1b/rows.w1.jsonl:57 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-3993 | 3 | b1b/rows.w2.jsonl:13 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-8929 | 4 | b1b/rows.w2.jsonl:94 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pytest-dev__pytest-11125 | 2 | b1b/rows.w0.jsonl:120 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T02:23:01Z: scenario R ran wi… |
| pydata__xarray-3637 | 4 | b1b/rows.w2.jsonl:36 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-5613 | 5 | b1b/rows.w1.jsonl:33 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old pylint 2.13 commits imp…; superseded 2026-11-30: namerts and ekstap re-run r…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pydata__xarray-4767 | 2 | b1b/rows.w2.jsonl:14 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pylint-dev__pylint-4398 | 4 | b1b/rows.w0.jsonl:50 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| pytest-dev__pytest-11143 | 3 | b1b/rows.w0.jsonl:124 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T02:23:01Z: scenario R ran wi…; superseded 2026-12-05T17:11:37Z: testmon re-scored… |
| pydata__xarray-2905 | 2 | b1b/rows.w2.jsonl:15 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-4684 | 2 | b1b/rows.w2.jsonl:16 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-5233 | 2 | b1b/rows.w2.jsonl:17 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pylint-dev__pylint-5859 | 5 | b1b/rows.w1.jsonl:34 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old pylint 2.13 commits imp…; superseded 2026-11-30: namerts and ekstap re-run r…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| sphinx-doc__sphinx-9798 | 3 | b1b/rows.w1.jsonl:71 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4182 | 3 | b1b/rows.w2.jsonl:18 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-6506 | 3 | b1b/rows.w2.jsonl:89 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| pytest-dev__pytest-8428 | 3 | b1b/rows.w0.jsonl:122 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T02:23:01Z: scenario R ran wi…; superseded 2026-12-05T17:11:37Z: testmon re-scored… |
| pydata__xarray-7101 | 3 | b1b/rows.w0.jsonl:26 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4687 | 3 | b1b/rows.w2.jsonl:19 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-4604 | 3 | b1b/rows.w1.jsonl:37 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| pydata__xarray-7203 | 2 | b1b/rows.w1.jsonl:15 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pylint-dev__pylint-6386 | 4 | b1b/rows.w2.jsonl:90 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| sphinx-doc__sphinx-9654 | 2 | b1b/rows.w1.jsonl:72 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pylint-dev__pylint-4812 | 3 | b1b/rows.w2.jsonl:80 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T01:52:27Z: re-scored with te…; superseded 2026-12-05T16:17:42Z: testmon re-scored… |
| pydata__xarray-4629 | 2 | b1b/rows.w2.jsonl:20 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pylint-dev__pylint-5743 | 4 | b1b/rows.w1.jsonl:35 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old pylint 2.13 commits imp…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| sphinx-doc__sphinx-9547 | 2 | b1b/rows.w0.jsonl:94 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-3976 | 3 | b1b/rows.w2.jsonl:21 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pylint-dev__pylint-6526 | 3 | b1b/rows.w2.jsonl:91 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-12-03T01:52:27Z: re-scored with te… |
| sphinx-doc__sphinx-9799 | 2 | b1b/rows.w1.jsonl:73 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-6882 | 2 | b1b/rows.w0.jsonl:27 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-5365 | 2 | b1b/rows.w0.jsonl:16 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-6744 | 3 | b1b/rows.w0.jsonl:28 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pytest-dev__pytest-11217 | 3 | b1b/rows.w0.jsonl:126 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-12-03T02:23:01Z: scenario R ran wi…; superseded 2026-12-05T17:11:37Z: testmon re-scored… |
| pydata__xarray-7400 | 3 | b1b/rows.w1.jsonl:17 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-3520 | 3 | b1b/rows.w2.jsonl:37 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi… |
| pydata__xarray-6889 | 2 | b1b/rows.w0.jsonl:29 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| sphinx-doc__sphinx-8595 | 3 | b1b/rows.w0.jsonl:81 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc… |
| pydata__xarray-6823 | 3 | b1b/rows.w0.jsonl:30 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-2922 | 3 | b1b/rows.w2.jsonl:22 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-3302 | 4 | b1b/rows.w2.jsonl:38 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-3812 | 3 | b1b/rows.w2.jsonl:23 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-7233 | 3 | b1b/rows.w1.jsonl:18 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-3905 | 3 | b1b/rows.w2.jsonl:24 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-5131 | 3 | b1b/rows.w2.jsonl:25 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-8509 | 3 | b1b/rows.w1.jsonl:63 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-3527 | 4 | b1b/rows.w2.jsonl:39 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-9829 | 3 | b1b/rows.w1.jsonl:74 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-3406 | 4 | b1b/rows.w2.jsonl:40 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-28: old build script (SafeConfi…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-8674 | 2 | b1b/rows.w0.jsonl:82 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-7112 | 2 | b1b/rows.w1.jsonl:20 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-4695 | 3 | b1b/rows.w2.jsonl:26 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-8679 | 2 | b1b/rows.w0.jsonl:83 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-3979 | 3 | b1b/rows.w2.jsonl:41 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-5455 | 3 | b1b/rows.w0.jsonl:17 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-8801 | 3 | b1b/rows.w0.jsonl:84 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc… |
| pydata__xarray-7150 | 2 | b1b/rows.w1.jsonl:21 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| sphinx-doc__sphinx-9665 | 2 | b1b/rows.w1.jsonl:75 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-4758 | 3 | b1b/rows.w2.jsonl:42 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-8721 | 3 | b1b/rows.w0.jsonl:85 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc… |
| pydata__xarray-4802 | 2 | b1b/rows.w2.jsonl:43 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-7019 | 3 | b1b/rows.w0.jsonl:31 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-3733 | 3 | b1b/rows.w2.jsonl:44 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-6938 | 3 | b1b/rows.w0.jsonl:32 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4510 | 3 | b1b/rows.w2.jsonl:45 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-9658 | 2 | b1b/rows.w1.jsonl:76 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-4939 | 3 | b1b/rows.w2.jsonl:46 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-5362 | 3 | b1b/rows.w0.jsonl:18 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-6999 | 3 | b1b/rows.w0.jsonl:33 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-7229 | 3 | b1b/rows.w1.jsonl:22 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4098 | 3 | b1b/rows.w2.jsonl:47 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-7120 | 3 | b1b/rows.w1.jsonl:23 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4827 | 3 | b1b/rows.w2.jsonl:48 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-9698 | 2 | b1b/rows.w1.jsonl:77 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-6400 | 3 | b1b/rows.w2.jsonl:71 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-8684 | 2 | b1b/rows.w0.jsonl:86 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-7393 | 2 | b1b/rows.w1.jsonl:24 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-4419 | 2 | b1b/rows.w2.jsonl:49 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| sphinx-doc__sphinx-8697 | 3 | b1b/rows.w0.jsonl:87 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc… |
| pydata__xarray-3159 | 2 | b1b/rows.w2.jsonl:50 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-4819 | 3 | b1b/rows.w2.jsonl:51 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4911 | 2 | b1b/rows.w2.jsonl:52 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| sphinx-doc__sphinx-8658 | 2 | b1b/rows.w0.jsonl:88 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-6721 | 3 | b1b/rows.w0.jsonl:38 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test…; superseded 2026-11-30: ekstap re-run record correc… |
| pydata__xarray-6804 | 2 | b1b/rows.w0.jsonl:39 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-7391 | 3 | b1b/rows.w1.jsonl:25 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-3677 | 3 | b1b/rows.w2.jsonl:53 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4940 | 2 | b1b/rows.w2.jsonl:54 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-5682 | 3 | b1b/rows.w1.jsonl:11 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-9459 | 3 | b1b/rows.w1.jsonl:78 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4356 | 2 | b1b/rows.w2.jsonl:55 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-4759 | 2 | b1b/rows.w2.jsonl:56 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-6386 | 3 | b1b/rows.w2.jsonl:72 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-8638 | 3 | b1b/rows.w1.jsonl:65 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4184 | 3 | b1b/rows.w2.jsonl:57 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-9711 | 3 | b1b/rows.w1.jsonl:79 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-5126 | 3 | b1b/rows.w2.jsonl:58 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-3114 | 3 | b1b/rows.w2.jsonl:59 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-9673 | 3 | b1b/rows.w1.jsonl:80 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4442 | 2 | b1b/rows.w2.jsonl:60 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-6461 | 2 | b1b/rows.w2.jsonl:73 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| sphinx-doc__sphinx-9828 | 3 | b1b/rows.w1.jsonl:81 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-3338 | 3 | b1b/rows.w2.jsonl:61 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-6601 | 3 | b1b/rows.w2.jsonl:74 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-3635 | 2 | b1b/rows.w2.jsonl:62 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| pydata__xarray-4750 | 3 | b1b/rows.w2.jsonl:63 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4994 | 3 | b1b/rows.w2.jsonl:64 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-8627 | 2 | b1b/rows.w0.jsonl:89 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-5662 | 3 | b1b/rows.w1.jsonl:12 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| sphinx-doc__sphinx-8593 | 2 | b1b/rows.w0.jsonl:90 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-6548 | 3 | b1b/rows.w2.jsonl:75 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-4339 | 3 | b1b/rows.w2.jsonl:65 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-5033 | 3 | b1b/rows.w2.jsonl:66 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w…; superseded 2026-11-30: namerts and ekstap re-run r… |
| pydata__xarray-7089 | 2 | b1b/rows.w0.jsonl:40 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| pydata__xarray-4966 | 2 | b1b/rows.w2.jsonl:67 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: namerts and ekstap re-run w… |
| sphinx-doc__sphinx-8731 | 2 | b1b/rows.w0.jsonl:91 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-28: ekstap re-run with the test… |
| sympy__sympy-22706 | 2 | b1b/rows.w0.jsonl:127 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-30 by limit: the base suite tim… |
| sympy__sympy-22098 | 2 | b1b/rows.w0.jsonl:128 | last row in the rows files wins (b1b.rows); superseded: superseded 2026-11-30 by limit: the base suite tim… |

B3: 24 cases.

| Case | Rows | Row used | Why |
|---|---|---|---|
| pallets__flask-4575::test/20250227_sweagent-claude-3-7-20250219 | 3 | b3/rows.w0.jsonl:37 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-06T13:19:01Z: reclassified by t…; superseded 2026-12-06T14:58:12Z: reclassified by t… |
| pytest-dev__pytest-8428::test/20240820_honeycomb | 3 | b3/rows.w0.jsonl:38 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-06T13:19:01Z: reclassified by t…; superseded 2026-12-06T14:58:12Z: reclassified by t… |
| pallets__flask-5063::lite/20250515_codartai | 3 | b3/rows.w0.jsonl:39 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-06T13:19:01Z: reclassified by t…; superseded 2026-12-06T14:58:12Z: reclassified by t… |
| pylint-dev__pylint-4970::verified/20250726_mini-v1.0.0_gemini-2.5-flash | 2 | b3/rows.w0.jsonl:40 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-06T14:58:12Z: reclassified by t… |
| pytest-dev__pytest-11143::lite/20250515_codartai | 2 | b3/rows.w0.jsonl:41 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-06T14:58:12Z: reclassified by t… |
| pylint-dev__pylint-6059::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 | 2 | b3/rows.w0.jsonl:42 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-06T14:58:12Z: reclassified by t… |
| sympy__sympy-20801::verified/20250627_agentless_MCTS-Refine-7B | 2 | b3/rows.w1.jsonl:85 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-24909::test/20240728_sweagent_gpt4o | 2 | b3/rows.w2.jsonl:41 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-24213::verified/20241016_epam-ai-run-gpt-4o | 2 | b3/rows.w0.jsonl:310 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-22456::verified/20241016_epam-ai-run-gpt-4o | 2 | b3/rows.w2.jsonl:42 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-22456::verified/20240620_sweagent_claude3.5sonnet | 2 | b3/rows.w2.jsonl:43 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-22714::verified/20250527_amazon.nova-premier-v1.0 | 2 | b3/rows.w2.jsonl:44 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sphinx-doc__sphinx-9602::verified/20250726_mini-v1.0.0_gemini-2.5-pro | 2 | b3/rows.w0.jsonl:308 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:07Z: run again after t… |
| sympy__sympy-24661::verified/20250110_blackboxai_agent_v1.1 | 2 | b3/rows.w0.jsonl:311 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-24661::verified/20241212_google_jules_gemini_2.0_flash_experimental | 2 | b3/rows.w0.jsonl:312 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-24661::verified/20241106_navie-2-gpt4o-sonnet | 2 | b3/rows.w0.jsonl:313 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-23534::verified/20240920_solver | 2 | b3/rows.w1.jsonl:86 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-22402::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022 | 2 | b3/rows.w2.jsonl:45 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-21847::verified/20250807_mini-v1.7.0_gpt-oss-120b | 2 | b3/rows.w1.jsonl:87 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-23413::test/20240820_honeycomb | 2 | b3/rows.w2.jsonl:46 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-23413::verified/20240728_sweagent_gpt4o | 2 | b3/rows.w2.jsonl:47 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-21379::lite/20240806_SuperCoder2.0 | 2 | b3/rows.w1.jsonl:88 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sympy__sympy-22098::test/20240820_honeycomb | 2 | b3/rows.w2.jsonl:48 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:06Z: run again after t… |
| sphinx-doc__sphinx-10757::test/20240620_sweagent_claude3.5sonnet | 2 | b3/rows.w0.jsonl:309 | last b3_format 2 row wins (b3.rows); superseded: superseded 2026-12-14T16:43:07Z: run again after t… |

### Report numbers against a recount from the raw rows

B1 report.md: 8 mismatches.

- sqlalchemy S ekstap: pairs report 37 recount 52
- sqlalchemy S ekstap: vis report (0, 4) recount (0, 5)
- sqlalchemy S ekstap: vis_tests report (0, 16) recount (0, 19)
- sqlalchemy S namerts: pairs report 37 recount 51
- sqlalchemy S namerts: vis report (1, 4) recount (1, 5)
- sqlalchemy S namerts: vis_tests report (13, 16) recount (13, 19)
- sqlalchemy F ekstap: pairs report 37 recount 52
- sqlalchemy F namerts: pairs report 37 recount 51

B1-H report.md: 0 mismatches.


VALUERTS_V25.md (B1 v2.5.1 and B1b redo): 7 mismatches.

- sqlalchemy S namerts: pairs report 52 recount 51 (equals the count that keeps did_not_run entries)
- sqlalchemy S namerts: vis report (2, 16) recount (1, 13)
- sqlalchemy S namerts: orig report (2, 16) recount (1, 13)
- sqlalchemy F namerts: pairs report 52 recount 51 (equals the count that keeps did_not_run entries)
- B1b R namerts: pairs report 263 recount 224 (equals the count that keeps did_not_run entries)
- B1b R namerts: vis report (45, 1130) recount (17, 1073)
- B1b R namerts: orig report (45, 1130) recount (17, 1073)

b1b/report.md: 1 mismatches.

- sympy__sympy: no section in report.md (recount: 10 counted, 0 excluded by inclusion, 0 skipped, 0 errors)

b3/report.md: 0 mismatches.


did_not_run entries the v2.5.1 report counts (pairs / with a miss / tests missed):

- sqlalchemy S namerts: 1 / 0 / 0
- sqlalchemy F namerts: 1 / 0 / 0
- B1b R namerts: 39 / 28 / 57

### Queued jobs marked done with 0 rows (log lines)

- b1b.log: == committed B1b sympy__sympy (0 v2.5.1 rows: 0 ok, 0 skip, 0 error); push status: ## eval-pc...origin/eval-pc

## Part 2 sample (drawn and committed before any part 2 run)

Seed 20261217; populations (counted cases): B1 608, B1-H 300, B1b 169, B3 322.

B1 (20):

1. datasette/c435a800306987ef1d034f84f685b826153b55a5
2. xarray/5ce69b2b993874bda88dd1670b125b964779eeb5
3. seaborn/acbb9cf8d447266021d873e06b6c119dae966a9b
4. sphinx/fdf5411c1c329c8242eef939dfc639e03f1ba42c
5. datasette/266eaddb7370fb9641c270daafd716f2f3402d16
6. pylint/d363fca110725ac58a009a01a2c505b867bed1d3
7. sphinx/ad3f3cc062edc6f5f5bc5efb5e9213c686f29f8d
8. pvlib/7e34a320c4504e69b47499cc72a022559ada0b3a
9. dask/a10e2acf53ada33321be1147a1005def21ed7ae6
10. seaborn/877ca7c0d516bafa51118aceee01b8a7a251deb1
11. dask/cf5bf12850c3cb033a4f6a248baf8bfbc7612994
12. datasette/82ed8d47f9c45c3ca3a28f58c66efdcf0e3640fd
13. sphinx/8923f086769e24e0ed13cf0c23a0c5083a1824ea
14. sqlglot/f8606fe8f97a10a3ba00f42104836add1299966f
15. sphinx/f7b98a03c631ea5ea970ba9ece562a2fde888e80
16. sympy/2149e26627dfc25d883616a9b7b4a9dd30e6dc3d
17. sympy/d854b099d01c90b1a7bcafcdf92516acfa89cc43
18. pylint/85c8f50f7803e237619b506811cb467b9e77ea93
19. sympy/1b4e606898d8f3e005740e61149c186b004e5544
20. pygments/bc57a65d6154913a8fbb071c762a35e135bccde1

B1-H (20):

1. fsspec/1d1a786baccce802902ce2a5e4c2097eacd88159
2. s3transfer/077dddd830f7d4424c60369e9d5e4da4d6cab0a0
3. s3transfer/87f7c6a7a6d5ffe636e1391c2c6e4829f5f7aaff
4. boto3/1a2fc5c27d8830186f75423e25293dc5a97694bc
5. networkx/8e0b38e1a11335f07db13a13a6a5955eecf33408
6. networkx/8452f83512c72302ed21ed21fcb3fac35972ef34
7. fsspec/f515dd9d716197f7951ba27cfc7766bb1ecb1a18
8. fsspec/e05e025bed01f76291836ee75a9d6215e9236ac0
9. packaging/882c95dccf1228673a10d81ab4d4ed398d942ed4
10. urllib3/d9f9b0ad5b99247e06aa9a50b7a5747aa5c2e35d
11. fsspec/06f0a251c1c4b1fe57b609f73dafa10782eaca13
12. urllib3/adde463f32b7c52727211d10f45ae961650ffd4c
13. networkx/73cb92bbaed12828848f2609340442119e7e0fe8
14. boto3/6b03fe3f848c21c7f70bce0e47a1e3561518d47c
15. fsspec/14caf74fcd3cf4aaed41a403c6f2ebccb97ec7b9
16. networkx/6f39270c5765b258abeec42f479d69b89b744ecd
17. urllib3/796d200d3070ead69ec3a5d848fecf52a2249b59
18. urllib3/8a26020bc5a06282e8e5f030e22ce12f49bf3ccb
19. boto3/ed37b7307d34ec755afb45f9db9a7b5eb6c1bb4d
20. packaging/15d35165020680d21772aea2a552c00dab30ed11

B1b (21):

1. sphinx-doc__sphinx-11109
2. mwaskom__seaborn-3202
3. sphinx-doc__sphinx-8658
4. pydata__xarray-6798
5. sympy__sympy-24443
6. sphinx-doc__sphinx-9665
7. sphinx-doc__sphinx-9658
8. sphinx-doc__sphinx-10325
9. sphinx-doc__sphinx-9902
10. sphinx-doc__sphinx-10551
11. sphinx-doc__sphinx-8707
12. pydata__xarray-6461
13. sphinx-doc__sphinx-11489
14. sphinx-doc__sphinx-11192
15. sphinx-doc__sphinx-8638
16. sympy__sympy-20639
17. sphinx-doc__sphinx-9828
18. pydata__xarray-4879
19. sphinx-doc__sphinx-8599
20. pylint-dev__pylint-4492
21. sympy__sympy-24102 (sympy added to reach 3)

B3 (20):

1. sphinx-doc__sphinx-9828::test/20240728_sweagent_gpt4o
2. sympy__sympy-22714::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20
3. sphinx-doc__sphinx-10449::verified/20240920_solver
4. sympy__sympy-23191::test/20240820_honeycomb
5. sympy__sympy-21932::test/20240820_honeycomb
6. sphinx-doc__sphinx-9673::verified/20241016_composio_swekit
7. sympy__sympy-22080::verified/20251110_frogboss-32b
8. pytest-dev__pytest-11160::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022
9. sympy__sympy-23191::lite/20240908_infant_gpt4o
10. pydata__xarray-6599::verified/20240820_honeycomb
11. pylint-dev__pylint-4492::test/20240728_sweagent_gpt4o
12. sympy__sympy-21930::verified/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct
13. sphinx-doc__sphinx-10673::verified/20241120_artemis_agent
14. pydata__xarray-6744::verified/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct
15. pydata__xarray-6889::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022
16. sympy__sympy-21432::test/20240728_sweagent_gpt4o
17. pylint-dev__pylint-4970::verified/20250726_mini-v1.0.0_gemini-2.5-flash
18. pydata__xarray-6744::verified/20241002_lingma-agent_lingma-swe-gpt-7b
19. sympy__sympy-24661::verified/20250726_mini-v1.0.0_gemini-2.0-flash
20. pydata__xarray-4879::test/20240728_sweagent_gpt4o

## Part 3 tables

### B1

| Tool | agree | not re-scored: entry from a later re-run whose selection is not stored (ekstap re-run in another mode (b1_tool_rerun.py)) | not re-scored: entry from a later re-run whose selection is not stored (namerts re-run in another mode (b1_tool_rerun.py)) | not re-scored: entry from a later re-run whose selection is not stored (rescore_status: rerun static 2026-12-08 (tdad_disk_rerun.py)) | not re-scored: no stored selection side file (older row) | not re-scored: tool not in the side file |
|---|---|---|---|---|---|---|
| proviso | 604 | 0 | 0 | 0 | 612 | 0 |
| traditional | 604 | 0 | 0 | 0 | 612 | 0 |
| testmon | 604 | 0 | 0 | 0 | 612 | 0 |
| namerts | 572 | 0 | 28 | 0 | 612 | 0 |
| ekstap | 574 | 30 | 0 | 0 | 612 | 0 |
| tdad | 450 | 0 | 0 | 14 | 612 | 0 |
| run_all | 604 | 0 | 0 | 0 | 612 | 0 |
| proviso-fallbacks | 0 | 0 | 0 | 0 | 612 | 100 |
| proviso-files | 0 | 0 | 0 | 0 | 612 | 100 |
| proviso-nameindex | 0 | 0 | 0 | 0 | 612 | 100 |
| proviso-nofixattr | 0 | 0 | 0 | 0 | 612 | 100 |
| proviso-snapshot | 0 | 0 | 0 | 0 | 612 | 100 |
| proviso-v2.3.2 | 0 | 0 | 0 | 0 | 308 | 0 |

### B1 v2.5.1 redo

| Tool | agree | not re-scored: stored numbers kept from the earlier scoring (rescore_status: not re-scored) |
|---|---|---|
| proviso | 812 | 0 |
| traditional | 812 | 0 |
| testmon | 523 | 289 |
| namerts | 798 | 14 |
| ekstap | 713 | 99 |
| tdad | 609 | 103 |
| run_all | 812 | 0 |

### B1-H

| Tool | agree |
|---|---|
| proviso | 600 |
| traditional | 600 |
| testmon | 600 |
| namerts | 600 |
| ekstap | 598 |
| tdad | 600 |
| run_all | 600 |

### B1b

| Tool | agree | not re-scored: entry from a later re-run whose selection is not stored (ekstap re-run: a: failing-to-collect test files left ou) | not re-scored: entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | not re-scored: no stored selection side file (older row) |
|---|---|---|---|---|
| proviso | 82 | 0 | 0 | 89 |
| traditional | 82 | 0 | 0 | 89 |
| testmon | 66 | 0 | 14 | 89 |
| namerts | 46 | 0 | 0 | 83 |
| ekstap | 53 | 28 | 0 | 89 |
| tdad | 70 | 0 | 0 | 89 |
| run_all | 82 | 0 | 0 | 89 |
| proviso-v2.3.2 | 0 | 0 | 0 | 16 |

### B1b v2.5.1 redo

| Tool | agree | not re-scored: entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | not re-scored: stored numbers kept from the earlier scoring (rescore_status: not re-scored) |
|---|---|---|---|
| proviso | 270 | 0 | 0 |
| traditional | 270 | 0 | 0 |
| testmon | 119 | 19 | 130 |
| namerts | 0 | 0 | 224 |
| ekstap | 0 | 0 | 270 |
| tdad | 210 | 0 | 60 |
| run_all | 270 | 0 | 0 |

### B3

| Tool | agree |
|---|---|
| proviso | 322 |
| traditional | 322 |
| testmon | 322 |
| namerts | 314 |
| ekstap | 322 |
| tdad | 199 |
| run_all | 322 |

Verdicts agree but a detail differs (counts):

| Benchmark | Tool | Note | n |
|---|---|---|---|
| B1 | ekstap | re-run entry: verdict against the earlier side file agrees | 30 |
| B1 | namerts | re-run entry: verdict against the earlier side file agrees | 27 |
| B1 | namerts | re-run entry: verdict against the earlier side file differs | 1 |
| B1 | tdad | re-run entry: verdict against the earlier side file agrees | 13 |
| B1 | tdad | re-run entry: verdict against the earlier side file differs | 1 |
| B1 v2.5.1 redo | testmon | selected count differs | 19 |
| B1b | ekstap | re-run entry: verdict against the earlier side file agrees | 26 |
| B1b | ekstap | re-run entry: verdict against the earlier side file differs | 2 |
| B1b | testmon | re-run entry: verdict against the earlier side file agrees | 12 |
| B1b | testmon | re-run entry: verdict against the earlier side file differs | 2 |
| B1b v2.5.1 redo | testmon | re-run entry: verdict against the earlier side file agrees | 18 |
| B1b v2.5.1 redo | testmon | re-run entry: verdict against the earlier side file differs | 1 |
| B1b v2.5.1 redo | testmon | selected count differs | 2 |

### Disagreements (0)


