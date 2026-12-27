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


KEEPS = """## The worker keeps memory between pairs; the restart rule (2026-12-03, user)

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
"""

LOGS = os.path.expanduser("~/proviso-logs")
# pair starts known before sqla_rss.log existed (b1.log; the 1-worker run started at 03:05:04Z)
STARTS = {"10f4d1e2d706": "2026-12-03T03:05:04Z", "69e49c9c07e4": "2026-12-03T04:32:13Z",
          "a4ceb755ab60": "2026-12-03T06:06:07Z", "cab7d900f624": "2026-12-03T07:39:24Z",
          "6721d16d5ff2": "2026-12-03T09:20:07Z"}


def _samples(name, col):
    out = []
    p = os.path.join(LOGS, name)
    for line in open(p) if os.path.exists(p) else []:
        f = line.split()
        try:
            out.append((f[0], int(f[col])))
        except (IndexError, ValueError):
            pass
    return out


def _restarts():
    out = []
    p = os.path.join(LOGS, "sqla_restarts.log")
    for line in open(p) if os.path.exists(p) else []:
        f = line.rstrip("\n").split("\t")
        d = {"at": f[0]}
        for kv in f[1:]:
            k, _, v = kv.partition(" ")
            d[k] = v
        out.append(d)
    return out


def floors(with_mem):
    """Per pair: unit b1 (memory.current, and anon + shmem without page cache) and the worker's resident size at the
    pair's start (lowest sample in its first 2 minutes) and the pair's peak."""
    cur, anon = _samples("b1memfine.log", 1), _samples("b1xmem.log", 4)
    rss = [(l.split()[0], int(l.split()[2]), l.split()[4]) for l in open(os.path.join(LOGS, "sqla_rss.log"))
           if len(l.split()) >= 5] if os.path.exists(os.path.join(LOGS, "sqla_rss.log")) else []
    starts = dict(STARTS)
    for ts, _, pair in rss:
        starts.setdefault(pair, ts)
    ids = [r["id"][:12] for r in with_mem]
    order = sorted((s, p) for p, s in starts.items())
    def end(p):
        nxt = [s for s, q in order if s > starts[p]]
        return nxt[0] if nxt else "9999"
    def iso(ts, add):
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.mktime(time.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")) + add))
    out = {}
    for p in ids:
        if p not in starts:
            continue
        s, e = starts[p], end(p)
        s2 = iso(s, 120)
        def lo(xs):
            v = [x for t, x in xs if s <= t <= s2]
            return min(v) if v else None
        def hi(xs):
            v = [x for t, x in xs if s <= t < e]
            return max(v) if v else None
        w = [(t, x) for t, x, q in rss if q == p]
        a0 = lo(anon)   # a peak only for pairs sampled from their start
        out[p] = {"start": s, "cur0": lo(cur), "anon0": a0, "rss0": (w[0][1] if w and w[0][0] <= s2 else None),
                  "cur_peak": hi(cur), "anon_peak": hi(anon) if a0 is not None else None,
                  "rss_peak": max((x for _, x in w), default=None) if w and w[0][0] <= s2 else None}
    return out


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
        L += [KEEPS]
        rs = _restarts()
        fresh = {"10f4d1e2d706"} | {d.get("next_pair") for d in rs if d.get("next_pair")}
        fl = floors(with_mem)
        L += ["Per pair, the floor (lowest in the pair's first 2 minutes) and the peak; unit b1 memory.current includes "
              "page cache, \"anon\" is anon + shmem without it (sampled from 06:06Z), worker RSS from `sqla_rss.log` "
              "(from 10:31Z). MB.", "",
              "| Rank | Pair | Fresh process | Unit b1 at start (current / anon) | Worker RSS at start | Unit b1 peak (current / anon) | Worker RSS peak | Row pair peak | Row worker max RSS |",
              "|---|---|---|---|---|---|---|---|---|"]
        def n(x):
            return "-" if x is None else f"{x:,}"
        for r in with_mem:
            p, m, f = r["id"][:12], r["mem"], fl.get(r["id"][:12], {})
            L.append(f"| {r.get('rank')} | {p} | {'yes' if p in fresh else 'no'} | {n(f.get('cur0'))} / {n(f.get('anon0'))} | "
                     f"{n(f.get('rss0'))} | {n(f.get('cur_peak'))} / {n(f.get('anon_peak'))} | {n(f.get('rss_peak'))} | "
                     f"{n(m.get('pair_peak_mb'))} | {n(m.get('worker_maxrss_mb'))} |")
        L += ["", "Restarts at a pair boundary: " + (str(len(rs)) if rs else "none so far") + ".", ""]
        if rs:
            L += ["| When (UTC) | After row | Stopped after pair | Worker RSS before | Unit b1 before (current / anon) | Next pair | Fresh worker RSS | Unit b1 after (current / anon) |",
                  "|---|---|---|---|---|---|---|---|"]
            for d in rs:
                L.append(f"| {d['at']} | {d.get('after_row')} | {d.get('stopped_after')} | {d.get('before_rss_mb')} | "
                         f"{d.get('before_unit_mb')} / {d.get('before_unit_anon_mb')} | {d.get('next_pair')} | "
                         f"{d.get('after_rss_mb')} | {d.get('after_unit_mb')} / {d.get('after_unit_anon_mb')} |")
            L.append("")
    try:   # (user, 2026-12-06) memory pressure per pair: what is recovered for earlier rows, the watcher's entries after
        import mempressure
        L += mempressure.sqlalchemy_section()
    except Exception as e:  # noqa: BLE001
        L += [f"(memory-pressure section unavailable: {e!r})", ""]
    p = os.path.join(RES, "b1", "SQLALCHEMY_OOM.md")
    open(p, "w").write("\n".join(L) + "\n")
    print(p, len(rows), "rows", len(with_mem), "with memory")


if __name__ == "__main__":
    write()
