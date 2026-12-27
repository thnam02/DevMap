# Trial: pytest-testmon 2.2.0 on pytest-dev__pytest-11125, scenario R (user, 2026-12-27)

The stored testmon entry of this B1b case is "not installed" and stays so. This folder holds a trial run beside it; no
stored row, table or statistic was changed. Script: `testmon_11125_trial.py`. Numbers: `result.json`.

## Result

| | |
|---|---|
| Recording complete | yes: all 3,404 tests of the stored base run are in testmon's database (3,458 recorded) |
| Failing tests selected, main rule (visible) | 16 of 16 |
| Failing tests selected, original rule | 16 of 16 |
| Tests selected | 3,309 of 3,402 |
| Share of test time | 98.3% (116.06 s of 118.06 s, the stored per-test times) |
| Test files selected | 71 of 71 |

- testmon's own package check found the same packages at recording and at selection, so this is a real selection, not
  the "packages changed, run everything" case. It deselected 93 tests.
- Exit codes: recording 1 (one test fails), selection 0. Recording 172.4 s of the 7200 s limit. The times were not
  taken in a timing block and enter no timing table.
- The recording's one failure, `testing/python/collect.py::TestModule::test_show_traceback_import_error[1]`, also fails
  in the stored base run. The stored run's other failure, `testing/test_legacypath.py::test_cache_makedir`, passed
  here. Neither is in the scored universe.
- The 54 recorded tests that the base run lacks are 53 skipped tests and 1 expected failure (run again alone in the
  copy). They are outside the universe.

## Why testmon was "not installed"

`~/proviso-logs/b1b_tools.log` (27 November): in the pytest environments 6.3, 7.0, 7.1, 7.2 and 7.4, uv found no
solution, and only execnet was installed. The log gives pytest as `8.0.0.dev5+gfe51121f3.d20261127` in all six pytest
environments. Only 8.0 got testmon.

Most likely cause: the install asked to keep pytest at that version, which was not the one installed in the 7.4
environment. In the copy, uv finds no solution with that pin (`pytest==8.0.0.dev5+gfe51121f3.d20261127`), and resolves
both without a pin and with the version really installed. The November install command was not kept, so this is not
proven. It is a set-up fault of ours, not an incompatibility of testmon with this case.

## Rebuild

Exact on every point that could be checked:

- the fixed commit is the stored map's own (`8e6bd9b02219602237c70dd3cd7d51d9b7d10884`), fetched from worker tree w0;
- pytest in the copy is `7.4.0.dev149+g8e6bd9b02`, as in the stored row;
- the other packages' hash equals the stored `env_deps` hash (`1b6f0602e863c8dc`), before testmon was added;
- the stored reference sets (3,402 and 3,402 tests) are reproduced in R.

ABLATION_V262.md lists this case as "not run: the original pytest install ... is no longer in uv's cache". That is where
the ablation's code looks the version up; the environment itself still held the install.

## Adjustments

1. Environment copy `swe/envcopies/pytest-dev__pytest__7.4.tm11125`, with pytest-testmon 2.2.0 and coverage 7.17.5 added
   without dependency resolution (coverage's version is the one beside testmon in the 8.0 environment). The original
   environment is unchanged (every file's size and time compared before and after).
2. As in `testmon_pytest_rerecord.py`: the fixed version installed for the recording and kept for the selection, and
   pytest's generated `src/_pytest/_version.py` kept through scenario R.

testmon itself ran with no change and no extra plugin for its recording. The first start of the run failed before any
test (an invalid PATH given to systemd, ours); testmon ran once.

## Files

`result.json`; `recording.*.txt.gz` and `selection.*.txt.gz` (full output); `selected.json.gz` (the selected test ids).
Not in the repo: testmon's database, `~/proviso-work/v2/tm-11125-trial/testmondata`.
