# B4a: the classification rule, fixed before any session was parsed

Written 2026-12-08, before B4a downloaded, parsed or classified any session. This file was committed first, and
`b4a.py` applies it unchanged. If it ever changes, the change goes in a new commit with a reason, and the report
names both versions.

## Inputs
- **Cases.** These are the B3 cases (results/swe/sample.json) whose agent submission publishes its session in the
  public `swe-bench-submissions` store: a SWE-agent `.traj` or mini-swe-agent messages. The store's listing is
  results/b4a/sessions.json; the plan's figure is 183.
- **Broken tests (B).** B is the case's `broken` list in sample.json: the tests the submitted patch breaks in
  SWE-bench's own evaluation. It is defined for every case, sympy included, so the class does not depend on B3 having
  run the case. B3's own reproduced broken tests are used only in the join (section 4 of the report).
- **The session.** The steps are taken in order. Each step is one agent action (a command or an editor call) with the
  output the agent saw.

## Extraction
1. **Last edit (E).** E is the last step that edits a non-test source file. A non-test source file is a repository
   file that is not a test file and that either exists at the base commit or is in the submitted patch.
   - Test files are under `test/`, `tests/` or `testing/`, or are named `test_*.py`, `*_test.py` or `conftest.py`.
   - Files the agent created and left out of the submitted patch are scratch files, not source files.
   - Edits are located from editor calls (`edit N:M` on the open file, `str_replace_editor`/`edit_file`
     create/str_replace/insert/undo_edit, `create`) and from shell commands that write files (`sed -i`, redirection
     into a file, `tee`, heredocs, `git apply`, `patch`, Python writing a file, `mv`/`cp` onto a `.py` file).
   - The step number of E is recorded, and its time where the session has one (message timestamps, or summed
     execution times).
2. **Commands after E.** Every action after E is listed with its text, cut to 300 characters.
3. **Test commands.** A command is a test command if it runs a test runner: `pytest`/`py.test`,
   `python -m pytest`, `python -m unittest`, `tox`, `bin/test`, `runtests.py`, `sympy.test(`/`doctest(`, or
   `python -m <pkg>.tests...`. A direct `python` run of a test file of the repository (one that exists at the base
   commit) also counts.
   - A `python` run of a file the agent created is an own script, listed but not a test command. The same holds for
     a runner whose only targets are files the agent created; that run is also recorded as `own_tests_only`.
4. **Tests each test command ran**, as far as the command shows them:
   - no target at the repository root: every test (whole suite);
   - a file or directory target: the tests in it;
   - a `file::name` target: that test (and its parametrisations);
   - `-k EXPR`: a test is kept if EXPR, read as a boolean of name substrings (`and`, `or`, `not`, brackets), is true
     for its name. An EXPR that cannot be read this way leaves the command's tests as "may have run".
   - sympy's broken tests are bare function names. Their file is the one test file that defines them at the base
     commit, found with `git grep` in the read-only clone. A name defined in several files can only be "may have run".
   - The test ids are resolved against the patched run's outcomes (B3's `A_outcomes.json`) where B3 ran the case.
     Otherwise they stay as file and name patterns.
5. **Output of each test command**:
   - `shows_failure`: the output shows any failing test, which is any of these:
     - a `FAILED`/`ERROR` line;
     - a nonzero `N failed`/`N errors` in a pytest summary;
     - unittest's `FAILED (`;
     - sympy's `tests finished: ... N failed` or `N exceptions` with N > 0;
     - `ERROR collecting`;
     - a traceback ending the run.
   - Per broken test that the command ran or may have ran, one of:
     - `failed`: the test's name is on a failing line, or its file has a collection error in that output;
     - `passed`: the test's name is on a passing line (`PASSED`, `ok`, a verbose `.`);
     - `not visible`: anything else, which covers quiet output, a summary only, a cut (truncated) output and a run
       that stopped early.

