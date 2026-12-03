# B1 sqlalchemy: out of memory, and the recording's memory per pair

Written 2026-12-03 10:58Z by `research/v2/sqla_oom.py`.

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

## The second run, 2 workers (2026-12-03 01:42Z to 03:04Z): stopped at 20.7 GB, no row

2 workers and 8 recording processes in all (4 per map, as every other project; `b1run_v25.sh` PW_sqlalchemy=8).
While it recorded: at most one side lane, on 1 CPU and at most 2 GB (`overnight/side.hold`); the guard pauses side
lanes between items when unit b1 passes 18 GB; if unit b1 passes 20 GB while fewer than 3 pairs are done it drops to
1 worker with 4 recording processes (`sqla_mem.sh`).

Unit b1 (memory.current, which counts page cache too; 5 s samples from 02:23Z, before that 1 min samples), the two
workers on pairs 10f4d1e2d706 and 69e49c9c07e4:

| Time (UTC) | Phase (both workers unless named) | Unit b1 peak |
|---|---|---|
| 01:42-01:59 | plain run at the parent | - |
| 02:00-02:05 | ValueRTS recording (maps 804 and 805 MB) | - (1 min samples only) |
| 02:05-02:41 | testmon recording (2,158 and 2,173 s); each worker holds its loaded map, about 3.1 GB resident | 17,852 MB |
| 02:41-02:44 | NameRTS and EkstaP set-up | 10,719 MB |
| 02:44-02:49 | S selection, map load and all six tools (112 s and 314 s) | 18,691 MB (workers 8.8 and 7.3 GB resident) |
| 02:49:58 | the guard pauses side lanes between items (unit b1 18,485 MB) | |
| 02:49-03:03 | plain run S | 18,631 MB |
| 03:03-03:04 | 10f4d1e2d706: F selection (map load) while 69e49c9c07e4 runs plain run S | 19,745 MB (worker 10.4 GB resident) |
| 03:04:53 | unit b1 at 20,740 MB with 0 rows: stopped; both pairs in flight lost (`sqlalchemy/b1-stopped-2workers`) | |

## The run since 2026-12-03 03:05Z: 1 worker

1 worker, 4 recording processes. Per pair (b1.py, from 2026-12-03): the recording's peak memory (proportional set size
of the worker and its processes while the map records and loads), the pair's peak, the worker's own maximum resident
size so far, the map's size. First pair, 10f4d1e2d706 (87 min), unit b1 per phase (5 s samples):

| Phase | Time (UTC) | Unit b1 peak (MB) |
|---|---|---|
| plain run at the parent | 03:05-03:21 | 719 |
| ValueRTS recording (4 processes; map 769 MB) | 03:21-03:25 | 3,897 |
| testmon recording | 03:25-03:56 | 9,648 |
| NameRTS and EkstaP set-up | 03:56-03:59 | 5,210 |
| S selection (map load, TDAD index, all six tools; 95 s) | 03:59-04:00 | 11,331 |
| plain run S | 04:00-04:15 | 11,574 |
| F selection (all six tools; 89 s) | 04:15-04:16 | **13,450** |
| plain run F and scoring | 04:16-04:32 | 9,715 |

**Finding (tool cost, reported, not fixed): the selection's own memory.** With one worker there is no other pair to
share the machine with, and the worker process alone (b1.py, which loads ValueRTS's map and runs every tool's
selection in itself) reached **11.6 GB** resident (`worker_maxrss_mb` 11,645) for a map of **0.8 GB** of JSON (769 MB):
about 15 times the map's size on disk. Its peak is in the selection phases (map load and selection), not in the
recording (4 processes, 3.9 GB in all). Two such workers at once passed 20 GB. The tool is not changed.

Rows so far: 5 (5 ok); with memory measured: 5.

Median / largest: map 768.4 / 769.3 MB; recording peak 7776 / 9534 MB; pair peak 12200 / 12337 MB.

