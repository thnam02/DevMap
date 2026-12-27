# Audit of the evaluation: harness faults that change numbers without an error (2026-12-17)

**Scoring:** the visible rule is the main scoring (`missed_visible`; results/SCORING_VISIBLE.md). The original rule (`missed`) is shown beside it. The B3 visible rule includes the session-level case rule.

A check of the evaluation, not a new experiment. Parts 1 and 3 read stored data only. They ran on the side slice (CPU 5, SCHED_IDLE, nice 19, idle IO, MemoryMax 2G, no swap). No tool code, harness code or scoring code was changed, and no row was touched. Every fault below is reported for the user's decision; none is fixed.

| Part | State | Script (commit) | Output (commit) |
|---|---|---|---|
| 1. Count reconciliation, v2.5.1 results | done | research/v2/audit_part1.py (2ff0c841, 32a1ab5e, 09596902) | results/audit/part1.json (eea19d0f) |
| 2. Fresh-run spot check | sample drawn and committed; run plan fixed 2026-12-17 (one pass, 3 sympy cases per benchmark, 76 cases); runs wait for Track E and Track F | research/v2/audit_sample.py (43176cd9), audit_sample_plan.py (335501e6) | results/audit/sample.json (898d52ef), sample_plan.json (a82f39b1) |
| 3. Independent re-scoring, every counted row | done: 17,032 entries agree, 0 disagree | research/v2/audit_rescore.py (0ec16f8c, 092deb9a, 9945e781) | results/audit/part3.json (52871f12) |
| Tables | rendered from the outputs | research/v2/audit_tables.py (17295fb4, 2964bbe6) | this file |

Part 1 is repeated for the v2.6.0 results after Track E.

