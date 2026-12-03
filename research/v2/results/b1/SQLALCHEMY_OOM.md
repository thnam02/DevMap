# B1 sqlalchemy: out of memory, and the recording's memory per pair

Written 2026-12-03 01:44Z by `research/v2/sqla_oom.py`.

## The event (2026-12-02)

B1 sqlalchemy (Proviso v2.5.1) started at 19:00:08Z with 3 workers (lanes over different pairs) and 12 recording
processes in all, so 4 per map, as every B1 project. Unit b1 had a 24 GB limit (the 80% cap); the machine has 24 GB.

| Time (UTC) | What |
|---|---|
| 19:19 | the first 3 pairs' plain runs at the parent finish (10f4d1e2d706, 69e49c9c07e4, a4ceb755ab60) |
| 19:20-19:26 | unit b1 4.9 GB to 6.8 GB while the 3 maps record |
| 19:27 | the 3 maps are written: **766, 805 and 765 MB** of JSON; each worker loads its map: unit b1 15.3 GB at 19:27:36 (+8.5 GB in a minute, about 2.8 GB per loaded map) |
| 19:31 | three MISS_CAUSES units start in the side slice (the ablation lane's dask unit is running there too) |
| 19:34:54 | the guard pauses side lanes between items (MemAvailable 3,995 MB); unit b1 18.4 GB |
| 19:58:13 | the guard's last resort freezes the side units (MemAvailable 1,907 MB) |
| 20:05:01 | the kernel's OOM killer ends the ablation's dask unit |
| 20:06:54 | unit b1 22.6 GB |
| 20:17 | the OOM killer ends unit b1 ("Failed with result 'oom-kill'", memory peak 22.0 GB, swap peak 3.6 GB) |

No sqlalchemy row was written; the main slice was idle until 2026-12-03 01:42Z. The b1 queue stopped as designed
("unit b1 is not running and b1.log has no B1RUN FINISHED").

**Finding (tool cost, reported, not fixed):** ValueRTS's map of sqlalchemy is about 0.8 GB of JSON per pair, and the
process that loads it holds several GB (about 2.8 GB per map when loaded, before selection). Three pairs at once,
with what the side slice held, passed the machine's 24 GB. The other projects' maps are far smaller (dask's
whole-suite maps, the largest before, recorded beside two others without trouble).

## The run since 2026-12-03

2 workers and 8 recording processes in all (4 per map, as every other project; `b1run_v25.sh` PW_sqlalchemy=8).
While it records: at most one side lane, on 1 CPU and at most 2 GB (`overnight/side.hold`); the guard pauses side
lanes between items when unit b1 passes 18 GB; if unit b1 passes 20 GB while fewer than 3 pairs are done it drops to
1 worker with 4 recording processes (`sqla_mem.sh`). Per pair (b1.py, from 2026-12-03): the recording's peak memory
(proportional set size of the worker and its processes while the map records and loads), the pair's peak, the
worker's own maximum resident size so far, the map's size.

Rows so far: 0 (0 ok); with memory measured: 0.

