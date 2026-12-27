# ValueRTS's own memory on B1 sqlalchemy (v2.5.1)

Written 2026-12-16T06:22:40Z by `research/v2/valuerts_memory.py report` from results/valuerts_memory/sqlalchemy.json (`measure`, 2026-12-16T06:09:20Z to 2026-12-16T06:14:18Z, status done).

**Scoring rule:** none. This report measures memory and time only, and no test is run.

## Answer

- **The 11.6 GB figure.** It is not ValueRTS's own peak. It is the B1 worker's maximum resident size (`worker_maxrss_mb` 11,645 MB, results/b1/SQLALCHEMY_OOM.md): one process that loads ValueRTS's map and runs all six tools' selections inside itself.
- **ValueRTS's own selection peak.** Across 10 cold selections (5 pairs, scenarios S and F), each in a fresh process: **3,836 to 4,540 MB** PSS of the process tree, and 3,904 to 4,317 MB as VmHWM of the process.
- **Most of that peak is the map load.** Load alone peaks at 3,392 to 3,588 MB, and a plain `json.load` of the same map peaks at 3,386 to 3,581 MB. The selection itself adds about 444 to 966 MB.
- **Selections reproduced.** 10 of 10 selections equal the stored v2.5.1 ones.
- **F6's condition** (ValueRTS's own selection peak above 4 GB, 4,096 MB): **met**. The highest PSS is 4,540 MB and the highest VmHWM is 4,317 MB. 6 of 10 selections peak above 4,096 MB by PSS, and 6 of 10 by VmHWM.

## Set-up

- **Pairs.** rows of format .../2.5.1, status ok, with covmap.json and S/F_selections.json ('proviso'); random.Random(20261216).sample(by rank then id, 5), then by rank. Ranks [4, 13, 28, 35, 48] of 52 eligible.
- **Version.** proviso-v2.5.1, the project's interpreter (/home/thnam/proviso-work/v2/nrbench-venvs/sqlalchemy/bin/python).
- **Process.** Each selection runs in a fresh process, cold: the tree's import-time state was removed first.
- **Unit.** vrmem on the main slice: MemoryMax 14G, no swap, CPUQuota 1200%.
- **Beside it at the start:** fixest-whatif26-b1.service, nrisom-sqlglot-1.service, vrmem.service. MemAvailable at the start was 22,350 MB. Memory peaks are per process tree; the times were measured beside those units.

## Per pair and scenario

| Rank | Pair | Map MB | Sc. | Selected (stored) | Equal | Load s | Select s | Load PSS peak MB | Peak PSS MB (whole call) | VmHWM after load MB | VmHWM end MB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 4 | 6721d16d5ff2 | 767.0 | S | 4,524 (4,524) | yes | 7.27 | 6.13 | 3,588 | 4,189 | 3,598 | 4,156 |
| 4 | 6721d16d5ff2 | 767.0 | F | 4,524 (4,524) | yes | 4.15 | 7.21 | 3,587 | 4,190 | 3,597 | 4,156 |
| 13 | a38c6af9ca88 | 764.5 | S | 2,617 (2,617) | yes | 4.04 | 29.04 | 3,574 | 4,540 | 3,585 | 4,317 |
| 13 | a38c6af9ca88 | 764.5 | F | 2,617 (2,617) | yes | 4.04 | 28.08 | 3,575 | 4,521 | 3,585 | 4,317 |
| 28 | 6dfabf42c6de | 759.2 | S | 151 (151) | yes | 7.22 | 62.22 | 3,549 | 4,142 | 3,559 | 4,109 |
| 28 | 6dfabf42c6de | 759.2 | F | 151 (151) | yes | 5.71 | 59.49 | 3,548 | 4,142 | 3,559 | 4,109 |
| 35 | a9956b1ab725 | 722.3 | S | full suite (full suite) | yes | 6.23 | 4.06 | 3,392 | 3,892 | 3,401 | 3,904 |
| 35 | a9956b1ab725 | 722.3 | F | full suite (full suite) | yes | 3.52 | 4.08 | 3,392 | 3,836 | 3,401 | 3,904 |
| 48 | 6f8998793074 | 756.2 | S | full suite (full suite) | yes | 4.83 | 7.67 | 3,538 | 4,049 | 3,546 | 4,068 |
| 48 | 6f8998793074 | 756.2 | F | full suite (full suite) | yes | 3.6 | 7.86 | 3,537 | 4,047 | 3,546 | 4,068 |

"Load" covers the interpreter start and the map load. "Whole call" is the highest point after the map is loaded, so it includes the loaded map.

## A plain json.load of the same maps

| Pair | Keys | Load s | PSS peak MB | VmHWM MB |
|---|---|---|---|---|
| 6721d16d5ff2 | 27,898 | 4.08 | 3,581 | 3,591 |
| 6dfabf42c6de | 27,683 | 4.04 | 3,544 | 3,552 |
| 6f8998793074 | 27,536 | 3.6 | 3,531 | 3,539 |
| a38c6af9ca88 | 27,826 | 3.9 | 3,569 | 3,578 |
| a9956b1ab725 | 27,670 | 3.47 | 3,386 | 3,394 |

## Beside it: ValueRTS in the stored TOOL_COST recordings, every project

These come from one measured pair per project (results/toolcost/<project>.json). Recording peaks are listed beside selection peaks, as the largest process's RSS.

| Recording (file) | Map MB | Recording peak MB | Selection peak MB | RSS after map load MB |
|---|---|---|---|---|
| dask | 154.2 | 1,803 | 1,385 | 835 |
| datasette | 24.4 | 419 | 182 | 128 |
| datasette.side-error | 24.4 | 409 | 186 | 128 |
| loguru | 3.3 | 132 | 53 | 36 |
| pvlib | 1.5 | 424 | 140 | 30 |
| pygments | 6.3 | 133 | 151 | 52 |
| pylint | 41.3 | 775 | 286 | 186 |
| seaborn | 4.5 | 979 | 169 | 43 |
| sphinx | 49.2 | 526 | 441 | 235 |
| sqlalchemy | 767.6 | 6,517 | 4,160 | 2832 |
| sqlglot | 12.3 | 1,696 | 239 | 86 |
| sympy | 179.9 | 2,022 | 2,644 | 932 |
| xarray | 205.8 | 2,117 | 1,522 | 966 |
| xarray.multicpu-crashed | 174.7 | 1,794 | 1,283 | 818 |