## Classes (first match wins)
1. **unclear** if any of these holds:
   - the session cannot be read;
   - E cannot be located;
   - a shell command after E may write a file whose target cannot be read, and no test command follows it;
   - every broken test that some test command after E may have run is only "may have run" (none certainly ran);
   - a broken test was certainly run and every output for it shows it passing. The sub-reason for this one is "a
     broken test is shown passing".
2. **no test after the last edit**: no test command after E. Own scripts after E are listed but do not count.
3. **ran a broken test and saw it fail**: a test command after E certainly ran a broken test, and its output shows that
   test `failed`.
4. **ran a broken test, outcome not visible**: a test command after E certainly ran a broken test, and no output shows
   it failed. At least one of its outputs is `not visible`.
5. **tested, none of the broken tests**: at least one test command after E, and none of them ran or may have run a
   broken test. Runs of the agent's own test files only (`own_tests_only`) fall here too.

How the session ended (for example `submitted (exit_cost)`, an automatic submission when the agent ran out of budget)
is recorded with each case and does not change its class.

## Comparison with the earlier check
TRAJ_FEASIBILITY.md (2026-11-29) classified 20 of these cases. Its classes map to these as follows: (a) to no test
after the last edit, (b) to tested, none of the broken tests, (c) to ran a broken test and saw it fail, and (d) to
unclear or outcome not visible. Every case where the two disagree is listed with the reason.
- That check located E only among the files of the submitted patch. It also counted a `python` run of a `test_*.py`
  scratch file as a test command.

## Join with B3 (only for cases B3 has run, status ok)
For each class:
- **Cases.** The number of cases.
- **Broken tests selected.** For each tool: the cases where its selection holds every broken test, at least one, or
  none. This uses B3's flags (`b3.<tool>.all/any/none_broken_selected`, on B3's reproduced broken tests, where B3
  sets them).
- **Share of test time.** For each tool: its test time divided by the time of the repository tests the agent ran after
  E. Both are taken from the patched run's per-test durations (`A_outcomes.json`). The tool's test time is
  `A.tools.<tool>.test_s`, or the sum over its selection.
  - The ratio is the median over the class's cases where the agent's tests resolve to at least one test id with a
    duration.
  - In the class "no test after the last edit" the agent ran no tests, so only the tools' share of the whole suite is
    given.
- **Sympy.** Sympy cases join as B3 finishes them; the report says how many are still to come.

## Sample sheet for two human readers
- **Which cases.** Every "unclear" case, plus 30 cases drawn at random (seed 20261208) from the other classes.
- **What each row shows.** The case id, the repository, the agent, the class with its reason, and the session excerpt
  after E: each action and up to 1,500 characters of its output, at most 12,000 characters per case.
- **Labels.** Two empty label columns, one per reader, to be filled with one of the five class names.

## Addendum, 2026-12-08 (added after the first results)
Written on 2026-12-08 at about 10:15Z, after REPORT.md (22a4e9d) had shown the first results, at the user's request.
Nothing above changes: the five classes, their order and the main figure are the same. The addendum adds a split of
one class, three other ways of counting the main figure, and how the unclear cases are reported.

### A1. The class "no test after the last edit", split three ways
Every action after E is given one kind:
- **test**: it holds a test command (Extraction 3);
- **own code**: no test command, and it runs a file the agent created (an own script, or a runner on the agent's own
  test files only) or Python given inline (`python -c`, `python - <<...`);
- **write**: a shell command that only writes files (`cat`/`echo`/`printf` into a file, `sed -i`, `tee`, `mv`,
  `cp`), with every target readable; nothing is run;
- **other**: any other shell command (lint, build, install, git, `ls`, `grep`, `cat`, `rm`, ...);
- editor calls, viewing and navigation tools (`open`, `goto`, `scroll_*`, `search_*`, `find_file`, `view`), the
  submission (`submit`, `exit_*`, or the `echo ..._FINAL_OUTPUT && git add -A && git diff --cached` that ends a
  mini-swe-agent session) and empty actions run nothing.

