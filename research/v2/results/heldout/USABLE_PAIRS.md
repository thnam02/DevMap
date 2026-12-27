# Held-out projects: usable pairs (Step 4 pre-check)

Written 2026-12-03 00:58Z by `research/v2/heldout_precheck.py`. Step 4 is applied once, before any tool runs (SELECTION.md, clarification of 2026-12-02). Plain setup only: no RTS tool, no map, no test run. At each of the 50 pairs' parents: does the project install in its environment (`uv pip install --no-deps -e .` into the environment built from the test dependencies at the newest commit, uv --exclude-newer 2026-12-01T00:00:00Z) and does pytest collect tests (`--collect-only`, offline, no network namespace). A pair is usable when both hold; collection errors in some files are counted, not disqualifying. The failing share at the parent is not part of this pre-check: the B1 inclusion rule applies to it in the runs.

A project with fewer than 40 usable pairs is replaced (Step 4) by the next package in the ranking that passes C0 to C8 and this same pre-check; the replacement is reported before it is made. After this file is committed with every project at 40 or more, the list is locked: from the first tool run on, no project is replaced for any reason.

| # | Project | Usable pairs | Install fails | No tests collected | Pairs with collection errors | Tests collected (min-max) | Environment matches selection.json pins |
|---|---|---|---|---|---|---|---|
| 1 | networkx | **50** of 50 | 0 | 0 | 0 | 9484-9705 | yes |
| 2 | boto3 | **50** of 50 | 0 | 0 | 0 | 1624-1627 | yes |
| 3 | packaging | **50** of 50 | 0 | 0 | 0 | 64026-64653 | yes |
| 4 | urllib3 | **50** of 50 | 0 | 0 | 0 | 2565-3037 | yes |
| 5 | s3transfer | **50** of 50 | 0 | 0 | 0 | 730-820 | yes |
| 6 | fsspec | **50** of 50 | 0 | 0 | 0 | 3486-3739 | yes |

Every checked project has 40 or more usable pairs.

## When each project was checked (UTC)

One CPU (CPUQuota=100%), lowest priority, side slice. Start: the project's turn began (recorded from 2026-12-03; for the run of 2026-12-02, the creation time of its env-precheck directory, the first thing its step makes). End: its last pair checked. Main-slice B1 pairs active in the window: a pair's span as `overlap_note.py` takes it (plain-run start to the last file written in its folder).

| # | Project | Start | End | Minutes | Main-slice B1 pairs active in the window |
|---|---|---|---|---|---|
| 1 | networkx | 2026-12-02T17:45:00Z (env-precheck created) | 2026-12-02T17:51:55Z | 6.9 | dask 5aaeb8cbed2e |
| 2 | boto3 | 2026-12-02T17:51:55Z (env-precheck created) | 2026-12-02T17:54:56Z | 3.0 | dask 5aaeb8cbed2e |
| 3 | packaging | 2026-12-02T17:54:56Z (env-precheck created) | 2026-12-02T17:58:26Z | 3.5 | dask 5aaeb8cbed2e |
| 4 | urllib3 | 2026-12-02T17:58:26Z (env-precheck created) | 2026-12-02T18:01:21Z | 2.9 | dask 5aaeb8cbed2e |
| 5 | s3transfer | 2026-12-02T18:01:21Z (env-precheck created) | 2026-12-02T18:02:58Z | 1.6 | dask 5aaeb8cbed2e |
| 6 | fsspec | 2026-12-02T18:02:58Z (env-precheck created) | 2026-12-02T18:06:14Z | 3.3 | dask 5aaeb8cbed2e |

