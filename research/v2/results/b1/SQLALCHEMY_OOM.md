# B1 sqlalchemy: out of memory, and the recording's memory per pair

Written 2026-12-10 18:42Z by `research/v2/sqla_oom.py`.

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

Rows so far: 52 (52 ok); with memory measured: 52.

Median / largest: map 759.0 / 769.3 MB; recording peak 3333.0 / 9534 MB; pair peak 11560.0 / 12337 MB.

| Pair | Recording processes | Map (MB) | Recording peak (MB) | Pair peak (MB) | Worker max RSS (MB) | Record s |
|---|---|---|---|---|---|---|
| 10f4d1e2d706 | 4 | 769.3 | 3372 | 11639 | 11645 | 252.3 |
| 69e49c9c07e4 | 4 | 768.8 | 5617 | 10020 | 11645 | 240.1 |
| a4ceb755ab60 | 4 | 768.4 | 7776 | 12200 | 12294 | 251.8 |
| cab7d900f624 | 4 | 767.3 | 9389 | 12337 | 12431 | 279.2 |
| 6721d16d5ff2 | 4 | 767.0 | 9534 | 12305 | 12431 | 274.8 |
| ca87553c6aa3 | 4 | 764.8 | 3353 | 8681 | 7253 | 259.7 |
| 8301becbe64b | 4 | 765.0 | 5370 | 12291 | 12392 | 250.9 |
| cf951a246eab | 4 | 725.4 | 3185 | 11851 | 11946 | 275.7 |
| 93b3ac6aba15 | 4 | 726.5 | 3191 | 12128 | 12222 | 251.4 |
| c106d6c487b1 | 4 | 727.0 | 3195 | 12037 | 12131 | 251.0 |
| 092caa5d1b80 | 4 | 764.9 | 3353 | 12248 | 12342 | 254.0 |
| ac3deaea1e2f | 4 | 764.6 | 3351 | 11388 | 11397 | 256.6 |
| 2f1c80e3cde1 | 4 | 764.4 | 3348 | 9534 | 9631 | 309.3 |
| a38c6af9ca88 | 4 | 764.5 | 7703 | 10894 | 9631 | 270.0 |
| 91c835abb27b | 4 | 764.2 | 3348 | 11481 | 11747 | 330.4 |
| 7b95e267c867 | 4 | 764.0 | 6488 | 11914 | 12027 | 286.8 |
| ebce1a5165cd | 4 | 764.3 | 9187 | 9683 | 12027 | 272.5 |
| f26a7c27ed04 | 4 | 763.4 | 4655 | 10642 | 12027 | 260.4 |
| fe060eb8c4d4 | 4 | 725.5 | 7593 | 11297 | 12027 | 355.7 |
| f46ead8007f8 | 4 | 722.4 | 5338 | 9963 | 12027 | 284.4 |
| d1e074bd960d | 4 | 758.4 | 7754 | 11805 | 12027 | 291.1 |
| cc5822a8e57c | 4 | 760.7 | 3331 | 12032 | 12130 | 278.4 |
| 744da52d0432 | 4 | 760.7 | 3332 | 9605 | 9617 | 272.2 |
| 8b3f58444cfc | 4 | 759.7 | 2973 | 11966 | 11916 | 19.3 |
| 3c5e31f76855 | 4 | 722.3 | 3169 | 11805 | 11763 | 203.7 |
| baff8f671c24 | 4 | 722.0 | 2840 | 12138 | 12090 | 12.3 |
| 1a0083657400 | 4 | 758.6 | 9142 | 9907 | 12234 | 315.4 |
| 0950f18cd301 | 4 | 760.0 | 6964 | 10168 | 12234 | 280.0 |
| 6dfabf42c6de | 4 | 759.2 | 2971 | 12247 | 12202 | 13.3 |
| 529fa3520bcc | 4 | 758.8 | 9098 | 10534 | 12234 | 313.6 |
| ad395ad4998d | 4 | 762.7 | 3344 | 12264 | 12217 | 257.0 |
| b4e04dc28f8e | 4 | 762.9 | 3345 | 12243 | 12200 | 265.2 |
| 8b7ea7057608 | 4 | 762.4 | 3342 | 9679 | 9635 | 249.6 |
| b82b06649735 | 4 | 761.0 | 3336 | 9702 | 9660 | 248.6 |
| ae11d4307920 | 4 | 760.1 | 3333 | 11394 | 11414 | 261.6 |
| a9956b1ab725 | 4 | 722.3 | 3177 | 11792 | 11742 | 236.0 |
| 3e4da2348053 | 4 | 758.6 | 3326 | 11945 | 11900 | 220.7 |
| 890d62f4337f | 4 | 759.9 | 3333 | 9574 | 9598 | 226.9 |
| 049ed1db162a | 4 | 758.7 | 3327 | 9678 | 9650 | 264.3 |
| e8d9f495b637 | 4 | 721.4 | 3173 | 11818 | 11770 | 229.9 |
| f1693787ade6 | 4 | 754.6 | 3310 | 9538 | 9558 | 219.0 |
| 35d6f4a44537 | 4 | 756.8 | 3319 | 9553 | 10185 | 221.7 |
| 6e52e0f409f7 | 4 | 756.6 | 3318 | 11929 | 11891 | 252.8 |
| 0649a731b14f | 4 | 756.3 | 3317 | 12242 | 12198 | 219.3 |
| 36e47d3a2818 | 4 | 754.7 | 3311 | 9680 | 9635 | 266.0 |
| beed51293294 | 4 | 756.3 | 3319 | 8587 | 7159 | 202.3 |
| 1c1e43c0e522 | 4 | 756.2 | 3317 | 12117 | 12074 | 235.6 |
| f981f2edcc29 | 4 | 756.4 | 3319 | 12189 | 12148 | 208.3 |
| 6f8998793074 | 4 | 756.2 | 3317 | 12192 | 12145 | 213.0 |
| bc8982869d88 | 4 | 756.6 | 3319 | 9553 | 9566 | 214.2 |
| 3c689822e227 | 4 | 756.2 | 3317 | 9526 | 9486 | 212.7 |
| 749086adb0cc | 4 | 718.1 | 3159 | 8456 | 6996 | 199.3 |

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
| 5 | ca87553c6aa3 | yes | 154 / 131 | 29 | 9,556 / 8,671 | 7,033 | 8,681 | 7,253 |
| 6 | 8301becbe64b | no | 6,550 / 4,938 | 4,847 | 14,051 / 12,277 | 11,624 | 12,291 | 12,392 |
| 7 | cf951a246eab | yes | 148 / 131 | 29 | 13,239 / 11,821 | 11,946 | 11,851 | 11,946 |
| 8 | 93b3ac6aba15 | yes | 151 / 141 | 28 | 13,625 / 12,252 | 11,454 | 12,128 | 12,222 |
| 9 | c106d6c487b1 | yes | 103 / 97 | 29 | 14,104 / 12,008 | 11,492 | 12,037 | 12,131 |
| 10 | 092caa5d1b80 | yes | 97 / 6 | 29 | 14,249 / 12,219 | 12,086 | 12,248 | 12,342 |
| 11 | ac3deaea1e2f | yes | 83 / 149 | 29 | 13,590 / 11,365 | 10,718 | 11,388 | 11,397 |
| 12 | 2f1c80e3cde1 | no | 6,368 / 4,127 | 4,066 | 6,855 / 4,602 | 8,864 | 9,534 | 9,631 |
| 13 | a38c6af9ca88 | no | 9,092 / 7,297 | 7,207 | 13,154 / 10,870 | 7,207 | 10,894 | 9,631 |
| 14 | 91c835abb27b | no | 5,662 / 4,157 | 4,060 | 9,377 / 7,740 | 11,491 | 11,481 | 11,747 |
| 15 | 7b95e267c867 | yes | 107 / 141 | 29 | 13,366 / 11,899 | 11,515 | 11,914 | 12,027 |
| 16 | ebce1a5165cd | no | 9,742 / 8,777 | 8,670 | 11,958 / 9,666 | 9,201 | 9,683 | 12,027 |
| 17 | f26a7c27ed04 | no | 6,352 / 3,798 | 3,704 | 13,053 / 10,895 | 10,650 | 10,642 | 12,027 |
| 18 | fe060eb8c4d4 | no | 7,539 / 7,102 | 6,985 | 13,197 / 11,344 | 10,850 | 11,297 | 12,027 |
| 19 | f46ead8007f8 | no | 5,913 / 4,570 | 4,407 | 11,518 / 9,956 | 9,010 | 9,963 | 12,027 |
| 20 | d1e074bd960d | no | 9,527 / 7,312 | 7,280 | 13,917 / 11,796 | 11,649 | 11,805 | 12,027 |
| 21 | cc5822a8e57c | yes | 137 / 102 | 28 | 13,303 / 12,007 | 11,364 | 12,032 | 12,130 |
| 22 | 744da52d0432 | yes | 119 / 38 | 29 | 11,242 / 9,478 | 9,475 | 9,605 | 9,617 |
| 23 | 8b3f58444cfc | no | 6,230 / 4,083 | 4,041 | 14,302 / 12,245 | 11,466 | 11,966 | 11,916 |
| 24 | 3c5e31f76855 | no | 9,127 / 8,662 | 8,618 | 9,951 / 9,424 | 8,618 | 11,805 | 11,763 |
| 25 | baff8f671c24 | no | 9,261 / 8,757 | 8,618 | 9,950 / 9,422 | 8,618 | 12,138 | 12,090 |
| 26 | 1a0083657400 | no | 9,181 / 8,770 | 8,612 | 11,643 / 9,899 | 9,271 | 9,907 | 12,234 |
| 27 | 0950f18cd301 | no | 7,436 / 6,512 | 6,447 | 11,809 / 10,160 | 9,131 | 10,168 | 12,234 |
| 28 | 6dfabf42c6de | no | 6,513 / 4,321 | 4,237 | 12,512 / 12,144 | 11,379 | 12,247 | 12,202 |
| 29 | 529fa3520bcc | no | 8,846 / 8,677 | 8,558 | 11,558 / 10,527 | 9,228 | 10,534 | 12,234 |
| 30 | ad395ad4998d | yes | 108 / 102 | 29 | 13,273 / 12,239 | 11,449 | 12,264 | 12,217 |
| 31 | b4e04dc28f8e | yes | 91 / 124 | 29 | 7,258 / 6,367 | 11,440 | 12,243 | 12,200 |
| 32 | 8b7ea7057608 | yes | 93 / - | 29 | 11,552 / - | 9,379 | 9,679 | 9,635 |
| 33 | b82b06649735 | yes | 147 / - | 29 | 11,591 / - | 9,404 | 9,702 | 9,660 |
| 34 | ae11d4307920 | yes | 162 / - | 29 | 13,021 / - | 11,414 | 11,394 | 11,414 |
| 35 | a9956b1ab725 | yes | 135 / - | 29 | 13,423 / - | 11,230 | 11,792 | 11,742 |
| 36 | 3e4da2348053 | yes | 112 / - | 29 | 13,427 / - | 11,132 | 11,945 | 11,900 |
| 37 | 890d62f4337f | yes | 90 / - | 29 | 10,734 / - | 8,982 | 9,574 | 9,598 |
| 38 | 049ed1db162a | yes | 102 / - | 29 | 11,438 / - | 9,641 | 9,678 | 9,650 |
| 39 | e8d9f495b637 | yes | 124 / - | 29 | 13,449 / - | 11,003 | 11,818 | 11,770 |
| 40 | f1693787ade6 | yes | 111 / - | 29 | 10,436 / - | 9,051 | 9,538 | 9,558 |
| 41 | 35d6f4a44537 | yes | 167 / - | 30 | 12,078 / - | 9,529 | 9,553 | 10,185 |
| 42 | 6e52e0f409f7 | yes | 105 / - | 30 | 13,715 / - | 11,636 | 11,929 | 11,891 |
| 43 | 0649a731b14f | yes | 164 / - | 29 | 13,381 / - | 11,431 | 12,242 | 12,198 |
| 44 | 36e47d3a2818 | yes | 168 / - | 29 | 11,580 / - | 9,419 | 9,680 | 9,635 |
| 45 | beed51293294 | yes | 159 / - | 29 | 9,514 / - | 7,051 | 8,587 | 7,159 |
| 46 | 1c1e43c0e522 | yes | 136 / - | 30 | 13,519 / - | 11,818 | 12,117 | 12,074 |
| 47 | f981f2edcc29 | yes | 58 / - | 30 | 9,510 / - | 11,384 | 12,189 | 12,148 |
| 48 | 6f8998793074 | yes | 107 / - | 30 | 13,739 / - | 11,378 | 12,192 | 12,145 |
| 49 | bc8982869d88 | yes | 103 / - | 30 | 11,628 / - | 9,147 | 9,553 | 9,566 |
| 50 | 3c689822e227 | yes | 108 / - | 30 | 11,023 / - | 8,861 | 9,526 | 9,486 |
| 51 | 749086adb0cc | yes | 118 / - | 30 | 12,877 / - | 6,996 | 8,456 | 6,996 |

