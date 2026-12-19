# Second held-out set (held-out 2): selection rule

> Written and committed 2026-12-19 (user's instruction of that day) **before any candidate's tests or history were
> looked at for this set**. Preparation only: no tool (ValueRTS, testmon, NameRTS, EkstaP, TDAD) runs on any candidate,
> and nothing here goes ahead of the current queues. The user decides whether the set is run after the current queues
> finish.

**This set is added after the first held-out results were seen.** It is reported separately from the original six
held-out projects (networkx, boto3, packaging, urllib3, s3transfer, fsspec; results/heldout/SELECTION.md), never pooled
with them, and it is reported whatever it shows. Nothing about the tool is chosen because of it (the tool is frozen at
proviso-v2.6.0).

## The rule

The original held-out rule as it stands in results/heldout/SELECTION.md ("Rule as applied", C0 to C8, the order of
evaluation, the test-dependency rule, Step 4 and its clarification), with the same source ranking and the same fixed
dates, and with these changes and nothing else:

1. **Size (replaces C3's time threshold; C3's "at least 20 test files" stays).** The plain suite at the newest
   qualifying commit, offline, takes **at least 600 s (10 minutes)** on this machine, measured as C3 measured it (the
   probe's offline run, side slice, nice 19), and runs **at least 5,000 tests** (that run's JUnit test count, as
   SELECTION.md's "Tests" column). C7's upper limit stays: the plain suite finishes within 3,600 s offline at the newest
   and at the oldest qualifying commit.
2. **Exclusion (added to C5).** The repository is not a project of B1, B1-H (the original six held-out projects), B1b
   or B3, and not a project any ValueRTS version was developed or debugged on. Mechanically, a repository is excluded
   when any of these holds:
   - C5's existing list, rebuilt on the date of the probe (every repository named in research/ by URL or as an
     instance id, B1, B1b, NameRTS's benchmark; pytest, pytest-dev projects and pytest plugins);
   - it is one of the original six held-out projects, or one of B3's repositories (results/b3-*);
   - there is a ValueRTS run, record, row or map for it: a directory named for the project under
     research/v2/results/ or ~/proviso-work/v2/, or the repository as the source of a task or case in research/agent/
     (the pre-v2 ValueRTS pilots);
   - it is named in src/ (the tool's own code, tests or fixtures) as a project the tool was checked on.
3. **Selection.** Candidates are taken in the original ranking order: the plan's six candidates (networkx, mypy,
   astropy, hypothesis, black, pandas), then the top PyPI packages from rank 1 (hugovk/top-pypi-packages 2026.10.1, as
   SELECTION.md). **The first two that pass every criterion are the set.** After the first tool run on a project of
   this set, no project is replaced for any reason (Step 4's clarification applies as written, with "two" for "six").

## How the probe applies it (fixed here)

- Fixed date 2026-12-01T00:00:00Z, as the original rule: the same commits, releases and dependency cut-off
  (`uv --exclude-newer`). Because the date and the ranking are the same, a candidate's results recorded by the original
  walk (results/heldout/walk.json, the per-candidate result.json) for criteria this rule does not change (C0, C1, C2,
  C3's file count, C4, C6, C8) are reused as recorded; a recorded offline suite time below 600 s fails the new size
  criterion without a new run; the exclusion is checked afresh for every candidate.
- Every candidate examined is listed in order with the first criterion it fails, up to the second that passes.
- **"Do 50 consecutive commits build"**: C6 as written (the 50 most recent qualifying commits; install, collect and at
  most 10% failing at the newest and the oldest, offline), then Step 4's pre-check on the 50 parents (installs and
  collects offline; at least 40 usable). A candidate under 40 usable pairs fails, and the next in the ranking is
  examined.
- The probe runs on the side slice (CPU 5, nice 19, idle IO, 2 GB) and gives way to every other job. A candidate whose
  suite cannot run there (memory over 2 GB, or one CPU making it exceed 3,600 s where the project configures parallel
  runs) is reported as needing the main slice, and the probe waits for the user.
- Output: results/heldout2/SELECTION.md and walk.json, beside this file's rule; a candidate's clone and environment
  under ~/proviso-work/v2/heldout2/.
