# B1c: confirmation set, declared in advance

Written 2026-12-21 at the user's request (text from the user, verbatim, followed by the details the user asked to be
filled in). Committed and pushed before any pair is listed and before any run.

## Declaration (user's text)

Purpose. Confirm, on commits never used before, two results first
observed on B1. Declared 21 December 2026, after the B1 results were
known. Reported whatever it shows.

Commits. The 12 B1 projects. For each, 50 commit pairs chosen by B1's
own selection rule, applied unchanged to the commits immediately
before B1's window in history (state the rule and the window). No
pair of B1. If the rule yields fewer than 50, take what it yields.
The full list of pairs is committed before any tool runs.

Eligibility, decided from the plain runs only, before any tool runs:
the pair installs and collects in the project's existing environment
(environment rule unchanged; any change listed), and its base suite
runs. An ineligible pair is replaced by the next pair the rule
yields. After the first tool run on a project, no pair is replaced.

Tools. The final ValueRTS, tagged before step 4; any difference in
selection from v2.6.0 is listed in this file before step 4. testmon
2.2.0. These two carry the hypotheses.
Descriptive rows, no test: the traditional rule; pytest-impacted
(both configurations of PLAN.md section 11); EkstaP; NameRTS in
single-process mode; ValueRTS with order-in-file.
NameRTS inclusion rule, fixed now and applied before any tool runs:
after the step-3 estimate, NameRTS is run on every project for which
it fits in the machine's memory and its projected time is at most
twice the combined projected time of ValueRTS and testmon on that
project. Projects that fail the rule are listed as "NameRTS not run
(cost)" with the projection. The rule is not revisited after results.
No change under src after the tag. Harness at the commit recorded
here; a harness fix is allowed only if it applies to all tools, is
listed, and the affected rows are rerun for all.

Scoring. Identical to B1 (PLAN.md sections 2 and 4): the same
scenarios, the same definition of a breaking case and of a complete
case, the same handling of tool errors and fallbacks, the same
test-time share from the plain run of the same pair on the same
machine. The kind-of-change classifier is B1's, unchanged.

H1, primary. Among breaking cases in scenario S, ValueRTS is complete
in more cases than testmon. Test: exact McNemar on the discordant
cases, two-sided.
H2, secondary. On commits that change import-time code (classes
"import-time only" and "both"), scenario S, ValueRTS's test-time
share is lower than testmon's. Test: the paired test B1 used
(PLAN.md A2), two-sided.
Both at alpha 0.05 with Holm over the two.
Descriptive only: cases with no failing test selected per tool;
test-time share over all commits; all other tools; per-project
tables.

Stopping. The set is fixed; there is no interim analysis. No one
computes or reports any comparison between the tools until every
eligible pair has rows for every tool. Progress reports give only:
pairs done per project, harness faults, hours used.

Machine. The cloud machine; rows carry machine="cloud". No timing
claim is made from this set.

## Addition (user's text, 2026-12-21, before this file was committed)

Size. Two parts per project, both from the history rule, walking
back from the commit before the project's oldest B1 pair:
(a) Core: the first 50 eligible pairs. All tools run on these. H2
    and every descriptive table use the core only.
(b) Breaking extension: continue the walk with PLAIN RUNS ONLY (base
    and head suites, no tool) until the project has 15 pairs that are
    breaking in scenario S, counting those in the core, or until 200
    candidates have been examined, whichever comes first. The extra
    breaking pairs found are added; all tools run on them.
H1 is tested on every breaking pair of (a) and (b) together.
Whether a pair is breaking is decided from the plain runs alone,
before any tool runs on that project. The list is then frozen.

B1 took the pairs of 8 projects (loguru, pvlib, pylint, seaborn, sympy, xarray, dask, sphinx) from NameRTS's published
list (its 50 RQ1 pairs per project, not reselected); only datasette, pygments, sqlglot and sqlalchemy were chosen by B1's
history rule. That published list follows no rule that can be applied again (its pairs span months, many lie off the
first-parent history, and many skip commits). This set uses B1's history rule for all 12 projects (user's choice,
2026-12-21).

## Details filled in