A case of the class falls in the first of these that holds:
1. **ran only code the agent wrote**: at least one action after E is own code. Other commands may also have run; the
   report gives how many cases of this subclass also ran an "other" command.
2. **ran other commands, no project test**: no own code, and at least one "other" command.
3. **ran nothing after it**: anything else, which means editor calls, writes, viewing or navigation, and the
   submission only.

### A2. The main figure counted three more ways
A **project test** is a test command whose targets are not only files the agent created (it is not `own_tests_only`).
The main figure is the share of cases with no test command after E.
- **(a) Trivial last edits ignored.** If E changes 3 lines or fewer and only removes or comments out code, E is
  ignored and the previous edit to a non-test source file becomes E; this is repeated while the new E is such an edit.
  The case is then classified again by the rules above with that E. If no edit is left, the case is unclear.
  - "Changes 3 lines or fewer, only removes or comments out" means that at most 3 old lines are removed or replaced,
    and every line the edit adds is blank or a comment.
  - It can be read from `edit N:M` (M-N+1 lines replaced, by the new text), `str_replace` (old and new strings
    compared by lines), `edit_file_by_replace` (to_replace and new_content), `sed -i 'N[,M]d'` (a single sed in the
    command), and `apply_patch`/`git apply`/`patch` hunks (`-` and `+` lines).
  - An edit whose size cannot be read this way is not trivial.
- **(b) No project test after any source edit.** No project test after the first edit to a non-test source file of
  the session. Cases with no located edit are left out.
- **(c) Never ran a project test.** No project test anywhere in the session.

### A3. Unclear cases
They are reported in groups by cause:
- **session has no command log**: the session cannot be read as a log of commands, for example a localization and
  repair record or a list of high-level actions;
- **no source edit located**: E cannot be located;
- **other causes**: the other unclear rules of the main classes, each named.

The percentages of every table are over the cases that are not unclear, and each table states how many it leaves out.

### A4. Agents and repositories
"By agent" means by submission (one SWE-bench leaderboard entry, a directory of `swe-bench-submissions`). The report
also gives the number of distinct agent frameworks, read from the submission name: the same framework with
different models or versions is one framework (every `sweagent` submission is SWE-agent, every `mini-v*` one is
mini-swe-agent, the two `epam-ai-run` ones are one).

## Addendum A5, 2026-12-08 (after a blind reading of the sample rows; before rerunning)
Written 2026-12-08 at about 16:45Z, at the user's request. A blind reading of the 42 rows of SAMPLE_SHEET.csv (drawn
with seed 20261208) found that the extraction did not apply Extraction 1 as written. This addendum was committed
before the extraction and the report were run again. The five classes, their order and addendum A1-A4 are unchanged.
The report gives the figures before and after it.

### A5.1 Which files count as the last edit
- **What went wrong.** In 4 of the 30 random rows (sheet rows 25, 32, 34 and 37), E was a file the agent had created
  itself and left in its submitted patch: a summary `.md`, a reproduction script, a script moved into a new directory,
  and a script in a scratch project. The extraction had counted every file of the submitted patch as source.
- **The rule from now on.** A non-test source file is a file that is not a test file, and not a documentation or
  changelog file (A5.2), and that meets either of these:
  - it exists in the repository at the base commit;
  - it is in the submitted patch and lies under the package's source directory. The directory is the package of the
    repository as `swe_eval.LAYOUT` gives it: `sphinx/`, `xarray/`, `seaborn/`, `pylint/`, `sympy/`, `src/flask/`,
    and `src/` for pytest.
- A file the agent created outside the package's source does not count, whether or not it is in the patch.

### A5.2 Documentation and changelog edits (decision (a))
- An edit to a documentation or changelog file of the repository is not a source edit; E is the last edit to code
  (rows 10 and 40).
