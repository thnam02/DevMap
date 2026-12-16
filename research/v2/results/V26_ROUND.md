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
- **Track F** (when E is done): ValueRTS's selection timing for the new version in a short quiet slot. Then every report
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
