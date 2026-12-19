# v2.6 fix round (decision of 2026-12-16)

**Decision (user, 16 Dec):** one fix round. The freeze at v2.5.1 is lifted for this round only, under the rules below.
v2.5.1 and all its results stay untouched as the frozen version; the paper reports both versions.

## Rules (user, verbatim in substance)

- Work on a new branch and a separate worktree with its own install. Nothing that the running jobs use (the v2.5.1
  checkout, the harness copies, any environment) changes. Running jobs keep going.
- Each fix is its own commit, behind its own switch, with a small test that reproduces the case it targets. With every
  switch off, the new code must give exactly the v2.5.1 selection on every stored pair checked (the count is stated).
  The tool's own test suite passes.
- No recorder change. Selection side only (impact.py, importstate.py and what they call at selection time).
- Held-out projects are not used to develop or choose fixes. They are run once, after the version is tagged.
- One round, one tag (proviso-v2.6.0), then frozen again. Anything found afterwards is diagnosed and reported only.

## Ship rule (fixed 2026-12-16, before any code)

A fix ships only if:
- (a) it makes no complete case incomplete, and
- (b) alone it raises the mean share of test time on the B1 development projects by at most **3 percentage points**.

The version as a whole may raise that mean by at most **5 points**. A fix that fails (b) is reported with its numbers
and left out. The user decides borderline cases; the thresholds are not adjusted.

## The fixes

| Fix | What it changes |
|---|---|
| F1 | Pylint base copy: export the repository's top-level files with the package directories, so the base snapshot sees the same config files. Only this half; the "<unknown> on both sides" change is not in this round unless F1 alone leaves pylint at the full suite (then the user is told). |
| F2 | Order-in-file rule (sympy's cache): when a test's record holds a changed function, also select the tests of the same test file that come later in recording order than the first such test. A general rule for every project. |
| F3 | Module-level dunder names compared, except `__file__`, `__cached__`, `__loader__`, `__spec__`, `__builtins__`, `__path__`. |
| F4 | Changes outside function bodies, by kind. A changed signature counts as a change to that function. A method added or removed, or a class attribute changed, selects the tests whose record ran code of that class. Only when no narrower target exists, the tests that ran code of the file. A module that no longer imports keeps today's full-suite behaviour. |
| F5 | Name collision in test-side imports (the datasette `cli` case): resolve a name to the module it is imported from before matching; fall back to today's match when unsure. |
| F6 | Compact map loader, only if the memory measurement (VALUERTS_MEMORY.md) shows ValueRTS's own selection peak above 4 GB on sqlalchemy. It must give identical selections; it is exempt from rule (b). |

## Schedule

- **Track A** (now, side slice, stored data only): simulate F2 and F4 as written, as FIX_ESTIMATE Part 3 did, on B1,
  B1b and B3 (not held-out). Report cases completed, any case the broad rule completed that the narrow one does not,
  and the change in share of tests and time per project. Appended to FIX_ESTIMATE.md as a section marked simulation.
- **Track B** (now, in parallel): implement F1, F3 and F5 first, then F2, then F4. Track A's numbers adjust F2 and F4
  before they are measured.
- **Track C** (as each fix is ready, side slice): measure the fix alone, with the real code on the stored maps of the
  B1 development projects, B1b, and B3's 24 incomplete cases plus a seeded sample of 60 complete cases. Report against
  the ship rule. Sympy and sqlalchemy pairs wait for the main slice.
- **Gate:** one table to the user, one row per fix: cases completed, cases made incomplete, mean and median share of
  test time before and after per benchmark, ship or not by the rule. The user confirms the set. **No tag before the
  user answers.**
- **Track D** (after the gate): tag proviso-v2.6.0, record the commit, freeze.
- **Track E** (right after the tag): rerun ValueRTS selection and scoring on everything from the stored recordings:
  - the side slice for most projects at once;
  - the main slice for sympy and sqlalchemy as it frees up;
  - held-out once, as the check that nothing got worse;
  - B1b sympy's 25 instances as soon as their v2.5.1 recordings exist.

  New rows are written beside the v2.5.1 rows, never over them.
- **Track F** (when E is done; scope changed 2026-12-17, see "Track F, changed plan" below): ValueRTS's selection
  timing for the new version in a short quiet slot. Then every report
  is regenerated with both versions side by side (B1, held-out, B1b, B3, import-time split, cost, misses), stating
  which cases motivated which fix. The ablation stays v2.5.1's unless the user asks.

Running jobs keep their place and are not delayed: the sqlalchemy tool rerun, the sympy redo, B1b sympy on v2.5.1, the
memory measurement, sqlalchemy's ablation and NameRTS isolation. Where the round and a benchmark job compete for the
main slice, the benchmark job goes first.

## Status

- 2026-12-16: decision recorded. No code written yet.

## Decisions after Track A (user, 2026-12-16)

- **Default set: F1, F3, F5 and F6.** F6 is in because its condition is met: ValueRTS's own selection peak on
  sqlalchemy is 3,836–4,540 MB PSS, above 4 GB on 6 of 10 selections (VALUERTS_MEMORY.md, 6f291835). Each fix is
  measured alone against the ship rule.
- **F2 (order-in-file) is an optional mode**, implemented behind its switch and off by default. It does not ship in the
  default set: the simulation puts it far over the +3 pp limit, and the limit is not changed. Every benchmark reports
  two configurations, "default" and "default + order-in-file", so Track E runs selection twice. F2n is not used.
- **F4 is dropped in both forms and not implemented.**
  - Simulation (FIX_ESTIMATE.md Part 5, 52d58cdf), change in mean share of test time:

    | Form | B1 | B1b | B3 | B3 cases completed (of 24) |
    |---|---|---|---|---|
    | F4 as written | +6.6 pp | +3.1 pp | +2.1 pp | 1 |
    | F4n (no file target for module-level statements) | +3.4 pp | +1.1 pp | +0.5 pp | 1 |

  - **Reason:** it completes 1 case, and both forms are over the +3 pp limit alone on B1.
  - The code written before the decision is kept outside the repository and was never committed
    (~/proviso-logs/v26-wip-20261216/impact_f4_dropped.patch).
- **F3 and install-generated values, option (a).**
  - A module-level dunder is compared unless its value comes from a module file that git does not track (an
    install-generated file such as _version.py).
  - **Detection.** Before each snapshot the tool lists the tree's untracked .py files with
    `git ls-files --others -- '*.py'` (ignored files included; an export has none). In the snapshot process, a dunder
    is skipped when its value is the very object one of those modules holds, as in
    `from ._version import version as __version__`. None, booleans and numbers are never matched. A dunder skipped on
    either side is compared on neither.
  - Every dunder skipped this way on the benchmarks is listed in the gate report.
- **The suite rule.** The suite must pass with every switch off. With a fix on, the only failures allowed are
  exact-selection tests that the fix is meant to change. Each is listed and updated with its reason in that fix's
  commit. Any other failure blocks the fix.
- **The sqlalchemy ablation** runs after B1b sympy ends.
- **The gate:** one table, one row per fix and a separate row for the F2 mode. **No tag before the user answers.**

## Status (2026-12-16 ~08:40Z)

- **Committed on v26-round:**
  - F1 1422eb22.
  - F5 7403035c.
  - F2 097906fd. Its 14 exact-selection tests were updated in c8d2dbde: with the switch on they expect F2's later
    tests of the same file. They are in test_impact (4), test_incremental (4), test_v22_agent (5) and
    test_v23_files (1).
  - F3 868585d0, with the untracked-file rule.
  - F6: below.
- **Suite:** passes with every switch off, and with each of F1, F2, F3 and F5 on.
- **Track C:**
  - Scripts: research/v2/v26_eval.py (b9094a7e, b76f97b4, 8a925510) and v26_write.py (3de8b063).
  - The side slice runs every project except sympy, sqlalchemy and dask, which wait for the main slice. dask is tried
    on the side slice last.
- **F6 committed: 72496f9b.** The full suite passes with every switch off and with each of F1, F2, F3, F5 and F6 on: 382
  passed each (~/proviso-logs/v26-tests.log, 08:23-08:39Z).
- **Pilot.** A loguru pilot on uncommitted code gave the stored selection on 56 of 56 scenario rows with every switch
  off. Its records are kept apart in v26eval-pilot-20261216 and not reported. Track C starts from the committed code.

## Decisions of 2026-12-16 ~11:00Z (user)

- **Track C's sympy and sqlalchemy items** (B1 sympy, B1 sqlalchemy, B3's 37 sympy cases) run after B1b sympy and
  the sqlalchemy ablation. Benchmark jobs go first, and no measurement is worth risking a memory kill on B1b.