Restarts at a pair boundary: 31.

| When (UTC) | After row | Stopped after pair | Worker RSS before | Unit b1 before (current / anon) | Next pair | Fresh worker RSS | Unit b1 after (current / anon) |
|---|---|---|---|---|---|---|---|
| 2026-12-03T10:57:20Z | 5 | 6721d16d5ff2 | 11295 | 13955 / 11261 | ca87553c6aa3 | 29 | 87 / 65 |
| 2026-12-03T14:13:37Z | 7 | 8301becbe64b | 9410 | 10025 / 9376 | cf951a246eab | 29 | 80 / 52 |
| 2026-12-03T16:03:01Z | 8 | cf951a246eab | 11178 | 13101 / 11802 | 93b3ac6aba15 | 28 | 85 / 62 |
| 2026-12-05T07:35:26Z | 9 | 93b3ac6aba15 | 11454 | 14507 / 12079 | c106d6c487b1 | 29 | 69 / 63 |
| 2026-12-05T09:15:15Z | 10 | c106d6c487b1 | 10298 | 12349 / 10250 | 092caa5d1b80 | 29 | 73 / 67 |
| 2026-12-05T10:46:10Z | 11 | 092caa5d1b80 | 11574 | 14120 / 12199 | ac3deaea1e2f | 29 | 82 / 75 |
| 2026-12-05T19:48:50Z | 15 | 91c835abb27b | 10777 | 12081 / 11415 | 7b95e267c867 | 29 | 83 / 45 |
| 2026-12-06T10:12:18Z | 21 | d1e074bd960d | 9403 | 11168 / 9377 | cc5822a8e57c | 28 | 98 / 62 |
| 2026-12-06T12:29:18Z | 22 | cc5822a8e57c | 9393 | 10478 / 9353 | 744da52d0432 | 29 | 89 / 65 |
| 2026-12-07T09:25:45Z | 30 | 529fa3520bcc | 1973 | 4162 / 1957 | ad395ad4998d | 29 | 84 / 53 |
| 2026-12-07T12:59:09Z | 31 | ad395ad4998d | 3732 | 3929 / 3694 | b4e04dc28f8e | 29 | 69 / 44 |
| 2026-12-07T19:45:14Z | 32 | b4e04dc28f8e | 1623 | 2644 / 1591 | 8b7ea7057608 | 29 | 81 / 53 |
| 2026-12-07T22:54:13Z | 33 | 8b7ea7057608 | 5066 | 6469 / 5020 | b82b06649735 | 29 | 79 / 63 |
| 2026-12-08T02:12:16Z | 34 | b82b06649735 | 1984 | 2737 / 1952 | ae11d4307920 | 29 | 42 / 20 |
| 2026-12-08T05:33:38Z | 35 | ae11d4307920 | 1823 | 3733 / 1777 | a9956b1ab725 | 29 | 77 / 64 |
| 2026-12-08T08:39:23Z | 36 | a9956b1ab725 | 3742 | 5062 / 3698 | 3e4da2348053 | 29 | 76 / 62 |
| 2026-12-08T11:41:35Z | 37 | 3e4da2348053 | 3548 | 4267 / 3512 | 890d62f4337f | 29 | 72 / 48 |
| 2026-12-08T14:42:46Z | 38 | 890d62f4337f | 4116 | 5989 / 4087 | 049ed1db162a | 29 | 70 / 49 |
| 2026-12-08T17:55:32Z | 39 | 049ed1db162a | 2109 | 3504 / 2077 | e8d9f495b637 | 29 | 53 / 33 |
| 2026-12-08T20:46:13Z | 40 | e8d9f495b637 | 4604 | 6040 / 4563 | f1693787ade6 | 29 | 75 / 53 |
| 2026-12-08T23:30:50Z | 41 | f1693787ade6 | 1717 | 2857 / 1692 | 35d6f4a44537 | 30 | 122 / 92 |
| 2026-12-09T02:19:02Z | 42 | 35d6f4a44537 | 2325 | 4520 / 2284 | 6e52e0f409f7 | 30 | 75 / 66 |
| 2026-12-09T05:19:57Z | 43 | 6e52e0f409f7 | 4209 | 5898 / 4156 | 0649a731b14f | 29 | 83 / 65 |
| 2026-12-09T08:22:05Z | 44 | 0649a731b14f | 5841 | 6062 / 5804 | 36e47d3a2818 | 29 | 93 / 67 |
| 2026-12-09T11:16:55Z | 45 | 36e47d3a2818 | 6423 | 8651 / 6376 | beed51293294 | 29 | 81 / 69 |
| 2026-12-09T14:09:35Z | 46 | beed51293294 | 4958 | 7119 / 4926 | 1c1e43c0e522 | 30 | 73 / 63 |
| 2026-12-09T17:15:41Z | 47 | 1c1e43c0e522 | 2870 | 3612 / 2822 | f981f2edcc29 | 30 | 91 / 65 |
| 2026-12-09T22:29:11Z | 48 | f981f2edcc29 | 2124 | 3804 / 2069 | 6f8998793074 | 30 | 75 / 63 |
| 2026-12-10T01:16:41Z | 49 | 6f8998793074 | 6056 | 7370 / 6012 | bc8982869d88 | 30 | 77 / 64 |
| 2026-12-10T03:56:21Z | 50 | bc8982869d88 | 3907 | 6023 / 3859 | 3c689822e227 | 30 | 76 / 64 |
| 2026-12-10T06:40:53Z | 51 | 3c689822e227 | 3429 | 5468 / 3378 | 749086adb0cc | 30 | 90 / 68 |