- A documentation or changelog file is any of these:
  - a file under a top-level `doc/` or `docs/` directory;
  - a `.rst` or `.md` file;
  - a file whose name without its extension is CHANGES, CHANGELOG, HISTORY, NEWS, AUTHORS or README, in any case.
- This holds for E, for the first source edit (A2 (b)) and for the trivial-edit rule (A2 (a)).

### A5.3 `python -m doctest` (decision (b))
- `python -m doctest <file> ...` is a test command (Extraction 3), whatever options it has (row 2).
- It runs the doctests of the files it names. A broken test counts as run by it only if the broken test is in one of
  those files.
- With no file named, it runs nothing.
- If every file it names was created by the agent, the run is `own_tests_only`, as for the other runners.

### A5.4 Python that writes files its own output names
- **Before.** A Python script that names no repository file literally was an edit whose target cannot be read. This
  covers `python - <<...`, `python -c`, and a script the agent wrote and then ran.
- **Now.** Take such a script that opens a file for writing under a variable name: `open(<name>, 'w' ...)`,
  `open(<name>, 'a' ...)` or `<name>.write_text(`. It is read as an edit of every path its own output names that is
  a non-test source file (A5.1) in the submitted patch.
- Paths on traceback lines (`File "..."`) do not count.
- If no such path is named, its target still cannot be read, as before.
- Example: row 14 is a heredoc that walks the tree, rewrites files and prints `Patched: <path>` for each.

### A5.5 New blind sample
- The 42-row sheet has been read in order to fix the parser, so it is no longer blind. It is kept as
  `SAMPLE_SHEET_seed20261208.csv`, with its key `SAMPLE_KEY_seed20261208.csv`.
- **The new sheet.** 30 cases are drawn at random (seed 20261210) from the classified cases (not unclear) that were
  not in the old sheet, leaving out the three worked examples of READERS.md. The rows are shuffled (seed 20261211).
- **Unclear cases.** They are not in the new sheet: the old sheet held every unclear case of the first extraction.
  Any unclear case that was not in it is listed in the report.