- **Preliminary gate table** when the side queue ends: the development projects without sympy and sqlalchemy, B1b
  and the non-sympy B3 sample, marked preliminary, with the ship rule applied to that part
  (`v26_write.py --preliminary`: results/V26_GATE_PRELIMINARY.md, results/v26/gate_preliminary.json; it lists what is
  not measured yet).
- **Final gate table** when sympy and sqlalchemy are in (`v26_write.py` refuses to write it before every counted row
  is measured). The user confirms the set on the final table only; nothing is tagged before that.
- **F6** goes into the default set only if the memory measurement shows ValueRTS's own selection peak above 4 GB on
  sqlalchemy; until then it is measured as a separate switch (its own row). The measurement (VALUERTS_MEMORY.md,
  6f291835, v2.5.1): 3,836 to 4,540 MB PSS, above 4,096 MB on 6 of 10 cold selections; VmHWM 3,904 to 4,317 MB, above
  on 6 of 10. F6 changes no selection, so the default set's numbers are the same with or without it.
- **Track E is prepared before the tag** (scripts, row layout, report generator), committed before any numbers.

## Track C: harness fix (2026-12-16 11:25Z)

- The identity check found it: with every switch off, 28 of pvlib's 100 scenario rows differed from the stored
  v2.5.1 selection. B1's import-time snapshot ran in venv-v26's interpreter, which cannot import pvlib's
  dependencies. With the project's interpreter (b1run.sh's) the v2.6 src, all switches off, gives the stored selection.
- Fixed in fe4f780c (B1 in the project's interpreter; each record names it) and d89f7eb3 (B1b's tree as the v2.5.1
  redo built it). The pvlib and pygments records made before are kept apart (v26eval-wrongpy-20261216) and not
  reported. The side queue restarted at 11:29Z from pvlib (lanes/v26queue2.sh, 4a37b132).

