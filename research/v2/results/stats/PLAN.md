# Statistics plan (fixed before any number is computed)

Written 2026-12-17 (user's request of 2026-12-17), before any of the analyses below was run. Stored data only: no tool
run, no test run, no row changed. Side slice (CPU 5, idle, MemoryMax 2G), giving way to any fix-round job. The same
scripts run unchanged on v2.5.1 now, on v2.6.0 after Track E, and again when the NameRTS and testmon reruns land.
Anything computed that is not listed here is labelled **exploratory**. Section 1 is the request as written; section 2 fixes
how each item is computed from the stored rows; section 3 lists what cannot be done exactly as written, for the user's
decision before anything runs.

## 1. The analyses, as written

### PART A. Statistics on the headline comparisons

Comparisons (each on the cases where both tools have a counted row, with that n stated):
  ValueRTS vs testmon, ValueRTS vs NameRTS, ValueRTS vs EkstaP, ValueRTS vs the traditional rule
  on B1 (breaking pairs, scenario S), B1b, B3, and held-out (cost only, since there are no misses).

A1. Safety (a case is complete or not, visible rule; original rule beside it):
  - the 2x2 table of concordant and discordant cases;
  - McNemar's exact test, two-sided;
  - each tool's proportion complete with a Wilson 95% interval;
  - the difference in proportions with a 95% interval from a cluster bootstrap (10,000 resamples, seed 20261217):
    resample projects for B1, instances for B1b, and SWE-bench instances for B3, because several B3 cases share one
    instance;
  - for B3, the same per project.

A2. Cost (share of test time, and end-to-end share where it exists):
  - median and mean per tool on the paired cases;
  - Wilcoxon signed-rank test, two-sided;
  - the median paired difference with a 95% bootstrap interval, using the same clustering as A1;
  - an effect size: matched-pairs rank-biserial correlation;
  - counts of cases where ValueRTS is lower, equal, higher;
  - the same per project, without tests, as a table.

A3. Multiple comparisons: Holm correction over all the tests in A1 and A2 together. Report raw and corrected p-values.
No test outside the plan is added afterwards; anything extra is labelled exploratory.

A4. Sensitivity, same tests: order-dependent tests excluded; B3 with whole-suite-breaking cases excluded; held-out with
and without release-merge pairs and with and without fsspec.

### PART B. Traditional test-selection metrics, regenerated

Replace the old 5-project classic.md (keep the old file with a date suffix) with one on the final rows, for every tool
and every project in B1 and held-out, plus B1b where it applies. State each definition in the header.
  - Safety violations: changed pairs where a failing test is not selected, out of pairs with a failing test, and out of
    all changed pairs.
  - SafeR as NameRTS defines it, and the strict execution-based reference, as in the old file. Say which reference each
    uses.
  - Test selection ratio: selected tests over all tests, mean and median per project and overall.
  - Test time ratio: time of the selected tests over the full suite.
  - End-to-end time ratio: selection time plus selected-test time over the full run, where measured; say which rows are
    provisional.
  - One summary table across projects and one per project.
Non-breaking pairs are included in the cost metrics. Note which NameRTS rows are one process and which will be replaced
by the isolation rerun.

### PART C. Setup and teardown time

Check whether the stored rows hold per-test setup and teardown durations as well as the call phase. If yes: recompute
the share of test time with all three phases for every tool on B1, B1b, held-out and B3, and show it beside the
call-only figure, with the largest changes listed. If no: say exactly what is stored and what it would take to get them.

Output: results/stats/STATS.md, results/classic.md, results/stats/PHASES.md, the scripts and a JSON of every number.

## 2. How each item is computed (fixed here)

**Rows (v2.5.1).** The counted rows, the last row per id, as the reports count them:
- B1: for datasette, loguru, pvlib, pygments, pylint, seaborn, sqlglot and sympy, the v2.5.1 redo rows
  (`b1/<project>/valuerts-v2.5.1/rows.jsonl`). In these rows, ValueRTS is redone at v2.5.1 and the other tools are
  re-scored on the plain-run universe. For dask, sphinx, sqlalchemy and xarray, the main rows (written by
  proviso-v2.5.1).
- B1b: the v2.5.1 redo rows (`b1b/valuerts-v2.5.1/rows.jsonl`), counted instances only.
- B3: `b3/rows.w*.jsonl`, status ok and `inclusion.included`.
- Held-out: `heldout/b1/<project>/rows.w*.jsonl` for boto3, fsspec, networkx, packaging, s3transfer and urllib3.

For v2.6.0 the same scripts read the v2.6.0 rows; the selection is a script argument.

**Cases.**
- B1: breaking pairs, scenario S. A pair is breaking when S has a confirmed failure (`S.failing` non-empty).
- B1b: scenario R.
- B3: scenario A.
- Held-out: every pair, scenario S (cost only).
- A tool's case counts only where its entry is not an error and is not marked not counted.
- Each comparison's n is the cases where both tools count.

**Tools.** ValueRTS = `proviso`; testmon = `testmon`; NameRTS = `namerts`; EkstaP = `ekstap`; the traditional rule =
`traditional`.

**Complete.**
- Visible rule: `missed_visible` is empty.
- Original rule (beside): `missed` is empty.
- Both rules get every A1 statistic. The Holm family (A3) holds the visible-rule tests. The original-rule tests are
  reported beside them, with their own Holm correction in a separate family.

**McNemar exact.**
- Two-sided exact binomial test on the discordant pairs b and c: p = min(1, 2 · P(X ≤ min(b, c))), X ~ Bin(b + c, 1/2).
- p = 1 when b + c = 0.

**Wilson 95%.** The score interval with z = 1.959964.

**Cluster bootstrap.**
- 10,000 resamples, seed 20261217 (`random.Random(20261217)`), one generator per statistic, reseeded for each.
- Clusters are drawn with replacement, as many as there are, and all of a drawn cluster's cases are kept.
- Clusters: B1 by project; B1b by instance; B3 by SWE-bench instance; held-out (A2 only) by project.
- The interval is the percentile interval (2.5th and 97.5th percentiles).

**Cost.**
- Share of test time = the tool's `time_share` (selected tests' call-phase time over the universe's).
- End-to-end share = (selection_s + test_s) / universe_s, as END_TO_END.md defines it, where the row has the selection
  time.
- For ValueRTS, the end-to-end share uses the "cold incl. base" variant (the per-base part counted). "Warm" and "cold
  per change" are given beside it as descriptive figures, without tests.

**Wilcoxon signed-rank (two-sided).**
- Differences d = ValueRTS − other. Zeros are dropped (Wilcoxon's rule) and tied |d| get average ranks.
- Exact null distribution when n ≤ 50 and there are no ties. Otherwise the normal approximation with the tie-corrected
  variance and no continuity correction.
- These are scipy.stats.wilcoxon's defaults, written out in pure Python (see 3.1).

**Rank-biserial (matched pairs).** r = (W+ − W−) / (W+ + W−), on the same ranks (zeros dropped).

**Median paired difference.** The median of d, with the cluster-bootstrap percentile interval.

**Holm.**
- One family: every A1 McNemar test (visible rule) and every A2 Wilcoxon test.
- In A1 that is the four comparisons on each of B1, B1b and B3, plus B3 per project.
- In A2 that is the four comparisons × {time share, end-to-end share} on each of B1, B1b, B3 and held-out.
- A test that cannot be computed (n = 0 or no discordant pairs) is reported as "not testable" and left out of the
  family. The family's size is stated.

**A4 sensitivity** (same tests, reported apart, not in the A3 family, with their own Holm correction):
- (i) Order-dependent tests excluded: the tests in `results/order_dependent.json` (B1 sphinx 5 pairs, B3 1 case) are
  removed from the case's failures and from every tool's missed lists. A case left with no failure leaves the safety
  comparisons.
- (ii) B3 without whole-suite-breaking cases (definition: see 3.3).
- (iii) Held-out without release-merge pairs (definition: see 3.4).
- (iv) Held-out without fsspec.
- (v) Held-out without both.

**Part B definitions.**
- Safety violation: a breaking pair-scenario where a confirmed failing test is not selected (visible rule; original
  rule beside it).
  - Counted per scenario: S, and F beside it.
  - Given out of pair-scenarios with a failing test, and out of all changed pair-scenarios.
- SafeR (NameRTS): the tests that ran a modified function (`skipped_func`: changes skipping such a test, tests skipped,
  test files skipped).
- Strict execution-based reference: the tests that executed changed code, import time included (`skipped_exec`), as in
  the old file.
- Test selection ratio: `selected` / universe, given as mean and median per project and overall.
- Test time ratio: `time_share`.
- End-to-end ratio: as in A2.
  - A row is provisional where it is marked timing-unusable (`timing_unusable`, `timing_note_beside`, the disk freeze or
    memory pressure).
  - For NameRTS, a row is provisional where it is one process.
- Every pair is included in the cost metrics, the non-breaking ones too.
- NameRTS rows are marked one process, or isolation rerun queued (nriso_full.sh): B1 the seven projects (and xarray if
  it fits); B1b seaborn, sphinx and flask; B3 sphinx, seaborn and flask.
- Held-out NameRTS rows are all one process; their rerun waits for the user.

**Part C.** The stored data is read to answer the question as written. The plugin (`plug/outcomes.py`) and every row's
universe times are checked.

**Outputs.**
- Scripts: `research/v2/stats_ab.py` (A and B) and `research/v2/phases.py` (C).
- JSON: `results/stats/stats.json`, `results/stats/classic.json`, `results/stats/phases.json`.
- Old classic.md is kept as `results/classic.2026-11-27.md`.

## 3. Not doable exactly as written, or needing a choice (the user decides before anything runs)

**3.1 Statistics library.**
- No Python environment on the machine has scipy.
- Installing it into any existing environment is an environment change, and a new venv needs a download.
- Proposed: the tests above written out in pure Python (exact binomial, exact or normal Wilcoxon), checked against
  textbook values in a self-test.
- Alternative: a new, separate venv with scipy, used only for these scripts. That needs a download.

**3.2 Which cases A2 uses on B1.**
- "Each on the cases where both tools have a counted row" with "on B1 (breaking pairs, scenario S)" reads as A2 on B1
  using the breaking pairs only: 116 of the 608 pairs.
- Part B includes non-breaking pairs in cost.
- Proposed: A2 on B1 as written (breaking pairs, S); every pair (S) beside it as exploratory, without tests.

**3.3 "Whole-suite-breaking" B3 cases.** The rows have no such marker.
- Proposed definition: the agent's patch makes at least 90% of the universe's tests fail (`A.failing` / universe ≥ 0.9).
  On the stored rows, 40 of 443 ok cases pass that line.
- Alternative: a collection error that stops the whole session.

**3.4 Release-merge pairs in held-out.**
- The rows carry `merge` (true: boto3 48 of 50, s3transfer 34 of 50; others 0).
- The commit subject is stored only for boto3 and networkx (`heldout/commit_changes.json`).
- Proposed: a pair is a release merge when `merge` is true and its commit subject (read with `git log` in the project's
  clone, read only) names a release branch or tag.
- Alternative: every `merge: true` pair.

**3.5 Held-out clustering in A2.** A1 names no held-out clustering. Proposed: by project (6 clusters), as for B1.

**3.6 Few clusters.**
- B1 has 12 projects, and held-out has 6.
- A percentile cluster bootstrap with 6 to 12 clusters gives intervals that tend to be too narrow. This is stated beside
  each such interval.
- The computation is as written.

**3.7 Part C.**
- The stored rows do not hold set-up or teardown durations. `plug/outcomes.py` keeps the call phase per test, and adds a
  set-up or teardown duration only when that phase fails.
- So the "if no" branch applies, and PHASES.md says what is stored and what it would take to get them.
- Getting them needs test runs (the plain runs again with the plugin recording all three phases), which this task
  excludes.

## 4. Amendments, 2026-12-17 (user's answers; recorded before any number was computed)

**3.1 Library.**
- The scripts run in a new, separate environment with scipy and numpy (`~/proviso-work/venv-stats`), used for these
  scripts only. No existing environment is touched.
- STATS.md records the exact versions.
- If policy refuses the download, nothing works around it. The scripts fall back to plain Python, checked against
  published worked examples, and the report says so.

**3.2 Cost cases (user's correction).**
- On B1 and held-out, the A2 cost tests use all changed pairs in scenario S, not only the breaking pairs.
- Breaking pairs only is shown beside as a secondary figure, with its own test in the sensitivity family.
- The A1 safety tests stay on the breaking pairs (B1).
- On B1b and B3 every counted case is a breaking case, so both figures are the same there.

**3.3 Whole-suite-breaking B3 cases.**
- The B3 report's own definition: a case whose whole session fails to collect after the patch (a collection error that
  stops the session). Rows carry it as `collect_failure == "session"`; it is the report's "Counted cases, without
  session-level collection failures".
- The count is stated in STATS.md.
- The 90%-of-tests-fail version is given beside it as exploratory, without tests.

**3.4 Release-merge pairs (held-out).**
- The held-out report (HELDOUT_REPORT.md) states no definition; it lists the merge commits by subject only. So the
  proposal is used, and stated in the STATS.md header:
  - a pair is a release merge when the row's `merge` is true and the commit's subject (`git log -1 --format=%s`, read in
    the project's clone) names a release branch or tag, matching `release` case-insensitively.

**3.5 Held-out clustering.** By project, as agreed.

**3.6 Few clusters, and one secondary analysis.**
- Agreed: the few-clusters note stands beside each interval.
- Added, for B1 and held-out cost (time share and end-to-end share):
  - each tool's median per project;
  - ValueRTS against each other tool across projects, by the Wilcoxon signed-rank test (12 and 6 projects);
  - reported in the sensitivity family.

**3.7 Phases.**
- PHASES.md says that Part C is "no" from stored data, and what is stored.
- Separately, for the audit's Part 2 fresh runs (76 cases): the harness stores pytest's own set-up, call and teardown
  durations for every test of the plain runs, without changing how the runs behave.
  - This is a separate observing plugin, enabled only when the Part 2 runner sets `PROVISO_PHASES=1`.
  - The share of test time with all three phases is reported on those cases beside the call-only figure.
  - Harness only, no tool code.

**Rows.**
- The v2.5.1 rows of section 2 are agreed, provided they are the same set the benchmark reports use.
- STATS.md says so explicitly and lists any difference.

**Holm families.** As described: main (visible rule); original rule apart; sensitivity apart.

## 5. Exploratory X4: the import-time split (user, 2026-12-18; fixed before anything was computed)

Exploratory, outside every Holm family, raw p only. Stored data only, side slice. Script `research/v2/stats_import.py`,
committed after this section and before any number; data `results/stats/explore_import.json`; text in STATS.md between
`<!-- X4 import-time -->` and `<!-- /X4 -->`, after the exploratory follow-ups (when both are regenerated,
`stats_explore.py write` runs first, then `stats_import.py write`).

**Cases.** As section 2 (`stats_ab.load`, v2.5.1 rows): B1 breaking pairs in scenario S (116), B1b scenario R (177),
B3 counted cases, scenario A (322). Complete: visible rule (main); the original rule beside it. A tool counts on a case
where `stats_ab.value` gives it a result, as in A1.

**Import-time definition.** The existing one, unchanged: `results/b1/IMPORT_TIME_RULE.md` (f2fa346), as
`import_split.classify` implements it (cadef19e, B3 scoring d43f9021). Syntax trees of both sides, docstrings and
formatting ignored. Import-time code: module-level statements, class bodies outside methods, the decorators, argument
names, annotations and defaults of every `def`, the decorators, bases and keywords of every `class`, and added or removed
`def`s, classes and files. A function body is not import-time code.
- **Import-time subset**: class "import-time only" or "both" (a change with both kinds counts as import-time).
- **The rest**: "function body only", "docstring/formatting only", "no package source file".
- **Undecided** (a package file that does not parse on one side, or a missing object): in neither subset, counted and
  listed.
- The change is the rule's: B1 the pair P..C; B1b the reversed reference fix; B3 the agent's patch as B3 applies it
  (reference test files dropped, SWE-bench install-step edits removed), applied forward to the base commit.
  `import_split.b3_changes` reads the patch mechanically; no case is classified by hand.

**Tables (items 1 and 2).** For each benchmark and subset, and for B3 also per project:
- each of ValueRTS, testmon, NameRTS, EkstaP and the traditional rule: complete k of n (n = the cases where the tool
  counts), with the Wilson 95% interval (section 2);
- McNemar's exact test, two-sided (section 2), ValueRTS against testmon and ValueRTS against NameRTS, on the cases where
  both count: n, both complete, ValueRTS only, the other only, neither, p.
No bootstrap and no Holm correction.

**Causes (item 3, B3 only).** Every case incomplete under the visible rule, for ValueRTS and for testmon, gets one cause
and one subset. Sources (stored diagnoses, read only):
- `results/fix_estimate/sympy_diag.json` (FIX_ESTIMATE.md 1a and 1c): sympy, testmon and ValueRTS, per-test causes;
- `results/b3/testmon_why.json` (TESTMON_WHY.md): sphinx, ValueRTS, per-case cause counts.

Labels mapped to the named causes:

| Tool | Cause | Stored label(s) |
|---|---|---|
| testmon | cache | "not linked: an earlier test of the same file ran the changed code in the recording (cache)" |
| testmon | no record | "not linked: no test of its file ran the changed code before it" (no record holds the changed block) |
| testmon | test_files | "not linked: the test reads source files as text and runs none of their code" |
| testmon | file-level ids | "no record for the test in testmon's database" (FIX_ESTIMATE 1c's file-level-id row) |
| ValueRTS | shared build | "shared build, marked" + "shared build, unmarked" |
| ValueRTS | per-file cache | both "cache: an earlier test of the same file ran the changed function …" labels |
| ValueRTS | cross-file state, name lookup | as stored (sphinx) |
| ValueRTS | file-level id | "test file fails to import or collect (a file-level id)" |
| ValueRTS | not linked | both "not linked; no earlier test of its file ran the changed function …" labels |
| ValueRTS | not traced | "its own record has a changed function" |

- **One cause per case**: the cause holding the most of the case's missed tests. Ties go to the earlier cause in this
  order: testmon: file-level ids, no record, cache, test_files; ValueRTS: shared build, per-file cache, name lookup,
  cross-file state, file-level id, not linked, not traced. A case with more than one cause is flagged "mixed", with all
  its counts.
- An incomplete case with no stored diagnosis is **not diagnosed** (listed with its project). A diagnosed case that is
  complete under the current rows is listed apart and not counted.
- Output: cause × subset (import-time, rest, undecided) per tool, and one line per case.

**Share of the advantage (item 4).** Per benchmark, on the cases where ValueRTS and testmon both count:
- net advantage of a set of cases = (ValueRTS complete and testmon not) − (testmon complete and ValueRTS not);
- share in the import-time subset = net(import-time) / net(import-time + rest).
Undecided cases are left out and their discordant counts given beside. Where the total net is zero or negative, or the
two subsets' nets have opposite signs (a share outside 0–100%), no share is given: the counts are reported instead.

## 6. Exploratory X5 to X9 (user, 2026-12-18): exploratory, decided after the main results were seen

**Exploratory, decided after the main results were seen.** Fixed here and committed before any number is computed.
Outside every Holm family; raw p-values only, no correction.
- Stored data only: no tool or test is run.
- Side slice: CPU 5, SCHED_IDLE, nice 19, idle IO, MemoryMax 2G. It gives way to any fix-round job: it starts only with MemAvailable ≥ 8 GB and never while a main-slice fix-round unit is starting.
- Script `research/v2/stats_x59.py`, committed after this section and before any number. Data: `results/stats/explore_x59.json`.
- Text goes in STATS.md between `<!-- X5-X9 -->` and `<!-- /X5-X9 -->`, after X4.
- Held-out is reported like the rest; nothing about the tool is chosen because of it.

**Cases and tools, common to every part.**
- Rows: the v2.5.1 rows as `stats_ab.load` reads them (section 2):
  - B1 scenario S, every pair (608), and its breaking pairs (S has a failing test);
  - B1b scenario R, the instances counted by the inclusion rule. The three disk-freeze sympy instances follow the rule of 2026-12-17: a timed-out tool's entry is not counted, the others are, and their timings are in no time figure;
  - B3 counted cases, scenario A;
  - held-out scenario S, every pair (300), and its breaking pairs.
- Tools: ValueRTS (`proviso`), testmon, NameRTS, EkstaP, the traditional rule and TDAD. A tool counts on a case where `stats_ab.value` gives it an entry, as in A1.
- Failing tests: the benchmark's own reference set of newly failing tests (`failing` of the scenario), as the reports use. Tests already failing at the base are not in it.

**X5. Detection (Part 1).**
- On every breaking case of B1 (S), B1b, B3 and held-out, per tool:
  - **detected** = at least one failing test is caught by the tool's selection, i.e. fewer missed than failing;
  - **undetected** = none is caught;
  - **complete** = none is missed (as A1).
- Visible rule (`missed_visible`; an entry without it is scored by `missed`) is the main one; the original rule (`missed`) is beside it.
- B3 uses its stored per-tool summary: `any_broken_selected` under the visible view (`b3._vis_view`) and under the original summary, and session-level cases as B3 scores them.
- Counts with Wilson 95% intervals (section 2), per benchmark; B3 also per project.
- McNemar's exact test, two-sided (section 2), on detection: ValueRTS against testmon and against NameRTS, on the cases where both count. Reported as n, both detect, ValueRTS only, the other only, neither, p. Done per benchmark, and for B3 per project.
- Every case where ValueRTS detects nothing is listed (visible rule; original rule beside).

**X6. Escalate-on-failure policy (Part 2).** The same policy for every tool: run the selection; if a selected test fails, run the rest of the suite.
- A selected test fails = the tool detects the regression (X5, visible rule). Pre-existing failures at the base are left out, as in the failing set. The original rule's escalation count is given beside.
- Per change:
  - escalated: share = 100% of the suite's test time;
  - not escalated: share = the tool's stored `time_share`.
  - Outcome: complete when detected (by construction), undetected otherwise.
- End-to-end beside, where `end_to_end.ratio` gives one (ValueRTS cold incl. base, as A2 and X1; stored figures, to be replaced by Track F):
  - escalated: (selection s + full-suite s) / full-suite s;
  - otherwise the stored ratio.
  - Selection time is unchanged.
- B1 scenario S (608 pairs) and held-out S (300): mean and median share under the policy beside the plain figures, per tool, overall and per project, and the number of changes that escalate.
- Wilcoxon signed-rank (section 2), ValueRTS against testmon and against NameRTS, on policy shares paired by change, separately for B1 and held-out. Shown as in A2: median difference with the project-cluster bootstrap 95% interval, ValueRTS lower / equal / higher, raw p, rank-biserial, and the few-clusters note under 20 clusters.
- B1b and B3 (every case breaking): only the detected and undetected counts, with the statement that the policy's cost is 100% for every detected case.

**X7. Cost by suite size (Part 3).** B1 scenario S (608) and held-out S (300); the 18 projects.
- **Groups, fixed first.** Each project's median stored full-suite time = median of `universe_s` over its S pairs, the plain run's test time of the universe. Redo rows use the stored row's plain run, as `end_to_end.ratio` does. Groups:
  - under 60 s;
  - 60 to 600 s;
  - over 600 s.
  Every project's time and group are listed before anything else is computed; the script writes them first.
- Per group and per project, for ValueRTS, testmon, NameRTS, EkstaP and the traditional rule:
  - median share of test time;
  - median end-to-end share from `end_to_end.ratio` (stored figures, marked "to be replaced by Track F"; ValueRTS cold incl. base as X1);
  - median seconds saved per change = full-suite s − (selection s + selected-test s), from the same ratio's parts;
  - the share of changes where the saving is negative.
  - The traditional rule has no selection time (0, marked †, as END_TO_END.md).
- One table per project: median full-suite s, median ValueRTS selection s, median testmon selection s, median seconds saved by each.
- Marks, as in X1 (the ratio's flags): selection times substituted from the gap run (median of its measured pairs, applied to every pair) or from TOOL_COST's main-slice run (one pair), counted per project; provisional rows counted.

**X8. F2's cost split (Part 4).** Track C's records (`<work>/v26eval/b1`, `v26_eval.py`), B1 pair-scenarios S and F with both off and the configuration scored. A project still being measured is reported with its measured rows and marked partial.
- For F2 and for default+F2, against off:
  - extra share = configuration `time_share` − off `time_share`, per pair-scenario. Mean and median per project and over all.
  - pair-scenarios where the selection changes at all (raw selection not equal to off's).
- The ten pair-scenarios with the largest extra share, each with:
  - tests added over off;
  - the test files they are in;
  - each file's size: the number of the pair's tests in that file, from the pair's map when it loads within the side slice's 2 GB. Otherwise the number of that file's tests in F2's own selection, a lower bound, marked.
- Concentration: the share of the total extra cost that comes from the top 5 and top 10 pair-scenarios.
  - total extra cost = the sum of extra shares over all pair-scenarios with a positive extra share;
  - beside it, the same in seconds (extra share × the pair's `universe_s`).

**X9. Payback, provisional (Part 5).** Every figure provisional; recomputed from Track F.
- Per project, one-time recording time:
  - ValueRTS: median `record_s` of its S rows (the map's recording). Where the v2.5.1 row holds no number (a redo on a v2.5 map), the stored row's `record_s`, marked "earlier recorder".
  - testmon: median `testmon_record_s`.
- Mean saving per change = mean seconds saved (X7, scenario S, the same rows).
- Changes needed to pay the recording back = median recording s / mean saving per change. "Never" when the mean saving is zero or negative.
- Timing notes as in X1: rows timed on the side slice or beside other work are counted as provisional.

## 7. Benchmark profile, B1 against held-out (user, 2026-12-19): exploratory, decided after the held-out results were seen

Exploratory and descriptive: no test, no p value, no correction. Reporting only: nothing about the tool is chosen
because of it (the tool is frozen at proviso-v2.6.0). Stored data only, side slice between Track F blocks. Script
`research/v2/stats_profile.py`, committed after this section and before any number; output
`results/stats/BENCH_PROFILE.md` and `results/stats/bench_profile.json`.

**Pairs.** As section 2 (`stats_ab.load`, v2.5.1 rows): every B1 pair (12 projects, scenario S) and every held-out pair
(6 projects, scenario S). Every item is given per project and per benchmark (B1, held-out); shares are of the pairs of
that project or benchmark.

1. **Full-suite time and tests.** Per pair, the plain run's `universe_s` and `universe` (a redo row: the stored row's,
   as X7). Median over the pairs of the project, and over all pairs of the benchmark.
2. **Source and breaking pairs.** A pair *changes a package source file* when the diff parent..commit (`git diff
   --name-only --no-renames`) has a path for which `import_split.in_pkg(path, pkg)` holds (under the package, `.py`, not
   a test path) and whose text differs. A pair is *breaking* when scenario S has a confirmed failing test
   (`stats_ab`'s `breaking`). Counts and shares.
3. **Import-time split of the breaking pairs.** The existing rule unchanged (`results/b1/IMPORT_TIME_RULE.md` f2fa346,
   `import_split.classify`; section 5): import-time only, both, function body only; the other classes (docstring or
   formatting only, no package source file, undecided) are counted beside. B1 changes as `import_split.b1_changes`;
   held-out the same way on its project clone (`heldout_b1.register`, the project's package).
4. **The same split over all pairs**, so the base rate of import-time changes is visible.
5. **Release merges and version changes.** Release-merge pairs as `stats_ab.release_merge` (PLAN 4, 3.4). A pair
   *changes a tracked `__version__`* when `git diff -U0 parent commit` (tracked files only) adds or removes a line
   matching `^\s*__version__\s*(:[^=]*)?=`.
6. **How much the tools disagree with ValueRTS.** For each of testmon, NameRTS, EkstaP, the traditional rule and TDAD:
   the pairs where both the tool and ValueRTS have a share of test time (`stats_ab.value`, scenario S) and the two
   differ by more than 10 points (|tool − ValueRTS| > 0.10), as a count and a share of those pairs. Reference ValueRTS
   v2.5.1 (the stored rows, as section 2); beside it, the same against ValueRTS v2.6.0 default (Track E's
   `rerun-v2.6.0` rows) on the pairs that have them.

**Summary.** Five lines on how held-out differs from B1, from these tables only.

## 8. Affected tests against failing tests, one cause per incomplete case, NameRTS against its published selections (user, 2026-12-19): exploratory, decided after the main results were seen

Exploratory and descriptive: no test of significance except the Wilson intervals named below, no correction. Reporting
only: nothing about the tool is chosen because of it (frozen at proviso-v2.6.0), and held-out is reported like every
other benchmark. Stored data only (rows, side files, maps, stored diagnoses, NameRTS's published files); no tool and no
test is run. Side slice, never during a Track F block. Scripts `research/v2/stats_affected.py`,
`research/v2/stats_causes.py`, `research/v2/stats_nrpub.py`, committed after this section and before any number;
outputs `results/stats/AFFECTED_VS_FAILING.md`, `CAUSES_ALL_TOOLS.md`, `NAMERTS_PUBLISHED_CHECK.md` and
`results/stats/explore_part8.json` (every number).

**Rows.** As section 2 (`stats_ab.load`, the v2.5.1 rows) for testmon, NameRTS, EkstaP and the traditional rule;
ValueRTS is **v2.6.0 default** (Track E's `rerun-v2.6.0` rows and side files, `PROVISO_FIX` unset), with
v2.6.0 + order-in-file beside where a line asks for it. Units are pair-scenarios: B1 S and F, held-out S and F, B1b R,
B3 A (counted cases). NameRTS: the stored rows (one process) in Part 1 and 2, marked; Part 3 as stated there.
Visible rule (`missed_visible`) is the main scoring; the original rule (`missed`) beside.

### Part 1. Affected tests against failing tests

- **Affected reference (NameRTS's SafeR, as classic.md).** The tests of the universe that ran a modified function (own
  record, or through a fixture record), as `b1.affected` computes it and `stats_explore.classify_one` recomputes it
  from the pair's map and the git diff (package source files only; in F, tests in edited test files run themselves and
  are left out). The recomputed reference is checked against each row's stored `skipped_func`; every mismatch is listed.
- **Fair variant.** The same reference without the tests whose modified functions reached (own and through fixtures)
  all leave the compiled code unchanged, by X3's independent check (`stats_explore._verdict`: the function's syntax
  tree without docstrings and its code object, positions ignored, equal before and after).
- **Safe by affected tests**: the tool's selection (side file entry; a file, class or base id selects every test
  under it; `None` = the full suite) contains every test of the reference. Given for the reference and the fair variant.
- **Safe by failing tests**: no confirmed failing test unselected (visible rule; original beside). A pair-scenario with
  no failing test is safe by failing tests.
- **The 2x2 per tool and benchmark** (all pair-scenarios where the tool has a result): safe by both, by affected only,
  by failing only, by neither; for the reference and for the fair variant.
- **Breaking pair-scenarios only:** k = safe by affected tests (fair variant; the plain reference beside) and still an
  unselected failing test, n = breaking pair-scenarios where the tool has a result; k / n with the Wilson 95% interval
  (section 2). Every such case of NameRTS and testmon is listed: project, pair, scenario, the missed tests, and its
  Part 2 cause where one is stored.
- **B3.** The reference needs the instance's base map (per-test function records) and the agent's patch applied
  forward (`import_split.b3_changes`). It is computed for every counted case whose map exists and whose patch applies;
  cases on a map re-recorded on 12-14/15 use that map and are flagged; a case without a map, or whose patch does not
  apply to the base, is listed as not computable with the reason. Tools on B3: as their A side files hold them.

### Part 2. One cause for every incomplete case

Incomplete case: a (tool, benchmark, pair-scenario) with an unselected confirmed failing test under the visible rule;
tools ValueRTS v2.6.0 default, testmon, NameRTS, EkstaP; benchmarks B1 (S, F), B1b, held-out, B3.

**Fixed cause list:** import-time value; file read as data; state shared within a test file; state shared across test
files; removed or renamed name; file that fails to import or collect; tool-specific (named); not diagnosed.

**Per missed test**, the first rule that applies:
1. A stored per-test label (the stored diagnoses, read only), mapped:

| Source | Stored label | Cause |
|---|---|---|
| fix_estimate/sympy_diag.json, testmon | "not linked: an earlier test of the same file ran the changed code in the recording (cache)" | state shared within a test file |
| same | "not linked: no test of its file ran the changed code before it" | tool-specific: testmon, no record holds the changed block |
| same | "not linked: the test reads source files as text and runs none of their code" | file read as data |
| same | "no record for the test in testmon's database" | file that fails to import or collect (file-level id) |
| sympy_diag.json, ValueRTS | "shared build, marked" / "shared build, unmarked" | state shared across test files |
| same | both "cache: an earlier test of the same file ran the changed function ..." labels | state shared within a test file |
| same | "test file fails to import or collect (a file-level id)" | file that fails to import or collect |
| same | both "not linked; no earlier test of its file ran the changed function ..." labels | tool-specific: ValueRTS, not linked |
| same | "its own record has a changed function" | tool-specific: ValueRTS, not traced |
| b3/testmon_why.json (sphinx, ValueRTS) | "shared build, marked" / "shared build, unmarked"; "cross-file state" | state shared across test files |
| same | "name lookup" | tool-specific: ValueRTS, name lookup |
| b3/miss_diagnosis_b3.json (17 cases) | a group `shared_result=...` | state shared within a test file when every holder is in the missed test's file, else across test files |
| same | a group `testroot=...` | state shared across test files |

2. From the stored evidence of results/b1/MISS_CAUSES.md (`<work>/<project>/misscause/*.json`, `swe/misscause/*.json`;
   B1 scenario S and B1b, NameRTS, testmon, EkstaP), in this order:
   a. the missed test's file failed to import or collect at the changed state (`failed_to_collect`) -> file that fails to
      import or collect;
   b. its failure or collection message names, as `cannot import name 'X'`, `has no attribute 'X'` or
      `name 'X' is not defined`, a name X that the pair removes or renames (`import_split.classify`: `removed`,
      `removed_args`, `changed_names`) -> removed or renamed name;
   c. ValueRTS's view of the pair lists changed import-time values and no changed function -> import-time value;
   d. ValueRTS ran the full suite because pytest's configuration changed -> tool-specific: the tool does not track
      pytest's configuration;
   e. otherwise not diagnosed.
3. Anything else: not diagnosed (for example B1 scenario F, which MISS_CAUSES did not cover).

**One cause per case:** the cause holding the most of the case's missed tests; ties go to the earlier cause in the
fixed list; a case with more than one cause is flagged mixed, with all its counts. Output: tool x cause x benchmark
(cases), the not-diagnosed count per tool, and one line per case.
- **The undiagnosed testmon cases on B3**: what a diagnosis would need (the case's testmondata, the changed blocks'
  fingerprints, a rerun of the missed tests' files at the patched state, as testmon_why.py and FIX_ESTIMATE 1c did) and
  an estimate of its time from those runs' recorded durations. It is not run.
- **One line per cause:** of the cases with that cause (every tool), how many pair-scenarios ValueRTS v2.6.0 completes,
  default and with order-in-file.

### Part 3. NameRTS against its own published selections

Redo of results/NAMERTS_VERIFICATION.md section 1 and 3 in full, `namerts_verify.py`'s method unchanged except the
source of our selection:
- **Commits:** every commit in NameRTS's published dataset (github.com/ZJU-CTAG/NameRTS @ f1acdae,
  `results/rq1/namerts/*_RTSTest_*.json`) that is also a B1 pair (our pair = its (current, true_parent)); per project.
- **Our selection:** test files, as published. Where the NameRTS isolation rerun has finished for a project, its
  isolated rows' selection, said so; otherwise the stored one-process selection (from the tool's logs, as before).
- **Which scenario corresponds:** their selection is for the whole commit, so our **F** is compared; S (the commit's
  source change with its test edits held back) has no counterpart and is reported only for the failing-test check.
- **Reported per project and scenario:** commits compared; commits where the file selections are equal (ours fewer, ours
  more); every failing test NameRTS misses in our run, and whether its file is in the published selection for that
  commit (and in the published ground truth's affected files); the count of missed failing tests whose file the
  published selection also lacks.
- **Setup differences stated:** process mode (one process against NameRTS's isolation per test file, per project);
  Python version and dependencies (ours against the artifact's); commit pairing (their true_parent against our first
  parent); scenario (their whole commit against our S and F); the registry keywords (dask); anything else found while
  computing, listed as found.

**8a. Addendum (2026-12-19 , before any number of section 8 was computed).** Two details found while writing the
Part 2 script, fixed here first:
- A stored diagnosis that exists only as text: results/b1/MISS_DIAGNOSIS_B1.md, pylint b0c50ba7bc scenario F (ValueRTS:
  the 4 `test_functional` cases parametrised from the changed `.rc` data files; ValueRTS returns the file as a
  whole-file entry that the harness's cut to the universe drops) -> file read as data, marked "harness scoring" in the
  case line. It applies only if the v2.6.0 row still misses those tests.
- NameRTS's scenario-S misses carry a stored `why.kind` in results/namerts_verify.json (test file deleted in the commit,
  test file changed in the commit, order-dependent failure, not S-only, other). It is shown beside each NameRTS case
  line and is not mapped to the fixed cause list (the list's causes are not what it records).

**8b. Addendum (user, 2026-12-19 , before any number of section 8 was computed).** Two additions to Part 1:
- **File-level reference, as NameRTS defines SafeR**: a pair-scenario is safe when every test FILE holding a test of
  the reference is selected (stored `skipped_func_files` = 0; fair: no file holds a skipped test that the fair variant
  keeps). Beside the per-test measure. NameRTS's share of safe pair-scenarios under each of the four (per test, per
  file; plain, fair), on all pair-scenarios and on breaking ones, for B1 F (the scenario closest to its full commits)
  and S.
- **Reconciliation with NameRTS's paper (SafeR 99.6% over its projects)**, on the B1 commits that are in its published
  dataset, scenario F, per project and pooled: (r1) SafeR by its own definition and reference: our selection's files
  contain the published ground truth's affected files, our NameRTS one process and, where the isolation rerun has
  finished for the project, isolated; (r2) the published selection against the same ground truth (the paper's own
  figure, reproduced); (r3) our file-level reference (ValueRTS's maps) with our selection, plain and fair, one process
  and isolated. The gap is attributed by these steps: reference (r1 vs r3), comment-only edits (r3 plain vs fair),
  process mode (one process vs isolated), selection (r1 vs r2), commit pairing (the commits whose our parent is not
  its true_parent, counted and shown apart). For isolated rows the file-level reference is recomputed from the map
  (the fair recomputation covers every pair of those projects).
- **Incomplete breaking cases**: for each tool and benchmark, the share of its breaking pair-scenarios with an
  unselected failing test (visible rule) that are safe by the affected-tests measure, per test and per file, plain and
  fair.
- The report states that the affected-tests reference is derived from ValueRTS's recorded maps, and counts, per tool,
  the rows with no stored reference and why (no reference stored in the row; the pair's new map missing; the tool's
  entry scored without one; the tool did not run).

## 9. Exploratory design audit of ValueRTS v2.6.0 (user, 2026-12-19)

**Exploratory design audit**, reporting only: nothing about the tool is chosen or changed because of it; src/ at the
tag proviso-v2.6.0 (a7ebd14b) is not changed. Order: after Track F and after section 8's analyses. Side slice; a row
whose map does not fit the side slice's 2 GB is listed as "needs the main slice" and waits for the user. Selection
only, on the stored maps, at each row's stored change (the same trees and inputs as Track E's v2.6.0 rows); no test
runs. Script `research/v2/design_audit.py`, committed before any number; output results/audit/DESIGN_AUDIT.md and
results/audit/design_audit.json. The hours for Part A are estimated from the stored timings and sent to the user before
Part A starts.

**Rows.** Every counted row of B1 (S and F), B1b (R, counted by the inclusion rule) and B3 (A, counted); held-out is
not in the audit (the user's list). v2.6.0 default (`PROVISO_FIX` unset). A row whose rerun selection differs from its
Track E v2.6.0 entry is listed and audited as rerun.

**How the rules are read, without a code change.** `impact._selection` is called as Track E called it, with a trace
hook on that one function that copies its local variables when it returns (the changed functions, the import-time
readers, the test-side names, the data and code-read selections, the shared-test-code set, the edited tests, the
full-suite reason). Every rule is then evaluated for every test from those values with the tool's own predicates
(`_DepView.reaches`, `_DepView.always`, `_DepView.classes`), so a test the tool selects by its first matching rule is
also credited to every other rule that matches it. The union of the rules must equal the tool's selection; any test
where it does not is listed as "other".

### Part A. Cost and benefit per rule
Rules (a test may have several):
1. **edited function executed, own record**: its own record holds a changed function (`funcs`, by-name changes and
   test-support function edits included, docstring- or format-only edits excluded, as the tool does).
2. **reached through a fixture record**: a linked fixture/setup/import record holds a changed function, and rule 1
   does not hold for that function alone.
3. **import-time value changed, read by name**: a changed import-time value reaches the test through its reader
   functions (`readers_any`, class readers `readers_cls`), through a gained class it uses, through a docstring reader
   (`dyndoc`), or because its test file or a test-side import names the value (`test_attrs_any`, `test_attrs_cls`).
4. **file read as data**: the data rule and the code-read rule (`data_sel`, `data_whole`).
5. **changed test file or test-support code**: an edited or added test file (`agent_tests`), shared test code
   (conftest, helpers: `_shared_test_code_tests`), support-file names, new-module finders, docstring readers of
   docstring-only edits.
6. **always**: tests whose record or a linked record is marked always-run (`_DepView.always`), when anything changed.
7. **fallback or full-suite reason**: the row selects the full suite; every reason is listed by its text (numbers
   stripped: "your edited functions run in N% of the test time", "pytest's configuration changed", "new or deleted
   source file", "module ... no longer imports", "your change alters N values computed at import time", "a file the
   code may read changed", "... no longer parses", "could not compare import-time state", "empty coverage map").
   A full-suite row credits every test to its reason only.
8. **other**: selected, but no rule above matches (reported, expected empty).
"Only this rule": exactly one of rules 1-6 applies. Per rule, per benchmark and per project: tests selected; share of
the row's test time (the map's per-test times, as `time_share`); share of test time selected only by that rule (what
removing or tightening it would save); failing tests caught (confirmed failures, visible rule; original beside); failing
tests caught only by that rule (what removing it would lose). Pooled over rows, test time as a share of the summed
universe time.

### Part B. Full-suite selections
Every audited row (and every held-out row, from Track E's stored entries, since this needs no rerun) where v2.6.0
selects the full suite: the reason; the figure behind it (the 90% shortcut: the exact share, recomputed as the tool
does; the import-time names: the count against `IMPORT_STATE_MAX_NAMES` = 200); testmon's and NameRTS's selection on
the same row (tests, share of test time, missed failing tests). "pytest's configuration changed": the diff of the
configuration file(s) between the row's base and change, and whether it touches a pytest-relevant section
(`[tool.pytest.ini_options]`, `[pytest]`, `[tool:pytest]`, `addopts`, `testpaths`, `markers`, `filterwarnings`,
`python_files`, conftest-level options, by the file's own sections). Rows whose shortcut share is in [0.90, 0.99]: the
share of test time the explicit selection (the tool's selection computed with the shortcut not taken, by the trace's
values, i.e. what the selection would have been) would have taken.

### Part C. Name matching
For every changed import-time value (key module:name) in the audited rows: the tests selected as its readers by name
(rule 3, through readers or test-side names); for each such test, whether a recorded function (own or linked) that the
reader set holds refers to that name bound to this module: the function's file is the module itself, or the file
imports the name from that module (`from M import name`, `import M` / `from P import M` followed by `M.name`), as
the stored map's functions and the source at the base show. Otherwise the match is name-only. Test-side name matches
(the test file names the value) are confirmed the same way on the test file. Reported per value and pooled: tests
selected by name, confirmed, name-only, and the share of test time selected only by name-only matches.

### Part D. Overheads
Per project, from stored rows and Track F: ValueRTS's one-time recording time (`record_s`) and map size on disk;
selection time cold and warm (Track F's native timings where measured, else the rows' `selection_cold_s` and
`selection_s`, marked); the import-time snapshot time where stored; peak memory where stored (mempressure sidecars,
Track F); testmon the same where measured (`testmon_record_s`, its selection time, its data size). Break-even: the
smallest n with record + n x (selection + selected tests' time) <= n x (full suite time), from the project's medians;
the same for testmon. Where a figure is not stored, it says so.

### Part E. What the benchmarks cannot see
Every rule of Part A and every full-suite reason and switch-guarded branch of `_selection` and its helpers at the tag
(listed from the source: each `return None, {"reason": ...}`, each rule branch, the F-fix branches in the default set)
that no audited row exercises: never the reason for a selected test, never a fallback taken. Each listed with its
source line at the tag.

**9a. Amendment (user, 2026-12-19 , before any section 9 script exists or runs).**
1. **Held-out is excluded from every part of the design audit**, Part B's full-suite rows included: the audit informs
   the tool's redesign and held-out must not inform it. No held-out row is computed or displayed anywhere in
   DESIGN_AUDIT.md or design_audit.json; the report says so at its top. (This replaces section 9's Part B sentence
   "and every held-out row, from Track E's stored entries".)
2. **Trace check, every row**: the traced run's selected set must equal the untraced v2.6.0 selection for that row
   (Track E's stored result: its `selections_rerun` side file, "v2.6.0", and the full-suite flag). The report gives
   the count of rows equal. A row that differs is listed and left out of the attribution (Parts A, C and E), and the
   user is told.

**9f. Three additions (user, 2026-12-21 ~03:30Z; recorded before any number of section 9).** Held-out is left out of
all three (9a). Each row's traced selection must equal Track E's v2.6.0 selection (9a, point 2); a row that does not
reproduce is listed and left out.

*How (one traced pass for Part B, 9f and section 13's O2; Part A's own pass waits for the user's go on its hours).*
`design_audit.py` walks each row as trace10.py does (the tag's harness, Track E's tree, map, universe and scoring;
`impact._selection`'s locals taken at its return). For every selected test of a row it keeps: the changed functions
its own record holds (`own`), those it reaches only through a linked fixture, set-up or import record (`linked`); each
changed import-time key whose readers it reaches (each key's reader set rebuilt with the tool's own `readers_of` and
import-binding rule from the captured locals, as `_selection` builds the union) or whose name its test file or a
test-side import names; and the rule categories of trace10 (import, data, always, shared, agent). A full-suite row is
also selected again with the one fallback that fired turned off, everything else unchanged: the 90% shortcut with
`EARLY_FULL_SHARE` above 1, the 200-name cap with `IMPORT_STATE_MAX_NAMES` unbounded, a pytest configuration change
with `PROVISO_OFF=config`, a changed data file with `PROVISO_OFF=data`, a file that no longer parses with
`PROVISO_OFF=syntax` (module constants and the tool's own switches, set in the audit process only: no change under
src). A fallback with no switch ("could not compare import-time state", "module ... no longer imports", "empty
coverage map", "no coverage map", "could not list the tests") gets no counterfactual and is listed as such. Each
selection is scored as Track E scores a row (b1.score, visible.annotate_sc, B3's session rule; missed_visible main,
original beside). Runs where the trace ran (results/trace10/MACHINES.md): the cloud for its projects, beside NameRTS;
the PC's side slice between timing blocks for the rest.

**9f-1 Hub keys.** Rows whose v2.6.0 selection takes 50% or more of the test time (time_share >= 0.50, full-suite rows
excluded: they are Part B's), in this order: B1 datasette, sqlglot, loguru; B1b and B3 pylint-dev__pylint,
pytest-dev__pytest, pallets__flask; then every other project. Per row: the top 5 changed keys or changed functions by
the test time of the tests they select (a test counted for every key or function that selects it), and for each how
many tests it selects alone (no other key, function or rule selects them) and their test time.

**9f-2 The function-body gap.** Rows whose change is to function bodies only (changed functions > 0, no import-time
key changed, no module-level or class-body edit, no new or deleted source file, no edited test file) and where v2.6.0
selects more test time than testmon (testmon's stored entry valid). The extra tests E = v2.6.0's selection minus
testmon's (its list plus the tests it always adds). Each test of E gets one cause, first match in this order:
(a) fallback: the row is a full-suite selection; (b) fixture or session target: the test reaches a changed function
only through a linked record, or is always-run; (c) whole test file: every test of its file is selected by v2.6.0 and
testmon selects some but not all of that file; (d) function-level against line-level: its own record holds a changed
function and testmon does not select it; (e) other. The row's cause is the one with the largest share of E's test
time. Reported: rows per cause, and E's test time per cause pooled.

**9f-3 Counterfactuals.** For each fallback reason of Part B (with a switch) and each hub key or function of 9f-1:
the selection without it, on every row of the benchmarks where it applies (a fallback reason: every row where it
fired; a hub key or function: every traced row where that key or function is changed, the tests it alone selects
dropped). Measures: mean test-time share saved per benchmark (B1 S, B1 F, B1b R, B3 A; over all counted rows of the
benchmark, rows where it does not apply saving 0), failing tests lost (visible rule; original beside), complete cases
lost.

**Bar for a candidate rule (fixed now).** A candidate passes only if it loses no failing test on B1 (S and F), B1b and
B3, AND saves at least 3 points of mean test-time share on B1 S (development) or on B3 A (agent patches). If none
passes, the report says so plainly.

**Order of reporting (user).** Part B, 9f-1 and the candidates (9f-3) first; then Part E and 9f-2. Part A waits: its
hours estimate goes to the user first.

## 10. Precise readers of a changed import-time value (exploratory, decided after results were seen)

Added 2026-12-19 (user). A simulation on stored data: no change under src, no test runs, no environment change.
Development benchmarks only: B1 scenarios S and F, B1b, B3. Held-out is excluded entirely. Queued behind Track F and
the section 8 analyses, ahead of the design audit (section 9). It never runs during a Track F timing block. The rule
is not tuned after numbers are seen; an ambiguous definition stops the work and goes to the user.

### 10.0 How v2.6.0 finds the tests that read a changed import-time value (from impact.py at proviso-v2.6.0)

The comparison runs when the change edits a source file at module level, adds a source file, or edits a function that
the base snapshot recorded as running at import (the map's `__global__` functions plus `importstate.import_funcs_of`);
the 90% shortcut (edited functions reaching at least 90% of the test time: full suite) is decided before it, on the
edited functions only. ValueRTS then imports the package at the base and at the change (`importstate` snapshots) and
compares the values every module holds. The changed keys are `module:NAME` and `module:Class.attr`; a changed
`__mro__` or `__class__`, or a new class attribute that a computed lookup can reach, marks the class itself
(`class_names`: every test whose recorded classes include it). A module that no longer imports, or more than 200
distinct changed names (`IMPORT_STATE_MAX_NAMES`), selects everything. Readers are found by name, not by what code
loads. `_name_index` maps every function and lambda of the base source, keyed (file, first line), to every identifier
it mentions: `Name` ids, attribute names and identifier-like string constants, with type annotations left out.
Module- and class-level assignments add `assign:TARGET` entries, so aliases of the value (`X = TRANSFORMS`, up to three
steps) count, and their users read it too. Then the callers of every reader function are added (by `call:NAME`, except
dunder methods), because a reader's result is often computed once and cached. A module-level name that the changed
module binds by import (`_import_bindings`) is read only by that module's own code. Package side, a changed
module-level value selects every test whose record reaches a reader function: its own call record, or a linked fixture,
setup, import or session record (`fx`). A changed class attribute selects only tests whose recorded classes include
that class, under its own key (`Cls` or the `__init__.py` spelling), and that reach a reader. A computed `__doc__`
selects code and test files that mention `__doc__`, `getdoc` or `doctest`. Test side, a test is also selected when its
test file, or a test-support file it imports (`_test_side_imports`, `_helper_names`), names a changed module-level
value. For a class attribute, the file must name the attribute and either use the class (recorded) or name the class
(`Settings.TIMEOUT`). With F5, names the file takes from outside the package are removed first. F3 (v2.6) extends the
comparison to module-level dunders (`__version__`, `__all__`, `__doc__`, ...), except the ones that describe how the
module was loaded (`__file__`, `__cached__`, `__loader__`, `__spec__`, `__builtins__`, `__path__`). It also skips a
dunder whose value is the very object an untracked module holds (an install-generated `_version.py`).

### 10.1 Definitions (the user's, 2026-12-19)

- Input per pair-scenario: the v2.6.0 default row (Track E), the recorded map at the base commit, the list of changed
  names from the import-time comparison, and the base tree's source.
- Per recorded function key (file, first line): compile the base source once; take the names its code loads (global
  loads, and attribute loads).
- A test reads a changed module-level name M:NAME when a function in its record (own call, fixture records, its file's
  import record, the session record) loads NAME as a global in M, or in a module that binds the same object under that
  name, or loads it as an attribute (mod.NAME).
- A test reads a changed class attribute C.attr when a function in its record loads attr as an attribute and the
  test's recorded classes include C or a subclass of C.
- Test-side reads (test code that names the value without running package code) keep the v2.6.0 rule unchanged.
- Fallback to the v2.6.0 rule for a name when the source does not compile; when the module uses getattr with a
  non-constant name, globals(), vars() or __dict__ access on that module or class; or when the name is a dunder handled
  by F3. Each fallback is counted.
- Everything else in the selection stays as in the row: function selection, files read as data, fallbacks,
  always-selected tests, the 90% shortcut (as v2.6.0 decides it, on the edited functions before the comparison; see 10c point 5).
- Report: results/stats/PRECISE_READERS.md, items 1-5 of the user's request (per benchmark and scenario, safety, per
  project, against testmon with the cost test of section 4, the ten largest savings and ten with none). Complete-case
  counts against B1 116, B1b 175, B3 322.

### 10.2 Open points, put to the user before any number (2026-12-19)

1. The changed names are not stored: Track E's rows keep only their count (`import_state_changed`) and its side files
   only the selections. They come from re-running v2.6.0's selection on each row with the import-time comparison
   traced (as section 9's Part A will), with the row's selection checked equal to Track E's (9a).
2. Callers and aliases: v2.6.0 also counts the callers of a reader function (cached results) and names bound from the
   value (`assign:`). The definition above has neither.
3. "A module that binds the same object under that name": object identity (from the snapshot's values) or static
   bindings (`from M import NAME`, followed through re-exports).
4. "Loads it as an attribute (mod.NAME)": any attribute load named NAME (as v2.6.0's index counts), or only one whose
   object resolves to module M. Also: does getattr(x, "NAME") with a constant name count as an attribute load?
5. "The 90% shortcut (applied again after the change)": v2.6.0 decides it on edited functions before the comparison,
   so the new rule cannot change it. Either it stays as it is, or it is a new check: full suite when the simulated
   selection reaches 90% of the test time. Also: the 200-name cap stays?

### 10b. Line-level estimate (exploratory, decided after results were seen; added 2026-12-19, user)

Same rules as section 10: stored data only, development benchmarks only (B1 S and F, B1b, B3; held-out excluded
entirely), definitions committed before any number, never during a Track F timing block. This is an estimate that
borrows testmon's line data; it is not a ValueRTS result, and the report says so at the top.

- Per pair-scenario, the v2.6.0 default selection (Track E's row) is split by the reason each test was selected:
  changed function in its record; import-time value (package side or test side, class change included); data file;
  always selected; shared test code / agent tests / new-module finders / docstring readers; a fallback (full suite).
  The reasons come from the traced re-run of section 10.2 point 1 (the same run), with its selection checked equal to
  Track E's (9a); a row that differs is left out and listed.
- A test selected only because its record holds a changed function (no other reason above) is kept only if testmon's
  stored selection for the same row contains it (test ids compared as the scoring compares them, after the tree-path
  rename). Everything else in the selection stays. The 90% shortcut and full-suite rows stay as they are.
- A row where testmon has no valid selection (no stored selection, tool did not run, package list differs, error) is
  left unchanged and counted.
- Kind of change: function body only, import-time only, both (as section 10).
- Report, results/stats/LINE_LEVEL_ESTIMATE.md:
  1. mean and median test-time share before and after, per benchmark and scenario, and by kind of change;
  2. safety: every failing test selected by v2.6.0 default that the estimate drops, with pair and test, and whether
     testmon itself missed it; complete-case counts before and after (B1 of 116, B1b of 175, B3 of 322);
  3. rows where testmon had no valid selection, counted (left unchanged);
  4. reruns a real line recording would need: for each pair with an edited function body, the tests whose record holds
     an edited function, and their summed test time; total hours.

Open points, put to the user before any number (2026-12-19):
6. Item 4's test time: per-test durations as stored for the base run of the row (the plain run's per-test times), or
   another source if you have one in mind. Where a row has no per-test durations stored, its tests are counted and its
   time shown as missing, not estimated.
7. A test with a changed function in its record and also order-in-file (F2) is not applicable: F2 is off in v2.6.0
   default. A test that has a changed function and also another reason counts as "other reason" (kept).

### 10c. Decisions on open points 1-7 (user, 2026-12-19; recorded before any number)

1. Changed names come from a traced re-run of v2.6.0's selection, shared with section 9 Part A (one run serves both).
   Every row's traced selection must equal Track E's stored v2.6.0 selection. A row that does not reproduce is left out
   of both simulations and listed with the reason. If more than 1% of rows fail to reproduce, the work stops and goes
   to the user before anything is computed.
2. Two variants, both fixed now; no third.
   - Main: aliases kept (`assign:`, up to three steps, as v2.6.0) and callers of a reader function kept (`call:NAME`,
     as v2.6.0). Only the way a reader function is recognised changes: by what its compiled code loads, not by every
     identifier it mentions.
   - Strict, reported beside it: aliases kept, callers dropped.
   The main variant is the one compared against testmon.
3. "A module that binds the same object under that name": both count. A static binding (`from M import NAME`,
   followed through re-exports) or object identity in the snapshot each makes that module's code a reader.
4. Attribute loads: any attribute load named NAME counts, as v2.6.0's index does. `getattr(x, "NAME")` with a constant
   name counts as an attribute load. Identifier-like string constants on their own do not count. `getattr` with a
   non-constant name stays a fallback, as defined.
5. The 90% shortcut stays exactly as v2.6.0 decides it: on the edited functions, before the comparison. There is no new
   check on the simulated selection. The 200-name cap stays. This replaces "the 90% shortcut (applied again after the
   change)" in 10.1.
6. Item 4's test time: the stored per-test durations of each row's base run. A row without stored durations has its
   tests counted and its time shown as missing, never estimated.
7. A test with a changed function and another reason counts as "other reason" and is kept.

Go (user, 2026-12-19), on these conditions:
- The run starts only after Track F ends. It never overlaps a timing block, the testmon make-up block for pygments and
  sqlglot included.
- Benchmark jobs keep priority: the 6 B3 testmon reruns and the remaining NameRTS isolation runs are not delayed by it.
  It may run beside them if memory allows.
- No change under src. Development benchmarks only; held-out excluded.
- Both reports carry the exploratory label. LINE_LEVEL_ESTIMATE.md's first line says it borrows testmon's line data.
- The safety tables go to the user first, before the cost tables.

### 10d. The shared trace covers every row (user, 2026-12-19)

Every counted row of B1 (S, F), B1b (R) and B3 (A) is traced, about 12-14 h, about 6 h of it on the main slice at its
approved 6 GB cap (the rows Track E ran there: B1 sympy, sqlalchemy, dask, xarray; B1b and B3 sympy). Added to 10c:
- The main-slice part starts only after Track F and the testmon make-up block for pygments and sqlglot have both ended.
- On the main slice benchmark jobs go first when they need it: the 6 B3 testmon reruns and the remaining NameRTS
  isolation runs.
- The side-slice rows run first; their safety tables go to the user as soon as they exist, marked "partial, large
  projects pending".
- The 6 GB cap is not raised. A row that exceeds it is recorded as not traced, with the reason.

#### 10d.1 Trace rows on the cloud before the project's equivalence check passes (user, 2026-12-21)

A project's TRACE rows may run on the cloud before its suite equivalence check passes, because each trace row carries
its own test: it must reproduce the stored selection exactly. A row that does not reproduce is kept aside and never
used. For each such project, 3 rows the PC has already traced are first traced on the cloud and compared field by field
(times left out, cloud/trace_identity.sh); if the PC has none for that project, 3 are traced on both. The project stops
and is reported if they differ. Applies to B1 dask, SWE flask, SWE pylint, B1 pylint, B1 xarray, and B1 sqlglot /
datasette rows if any remain. The PC unit in progress finishes and keeps its rows; the rest is handed over; no unit runs
in both places. B1 sqlalchemy moves only after the cloud has the PC's exact Python build and the check's test ids match.
This rule is for the trace only: NameRTS, pytest-impacted scoring, ablation and every other job that produces result
rows still needs the project's full equivalence check. On the cloud all 16 CPUs are used (trace first, NameRTS with the
rest, 15 GiB of memory kept free). The PC keeps timing blocks, pulling, verifying and pushing, and the side-slice
shared-state experiment.

#### 10e. No verdict for the variants (user, 2026-12-21, recorded after the results)

No stop rule for the main, strict and line-level variants was fixed before their results (sections 10 to 10d fix the
definitions, the reports and the 1% reproduction stop only). They therefore stay exploratory, without a pass or a fail.
Neither the v2.6 fix round's ship rule nor the design audit's new bar is applied to them. Reasons (user): none of the
three is built; main saves 0 to 0.3 points of mean test-time share against v2.6.0 default; strict and line-level drop
6 and 17 failing tests that v2.6.0 default selects. The reports give the numbers only (PRECISE_READERS.md,
LINE_LEVEL_ESTIMATE.md, and the comparison against v2.6.0 default in the night-watch log of 2026-12-21). Rows left out:
9 of 1,885 (0.48%), counting the B3 sphinx-doc__sphinx-11503 row whose cloud trace did not reproduce (kept aside; it
was complete under v2.6.0 default, so B3 reads 297 of 321 traced instead of 298 of 322).

## 11. Baseline: pytest-impacted (static import graph) (user, 2026-12-20; recorded before any selection runs)

pytest-impacted is a third-party pytest plugin on PyPI that selects tests from the static import graph (git diff ->
AST import parsing -> dependency graph -> impacted test files). It is a new baseline, not TDAD. The user's text:

"Baseline: pytest-impacted (static import graph).
 - Version: the latest release on PyPI on the day of the first run;
   record the exact version and hash. Rust extension off.
 - Invocation: its standalone `impacted-tests` command (or the
   plugin's collect-only output) to obtain the selected tests.
 - Per-project settings (package module name, tests directory) are
   decided from each project's layout only, before any selection.
 - How the change is given: commit pairs use its branch mode against
   the base commit; reversed fixes and agent patches are applied to
   the working tree and use its unstaged mode. On 3 pairs per
   benchmark, check that the changed files it reports equal the files
   in our stored diff; stop if they differ.
 - Scoring: identical to the other tools (same universe, same
   complete-case definition, same test-time share). Its file-level
   selection is expanded to the tests in those files.
 - Failures: if the tool errors or cannot analyse a project, the rows
   count as 'did not run' with a reduced denominator, as for NameRTS
   and TDAD. The full suite is never substituted.
 - Scope: all four benchmarks, scenarios S and F. Held-out is run and
   reported like every other tool; no setting is chosen by looking at
   held-out results.
 - Expectation recorded before the run: high completeness at a cost
   near EkstaP's. The result is reported whatever it shows.
 - Selection seconds from this run are indicative only and are not
   used in a timing table."

How it is run (user, 2026-12-20):
- Installed in a copy of each environment, or in one separate environment used only for selection; no live
  environment is changed.
- Smoke test first: 5 pairs on B1 loguru, the selected counts beside testmon's and EkstaP's.
- Output: `results/impacted/rows.jsonl` in the usual row format, and `results/impacted/SUMMARY.md`.
- Runs on the cloud machine (rows carry machine="cloud"), after the work ahead of it in the cloud queue.

### 11a. Second configuration (user, 2026-12-20; declared after the smoke test, before any other pytest-impacted result)

The user's text:

"Second configuration, declared on 20 December after the 5-pair
 loguru smoke test and before any other pytest-impacted result:
 the same tool with dependency-file detection off
 (--no-impacted-dep-files). Reason: the default selects every test
 when pyproject.toml or a similar file changes, which measures that
 rule rather than the import graph. Both configurations are run on
 all four benchmarks and both are reported. The default remains the
 primary configuration. The smoke rows are kept and marked as seen
 before this declaration."

- Rows carry `config`: "default" or "no-dep-files". `--no-impacted-dep-files` is the plugin's option; the standalone
  `impacted-tests` command used here spells the same setting `--no-dep-files`.
- The 5 smoke rows (B1 loguru, 2026-12-20 10:08Z) get `config: "default"` and `seen_before_declaration: true` added;
  no other field changes.
- Order (user, 2026-12-20): the full run comes after NameRTS and the trace rows in the cloud queue. It reads source
  only, so it may start on a project before that project's equivalence check; the changed-files check stays on every
  pair.

## 12. Exploratory: shared-state detection prototype (user, 2026-12-21; recorded before any number)

**Label: exploratory, on development and agent/reversed-fix cases only (B1 commit pairs, B3 agent patches); reported
whatever it shows.** No held-out case. Code: branch `redesign/state-deps` at b97bbacf (v2.6.0 at a7ebd14b plus one new
file, `src/dc_engine/statedeps.py`; no file of the frozen tool changes), checked out in a separate worktree
(~/statedeps-wt), never merged into eval-pc. Bugs in statedeps.py itself may be fixed on that branch, one commit per fix
with the reason. Runs on the PC's side slice only (never the cloud), pauses during any timing block, and comes after the
trace units. Demo (redesign/demo/README.md) checked first: 11 passed and rec.json written (2026-12-20 17:20Z).

**Cases (40)**, from `statedeps_cases.py` (writes results/statedeps/cases.json): every missed case the cause table
(results/stats/explore_part8_causes.json, section 8) labels as shared state ("state shared within a test file" or
"state shared across test files") for any tool, as the main cause or among a mixed case's causes (35, all B3 scenario
A), plus the 5 B1 sphinx order-dependence rows (results/ORDER_DEPENDENT.md). In brackets: the tests the cause table
gives that label, per tool.

1. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10323::verified/20250112_ugaiforge` A (shared-state tests: proviso 1, testmon 1)
2. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10323::verified/20250720_mini-v0.0.0-gpt-4o-2024-11-20` A (shared-state tests: proviso 24)
3. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10435::verified/20250807_mini-v1.7.0_gpt-5-nano` A (shared-state tests: proviso 27, testmon 27)
4. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10449::verified/20240918_lingma-agent_lingma-swe-gpt-72b` A (shared-state tests: proviso 3)
5. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10449::verified/20241120_artemis_agent` A (shared-state tests: proviso 2, testmon 2)
6. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10451::lite/20240723_marscode-agent-dev` A (shared-state tests: proviso 2, testmon 2)
7. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20250110_blackboxai_agent_v1.1` A (shared-state tests: proviso 4)
8. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20250410_cortexa` A (shared-state tests: proviso 244, testmon 192)
9. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10673::verified/20251201_mini-v1.17.1_glm-4.6` A (shared-state tests: proviso 21, testmon 21)
10. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10807::test/20240620_sweagent_claude3.5sonnet` A (shared-state tests: proviso 193)
11. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-10807::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022` A (shared-state tests: proviso 1)
12. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-11510::verified/20250822_mini-v1.9.1_glm-4.5` A (shared-state tests: proviso 197)
13. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9591::verified/20250528_patchpilot_Co-PatcheR` A (shared-state tests: proviso 196, testmon 178)
14. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9591::verified/20250726_mini-v1.0.0_o3-2025-04-16` A (shared-state tests: proviso 1, testmon 1)
15. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9698::verified/20240918_lingma-agent_lingma-swe-gpt-7b` A (shared-state tests: proviso 196, testmon 178)
16. B3 sphinx-doc__sphinx `sphinx-doc__sphinx-9902::test/20240820_honeycomb` A (shared-state tests: proviso 121)
17. B3 sympy__sympy `sympy__sympy-20801::verified/20250627_agentless_MCTS-Refine-7B` A (shared-state tests: testmon 136)
18. B3 sympy__sympy `sympy__sympy-21379::lite/20240806_SuperCoder2.0` A (shared-state tests: proviso 80, testmon 88)
19. B3 sympy__sympy `sympy__sympy-21379::verified/20241202_amazon-q-developer-agent-20241202-dev` A (shared-state tests: proviso 3, testmon 3)
20. B3 sympy__sympy `sympy__sympy-21379::verified/20250726_mini-v1.0.0_gemini-2.5-pro` A (shared-state tests: testmon 3)
21. B3 sympy__sympy `sympy__sympy-21932::test/20240620_sweagent_claude3.5sonnet` A (shared-state tests: proviso 1)
22. B3 sympy__sympy `sympy__sympy-22080::verified/20240728_sweagent_gpt4o` A (shared-state tests: testmon 1)
23. B3 sympy__sympy `sympy__sympy-22098::test/20240820_honeycomb` A (shared-state tests: testmon 382)
24. B3 sympy__sympy `sympy__sympy-22236::test/20240820_honeycomb` A (shared-state tests: testmon 1)
25. B3 sympy__sympy `sympy__sympy-22402::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022` A (shared-state tests: proviso 16)
26. B3 sympy__sympy `sympy__sympy-22402::test/20241121_autocoderover-v2.0-claude-3-5-sonnet-20241022` A (shared-state tests: proviso 292, testmon 264)
27. B3 sympy__sympy `sympy__sympy-22456::verified/20241016_epam-ai-run-gpt-4o` A (shared-state tests: testmon 126)
28. B3 sympy__sympy `sympy__sympy-22714::verified/20250527_amazon.nova-premier-v1.0` A (shared-state tests: testmon 407)
29. B3 sympy__sympy `sympy__sympy-23534::verified/20240920_solver` A (shared-state tests: proviso 13, testmon 2)
30. B3 sympy__sympy `sympy__sympy-23950::verified/20240918_lingma-agent_lingma-swe-gpt-7b` A (shared-state tests: proviso 5, testmon 5)
31. B3 sympy__sympy `sympy__sympy-24213::verified/20241016_epam-ai-run-gpt-4o` A (shared-state tests: testmon 97)
32. B3 sympy__sympy `sympy__sympy-24661::verified/20241106_navie-2-gpt4o-sonnet` A (shared-state tests: proviso 19, testmon 18)
33. B3 sympy__sympy `sympy__sympy-24661::verified/20241212_google_jules_gemini_2.0_flash_experimental` A (shared-state tests: testmon 12)
34. B3 sympy__sympy `sympy__sympy-24661::verified/20250110_blackboxai_agent_v1.1` A (shared-state tests: testmon 12)
35. B3 sympy__sympy `sympy__sympy-24909::test/20240728_sweagent_gpt4o` A (shared-state tests: testmon 148)
36. B1 sphinx `1156555fcc63` S (order dependence: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`)
37. B1 sphinx `465b758a35f6` S (order dependence: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`)
38. B1 sphinx `dcfaa98e8072` S (order dependence: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`)
39. B1 sphinx `f7b98a03c631` S (order dependence: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`)
40. B1 sphinx `fdf5411c1c32` S (order dependence: `tests/test_ext_autodoc/test_ext_autodoc_importer.py::test_import_native_module_stubs`)

**Recording.** At each case's base commit (B3: the instance's base with the reference tests, as the stored run; B1: the
pair's parent), the tests are run with `-p statedeps` next to the normal recorder, in the same process layout and test
order as the run in which the failure was observed. Recorded once with `STATEDEPS_SCOPE=touched` and once with
`STATEDEPS_SCOPE=all`.

**Selection.** `statedeps.closure(data, changed)`, where `changed` is the set of functions the patch changes as the tool
(v2.6.0, default set) computes it. Selected = the default ValueRTS v2.6.0 selection plus what closure adds.

**Measures per case.** (a) complete or not (every failing test selected, missed_visible main, original beside); (b)
tests added beyond the default; (c) tests the order-in-file mode (v2.6.0 "default,F2") adds for the same case; (d)
whether `touched` and `all` agree (same selection, same completeness).

**Overhead per project** (sphinx, sympy): recording time with the plugin (`touched`) against the normal recorder alone,
3 repeats each, same machine, never during a timing block. Indicative only; not for any timing table.

**Stop rule (fixed now).** The extension passes only if it completes at least as many of these 40 cases as the
order-in-file mode AND the `touched` overhead is at most 25% on the median project. Otherwise it is reported as not
adopted.

**Steps.** Smoke test on 3 cases (2 sphinx, 1 sympy) with the measures and any prototype fault reported before the rest;
then all cases. Output: results/statedeps/rows.jsonl and SUMMARY.md (per-case table, totals against the order-in-file
mode, the overhead table, the verdict by the stop rule). Trees removed in the 12-20 cleanup are regenerated as needed.

### 12a. Diagnostic and refinement round (user, 2026-12-21 ~02:40Z; declared after smoke cases 1-2 were seen, before any number of this round)

**Why.** On smoke cases 1-2 the closure was complete but selected 95.5% of the test time (order in file: 84.2% and
62.6%), and the plugin took +31% / +33% (touched) over the recorder alone, beyond the 25% limit of section 12. Smoke
case 3 (B3 sympy__sympy-23950) left no recording: its first run (recorder alone) was killed by the OOM killer at the
side slice's 2G limit (2026-12-21 02:39Z). **"Every smoke case" below therefore means cases 1-2**, the two with
recordings; case 3 is reported as a prototype fault (memory) and is not scored.

**No new recording** for A-C: everything comes from the recordings already made (touched.json and all.json of cases
1-2), with the harness walk (v26_rerun.redo) redone for the scoring only. Script: research/v2/statedeps_variants.py,
committed before its numbers. Output: results/statedeps/variants.json and the tables in results/statedeps/SUMMARY.md.

**A. Diagnostic (both scopes, touched main).**
1. Seed tests (those that run a changed function) and the cells they write, counted by kind: `g:` (module global),
   `c:` (class attribute), `cache:` (lru_cache), `file:` (file still present after the test).
2. Hub cells: the 10 written cells (written by any test of the recording) with the most reader tests, a reader being
   a test whose read keys match the cell as `statedeps.read_keys` matches it; with how many of the closure's added
   tests each one brings in (as the first cell of a test's `why`).
3. Chains: for each failing test (ctx.truth) not run as a seed, the shortest chain of cells from a seed to it in the
   closure's own graph (test t2 reached from an earlier selected test t1 when a cell t1 wrote matches a read key of
   t2), and its number of hops (1 = read a cell a seed wrote). A failing test the closure never reaches: "none".

**B. Variants** (selected = v2.6.0 default + the variant's added tests, scored as section 12 scores the closure:
complete or not by missed_visible, original beside; share of test time; against order in file).
- **V1 one hop:** added = later tests (same recording, recorded order) that read a cell a seed wrote; the added tests'
  own writes do not spread.
- **V2 static seed cells:** the seed tests' written cells are kept only when the changed functions can write them.
  "Can write" is taken from byte-code at the base commit (the code the recording ran; the patched code is not read):
  the changed functions and the package functions they call, transitively. A call is followed when it names a
  function or class of the package directly (a global of the same module, a name imported from a package module, or
  `module.name` on an imported package module) or as a method of the same class (`self.name`); a class called stands
  for its `__init__`/`__new__`/`__call__`. Write targets in those functions: `STORE_GLOBAL x` / `DELETE_GLOBAL x`
  (cell `g:MOD:x`); `STORE_ATTR a` / `DELETE_ATTR a` (any `c:*.a` and `g:*:a`); an item store or delete
  (`STORE_SUBSCR`, `DELETE_SUBSCR`) or a call of a mutating method (append, extend, insert, add, update, setdefault,
  pop, popitem, remove, discard, clear, register, `__setitem__`) on an object reached from a global `x` or an attribute
  `a` (`g:MOD:x`, or `c:*.a` / `g:*:a`); a function of the closure decorated with `lru_cache`/`cache` (its
  `cache:` cell); `file:` cells are kept when some function of the closure names a file-writing call (open, write,
  write_text, write_bytes, dump, mkdir, makedirs, copy, copyfile, copy2, copytree, move, rename, replace, save).
  The seed cells are the recorded writes of the seed tests that match one of these targets; from there the closure
  spreads as before (the added tests' writes spread in full).
- **V3:** V2 with one hop only (V1's rule on V2's seed cells).
- **V4:** V2 without `file:` cells under a temporary or build directory (a path with a component `tmp`, `temp`,
  `pytest-of-*`, `_build`, `build`, or under the system temporary directory), at the seeds and at every hop.

**C. Rule for the 40 cases (fixed now).** A variant goes on to the full 40 cases only if, on each of smoke cases 1-2,
it is complete (missed_visible empty) AND selects less test time than order in file. If none qualifies: stop, write
results/statedeps/SUMMARY.md with "not adopted", the smoke table and the diagnostic, and do not run the 40 cases. The
overhead limit of section 12 still applies to any variant that goes on.

**D. Overhead.** Where the plugin's time goes in touched mode: (1) from the recordings: the fingerprint scan time the
plugin writes (`scan_seconds`) against the measured extra time over the recorder alone; (2) one profiling run of smoke
case 2 (sphinx-9591) at its base with the plugin in touched mode and a timing wrapper (scan: module fingerprints and
cache checks; per-function byte-code analysis; the PY_START callback; the file audit hook; the rest), on the side slice
under the same rules as the smoke runs. Its record is not used for any selection; indicative only, not for any timing
table. Then: whether 25% is within reach, and by what change to the prototype (on its branch only).

## 13. Exploratory: failure-first ordering (user, 2026-12-21; added after the main results were seen; recorded before any number)

**Label: exploratory.** Stored data only: each tool's stored selection, the per-test base durations of the plain run,
the failing tests, and the trace (section 9f's pass for O2). No test runs, no change under src. No ordering is tuned on
any result; the list below is final. Runs on the PC side slice or the cloud, wherever the data is.

**Cases.** Every breaking case (at least one failing test at the change) of B1 scenario S, B1b, B3 (A, counted rows)
and held-out. Held-out is reported like the others and was not used to define anything here. Held-out rows are traced
for O2 only (section 9's audit does not use them, 9a).

**Tools.** ValueRTS v2.6.0 default; ValueRTS v2.6.0 with order in file ("default,F2"); testmon; NameRTS; EkstaP; the
traditional rule; the full suite (no selection). Each from its stored selection for the case (Track E's
selections_rerun for v2.6.0 and v2.6.0+order; the benchmark's stored selections for the others); a tool that ran the
full suite, or whose entry is not valid, is the full suite for this purpose and marked.

**Orderings of a tool's selected tests.**
- O0 collection order: the plain run's order (what each tool gives as it is).
- O1 shortest first, by stored base duration (the plain run's per-test time). Every tool.
- O2 ValueRTS only, from the trace: score = (distinct changed functions + distinct changed import-time keys the test's
  record reaches, own or linked, as 9f counts them) / base duration; highest first. Ties: tests that reach a changed
  function through their own record before those reached only through a fixture, file import or session target; then
  shortest first. A test selected by another rule only (data, always, shared, agent) has score 0. Duration 0 or
  missing: the project's smallest positive duration.
- OR oracle: a failing test first. A bound, not a tool.
- O2 for testmon: only if testmon's stored data gives, per test, the changed blocks it depends on; otherwise said so.

**Granularity (fixed now).** Primary: whole test files are ordered; a file's score is the best score of its selected
tests (O1: a file's key is its shortest selected test; OR: files holding a failing test first, then collection order),
tests inside a file keep collection order; this respects the one-process-per-file layout. Secondary: individual tests
ordered across files. Ties between files and tests not broken above keep collection order.

**Measures per case and tool-ordering.** T1: share of the full suite's test time (summed base durations of the
universe) spent up to and including the first failing test reached; failing tests = the case's confirmed failing tests
(visible rule; original beside). No failing test selected: not detected. D: detected within a budget of 1%, 5%, 10%
and 25% of the full suite's test time (yes/no). Selection seconds are not included (said with the results).

**Report per benchmark (B1 S, B1b, B3, held-out).** D at each budget as a count and share of cases; median and mean T1
over detected cases, with the number not detected.

**Primary comparison (fixed now).** ValueRTS default with O2 against testmon with O1, primary granularity, D at the 5%
budget: exact McNemar per benchmark, Holm over the four benchmarks. Everything else is descriptive.

**Stated with the results.** Ordering does not reduce the time needed to confirm that a change breaks nothing; that
cost is the test-time share already reported.

**Steps.** Smoke: 5 B1 cases, all tools and orderings, with the per-test order printed for one case to check by eye.
Then all cases. Output: results/stats/ORDERING.md and results/stats/ordering.json. D table and the primary comparison
sent to the user first.

## 14. Exploratory: tests that failed in the call phase during recording always run (user, 2026-12-24; recorded before any number)

Exploratory, decided after the main results were seen. Not a tool change: the frozen tool (proviso-v2.6.2, 47a42433)
is not changed, and no tag moves. Not chosen on held-out: held-out and B1c are not read for it. No verdict follows from
it unless the user gives one.

**Variant (callfail-always).** ValueRTS v2.6.2 as released (PROVISO_FIX unset), with one change in `_selection`
(impact.py 1405-1408 at proviso-v2.6.2): a test whose map entry has `"ok": false` is selected whenever the change
touches package code (`any_change = bool(funcs or module_level)`), exactly as an entry with `always` already is (set-up
failures: `unrecorded`, `always: true`). `ok` is the call-phase `report.passed` the recorder writes (covplugin.py:711,
685-689), so `ok: false` marks a call-phase failure and also a skip or xfail raised in the test body. An entry without
an `ok` field is not flagged. Fixture records, the other rules, the fallbacks and full-suite selections are unchanged;
when the change touches no package code (tests, data or pytest config only) the variant equals the default.

**Where it lives.** A side branch `explore/callfail-always` from proviso-v2.6.2, in its own worktree under
~/proviso-work, installed in its own venv. The change is behind a switch, `PROVISO_CALLFAIL_ALWAYS` (variant unless
"0"); with "0" the branch's selection is v2.6.2's. Not merged, not tagged.

**Default.** v2.6.2 as released: the branch with `PROVISO_CALLFAIL_ALWAYS=0`. Checked on every item against Track E's
stored v2.6.0 raw default selection (`<sc>.selections_rerun`, configuration `v2.6.0`; v2.6.2's selection code equals
v2.6.0's, the tag added only a recording step); every mismatch is reported.

**Items, from the stored recordings only (no test is run, no recording redone).** Track E's items and set-up
(v26_rerun.py through v262_rerun.setup, as abl262.py uses them): B1 608 pairs (scenarios S and F), B1b 295 instances
(R), B3 366 cases (A); the map each item's Track E row names, its base outcomes, confirmed failures, universe,
`b1.score` and the visible rule (B3: b3.session_visible). One selection per configuration per scenario.

**Measures, default against variant.**
- Complete cases: the selection holds every failing test. Visible rule first (no `missed_visible`), original beside
  (no `missed`). Per benchmark (B1 S main, B1 F beside), and per project for B1.
- Share of test time: `time_share` as b1.score gives it (plain-run durations of the selected tests over the
  universe's), mean and median over the scenario-items.
- Added tests: tests in the variant's selection (cut to the universe) and not in the default's, summed over items,
  and how many of them are plain-run skips or expected failures (they cost no time): from the plain run's skips file
  (`base_outcomes.json.skips`, test -> phase or kind) where the benchmark stores one (B1b sympy, B3). Where none is
  stored (B1, B1b except sympy), a skip reads as passed and the split cannot be made: said so, with the added tests'
  plain outcome (passed-or-skipped, failed, absent) and the time they add.
- Also: items where the variant's selection differs; cases the variant makes complete; full-suite selections
  (identical by construction).

**Output.** results/CALLFAIL_ALWAYS_REPLAY.md and .json, from research/v2/callfail_replay.py (committed before the
numbers).

## 15. Exploratory: breaking cases whose failing tests are all non-Python items (user, 2026-12-24; recorded before any number)

Exploratory, decided after the main results were seen (PAPER_CHECKS_1224 follow-ups: NameRTS's pygments misses are
lexer golden files). Outside every Holm family; raw p only. No verdict follows from it unless the user gives one.
Stored rows only; nothing is run; B1c is not read.

**Non-Python item.** A failing test id whose file part (the id before the first `::`, or the whole id when it has
none) does not end in `.py`: for example pygments' `tests/snippets/kusto/test_kusto.txt::` and `tests/examplefiles/...`
items, made by a conftest's `pytest_collect_file`, or doctest items of `.rst`/`.txt` files. NameRTS and EkstaP cannot
select such an item whatever the change: their test files are the `*.py` files named `test_*` or `unittest_*` under a
`tests`/`testing` directory (NameRTS f1acdae `src/utils.py` 124-152 `is_test_file_pytest`, 154-160
`collect_all_heuristic` over `rglob('*.py')`; `src/framework.py` 40 `all_test_paths`, and EkstaziP's selection is cut
to it at 383), and the harness keeps the universe tests whose file the tool selected (b1.py 448-449 NameRTS, 474
EkstaP). A `.py` test file outside that heuristic is *not* in this class (reported beside, as a count, if any).

**NP case.** A breaking case (the paper's case set, rowset v2.6.0 as namerts_paired.py: B1 scenario S, held-out S,
B1b R, B3 A counted) whose every confirmed failing test is a non-Python item. Defined from the failing tests alone,
the same for every tool.

**Table, per benchmark and tool** (ValueRTS v2.6.0 Track E rows, testmon, NameRTS final rows as NAMERTS_FINAL.md,
EkstaP): breaking cases, NP cases; and on all breaking cases and on breaking cases without the NP cases: complete
(no failing test missed) and no failing test selected (every failing test missed), visible rule main, original beside
where the stored entry carries it. A tool with no counted entry on a case (did not run, error) is left out of that
tool's counts, as stats_ab.value does.

**Paired tests, recomputed on the reduced set.** The stored test, unchanged: stats_ab.a1 (complete cases, exact
McNemar on the discordant pairs, `binomtest(min(b, c), b + c, 0.5)`), visible rule, as namerts_paired.py (NameRTS's
final rows) and paper_checks.with_rowset("v2.6.0") (EkstaP) ran it: ValueRTS against NameRTS and ValueRTS against
EkstaP on B1 (breaking pairs), B1b and B3, each on the full set (reproducing the stored figures, a check) and on the
set without NP cases. Held-out has no stored A1; its counts are given only.

**Also (user, same day), cause class in Part 2 (section 8).** stats_causes.py gets the class "failing test is not a
Python test file, which the tool does not treat as a test", applied to NameRTS and EkstaP only, to a case where every
missed failing test (visible rule) is a non-Python item as above. It is checked first, before the stored case-level
counts (rule 1) and the per-test evidence (rule 2), and takes the whole case. testmon (a pytest plugin, which collects
such items) and ValueRTS are not given it.

**Output.** results/NONPYTHON_FAIRNESS.md and .json from research/v2/nonpy_fairness.py (committed before its numbers),
with a section on NameRTS's 11 B3 cases with a session-level collection failure (PAPER_CHECKS_1224_FOLLOWUP item 3).

### 15a. Part 2: B3 cases with a session-level collection failure (user, 2026-12-24; added before the regeneration)

(Added by a helper on 23-24 Dec without being asked for; kept, approved by the user on 24 December 2026.)

In stats_causes.py, a B3 case whose row has `collect_failure: "session"` (the patched package does not import, so
every test file fails to collect; b3.py's causal rule has already traced it to the patch: the base collects, the
patched collection fails twice) gives every missed test of that case the cause "file that fails to import or collect",
as rule 2a does for a test file that fails to collect on B1. Checked after the non-Python rule and before the stored
B3 diagnoses. It concerns the cases where the tool selected nothing (the stats_causes.py fix of the same day); a tool
that selected anything sees the session's error and has no miss there.

## 16. Exploratory, post hoc: causes of the incomplete B1c breaking cases (user, 2026-12-24 ~19:50Z; after B1c was scored)

Not part of B1c's declared tests: H1 and H2 stand as scored once (SCORE_20261224.md) and nothing here changes a scored
row, map or database (all read-only; testmon databases are read from copies). **Order of work, stated plainly:** the
helper read the stored evidence of the 19 cases (diffs, testmon records, ValueRTS maps, S outcomes) before this section
was written, so the rules below were written knowing those cases; they are descriptive and post hoc.

**Cases.** H1's breaking pairs (freeze_20261224.json, read through b1c_score_20261224.load) where ValueRTS or testmon
is incomplete under the visible rule (stats_ab.value): 15 only ValueRTS complete, 3 only testmon complete, 1 neither;
the original rule's status is shown beside. Per case: project, commit, the freeze's change class (import_time_class),
the changed lines' kind (from the parent's and the commit's AST: function body, def line, decorator, class-level
statement, module-level assignment / import / statement, docstring, comment, blank), and the failing tests missed by
the incomplete tool (missed_visible of the scored row). Scenario S keeps test files as at the parent, so only changed
non-test files are causes.

**testmon record.** The scored testmon row's database (the freeze's db path). For each missed test and each changed
non-test .py file: whether the test's record holds any block of the file, and whether it holds a block that the change
alters (testmon 2.2.0's own block checksums, testmon.process_code, of the file at the parent and at the commit; a
recorded checksum absent from the commit's set is a changed block). Also the number of other tests whose records hold
a changed block (same test file named).

**ValueRTS record.** The scored ValueRTS row's map (covmap.json): the test's entries, their recording outcome (`ok`),
the recorded functions in changed files (def lines checked against the changed functions), its fixtures (`fx`).

**Cause, first rule that applies** (classes as on B1, plus ValueRTS's call-phase class):
1. removed name: a changed non-test file removes or renames a name that a file kept at the parent references (git grep
   at the parent), and the failing id fails as a whole file in the S outcomes. Established when both are shown.
2. file that fails to import: the failing id fails as a whole file in the S outcomes (rule 1 not shown). Established.
3. failed in the call phase during recording (ValueRTS only): the map entry's `ok` is false. Established.
4. subprocess: the test, or a helper in its own file that it calls, starts processes (ProcessPoolExecutor,
   multiprocessing, subprocess, sys.executable), and the record holds no changed block. Established when the record
   holds no block of the changed file at all; likely when it holds other blocks of it.
5. data file: (a) the test (or a helper / fixture of its file) names a data file that the change deletes or renames, or
   (b) the test reads the package's source files as text (os.walk / glob with open / read_text): established; (c)
   ValueRTS: the record holds a changed non-Python file and no changed Python function: likely.
6. fixture credited to another test: the test uses a module- or session-scoped fixture of the project (ValueRTS map
   `fx`), other tests of the same file hold a changed block, and the test's record holds none. Established.
7. import-time value: the record holds no block of any changed file, and the change in those files includes module- or
   class-level lines. Established when every changed line of those files (other than blank / comment) is module- or
   class-level; likely otherwise.
8. not diagnosed: none of the above; the evidence found is listed.

**Output.** research/v2/b1c_causes_20261225.py (committed before its output) -> results/b1c/CAUSES_B1C_20261225.md and
.json: one row per case, then a count by cause per tool (cases and missed tests), each marked established or likely.
Labelled "Exploratory, post hoc diagnosis (not part of the declared tests; H1/H2 unchanged)".

### 16a. Two rule changes after a trial run (helper, 2026-12-24 ~20:30Z; before any committed output)

A trial run of the script, with its output written only to /tmp and not kept, showed two problems with section 16's
rules. Both are fixed here, before the committed run:
- **Rule 6 was too broad.** It fired on any session fixture used by every test of the project, such as dask's
  `allow_distributed_async_clients` and datasette's `check_actions_are_documented`. It is narrowed:
  - **Applies when:** the test uses a module-scoped fixture instance (`<name>@<test file>[0]` in the map's `fx`);
    tests of its file that share that instance hold a changed function, in their own records or their fixtures'
    records; and neither the test's own record nor its own fixtures hold one.
  - **Established** when the shared fixture's name says it holds a shared result or cache. **Likely** otherwise.
- **New rule 7a, checked before rule 6.** "Import-time value" is established when the test enumerates a module's names
  (`dir(`), the change adds names bound at module level in a changed file, and the record holds no block of the
  changed files.

The other rules are unchanged. Case selection and output are unchanged.

## 17. Exploratory: what ValueRTS's "always-run for other reasons" tests are, loguru, pylint, datasette (user, 2026-12-23 ~19:05Z; recorded 2026-12-25 before any number of this breakdown)

The request (user, 23 Dec): from the item 4 table of 23 Dec (NIGHT_WATCH_1221.md 2026-12-23T19:03Z, "tests with no
usable record"), column "always-run for other reasons", say for loguru, pylint and datasette what these tests are (no
map entry, parametrised ids that differ between runs, tests generated at collection, other), with counts and the three
largest groups by time. Stored maps only. No definition was written down before; this section is it. Script:
`always_run_1225.py`, committed before its numbers.

**Data** (item 4's): every row of results/b1/<project>/rerun-v2.6.0/rows.jsonl with status ok, scenarios S and F
whose proviso entry has a selection and no timeout; the row's map (`rerun.map`); the v2.6.0 selection (the
`selections_rerun` side file, key "v2.6.0"; None = full suite); the plain run's `base_outcomes.json` beside the map;
the row's `universe_s`.

**The column** (item 4's definition): a test of a map whose entry is not `unrecorded` (set-up failed or never
reported; those are item 4's "set-up failures" column) and either (own) its own `always` flag is set, or (fixture) one
of its fixture keys is an `always` key of the map's `__fixtures__`. The recorder (covplugin.py) sets `always` when the
test, or a fixture it ran, started a subprocess whose program can run the package's code (a Python interpreter,
pytest, a shell, a launcher, a command named after the package) or whose arguments it could not read, launched a
multiprocessing process or forked without a worker record, or a worker's record could not be merged. The map does not
store which of these happened.

**Kinds**, each selected test one kind, first match:
1. *own*, split by static evidence in the test file at the row's parent commit (git show; "likely", not established):
   *subprocess* (the file uses subprocess / Popen / sys.executable / os.system / pexpect), *process/fork*
   (multiprocessing / Process( / os.fork / process pools / concurrent.futures / joblib), else *reason not established*;
2. *fixture* (the always fixture keys are listed);
   (1 + 2 = the column; it is checked against item 4's mean / median, loguru 8.436 / 11.546%, pylint 6.722 / 7.885%,
   datasette 6.882 / 7.605%; a difference is reported, not adjusted.)
3. beside the column, the user's other kinds, which the column cannot hold by its definition (a test with no map
   entry has no flag) but which the tool also always runs (impact: a test the map does not know runs):
   *nomap-param*: a selected universe test with no map entry, a parametrised id ("[...]") whose function has map
   entries with other parameters (ids that differ between runs); *nomap-gen*: no map entry for its function at all
   (generated at collection, or not seen at record); *nomap-other*.

**Time**: summed plain-run base seconds of selected tests that passed in the plain run, over `universe_s`, per
scenario (a full-suite selection counts 0, item 4's rule); mean and median over scenarios. **Groups**: test file plus
function, parameters dropped; the three largest by mean share, per kind and for the column. Beside: the number of
tests in every non-full selection of the project. Output: results/stats/ALWAYS_RUN_1225.md and
results/stats/always_run_1225.json.
