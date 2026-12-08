# Held-out checks before the runs: urllib3

Written 2026-12-08T20:15:32Z by `research/v2/heldout_b1.py checks-write urllib3`. SELECTION.md (2026-12-02): before the first held-out project runs, the no-change check and the "every tool ran" check are run on it and reported. Both ran on the side lane (1 CPU, 2 GB, lowest priority, untimed), beside B1 sqlalchemy and xarray, with Proviso v2.5.1 (6de5486) from its worktree; work under `heldout/check`, so the timed run later reuses nothing from them. The tool is reported on, not changed.

## Environment

- b1-venv: Python 3.12.16, test dependencies by the pre-check's rule (test extras/groups/requirements) at the newest pair's commit d9f9b0ad5b99, uv --exclude-newer 2026-12-01T00:00:00Z; pins equal selection.json's: yes
- pinned test tools and TDAD's imports added: annotated-types==0.8.0, coverage==7.10.7, execnet==2.1.1, neo4j==6.4.1, networkx==3.5, pydantic-core==2.50.5, pydantic-settings==2.16.3, pydantic==2.14.4, pytest-testmon==2.2.0, python-dotenv==1.2.4, pytz==2026.6, typing-inspection==0.4.5; frozen pins they changed: none

## "Every tool ran" check (one B1 pair)

Pair rank 0, d9f9b0ad5b99 (parent 01f386e3fa31): status **skip**: does not build here: the plain run at the parent gave no outcomes, twice (exit 4), 1.7 s on 1 CPU; universe None tests.

Pair rank 1, 6da1f82193a6 (parent 6ddeb83d0196): status **skip**: does not build here: the plain run at the parent gave no outcomes, twice (exit 4), 1.7 s on 1 CPU; universe None tests.

Pair rank 2, 6ddeb83d0196 (parent a35bf900be46): status **skip**: does not build here: the plain run at the parent gave no outcomes, twice (exit 4), 1.5 s on 1 CPU; universe None tests.

## No-change check (gaps_eval, at the pair's parent)

Error: no pair with a usable saved map