## Track E, prepared (2026-12-16)

- **What it does.** Right after the tag, ValueRTS's selection and scoring are redone on every benchmark from the stored
  recordings (maps, base outcomes, confirmed failures). No test is run and nothing is recorded again. Each item gets
  three selections in one tree:
  - `check`: every switch off. It must give the stored v2.5.1 entry: raw selection, selected, files, time, missed
    tests, visible misses and SafeR counts. The result is kept in the row (`rerun.check`).
  - `v2.6.0`: the default set as released.
  - `v2.6.0+order`: the default set with F2's order-in-file mode.
- **Rows** are written beside the v2.5.1 rows, one file per configuration:
  - `rerun-v2.6.0/rows.jsonl` and `rerun-v2.6.0-orderinfile/rows.jsonl`,
  - under results/b1/<project>/, results/heldout/b1/<project>/, results/b1b/ and results/b3/.
- **Row layout.** Each row is the v2.5.1 row with only ValueRTS's entry replaced:
  - B3 also gets its `b3` summary for ValueRTS.
  - The ablation and old-version entries are dropped.
  - `format` ends in /2.6.0, and `proviso` names the tag and its switches.
  - `rerun` gives the source row, the map, the interpreter and the check.
  - Raw selections go to side files.
  - The folders are not named valuerts-*, because existing scripts read valuerts-*/rows.jsonl as rows of a
    ValueRTS-only redo.
- **Which rows.** Every v2.5.1 row with status ok and a ValueRTS entry, whatever its inclusion:
  - B1: abl251.v251_rows.
  - Held-out: all six projects. Each selects in the network namespace its rows ran in, with its generated files.
  - B1b: the redo rows plus the rows run in full on v2.5.1 (sympy).
  - B3: reproduced cases.
  - Reports count rows as the v2.5.1 reports do.
- **The switches** for each configuration come from results/v26/release.json, written at the tag
  (`v26_rerun.py release`). Every run first checks that:
  - the tag's commit is the worktree's HEAD;
  - src/ is clean;
  - dc_engine comes from that worktree.
- **Order.**
  - Side slice, lanes/v26e_queue.sh: B1 without sympy, sqlalchemy and dask; held-out; B1b and B3 without sympy; then
    dask.
  - Main slice, lanes/v26e_main.sh, when the benchmark jobs there are done: B1 sympy, B1 sqlalchemy, B3 sympy, B1b
    sympy. Then the report.
- **Report.** results/V26_RESULTS.md (`v26_report.py`) has three columns per benchmark: v2.5.1, v2.6.0 and
  v2.6.0 + order-in-file. Every column covers the same rows.
  - Per project: the rows with a visible miss and the missed tests, with the original rule beside; the mean and
    median share of test time; full-suite selections.
  - Also: the check counts and F3's skipped dunders.
  - The other reports (import-time split, cost, misses) are regenerated with both versions in Track F.