**Follow-up (user's go, 2026-12-17).** A1 to A4 and the stale reports are fixed in the report generation only. No scoring rule, no tool code and no row changed. The four reports are regenerated, and each old file is kept beside its new one with a date suffix. The follow-up answers are in "Follow-up, 2026-12-17" below, and their tables are at the end of this file.

| Item | Script (commit) | Output (commit) |
|---|---|---|
| Report fixes | vo_report.py (1ef83b32, e43e8fc8), b1b.py report (c864ee07, 2da72538), visible.py (1798d4be, 303ddb55) | b1/report.md (c497fc7f), b1/VALUERTS_V25.md (602d37c1), b1b/report.md (0ad6d7b1), SCORING_VISIBLE.md (37318017) |
| Old reports kept | — | b1/report.2026-12-15.md (3ad404f2), b1/VALUERTS_V25.2026-12-16.md (954aed0d), b1b/report.2026-12-09.md (39eca4d6), SCORING_VISIBLE.2026-12-10.md (b61b699a) |
| Before/after of every changed number | audit_report_diff.py (83a1bdd9, 4061293c, dbc4ba58) | results/audit/report_changes.json (5c010999) |
| NameRTS figure sources | audit_namerts_sources.py (08d932a2, 06dc237a) | results/audit/namerts_sources.json (a934b490) |
| Entries not re-scored | audit_unscored.py (8baecef7) | results/audit/unscored.json (1dcadf1d) |
| Part 2 run plan | audit_sample_plan.py (335501e6) | results/audit/sample_plan.json (a82f39b1) |
| Follow-up tables | audit_followup_tables.py (00daad5c) | results/audit/followup_tables.md (e8362323), copied at the end of this file |
| Disk-freeze rerun step | lanes/b1b_freeze_rerun.sh (a3d9f312) | results/disk_freeze_20261216.json (83e07fdf) |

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
- **Fixed 2026-12-17** (vo_report.py 1ef83b32): `_stats` leaves `did_not_run` entries out, and the file's header says so. The regenerated B1 sqlalchemy NameRTS figure is "Full suite 3 of 51" (it was 3 of 52). The B1b figure changes with A4 as well.

**A2. b1b/report.md leaves pydata__xarray-7179 out of every count.**
- Its row (results/b1b/rows.w1.jsonl:19) has:
  - status ok;
  - `inclusion.included` true;
  - `R.timeout` true and no `R.tools`.
- The report counts only rows with `R.tools`. The xarray header therefore says 37 counted + 70 excluded by inclusion + 1 skipped + 0 errors = 108, while 109 instances are planned. The instance is in no bucket and no reason is given.
- B1 names a timed-out scenario as excluded. B1b has no such line.
- No tool's numbers change; one case is missing from the reconciliation.
- **Fixed 2026-12-17** (b1b.py report, c864ee07). The xarray header now reads "37 bugs counted (70 excluded by the inclusion rule, 1 excluded with no tool results, 1 skipped, 0 errors)". Under it is the line "Excluded with no tool results: `pydata__xarray-7179` (the fixed version's suite run hit the time limit; suite limit 1800 s)". The row stays in the data.
- The inclusion table's "Included" column still counts xarray-7179, since the inclusion rule keeps it. That table is unchanged.

**A3. SCORING_VISIBLE.md has no held-out and no B3 rows, though its text says they are added when they run.**
- `visible.sources()` globs `results/heldout/*/rows.w*.jsonl`. The held-out rows are at `results/heldout/b1/<project>/rows.w*.jsonl`, so the glob matches nothing, and there is no B3 source at all.
- The held-out and B3 reports score the visible rule from the rows themselves; Part 3 agrees with every counted entry of both. Only this summary file is incomplete.
- **Fixed 2026-12-17** (visible.py 1798d4be):
  - the held-out glob now reads `results/heldout/b1/*/rows.w*.jsonl`;
  - a B3 section is added. It counts the cases as b3/report.md counts them, and for each tool gives (a) the original rule, (b) the visible rule, and (c) the visible rule with order-dependent tests left out.
- Held-out: S has 17 breaking pairs and F has 0, which matches heldout/b1/report.md.
- B3 totals over the 322 counted cases, with a missed failure under (a) and (b): proviso 24 and 24, traditional 20 and 20, testmon 65 and 58, NameRTS 61 and 61, EkstaP 5 and 5, TDAD 157 and 157.

**A4. Two committed B1b views count different instance sets without saying so.**
- VALUERTS_V25.md's B1b section counts all 270 redo rows ("270 rows on v2.5.1 (of 270 stored)"), with the inclusion rule not applied and not mentioned.
- b1b/report.md counts the instances the inclusion rule keeps: 159 at its 2026-12-09 commit, 169 now with 10 sympy.
- Neither table is wrong by itself, but a B1b figure quoted from VALUERTS_V25.md is over a different set. Which one to cite, or whether to label it, is the user's call.
- **Fixed 2026-12-17 (user: both B1b tables use the included set and say so in the header).**
  - VALUERTS_V25.md (vo_report.py 1ef83b32) counts only the instances the inclusion rule keeps. Its new header "B1b: which instances are counted" gives the numbers: 364 B1b rows, of which 171 are included. That is 159 of the 270 redo rows and 12 of the 12 run in full on v2.5.1.
  - SCORING_VISIBLE.md's B1b redo group (visible.py 303ddb55) uses the same set: 150 breaking cases, where it had 252.
  - b1b/report.md already counted that set.
- For B1b NameRTS in VALUERTS_V25.md, the change from 45 instances with a miss and 1,130 tests missed to 7 and 13 splits into two parts:
  - A1 removes the 28 and 57 that came from not-run entries, leaving 17 and 1,073. These are the old SCORING_VISIBLE.md B1b redo figures.
  - A4 removes the excluded instances, leaving 7 and 13.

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

**Regenerated 2026-12-17** (user's go), with the old files kept beside the new ones:
- b1/report.md: c497fc7f;
- VALUERTS_V25.md: 602d37c1;
- b1b/report.md: 0ad6d7b1;
- SCORING_VISIBLE.md: 37318017.

Each changed number has a cause, worked out in a worktree that ran the old generators on today's rows:
- **stale**: the old generator gives the new value;
- **fix**: it gives the old value;
- **both**: neither.

The per-number table is in "Follow-up 1" at the end of this file. B1b sympy is still running, so b1b/report.md and VALUERTS_V25.md change again when B1b ends: its run regenerates and commits them.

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

21 testmon entries (pylint, B1 redo, and B1b redo) store a selected count about 9 higher than the recount from the side file. The verdict agrees on all 21.

**Correction (2026-12-17).** The first version of this file said the extra tests "are not the tree-path rename". That was wrong: they are the rename.
- The redo's side file stores testmon's raw ids with the redo tree's path (`trees/vo-v2.5.1/...`).
- Before scoring, the harness renames them to the plain run's tree (`trees/b1-w0/...`): valuerts_only._retree, b1.selections `rename=`. Part 3's recount did not.
- With the rename, all 21 recounts equal the stored selected count, and the stored time share matches on all 21. For example, pylint 5f26f32c8eac S has 1,539 stored, 1,530 recounted and 1,539 after the rename. The 9 ids are `test_stdin[...]` and 8 `test_update_of_functional_output[...]`. Parametrized ids whose parameter holds the tree path only match after the rename.
- **No reported test-time figure changes (0 pp).** Without the rename, testmon's time share on these entries would read 0 to 2.6 pp lower. The largest is pylint 447124279d69: 0.9096 against 0.8831 in S and 0.9828 against 0.9567 in F, 2.8 s of 105.9 s.
- The harness is right here, and the audit's recount was missing the rename.

Corrections to the audit's own script during the work, each against a documented rule, each committed before its numbers:
- B3 session-level cases are scored the same way under both rules (b3/report.md);
- the redo's missing tests come from the scenario's `new_map_missing`, because the new map is not kept;
- re-run entries are taken from `selection_raw`, or not re-scored;
- a B3 session case whose tool run crashed on the collection error needs no stored selection.

## Follow-up, 2026-12-17 (user's decisions on the audit)

### 1. Before/after of every changed number
- The four reports were regenerated after the fixes. "Follow-up 1" at the end lists every changed number, with its section, row and column, the value before and after, and the cause (stale, fix or both).
- Rows that are new or gone are listed by section; the new ones are the sympy sections, held-out and B3. Changed header lines are listed too.
- b1/report.md changes are all stale: sqlalchemy after the one-process re-run of 2026-12-16. Its generator had no fault.

### 2. NameRTS figures for B1 and B1b: which report, and were not-run entries counted?
"Follow-up 2" at the end lists every B1 and B1b NameRTS figure in the four reports. For each it gives:
- the instances or commits counted, those with a miss, and the tests missed, before and after;
- how many not-run entries (`did_not_run`) are in the figure's set, and how many of them on breaking cases.

In short:
- **Not-run entries exist only in B1 sqlalchemy and B1b.**
  - B1 sqlalchemy: 1 pair in S and in F. It is not breaking and has no miss.
  - B1b: xarray 3, pylint 15 and sphinx 21 entries. Of these 39, 34 are on included instances, and 28 of the 39 have a miss.
- **Only VALUERTS_V25.md counted them, before 2026-12-17 (A1).**
  - B1 sqlalchemy: S and F gave "52" pairs, now 51.
  - B1b redo: the 39 entries were counted, bringing 28 instances with a miss and 57 tests missed into "45 / 1,130"; it is now "7 / 13" with A4.
- **Never counted:**
  - b1/report.md shows them beside the count ("51 (+1 tool did not run)");
  - b1b/report.md leaves them out of every NameRTS figure, including its "every instance that ran" table;
  - SCORING_VISIBLE.md leaves them out.
  - For all three, the table shows how many sit in the set the figure covers, but none is counted.
- **Not in these four reports:** FILE_LEVEL_SCORING.md (2026-12-03) predates the not-run marking (2026-12-05), filters only on `error`, and is a diagnostic. paper_stats.md is about the old main benchmark.
- The other generators already left the entries out: b3.py, common_set.py, import_split.py, miss_causes.py, end_to_end.py, tool_cost.py, namerts_verify.py and heldout_report.py.

### 3. The 10,107 entries that could not be re-scored
"Follow-up 3" at the end breaks them down by benchmark and reason, and by benchmark, project and tool. The check against part 3 matches: 10,107 here and 0 differences.

**Counted breaking cases** (B1: commit and scenario; B1b: instance; B1b redo: included instances only):

| Benchmark | Tool | Breaking cases | Re-scored | Not re-scorable |
|---|---|---|---|---|
| B1 | ValueRTS (row's version) | 134 | 68 | 66 (63 of 124 commits) |
| B1 | ValueRTS v2.3.2 column | 34 | 0 | 34 |
| B1 | testmon | 134 | 68 | 66 |
| B1 | NameRTS | 133 | 66 | 67 (64 of 123 commits) |
| B1 redo | ValueRTS | 101 | 101 | 0 |
| B1 redo | testmon | 101 | 66 | 35 |
| B1 redo | NameRTS | 101 | 99 | 2 |
| B1b | ValueRTS (row's version) | 162 | 78 | 84 |
| B1b | ValueRTS v2.3.2 column | 16 | 0 | 16 |
| B1b | testmon | 160 | 63 | 97 |
| B1b | NameRTS | 121 | 43 | 78 |
| B1b redo | ValueRTS | 150 | 150 | 0 |
| B1b redo | testmon | 149 | 76 | 73 |
| B1b redo | NameRTS | 110 | 0 | 110 |

Why they could not be re-scored:
- **Main rows:** mostly the older rows (format 23/2.3, written before the selection side file), which have no side file. B1 NameRTS and B1b testmon also have some entries from a later re-run whose selection is not stored.
- **Redo testmon and NameRTS:** their numbers were kept from the earlier scoring (`rescore_status: not re-scored`). B1b redo testmon also has re-run entries.
- **ValueRTS:** only the older rows are missing. Every ValueRTS entry that has a side file was re-scored, including every v2.5.1 redo entry.

**Counted entries with a miss that could not be re-scored: 59.** All are testmon (33) or NameRTS (26); no ValueRTS entry is among them. Each one is in the table at the end. They come from:
- B1 pvlib, pygments, loguru, datasette and sqlglot: older rows, plus the redo testmon entries of pygments and sqlglot that were "not re-scored";
- B1b xarray-7105, pylint (5136, 4421, 4516, 4551, 4604, 8929), pytest-11148, and sphinx (9658, 10551, 9987, 10353, 11502, 11503, 11544).

**Regenerating their selections without running tests:**
- **The inputs are on disk for all 59:** testmon's `testmondata` and NameRTS's `nr-cache`, in each pair's work folder.
- **testmon:** a collect-only run (`pytest --co --testmon` on a copy of the stored database) runs no test and leaves the database unchanged.
- **NameRTS:** its select step reads the stored cache.
- **What each needs:** a checkout of the tree at the commit, the same environment, and the same tool version. Entries from testmon's adjusted re-run of 2026-12-05 also need the same `-m ""` setting.
- **Time:** stored selection time plus 15 s per checkout is about 8 min for testmon (29 pairs) and 7 min for NameRTS (25 pairs). That is 15 to 30 min serial, or about 1 h with set-up.
- Nothing has been run.

**A5 (observation, report only):** some older pygments rows store a negative selection time, for example testmon 7c1961504980 at -0.09 s, 9c436b34ccaf at -0.95 s, and NameRTS F at -0.35 s. These feed the end-to-end figures. Not investigated further; waiting for the user.

### 4. The 21 pylint testmon entries
The cause is the tree-path rename (see the correction in "Part 3 in short"). No test-time figure changes.

### 5. Disk freeze: rerun step for sympy 24152, 23117 and 20428
Built, committed and waiting (lanes/b1b_freeze_rerun.sh a3d9f312; tmux `b1bfrz`). It waits for three things:
- B1b sympy v2.5.1 to end;
- Track C's last step (V26C "end"), so nothing here goes ahead of the fix-round queues;
- a quiet slot: no main-slice window, at least 14 GB available, and the main_rerun.lock that the dask freeze rerun and NameRTS's isolation runs also take.

Then:
1. **Check the rows.** Each of the three live rows is checked to be the recorded freeze row, by its `secs` (results/disk_freeze_20261216.json, 83e07fdf). If any is not, the step stops before anything moves.
2. **Keep the freeze rows.** They move to results/b1b/superseded.jsonl with the reason, so both rows are kept, and each instance's work folder is renamed `<id>.freeze-20261216`.
3. **Rerun.** b1b_run_v25.sh runs the three instances (`B1B_IDS`) the way B1b sympy ran: worktree ~/devmap-v251-b1b at proviso-v2.5.1, main slice, 3 workers and a suite limit of 3,600 s. It stores selections, then regenerates and commits the B1b reports.
4. **Timings.** The reports leave a freeze row's timings out of every time figure. They match the freeze row by its `secs` (vo_report.py e43e8fc8, b1b.py 2da72538), so the rerun rows' timings are used. The regenerated reports are unchanged by that change; checked.

### 6. Part 2, revised (rule fixed before any run)
"Part 2 run plan" at the end gives the rules, the kept and dropped cases, the covered re-run entries, and the estimate.
- **One pass:** the baseline tools run once. ValueRTS runs as v2.5.1 and as v2.6.0 in the same pass, each with its own recording and selection.
- **Sympy:** the first 3 sympy cases in sample order are kept for each benchmark. B1 and B1b had exactly 3, so nothing is dropped there. B3 drops 5 (listed with the reason at the end) and keeps 22714, 23191 (honeycomb) and 21932. Every non-sympy case stays, so 76 cases are kept.
- **Re-run entries with no stored selection:** the kept cases cover 7 of the 133. These are:
  - B1 sphinx 8923f086 TDAD, S and F;
  - B1b pylint-4492 testmon, main and redo;
  - B1b sphinx-8599, 8707 and 8658 EkstaP.

  This fresh run is their only check. The other 126 are not checked.
- **Selections:** every rerun stores its selections, as a side file per scenario and per ValueRTS version.
- **New estimate:**
  - 61.8 h serial: baseline 54.2 h plus 7.6 h for ValueRTS v2.6.0's own recording and selection. Of the total, sympy is 36.0 h.
  - About 21 h wall clock with 3 workers if memory allows all three; longest case 5.1 h.
  - The first estimate was about 137 h serial and 2.5 to 3 days.
- **Timing:** it still runs only after Track E and Track F, and behind the fix-round queues.

## Part 2: first time estimate for the sample (before any run; superseded by the run plan of 2026-12-17)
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



# Follow-up tables (results/audit/followup_tables.md, e8362323)

## Part 2 run plan (fixed 2026-12-17, before any part 2 run)

(user, 2026-12-17) Audit part 2, the run plan, fixed before any part 2 run.

Rules (user, 2026-12-17):
  - one pass: the baseline tools (traditional, testmon, NameRTS, EkstaP, TDAD, run-all) run once per case; ValueRTS runs
    as v2.5.1 and as v2.6.0 in the same pass (each its own recording and selection, on the same checkout and runs);
  - sympy: for each benchmark that has sympy cases, the first 3 sympy cases in sample order (results/audit/sample.json)
    are kept and the rest dropped (reason: sympy cases take most of the run time); every non-sympy case stays;
  - an entry from a later re-run whose selection is not stored (the 133 of part 3) is checked only if a kept case covers
    it; the plan lists which;
  - every rerun stores its selections (the harness's selection side file, one per scenario and tool version);
  - it runs only after Track E and Track F, and nothing here goes ahead of the fix-round queues.

Kept cases: B1 20, B1-H 20, B1b 21, B3 15.

### Dropped cases

| Benchmark | Case | Reason |
|---|---|---|
| B3 | sympy__sympy-22080::verified/20251110_frogboss-32b | dropped before any part 2 run (user, 2026-12-17): only the first 3 sympy cases in sample order are kept for each benchmark; sympy cases take most of the run time |
| B3 | sympy__sympy-23191::lite/20240908_infant_gpt4o | dropped before any part 2 run (user, 2026-12-17): only the first 3 sympy cases in sample order are kept for each benchmark; sympy cases take most of the run time |
| B3 | sympy__sympy-21930::verified/20250720_mini-v0.0.0-Llama-4-Maverick-17B-Instruct | dropped before any part 2 run (user, 2026-12-17): only the first 3 sympy cases in sample order are kept for each benchmark; sympy cases take most of the run time |
| B3 | sympy__sympy-21432::test/20240728_sweagent_gpt4o | dropped before any part 2 run (user, 2026-12-17): only the first 3 sympy cases in sample order are kept for each benchmark; sympy cases take most of the run time |
| B3 | sympy__sympy-24661::verified/20250726_mini-v1.0.0_gemini-2.0-flash | dropped before any part 2 run (user, 2026-12-17): only the first 3 sympy cases in sample order are kept for each benchmark; sympy cases take most of the run time |

### Re-run entries with no stored selection that a kept case covers (7 of 133)

This fresh run is the only check these entries get; the others of the 133 are not checked.

| Benchmark | Case | Sc. | Tool | Why |
|---|---|---|---|---|
| B1 | sphinx/8923f086769e24e0ed13cf0c23a0c5083a1824ea | S | tdad | entry from a later re-run whose selection is not stored (rescore_status: rerun static 2026-12-08 (tdad_disk_rerun.py)) |
| B1 | sphinx/8923f086769e24e0ed13cf0c23a0c5083a1824ea | F | tdad | entry from a later re-run whose selection is not stored (rescore_status: rerun static 2026-12-08 (tdad_disk_rerun.py)) |
| B1b | pylint-dev__pylint-4492 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) |
| B1b | sphinx-doc__sphinx-8599 | R | ekstap | entry from a later re-run whose selection is not stored (ekstap re-run: a: failing-to-collect test files left ou) |
| B1b | sphinx-doc__sphinx-8707 | R | ekstap | entry from a later re-run whose selection is not stored (ekstap re-run: a: failing-to-collect test files left ou) |
| B1b | sphinx-doc__sphinx-8658 | R | ekstap | entry from a later re-run whose selection is not stored (ekstap re-run: a: failing-to-collect test files left ou) |
| B1b v2.5.1 redo | pylint-dev__pylint-4492 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) |

### Time estimate

| Benchmark | Cases | Baseline h | ValueRTS v2.6.0 extra h | Serial h | of which sympy h |
|---|---|---|---|---|---|
| B1 | 20 | 17.4 | 2.0 | 19.4 | 9.6 |
| B1-H | 20 | 7.3 | 0.7 | 8.0 | 0.0 |
| B1b | 21 | 16.6 | 2.1 | 18.7 | 14.0 |
| B3 | 15 | 12.9 | 2.8 | 15.6 | 12.4 |
| Total | 76 |  |  | 61.8 |  |

Wall clock, longest case first onto 3 workers: about 20.6 h; longest case 5.1 h.

## Follow-up 1: every number that changed in the four regenerated reports

Before: the kept copy (`<report>.<date>.md`). After: the regenerated report. Cause: **stale**, the rows changed after the report was written (the old generator on today's rows gives the after value); **fix**, the generator fix (audit A1 to A4; the old generator on today's rows gives the before value); **both**. Cells whose numbers are equal and differ only in format ("0" and "0.0") are left out and counted.

### results/b1/report.md (old copy report.2026-12-15.md)

26 numbers changed; 2 format-only cells left out.

| Section | Row | Column | Before | After | Cause |
|---|---|---|---|---|---|
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | Pairs | 37 (+15 tool did not run) | 52 | stale |
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | Breaking pairs with a missed failure | 0/4 | 0/5 | stale |
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | Failing tests missed | 0/16 | 0/19 | stale |
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | SafeR (func, files) | 36/37 | 50/52 | stale |
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | Mean TestR | 8.0 | 7.4 | stale |
| sqlalchemy / Scenario S (behaviour change) | ekstap (provisional) | End-to-end % (median / mean, pairs > 100%) | 100.3 / 92.3*, 34 > 100% | 100.3 / 94.2*, 48 > 100% | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Pairs | 37 (+15 tool did not run) | 51 (+1 tool did not run) | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Breaking pairs with a missed failure | 1/4 | 1/5 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Failing tests missed | 13/16 | 13/19 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | SafeR (func, files) | 16/37 | 22/51 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Skipped exec tests (median) | 10204 | 9896 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Median % tests | 6.5 | 6.4 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Median % time | 0.4 | 0.7 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | Mean TestR | 78.9 | 78.4 | stale |
| sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | End-to-end % (median / mean, pairs > 100%) | 2.7 / 35.3*, 5 > 100% | 3.3 / 37.4*, 5 > 100% | stale |
| sqlalchemy / Scenario F (full commit) | ekstap (provisional) | Pairs | 37 (+15 tool did not run) | 52 | stale |
| sqlalchemy / Scenario F (full commit) | ekstap (provisional) | SafeR (func, files) | 36/37 | 50/52 | stale |
| sqlalchemy / Scenario F (full commit) | ekstap (provisional) | Mean TestR | 8.0 | 7.4 | stale |
| sqlalchemy / Scenario F (full commit) | ekstap (provisional) | End-to-end % (median / mean, pairs > 100%) | 100.3 / 92.3*, 34 > 100% | 100.4 / 94.2*, 48 > 100% | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | Pairs | 37 (+15 tool did not run) | 51 (+1 tool did not run) | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | SafeR (func, files) | 16/37 | 23/51 | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | Skipped exec tests (median) | 10204 | 9896 | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | Median % tests | 6.5 | 6.4 | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | Mean TestR | 77.9 | 77.6 | stale |
| sqlalchemy / Scenario F (full commit) | namerts (provisional) | End-to-end % (median / mean, pairs > 100%) | 3.2 / 35.8*, 5 > 100% | 4.0 / 37.7*, 5 > 100% | stale |
| sqlalchemy / Overhead (seconds, median over ok pairs) | 1256.1 | NameRTS init | 1439.5 | 1308.8 | stale |

### results/b1/VALUERTS_V25.md (old copy VALUERTS_V25.2026-12-16.md)

63 numbers changed; 0 format-only cells left out.

| Section | Row | Column | Before | After | Cause |
|---|---|---|---|---|---|
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Pairs with a miss / tests missed | 2 / 16 | 1 / 13 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Same, order-dependent tests excluded | 2 / 16 | 1 / 13 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Visible rule | 2 / 16 | 1 / 13 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Visible, order-dependent excluded | 2 / 16 | 1 / 13 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Median % tests | 2.7 | 6.4 | both |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Median % time | 0.2 | 0.7 | both |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | Full suite | 3 of 52 | 3 of 51 | fix |
| B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | End-to-end % | 2.7 / 35.3*, 5 > 100% | 3.3 / 37.4*, 5 > 100% | stale |
| B1 sqlalchemy (run in full on v2.5.1) | S / EkstaP | End-to-end % | 100.3 / 92.3*, 34 > 100% | 100.3 / 94.2*, 48 > 100% | stale |
| B1 sqlalchemy (run in full on v2.5.1) | F / NameRTS | Median % tests | 3.9 | 6.4 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | F / NameRTS | Median % time | 0.5 | 1.7 | stale |
| B1 sqlalchemy (run in full on v2.5.1) | F / NameRTS | Full suite | 3 of 52 | 3 of 51 | fix |
| B1 sqlalchemy (run in full on v2.5.1) | F / NameRTS | End-to-end % | 3.2 / 35.8*, 5 > 100% | 4.0 / 37.7*, 5 > 100% | stale |
| B1 sqlalchemy (run in full on v2.5.1) | F / EkstaP | End-to-end % | 100.3 / 92.3*, 34 > 100% | 100.4 / 94.2*, 48 > 100% | stale |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Pairs with a miss / tests missed | 2 / 2 | 0 / 0 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Same, order-dependent tests excluded | 2 / 2 | 0 / 0 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Visible rule | 2 / 2 | 0 / 0 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Visible, order-dependent excluded | 2 / 2 | 0 / 0 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Median % tests | 16.0 | 34.1 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Median % time | 56.1 | 80.7 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | Full suite | 42 of 270 | 18 of 159 | fix |
| B1b (all repositories) | R / v2.3.2 (stored universe) | End-to-end % | 57.2 / 55.5*, 64 > 100% | 81.1 / 61.8*, 45 > 100% | fix |
| B1b (all repositories) | R / v2.5.1 (plain-run universe) | Median % tests | 9.6 | 9.8 | fix |
| B1b (all repositories) | R / v2.5.1 (plain-run universe) | Median % time | 33.5 | 34.1 | fix |
| B1b (all repositories) | R / v2.5.1 (plain-run universe) | Full suite | 52 of 270 | 27 of 159 | fix |
| B1b (all repositories) | R / v2.5.1 (plain-run universe) | End-to-end % | 36.0 / 52.7*, 61 > 100% | 37.1 / 50.2*, 30 > 100% | fix |
| B1b (all repositories) | R / ValueRTS traditional mode (from the new map) | Median % tests | 100.0 | 76.1 | fix |
| B1b (all repositories) | R / ValueRTS traditional mode (from the new map) | Median % time | 100.0 | 95.9 | fix |
| B1b (all repositories) | R / ValueRTS traditional mode (from the new map) | Full suite | 140 of 270 | 78 of 159 | fix |
| B1b (all repositories) | R / ValueRTS traditional mode (from the new map) | Re-scored | 270 of 270 | 159 of 159 | fix |
| B1b (all repositories) | R / ValueRTS traditional mode (from the new map) | End-to-end % | 100.0 / 64.0*†, 0 > 100% | 95.9 / 63.2*†, 0 > 100% | fix |
| B1b (all repositories) | R / testmon | Pairs with a miss / tests missed | 18 / 27 | 8 / 11 | fix |
| B1b (all repositories) | R / testmon | Same, order-dependent tests excluded | 18 / 27 | 8 / 11 | fix |
| B1b (all repositories) | R / testmon | Visible rule | 4 / 5 | 2 / 2 | fix |
| B1b (all repositories) | R / testmon | Visible, order-dependent excluded | 4 / 5 | 2 / 2 | fix |
| B1b (all repositories) | R / testmon | Median % tests | 25.1 | 27.7 | fix |
| B1b (all repositories) | R / testmon | Median % time | 41.3 | 43.7 | fix |
| B1b (all repositories) | R / testmon | Full suite | 0 of 268 | 0 of 158 | fix |
| B1b (all repositories) | R / testmon | Re-scored | 138 of 270 | 99 of 159 | fix |
| B1b (all repositories) | R / testmon | End-to-end % | 61.2 / 70.6*, 75 > 100% | 50.1 / 56.7*, 37 > 100% | fix |
| B1b (all repositories) | R / NameRTS | Pairs with a miss / tests missed | 45 / 1130 | 7 / 13 | fix |
| B1b (all repositories) | R / NameRTS | Same, order-dependent tests excluded | 45 / 1130 | 7 / 13 | fix |
| B1b (all repositories) | R / NameRTS | Visible rule | 45 / 1130 | 7 / 13 | fix |
| B1b (all repositories) | R / NameRTS | Visible, order-dependent excluded | 45 / 1130 | 7 / 13 | fix |
| B1b (all repositories) | R / NameRTS | Median % tests | 30.6 | 47.9 | fix |
| B1b (all repositories) | R / NameRTS | Median % time | 38.1 | 48.7 | fix |
| B1b (all repositories) | R / NameRTS | Full suite | 6 of 263 | 0 of 118 | fix |
| B1b (all repositories) | R / NameRTS | Re-scored | 0 of 270 | 0 of 159 | fix |
| B1b (all repositories) | R / NameRTS | End-to-end % | 70.3 / 86.2, 15 > 100% | 70.3 / 58.7, 5 > 100% | fix |
| B1b (all repositories) | R / EkstaP | Median % tests | 100.0 | 99.9 | fix |
| B1b (all repositories) | R / EkstaP | Full suite | 136 of 270 | 55 of 159 | fix |
| B1b (all repositories) | R / EkstaP | Re-scored | 0 of 270 | 0 of 159 | fix |
| B1b (all repositories) | R / EkstaP | End-to-end % | 102.0 / 122.6*, 72 > 100% | 102.0 / 98.9*, 61 > 100% | fix |
| B1b (all repositories) | R / TDAD | Pairs with a miss / tests missed | 181 / 1847 | 100 / 274 | fix |
| B1b (all repositories) | R / TDAD | Same, order-dependent tests excluded | 181 / 1847 | 100 / 274 | fix |
| B1b (all repositories) | R / TDAD | Visible rule | 181 / 1847 | 100 / 274 | fix |
| B1b (all repositories) | R / TDAD | Visible, order-dependent excluded | 181 / 1847 | 100 / 274 | fix |
| B1b (all repositories) | R / TDAD | Median % time | 2.0 | 2.2 | fix |
| B1b (all repositories) | R / TDAD | Full suite | 0 of 270 | 0 of 159 | fix |
| B1b (all repositories) | R / TDAD | Re-scored | 210 of 270 | 118 of 159 | fix |
| B1b (all repositories) | R / TDAD | End-to-end % | 4.8 / 6.7*, 0 > 100% | 3.3 / 5.7*, 0 > 100% | fix |
| B1b (all repositories) | R / run all | Full suite | 270 of 270 | 159 of 159 | fix |
| B1b (all repositories) | R / run all | Re-scored | 270 of 270 | 159 of 159 | fix |

Rows only in the new report (7), by section:

- B1b (run in full on v2.5.1) (stale): R | v2.5.1 (its own run) [0 / 0, 0 / 0, 0 / 0, 0 / 0, 0.8, 1.0, 0 of 12, 1.4 / 11.2, 0 > 100%]; R | ValueRTS traditional mode (from the new map) [0 / 0, 0 / 0, 0 / 0, 0 / 0, 0.9, 1.3, 2 of 12, 12 of 12, 1.3 / 32.5†, 0 > 100%]; R | testmon [0 / 0, 0 / 0, 0 / 0, 0 / 0, 0.8, 0.1, 0 of 11, 12 of 12, 2.4 / 13.8, 0 > 100%]; R | NameRTS [0 / 0, 0 / 0, 0 / 0, 0 / 0, 9.0, 3.0, 1 of 11, 12 of 12, 8.3 / 31.9, 1 > 100%]; R | EkstaP [0 / 0, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0, 8 of 11, 12 of 12, 100.5 / 67.4, 6 > 100%]; R | TDAD [-, -, -, -, -, -, -, 12 of 12, -]; R | run all [0 / 0, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0, 12 of 12, 12 of 12, 100.0 / 100.0, 0 > 100%]

Text lines changed (the "Written" line left out):

- before, B1b (all repositories): 270 rows on v2.5.1 (of 270 stored): 270 on a map recorded with v2.5.1.
- after, (top): **Not-run entries** (from 2026-12-17, audit A1): a tool whose own run did not run (`did_not_run` on its entry: NameRTS's run interrupted at collection) is left out of that tool's numbers, never counted as a miss, as in every other report; this file counted those entries before.
- after, B1b: ## B1b: which instances are counted
- after, B1b: **Counted: the instances the inclusion rule keeps** (b1b.py `inclusion`: at most 10% of tests failing at base and a universe of at least 5 s; the same rule and the same set as results/b1b/report.md). Of 364 B1b rows (status ok or not), 171 are included. The ValueRTS-only redo: 159 counted of 270 redo rows; run in full on v2.5.1: 12 counted of 12. Not counted though they ran: excluded by the rule, 
- after, B1b: **Disk freeze 2026-12-16** (results/disk_freeze_20261216.json): sympy__sympy-20428, sympy__sympy-23117, sympy__sympy-24152 ran through the freeze; a tool of each hit its time limit inside it, so each is run again after B1b ends, both rows kept. Their selections are counted as stored; their timings are in no time figure (median % time, end-to-end).
- after, B1b (all repositories): 159 rows on v2.5.1 (of 159 stored): 159 on a map recorded with v2.5.1.
- after, B1b (run in full on v2.5.1): ## B1b (run in full on v2.5.1)
- after, B1b (run in full on v2.5.1): 12 rows run in full on v2.5.1. No v2.3.2 rows: this project ran on v2.5.1 only.
- after, B1b (run in full on v2.5.1): **Failing tests missed by ValueRTS v2.5.1: 0**
- after, B1b (run in full on v2.5.1): Other tools (from the v2.5.1 rows; re-scored = on the plain-run universe, else the stored numbers):

### results/b1b/report.md (old copy report.2026-12-09.md)

2 numbers changed; 0 format-only cells left out.

| Section | Row | Column | Before | After | Cause |
|---|---|---|---|---|---|
| Inclusion rule per environment | **all** /  | Ran | **271** | **283** | stale |
| Inclusion rule per environment | **all** /  | Included | **160** | **172** | stale |

Rows only in the new report (18), by section:

- sympy__sympy (stale): ekstap (provisional) [11 / 12, 0/11, 0/16, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0]; namerts (provisional) [11 / 12, 0/11, 0/15, 0 / 0, 0 / 0, 0 / 0, 9.0, 3.0]; proviso [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 0.8, 1.0]; run_all [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0]; tdad [0 / 12, 0/0, 0/0, 0 / 0, 0 / 0, 0 / 0, n/a, n/a]; testmon [11 / 12, 0/11, 0/16, 0 / 0, 0 / 0, 0 / 0, 0.8, 0.1]; traditional [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 0.9, 1.3]; ekstap (provisional) [11 / 12, 0/11, 0/16, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0]; namerts (provisional) [11 / 12, 0/11, 0/15, 0 / 0, 0 / 0, 0 / 0, 9.0, 3.0]; proviso [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 0.8, 1.0]; run_all [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 100.0, 100.0]; tdad [0 / 12, 0/0, 0/0, 0 / 0, 0 / 0, 0 / 0, n/a, n/a]; testmon [11 / 12, 0/11, 0/16, 0 / 0, 0 / 0, 0 / 0, 0.8, 0.1]; traditional [12 / 12, 0/12, 0/17, 0 / 0, 0 / 0, 0 / 0, 0.9, 1.3]
- Inclusion rule per environment (stale): sympy__sympy [1.10, 2, 2, 0, 0, 0, 0, 0, 0, 0.1% / 0.1% / 0.1%, 0]; sympy__sympy [1.11, 4, 4, 0, 0, 0, 0, 0, 0, 0.1% / 0.1% / 0.1%, 0]; sympy__sympy [1.12, 4, 4, 0, 0, 0, 0, 0, 0, 0.0% / 0.0% / 0.0%, 0]; sympy__sympy [1.8, 2, 2, 0, 0, 0, 0, 0, 0, 0.5% / 0.5% / 0.5%, 0]

Text lines changed (the "Written" line left out):

- before, (top): Universe (until every instance is redone): every repository's rows use "map" (tests in ValueRTS's map minus tests failing, or in files failing to collect, at the fixed version); rows per definition: map 264, plain 7. The ValueRTS-only redo re-scores them on P's plain-run universe (results/UNIVERSE_AUDIT.md).
- before, (top): **sympy__sympy: a fixed-order subset**, the first 25 of its 85 sampled instances in the sample's own seeded order (results/b1b/sample_list.txt), not picked by version or result; the other 60 stay queued and are not run. 0 of the 25 have a row so far. Its earlier rows that timed out at the 1800 s limit are superseded by the limit (superseded.jsonl), not counted as errors.
- before, pydata__xarray: ## pydata__xarray: 37 bugs counted (70 excluded by the inclusion rule, 1 skipped, 0 errors); FAIL_TO_PASS reproduced in 35
- before, Environment check: 37 of 37 environments with rows have a single dependencies-only hash.
- after, (top): Universe (until every instance is redone): every repository's rows use "map" (tests in ValueRTS's map minus tests failing, or in files failing to collect, at the fixed version); rows per definition: map 264, plain 19. The ValueRTS-only redo re-scores them on P's plain-run universe (results/UNIVERSE_AUDIT.md).
- after, (top): **sympy__sympy: a fixed-order subset**, the first 25 of its 85 sampled instances in the sample's own seeded order (results/b1b/sample_list.txt), not picked by version or result; the other 60 stay queued and are not run. 12 of the 25 have a row so far. Its earlier rows that timed out at the 1800 s limit are superseded by the limit (superseded.jsonl), not counted as errors.
- after, (top): **Disk freeze 2026-12-16** (results/disk_freeze_20261216.json): sympy__sympy-20428, sympy__sympy-23117, sympy__sympy-24152 ran through the freeze; a tool of each hit its time limit inside it (that tool's entry is an error, left out of its numbers), so each is run again after B1b ends, both rows kept. Their other tools' selections are counted as stored; their timings are in no time figure (Median %
- after, pydata__xarray: ## pydata__xarray: 37 bugs counted (70 excluded by the inclusion rule, 1 excluded with no tool results, 1 skipped, 0 errors); FAIL_TO_PASS reproduced in 35
- after, pydata__xarray: Excluded with no tool results: `pydata__xarray-7179` (the fixed version's suite run hit the time limit; suite limit 1800 s). Its row stays in the data; no tool was scored on it.
- after, sympy__sympy: ## sympy__sympy: 12 bugs counted (0 excluded by the inclusion rule, 0 skipped, 0 errors); FAIL_TO_PASS reproduced in 12
- after, sympy__sympy: Recorder stalls (recwatch): 0; pairs marked recorder stalled: 0; pairs whose recording was retried after a stall: 0 (their timing is not used for overhead).
- after, sympy__sympy: Suite limit 3600 s; a fixed-order subset of 25 of 85 sampled instances (above).
- after, sympy__sympy: Main table: the 12 included instances.
- after, sympy__sympy: *(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.
- after, sympy__sympy: ValueRTS misses in the instances the inclusion rule excludes (0 excluded): none.
- after, sympy__sympy: Beside it: every instance that ran (12, included or not; the inclusion rule not applied).
- after, sympy__sympy: *(provisional)*: NameRTS's and EkstaP's set-up is verified only on NameRTS's own benchmark commits (results/NAMERTS_VERIFICATION.md); B1b's instances have no published NameRTS results.
- after, Environment check: 41 of 41 environments with rows have a single dependencies-only hash.

### results/SCORING_VISIBLE.md (old copy SCORING_VISIBLE.2026-12-10.md)

124 numbers changed; 0 format-only cells left out.

| Section | Row | Column | Before | After | Cause |
|---|---|---|---|---|---|
| B1 / Scenario S | dask / ValueRTS (the row's version) | Breaking pairs | 7 | 8 | stale |
| B1 / Scenario S | dask / traditional | Breaking pairs | 7 | 8 | stale |
| B1 / Scenario S | dask / testmon | Breaking pairs | 7 | 8 | stale |
| B1 / Scenario S | dask / NameRTS | Breaking pairs | 6 | 7 | stale |
| B1 / Scenario S | dask / EkstaP | Breaking pairs | 7 | 8 | stale |
| B1 / Scenario S | dask / TDAD | Breaking pairs | 7 | 8 | stale |
| B1 / Scenario S | dask / TDAD | (a) original | 5 / 25 | 6 / 27 | stale |
| B1 / Scenario S | dask / TDAD | (b) visible | 5 / 25 | 6 / 27 | stale |
| B1 / Scenario S | dask / TDAD | (c) visible, order-dependent excluded | 5 / 25 | 6 / 27 | stale |
| B1 / Scenario S | sqlalchemy / NameRTS | Breaking pairs | 4 | 5 | stale |
| B1 / Scenario S | sqlalchemy / EkstaP | Breaking pairs | 4 | 5 | stale |
| B1 / Scenario S | ValueRTS (the row's version) | Breaking pairs | 115 | 116 | stale |
| B1 / Scenario S | traditional | Breaking pairs | 115 | 116 | stale |
| B1 / Scenario S | testmon | Breaking pairs | 115 | 116 | stale |
| B1 / Scenario S | NameRTS | Breaking pairs | 113 | 115 | stale |
| B1 / Scenario S | EkstaP | Breaking pairs | 114 | 116 | stale |
| B1 / Scenario S | TDAD | Breaking pairs | 98 | 99 | stale |
| B1 / Scenario S | TDAD | (a) original | 81 / 1093 | 82 / 1095 | stale |
| B1 / Scenario S | TDAD | (b) visible | 81 / 1093 | 82 / 1095 | stale |
| B1 / Scenario S | TDAD | (c) visible, order-dependent excluded | 80 / 1089 | 81 / 1091 | stale |
| B1 redo / Scenario S | ValueRTS (the row's version) | Breaking pairs | 67 | 84 | stale |
| B1 redo / Scenario S | traditional | Breaking pairs | 67 | 84 | stale |
| B1 redo / Scenario S | testmon | Breaking pairs | 67 | 84 | stale |
| B1 redo / Scenario S | testmon | (a) original | 13 / 13 | 16 / 16 | stale |
| B1 redo / Scenario S | testmon | (b) visible | 7 / 7 | 8 / 8 | stale |
| B1 redo / Scenario S | testmon | (c) visible, order-dependent excluded | 7 / 7 | 8 / 8 | stale |
| B1 redo / Scenario S | NameRTS | Breaking pairs | 67 | 84 | stale |
| B1 redo / Scenario S | NameRTS | (a) original | 16 / 33 | 17 / 34 | stale |
| B1 redo / Scenario S | NameRTS | (b) visible | 16 / 33 | 17 / 34 | stale |
| B1 redo / Scenario S | NameRTS | (c) visible, order-dependent excluded | 16 / 33 | 17 / 34 | stale |
| B1 redo / Scenario S | EkstaP | Breaking pairs | 67 | 84 | stale |
| B1 redo / Scenario F | ValueRTS (the row's version) | Breaking pairs | 10 | 17 | stale |
| B1 redo / Scenario F | traditional | Breaking pairs | 10 | 17 | stale |
| B1 redo / Scenario F | testmon | Breaking pairs | 10 | 17 | stale |
| B1 redo / Scenario F | testmon | (a) original | 2 / 2 | 5 / 5 | stale |
| B1 redo / Scenario F | testmon | (b) visible | 2 / 2 | 5 / 5 | stale |
| B1 redo / Scenario F | testmon | (c) visible, order-dependent excluded | 2 / 2 | 5 / 5 | stale |
| B1 redo / Scenario F | NameRTS | Breaking pairs | 10 | 17 | stale |
| B1 redo / Scenario F | NameRTS | (a) original | 3 / 32 | 6 / 35 | stale |
| B1 redo / Scenario F | NameRTS | (b) visible | 3 / 32 | 6 / 35 | stale |
| B1 redo / Scenario F | NameRTS | (c) visible, order-dependent excluded | 3 / 32 | 6 / 35 | stale |
| B1 redo / Scenario F | EkstaP | Breaking pairs | 10 | 17 | stale |
| B1b / Scenario R | ValueRTS (the row's version) | Breaking pairs | 150 | 162 | stale |
| B1b / Scenario R | traditional | Breaking pairs | 150 | 162 | stale |
| B1b / Scenario R | testmon | Breaking pairs | 149 | 160 | stale |
| B1b / Scenario R | NameRTS | Breaking pairs | 110 | 121 | stale |
| B1b / Scenario R | EkstaP | Breaking pairs | 150 | 161 | stale |
| B1b redo / Scenario R | mwaskom__seaborn / ValueRTS (the row's version) | Breaking pairs | 21 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / traditional | Breaking pairs | 21 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / testmon | Breaking pairs | 20 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / NameRTS | Breaking pairs | 21 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / EkstaP | Breaking pairs | 21 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / TDAD | Breaking pairs | 21 | 9 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / TDAD | (a) original | 19 / 31 | 8 / 11 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / TDAD | (b) visible | 19 / 31 | 8 / 11 | fix |
| B1b redo / Scenario R | mwaskom__seaborn / TDAD | (c) visible, order-dependent excluded | 19 / 31 | 8 / 11 | fix |
| B1b redo / Scenario R | pydata__xarray / ValueRTS (the row's version) | Breaking pairs | 104 | 35 | fix |
| B1b redo / Scenario R | pydata__xarray / traditional | Breaking pairs | 104 | 35 | fix |
| B1b redo / Scenario R | pydata__xarray / testmon | Breaking pairs | 104 | 35 | fix |
| B1b redo / Scenario R | pydata__xarray / testmon | (a) original | 9 / 15 | 1 / 1 | fix |
| B1b redo / Scenario R | pydata__xarray / testmon | (b) visible | 2 / 3 | 0 / 0 | fix |
| B1b redo / Scenario R | pydata__xarray / testmon | (c) visible, order-dependent excluded | 2 / 3 | 0 / 0 | fix |
| B1b redo / Scenario R | pydata__xarray / NameRTS | Breaking pairs | 101 | 32 | fix |
| B1b redo / Scenario R | pydata__xarray / NameRTS | (a) original | 8 / 1058 | 0 / 0 | fix |
| B1b redo / Scenario R | pydata__xarray / NameRTS | (b) visible | 8 / 1058 | 0 / 0 | fix |
| B1b redo / Scenario R | pydata__xarray / NameRTS | (c) visible, order-dependent excluded | 8 / 1058 | 0 / 0 | fix |
| B1b redo / Scenario R | pydata__xarray / EkstaP | Breaking pairs | 104 | 35 | fix |
| B1b redo / Scenario R | pydata__xarray / TDAD | Breaking pairs | 104 | 35 | fix |
| B1b redo / Scenario R | pydata__xarray / TDAD | (a) original | 83 / 1625 | 28 / 100 | fix |
| B1b redo / Scenario R | pydata__xarray / TDAD | (b) visible | 83 / 1625 | 28 / 100 | fix |
| B1b redo / Scenario R | pydata__xarray / TDAD | (c) visible, order-dependent excluded | 83 / 1625 | 28 / 100 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / ValueRTS (the row's version) | Breaking pairs | 36 | 19 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / traditional | Breaking pairs | 36 | 19 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / testmon | Breaking pairs | 36 | 19 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / testmon | (a) original | 8 / 11 | 6 / 9 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / NameRTS | Breaking pairs | 22 | 10 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / NameRTS | (a) original | 2 / 2 | 0 / 0 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / NameRTS | (b) visible | 2 / 2 | 0 / 0 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / NameRTS | (c) visible, order-dependent excluded | 2 / 2 | 0 / 0 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / EkstaP | Breaking pairs | 36 | 19 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / TDAD | Breaking pairs | 36 | 19 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / TDAD | (a) original | 25 / 66 | 12 / 40 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / TDAD | (b) visible | 25 / 66 | 12 / 40 | fix |
| B1b redo / Scenario R | pylint-dev__pylint / TDAD | (c) visible, order-dependent excluded | 25 / 66 | 12 / 40 | fix |
| B1b redo / Scenario R | pytest-dev__pytest / ValueRTS (the row's version) | Breaking pairs | 1 | 7 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / traditional | Breaking pairs | 1 | 7 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / EkstaP | Breaking pairs | 1 | 7 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / EkstaP | (a) original | 0 / 0 | 3 / 5 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / EkstaP | (b) visible | 0 / 0 | 3 / 5 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / EkstaP | (c) visible, order-dependent excluded | 0 / 0 | 3 / 5 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / TDAD | Breaking pairs | 1 | 7 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / TDAD | (a) original | 1 / 16 | 5 / 22 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / TDAD | (b) visible | 1 / 16 | 5 / 22 | stale |
| B1b redo / Scenario R | pytest-dev__pytest / TDAD | (c) visible, order-dependent excluded | 1 / 16 | 5 / 22 | stale |
| B1b redo / Scenario R | ValueRTS (the row's version) | Breaking pairs | 246 | 150 | both |
| B1b redo / Scenario R | traditional | Breaking pairs | 246 | 150 | both |
| B1b redo / Scenario R | testmon | Breaking pairs | 244 | 149 | both |
| B1b redo / Scenario R | testmon | (a) original | 17 / 26 | 8 / 11 | both |
| B1b redo / Scenario R | testmon | (b) visible | 3 / 4 | 2 / 2 | both |
| B1b redo / Scenario R | testmon | (c) visible, order-dependent excluded | 3 / 4 | 2 / 2 | both |
| B1b redo / Scenario R | NameRTS | Breaking pairs | 207 | 110 | fix |
| B1b redo / Scenario R | NameRTS | (a) original | 17 / 1073 | 7 / 13 | fix |
| B1b redo / Scenario R | NameRTS | (b) visible | 17 / 1073 | 7 / 13 | fix |
| B1b redo / Scenario R | NameRTS | (c) visible, order-dependent excluded | 17 / 1073 | 7 / 13 | fix |
| B1b redo / Scenario R | EkstaP | Breaking pairs | 246 | 150 | both |
| B1b redo / Scenario R | EkstaP | (a) original | 1 / 1 | 4 / 6 | stale |
| B1b redo / Scenario R | EkstaP | (b) visible | 1 / 1 | 4 / 6 | stale |
| B1b redo / Scenario R | EkstaP | (c) visible, order-dependent excluded | 1 / 1 | 4 / 6 | stale |
| B1b redo / Scenario R | TDAD | Breaking pairs | 246 | 150 | both |
| B1b redo / Scenario R | TDAD | (a) original | 177 / 1841 | 100 / 274 | both |
| B1b redo / Scenario R | TDAD | (b) visible | 177 / 1841 | 100 / 274 | both |
| B1b redo / Scenario R | TDAD | (c) visible, order-dependent excluded | 177 / 1841 | 100 / 274 | both |
| How each file-level miss was decided | B1 redo / testmon | File-level missed (a) | 6 | 8 | stale |
| How each file-level miss was decided | B1 redo / testmon | Shown by the run | 6 | 8 | stale |
| How each file-level miss was decided | B1b redo / testmon | File-level missed (a) | 23 | 9 | fix |
| How each file-level miss was decided | B1b redo / testmon | Shown by the run | 22 | 9 | fix |
| How each file-level miss was decided | B1b redo / testmon | Not shown | 1 | 0 | fix |
| How each file-level miss was decided | B1b redo / NameRTS | File-level missed (a) | 6 | 1 | fix |
| How each file-level miss was decided | B1b redo / NameRTS | As scored (no data) | 5 | 0 | fix |
| How each file-level miss was decided | B1b redo / NameRTS | Entries as scored | pydata__xarray-3733 xarray/tests/test_duck_array_ops.py, pydata__xarray-5187 xarray/tests/test_duck_array_ops.py, pydata__xarray-5233 xarray/tests/test_calendar_ops.py, pydata__xarray-5233 xarray/tests/test_utils.py, pylint-dev__pylint-6196 tests/utils/unittest_ast_walker.py |  | fix |
| How each file-level miss was decided | B1b redo / TDAD | File-level missed (a) | 10 | 1 | fix |
| How each file-level miss was decided | B1b redo / TDAD | Not shown | 9 | 1 | fix |
| How each file-level miss was decided | B1b redo / TDAD | As scored (no data) | 1 | 0 | fix |
| How each file-level miss was decided | B1b redo / TDAD | Entries as scored | pylint-dev__pylint-5839 tests/message/test_no_removed_msgid_or_symbol_used.py |  | fix |

Rows only in the old report (6), by section:

- B1b redo / Scenario R (fix): pallets__flask | ValueRTS (the row's version) [4, 0 / 0, 0 / 0, 0 / 0]; pallets__flask | traditional [4, 0 / 0, 0 / 0, 0 / 0]; pallets__flask | testmon [4, 0 / 0, 0 / 0, 0 / 0]; pallets__flask | NameRTS [4, 0 / 0, 0 / 0, 0 / 0]; pallets__flask | EkstaP [4, 0 / 0, 0 / 0, 0 / 0]; pallets__flask | TDAD [4, 2 / 2, 2 / 2, 2 / 2]

Rows only in the new report (149), by section:

- B1 redo / Scenario S (stale): sympy | ValueRTS (the row's version) [17, 0 / 0, 0 / 0, 0 / 0]; sympy | traditional [17, 0 / 0, 0 / 0, 0 / 0]; sympy | testmon [17, 3 / 3, 1 / 1, 1 / 1]; sympy | NameRTS [17, 1 / 1, 1 / 1, 1 / 1]; sympy | EkstaP [17, 0 / 0, 0 / 0, 0 / 0]
- B1 redo / Scenario F (stale): sympy | ValueRTS (the row's version) [7, 0 / 0, 0 / 0, 0 / 0]; sympy | traditional [7, 0 / 0, 0 / 0, 0 / 0]; sympy | testmon [7, 3 / 3, 3 / 3, 3 / 3]; sympy | NameRTS [7, 3 / 3, 3 / 3, 3 / 3]; sympy | EkstaP [7, 0 / 0, 0 / 0, 0 / 0]
- B1b / Scenario R (stale): sympy__sympy | ValueRTS (the row's version) [12, 0 / 0, 0 / 0, 0 / 0]; sympy__sympy | traditional [12, 0 / 0, 0 / 0, 0 / 0]; sympy__sympy | testmon [11, 0 / 0, 0 / 0, 0 / 0]; sympy__sympy | NameRTS [11, 0 / 0, 0 / 0, 0 / 0]; sympy__sympy | EkstaP [11, 0 / 0, 0 / 0, 0 / 0]
- B1b redo / Scenario R (stale): pytest-dev__pytest | testmon [6, 1 / 1, 1 / 1, 1 / 1]
- held-out / Scenario S (fix): boto3 | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | traditional [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | testmon [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | ValueRTS (the row's version) [1, 0 / 0, 0 / 0, 0 / 0]; fsspec | traditional [1, 0 / 0, 0 / 0, 0 / 0]; fsspec | testmon [1, 0 / 0, 0 / 0, 0 / 0]; fsspec | NameRTS [1, 0 / 0, 0 / 0, 0 / 0]; fsspec | EkstaP [1, 0 / 0, 0 / 0, 0 / 0]; fsspec | TDAD [1, 1 / 5, 1 / 5, 1 / 5]; networkx | ValueRTS (the row's version) [1, 0 / 0, 0 / 0, 0 / 0]; networkx | traditional [1, 0 / 0, 0 / 0, 0 / 0]; networkx | testmon [1, 0 / 0, 0 / 0, 0 / 0]; networkx | NameRTS [1, 0 / 0, 0 / 0, 0 / 0]; networkx | EkstaP [1, 0 / 0, 0 / 0, 0 / 0]; networkx | TDAD [1, 1 / 1, 1 / 1, 1 / 1]; packaging | ValueRTS (the row's version) [4, 0 / 0, 0 / 0, 0 / 0]; packaging | traditional [4, 0 / 0, 0 / 0, 0 / 0]; packaging | testmon [4, 1 / 2, 0 / 0, 0 / 0]; packaging | NameRTS [4, 0 / 0, 0 / 0, 0 / 0]; packaging | EkstaP [4, 0 / 0, 0 / 0, 0 / 0]; packaging | TDAD [4, 4 / 29, 4 / 29, 4 / 29]; s3transfer | ValueRTS (the row's version) [8, 0 / 0, 0 / 0, 0 / 0]; s3transfer | traditional [8, 0 / 0, 0 / 0, 0 / 0]; s3transfer | testmon [8, 1 / 1, 0 / 0, 0 / 0]; s3transfer | NameRTS [8, 0 / 0, 0 / 0, 0 / 0]; s3transfer | EkstaP [8, 0 / 0, 0 / 0, 0 / 0]; s3transfer | TDAD [8, 6 / 10, 6 / 10, 6 / 10]; urllib3 | ValueRTS (the row's version) [3, 0 / 0, 0 / 0, 0 / 0]; urllib3 | traditional [3, 0 / 0, 0 / 0, 0 / 0]; urllib3 | testmon [3, 0 / 0, 0 / 0, 0 / 0]; urllib3 | NameRTS [3, 0 / 0, 0 / 0, 0 / 0]; urllib3 | EkstaP [3, 0 / 0, 0 / 0, 0 / 0]; urllib3 | TDAD [3, 3 / 25, 3 / 25, 3 / 25]; ValueRTS (the row's version) [17, 0 / 0, 0 / 0, 0 / 0]; traditional [17, 0 / 0, 0 / 0, 0 / 0]; testmon [17, 2 / 3, 0 / 0, 0 / 0]; NameRTS [17, 0 / 0, 0 / 0, 0 / 0]; EkstaP [17, 0 / 0, 0 / 0, 0 / 0]; TDAD [17, 15 / 70, 15 / 70, 15 / 70]
- held-out / Scenario F (fix): boto3 | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | traditional [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | testmon [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; boto3 | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | traditional [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | testmon [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; fsspec | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; networkx | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; networkx | traditional [0, 0 / 0, 0 / 0, 0 / 0]; networkx | testmon [0, 0 / 0, 0 / 0, 0 / 0]; networkx | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; networkx | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; networkx | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; packaging | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; packaging | traditional [0, 0 / 0, 0 / 0, 0 / 0]; packaging | testmon [0, 0 / 0, 0 / 0, 0 / 0]; packaging | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; packaging | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; packaging | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | traditional [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | testmon [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; s3transfer | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | traditional [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | testmon [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; urllib3 | TDAD [0, 0 / 0, 0 / 0, 0 / 0]; ValueRTS (the row's version) [0, 0 / 0, 0 / 0, 0 / 0]; traditional [0, 0 / 0, 0 / 0, 0 / 0]; testmon [0, 0 / 0, 0 / 0, 0 / 0]; NameRTS [0, 0 / 0, 0 / 0, 0 / 0]; EkstaP [0, 0 / 0, 0 / 0, 0 / 0]; TDAD [0, 0 / 0, 0 / 0, 0 / 0]
- B3 (fix): mwaskom__seaborn | run_all [15, 0 / 15, 0 / 15, 0 / 15]; mwaskom__seaborn | proviso [15, 0 / 15, 0 / 15, 0 / 15]; mwaskom__seaborn | traditional [15, 0 / 15, 0 / 15, 0 / 15]; mwaskom__seaborn | testmon [15, 2 / 15, 2 / 15, 2 / 15]; mwaskom__seaborn | namerts [15, 1 / 15, 1 / 15, 1 / 15]; mwaskom__seaborn | ekstap [15, 0 / 15, 0 / 15, 0 / 15]; mwaskom__seaborn | tdad [15, 15 / 15, 15 / 15, 15 / 15]; pydata__xarray | run_all [74, 0 / 74, 0 / 74, 0 / 74]; pydata__xarray | proviso [74, 0 / 74, 0 / 74, 0 / 74]; pydata__xarray | traditional [74, 0 / 74, 0 / 74, 0 / 74]; pydata__xarray | testmon [74, 6 / 74, 1 / 74, 1 / 74]; pydata__xarray | namerts [74, 5 / 74, 5 / 74, 5 / 74]; pydata__xarray | ekstap [74, 0 / 74, 0 / 74, 0 / 74]; pydata__xarray | tdad [74, 58 / 74, 58 / 74, 58 / 74]; pylint-dev__pylint | run_all [18, 0 / 18, 0 / 18, 0 / 18]; pylint-dev__pylint | proviso [18, 0 / 18, 0 / 18, 0 / 18]; pylint-dev__pylint | traditional [18, 0 / 18, 0 / 18, 0 / 18]; pylint-dev__pylint | testmon [18, 2 / 18, 2 / 18, 2 / 18]; pylint-dev__pylint | namerts [18, 7 / 18, 7 / 18, 7 / 18]; pylint-dev__pylint | ekstap [18, 1 / 18, 1 / 18, 1 / 18]; pylint-dev__pylint | tdad [18, 14 / 18, 14 / 18, 14 / 18]; pytest-dev__pytest | run_all [8, 0 / 8, 0 / 8, 0 / 8]; pytest-dev__pytest | proviso [8, 0 / 8, 0 / 8, 0 / 8]; pytest-dev__pytest | traditional [8, 0 / 8, 0 / 8, 0 / 8]; pytest-dev__pytest | testmon [8, 2 / 8, 2 / 8, 2 / 8]; pytest-dev__pytest | ekstap [8, 2 / 8, 2 / 8, 2 / 8]; pytest-dev__pytest | tdad [8, 5 / 8, 5 / 8, 5 / 8]; sphinx-doc__sphinx | run_all [84, 0 / 84, 0 / 84, 0 / 84]; sphinx-doc__sphinx | proviso [84, 16 / 84, 16 / 84, 16 / 84]; sphinx-doc__sphinx | traditional [84, 12 / 84, 12 / 84, 12 / 84]; sphinx-doc__sphinx | testmon [84, 11 / 84, 10 / 84, 10 / 84]; sphinx-doc__sphinx | namerts [84, 22 / 84, 22 / 84, 21 / 84]; sphinx-doc__sphinx | ekstap [84, 0 / 84, 0 / 84, 0 / 84]; sphinx-doc__sphinx | tdad [84, 65 / 84, 65 / 84, 65 / 84]; sympy__sympy | run_all [123, 0 / 123, 0 / 123, 0 / 123]; sympy__sympy | proviso [123, 8 / 123, 8 / 123, 8 / 123]; sympy__sympy | traditional [123, 8 / 123, 8 / 123, 8 / 123]; sympy__sympy | testmon [123, 42 / 123, 41 / 123, 41 / 123]; sympy__sympy | namerts [123, 26 / 123, 26 / 123, 26 / 123]; sympy__sympy | ekstap [123, 2 / 123, 2 / 123, 2 / 123]; run_all [322, 0 / 322, 0 / 322, 0 / 322]; proviso [322, 24 / 322, 24 / 322, 24 / 322]; traditional [322, 20 / 322, 20 / 322, 20 / 322]; testmon [322, 65 / 322, 58 / 322, 58 / 322]; namerts [314, 61 / 314, 61 / 314, 60 / 314]; ekstap [322, 5 / 322, 5 / 322, 5 / 322]; tdad [199, 157 / 199, 157 / 199, 157 / 199]
- How each file-level miss was decided (fix): held-out | testmon [3, 3, 0, 0, ]; held-out | TDAD [2, 0, 2, 0, ]

Text lines changed (the "Written" line left out):

- before, (top): Each cell: breaking pairs with a missed failure / failing tests missed. Rows are counted as each benchmark's own report counts them: B1 every ok pair (report.md); the B1 redo and B1b redo the ValueRTS-only redo's v2.5.1 rows (VALUERTS_V25.md); B1b the instances the inclusion rule keeps (b1b/report.md). Held-out and B3 rows are added when they run (their rows carry the fields from the start). "not 
- after, (top): Each cell: breaking pairs with a missed failure / failing tests missed. Rows are counted as each benchmark's own report counts them: B1 every ok pair (report.md); the B1 redo and B1b redo the ValueRTS-only redo's v2.5.1 rows (VALUERTS_V25.md; B1b: the instances the inclusion rule keeps, from 2026-12-17); B1b the instances the inclusion rule keeps (b1b/report.md); held-out every ok pair of results/
- after, B3: ## B3
- after, B3: Counted cases as results/b3/report.md counts them: status ok, reproduced, included by the inclusion rule. Each tool over the counted cases where it has a result (as the report's per-tool table; its three main tables keep only the cases where every tool has one). Each cell: cases with a missed failure / cases. (a) the original rule: the row's stored summary (`b3`, from `missed`). (b) the visible ru
- after, B3: Total, B3:

## Follow-up 2: each B1 and B1b NameRTS figure, its report, and the not-run entries in its set

Not-run entries: NameRTS entries marked `did_not_run` (its own run did not run) on a row the figure's set covers. "Counted them": whether the figure's generator counted them as cases (audit A1: only vo_report.py, VALUERTS_V25.md, before 2026-12-17). "Of them breaking": on a case with a failing test, the set a "with a miss" figure is over. Before and after: the kept copy and the regenerated report. Visible rule where the report has it. Rows with no not-run entry in their set are listed too ("—").

| Report | Section | Row | Sc. | Counted | With a miss | Tests missed | Not-run in set | of them breaking | Counted them |
|---|---|---|---|---|---|---|---|---|---|
| b1/report.md | dask / Scenario S (behaviour change) | namerts (provisional) | S | 49 | 0/7 | 0/19 | 0 | 0 | — |
| b1/report.md | dask / Scenario F (full commit) | namerts (provisional) | F | 49 | 0/0 | 0/0 | 0 | 0 | — |
| b1/report.md | datasette / Scenario S (behaviour change) | namerts (provisional) | S | 52 | 0/6 | 0/33 | 0 | 0 | — |
| b1/report.md | datasette / Scenario F (full commit) | namerts (provisional) | F | 52 | 0/0 | 0/0 | 0 | 0 | — |
| b1/report.md | loguru / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 1/5 | 17/29 | 0 | 0 | — |
| b1/report.md | loguru / Scenario F (full commit) | namerts (provisional) | F | 50 | 2/4 | 31/33 | 0 | 0 | — |
| b1/report.md | pvlib / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 3/14 | 3/54 | 0 | 0 | — |
| b1/report.md | pvlib / Scenario F (full commit) | namerts (provisional) | F | 50 | 0/0 | 0/0 | 0 | 0 | — |
| b1/report.md | pygments / Scenario S (behaviour change) | namerts (provisional) | S | 52 | 7/8 | 8/9 | 0 | 0 | — |
| b1/report.md | pygments / Scenario F (full commit) | namerts (provisional) | F | 52 | 1/2 | 1/2 | 0 | 0 | — |
| b1/report.md | pylint / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 0/10 | 0/84 | 0 | 0 | — |
| b1/report.md | pylint / Scenario F (full commit) | namerts (provisional) | F | 50 | 0/2 | 0/5 | 0 | 0 | — |
| b1/report.md | seaborn / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 3/9 | 3/64 | 0 | 0 | — |
| b1/report.md | seaborn / Scenario F (full commit) | namerts (provisional) | F | 50 | 0/2 | 0/4 | 0 | 0 | — |
| b1/report.md | sphinx / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 3/16 | 3/813 | 0 | 0 | — |
| b1/report.md | sphinx / Scenario F (full commit) | namerts (provisional) | F | 50 | 0/0 | 0/0 | 0 | 0 | — |
| b1/report.md | sqlalchemy / Scenario S (behaviour change) | namerts (provisional) | S | 37 (+15 tool did not run) → 51 (+1 tool did not run) | 1/4 → 1/5 | 13/16 → 13/19 | 1 | 0 | no |
| b1/report.md | sqlalchemy / Scenario F (full commit) | namerts (provisional) | F | 37 (+15 tool did not run) → 51 (+1 tool did not run) | 0/0 | 0/0 | 1 | 0 | no |
| b1/report.md | sqlglot / Scenario S (behaviour change) | namerts (provisional) | S | 52 | 2/15 | 2/21 | 0 | 0 | — |
| b1/report.md | sqlglot / Scenario F (full commit) | namerts (provisional) | F | 52 | 0/0 | 0/0 | 0 | 0 | — |
| b1/report.md | sympy / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 1/17 | 1/25 | 0 | 0 | — |
| b1/report.md | sympy / Scenario F (full commit) | namerts (provisional) | F | 50 | 3/7 | 3/14 | 0 | 0 | — |
| b1/report.md | xarray / Scenario S (behaviour change) | namerts (provisional) | S | 50 | 0/3 | 0/86 | 0 | 0 | — |
| b1/report.md | xarray / Scenario F (full commit) | namerts (provisional) | F | 50 | 0/1 | 0/4 | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pvlib | S / NameRTS | S | 50 | 3 / 3 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pvlib | F / NameRTS | F | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pygments | S / NameRTS | S | 52 | 7 / 8 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pygments | F / NameRTS | F | 52 | 1 / 1 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 loguru | S / NameRTS | S | 50 | 1 / 17 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 loguru | F / NameRTS | F | 50 | 2 / 31 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 datasette | S / NameRTS | S | 52 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 datasette | F / NameRTS | F | 52 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sqlglot | S / NameRTS | S | 52 | 2 / 2 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sqlglot | F / NameRTS | F | 52 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pylint | S / NameRTS | S | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 pylint | F / NameRTS | F | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 seaborn | S / NameRTS | S | 50 | 3 / 3 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 seaborn | F / NameRTS | F | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sympy | S / NameRTS | S | 50 | 1 / 1 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sympy | F / NameRTS | F | 50 | 3 / 3 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sphinx (run in full on v2.5.1) | S / NameRTS | S | 50 | 3 / 3 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sphinx (run in full on v2.5.1) | F / NameRTS | F | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 xarray (run in full on v2.5.1) | S / NameRTS | S | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 xarray (run in full on v2.5.1) | F / NameRTS | F | 50 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 dask (run in full on v2.5.1) | S / NameRTS | S | 49 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 dask (run in full on v2.5.1) | F / NameRTS | F | 49 | 0 / 0 |  | 0 | 0 | — |
| b1/VALUERTS_V25.md | B1 sqlalchemy (run in full on v2.5.1) | S / NameRTS | S | 52 → 51 | 2 / 16 → 1 / 13 |  | 1 | 0 | yes → no |
| b1/VALUERTS_V25.md | B1 sqlalchemy (run in full on v2.5.1) | F / NameRTS | F | 52 → 51 | 0 / 0 |  | 1 | 0 | yes → no |
| b1/VALUERTS_V25.md | B1b (all repositories) | R / NameRTS | R | 263 → 118 | 45 / 1130 → 7 / 13 |  | 39 → 34 | 38 → 33 | yes → no |
| b1/VALUERTS_V25.md | B1b (run in full on v2.5.1) | R / NameRTS | R | — → 11 | — → 0 / 0 |  | 0 | 0 | — |
| b1b/report.md | mwaskom__seaborn | namerts (provisional) | R | 9 / 9 | 0/9 | 0/12 | 0 | 0 | — |
| b1b/report.md | mwaskom__seaborn | namerts (provisional)#2 | R | 21 / 21 | 0/21 | 0/34 | 0 | 0 | — |
| b1b/report.md | pallets__flask | namerts (provisional) | R | 10 / 10 | 0/4 | 0/5 | 0 | 0 | — |
| b1b/report.md | pydata__xarray | namerts (provisional) | R | 34 / 37 | 0/32 | 0/107 | 3 | 3 | no |
| b1b/report.md | pydata__xarray | namerts (provisional)#2 | R | 104 / 107 | 8/101 | 1058/1698 | 3 | 3 | no |
| b1b/report.md | pylint-dev__pylint | namerts (provisional) | R | 11 / 21 | 0/10 | 0/29 | 10 | 9 | no |
| b1b/report.md | pylint-dev__pylint | namerts (provisional)#2 | R | 25 / 40 | 2/22 | 2/51 | 15 | 14 | no |
| b1b/report.md | pytest-dev__pytest | namerts (provisional) | R | 0 / 7 | 0/0 | 0/0 | 0 | 0 | — |
| b1b/report.md | pytest-dev__pytest | namerts (provisional)#2 | R | 0 / 7 | 0/0 | 0/0 | 0 | 0 | — |
| b1b/report.md | sphinx-doc__sphinx | namerts (provisional) | R | 64 / 85 | 7/59 | 13/136 | 21 | 21 | no |
| b1b/report.md | sphinx-doc__sphinx | namerts (provisional)#2 | R | 64 / 85 | 7/59 | 13/136 | 21 | 21 | no |
| b1b/report.md | sympy__sympy | namerts (provisional) | R | — → 11 / 12 | — → 0/11 | — → 0/15 | 0 | 0 | — |
| b1b/report.md | sympy__sympy | namerts (provisional)#2 | R | — → 11 / 12 | — → 0/11 | — → 0/15 | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | pvlib / NameRTS | S | 14 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | pygments / NameRTS | S | 8 | 7 / 8 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | loguru / NameRTS | S | 5 | 1 / 17 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | datasette / NameRTS | S | 6 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | sqlglot / NameRTS | S | 15 | 2 / 2 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | pylint / NameRTS | S | 10 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | seaborn / NameRTS | S | 9 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | sympy / NameRTS | S | 17 | 1 / 1 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | sphinx / NameRTS | S | 16 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | xarray / NameRTS | S | 3 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | dask / NameRTS | S | 6 → 7 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario S | sqlalchemy / NameRTS | S | 4 → 5 | 1 / 13 |  | 1 | 0 | no |
| SCORING_VISIBLE.md | B1 / Scenario S | NameRTS | S | 113 → 115 | 21 / 50 |  | 1 | 0 | no |
| SCORING_VISIBLE.md | B1 / Scenario F | pvlib / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | pygments / NameRTS | F | 2 | 1 / 1 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | loguru / NameRTS | F | 4 | 2 / 31 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | datasette / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | sqlglot / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | pylint / NameRTS | F | 2 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | seaborn / NameRTS | F | 2 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | sympy / NameRTS | F | 7 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | sphinx / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | xarray / NameRTS | F | 1 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | dask / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 / Scenario F | sqlalchemy / NameRTS | F | 0 | 0 / 0 |  | 1 | 0 | no |
| SCORING_VISIBLE.md | B1 / Scenario F | NameRTS | F | 18 | 6 / 35 |  | 1 | 0 | no |
| SCORING_VISIBLE.md | B1 redo / Scenario S | pvlib / NameRTS | S | 14 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | pygments / NameRTS | S | 8 | 7 / 8 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | loguru / NameRTS | S | 5 | 1 / 17 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | datasette / NameRTS | S | 6 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | sqlglot / NameRTS | S | 15 | 2 / 2 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | pylint / NameRTS | S | 10 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | seaborn / NameRTS | S | 9 | 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | sympy / NameRTS | S | — → 17 | — → 1 / 1 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario S | NameRTS | S | 67 → 84 | 16 / 33 → 17 / 34 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | pvlib / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | pygments / NameRTS | F | 2 | 1 / 1 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | loguru / NameRTS | F | 4 | 2 / 31 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | datasette / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | sqlglot / NameRTS | F | 0 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | pylint / NameRTS | F | 2 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | seaborn / NameRTS | F | 2 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | sympy / NameRTS | F | — → 7 | — → 3 / 3 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1 redo / Scenario F | NameRTS | F | 10 → 17 | 3 / 32 → 6 / 35 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1b / Scenario R | mwaskom__seaborn / NameRTS | R | 9 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1b / Scenario R | pydata__xarray / NameRTS | R | 32 | 0 / 0 |  | 3 | 3 | no |
| SCORING_VISIBLE.md | B1b / Scenario R | pylint-dev__pylint / NameRTS | R | 10 | 0 / 0 |  | 10 | 9 | no |
| SCORING_VISIBLE.md | B1b / Scenario R | sphinx-doc__sphinx / NameRTS | R | 59 | 7 / 13 |  | 21 | 21 | no |
| SCORING_VISIBLE.md | B1b / Scenario R | sympy__sympy / NameRTS | R | — → 11 | — → 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1b / Scenario R | NameRTS | R | 110 → 121 | 7 / 13 |  | 34 | 33 | no |
| SCORING_VISIBLE.md | B1b redo / Scenario R | mwaskom__seaborn / NameRTS | R | 21 → 9 | 0 / 0 |  | 0 | 0 | — |
| SCORING_VISIBLE.md | B1b redo / Scenario R | pydata__xarray / NameRTS | R | 101 → 32 | 8 / 1058 → 0 / 0 |  | 3 | 3 | no |
| SCORING_VISIBLE.md | B1b redo / Scenario R | sphinx-doc__sphinx / NameRTS | R | 59 | 7 / 13 |  | 21 | 21 | no |
| SCORING_VISIBLE.md | B1b redo / Scenario R | pylint-dev__pylint / NameRTS | R | 22 → 10 | 2 / 2 → 0 / 0 |  | 15 → 10 | 14 → 9 | no |
| SCORING_VISIBLE.md | B1b redo / Scenario R | NameRTS | R | 207 → 110 | 17 / 1073 → 7 / 13 |  | 39 → 34 | 38 → 33 | no |

## Follow-up 3: the 10,107 entries that could not be re-scored

Check against part 3: 10107 in part 3, 10107 here, 0 differences.

### By benchmark and reason

| Benchmark | Reason | Entries |
|---|---|---|
| B1 | entry from a later re-run whose selection is not stored (ekstap re-run in another mode (b1_tool_rerun.py)) | 30 |
| B1 | entry from a later re-run whose selection is not stored (namerts re-run in another mode (b1_tool_rerun.py)) | 28 |
| B1 | entry from a later re-run whose selection is not stored (rescore_status: rerun static 2026-12-08 (tdad_disk_rerun.py)) | 14 |
| B1 | no stored selection side file (older row) | 7652 |
| B1 | tool not in the side file | 500 |
| B1 v2.5.1 redo | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 505 |
| B1b | entry from a later re-run whose selection is not stored (ekstap re-run: a: failing-to-collect test files left ou) | 28 |
| B1b | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 14 |
| B1b | no stored selection side file (older row) | 633 |
| B1b v2.5.1 redo | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 19 |
| B1b v2.5.1 redo | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 684 |

### By benchmark, project and tool

| Benchmark | Project | ekstap | namerts | proviso | proviso-fallbacks | proviso-files | proviso-nameindex | proviso-nofixattr | proviso-snapshot | proviso-v2.3.2 | run_all | tdad | testmon | traditional | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | datasette | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 |  | 104 | 104 | 104 | 104 | 1248 |
| B1 | loguru | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 1300 |
| B1 | pvlib | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |  | 100 | 100 | 100 | 100 | 1200 |
| B1 | pygments | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 1352 |
| B1 | pylint | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 |  | 100 | 100 | 100 | 100 | 1200 |
| B1 | seaborn |  |  |  | 100 | 100 | 100 | 100 | 100 |  |  |  |  |  | 500 |
| B1 | sphinx |  |  |  |  |  |  |  |  |  |  | 14 |  |  | 14 |
| B1 | sqlalchemy | 30 | 28 |  |  |  |  |  |  |  |  |  |  |  | 58 |
| B1 | sqlglot | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 104 | 1352 |
| B1 v2.5.1 redo | datasette |  |  |  |  |  |  |  |  |  |  | 30 |  |  | 30 |
| B1 v2.5.1 redo | loguru |  |  |  |  |  |  |  |  |  |  | 7 |  |  | 7 |
| B1 v2.5.1 redo | pvlib |  |  |  |  |  |  |  |  |  |  | 10 |  |  | 10 |
| B1 v2.5.1 redo | pygments |  |  |  |  |  |  |  |  |  |  |  | 104 |  | 104 |
| B1 v2.5.1 redo | pylint |  |  |  |  |  |  |  |  |  |  | 26 | 81 |  | 107 |
| B1 v2.5.1 redo | seaborn |  |  |  |  |  |  |  |  |  |  | 26 |  |  | 26 |
| B1 v2.5.1 redo | sqlglot |  |  |  |  |  |  |  |  |  |  | 4 | 104 |  | 108 |
| B1 v2.5.1 redo | sympy | 99 | 14 |  |  |  |  |  |  |  |  |  |  |  | 113 |
| B1b | mwaskom__seaborn | 9 | 9 | 9 |  |  |  |  |  | 9 | 9 | 9 | 9 | 9 | 72 |
| B1b | pydata__xarray | 37 | 34 | 37 |  |  |  |  |  | 7 | 37 | 37 | 37 | 37 | 263 |
| B1b | pylint-dev__pylint | 19 | 9 | 12 |  |  |  |  |  |  | 12 | 12 | 21 | 12 | 97 |
| B1b | pytest-dev__pytest |  |  |  |  |  |  |  |  |  |  |  | 5 |  | 5 |
| B1b | sphinx-doc__sphinx | 52 | 31 | 31 |  |  |  |  |  |  | 31 | 31 | 31 | 31 | 238 |
| B1b v2.5.1 redo | mwaskom__seaborn | 21 | 21 |  |  |  |  |  |  |  |  | 3 |  |  | 45 |
| B1b v2.5.1 redo | pallets__flask | 10 | 10 |  |  |  |  |  |  |  |  |  | 1 |  | 21 |
| B1b v2.5.1 redo | pydata__xarray | 107 | 104 |  |  |  |  |  |  |  |  | 14 | 101 |  | 326 |
| B1b v2.5.1 redo | pylint-dev__pylint | 40 | 25 |  |  |  |  |  |  |  |  | 11 | 23 |  | 99 |
| B1b v2.5.1 redo | pytest-dev__pytest | 7 |  |  |  |  |  |  |  |  |  |  | 6 |  | 13 |
| B1b v2.5.1 redo | sphinx-doc__sphinx | 85 | 64 |  |  |  |  |  |  |  |  | 32 | 18 |  | 199 |

### Counted breaking cases of ValueRTS, testmon and NameRTS (B1, B1b; B1b redo: included instances)

A case here is a scenario-pair (B1: a commit's S or F; B1b: an instance's R). Units: commits (B1) or instances (B1b).

| Benchmark | Tool | Entry | Breaking cases | Re-scorable | Not re-scorable | Units | Units with any not re-scorable |
|---|---|---|---|---|---|---|---|
| B1 | NameRTS | namerts | 133 | 66 | 67 | 123 | 64 |
| B1 | ValueRTS | proviso | 134 | 68 | 66 | 124 | 63 |
| B1 | ValueRTS | proviso-v2.3.2 | 34 | 0 | 34 | 32 | 32 |
| B1 | testmon | testmon | 134 | 68 | 66 | 124 | 63 |
| B1 v2.5.1 redo | NameRTS | namerts | 101 | 99 | 2 | 92 | 2 |
| B1 v2.5.1 redo | ValueRTS | proviso | 101 | 101 | 0 | 92 | 0 |
| B1 v2.5.1 redo | testmon | testmon | 101 | 66 | 35 | 92 | 32 |
| B1b | NameRTS | namerts | 121 | 43 | 78 | 121 | 78 |
| B1b | ValueRTS | proviso | 162 | 78 | 84 | 162 | 84 |
| B1b | ValueRTS | proviso-v2.3.2 | 16 | 0 | 16 | 16 | 16 |
| B1b | testmon | testmon | 160 | 63 | 97 | 160 | 97 |
| B1b v2.5.1 redo | NameRTS | namerts | 110 | 0 | 110 | 110 | 110 |
| B1b v2.5.1 redo | ValueRTS | proviso | 150 | 150 | 0 | 150 | 0 |
| B1b v2.5.1 redo | testmon | testmon | 149 | 76 | 73 | 149 | 73 |

### Counted entries with a miss that could not be re-scored (59)

| Benchmark | Project | Case | Sc. | Tool | Why | Missed (visible / original) | Selection s | Row format | Stored inputs |
|---|---|---|---|---|---|---|---|---|---|
| B1 | pvlib | ae7de9738e97 | S | testmon | no stored selection side file (older row) | 1 / 1 | 1.96 | 23/2.3 | testmondata |
| B1 | pvlib | ae7de9738e97 | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.04 | 23/2.3 | nr-cache |
| B1 | pvlib | c18c79670528 | S | testmon | no stored selection side file (older row) | 1 / 1 | 2.03 | 23/2.3 | testmondata |
| B1 | pvlib | c18c79670528 | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.2 | 23/2.3 | nr-cache |
| B1 | pvlib | 258f78f61c3c | S | testmon | no stored selection side file (older row) | 0 / 1 | 1.75 | 23/2.3 | testmondata |
| B1 | pvlib | 258f78f61c3c | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.08 | 23/2.3 | nr-cache |
| B1 | pygments | 7a45519e886f | S | testmon | no stored selection side file (older row) | 1 / 1 | 1.33 | 23/2.3 | testmondata |
| B1 | pygments | 7a45519e886f | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.71 | 23/2.3 | nr-cache |
| B1 | pygments | 7c1961504980 | S | testmon | no stored selection side file (older row) | 1 / 1 | -0.09 | 23/2.3 | testmondata |
| B1 | pygments | 7c1961504980 | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.73 | 23/2.3 | nr-cache |
| B1 | pygments | 7c1961504980 | F | testmon | no stored selection side file (older row) | 1 / 1 | 2.73 | 23/2.3 | testmondata |
| B1 | pygments | 7c1961504980 | F | namerts | no stored selection side file (older row) | 1 / 1 | -0.35 | 23/2.3 | nr-cache |
| B1 | pygments | dab45b6e440a | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.81 | 23/2.3 | nr-cache |
| B1 | pygments | ba6c1d6d6c15 | S | namerts | no stored selection side file (older row) | 2 / 2 | 2.07 | 23/2.3 | nr-cache |
| B1 | pygments | 4a8a7b2c28b4 | S | testmon | no stored selection side file (older row) | 1 / 1 | 1.07 | 23/2.3 | testmondata |
| B1 | pygments | 4a8a7b2c28b4 | F | testmon | no stored selection side file (older row) | 1 / 1 | 1.51 | 23/2.3 | testmondata |
| B1 | pygments | 6a62df1d1fc7 | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.5 | 23/2.3 | nr-cache |
| B1 | pygments | 9c436b34ccaf | S | testmon | no stored selection side file (older row) | 1 / 1 | -0.95 | 23/2.3 | testmondata |
| B1 | pygments | 9c436b34ccaf | S | namerts | no stored selection side file (older row) | 1 / 1 | 1.54 | 23/2.3 | nr-cache |
| B1 | pygments | c97c0b54f58d | S | namerts | no stored selection side file (older row) | 1 / 1 | 2.13 | 23/2.3 | nr-cache |
| B1 v2.5.1 redo | pygments | 7a45519e886f | S | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 1.33 | 23/2.5.1 | testmondata |
| B1 v2.5.1 redo | pygments | 9c436b34ccaf | S | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | -0.95 | 23/2.5.1 | testmondata |
| B1 v2.5.1 redo | pygments | 7c1961504980 | S | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | -0.09 | 23/2.5.1 | testmondata |
| B1 v2.5.1 redo | pygments | 7c1961504980 | F | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 2.73 | 23/2.5.1 | testmondata |
| B1 v2.5.1 redo | pygments | 4a8a7b2c28b4 | S | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 1.07 | 23/2.5.1 | testmondata |
| B1 v2.5.1 redo | pygments | 4a8a7b2c28b4 | F | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 1.51 | 23/2.5.1 | testmondata |
| B1 | loguru | dcf42d962567 | F | namerts | no stored selection side file (older row) | 1 / 1 | 0.86 | 23/2.3 | nr-cache |
| B1 | loguru | 9311c763bb35 | S | namerts | no stored selection side file (older row) | 17 / 17 | 0.86 | 23/2.3 | nr-cache |
| B1 | loguru | a068c14ba6a5 | F | namerts | no stored selection side file (older row) | 30 / 30 | 0.85 | 23/2.3 | nr-cache |
| B1 | datasette | 25886343588b | S | testmon | no stored selection side file (older row) | 0 / 1 | 4.65 | 23/2.3 | testmondata |
| B1 | sqlglot | cb5d8da1bac8 | S | namerts | no stored selection side file (older row) | 1 / 1 | 5.66 | 23/2.3 | nr-cache |
| B1 | sqlglot | f5dd70bff7eb | S | namerts | no stored selection side file (older row) | 1 / 1 | 6.92 | 23/2.3 | nr-cache |
| B1 | sqlglot | 5cc5ef046e82 | S | testmon | no stored selection side file (older row) | 1 / 1 | 1.04 | 23/2.3 | testmondata |
| B1 v2.5.1 redo | sqlglot | 5cc5ef046e82 | S | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 1.04 | 23/2.5.1 | testmondata |
| B1b | pydata__xarray | pydata__xarray-7105 | R | testmon | no stored selection side file (older row) | 0 / 1 | 7.62 | 23/2.3 | testmondata |
| B1b | pylint-dev__pylint | pylint-dev__pylint-5136 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 1 / 1 | 1.2 | 23/2.3 | testmondata |
| B1b | pylint-dev__pylint | pylint-dev__pylint-4421 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 1 | 1.1 | 23/2.3 | testmondata |
| B1b | pylint-dev__pylint | pylint-dev__pylint-4516 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 1 | 1.1 | 23/2.3 | testmondata |
| B1b | pytest-dev__pytest | pytest-dev__pytest-11148 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 1 / 1 | 2.9 | 23/2.3 | testmondata |
| B1b | pylint-dev__pylint | pylint-dev__pylint-4551 | R | testmon | no stored selection side file (older row) | 0 / 3 | 1.1 | 23/2.3 | testmondata |
| B1b | pylint-dev__pylint | pylint-dev__pylint-4604 | R | testmon | no stored selection side file (older row) | 0 / 1 | 1.1 | 23/2.3 | testmondata |
| B1b | sphinx-doc__sphinx | sphinx-doc__sphinx-9658 | R | namerts | no stored selection side file (older row) | 1 / 1 | None | 23/2.3 | nr-cache |
| B1b | sphinx-doc__sphinx | sphinx-doc__sphinx-10551 | R | namerts | no stored selection side file (older row) | 7 / 7 | 3.95 | 23/2.3 | nr-cache |
| B1b | pylint-dev__pylint | pylint-dev__pylint-8929 | R | testmon | no stored selection side file (older row) | 0 / 2 | 2.39 | 23/2.3 | testmondata |
| B1b | sphinx-doc__sphinx | sphinx-doc__sphinx-9987 | R | namerts | no stored selection side file (older row) | 1 / 1 | 5.98 | 23/2.3 | nr-cache |
| B1b v2.5.1 redo | pydata__xarray | pydata__xarray-7105 | R | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 0 / 1 | 7.62 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-10353 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 3.65 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-10551 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 7 / 7 | 3.95 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | pylint-dev__pylint | pylint-dev__pylint-4421 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 1 | 1.1 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | pylint-dev__pylint | pylint-dev__pylint-4516 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 1 | 1.1 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | pylint-dev__pylint | pylint-dev__pylint-4551 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 3 | 1.1 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | pylint-dev__pylint | pylint-dev__pylint-4604 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 0 / 1 | 1.1 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | pylint-dev__pylint | pylint-dev__pylint-5136 | R | testmon | entry from a later re-run whose selection is not stored (testmon re-run with an adjusted setting) | 1 / 1 | 1.2 | 23/2.5.1 | testmondata |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-11502 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 4.45 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-11503 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 3.81 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-11544 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 3.82 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-9658 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | None | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | sphinx-doc__sphinx | sphinx-doc__sphinx-9987 | R | namerts | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 5.98 | 23/2.5.1 | nr-cache |
| B1b v2.5.1 redo | pytest-dev__pytest | pytest-dev__pytest-11148 | R | testmon | stored numbers kept from the earlier scoring (rescore_status: not re-scored) | 1 / 1 | 2.9 | 23/2.5.1 | testmondata |

Regeneration from stored inputs, without running tests (selection time stored plus 15 s per pair for the checkout):

| Tool | Entries | Inputs kept | Pairs | Selection s (stored, sum) | Estimate s |
|---|---|---|---|---|---|
| testmon | 33 | 33 | 29 | 58 | 493 |
| NameRTS | 26 | 26 | 25 | 66 | 441 |


## Decisions, 2026-12-17 (second follow-up)

1. **Regeneration of not-re-scorable selections: go.** Same tool version and the stored maps or data of the original
   run; stored rows are not replaced. Targets fixed before any run in `audit/regen_sample.json` (bb1c1e7f, script
   `audit_regen_sample.py` 5c6f3bce): the 59 counted entries with a miss, and 200 drawn without a miss (seed 20261217,
   strata by benchmark and tool in proportion, pool 669; same scope as the 59: ValueRTS, testmon and NameRTS on
   breaking scenario-pairs of B1, B1 redo, B1b and the B1b redo's included instances). Every target's stored input
   (covmap.json, testmondata, nr-cache) was found on disk (check 2026-12-17). Re-scored with audit_rescore.py's rules.
   **Rule (user):** any disagreement with the stored verdict: stop and tell the user; nothing is corrected without the
   user's go. A row that cannot be regenerated is listed with its reason. Runs after the fix-round queues.
2. **Part 2: go** on the 76-case plan as recorded (`audit/sample_plan.json` a82f39b1), after Tracks E and F, its runner
   committed before it runs; every rerun stores its selections.
3. Tables pasted to the user from `audit/followup_tables.md` and `audit/unscored.json` (5287b103, with and without a
   miss per benchmark, project and tool).
4. NameRTS isolation: summary and full-rerun plan sent to the user; the user decides.
5. Pair 9f2d9046a29c (dask, NameRTS, stored one-process run): a harness validity check only, nothing about ValueRTS
   chosen or changed. All counted entries with 0 selected and a clean exit: `audit/zero_selections.json` (aafee63f,
   script `audit_zero_selections.py` f41deda8; held-out left out).

## testmon package lists (user, 2026-12-17, decisions 1 and the follow-up on the 16 rows)

**Check** (audit_testmon_env.py 0b91edc4, results/audit/testmon_env.json b1f317a3): every stored testmon row, its
database's package list against the environment when its selection ran (testmon's own function in the row's
interpreter; the row's environment hash, else install times). Counted rows: B1 1,216, held-out 600, B1 redo 523,
B1b redo 138 the same; B1b 10 and B3 6 differ, all in the project's own version entry. pygments and sqlglot: the
stored rows are the same exactly (their hash equals the venv without httpx 0.29 and httpcore 1.0, installed 2026-11-28
01:54, after their selections on 11-27); only later reruns, none counted, saw the changed list. No other tool (NameRTS,
EkstaP, TDAD, ValueRTS) stores or compares a package list; ValueRTS leaves out files under site-packages.

**B1b pytest 8428, 11143, 11148, 11160, 11217: closed.** The counted testmon entries are the 2026-12-05 re-record's
(testmon_pytest_rerecord.py): each live row carries `testmon_rescored` and the original rows (every test selected) are
in b1b/superseded.jsonl; the redo rows keep the same numbers. Each re-recorded database (`testmondata.rerecorded`)
holds exactly the row's pytest version (e.g. 8428: `pytest 8.0.dev6+g4888491e8` = installed `8.0.0.dev6+g4888491e8`).
The check read the original `testmondata` beside it. Correction to the check's note: for these five the reference is
the re-recorded database, and they are the same.

**B1b xarray 4879, 7147, 7203, 7347, 7400: closed, stale metadata.** The row's version label (`env_deps.excluded`)
was backfilled on 2026-11-28 by b1b_env_deps_rows.py from the environment as it was then ("backfilled" note in each
row), not read at the run. The runs imported each row's own checkout: the harness puts the tree on PYTHONPATH ahead of
site-packages (pipeline.env; the editable finder is appended after it); ValueRTS's map records xarray only by
tree-relative paths (0 absolute xarray paths in each map, while other libraries appear as absolute site-packages
paths, e.g. dateutil); testmon's database tracks xarray/core/*.py by tree-relative path (testmon tracks only files
under its root); NameRTS's and EkstaP's caches have no site-packages xarray. The reference failing tests match the
instance: every FAIL_TO_PASS test fails at R and is resolved (1/1 for four, 16/16 for 7400), none fails at the fixed
version. testmon selected 90 to 4,319 of about 11,800 tests, so its package check did not fire. What changed the
environment: each B1b instance installs its own fixed tree (editable) into the shared SWE environment; the label read
on 11-28 was the install current then (another instance's); which instance is not recorded. Both environments now
point at B3's tree w1 (installed 2026-12-07).

**B3 xarray-6744, 4 cases: rerun queued.** Stored log: testmon's status message for these cases is empty
("testmon: "), so the stored data does not show whether the package check fired. The selections fit it: the case at
04:05 selected 26 tests; the four from 04:22 on selected every test (11,666 of 11,666), with the database recorded at
03:44 under another xarray install (+gc6b7fc454 against +g416eccfb5). So the environment changed between 04:05 and
04:22; by what is not established (B3 held the environment's lock).

**B3 sphinx-9602 and sphinx-10757: rerun queued.** Counted for testmon today as caught: the patch breaks the session
(collect_failure "session"), testmon's selection run crashed on that collection error (`run_shows_error`), and B3's
session rule counts a run that shows the error as catching it (all broken selected), with no cost figures. The
database is from 2026-12-07, the rows from the 12-14 rerun (Sphinx's dev version carries the install date).

**Rerun** (b3_testmon_rerun.py 6870973a, lanes/b3tm_after.sh ea489f07, tmux b3tm): after Track C's end and the main
rerun lock; each instance's SWE environment copied under its lock, the copy alone installed into; database recorded
and selection made in the copy, package check before selecting; ground truth, universe and times the stored row's.
Both rows kept: the old one in b3/superseded.jsonl, the new one counted (`testmon_rescored`).

**Guard** (pipeline.py 22a1eea7): testmon_select runs testmon's own package-list function in the selection's
environment first and compares it with the database's; the result goes into the row with testmon's status, and a
mismatch is an error "testmon not valid: package list differs from its database" instead of a selection.

## Decisions, 2026-12-17 (third message): regeneration

- Testmon entries recorded before the venv change: regenerated with a copy of the venv without httpx and httpcore,
  for the runner only; each database's list is confirmed equal with testmon's own function first, else the entry is
  listed as not regenerable with the reason.
- B1b testmon: on a copy of the SWE environment with the instance installed there; no live environment changes.
- B1b NameRTS crash: one instance diagnosed on a copy after the fix-round queues; full error text stored from now on.
- **The 72 entries the redo reproduced exactly count as checked** (results/audit/regen_prior.json: 31 with a miss,
  41 without).
- **The 60 ValueRTS v2.3 entries of the sample are dropped from the targets: "not checked, version not used in the
  paper".**
- ValueRTS v2.5.1, all 295 entries (results/audit/regen_v251.json), on the side slice after the fix-round queues; the
  57 whose map must be recorded again are marked separately (a fresh run, not a replay).

## Decisions, 2026-12-18: the pylint figure, B3 map commits, near-threshold rows

### Pylint figure: corrected as a re-score only

- **Cause.** The B1 pylint v2.5.1 redo rows took their map from the v2.5 redo (recorded in `trees/vo-v2.5`). The
  redo's rename covered only its own trees, so tests whose ids hold a tree path (`test_crash[...]`,
  `test_update_of_functional_output[...]`, `test_stdin[...]`) were counted as missing from the map and as selected.
- **Symmetry check** (`treepath_tools.py`, `audit/treepath_tools.md`):
  - ValueRTS and traditional are affected: both select from that map.
  - testmon is not: its redo ids (`vo-v2.5.1`) are renamed before the cut, and the 50 plain-run databases name the
    universe's tree.
  - NameRTS, EkstaP and TDAD select no tree-path id.
  - B1b and B3 pylint rows: no mismatched entry is counted.
- **Re-score** (`pylint_rescore.py`):
  - Run in the regen root (src proviso-v2.5.1) with the wider rename (every `<work>/<project>/trees/vo*` path to the
    plain run's tree).
  - ValueRTS's selection is read from the stored selections file; nothing is selected again. Each pair uses its own
    stored map.
  - Check (`audit/pylint_rescore.json`): 50 rows, 200 entries, 122 changed (78 ValueRTS, 44 traditional), 0 stops.
    Missed and visible misses are equal on every entry. Every difference equals the tree-path tests now found in the
    map, apart from those in a test file the scenario edits, which are selected under both scorings.
- **Rows.** 39 rows moved to `b1/pylint/valuerts-v2.5.1/superseded.jsonl` (kept). The re-scored rows are the counted
  ones in `rows.jsonl`, marked `rescored_20261218`.
- **Before → after** (`audit/pylint_rescore_ba.md`, per scenario entry, share of test time):

| Set | Tool | Mean | Median | With a visible miss |
|---|---|---|---|---|
| B1 pylint (100) | ValueRTS | 41.829 → 41.349 | 32.525 → 31.945 | 0 → 0 |
| B1 pylint (100) | traditional | 66.364 → 66.054 | 100 → 100 | 0 → 0 |
| All B1 v2.5.1 (1,216) | ValueRTS | 35.767 → 35.728 | 18.225 → 18.225 | 3 → 3 |
| All B1 v2.5.1 (1,216) | traditional | 74.688 → 74.662 | 100 → 100 | 0 → 0 |

- **Reports.** The re-score's effect on each report is in `audit/rescore_reports_effect.txt`.
  - Changed by it: `b1/VALUERTS_V25.md` (pylint S and F rows), `stats/STATS.md` and `stats.json`, and
    `b1/IMPORT_TIME_SPLIT.md` and its json.
  - Not changed by it: COMMON_SET, SCORING_VISIBLE, ABLATION_V251, `audit/part1.json`.
  - **Not regenerated yet.** Regenerating them also brings in data written after they were last written: B1b sympy's
    24 rows (including the 3 disk-freeze rows pending their rerun), NameRTS pylint figures, and a B1b
    ValueRTS-vs-NameRTS Holm p of 0.0303 (was 0.1172). That waits for the user.

### Maps recorded at another commit

- **B3** (`audit/b3_mapcommit.md`): 13 instances, 31 rows (23 counted). Each pair of commits has the same parent and
  differs only in `.dc-engine/` cache files, so none is excluded.
- **Track C's 6 sample rows at the map's own commit:**
  - 22456 and 22714 are identical to the stored v2.5.1 selection.
  - 21379 (1 stored-only test), 22402 (1 stored-only, 4 new-only) and 24562 (1 stored-only, 8 new-only) still differ,
    with visible misses equal. 24661 is still running.
  - **Stopped for the user** (their rule). The all-31 phase was not started.
  - Likely cause: the instance maps were recorded again on 12-14/15, so the map now on disk is not the one these rows
    were selected with.
- **B1, B1b, held-out** (`audit/mapcommit_scan.md`):
  - B1 (608 rows) and held-out (300): each map is at the pair's parent.
  - B1b (294): each map is at the instance's own "fixed version with its tests" commit, and older than its row.
  - 0 stored entries carry the not-in-history reason.
- **Refusal.** Track E (`v26_rerun.py`) and the regeneration runner mark an entry whose map's commit is "not in the
  current history" as not valid; it is not counted as a full-suite selection. The Part 2 runner gets the same refusal
  when it is written.

### Near-threshold figures (the 90% shortcut, ValueRTS v2.5.1; `audit/share_scan.md`, `audit/share_check.json`)

- 1,599 rows; the figure computed for 1,533; 45 within 2 points of 90% (17 below, 28 at or above):
  - B1 24: datasette 10, pylint 8, xarray 4, seaborn 2.
  - B1b 10: pylint 5, sphinx 3, seaborn 1, xarray 1.
  - B3 11: sphinx 5, xarray 3, sympy 2, pylint 1.
- The recomputed figure agrees with the stored entry on every row except B1b pylint-4492 (explained, closed).
- Gaps, filled when the main slice is free: B1 sqlalchemy (stopped at the 2 GB cap) and B1b sympy (6 of 24).

### B3 rows on a re-recorded instance map: not comparable (user, 2026-12-18, second answer)

- 31 stored B3 rows (13 sympy, sphinx and xarray instances) were selected with an instance map that was recorded again on 12-14/15. The map's commit and the row's commit differ only in tool cache files (results/audit/b3_mapcommit.md).
- 24 of the 31 have a stored ValueRTS selection. The other 7 were not reproduced, so they have no selection to compare.
- Track C selects them at the re-recorded map's own commit: the 6 sample rows in its own folder, the other 18 in `v26eval_mapcommit` (lanes/b3_mapcommit_rest.sh).
- Labelling in the identity section: "not comparable: the stored row's own map no longer exists (instance map re-recorded 12-14/15)". They are neither matched nor failed. The identity count is over the comparable rows, with the non-comparable count beside it and each row's selection difference listed (results/audit/b3_mapcommit_identity.md).
- They stay in the gate's cost and benefit figures, flagged ‡, because each configuration is compared with off on the same map.
- Stop rule for these rows: a verdict change (complete against incomplete, visible rule), or a selected difference above 1% of the universe. Smaller differences are listed.
- Track E keeps every row's every-switch-off entry beside it (`rerun_off_entry`) and marks these rows `map_rerecorded`. V26_RESULTS.md lists each one with the stored v2.5.1 entry, off on the same map, and v2.6.0, flagged ‡, and keeps them out of its check.
- Two recordings of the same sympy source (commits that differ only in `.dc-engine/` tool files) gave maps that differ slightly. At the map's own commit, 4 of the 6 sample rows still select 1 to 8 tests differently from the stored row, and none changes its verdict.
- In the two rows looked at, the difference is in the functions recorded per test, not in its fixtures. (The map stores functions, classes and fixtures per test; it has no list of files read.)
  - 21379 (amazon-q): `test_demidovich::test_limits_simple_4aa`, selected before, has none of the 5 functions the patch edits in its new record (582 functions, 5 standard fixtures, none in an edited file).
  - 22402 (OpenHands): the 4 tests now selected (`test_assumptions::test_issue_6631`, `test_elliptic_integrals::test_F`, `test_operator::test_operator_inv`, `test_operator::test_unitary`) record `arg.eval` in complexes.py, which the patch edits. `test_complexes::test_transpose`, selected before, no longer records an edited function.
  - The old maps no longer exist, so their records cannot be read.
  - Likely cause, not confirmed: sympy's result caches (`cacheit`), which make whether a function runs depend on what ran before it in the same process.

### Reports regenerated with all current data (user, 2026-12-18)

- Generators as in lanes/rescore_reports.sh, run on the side slice. Every changed file's old version is kept beside it, dated.
- The three disk-freeze B1b sympy instances (20428, 23117, 24152) are named as pending their rerun. Until the rerun lands, the rule of 2026-12-17 applies: the timed-out tool's entry is an error and left out, the other selections are counted as stored, and their timings are in no time figure.
- The reports are regenerated again when the reruns land.