## Memory pressure per pair (user, 2026-12-06)

Rows written before the per-pair counters existed: 19. Per pair: not recoverable: no per-pair swap or stall counters were logged before 2026-12-06 (b1memfine.log has memory.current and worker RSS only).

What can be recovered (read 2026-12-06T06:02:35Z): unit b1's current run, started Sat 2026-12-05 19:48:48 UTC, had swapped in 883,946 pages (3.37 GB), 326,558 major faults, and a memory stall of 1.3 s (some) / 1.3 s (full) in all; swap in use then 42 MB. Rows logged in that run (4): rank 15 7b95e267c8 (2026-12-05T22:15:58Z), rank 16 ebce1a5165 (2026-12-06T00:41:24Z), rank 17 f26a7c27ed (2026-12-06T03:00:14Z), rank 18 fe060eb8c4 (2026-12-06T05:25:54Z). Rows from earlier runs of unit b1 have no counters at all. The machine since boot (2026-12-05T17:13:46Z): 1,582,074 pages swapped in.

By the flag rule (full stall above 1% of the pair time; swap-ins are information only) none of these rows can have been under memory pressure: the whole run's full stall, 1.3 s, is far below 1% of a single pair. Shares from one plain run are kept.

Rows with per-pair counters (`results/mempressure/b1-sqlalchemy.jsonl`):