- **Committed before any numbers:** v26_rerun.py 2ff2230d, v26_report.py f095424e, lanes/v26e.sh 65c39797,
  lanes/v26e_queue.sh 70c9e66d, lanes/v26e_main.sh a8b6488a (and v26_write.py's preliminary mode 13d61528).
- **Dry run (test mode, scratch output, test release from the current v26-round head, not reported).** The all-off
  check gave the stored v2.5.1 entry on 16 of 16 scenario rows:
  - pvlib, 3 pairs, including the 2 that differed before the interpreter fix;
  - pylint, 1 pair (its map's ids renamed as the redo did);
  - held-out urllib3 and boto3, 1 pair each, inside their network namespaces;
  - B1b pytest, flask and xarray;
  - B3, 1 xarray case.
- **Disclosed: held-out seen early.** The dry run also made the v2.6 selections on those 2 held-out pairs, and its
  log shows them: on boto3 the default set selects 1,626 tests where every switch off selects 52. Held-out is not to
  be looked at before the tag. Nothing was chosen or changed because of it. The scratch records are not reported.
  Track E's held-out run after the tag is the one that counts.
- **Open for Track D: how the tag turns the default set on.** Today a fix is on only when PROVISO_FIX lists it.
  Track E does not depend on the answer: it takes each configuration's switches from release.json.
- **Suite with the sets together** (~/proviso-logs/v26-tests.log, 11:37-11:51Z, head 72496f9b, clean):
  - The default set F1,F3,F5,F6: 382 passed.
  - The default set + F2, first run: 381 passed and 1 failed, the recorder's fork-server timeout test
    (test_record_speed). No recorder code reads the switches; only impact.py and importstate.py do.
  - That test alone, rerun: 3 of 3 passed with the set + F2, and 3 of 3 with every switch off.
  - The full suite with the set + F2, rerun: 382 passed.

## Decisions of 2026-12-16 ~12:30Z, and what was done

User:
1. **Default set in v2.6.0.** It is on unless switched off. F2 (order-in-file) is opt-in. This is one small commit
   with its own test, before the tag. The per-fix switches stay.
2. **F6 goes into the default set** (its condition is met: highest peak 4,540 MB, above 4,096 MB), provided Track C
   shows identical selections on every item and its memory and time are reported before and after. It stays exempt
   from the +3 pp rule.
3. **The held-out pair seen early:** nothing is chosen, changed or investigated because of it before the tag,
   including which fix caused it. The ship rule runs on the development projects only. The gate table adds, per
   fix, the 5 development pairs with the largest increase in tests selected, with the tool's reason for each.
4. **Schedule.** B1b sympy can go to two workers at an instance boundary, with the freed memory used for Track C's
   sympy and sqlalchemy items, one at a time, under the memory guard. That is done only if it brings the final gate
   table at least 12 h earlier; the estimate comes first. The sqlalchemy ablation goes last, after the fix round's
   main-slice work.
5. The gate table states, per benchmark, how many rows the every-switch-off check covered and that all matched.

Done:
- **The default set (1).** Commit cff3f9e9 on branch v26-default (worktree ~/devmap-v26d), cut from v26-round
  72496f9b.
  - The switch is read the same way in impact.py and importstate.py:
    - PROVISO_FIX unset: F1, F3, F5 and F6 are on.
    - Set: its items are read in order, starting from none on. "default" adds the set, "none" clears it, "Fn"
      adds a fix and "-Fn" removes one.
    - So "" or "none" gives v2.5.1's selection, and "default,F2" gives the set with order-in-file.
  - Its test is tests/test_v26_default_set.py.
  - **Why a branch of its own.** Track C runs from ~/devmap-v26 and re-reads importstate.py for every snapshot, so
    the change is not put there while Track C runs. v26-round is fast-forwarded to it once Track C's runs on
    ~/devmap-v26 end, before the tag.
  - **Track C's numbers do not depend on it.** Every configuration sets PROVISO_FIX explicitly, and "" means none
    before and after the change.
  - **Suite** (~/proviso-logs/v26-tests.log, 12:36-12:57Z): unset 385 passed (3 runs), "" 385 passed and
    "default,F2" 385 passed.
    - One earlier unset run had 1 failure: test_incremental UpdateTest
      test_matches_a_fresh_recording_and_keeps_unaffected_files.
    - That test alone passed 4 of 4 (unset, "default", and the set listed explicitly).
    - The two full reruns unset passed. It is intermittent, like the recorder timing test before.
- **The gate additions (3, 5), committed before numbers:**
  - v26_explain.py dd7fe343: the pick rule is fixed in the script. It selects the chosen pairs again to keep the
    tool's own reason: the full-suite reason, or its impact report, plus order-in-file and the import-time values
    that change only with the fix. Each must equal Track C's selection.
  - v26_write.py 6fdb6a82: the identity check as a table per benchmark, and F6's two conditions.
  - Tested in a scratch folder on 2 pvlib picks; both matched Track C's selection.
- **F6 before and after (2), committed before numbers:** v26_f6mem.py 2d7fe823. It uses valuerts_memory.py's 5
  pairs, with every switch off and F6, in fresh processes, alternating which goes first. It is a main-slice item
  (the off process peaks near 4.5 GB).
- **Schedule estimate (4).** B1b's workers have fixed sympy version groups: worker 1 has 10 instances left, worker 0
  has 7 and worker 2 has 5. At 3.3-3.9 h an instance, B1b ends about 17 Dec 21:00Z with 3 workers. Two workers
  need a restart that splits the groups 10/9, and B1b then ends about 18 Dec 01:30Z. The final table also needs
  Track C on B1b sympy's instances, so it cannot come before B1b ends.
  - A, as now: final about 18 Dec 17:00Z.
  - B, two workers: about 18 Dec 02:30Z (~14.5 h earlier).
  - C, 3 workers, with Track C's main-slice items starting when worker 2 finishes its groups (~17 Dec 03:40Z): about
    17 Dec 22:00Z (~19 h earlier).
  - Sent to the user; nothing changed on B1b until they answer. Nothing starts the ablation after B1b
    (slot_1216.sh ends with B1b).

## Decisions of 2026-12-16 ~13:45Z, and what was done

User:
- **Option C.** B1b sympy stays at three workers. Track C's sympy and sqlalchemy items start when worker 2 finishes
  its last group, in the memory it frees. There is no restart of B1b. A Track C item pauses first if memory gets
  tight, never B1b. The ablation stays last.
- **The default-on change** stays on v26-default until Track C no longer reads ~/devmap-v26, then it is merged
  before the tag. The gate table says which commit each Track C number came from.
- **The two intermittent tests** (the recorder's fork-server timeout test, the incremental-update test) are run 50
  times with every switch off and 50 times with the default set before the tag.
  - Same failure rates: they are recorded as flaky tests that predate the round.
  - Different rates: stop and tell the user.
- The preliminary table goes out when the side queue ends. The final one goes out when sympy, sqlalchemy and B1b
  sympy are in.

Done:
- **Main-slice launcher:** lanes/v26c_main.sh ae9e042a, in tmux v26c, from 13:55Z.
  - It waits for B1b's `--worker 2` process to exit; B1b is not touched.
  - Then, one at a time: B1 sympy, B1 sqlalchemy, F6 before and after (v26_f6mem.py), B3 sympy.
  - After the side queue: B1b sympy, again every 30 min while B1b runs and once after it ends. Then the explain
    pick and run, then the final v26_write.py.
- **Memory guard:**
  - An item starts only with MemAvailable >= 7,500 MB.
  - While it runs, its unit is frozen below 2,500 MB (a GUARD EVENT line) and thawed at 4,500 MB.
  - Units have OOMScoreAdjust=1000, so the kernel takes a Track C item first.
  - MemoryMax 6G, CPUQuota 100%, Nice 19, CPUWeight 1, idle IO.
  - Freezing a user unit was tested (systemd 255): the unit stays active and does not advance until thawed.
- **Preliminary-table launcher:** lanes/v26c_after_side.sh cdc4cf3e, in tmux v26after. When v26queue2 logs "side
  done", it runs the explain pick, explains the side-slice projects and writes the preliminary table, on the side
  slice.
- **Commits per number:** v26_write.py d0d8d643 has a table of the src commit per benchmark and project.
  v26_explain.py 045633e5 records its src commit.
- **Flaky-test runs** started 13:52:33Z (unit v26flaky, side slice, ~/devmap-v26d at cff3f9e9).
  - Each test runs with PROVISO_FIX="" and unset, alternating, 50 rounds.
  - Log: ~/proviso-logs/v26-flaky.log; script: ~/proviso-logs/bin/flaky50.sh.

## Flaky-test runs: first counts (2026-12-16 13:52:33Z to 14:08:37Z)

Code: ~/devmap-v26d at cff3f9e9, clean (`dirty=0`). Side slice. 50 rounds; in each round each test ran with every
switch off (PROVISO_FIX="") and then with the default set (PROVISO_FIX unset). Only pytest's summary line was kept.

| Test | Every switch off | Default set |
|---|---|---|
| Recorder timing test (test_record_speed.py::RecordSpeedTest::test_fork_server_handles_timeouts_like_subprocesses) | 0 of 50 | 2 of 50 (rounds 17 and 22, "1 failed") |
| Incremental-update test (test_incremental.py::UpdateTest::test_matches_a_fresh_recording_and_keeps_unaffected_files) | 0 of 50 | 0 of 50 |

- The rates differ (2 against 0), so per the rule nothing was recorded as flaky and the user was told.
- The round changed only src/dc_engine/impact.py and importstate.py. src/dc_engine/record.py and
  tests/test_record_speed.py are identical at proviso-v2.5.1 and cff3f9e9, and record.py imports neither changed
  module.
- The timing test sets a 0.3 s file timeout against a test that sleeps 0.5 s.

## Decision of 2026-12-16 ~17:20Z (user): the timing test again, with a base rate

- The timing test only, three arms, interleaved, on the side slice, keeping the full output of every failure:
  - 200 runs with every switch off (PROVISO_FIX="") on cff3f9e9;
  - 200 runs with the default set (PROVISO_FIX unset) on cff3f9e9;
  - 200 runs on the untouched proviso-v2.5.1 tag (base rate).
- Decision rule, fixed before the runs: Fisher's exact test, two-sided, default set against every switch off.
  - p < 0.05: stop and tell the user; a cause is looked for before any tag.
  - Otherwise: record it as a timing-dependent test that predates the round, with all counts (the 2 of 50 against
    0 of 50 included), the failure messages, and why the recorder code cannot differ between the settings.
- Whatever the result, every failure message is read. If any failure is not the timing assertion, stop and tell
  the user.
- Nothing else changes.

## Timing test: 3-arm rerun (2026-12-16 17:21:14Z to 17:44:59Z) and the outcome

Script lanes/flaky200.sh c9a2830c (committed before the run), unit v26flaky2, side slice (CPU 5, idle CPU and IO
priority, nice 19, MemoryMax 2G). 200 rounds; the arm order rotated each round. Every worktree was clean
(dirty=0): ~/devmap-v26d at cff3f9e9 for off and default, a fresh worktree ~/devmap-v251-flaky of proviso-v2.5.1
(6de5486a) for the base rate. Log: ~/proviso-logs/v26-flaky200.log; full output of each failure:
~/proviso-logs/v26-flaky200/<round>-<arm>.txt.

| Arm | Runs | Failures |
|---|---|---|
| Every switch off (PROVISO_FIX="") | 200 | 1 (round 176) |
| Default set (PROVISO_FIX unset) | 200 | 3 (rounds 5, 46, 144) |
| proviso-v2.5.1 tag (base rate) | 200 | 1 (round 158) |
| First run, every switch off | 50 | 0 |
| First run, default set | 50 | 2 (rounds 17, 22) |

- **Rule (fixed before the run):** Fisher's exact test, two-sided, default 3/200 against off 1/200: **p = 0.623**,
  not below 0.05.
  - For information only (not the rule): first and second runs pooled, default 5/250 against off 1/250, p = 0.216.
- **Failure messages:** all five are the same assertion; with the times removed the five outputs are byte-identical.
  - `tests/test_record_speed.py:103: self.assertTrue(m["tests/test_slow.py::test_slow"].get("unrecorded"))`
    gives `AssertionError: None is not true`.
  - So test_slow (sleeps 0.5 s) was recorded although the file timeout was 0.3 s. There is no other error, so no
    failure is something other than the timing assertion.
  - The first run's two failures kept only pytest's summary line ("1 failed").
- **Why the recorder code cannot differ between the settings:**
  - The round changed only src/dc_engine/impact.py and importstate.py, the only src files that read PROVISO_FIX.
  - src/dc_engine/record.py and tests/test_record_speed.py are identical at proviso-v2.5.1 and cff3f9e9.
  - record.py imports neither changed module, and the test exercises only the recorder.
  - The untouched v2.5.1 tag fails the same way (1 of 200).
- **Recorded:** the recorder's fork-server timeout test is a timing-dependent test that predates the round.
- **The incremental-update test** passed 50 of 50 with each setting in the first run. Its one failure was in a full
  suite run with PROVISO_FIX unset, then it passed 4 of 4 alone and in two full reruns. It is recorded as
  intermittent and predating the round on the user's first rule (same rates, 0 and 0).

## Timing test: what each failure was (user, 2026-12-17)

- **The 5 failures of the 600-run rerun** (default rounds 5, 46, 144; off round 176; v2.5.1 round 158): each
  full output (~/proviso-logs/v26-flaky200/<round>-<arm>.txt) was read. Each is the timing assertion and nothing
  else:
  - one failure, `tests/test_record_speed.py:103`, `self.assertTrue(m["tests/test_slow.py::test_slow"].get("unrecorded"))`,
    `AssertionError: None is not true`;
  - no error, no other assertion, no other test;
  - with the times removed, the five outputs are byte-identical (one md5).
- **The 2 failures of the first 50-run run** (default rounds 17 and 22): only pytest's last line was kept,
  "1 failed in 2.18s" and "1 failed in 2.13s".
  - "1 failed" rules out a collection or set-up error (pytest says "error" for those).
  - It does not say which of the test's assertions failed: line 103 (`unrecorded`) or line 104 (`always`).
  - They **cannot be confirmed** as the timing assertion; that output no longer exists.
  - Line 104 checks the same unrecorded file's `always` flag, which the recorder sets with `unrecorded`.
- **Recorded:** 5 of 5 confirmed as the timing assertion; 2 of 2 unconfirmed (output not kept); none shows anything
  else.

## Track F, changed plan (user, 2026-12-17; final scope fixed the same day; written before any Track F run)

This replaces the Track F bullet above ("ValueRTS's selection timing for the new version in a short quiet slot"). The
report regeneration that follows it is unchanged.

**Scope: selection only, measured natively for every counted row.**
- **Rows:** the counted B1 rows (608, the sets the reports use) and the held-out rows (300), 908 in all.
  - **Scenario S:** all 908 rows.
  - **Scenario F:** the 300 held-out rows only, with the same procedure.
  - **B1 scenario F:** not re-measured. Its tables keep their stored times, and their header says "selection times
    not re-measured (substituted or per-project median for 8 projects)". They are not used for any figure in the
    paper.
  - Held-out rows are measured like the others, and nothing is chosen because of them.
- **Tools and settings on each row, 4 timed selections:**
  - ValueRTS v2.5.1;
  - ValueRTS v2.6.0 default;
  - ValueRTS v2.6.0 default + order-in-file;
  - testmon.
- **Conditions:**
  - All runs are on the same slice: the main slice in a quiet window, as in the second quiet window. No other job
    runs, and no limit is raised.
  - One row at a time. The 4 selections run back to back on the same tree: the pair's parent with the scenario's
    change applied.
  - **Order rotated from row to row.** The k-th row of the run (rows in a fixed order: benchmark, project, row id)
    runs the 4 in the order above, rotated by k mod 4.
- **What each selection keeps:**
  - Each ValueRTS selection is one cold call, including the base. Its parts are timed inside the call, as the gap run
    did, so the warm, per-change and including-base columns all come from this one call.
  - testmon's selection is its own collect-only selection on a copy of the pair's stored database, as in B1.
  - Each selection is compared with the stored selection for that row and setting, and any difference is recorded
    in the row.
- **Clocks:** every duration is written on both clocks, wall and monotonic (`*_mono_s` beside the wall field), as
  since the second quiet window.

**One-time recording per project:**
- For ValueRTS and testmon: one pair per project. The pair is fixed by rule, before any run: the project's first
  counted pair in the run order.
- Same slice and conditions as the selections, on both clocks.
- Reported as its own column, never folded into the per-change figure.
- ValueRTS's recording is measured once if `src/dc_engine/record.py` is identical at proviso-v2.5.1 and
  proviso-v2.6.0 (checked and stated at the tag); otherwise once per version.

**Test times:**
- The selected tests' time and the full-suite time stay from the stored plain runs. No fresh full-suite rerun is
  made for Track F.
- END_TO_END.md states, for every tool alike, that selection is timed on a quiet slice while test times come from
  the benchmark runs.

**Afterwards:**
- **The rule:** no substituted or per-project median time in any end-to-end figure the paper reports. Those are
  B1 scenario S, held-out scenario S and held-out scenario F. The gap-run and TOOL_COST
  substitutions (‡ and §) and the stored side-slice selection times are all replaced by Track F's own times.
- The old END_TO_END.md and end_to_end.json are kept in a copy named with the regeneration day.

**Mixing check on the audit's Part 2 cases (76):**
- Part 2 makes fresh full runs anyway (B1 20, held-out 20, B1b 21, B3 15). For those cases, the end-to-end share is
  also computed entirely from fresh same-slice timings:
  - the selection, from the Part 2 run itself;
  - the selected tests' time and the full-suite time, from Part 2's fresh plain runs (call-only, and with set-up and
    teardown from plug/phases.py).
- This share is reported beside the stored-based figure, so the size of the mixing effect is known.
- It covers the settings Part 2 runs: ValueRTS v2.5.1, ValueRTS v2.6.0 default and testmon. Part 2's run plan is
  otherwise unchanged.

**Order and estimate:**
- Track F runs after Track E, as before; Part 2 runs after Track F.
- **Estimate**, from stored timings, one selection at a time on one slice:

  | Part | Hours |
  |---|---|
  | Scenario S, 908 rows: ValueRTS 3 settings | about 7.4 |
  | Scenario S, 908 rows: testmon | about 3.7 (sqlalchemy alone about 2.4) |
  | Scenario F, held-out 300 rows: ValueRTS 3 settings | about 0.4 |
  | Scenario F, held-out 300 rows: testmon | about 0.2 |
  | Tree preparation, 1,208 trees at 5-15 s each (not stored, estimated) | about 1.7-5 |
  | Recording per project, ValueRTS and testmon | about 4.3 |
  | **In all** | **about 18-21** |

  - Add about 1.3 h if ValueRTS's recorder differs between the two tags.
  - Stored ValueRTS times for the redo rows were partly taken on the side slice, so the ValueRTS parts lean high.

**Blocks at project boundaries:**
- The quiet window may be split into blocks, one or more whole projects each. Other queues run between blocks.
- Every Track F row is self-contained: a cold call in a new process, on its own tree. Each row has its own
  recording pair and stored map.
- At a project boundary, the operating system's file cache holds nothing of the next project whether or not a block
  ends there. So a split at a project boundary changes nothing a row measures.
- A split inside a project would change the cache state of the row after the split, so blocks never split a project.
- Conditions every block keeps:
  - **Start:** no other job is running and the machine has been idle for a settle period (5 min). Free memory and
    swap are recorded at the start of each block.
  - **Rotation:** the row counter k continues across blocks, so the tool order does not restart.
  - **Recording:** each project's recording runs inside that project's block, before its rows.
  - **Records:** each block records its start and end, on both clocks, and the units running on the machine at both
    times. A block in which any other job ran is discarded and run again whole.
  - **No change between blocks:** a block runs on the same WSL session, kernel and environments as the others. If
    WSL is restarted between blocks, the restart is recorded. It is harmless at a project boundary, because the cache
    is cold for the next project either way.
- Block lengths (one project: scenario S, held-out F, and its recording): sympy about 4 h, sqlalchemy about 4 h, dask
  and xarray about 1.3 h each. Every other project takes under 1 h.

## Release decision (user, 2026-12-18), written before the tag

**The set released as proviso-v2.6.0:**
- On by default: F1 (pylint's base copy exports the top-level configuration files), F3 (module-level dunder names
  compared), F5 (a test-side imported name resolved to the module it comes from: the datasette `cli` collision), F6
  (the compact map loader).
- F2 (order-in-file) is optional, off by default: `PROVISO_FIX=default,F2`. Every report shows "default" and
  "default + order-in-file".
- F4 (changes outside function bodies, by kind) is dropped and never committed.
- `PROVISO_FIX` unset gives the default set; `""` or `none` gives v2.5.1's selection.
- The final gate table: results/V26_GATE.md 9b011524 (final, the 21 changed cells in gate_final_diff.txt e4fa2bd4),
  then 0c586664 (the six largest-increase pairs explained, the B1 sphinx causes linked, the version table on all 12
  projects; no ship-rule or identity cell changed), with results/v26/gate.json 65fa9272.
- **Before the tag:** v26-round is fast-forwarded to v26-default (cff3f9e9, the default-on switch), and one commit
  sets `impact.VERSION` to "2.6.0" (at cff3f9e9 it still reads "2.5.1", and the harness writes it into every row's
  format and version), as v2.5 did in 91cdb645. No other change. The tool's suite is run at that commit with
  `PROVISO_FIX` unset and with `""` before the tag is made.

**F3 ships as it is (user, 2026-12-18), with three known limits** (results/v26/F3_VCS_VALUES.md 678f32a1):
1. **A version computed from git at import time is treated as run-varying and not compared.** The base snapshot is
   taken from exports of the base commit (no `.git`) plus one git checkout. A value that differs between them and is
   a string on both sides (dask's versioneer `__version__`, sphinx's `__display_version__` with
   `git rev-parse --short HEAD` appended) is judged run-varying, so a real change to such a value is not seen
   either.
2. **dask's `__git_revision__` is always flagged** when the import-time snapshot is taken: it is `None` in the
   export and a commit hash in the tree, and no run-varying pattern spans both. It adds tests only if something reads
   it. In B1 it is flagged in all 20 dask pairs with a snapshot and adds no test in any (nothing reads it); in a real
   clone (results/v26/f3real/f3real.jsonl efcb951e) it is flagged with the change uncommitted and committed alike,
   and F3 selects what off selects.
3. **A dunder's readers are found by name**, so a changed module dunder selects every function that names it,
   whatever object it is read from, and their callers. This over-selects on release commits and similar edits:
   - sqlalchemy's four "Version 2.1.n placeholder" commits edit the tracked `__version__`; the dialects'
     `getattr(dbapi, "__version__")` (the database driver's version, not sqlalchemy's) makes F3 select about 5,900
     tests where off selects about 100-150;
   - dask 7751beb218 adds an annotated module-level name, so `dask.dataframe.utils:__annotations__` changes, and the
     functions in `dask/_task_spec.py` that read other objects' `__annotations__` make F3 select 7,280 more tests.
   No narrowing is proposed or made (user, 2026-12-18).

## Track D: the tag (2026-12-18)

- **proviso-v2.6.0 = a7ebd14b88** (annotated, thnam02, 15:52Z; pushed with v26-round and v26-default).
  - v26-round fast-forwarded to v26-default: 72496f9b → cff3f9e9 (default-on switch) → a7ebd14b ("v2.6.0: version
    string (no other change from cff3f9e9)", `impact.VERSION` 2.5.1 → 2.6.0).
  - Changed from proviso-v2.5.1 under src/: only src/dc_engine/impact.py (+218 −3) and importstate.py (2 files, 337
    insertions, 12 deletions).
  - **src/dc_engine/record.py is identical at proviso-v2.5.1 and proviso-v2.6.0**, so Track F records ValueRTS once
    per project.
  - Suite at a7ebd14b (side slice, ~/proviso-logs/v26-tests.log): 385 passed, 3 skipped with `PROVISO_FIX` unset; the
    same with `PROVISO_FIX=""`.
- **results/v26/release.json** (`v26_rerun.py release`, 15:52:36Z): commit a7ebd14b, default set F1,F3,F5,F6; switches:
  check `""`, v2.6.0 unset, v2.6.0+order `default,F2`.
- Worktrees at the tag: ~/devmap-v26 (v26-round, Track E) and ~/devmap-v26d (v26-default, Track F), both a7ebd14b with
  src/ clean. Track F's steps import b1.py, pipeline.py, heldout_b1.py, abl251.py and recwatch.py from its worktree:
  copied into ~/devmap-v26d/research/v2 from the eval-pc checkout (the harness Track C ran v2.6 with). Preflights:
  Track E passes; Track F refuses only for its go file.
- **Frozen again from the tag (user, 2026-12-18):** no change under src/ for any reason without the user's explicit
  go. v2.5.1 and all its results stay untouched.

**Which test demonstrates F3 and F5** (results/v26/f3f5_tests.txt: each file run against a clean export of each tag's
src/, side slice):

| Fix | Test | What it shows | proviso-v2.5.1 | proviso-v2.6.0 |
|---|---|---|---|---|
| F3 | tests/test_v26_f3_dunders.py::DunderNamesCompared::test_changed_version_is_seen_with_f3_only | a changed module `__version__` is an import-time change | fails (`pkg:__version__` not found) | passes |
| F5 | tests/test_v26_f5_foreign_names.py::ForeignNamesDoNotMatch::test_helper_name_from_a_library_matches_only_without_f5 | a helper's name imported from a library (`from decimal import Decimal as RATE`) no longer matches the package's `RATE` | fails (the test is still selected) | passes |

Of the two files' 9 tests, 6 fail on v2.5.1 (the four F3 tests that need F3, the two F5 "only without F5" tests) and 3
pass there (no dunder reported on unchanged code; a package name and a star import still match); all 9 pass on v2.6.0.

## Results: held-out cost of the default set on release-merge pairs (recorded 2026-12-19, user)

From Track E's rows (results/v26/HELDOUT_SHARES.md 1ded1170, v26_heldout_shares.py 38703f67; reporting only). Mean /
median share of test time, %, every scenario row (S and F) of the held-out pairs:

| Held-out | ValueRTS v2.5.1 | ValueRTS v2.6.0 default | v2.6.0 + order-in-file | testmon | NameRTS | EkstaP | traditional rule |
|---|---|---|---|---|---|---|---|
| All 300 pairs | 12.2 / 3.6 | 28.9 / 7.1 | 32.0 / 11.4 | 28.0 / 7.0 | 14.5 / 0.0 | 75.0 / 100.0 | 56.6 / 100.0 |
| Without the 70 release-merge pairs | 14.7 / 5.6 | 15.6 / 5.6 | 19.7 / 6.4 | 16.3 / 1.5 | 18.5 / 2.4 | 67.4 / 98.3 | 43.4 / 14.3 |

- **The default set's held-out cost rises on release-merge pairs, through F3.** On boto3, 48 of 50 pairs are release
  merges; on all 96 of their scenario rows v2.6.0 costs more than every switch off (boto3's mean share 2.0 % → 98.0 %), and
  on each the only import-state change is the module dunder `boto3:__version__` (none with every switch off), which F3
  compares and v2.5.1 did not: a release merge bumps the version. s3transfer's 22 release-merge pairs also show a dunder change but cost no more
  (their selections did not grow). Without release merges the default set moves 14.7 / 5.6 → 15.6 / 5.6; that rise is
  networkx: 16 scenario rows, not release merges, each with a dunder change F3 compares (`__version__` 8, `__all__` 4,
  `__doc__` 4).
- **Nothing was changed in response.** The tool was frozen at the tag (proviso-v2.6.0, a7ebd14b), and held-out is not
  used for choices about the tool.