**The rule (B1's history rule, `research/v2/b1.py` `candidates()`, unchanged).** Walk the default branch's first-parent
history from the start commit below, newest first (`git log --first-parent`). A commit C with first parent P is a
candidate when the diff P..C (`--no-renames`) changes at least one Python file under the project's package directory
that is not a test path (`dc_engine.impact._is_test_path`). Merge commits are candidates like any other (P is the first
parent; marked merge). The pair is (P, C). The package directory is the one B1 uses: datasette, loguru, pvlib, pygments,
pylint, seaborn, sqlglot, sympy, xarray, dask, lib/sqlalchemy, sphinx.

**Eligibility, as B1 decides it.** At P the project installs and the suite collects in the environment below, and the
suite runs at P: B1's "builds" test, outcomes for at least half of the test files. Candidates are taken in walk order;
an ineligible candidate is skipped (reason recorded) and the next one is taken.

**Breaking in scenario S, as B1.** S is the commit's non-test changes applied to P with P's tests. A test is a confirmed
failure when it fails in all 3 re-runs of S and passes in all 3 re-runs at P (otherwise flaky: excluded and counted);
tests new in S are excluded (counted). A pair is breaking when S has a confirmed failure. These are plain runs (no tool).

**The windows.** B1's window per project: from the oldest to the newest commit among B1's pairs (both P and C), by
committer date. The walk starts at the newest first-parent commit of the default branch dated before the oldest commit
of any B1 pair (`git rev-list -1 --first-parent --before=<that date minus 1 s> <branch>`), so every B1c commit is older
than every commit of B1. Any candidate that shares a commit with a B1 pair is skipped (none is expected).

| project | B1 source | branch | B1 pairs | B1 window (committer dates) | B1c walk starts at |
|---|---|---|---|---|---|
| datasette | B1 history rule | origin/main | 52 | 2026-09-08 .. 2026-10-22 | 158c88f259f5 (2026-09-08) |
| loguru | NameRTS list | origin/master | 50 | 2023-10-27 .. 2025-09-13 | 27821402e1e2 (2023-10-27) |
| pvlib | NameRTS list | origin/main | 50 | 2025-03-11 .. 2025-11-03 | 72ced3c8f2d3 (2025-03-09) |
| pygments | B1 history rule | origin/master | 52 | 2026-07-05 .. 2026-08-17 | 0200c3c0e35b (2026-07-05) |
| pylint | NameRTS list | origin/main | 50 | 2025-02-24 .. 2025-08-07 | 3b7729105e65 (2025-02-24) |
| seaborn | NameRTS list | origin/master | 50 | 2023-08-08 .. 2025-01-26 | 54aeb181a1aa (2023-08-01) |
| sqlglot | B1 history rule | origin/main | 52 | 2026-09-30 .. 2026-10-07 | 735aa250ef75 (2026-09-30) |
| sympy | NameRTS list | origin/master | 50 | 2025-03-09 .. 2025-05-02 | 4d8872f0cb9b (2025-03-09) |
| xarray | NameRTS list | origin/main | 50 | 2025-06-11 .. 2025-07-29 | f1a2c08f21a8 (2025-06-10) |
| dask | NameRTS list | origin/main | 50 | 2025-04-14 .. 2025-09-08 | 062b249d88e7 (2025-04-14) |
| sqlalchemy | B1 history rule | origin/main | 52 | 2026-09-25 .. 2026-10-23 | ffc3b6dd2e6e (2026-09-25) |
| sphinx | NameRTS list | origin/master | 50 | 2025-09-01 .. 2025-11-05 | 463fae68e573 (2025-09-01) |

Full start hashes: datasette 158c88f259f5f811bd767c9ca101c636548260b9, loguru 27821402e1e228b096dd8b4d05ce5d116d19e93b,
pvlib 72ced3c8f2d349ab4f32279da9393f266d4af180, pygments 0200c3c0e35b1590bb917710fe90ae0000db3f82,
pylint 3b7729105e6566587a67204d9f36789f468c87ed, seaborn 54aeb181a1aae54f8bba1c5c79604783956dc198,
sqlglot 735aa250ef75684f2dfd666d398b858206a53bec, sympy 4d8872f0cb9b5a32db80a80d98c8c4b9d11e3b37,
xarray f1a2c08f21a8237c082913fcad2d77469448cf4c, dask 062b249d88e77aed4b3d86da35b2db8d1485278e,
sqlalchemy ffc3b6dd2e6ec55c66cb36e9bf494106a5a6ba5a, sphinx 463fae68e573bed20276007bb89b28d36a8d0069.

**Environment rule (unchanged from B1).** Each project runs in the environment its B1 rows record (`env`: Python
version, package count, package-set hash), with the same B1 settings (targets, pytest
arguments, sympy's `-p noslow` and cache clearing; B1's suite limit was 1,800 s, sqlalchemy 3,600 s: see the change of
2026-12-21 below). On the cloud each environment is the same
package set (hash checked against B1's before the first plain run). Any change, including an environment rebuilt on
the cloud, is listed below before the first plain run of that project.

Changes and cloud settings (listed 2026-12-21, before the first plain run):
- pygments, sqlglot: B1 ran them with the shared environment's 86 packages (hash 7c1d39129f10abf7); httpx and httpcore
  were added to that environment on 2026-11-28 for datasette (hash 83a6ccb73a54c1cd). B1c runs them in a copy without
  those two (`venv-b1c-86`, a copy of the cloud's copy of the shared environment on the PC's Python build): hash
  7c1d39129f10abf7, B1's. The shared environment itself is not changed.
- datasette: the cloud's copy of the shared environment with the PC's Python build (`venv-pcpy-datasette`, as the cloud's
  B1 checks use it): hash 83a6ccb73a54c1cd, B1's.
- The other 9: their `nrbench-venvs/<project>` on the cloud; hashes equal to B1's (checked 2026-12-21).
- dask and sqlglot carry the cloud's unit settings that make them see the PC's 12 CPUs and memory (CPUQuota 12 CPUs,
  MemoryMax = the PC's, MALLOC_ARENA_MAX=96; dask also CPUAffinity 0-11), as their cloud B1 checks.
- Suite limit 1,800 s, sqlalchemy 3,600 s (B1's). Plain runs are single-process pytest, as B1. (Replaced on 2026-12-21: see below.)
- sympy: every candidate the rule yields is a merge commit (sympy merges pull requests on its first-parent line), so each
  sympy pair is a whole pull request; the rule is applied unchanged.

**Change of 21 December 2026, made before any tool ran on any B1c pair (user's decision).**
- Suite limit: 3,600 s for every project in B1c's plain runs (was 1,800 s, sqlalchemy 3,600 s). Reason: the cloud runs
  several suites at once and is slower per run than the PC (sympy's suite, at most 1,709 s on the PC in B1, timed out
  at 1,800 s at the parent of B1c's first two sympy pairs), and eligibility must not depend on machine load.
- A suite that still times out at 3,600 s (at the parent, in S or in F) is run once more, with at most 4 plain runs
  active on the machine. Only if it times out again is the outcome final: at the parent, the pair is ineligible,
  recorded as "timeout twice"; in S or F, the pair stays eligible (its base suite ran) and the scenario is recorded as
  timed out twice, so no confirmed failure is known there (it does not count as breaking).
- Amendment (user, 22 December 2026, before any tool ran on B1c): from 22 December 04:45Z, the second run of a
  timed-out candidate runs on a reserved physical core instead of waiting for the machine to be nearly idle; reason:
  the machine now has 16 cores and a reserved core gives the same isolation. Earlier retries under the old wording
  stand. (cloud/b1c_sched.py: the second run gets a physical core of its own, both threads reserved; no new run
  starts while one waits for a core; the first such run, pygments rank 104, started 04:54:33Z on core 2.)
- Rows written before the change that timed out under the 1,800 s limit (sympy ranks 0 and 1) are kept and marked
  superseded (`results/b1c/<project>/superseded.jsonl`); their pairs are run again under 3,600 s. Rows that ended under
  1,800 s without a timeout stand: the limit did not bind.
- At most 8 plain runs at once (was 10): the machine has 8 physical cores; beyond that the runs mostly slow each
  other down.
- Reporting: RESULTS.md states that test-time shares come from plain runs measured on a loaded machine, each tool's
  share being computed against the same plain run of the same pair.

**Amendment of 21 December 2026 (~13:00Z), before any tool has run on any B1c pair and with no breaking count known
(user's decision, text verbatim):**

Machine. Each project runs entirely on one machine, plain runs and all tools: sqlalchemy, dask and sympy on the PC, the
other nine on the cloud. Reason: the cloud has 8 physical cores and ran these suites more than twice as slowly under
load. Rows carry the machine. No comparison is made across machines.

Details of this amendment (user's instructions of the same message):
- PC (sqlalchemy, dask, sympy): B1's limits and settings for those projects: sqlalchemy 3,600 s, dask and sympy
  1,800 s, as in B1 (the PC met them); a timeout is handled as in B1 (the rerun-once rule above is the cloud's). The
  PC's runs pause during any timing block; a run paused by a block that then times out is run again.
- Cloud (the other nine): the suite limit stays 3,600 s with the rerun-once rule. Replays plus B1c runs together use
  at most 8 busy cores (counted as processes, not jobs); the warm-base replays keep priority. xarray runs as B1 ran it:
  each run pinned to one CPU. If the same test still crashes at the parent, eligibility follows the declared rule.
- Rows written so far that timed out (sympy, dask, sqlalchemy) or crashed (xarray rank 0) under the earlier
  arrangement are kept and marked superseded (reason: load), and those candidates are run again under this one. Rows of
  sqlalchemy, dask and sympy written on the cloud are superseded the same way (the project runs on the PC).
- Rows that this amendment's machines write carry `machine` ("pc" or "cloud").

**B1's settings for the project (harness fault corrected, 21 December 2026 ~16:45Z; not a change of design; before any
tool has run on any B1c pair):** datasette's plain runs on the cloud used a temporary folder on the disk, not tmpfs as
in every B1 run (`TMPDIR=/dev/shm/proviso-tmp-datasette`); its base suite took 14.5 times B1's. B1's setting now applies
to datasette's plain runs and to every tool alike. Its 2 rows so far are kept, marked superseded, and those candidates
run again. The same comparison for all nine cloud projects, with the other corrections (xarray: two runs shared one
CPU; sqlglot: malloc arena count not passed on, no run started; 12 visible CPUs as on the PC), is in
`results/b1c/SETTINGS_AUDIT.md`.

**Cloud machine type (user, 21 December 2026 ~16:35Z):** the cloud machine changes from 8 physical cores (AMD EPYC 7B12)
to c2d-standard-32 (16 physical cores); replays plus B1c runs together then use at most 16 busy cores. Rows from then on
carry the CPU model (`settings.cpu_model`); rows without it were run on the 8-core machine.

**Amendment of 21 December 2026 (~16:50Z), machine type (user's decision), before any tool has run on any B1c pair:**
every B1c pair's plain run and all its tools come from the same machine type. PC projects (sqlalchemy, dask, sympy): the
PC (Intel i5-14400F, 6 cores with 12 threads as WSL sees them). The nine cloud projects: Google Cloud c2d-standard-32
(32 vCPU, 16 physical cores); the CPU model read on the machine is in every row (`settings.cpu_model`). The 21 plain runs
finished on the earlier cloud machine (seaborn 8, pylint 7, xarray 6) are kept, marked superseded (machine type changed),
and run again on the new one, whatever they showed.
Confirmed on the machine (17:00Z): 32 CPUs, 16 cores, CPU model AMD EPYC 7B13, 125 GiB; the 21 runs started again from
17:01Z. No tool has run.

**Amendment of 21 December 2026 (~17:55Z), sqlalchemy (user's decision), before any tool has run on any B1c pair:**
sqlalchemy's B1c moves from the PC to the cloud, plain runs and all tools. Reason: the new cloud machine runs at about the
PC's speed, and the PC would need until 26 December for its plain runs. Its PC rows (6 eligible, none breaking, when this
was decided) are kept, marked superseded, and its candidates run again on the cloud, with B1's settings for sqlalchemy:
the PC's Python build (3.12.16, SQLite 3.54.1) in its environment copy, the 3,600 s suite limit, 65,536 open files. A
timeout follows the cloud's declared rerun-once rule. The cloud check of 2026-12-20 on two B1 pairs: the same test ids
(27,648 and 27,562); one test differs in pass/fail on one pair (test_reconnect RecycleTest::test_basic, a timing test).
The PC keeps sympy and dask.

**ValueRTS's tag (user, 21 December 2026), before step 4:** `proviso-v2.6.1` (commit 534ba2341b7a). Selection differences
from v2.6.0, as in the tag message: "selection-identical to v2.6.0 on 2,476 of 2,477 replayed rows; the one differing
row, B3 sphinx-11503, does not reproduce in v2.6.0 either; adds base-snapshot warming at recording, PROVISO_WARM_BASE=0
turns it off". (The tool's own VERSION string at this tag still reads 2.6.0; rows carry the tag and the commit.)

**Condition on step 4 (user, 21 December 2026), before any tool has run:** the base snapshot warmed at recording is used by
a pair's selection only if both ran with the same interpreter, HOME, PATH and value budget. The step-4 runner
(`research/v2/b1c_tools.py`, check in `warm_check.py`) compares them before every selection and writes the result in the
row; if they differ it deletes the cached base, the selection takes a fresh one, and the row is marked. The row also says
whether the first selection read the cached base. The pair's plain runs are read back from step 2, not repeated.

**Final tool (user, 22 December 2026), before step 4, superseding the tag above:** `proviso-v2.6.2` (commit
47a4243395ab), branch perf/warm-base. Tag message: "selection-identical to v2.6.0 on 2,475 of 2,477 comparable replayed
rows; the two differing rows are B3 sphinx-11503, which does not reproduce in v2.6.0 either, and B1 dask 27944883 F,
which differed once and matched in four reruns; recording now also does the import-only pass and the two per-base
analyses; PROVISO_WARM_BASE=0 turns all warming off". Evidence: `results/warm_base2/` (round2.diff, PAIRS.md, REPLAY.md,
NOTES.md). The step-4 runner's per-pair check above stays, and also requires that recording and selection run the tool
in the same Python (real path and version of the tool process), since the two per-base analyses' cache keys (base
commit and files) do not hold it; every cache file the warming writes is deleted when the check fails.

CPU set (user, 22 December 2026, before step 4). The final tool's import-time comparison can count values that depend
on the CPUs visible to the process as changed (dask's `CPU_COUNT`: the machine's CPUs, the process's affinity and its
cgroup's CPU quota; results/warm_base2/NOTES.md, probes e1 to e4), and its cache key does not hold the CPU set. So the
step-4 runner (b1c_tools.py) fixes the CPU set for the whole pair, for every tool (the affinity is set once at the
run's start, as the plain runs), and records it in the row (`cpu_set` at start, `cpu_set_end`, `cpu_set_changed`). The
per-pair check (warm_check.py) includes the CPU set: recording and every selection must see the same affinity, CPU count
and cgroup `cpu.max`; on a mismatch the warmed caches are deleted, the selection takes a fresh base, and the row is
marked. The cloud scheduler never re-pins a tool run while it runs (cloud/b1c_sched.py: keys `b1ct-`).

**Tools, fixed.** testmon 2.2.0 (pytest-testmon==2.2.0, as B1). ValueRTS: the tag made before step 4; the selection
differences from v2.6.0 go here before step 4. Kind-of-change classifier: `results/b1/IMPORT_TIME_RULE.md` (f2fa346),
as B1.

**Harness.** `research/v2` at eval-pc 5f2bd260026c975266fcafa331d388051570311f when this file was first committed
(4f16d9fe). The B1c driver: `research/v2/b1c.py` at d7b9068e8da5d3dd2fdab4116f1a8928ccade285. It imports B1's code
unchanged (`b1.py` and `pipeline.py`, the same files on the cloud) for the walk (`candidates()`), the tree, the plain
suite run and its "builds" test, scenarios S and F, and the 3 + 3 confirmation re-runs; its only additions are the walk
start, the two parts, the exclusion of B1's commits, and the output folder `results/b1c/`. Without the coverage map
(no tool runs in step 2), "new in S" means absent from the plain run at P. The cloud scheduler:
`research/v2/cloud/b1c_sched.py` at cb9ecff4 (up to 10 pairs at once, each in its own tree; the cores of all 12
projects first, an extension pair only when no core pair waits; a pair whose run ends in a harness error is run once
more, then reported). Pairs run in parallel, so a candidate past a project's stop point may have run: it is listed as
such and is not in the set. Candidate lists (400 per project, walk order): `results/b1c/<project>/candidates.json`,
committed before the first run.

**Placement of the cloud's plain runs (user, 21 December 2026, in force from 18:56Z; no tool had run).** Each sqlalchemy
and xarray run has a physical core to itself, with both threads reserved: sqlalchemy may use both, xarray is pinned to one as
in B1. At most 8 such runs at once. The other projects' runs share the remaining cores, at most one run per logical
processor and 24 runs in all; they see the processors of that share (8 while four cores are reserved for the warm-base
replay, 16 after it) instead of 12. The runs in flight at the change were moved to their cores without a restart
(results/b1c/repinned.jsonl); each row holds the number of processors allowed at its start (`settings.cpus_allowed`).
Reason: a sqlalchemy suite had reached 1,828 s of its 3,600 s limit. If a sqlalchemy suite passes 2,700 s, or any other
project's half its limit, at most 16 runs go on. The eligibility and breaking rules do not change.

**Order of work.** 1 this file; 2 the pair walk with plain runs (core, then extension), the list with hashes committed
per project, and per project the eligible pairs and the replaced ones with reasons; 3 the estimate from the first two
pairs of each project, including the plain-run cost of the extension, and the NameRTS inclusion decision; 4 after the
tag, all tools, ValueRTS and testmon first; 5 scoring once, H1 and H2 once, `results/b1c/RESULTS.md`.

**Step 3: NameRTS inclusion decision (22 December 2026, written before any NameRTS run on a B1c pair).** Applied by
the rule above to the step-3 estimate (`b1c_estimate.py`, `results/b1c/ESTIMATE.md` and `estimate.json`).
Memory: single-process NameRTS ran on every B1 pair and scenario of each of the 12 projects on the PC (24 GiB), so
it fits on both machines (the cloud has 125 GiB).
Time: NameRTS is projected from B1's stored single-process times as a multiple of B1's ValueRTS + testmon tool time.
The multiples per project are: datasette 1.02, loguru 0.58, pvlib 0.43, pygments 0.07, pylint 0.47, seaborn 0.49,
sphinx 0.41, sqlalchemy 0.37, sqlglot 0.35, xarray 0.35, dask 0.50 and sympy 0.33. All are at most 2.
Decision: **NameRTS (single-process) runs on all 12 projects; no project is "NameRTS not run (cost)".** Some inputs are
still provisional: sqlalchemy and xarray had no step-4 row yet, and dask and sympy's lists are not frozen yet. Their
multiples come from B1 and do not depend on the B1c times, so the decision does not wait for them. Per the rule, it is
not revisited after results.

**Amendment of 23 December 2026 (~02:15Z), dask and sympy move to the cloud (user's decision), before any tool runs on
the cloud for these projects:**
- The frozen pair lists are unchanged: dask 58 pairs (`results/b1c/dask/pairs.json`, sha256 2eab0f0d23a3...), sympy 52
  (`results/b1c/sympy/pairs.json`, sha256 ddd9cd30bbfd...).
- Plain runs (base and head, the three re-runs of failing tests) are redone on the cloud (c2d-standard-32) for exactly
  the listed pairs, with B1's settings for the project, and each pair's tools use that plain run. B1's settings for
  dask and sympy, as on the PC: the 1,800 s suite limit with a timeout handled as in B1 (final; not the cloud's
  rerun-once rule), 12 visible CPUs (on the shared cores, never the long runs'), 65,536 open files; dask also with its
  unit settings of its cloud check (CPU quota 1200%, the PC's memory as its memory limit, `MALLOC_ARENA_MAX=96` passed
  to the test runs). Code: `research/v2/b1c.py` (`MOVED`, `redo_todo`, `compare`), `research/v2/cloud/b1ct_sched.py`
  (keys `b1ct-PROJECT-rRANK-plain-aN`).
- Whether a pair is breaking is taken from the cloud plain runs. Any pair whose status (eligible or not; breaking in S
  or not) differs from the PC walk is listed in this file with both results, before any tool runs on that project
  (`python b1c.py compare PROJECT` -> `results/b1c/PROJECT/PLAIN_REDO.md`); the project's go file is written only after
  that.
- The PC's tool rows for these projects (dask 9, sympy 7, plus those finishing at the move: dask ranks 9 and 10, sympy
  ranks 7 and 8) are kept, marked superseded (`tools_superseded.jsonl`: machine changed), and never scored. The PC's
  plain rows are kept and marked superseded the same way (`superseded.jsonl`); they define the frozen lists.
- Order on the cloud: the redone plain runs and then ValueRTS and testmon for these two projects go to the front of
  the queue, ahead of the later rounds of other projects, because they are now the last rows the declared test needs.
  Long suites (sqlalchemy, xarray) keep their own cores.
- sympy moves at once. dask moves only if its equivalence check on the c2d machine passes (two B1 pairs, full suite,
  the same test ids and pass/fail as the PC), after its task and thread limits were checked against the PC's; if it
  does not pass, dask stays on the PC.
- Reason: the PC is short of disk, and the cloud machine is now as fast as the PC.
- New B1c starts on the PC stopped at 2026-12-23 02:20:46Z (`overnight/b1c_pc.hold`); the pairs running then finished.

**Check result (23 December 2026, 03:10Z).** dask's equivalence check on the c2d machine (two B1 pairs,
full suite, 12 visible CPUs 8-15,24-27, the PC's unit limits and B1's settings): EQUAL. Pair 001f4d0a: 17,458 test
ids on both, 68 failing on both, 0 ids only on one side, 0 pass/fail differences; pair 0194ef49: 17,429 ids on both,
0 differences (results/cloud_equiv/b1-dask.c2d.json; the 21 December n2d result kept as b1-dask.run7.json). dask
moves: its plain runs are redone on the cloud from 03:10Z.

**Plain runs redone, compared with the PC walk (23 December 2026, 2026-12-23T11:29Z; user: "list any differing pair ... before
any tool runs on it").** `b1c.py compare` (compare_redo: a pair differs when eligibility or breaking-in-S differs; no
tool result read), on the cloud's rows: dask 58 of 58 listed pairs redone, breaking in S 15 on the PC walk and 15 on
the cloud, **no pair differs**; sympy 52 of 52 redone, breaking 15 and 15, **no pair differs** (results/b1c/dask/ and
results/b1c/sympy/ PLAIN_REDO.md, plain_redo.json). The frozen lists stand as they are; no tool had run on either
project. ValueRTS and testmon start on them after this entry.

**Harness condition: recordings under overload (23 December 2026, 2026-12-23T11:55Z; user's decision, made without any
comparison between tools having been looked at).** From 11:29Z sixteen dask and sympy tool runs ran at once on the
cloud (load about 525 on 32 logical CPUs). From ~11:51Z: at most 4 dask/sympy runs per 12-CPU set (8 in total), the
other projects' runs kept off both sets while dask or sympy has work, and ValueRTS's recording given B1's worker count
(PROVISO_WORKERS=11: unset, the harness took os.cpu_count() - 1 = 31 on this 32-CPU machine, 11 on B1's 12-CPU PC);
cloud/b1ct_sched.py 7e08ccf4. Every dask and sympy tool row from 11:29Z on is checked for signs of load in the
recording: (1) tests recorded against tests collected, per tool; (2) tests that failed, errored or timed out during a
recording but pass in the pair's plain run; (3) ValueRTS rows whose map lists unrecorded tests. A pair showing any of
these is rerun for both tools under the lower load; the old rows are kept and superseded with the reason "recorded
under overload". The same check is applied once to the ten finished projects' step-4 rows and the pairs where a
recording lost tests that pass in the plain run are listed for the user; nothing of theirs is rerun without the user's
decision. The condition applies to all tools alike.

**Worker count on the ten finished projects (user's decision, 23 December 2026, 2026-12-23T12:05Z; fixed before any check or
comparison was looked at).** Their step-4 ValueRTS recordings ran with 31 workers (PROVISO_WORKERS unset:
os.cpu_count() - 1 on the 32-CPU cloud), B1's PC with 11; from 23 December 11:50Z every new run records with 11. Not
treated as a wrong setting by default (the worker count decides how many test files record at once, not what is
recorded), but shown before any scoring:
 (a) the overload check (b1c_loadcheck.py) on every step-4 row of the ten projects;
 (b) a direct comparison: per project, 4 pairs (the first 2 breaking and the first 2 not breaking, in walk order),
     ValueRTS re-recorded with 11 workers on an otherwise lightly loaded machine and compared with the stored 31-worker
     run: the recorded map (tests, functions, values per test) and the selection in S and F; identical or the
     differences, per pair.
Verdict: (a) flags no pair and (b) is identical on all 40 -> the rows stand, and the worker counts are recorded here as
a disclosed harness difference (31 on the ten projects' step 4, 11 from 23 December 11:50Z). (a) flags pairs -> those
pairs are rerun for all tools. (b) differs on any pair of a project -> stop and report which and how; that project's
ValueRTS rows are then rerun with 11 workers, and testmon's with them. These checks run after dask's and sympy's tool
runs in priority and before the scoring; no comparison between tools is computed meanwhile. Later rounds and
pytest-impacted continue on the cores left over.

**Kinds of lost test (user's decision, 23 December 2026, ~13:50Z; after the dask diagnosis
results/b1c/loadcheck/dask349/DASK349.md, before any comparison between tools).** Every test the overload check
finds lost (it passed in the pair's plain run) is one of three kinds, per tool:
 A  recurring everywhere: no record in this recording (absent, or ValueRTS "unrecorded") and no record either in
    the PC's B1 artefacts (11 workers) of the project's first 3 B1 pairs with all artefacts kept (the kind-A
    reference, results/b1c/loadcheck/kindA_ref/PROJECT.json). Disclosed, not flagged, not rerun. ValueRTS runs
    every collected test it has no record of (src/dc_engine/impact.py:2211 at proviso-v2.6.2), and the harness adds
    them to its selection (b1.py add_missing), so they cost test time and cannot cause a miss.
 B  lost in this recording: no record here, but recorded on the PC's B1 maps (testmon recording nothing counts as B).
 C  failed in the recording but passes in the plain run.
Only B and C flag a pair. A flagged pair is rerun once for all tools with 11 workers; old rows kept and superseded.
If the rerun shows B or C again, the rerun row is kept with it recorded (the user's rule for dask rank 6, applied to
both kinds). Applied to dask and sympy as their rows arrive and to the ten finished projects' step-4 rows before any
scoring; counts per project and kind go to the user. The literal check (every lost test) stays in each record and
report beside the kinds. b1c_loadcheck.py (ref / check / report / notes).

**dask: 276 kind-A tests (user, 23 December 2026).** The 276 parametrised cases of
dask/dataframe/tests/test_groupby.py::test_dataframe_aggregations_multilevel, marked @pytest.mark.flaky(reruns=5),
have no record in any ValueRTS map: the PC's B1 maps (v2.5.1), the PC's B1c maps and the cloud's at 11 and 31
workers. Mechanism read from the code, not tested: pytest-rerunfailures reports a flaky-marked test's result only
after all its phases, and the recorder writes a map entry at teardown only for a test it has already seen reported.
Recorded in each dask row (results/b1c/dask/tools_notes.jsonl) as "no record: flaky-marked test, always run by the
tool", with the count: a disclosed recorder limitation, the same on the PC's B1 maps. Not flagged, not rerun.
Consequences of the kinds for dask: ranks 2, 3 and 7 (11 workers) kind A only: final once written; rank 6 one kind-C
failure (dask/tests/test_order.py::test_string_ordering_dependents): rerun once; ranks 0, 1, 4 and 5 (31 workers,
kind B: all of dask/dataframe/io/tests/test_io.py, 73 tests, lost): rerun with 11 workers.

**Load (user, 23 December 2026, ~13:50Z).** A load of about 68 is acceptable while it stays under about 80. If the
load stays above 80 for 15 minutes, at most 6 dask and sympy recordings run at once instead of 8 (3 per CPU set);
running ones are not stopped.

**Recurring everywhere, for every flag (user's decision, 23 December 2026, ~14:50Z; before any comparison between
tools).** Before a pair is rerun, each test that flags it is compared with the PC's B1 artefacts of the same project
(the first 3 B1 pairs with all artefacts kept, 11 workers; results/b1c/loadcheck/kindA_ref/PROJECT.json). A flag that
recurs on the PC is not a reason to rerun:
 - a test that fails in the recording and also fails in the recording on all 3 PC B1 maps (or DBs) is "recurring
   everywhere" (kind A for failures): reported with its count and name, does not flag the pair;
 - a test with no record here and no record on all 3 PC B1 maps is kind A, whatever its outcome in the PC's plain run.
Pairs already rerun stay as they are and are not rerun again. Reruns in flight finish; new reruns of the ten
projects wait for the user's answer on the flag table (results/b1c/loadcheck/kinds-20261223/FLAG_TABLE.md); the
scheduler holds them (~/cloud-queue/b1ct.rerun_hold.json, cloud/b1ct_sched.py 3e92a22b5). dask, sympy, the later
rounds and pytest-impacted continue. pylint's 40 and sphinx's 37 pairs flagged only by such failures: not rerun.
Recurring-everywhere tests on the ten projects' step-4 rows (kinds-20261223/recurring_everywhere.json):
 - pylint, ValueRTS, failed (52 of 52 pairs): tests/config/test_config.py::test_can_read_toml_env_variable,
   ::test_disable_before_enable_all_takes_effect, ::test_enable_all_disable_all_mutually_exclusive,
   ::test_enable_before_disable_all_takes_effect.
 - sphinx, ValueRTS, failed (51 of 51): tests/test_extensions/test_ext_autodoc_importer.py::test_import_native_module_stubs.
 - sqlalchemy, ValueRTS, failed: 14 tests (test/aaa_profiling/test_memusage.py and garbage-collection tests, e.g.
   MemUsageWBackendTest::test_with_inheritance, 56 of 56); no record: 68 tests. sqlalchemy's pairs stay flagged by
   other tests.
 - datasette, loguru, pvlib, pygments, seaborn, sqlglot, xarray: none.

**Rerun per tool (user's amendment, 23 December 2026, ~15:00Z; no comparison between tools looked at).** A flagged pair
is rerun only for the tool whose own row is flagged; a tool's row that passes the check stands. Reason: a clean row
needs no rerun, and testmon's recordings are single-process (pytest --testmon in one process) and unaffected by the
worker setting. Mechanics: ValueRTS always runs in a b1c_tools.py row (b1.run_pair), so a ValueRTS rerun is a row with
B1C_TOOLS empty (tools_on []), and a testmon rerun is a full row whose ValueRTS entries are a by-product, not scored.
Which tool's entries of which row are superseded is recorded per pair in results/b1c/PROJECT/tools_pertool.jsonl
({"rank", "start" of the old row, "superseded_tools", "standing_tools", "why"}); this applies also to the pairs
already rerun with both tools before this amendment (the clean tool's original entries stand). A rerun that flags
again under kind C is kept with the flag recorded. sqlalchemy stays held until a trial: ValueRTS only, 11 workers, on
2 pairs (the most and the fewest tests with no record), each on its own cores; losses gone -> ValueRTS rerun on all 56
pairs (testmon's rows stand if they pass); losses remain -> stop and report (a lasting cloud/PC difference, not load).

**Cloud priorities and cuts (user's decision, 23 December 2026, ~15:10Z; fixed before any B1c comparison exists).**
 Tier 1 (never cut): ValueRTS and testmon on all 12 projects, reruns of flagged rows, the overload check, the 40-pair
   comparison of 11 against 31 workers.
 Tier 2 (never cut): pytest-impacted on B1, B1b, B3 and held-out; order-in-file and pytest-impacted on B1c.
 Tier 3: EkstaP on B1c for all projects; NameRTS on B1c only where the declared inclusion rule admits it. Projects that
   fail the rule are recorded as "NameRTS not run (cost)" and never started.
 Tier 4: held-out NameRTS isolation and the 8 leftover xarray pairs, in idle cores only; first to stop.
A lower tier never takes a core or memory a higher tier is waiting for. Each 30-minute check reports the tier-1 pairs
left and the projected hours of each tier. Hard stop: when the user reports the credit at 15% or below, everything
unfinished in tiers 3 and 4 is recorded as "not run (cost)" and the machine is switched off or down; tier 1 and 2
rows are pulled, verified and pushed first.

**sqlalchemy trial: override (user, 23 December 2026, ~15:10Z).** For the 2 trial runs only (ValueRTS only, 11
workers; rank 31, 77 tests with no record in its 31-worker row, and rank 3, 2,302), the rule "no long run while a
dask or sympy run is active" is lifted. One pair at a time, on a CPU set no other job shares (logical CPUs 30 and 31,
the second threads of physical cores 14 and 15: no physical core is free of dask's and sympy's sets; listed in
~/cloud-queue/b1ct.reserved_cpus, which the scheduler keeps every other run off). Room is made by pausing tier 3
(the scheduler's "nrek" round), tier 4 (held-out NameRTS launchers frozen) and pytest-impacted (frozen), not dask
or sympy; all resumed when the trial ends. The load average is recorded at the start and end of each run. Losses
gone on both -> ValueRTS rerun on the other 54 pairs under the normal rule, testmon's rows stand where they pass.
Losses remaining -> no conclusion: one of the two pairs is repeated when dask and sympy have no run active, then
both results go to the user.

**datasette test_homepage_sort_by_relationships (user, 23 December 2026, ~15:10Z).** Fails in testmon's recording on
36 of 55 cloud pairs, 18 of 34 reruns at 11 workers, and 4 of the PC's 52 stored testmon DBs: a flaky test, not a
cloud difference. Treated as kind A (recurs everywhere): not flagged, disclosed with its count. No further datasette
reruns beyond the 4 started (ranks 53, 55, 64, 66); a second flag is kept and recorded. Where a clean tool became
flagged in a rerun (3 pairs), the clean tool's original entry stands (tools_pertool.jsonl).

**sqlalchemy after the trial (user's decision, 23 December 2026, ~18:05Z; no B1c comparison seen).**
1. The quiet-machine repeat is cancelled: the 12 kind-B tests are identical on both trial pairs (ranks 3 and 31, 11
   workers) and in all 56 of the 31-worker rows, so they are a fixed cloud difference, not load; the trial already
   separates the two.
2. ValueRTS only is rerun on the other 54 pairs at 11 workers, with the trial's CPU arrangement (one pair at a time on
   logical CPUs 30 and 31, which no other job shares), as tier 1 under the normal scheduling rule (nothing else is
   paused for it). The two trial rows stand as the reruns of ranks 3 and 31. testmon's rows stand where they pass the
   check.
3. New kind "B-fixed": a test with no record on the cloud in every rerun of a project and recorded on the PC. Listed per
   project, not flagged, not rerun again, disclosed in the paper. For sqlalchemy these 12:
   test/dialect/sqlite/test_dialect.py::AttachedDBTest_sqlite+pysqlite_3_54_1:: test_col_targeting, test_col_targeting_union,
   test_column_names, test_crud, test_no_tables, test_reflect_system_table, test_reflect_user_table, test_schema_names;
   test/engine/test_execute.py::SchemaTranslateTest_sqlite+pysqlite_3_54_1:: test_schema_translate_map_keys_change_name_added,
   _name_removed, _none_added, _none_removed. A rerun pair whose only kind-B tests are B-fixed is clean on kind B.
4. Kind C (21 to 23 per trial pair, 16 shared): checked against the PC's stored B1 recordings of sqlalchemy; tests that
   fail there too are kind A. Either way the standing rule applies: a second kind-C flag is kept and recorded, no third run.

**sqlalchemy: rerun started and "B-fixed" replaced by its cause (user's decision, 23 December 2026, ~18:50Z; no B1c
comparison seen).**
1. The 54-pair rerun goes ahead as decided (ValueRTS only, 11 workers, logical CPUs 30 and 31 shared with no other job,
   one pair at a time, tier 1, normal scheduling; ranks 3 and 31: the trial rows). No change to the recorder or the
   harness: B1's sqlalchemy recordings were made the same way.
2. Diagnosis (23 Dec, cloud, rank 31's parent): the 12 tests pass alone in a plain run and are recorded under the
   recorder with 1 worker. sqlalchemy's SQLite provisioning attaches "pysqlite_test_schema.db" (and the second test
   schema) by a path relative to the working directory, the same in every process, and removes it on engine disposal;
   the recorder runs one pytest process per test file in parallel in one directory, so these files collide ("attempt to
   write a readonly database"). The kind "B-fixed" of 6514215a5 is replaced by this rule: tests that use sqlalchemy's
   attached SQLite schema (defined from the test source by the schema they use, not by observed failure; listed once,
   with the script that lists them) are not flagged and not rerun when they have no record or fail in a recording; the
   count per pair is recorded. Any other kind-B or kind-C test is handled by the existing rules.
3. Idea only, not for now: one working directory per recording process would remove the collision (no src change now).

**Cloud priorities, fixed (user's decision, 23 December 2026, ~18:40Z; no B1c comparison seen). Replaces the tier list
of 23 December ~15:10Z where they differ.**
 Tier 1, in this order when they compete for a place: a) dask and sympy, ValueRTS and testmon; b) the sqlalchemy
   ValueRTS rerun (53 pairs left); c) xarray's 12 reruns, not waiting for dask and sympy to finish: each starts as soon
   as its pinned CPU set is free, ahead of every lower tier, tier 3 and 4 runs paused to free the set if needed; d) the
   40-pair comparison of 11 against 31 workers, started when a) has fewer runs than its places, not after everything else.
 Tier 2: pytest-impacted on B1, B1b, B3 and held-out, up to 3 jobs at a time (no timing is taken on the cloud); then
   order-in-file and pytest-impacted on B1c.
 Tier 3: EkstaP on B1c; NameRTS on B1c where the inclusion rule admits it.
 Tier 4: held-out NameRTS isolation, idle cores only.
 Filling the machine: the load is kept between 28 and 34. Under 28 with nothing of tier 1 waiting, the next lower-tier
   job starts; above 40 for 5 minutes, the lowest tier is stopped first. A lower tier never holds a core or memory a
   higher tier waits for.
 Scoring: B1c is scored once, when tier 1 a) to d) are complete and every row has passed the overload check; it does not
   wait for tiers 3 and 4. The user is told the moment that point is reached, and scoring waits for the user's go.
 Hard stop: when the user reports the credit at 15% or below, unfinished tier 3 and 4 work is recorded as "not run
   (cost)"; tier 1 and 2 rows are pulled, verified and pushed first.

**Reruns at most once (user's decision, 23 December 2026, ~19:30Z; no B1c comparison seen).** A row is rerun at most
once. A rerun row that is flagged again, kind B or kind C, is kept as recorded, with the flag and its counts stored; no
third run, on any project. Reason: at the correct worker setting the flag reflects the recorder's own behaviour (the
same whole-file set-up failure of test/dialect/test_suite.py is in 10 of the PC's 52 stored B1 sqlalchemy maps), and
rerunning until clean would select favourable recordings. sqlalchemy rank 2 (b1ct-sqlalchemy-r2-vr11-a1: 1,463 tests
set-up failed, 1,461 of them in test_suite.py; 741 kind B outside the attached-schema list) stands as recorded and
flagged; the rerun continues. Recorded per project for the paper: rerun rows, rows clean after the rerun, rows kept with
a second flag, and the tests without a record on those rows; for sqlalchemy also the reruns with the whole-file failure
of test_suite.py, beside the PC's 10 of 52.

**testmon's recordings and the dask ordering test (user's decision, 24 December 2026, ~02:55Z; no B1c comparison seen,
no B1c row scored).**
1. testmon's own check. The overload check counted distinct test names in testmon's database, which a cut-short
   recording passes: testmon 2.2.0 lists every collected test at the start and writes the records in batches of 250, so
   a run that crashes at a batch close (a test removed the working directory) keeps a partial database
   (results/PAPER_CHECKS_1224_RUNS.md). From now testmon's check counts the tests with a database entry (a recorded
   execution with a duration) against the plain run's tests, and flags a recording short by more than 1%.
2. testmon's recordings that are reruns or re-recordings from 24 December run with the harness plugin plug/cwdguard.py
   (PROVISO_TESTMON_CWDGUARD=1; TOOL_ADJUSTMENTS.md), which puts the process back in the tree when a test has removed or
   changed the working directory. It is used for testmon's runs only. Before any rerun, controls: with the plugin, one
   datasette and one sphinx pair record every test of the plain run (skips included); on one pair whose recording is
   complete (pvlib), the plugin changes neither the database's test set nor the selection.
3. B1c, tier 1, before scoring: testmon rerun with the plugin on datasette's 53 short rows and loguru's 10. sqlalchemy's
   46 and sympy's 17 are checked for whether they are short only by skipped tests; if not, they are rerun too.
4. Scoring waits for item 3 as well as the 40-pair comparison of 11 against 31 workers.
5. dask/tests/test_order.py::test_string_ordering_dependents is flaky under the recorder: a kind-C flag from this test
   alone is recorded and does not trigger a rerun. Rows already rerun stand (dask r1, r9, r13, r17, r23, r30, r49, r60;
   r23 and r60 kept with a second flag).

**testmon's short recordings: causes, reruns and reporting (user's decision, 24 December 2026, ~03:55Z; no B1c
comparison seen, no B1c row scored).** The controls of 24 December (results/papercheck1224/tm_cwdguard_controls.json):
the plugin gives datasette a complete recording and leaves pvlib unchanged; sphinx (B1b sphinx-10021) still stops,
inside testmon (IndexError in testmon_core.py get_file), with no working-directory change; B1c loguru rank 43 rerun with
the plugin stays short (1,250 of 1,360 tests).
1. datasette continues with the plugin: B1c's pairs on the cloud (tier 1), and the 52 stored B1 pairs (on the PC while C:
   allows, else on the cloud with machine="cloud"). Old rows are kept under dated names.
2. The other cut-offs (sphinx-10021; B1c loguru rank 43; B1 dask's 2 pairs; B1b pylint-4339) are diagnosed, at most 3
   hours of work, on the PC or idle cloud cores, with pytest's output kept: the cause for each, whether an adjustment of
   the same kind as pygments' (TOOL_ADJUSTMENTS.md) applies, and whether a plain `pytest --testmon` in the project,
   without the harness, crashes the same way.
3. If such an adjustment fixes a cause: the controls are run again (one affected pair records every test of the plain
   run; pvlib unchanged), the adjustment is listed in TOOL_ADJUSTMENTS.md, and testmon is re-recorded on the affected
   stored cases and on B1c's loguru pairs.
4. Rerun rule, amended: a row gets at most one rerun per listed adjustment that fixes a tool's crash. B1c loguru rank 43
   may be rerun once more under a working adjustment. The at-most-once rule for flags that reflect a tool's normal
   behaviour (23 December) is unchanged.
5. If the 3 hours pass without a working adjustment for a cause, the work stops there: those recordings stay as
   recorded, flagged "testmon recording short", with the count of tests recorded per row.
6. H1 and H2 are computed on all pairs, as declared. A sensitivity analysis repeats both without the pairs whose testmon
   recording is short by more than 1% after all reruns. Both are reported. The same two-way reporting applies to B1,
   B1b and B3.
7. Scoring of B1c waits for items 1 to 5 and the 40-pair comparison of 11 against 31 workers.

**loguru's short testmon recordings (user's decision, 24 December 2026, ~05:10Z; no B1c comparison seen, no B1c row
scored).** B1c loguru's short testmon recordings (ranks 43-49, 51, 60, 61, and rank 43's rerun with the plugin, round
tmcg) are kept as recorded, flagged "testmon recording short", with the tests recorded per row
(results/b1c/loguru/testmon_short.json: 1,249-1,250 of 1,325-1,360 plain-run tests). No file-ignore is used: the
cut-off comes from loguru's own test (tests/test_repr.py monkeypatches builtins.callable with a function that calls
itself; pytest stops with an INTERNALERROR after test 1,361 with or without testmon), and the plain run is cut at the
same test, so this is testmon's real behaviour there. Rank 43's rerun row stands. The 9 held reruns (ranks 44-49, 51,
60, 61) are cancelled. The declared sensitivity analysis (H1 and H2 without the pairs whose testmon recording is short
by more than 1%) covers these pairs.

**Recording processes and the 40-pair comparison (user's decision, 24 December 2026, ~05:45Z; no tool comparison
seen: the 10 comparison pairs reported so far, 9 of them before this decision, concern ValueRTS's own maps and
selections at 11 against 31 recording processes only).**
1. B1c's sqlalchemy and xarray recordings stay as they are, at 11 recording processes; they are not redone at 4 (B1's
   PC maps of both projects were recorded with 4 processes on CPUs 0-5). Reason: the count is a run setting; more
   processes only add always-run tests to ValueRTS (measured under 0.2% of suite time on sqlalchemy), so the difference
   works against ValueRTS and cannot remove a failing test from its selection.
2. The number of recording processes and the CPU set of ValueRTS's recordings are established for the paper, from
   stored data and logs only, for every project of B1, B1b, B3, held-out and B1c (per row group: first round, reruns),
   with the source of each figure, and "not established" where it cannot be.
3. The 40-pair comparison resumes. For every pair with a selection difference or an "other" map difference (including
   datasette ranks 0, 1, 2 and 15), one more recording at 11 workers is made, and the 11-against-11 difference is
   reported beside the 11-against-31 one: tests whose record differs, tests selected in one and not the other, and why
   (failed in recording, time-based, random input, other).
4. Rule: a project's 31-worker rows stand if, on its comparison pairs, the 11-against-31 selection differences are no
   larger than the 11-against-11 ones. Otherwise that project's remaining 31-worker ValueRTS rows are rerun at 11 (one
   rerun, as the rerun rule allows) before scoring. The verdict is reported per project; the work waits for the user
   only if a project fails.
5. Scoring waits for the user's go.

**Correction to the amendment of 24 December ~05:45Z (main session, 24 December 2026, ~06:00Z; a correction of fact, no
decision changed).** Its item 1 says B1c's sqlalchemy and xarray recordings are at 11 recording processes. That holds
for sqlalchemy (all 56 standing rows: 11 processes on CPUs 30-31). For xarray it holds only for the 12 reruns (11
processes on CPU 28 or 29); its standing first-round rows (46 rows, 44 ranks) were recorded with 31 processes, each on
one CPU of 0-7 (results/RECORDING_PROCESSES.md 08dc47eff; row fields mem.record_processes and cpu_set). The statement
came from the main session's report to the user, not from the rows. xarray's 31-process rows are covered by item 4's
rule like every project's.

**Which B1c row scoring reads (user, 24 December 2026, ~07:55Z; declared before any tool comparison is seen).** No
B1c tool comparison has been computed or seen; the 40-pair comparison reports concern ValueRTS's own maps and
selections only. Scoring reads, per pair and per tool, the first-round step-4 row (results/b1c/PROJECT/tools.jsonl)
unless that tool's row was superseded under the rerun rules (tools_superseded.jsonl for the whole row,
tools_pertool.jsonl for one tool), in which case it reads the rerun row that replaced it (the rerun's row in
tools.jsonl, or in the round named by replaced_by_round, e.g. tools-tmcg.jsonl). Rows of the comparison rounds
(tools-cmp40.jsonl, tools-cmp40b.jsonl) are never scored; each of those files carries a marker line saying so.
Checked on the rows (main session, 07:55Z): after tools_superseded.jsonl, only dask has two standing tools.jsonl rows
for one rank (ranks 1, 23, 30, 49, 60: the first row's ValueRTS entry is superseded per tool, its testmon entry
stands; the later row is the ValueRTS rerun), so the rule reads one row per pair and tool everywhere. B1c scoring
still waits for the user's go.

**pylint and sympy: ValueRTS rerun at 11 recording processes (user, 24 December 2026, ~08:40Z and ~09:05Z; no
tool comparison seen).** pylint fails item 4's rule of the ~05:45Z amendment: on its 4 comparison pairs, the
11-against-31 selection differences (S 19, F 20 tests, path-renamed test ids counted as one test) are larger than
the 11-against-11 ones (0). Its 40 standing 31-worker ValueRTS rows (ranks 0-39) are rerun at 11, once each, ValueRTS
only (B1C_TOOLS empty), through the scheduler's per-tool rerun list (~/cloud-queue/b1ct.pertool.json), with
tools_pertool.jsonl superseding each first-round ValueRTS entry; testmon's entries of those rows stand. sympy's 4
standing 31-worker ValueRTS rows (ranks 0, 1, 4, 5; recorded 23 Dec 11:29-11:30Z) were not among the compared
projects; they are rerun the same way at 11, once each (user). Both are tier 1; the overload check (B1C_PREREG.md
85a4ff329) applies to the new rows. Each old map folder (map, selections, testmon database) is kept under
proviso-work/v2/kept/ before the rerun replaces it. sqlalchemy has no standing 31-worker ValueRTS row (all 56 rerun
at 11), so its comparison cannot change a row; it was stopped (user, ~08:50Z) and its figures are descriptive only:
11-against-11 selection differences 1,635 (ranks 12 and 20) against 1,694 at 11 against 31, because the whole-file
set-up failure of test_suite.py occurs at random. dask has no standing 31-worker ValueRTS row. B1c scoring waits for
the user's go.

**testmon rows of unknown short status and duplicate re-recordings (user, 24 December 2026, ~14:50Z; decided without
any tool comparison seen; before the freeze file is committed).**
1. testmon rows whose short status cannot be checked (database gone): H1 and H2 on all pairs are unaffected. The
   sensitivity analysis is reported two ways: (a) unknown rows counted as not short, (b) unknown rows left out together
   with the known short ones. Both are in SCORE_20261224.md with their pair counts. The 93 are listed by project in the
   freeze file, with why each database is gone. (Freeze dry run, 24 Dec ~13:00Z: sqlalchemy 46, xarray 12, pylint 12,
   datasette 11, sphinx 10, loguru 2; known short by more than 1%: loguru 10.)
2. datasette ranks 5 and 6: scoring reads the earlier re-recording if it is complete (every test of the plain run
   recorded); otherwise the later. The other row is marked "duplicate, not scored". General rule: where a pair has two
   rows from the same adjustment, the earliest complete one is scored.
3. Then as given: freeze file, stop check, scoring script committed, one run, SCORE_20261224.md pushed and sent.
4. Then the paper-numbers script, with testmon's end-to-end figures recomputed beside TRACKF_E2E_FINAL.md's ValueRTS row.

**Duplicate re-recordings: fallback (user, 24 December 2026, ~15:20Z; no tool comparison seen; before the freeze file
is committed).** datasette ranks 5 and 6: if the earlier re-recording's completeness cannot be shown from stored
evidence (the row's own counts, the run's log, the 24 Dec check outputs), the later one is scored, whose database
exists and passes the check. The freeze file records which row is scored for each rank and on what evidence. The same
fallback applies to any other duplicate pair: the earliest row whose completeness can be shown is scored.

**Tonight's cost cuts withdrawn (user, 24 December 2026, ~19:30Z).** The user reported the credit at 56%, far above the
15% hard stop, so the declared tier rule applies. The two cuts made at ~18:20Z are withdrawn: sqlalchemy's tier-3
round (NameRTS single-process and EkstaP) on B1c runs, as the inclusion rule admitted it, and the "NameRTS not run
(cost)" record for it is withdrawn; the last held-out NameRTS isolation chunk of urllib3 (c3, 13 pairs) runs, and its
"isolation not run (cost)" record is withdrawn. Reason: the hard stop was not reached, and cutting a project after
other tools' rows were seen is what the rule excludes. The three-stop rule for NameRTS isolation jobs still applies
(three memory-guard stops: "isolation not run (cost)" with the measured peak).
