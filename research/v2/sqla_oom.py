"""sqla_oom.py (user, 2026-12-03): results/b1/SQLALCHEMY_OOM.md, a tool cost finding (reported, not fixed): the
out-of-memory end of B1 sqlalchemy's first run on 2026-12-02, and per pair of the run since 2026-12-03 the peak memory
of the recording and of the pair and the map's size (rows' "mem" field, b1.py). Re-run as rows come in."""
from __future__ import annotations

import glob
import json
import os
import statistics
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")

EVENT = """## The event (2026-12-02)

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
"""


def write():
    rows = []
    for f in glob.glob(os.path.join(RES, "b1", "sqlalchemy", "rows.w*.jsonl")):
        for line in open(f):
            if line.strip():
                rows.append(json.loads(line))
    with_mem = sorted((r for r in rows if r.get("mem")), key=lambda r: r.get("rank", 0))
    L = ["# B1 sqlalchemy: out of memory, and the recording's memory per pair", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/sqla_oom.py`.", "", EVENT]
    L += [f"Rows so far: {len(rows)} ({sum(r.get('status') == 'ok' for r in rows)} ok); with memory measured: "
          f"{len(with_mem)}.", ""]
    if with_mem:
        def med(k):
            xs = [r["mem"].get(k) for r in with_mem if r["mem"].get(k) is not None]
            return round(statistics.median(xs), 1) if xs else "-"
        def mx(k):
            xs = [r["mem"].get(k) for r in with_mem if r["mem"].get(k) is not None]
            return max(xs) if xs else "-"
        L += [f"Median / largest: map {med('map_mb')} / {mx('map_mb')} MB; recording peak {med('record_peak_mb')} / "
              f"{mx('record_peak_mb')} MB; pair peak {med('pair_peak_mb')} / {mx('pair_peak_mb')} MB.", "",
              "| Pair | Recording processes | Map (MB) | Recording peak (MB) | Pair peak (MB) | Worker max RSS (MB) | Record s |",
              "|---|---|---|---|---|---|---|"]
        for r in with_mem:
            m = r["mem"]
            L.append(f"| {r['id'][:12]} | {m.get('record_processes')} | {m.get('map_mb')} | {m.get('record_peak_mb')} | "
                     f"{m.get('pair_peak_mb')} | {m.get('worker_maxrss_mb')} | {r.get('record_s')} |")
        L.append("")
    p = os.path.join(RES, "b1", "SQLALCHEMY_OOM.md")
    open(p, "w").write("\n".join(L) + "\n")
    print(p, len(rows), "rows", len(with_mem), "with memory")


if __name__ == "__main__":
    write()