| Row | Window s | Swap-ins (pages) | Major faults | Full stall s | Under memory pressure |
|---|---|---|---|---|---|
| f46ead8007f8 | 8811.8 | 5773 | 2810 | 0.3 | no |
| d1e074bd960d | 8360.1 | 473 | 464 | 0.0 | no |
| cc5822a8e57c | 8208.7 | 0 | 148 | 0.1 | no |
| 744da52d0432 | 8231.4 | 0 | 16 | 0.0 | no |
| 8b3f58444cfc | 10898.2 | 221 | 298 | 0.1 | no |
| 3c5e31f76855 | 1800.5 | 123 | 114 | 0.0 | no |
| baff8f671c24 | 1799.9 | 8 | 13 | 0.0 | no |
| 1a0083657400 | 12818.2 | 39013 | 17941 | 0.3 | no |
| 0950f18cd301 | 12471.2 | 28904 | 7021 | 0.8 | no |
| 6dfabf42c6de | 14822.5 | 126142 | 58056 | 2.0 | no |
| 529fa3520bcc | 12535.2 | 0 | 0 | 0.0 | no |
| ad395ad4998d | 12789.4 | 3509 | 1868 | 0.3 | no |
| b4e04dc28f8e | 11321.1 | 0 | 29 | 0.0 | no |
| 8b7ea7057608 | 11329.4 | 0 | 0 | 0.0 | no |
| b82b06649735 | 11858.2 | 0 | 10 | 0.0 | no |
| ae11d4307920 | 12074.6 | 0 | 127 | 0.2 | no |
| a9956b1ab725 | 11134.9 | 0 | 34 | 0.1 | no |
| 3e4da2348053 | 10922.4 | 0 | 31 | 0.2 | no |
| 890d62f4337f | 10862.3 | 0 | 0 | 0.0 | no |
| 049ed1db162a | 11557.7 | 0 | 0 | 0.0 | no |
| e8d9f495b637 | 10231.0 | 0 | 31 | 0.1 | no |
| f1693787ade6 | 9866.9 | 0 | 0 | 0.0 | no |
| 35d6f4a44537 | 10086.6 | 0 | 0 | 0.0 | no |
| 6e52e0f409f7 | 10846.2 | 0 | 0 | 0.0 | no |
| 0649a731b14f | 10916.7 | 0 | 57 | 0.6 | no |
| 36e47d3a2818 | 10483.6 | 0 | 0 | 0.0 | no |
| beed51293294 | 10352.8 | 0 | 33 | 0.0 | no |
| 1c1e43c0e522 | 11156.0 | 1828 | 930 | 0.5 | no |
| f981f2edcc29 | 9946.6 | 0 | 155 | 0.0 | no |
| 6f8998793074 | 10038.8 | 0 | 15 | 0.1 | no |
| bc8982869d88 | 9572.2 | 0 | 0 | 0.0 | no |
| 3c689822e227 | 9865.6 | 0 | 0 | 0.0 | no |
| 749086adb0cc | 9812.9 | 0 | 0 | 0.0 | no |