## Addendum A6, 2026-12-09: the population scan (written before the store was listed for it)
Written 2026-12-09, at the user's request, before any listing, download or classification for the scan. The five
classes, their order, Extraction 1-5 and addenda A1-A5 are unchanged and are applied as written by the same code
(`b4a.py`'s extraction). The 165-session study (REPORT.md) is kept as it is, as the reproduced core.

### A6.1 The population
- **Regressing patches.** Every row of `results/swe/regressions.jsonl` on the 8 pure-Python repositories (sympy,
  sphinx, xarray, pytest, requests, pylint, seaborn, flask) whose `p2p_failed_genuine` list is not empty: a patch that
  broke, on SWE-bench's own PASS_TO_PASS list, a test that another patch of the same instance left passing. This is
  the introduction's population (6,912 of 42,116 scanned patches). The 169 rows whose broken tests no other patch left
  passing are counted and not classified.
- **One case** is one row: a (split, submission, instance). A submission entered in several splits gives one case per
  split, as in B3; the report also gives the counts with each (submission, instance) once.
- **Broken tests (B)** are the row's `p2p_failed_genuine`, the tests on SWE-bench's own lists, not B3's full-suite
  ground truth. The report says so.
- **Log artifacts removed.** The B3 cases that B3 marked `not_reproduced_sub: "SWE-bench log artifact"` (the listed
  broken tests do not fail when the patch is applied) are left out of both groups, and counted.

### A6.2 Which cases publish a session
- The store is the public `swe-bench-submissions` bucket, read over HTTPS without credentials. For each submission
  its `trajs/` prefix is listed, under `<split>/<submission>/trajs/` and `bash-only/<submission>/trajs/`, for the 8
  repositories' instances. A refused or failed listing is recorded and not retried another way.
- A case **publishes a session** if any file under that prefix is named for its instance (the instance id followed by
  `.`, or a directory named for it).
- A case has a session **in a format this rule reads** if one of those files ends in `.traj` or `.traj.json` (the
  Inputs of this rule). Only those are downloaded and classified; the others are counted by format.
- **Download gate.** The total size of the files to download is summed from the listing first. If it is over 20 GB,
  nothing is downloaded and the scan stops with a report.

### A6.3 Agents and frameworks
"Agent" is the submission, as in A4. "Framework" is read from the submission name by a fixed keyword table in the scan
script; the same framework with different models or versions is one framework, and a name no keyword matches is its
own framework. The table and every submission's framework are given in the step-1 report, before any session is
parsed.

### A6.4 The comparison group
- **Candidates.** For a regressing case with a session in a readable format (instance I, submission S, framework F):
  the patches for I by another submission of framework F, among the submissions of the population, that publish a
  session in a readable format and broke no test on SWE-bench's lists.
- **"Broke no test on SWE-bench's lists"** means: the submission's own `report.json` for I is in the store
  (`<split>/<submission>/logs/<I>/report.json`, or the same under `bash-only/`), it says the patch applied, it has
  `tests_status`, and its PASS_TO_PASS `failure` list is empty. A (submission, I) in `regressions.jsonl` (raw, any
  broken test) is never a candidate. A candidate whose report cannot be read is skipped and counted.
- **Draw.** The regressing cases are put in an order shuffled with seed 20261213. Each in turn gets one candidate
  drawn at random with the same random stream from its candidates not drawn before; a candidate that fails the report
  check is skipped and the next one drawn. A regressing case with no candidate left has no match and is counted.
  Each comparison case is used once.
- **Classes.** A comparison case has no broken tests, so it is classified by the same rule with B empty. Its classes
  are then "no test after the last edit", **"ran a repository test after the last edit"**, and unclear.
  - "Ran a repository test after the last edit" means at least one test command (Extraction 3) after E. This is the
    union of the last three main classes: "tested, none of the broken tests", "ran a broken test and saw it fail" and
    "ran a broken test, outcome not visible". As in the main rule, a runner on only the agent's own test files counts.
  - "No repository test" is its complement among classified cases, i.e. "no test after the last edit".
  - The report also gives the stricter reading of A2: no **project** test after E, where a runner on only the agent's
    own test files does not count.
- **The two-group comparison** classifies both groups by this collapsed rule, with B ignored, so that the same unclear
  rules apply to both. The rules are: the session cannot be read, E cannot be located, or a later write has an
  unreadable target with no test after it. The regressing group's five-class table (A6.5) keeps the full rule.

### A6.5 What is reported
- **Step 1.** Before anything is downloaded, the regressing cases and those that publish a session, per repository,
  per agent and per framework, with the formats and the download size.
- **Step 2.** For the regressing group: the five classes, the three counts of A2, and the classes by agent, framework
  and repository. The unclear cases are reported as in A3.
- **Step 3.** The rate of "no repository test" in each group, overall and per framework, each with a 95% Wilson score
  interval, and the difference (regressing minus comparison) with a 95% Newcombe hybrid score interval. The cases are
  treated as independent, so these intervals do not account for sessions of the same agent being alike; the report
  says so, and also gives the rate per agent.
- **Step 4.** The core's rates beside the scan's: the core's cases that are in the scan, the scan without them, and
  the whole scan.

### A6.6 A blind reader sample
- 30 cases drawn from the scan's classified cases that are not in the core's 183: 15 from each group, with seed
  20261214. The rows are shuffled with seed 20261215.
- Each row shows the case id, the repository, the agent, the broken tests (empty for a comparison case), and the
  session excerpt after E as in the existing sheet. It does not show the class or the group.
- Each row has two label columns, one per reader, to be filled with one of the five class names.
- The key is a separate file.

## Addendum A7, 2026-12-09: how each session ended (written before these figures were computed)
Written 2026-12-09, at the user's request, before the figures below were computed. It adds tables to the report. The
classes, Extraction and addenda A1-A6 are unchanged.

### A7.1 How the session ended
- The session's own recorded `exit_status` (SWE-agent's `info.exit_status`, mini-swe-agent's `info.exit_status`) is
  read and grouped into three kinds:
  - **ended on a cost or step limit**: the status names a limit, i.e. it contains `exit_cost`, `exit_context`,
    `exit_step`, `cost_limit`, `step_limit` or `LimitsExceeded`, in any case. This includes `submitted (exit_cost)`:
    the harness submitted the current state when the budget ran out.
  - **submitted by the agent**: the status is `submitted` (in any case) and names no limit.
  - **other**: any other status (an error, a format error, a timeout), and sessions that record no status. Sessions
    that record no status are counted apart inside "other".
- The kinds are reported per class and per framework.

### A7.2 Ended on a limit right after an edit (the "no test after the last edit" class)
- **Strict.** The session ended on a limit, and no agent action follows the last edit E except the submission and
  empty actions: the limit came right after E.
- **Loose.** The session ended on a limit, and the last agent action before the submission is an edit of any file: E,
  an editor call on another file, or a shell command that only writes files (A1's "write").
- Both are given as a share of the class.

### A7.3 Final state that fails to parse or to import
- **Fails to parse.** The submitted patch, as SWE-bench evaluated it (`<PROVISO_WORK>/swe/patches/<split>/<agent>/
  <instance>.diff`), is applied with `git apply` in a temporary folder to the changed files at the base commit. Each
  patched `.py` file is parsed with Python's `ast` (Python 3.12, the analysis Python; nothing is run or compiled to a
  file). A case fails to parse if any patched `.py` file does not parse. A patch that does not apply this way is
  counted apart.
- **Fails to import.** This is read from B3's row for the case, where B3 has run it:
  - `collect_failure: "session"` means the whole patched suite fails to collect: the package does not import.
  - `collect_failure: "files"` means some test files fail to collect.
  - Both are reported, and a case B3 has not run is "not known".
- The shares are given over all cases and by how the session ended.

### A6.1 amended, 2026-12-09 (before the store was listed): log artifacts removed population-wide
Written 2026-12-09, at the user's request, before the listing ran and before any session or listing of the scan was
seen. It replaces the bullet "Log artifacts removed" of A6.1. Nothing else in A6 changes.
- **Log artifacts removed.** Every regressing patch of the population that is a SWE-bench log artifact is left out of
  both groups, and counted. B3's 36 sampled cases are no longer the only ones removed.
- **The test is the one used before** (`swe_install_edits.py population`, 2026-12-06, results/swe/
  INSTALL_EDITS_POPULATION.md; per patch: results/swe/install_edits_sphinx.json, `artifact: true`). A patch is an
  artifact when all three hold:
  1. its recorded diff, as SWE-bench evaluated it, carries SWE-bench's own install-step hunk of sphinx's `tox.ini`
     (the `-rA` line). Most such patches also carry the `setup.py` pin hunk, but that hunk is not required: only the
     `tox.ini` hunk changes the test log.
  2. under SWE-bench's apply chain, `-rA` is taken out of `tox.ini`, so the log holds no per-test results.
  3. its broken tests fit a log with no results: every pass-to-pass test of each broken test's file failed, so the
     "broken" tests are whole files whose results the log parser could not read.
- **Scope.** The test was applied to all 1,649 sphinx regressing patches. The patch texts are local, each checked
  against its sha256 in results/swe/sphinx_patches.json, so nothing more is downloaded for it. No other repository's
  published install step changes the test log, so no other repository has this artifact.
- **The population** is the 6,912 regressing patches less these artifacts. The scan uses that number.
