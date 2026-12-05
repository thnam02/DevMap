# NameRTS and EkstaP entries whose own run did not complete (user, 2026-12-05)

Question: NameRTS on sqlalchemy shows 0% selected on several pairs. Was that a selection, or did its run not complete?
And does the same pattern occur anywhere else?

## Sqlalchemy: the tool did not run on any pair

**What happened.**
- Every one of the 14 pairs run so far is affected, for both NameRTS and EkstaP. B1 sqlalchemy is still running (14 of 50 rows on 2026-12-05). Its later pairs will stop the same way unless the two files are left out of both tools' lists before those pairs start (it now does: see below).
- Each tool's own initial pytest run stopped at collection with `Interrupted: 2 errors during collection`, so no test
  ran.
- The two files are `test/orm/test_tstring_py314.py` and `test/sql/test_tstrings_py314.py`. Both use t-strings, which
  are Python 3.14 syntax. Our sqlalchemy environment is Python 3.12.16, so pytest gives `SyntaxError: invalid syntax`
  on both.

**Why only the tools' runs hit it.**
- sqlalchemy's own `test/conftest.py` hides these files on older Pythons:
  `if sys.version_info < (3, 14): collect_ignore_glob.append("*_py314.py")`.
- Our harness's runs collect the test directory. The ignore pattern holds there, so nothing fails to collect: every
  row has `collect_errors: 0`.
- NameRTS and EkstaP run `xargs -a tests_to_run.txt pytest`, which names each test file on the command line. Their
  logs show pytest collected the two files anyway and stopped.

**Was a filtered file list applied?** No.
- `NAMERTS_EXCLUDE` (NameRTS's test list without the files that fail to collect at the base) was used only in the
  B1b rerun (`namerts_rerun.py`, option a). No B1 run script sets it.
- Even if it had been applied, it would not have caught these two files. That list is built from the files that fail
  in our harness's base run, and the conftest hides them there, so the list would have been empty.
- EkstaP has no such list (`ekstap_driver.py`).

**How the rows are marked.**
- All 28 NameRTS entries (14 pairs × S and F) and all 28 EkstaP entries carry
  `did_not_run: "tool did not run: its pytest run was interrupted at collection"`.
- b1.py set this at run time (`tool_run_interrupted`, which reads the tool's log).
- The `selected` values in these entries are not selections:
  - NameRTS: 0 on 9 entries, and 7 to 5,738 on the others;
  - EkstaP: about 27,800, which is everything.
- **Report fix:** `b1.py report` (commit 4164304) now leaves every `did_not_run` entry out of all counts and medians,
  and out of the NameRTS set-up median. It shows them as "tool did not run". Before this fix, the B1 report counted
  them, which gave sqlalchemy's NameRTS a 0.0% median. The b1b and visible reports already left them out.
- With the fix, sqlalchemy's NameRTS and EkstaP rows read: 0 pairs, "tool did not run on any pair (14)", in both S
  and F.

**Decided and in place (user, 2026-12-06).**
- **The general rule** (harness: `cfg_excluded.py`, applied in `namerts_driver.setup()` for both tools): a test file
  that the project's own configuration excludes from collection on this Python is not passed to any tool by name.
  pytest itself is asked, with the tools' own pytest command, which files a collection of the test directories
  reaches. What was left out is recorded per pair in `config_excluded.json`. See `TOOL_ADJUSTMENTS.md`.
- **When it took effect:** at 2026-12-05 18:44Z, from each lane's next pair. The pairs in flight then (sqlalchemy
  91c835abb27b, xarray 0d81d7a2b450, networkx c94928ed9489) kept the old list for their whole pair; the gate file is
  `overnight/cfg_exclude_gate.json`. So sqlalchemy's tools run from its 16th pair on.
- **What it changes at the current commits:** sqlalchemy leaves out its two `*_py314.py` files. xarray, networkx and
  the other B1 projects leave out nothing, apart from one file each in sphinx and sympy, whose runs are finished.
- **The rerun:** after sqlalchemy finishes, NameRTS (in its isolation mode) and EkstaP are rerun on the 15 pairs
  before the change (`b1_tool_rerun.py`, queued in tmux `sqlarerun`), scored against the stored outcomes, and the
  rows are re-scored, keeping the old entries under `as_is`.
  - It waits for dask's 3 pairs, which run alone, then runs on CPUs 0-5 beside B1 xarray's rest.
  - It never runs beside TOOL_COST (a shared lock).
  - NameRTS's pool is NameRTS's own 60 if it fits the job's 3 GB, else the largest n that does. It is measured on
    the first pair at n = 2, and each entry states its n.
  - First, NameRTS as it ran (one process, rule off) must again stop at collection on one pair.

## Every other project: checked, no other run stopped

**Method.**
- Every NameRTS and EkstaP pytest log in each project's `nr-logs` was searched for pytest's collection stop,
  `Interrupted: N error(s) during collection`. Both tools write their logs there.
- An earlier, looser search (`Interrupted: `) also matched datasette's own class name `QueryInterrupted` in
  NameBDP's analysis output. Those matches are not run stops.

| Bench | Project | Logs | Runs stopped at collection | Pytest runs with a final summary | Entries marked `did_not_run` |
|---|---|---|---|---|---|
| B1 | sqlalchemy | 99 | 34 | 34 | NameRTS 28, EkstaP 28 (all) |
| B1 | dask, datasette, loguru, pvlib, pygments, pylint, seaborn, sphinx, sqlglot, sympy, xarray | 104–1012 each | **0** | ≥ 2 per row | none needed |
| held-out | networkx (and the packaging check) | 144 | **0** | 48 for 24 rows | none needed |
| B1b | seaborn, flask | 130, 64 | **0** | — | none needed |
| B1b | xarray | 1077 | 216 | — | NameRTS 3 (after the rerun with `NAMERTS_EXCLUDE`, 104 scored) |
| B1b | sphinx | 620 | 76 | — | NameRTS 21 |
| B1b | pylint | 426 | 62 | — | NameRTS 15 |
| B1b | pytest | 36 | 14 | — | NameRTS has no result in any of its 7 rows (`dynamic_deps` empty) and is not scored |

**What this shows.**
- In B1 and held-out, no NameRTS or EkstaP run stopped outside sqlalchemy. So their remaining 0-selected entries are
  real selections by completed runs:
  - B1: dask 5, datasette 9, loguru 24, pvlib 27, pygments 92, pylint 11, seaborn 8, sphinx 7, sqlglot 11, sympy 4,
    xarray 1;
  - held-out: networkx 35 (in its rows so far).
- These are pair-scenarios where the change touches nothing NameRTS links to a test.
- In B1b, `b1b_mark_rows.py` matched each log to its instance by worker tree and time window, and marked every entry
  whose run stopped. B1b's remaining unmarked 0-selected NameRTS entries (flask 1, xarray 6, pylint 2, sphinx 3) come
  from runs that completed.
- B1 projects run since 2026-11-28, and the held-out lane, mark a stopped run automatically (`tool_run_interrupted`
  in b1.py). The projects that ran before that date (datasette among them) have no stopped run in their logs.
