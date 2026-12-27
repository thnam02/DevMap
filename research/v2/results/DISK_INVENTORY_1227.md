# Disk use in WSL, 27 December 2026

Written 2026-12-26 22:54Z by `research/v2/disk_inventory.py` (user's request, read-only: nothing deleted, moved or changed), with no evaluation job running. Sizes in GiB (2^30 bytes), as allocated on disk.

## Free space

| Disk | Size | Used | Free |
|---|---|---|---|
| WSL's disk (/) | 1006.9 | 290.4 | 665.3 |
| C: | 475.8 | 458.8 | 17.0 |

C: is the real limit: WSL's disk is a file on C: that can only grow into C:'s free space. Deleting files in WSL makes room inside that file; it does not give space back to C: unless the file is compacted.

## The 30 largest folders

Under `~/proviso-work/v2`, chosen so that none contains another: a project's folder is split into its subfolders. Group: (1) result files not in the repository; (2) environments; (3) worker trees and clones; (4) caches that can be re-downloaded; (5) temporary or failed-run leftovers.

| # | Folder | GiB | Group | What it is | Files | Largest contents, GiB |
|---|---|---|---|---|---|---|
| 1 | `sqlalchemy/b1` | 49.3 | 1 | per-pair work files the stored rows were computed from | 1,050 | ValueRTS maps 41.2, testmon databases 4.4, NameRTS caches 2.8, test outcomes 0.6 |
| 2 | `sympy/b1` | 25.2 | 1 | per-pair work files the stored rows were computed from | 1,109 | ValueRTS maps 19.5, NameRTS caches 2.8, testmon databases 2.4, EkstaP caches 0.3 |
| 3 | `b3-sympy__sympy/b3` | 23.6 | 1 | per-pair work files the stored rows were computed from | 2,298 | NameRTS caches 14.2, ValueRTS maps 7.1, testmon databases 1.8, EkstaP caches 0.4 |
| 4 | `b3-sympy__sympy/nr-logs` | 14.8 | 1 | NameRTS's own run logs (standing rule: compress, never delete) | 452 | compressed logs 8.5, uncompressed logs 6.4 |
| 5 | `b1b-pydata__xarray/b1b` | 13.0 | 1 | per-pair work files the stored rows were computed from | 2,842 | ValueRTS maps 11.0, NameRTS caches 0.9, testmon databases 0.7, test outcomes 0.2 |
| 6 | `xarray/b1` | 12.7 | 1 | per-pair work files the stored rows were computed from | 863 | ValueRTS maps 10.6, testmon databases 1.1, NameRTS caches 0.5, test outcomes 0.4 |
| 7 | `dask/b1` | 12.4 | 1 | per-pair work files the stored rows were computed from | 1,125 | ValueRTS maps 9.5, NameRTS caches 1.2, testmon databases 1.1, test outcomes 0.3 |
| 8 | `b1b-sympy__sympy/b1b` | 12.2 | 1 | per-pair work files the stored rows were computed from | 735 | NameRTS caches 7.3, ValueRTS maps 3.7, testmon databases 0.9, EkstaP caches 0.2 |
| 9 | `b1b-sphinx-doc__sphinx/b1b` | 6.5 | 1 | per-pair work files the stored rows were computed from | 2,152 | ValueRTS maps 5.0, NameRTS caches 0.9, testmon databases 0.5, EkstaP caches 0.1 |
| 10 | `packaging/b1` | 6.0 | 1 | per-pair work files the stored rows were computed from | 998 | ValueRTS maps 3.4, testmon databases 1.2, test outcomes 1.1, other 0.2 |
| 11 | `swe/trajs` | 5.9 | 4 | public agent trajectories, downloaded once (b4a_pop.py); the B4a study reads them | 5,441 | trajectories 5.6, other 0.3 |
| 12 | `sqlalchemy/trees` | 5.0 | 3 | worker clones; most of the size is TDAD's index inside them | 154,145 | TDAD index 3.2, other 1.8 |
| 13 | `sphinx/b1` | 4.9 | 1 | per-pair work files the stored rows were computed from | 1,007 | ValueRTS maps 3.8, NameRTS caches 0.7, testmon databases 0.3, EkstaP caches 0.1 |
| 14 | `pylint/b1` | 4.8 | 1 | per-pair work files the stored rows were computed from | 1,107 | ValueRTS maps 4.2, testmon databases 0.3, NameRTS caches 0.2 |
| 15 | `nrbench-venvs` | 4.7 | 2 | the projects' test environments | 155,533 | other 4.6 |
| 16 | `b1b-sympy__sympy/nr-logs` | 4.4 | 1 | NameRTS's own run logs (standing rule: compress, never delete) | 110 | compressed logs 4.4 |
| 17 | `datasette/b1` | 3.8 | 1 | per-pair work files the stored rows were computed from | 1,436 | ValueRTS maps 3.0, NameRTS caches 0.5, testmon databases 0.1, other 0.1 |
| 18 | `b3-pydata__xarray/b3` | 3.4 | 1 | per-pair work files the stored rows were computed from | 1,696 | ValueRTS maps 2.6, testmon databases 0.3, NameRTS caches 0.2, other 0.2 |
| 19 | `networkx/b1` | 2.9 | 1 | per-pair work files the stored rows were computed from | 783 | ValueRTS maps 1.9, NameRTS caches 0.5, testmon databases 0.4, test outcomes 0.2 |
| 20 | `b3-sphinx-doc__sphinx/b3` | 2.8 | 1 | per-pair work files the stored rows were computed from | 2,197 | ValueRTS maps 1.8, NameRTS caches 0.6, testmon databases 0.3, EkstaP caches 0.1 |
| 21 | `tdadcap/trees` | 2.5 | 3 | clones of the TDAD cap check, with TDAD's index | 19,297 | TDAD index 2.1, other 0.3 |
| 22 | `sqlglot/b1` | 2.4 | 1 | per-pair work files the stored rows were computed from | 1,300 | ValueRTS maps 1.3, NameRTS caches 0.9, testmon databases 0.2 |
| 23 | `record_speed_maps` | 2.3 | 1 | maps of the recording-speed checks (record_pertest_check.py, nochange_impact.py) | 254 | other 2.3 |
| 24 | `sqlalchemy/b1-killed-20261202` | 2.2 | 5 | maps of a run killed on 2 December | 6 | ValueRTS maps 2.2 |
| 25 | `sqlglot/trees` | 2.2 | 3 | worker clones, with TDAD's index | 30,375 | other 1.0, TDAD index 0.7, compressed logs 0.3 |
| 26 | `sqlalchemy/b1-stopped-2workers` | 1.7 | 5 | pairs of the 2-worker run stopped for memory (SQLALCHEMY_OOM.md) | 21 | ValueRTS maps 1.5, testmon databases 0.2, NameRTS caches 0.1 |
| 27 | `b1b-pylint-dev__pylint/b1b` | 1.7 | 1 | per-pair work files the stored rows were computed from | 927 | ValueRTS maps 1.4, NameRTS caches 0.2, testmon databases 0.1 |
| 28 | `sympy/nr-logs` | 1.6 | 1 | NameRTS's own run logs (standing rule: compress, never delete) | 522 | compressed logs 1.6 |
| 29 | `pylint/trees` | 1.5 | 3 | worker clones, with TDAD's index | 249,927 | other 1.2, TDAD index 0.2 |
| 30 | `heldout/check` | 1.5 | 1 | the held-out pre-check's work files; also holds about 0.3 GiB of clones | 22,376 | ValueRTS maps 0.5, other 0.2, test outcomes 0.2, TDAD index 0.1 |

These 30 hold 238.2 of the 287.8 GiB in the home folder; the largest one left out is 1.5 GiB.

| Group | Folders' total among the 30, GiB |
|---|---|
| (1) result files not in the repository | 212.5 |
| (2) environments | 4.7 |
| (3) worker trees and clones | 11.2 |
| (4) caches that can be re-downloaded | 5.9 |
| (5) temporary or failed-run leftovers | 3.9 |

## Notes

- Group 1 is not in the repository: git tracks 0 coverage maps or testmon databases under research/v2. These files exist only on this disk as far as this inventory checked; the maps are what the v2.6.x replays read.
- A folder has one group, by what most of it is. A few hold some of another kind (named in the table); caches of superseded re-runs inside the per-pair folders were not separated.
- The download caches are small: `.cache/huggingface` 0.50, `.cache/uv` 0.01, `.cache/virtualenv` 0.01, `.cache/conda` 0.00 GiB.
