# Held-out checks before the runs: packaging

Written 2026-12-08T14:58:05Z by `research/v2/heldout_b1.py checks-write packaging`. SELECTION.md (2026-12-02): before the first held-out project runs, the no-change check and the "every tool ran" check are run on it and reported. Both ran on the side lane (1 CPU, 2 GB, lowest priority, untimed), beside B1 sqlalchemy and xarray, with Proviso v2.5.1 (6de5486) from its worktree; work under `heldout/check`, so the timed run later reuses nothing from them. The tool is reported on, not changed.

## Environment

- b1-venv: Python 3.12.16, test dependencies by the pre-check's rule (test extras/groups/requirements) at the newest pair's commit 38b09627c236, uv --exclude-newer 2026-12-01T00:00:00Z; pins equal selection.json's: yes
- pinned test tools and TDAD's imports added: annotated-types==0.8.0, coverage==7.10.7, execnet==2.1.1, neo4j==6.4.1, networkx==3.5, pydantic-core==2.50.5, pydantic-settings==2.16.3, pydantic==2.14.4, pytest-testmon==2.2.0, python-dotenv==1.2.4, pytz==2026.6, typing-extensions==4.16.0, typing-inspection==0.4.5; frozen pins they changed: coverage==7.18.0

## "Every tool ran" check (one B1 pair)

Pair rank 0, 38b09627c236 (parent 8fb1b46edad1): status **ok**, 255.7 s on 1 CPU; universe 64206 tests.

| Scenario | run_all | proviso | traditional | testmon | namerts | tdad | other tools |
|---|---|---|---|---|---|---|---|
| S (0 failing) | ran: 64206 selected, 0 missed | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | error: testmon recorded no executions | ran: 0 selected, 0 missed | error: ModuleNotFoundError("No module named 'pydantic_settings'") | none |
| F (0 failing) | ran: 64206 selected, 0 missed | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | error: testmon recorded no executions | ran: 0 selected, 0 missed | error: ModuleNotFoundError("No module named 'pydantic_settings'") | none |

Every tool ran on both scenarios: **no**.

Pair rank 1, 8fb1b46edad1 (parent 19a13d0652ab): status **ok**, 255.8 s on 1 CPU; universe 64206 tests.

| Scenario | run_all | proviso | traditional | testmon | namerts | tdad | other tools |
|---|---|---|---|---|---|---|---|
| S (0 failing) | ran: 64206 selected, 0 missed | ran: 0 selected, 0 missed | ran: 64206 selected, 0 missed | error: testmon recorded no executions | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | none |
| F (0 failing) | ran: 64206 selected, 0 missed | ran: 0 selected, 0 missed | ran: 64206 selected, 0 missed | error: testmon recorded no executions | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | none |

Every tool ran on both scenarios: **no**.

Pair rank 2, 19a13d0652ab (parent 20de131f397a): status **ok**, 269.9 s on 1 CPU; universe 64206 tests.

| Scenario | run_all | proviso | traditional | testmon | namerts | tdad | other tools |
|---|---|---|---|---|---|---|---|
| S (0 failing) | ran: 64206 selected, 0 missed | ran: 0 selected, 0 missed | ran: 64206 selected, 0 missed | error: testmon recorded no executions | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | none |
| F (0 failing) | ran: 64206 selected, 0 missed | ran: 0 selected, 0 missed | ran: 64206 selected, 0 missed | error: testmon recorded no executions | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | none |

Every tool ran on both scenarios: **no**.

Pair rank 3, 56402fd89388 (parent 641a31f7efd7): status **ok**, 549.8 s on 1 CPU; universe 64206 tests.

| Scenario | run_all | proviso | traditional | testmon | namerts | tdad | other tools |
|---|---|---|---|---|---|---|---|
| S (0 failing) | ran: 64206 selected, 0 missed | ran: 2900 selected, 0 missed | ran: 64206 selected, 0 missed | ran: 64206 selected, 0 missed | ran: 9573 selected, 0 missed | ran: 0 selected, 0 missed | none |
| F (0 failing) | ran: 64206 selected, 0 missed | ran: 2900 selected, 0 missed | ran: 64206 selected, 0 missed | ran: 64206 selected, 0 missed | ran: 9573 selected, 0 missed | ran: 0 selected, 0 missed | none |

Every tool ran on both scenarios: **yes**.

Pair rank 4, 641a31f7efd7 (parent efc0071b27d2): status **ok**, 557.5 s on 1 CPU; universe 64206 tests.

| Scenario | run_all | proviso | traditional | testmon | namerts | tdad | other tools |
|---|---|---|---|---|---|---|---|
| S (0 failing) | ran: 64206 selected, 0 missed | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | none |
| F (0 failing) | ran: 64206 selected, 0 missed | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | ran: 0 selected, 0 missed | none |

Every tool ran on both scenarios: **yes**.

Pair rank 5, efc0071b27d2 (parent a6308d48ab46): status **ok**, 526.9 s on 1 CPU; universe 64199 tests.

| Scenario | run_all | proviso | traditional | testmon | namerts | tdad | other tools |
|---|---|---|---|---|---|---|---|
| S (0 failing) | ran: 64199 selected, 0 missed | ran: 9200 selected, 0 missed | ran: 64199 selected, 0 missed | ran: 9165 selected, 0 missed | ran: 63782 selected, 0 missed | ran: 0 selected, 0 missed | none |
| F (0 failing) | ran: 64199 selected, 0 missed | ran: 9210 selected, 0 missed | ran: 64199 selected, 0 missed | ran: 9173 selected, 0 missed | ran: 63782 selected, 0 missed | ran: 3723 selected, 0 missed | none |

Every tool ran on both scenarios: **yes**.

## No-change check (gaps_eval, at the pair's parent)

(a) a comment appended to `src/packaging/_elffile.py` (outside any function): ValueRTS v2.5.1 reports **0** import-time value(s) changed (expected 0), reason None, 0 test(s) selected, 1.2 s.
(b) two import-time snapshots of the same code: 4 values, **0** differ; computed docstrings that differ: 0.

