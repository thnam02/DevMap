# Held-out checks before the runs: s3transfer

Written 2026-12-09T07:26:46Z by `research/v2/heldout_b1.py checks-write s3transfer`. SELECTION.md (2026-12-02): before the first held-out project runs, the no-change check and the "every tool ran" check are run on it and reported. Both ran on the side lane (1 CPU, 2 GB, lowest priority, untimed), beside B1 sqlalchemy and xarray, with Proviso v2.5.1 (6de5486) from its worktree; work under `heldout/check`, so the timed run later reuses nothing from them. The tool is reported on, not changed.

## Environment

- b1-venv: Python 3.12.16, test dependencies by the pre-check's rule (no test extra/group/requirements: dev extras/groups/requirements) at the newest pair's commit 3f46a178efdf, uv --exclude-newer 2026-12-01T00:00:00Z; pins equal selection.json's: yes
- pinned test tools and TDAD's imports added: annotated-types==0.8.0, coverage==7.10.7, execnet==2.1.1, neo4j==6.4.1, networkx==3.5, pydantic-core==2.50.5, pydantic-settings==2.16.3, pydantic==2.14.4, pytest-testmon==2.2.0, python-dotenv==1.2.4, pytz==2026.6, typing-extensions==4.16.0, typing-inspection==0.4.5; frozen pins they changed: coverage==7.2.7

## "Every tool ran" check (one B1 pair)

Pair rank 0, 3f46a178efdf (parent cddafab89e1d): status **ok**, 177.5 s on 1 CPU; universe 748 tests.

| Scenario | run_all | proviso | traditional | testmon | namerts | tdad | other tools |
|---|---|---|---|---|---|---|---|
| S (0 failing) | ran: 748 selected, 0 missed | ran: 51 selected, 0 missed | ran: 748 selected, 0 missed | ran: 61 selected, 0 missed | ran: 0 selected, 0 missed | ran: 50 selected, 0 missed | none |
| F (0 failing) | ran: 748 selected, 0 missed | ran: 51 selected, 0 missed | ran: 748 selected, 0 missed | ran: 61 selected, 0 missed | ran: 0 selected, 0 missed | ran: 50 selected, 0 missed | none |

Every tool ran on both scenarios: **yes**.

## No-change check (gaps_eval, at the pair's parent)

(a) a comment appended to `s3transfer/__init__.py` (outside any function): ValueRTS v2.5.1 reports **0** import-time value(s) changed (expected 0), reason None, 57 test(s) selected, 1.2 s.
(b) two import-time snapshots of the same code: 4 values, **0** differ; computed docstrings that differ: 0.

