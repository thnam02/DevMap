# Held-out checks before the runs: networkx

Written 2026-12-05T06:40:58Z by `research/v2/heldout_b1.py checks-write networkx`. SELECTION.md (2026-12-02): before the first held-out project runs, the no-change check and the "every tool ran" check are run on it and reported. Both ran on the side lane (1 CPU, 2 GB, lowest priority, untimed), beside B1 sqlalchemy and xarray, with Proviso v2.5.1 (6de5486) from its worktree; work under `heldout/check`, so the timed run later reuses nothing from them. The tool is reported on, not changed.

## Environment

- b1-venv: Python 3.12.16, test dependencies by the pre-check's rule (test extras/groups/requirements) at the newest pair's commit 892de25b36a6, uv --exclude-newer 2026-12-01T00:00:00Z; pins equal selection.json's: yes
- pinned test tools and TDAD's imports added: annotated-types==0.8.0, coverage==7.10.7, execnet==2.1.1, neo4j==6.4.1, pydantic-core==2.50.5, pydantic-settings==2.16.3, pydantic==2.14.4, pytest-testmon==2.2.0, python-dotenv==1.2.4, pytz==2026.6, typing-extensions==4.16.0, typing-inspection==0.4.5; frozen pins they changed: coverage==7.18.0, execnet==2.1.2

## "Every tool ran" check (one B1 pair)

Pair rank 0, 892de25b36a6 (parent e33fa19ae7d8): status **ok**, 778.0 s on 1 CPU; universe 9501 tests.

| Scenario | run_all | proviso | traditional | testmon | namerts | tdad | other tools |
|---|---|---|---|---|---|---|---|
| S (0 failing) | ran: 9501 selected, 0 missed | ran: 1 selected, 0 missed | ran: 1 selected, 0 missed | ran: 1 selected, 0 missed | ran: 0 selected, 0 missed | error: ModuleNotFoundError("No module named 'pydantic_settings'") | none |
| F (0 failing) | ran: 9501 selected, 0 missed | ran: 1 selected, 0 missed | ran: 1 selected, 0 missed | ran: 1 selected, 0 missed | ran: 0 selected, 0 missed | error: ModuleNotFoundError("No module named 'pydantic_settings'") | none |

Every tool ran on both scenarios: **no**.

Pair rank 1, 8452f83512c7 (parent 3739ec9b18de): status **ok**, 772.3 s on 1 CPU; universe 9509 tests.

| Scenario | run_all | proviso | traditional | testmon | namerts | tdad | other tools |
|---|---|---|---|---|---|---|---|
| S (0 failing) | ran: 9509 selected, 0 missed | ran: 3 selected, 0 missed | ran: 3 selected, 0 missed | ran: 3 selected, 0 missed | ran: 0 selected, 0 missed | ran: 1 selected, 0 missed | none |
| F (0 failing) | ran: 9509 selected, 0 missed | ran: 13 selected, 0 missed | ran: 13 selected, 0 missed | ran: 13 selected, 0 missed | ran: 13 selected, 0 missed | ran: 14 selected, 0 missed | none |

Every tool ran on both scenarios: **yes**.

## No-change check (gaps_eval, at the pair's parent)

(a) a comment appended to `networkx/__init__.py` (outside any function): ValueRTS v2.5.1 reports **0** import-time value(s) changed (expected 0), reason None, 0 test(s) selected, 6.3 s.
(b) two import-time snapshots of the same code: 4 values, **0** differ; computed docstrings that differ: 0.

