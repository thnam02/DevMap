# Held-out checks before the runs: boto3

Written 2026-12-06T03:42:17Z by `research/v2/heldout_b1.py checks-write boto3`. SELECTION.md (2026-12-02): before the first held-out project runs, the no-change check and the "every tool ran" check are run on it and reported. Both ran on the side lane (1 CPU, 2 GB, lowest priority, untimed), beside B1 sqlalchemy and xarray, with Proviso v2.5.1 (6de5486) from its worktree; work under `heldout/check`, so the timed run later reuses nothing from them. The tool is reported on, not changed.

## Environment

- b1-venv: Python 3.12.16, test dependencies by the pre-check's rule (no test extra/group/requirements: dev extras/groups/requirements) at the newest pair's commit 8367ea93808b, uv --exclude-newer 2026-12-01T00:00:00Z; pins equal selection.json's: yes
- pinned test tools and TDAD's imports added: annotated-types==0.8.0, coverage==7.10.7, execnet==2.1.1, neo4j==6.4.1, networkx==3.5, pydantic-core==2.50.5, pydantic-settings==2.16.3, pydantic==2.14.4, pytest-testmon==2.2.0, python-dotenv==1.2.4, pytz==2026.6, typing-extensions==4.16.0, typing-inspection==0.4.5; frozen pins they changed: coverage==7.2.7

## "Every tool ran" check (one B1 pair)

Pair rank 0, 8367ea93808b (parent 1ed03968e753): status **skip**: the suite timed out at the parent, 1700.2 s on 1 CPU; universe None tests.

Pair rank 1, 1ed03968e753 (parent c810942ef93d): status **skip**: the suite timed out at the parent, 1702.7 s on 1 CPU; universe None tests.

Pair rank 2, c810942ef93d (parent 52040c72bf13): status **skip**: the suite timed out at the parent, 1698.4 s on 1 CPU; universe None tests.

## No-change check (gaps_eval, at the pair's parent)

Error: no pair with a usable saved map