| Pair | Recording processes | Map (MB) | Recording peak (MB) | Pair peak (MB) | Worker max RSS (MB) | Record s |
|---|---|---|---|---|---|---|
| 10f4d1e2d706 | 4 | 769.3 | 3372 | 11639 | 11645 | 252.3 |
| 69e49c9c07e4 | 4 | 768.8 | 5617 | 10020 | 11645 | 240.1 |
| a4ceb755ab60 | 4 | 768.4 | 7776 | 12200 | 12294 | 251.8 |
| cab7d900f624 | 4 | 767.3 | 9389 | 12337 | 12431 | 279.2 |
| 6721d16d5ff2 | 4 | 767.0 | 9534 | 12305 | 12431 | 274.8 |

## The worker keeps memory between pairs; the restart rule (2026-12-03, user)

With one worker, b1.py runs every pair in one process (the harness's worker; the tool's selection runs inside it).
That process does not give back what it held between pairs: unit b1 at the start of each pair (the plain run at the
parent, when the worker is alone with one test run) went 0.7 GB, 7.1 GB, 10.6 GB over the first three pairs. Two
consequences: a pair's peak includes what the earlier pairs left in the process, and `worker_maxrss_mb` (the process's
maximum resident size since it started, `getrusage`) is per process, not per pair. **The per-pair cost figure to
report is the one from a pair run in a fresh process** (marked below); the other pairs' peaks carry the harness's
leftover memory and are not the tool's cost of that pair.

**Restart rule** (`~/proviso-logs/bin/sqla_lane.sh`, from 2026-12-03 10:33Z): when a pair ends with the worker's
resident memory above 9 GB, the worker stops at that pair boundary and the lane is relaunched, so the next pair runs
in a fresh process, still bound to CPUs 0-5, with the same setup (1 worker, 4 recording processes, v2.5.1). No pair in
progress is interrupted. b1.py checks its stop file (`<work>/sqlalchemy/b1-stop-sqlalchemy`, the one used to stop
xarray's lane) right after it writes a row, before the next pair starts; so the worker's resident size is read every
2 s during the pair's last phase (plain run F and scoring, when the worker itself only waits on the test run), and the
stop file is present while the latest reading is above 9 GB. The last reading before the row is the "before" figure;
the fresh worker's resident size when it starts its next pair is the "after" figure. A fresh worker runs the same
b1.py, the same tool (proviso-v2.5.1, src/ untouched) and the same environment, resumes with the first pair that has no
row (b1.py skips pairs with a row; the candidate list is the project's fixed history), and writes rows of the same
format; the only change in b1.py since the 03:05Z process started is the between-pairs pause gate, which acts only when
`overnight/b1-pause-sqlalchemy` exists (it never does for sqlalchemy).

Per pair, the floor (lowest in the pair's first 2 minutes) and the peak; unit b1 memory.current includes page cache, "anon" is anon + shmem without it (sampled from 06:06Z), worker RSS from `sqla_rss.log` (from 10:31Z). MB.

| Rank | Pair | Fresh process | Unit b1 at start (current / anon) | Worker RSS at start | Unit b1 peak (current / anon) | Worker RSS peak | Row pair peak | Row worker max RSS |
|---|---|---|---|---|---|---|---|---|
| 0 | 10f4d1e2d706 | yes | 97 / - | - | 13,450 / - | - | 11,639 | 11,645 |
| 1 | 69e49c9c07e4 | no | 6,534 / - | - | 12,687 / - | - | 10,020 | 11,645 |
| 2 | a4ceb755ab60 | no | 10,096 / 7,308 | - | 14,933 / 12,160 | - | 12,200 | 12,294 |
| 3 | cab7d900f624 | no | 11,204 / 8,918 | - | 14,582 / 12,407 | - | 12,337 | 12,431 |
| 4 | 6721d16d5ff2 | no | 10,734 / 9,103 | - | 15,022 / 12,287 | - | 12,305 | 12,431 |

Restarts at a pair boundary: 1.

| When (UTC) | After row | Stopped after pair | Worker RSS before | Unit b1 before (current / anon) | Next pair | Fresh worker RSS | Unit b1 after (current / anon) |
|---|---|---|---|---|---|---|---|
| 2026-12-03T10:57:20Z | 5 | 6721d16d5ff2 | 11295 | 13955 / 11261 | ca87553c6aa3 | 29 | 87 / 65 |

