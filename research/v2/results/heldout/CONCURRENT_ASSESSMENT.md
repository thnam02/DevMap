# Held-out runs beside B1 xarray: assessment (2026-12-03, not started)

The question: run the six held-out projects on the B1 protocol while B1 xarray runs, xarray's 3 workers bound to
cores 0-2 and the held-out lane bound to a disjoint set of 8 cores. Nothing here is started; the standing rule "no
second lane that measures time" would have to be lifted for it.

## Basis (measured)

- Machine: a WSL2 VM with 12 vCPUs and 24 GB; unit b1 runs under CPUQuota=1200% (all 12) and MemoryMax=24G. B1 so far:
  3 workers, 4 recording processes per map, workers not bound to cores, side lanes beside them at nice 19 / CPU weight 1.
- Unit b1's peak memory per project (mem.log): pvlib 5.4 GB, pylint 6.5, seaborn 6.5, pygments 6.9, sqlglot 10.6,
  xarray 11.8 (the 2026-12-01 run, whose plain runs crashed, so no maps were loaded), loguru 12.0, sphinx 13.2,
  datasette 15.2, dask 15.4, sympy 16.6; sqlalchemy 22.6 with 3 workers (OOM), 13.2 GB with 2 workers on its
  first pairs (2026-12-03).
- Time per pair (median, per worker): about 7 x the plain suite's seconds plus about 0.08 s per test plus about 100 s
  (sphinx 802 s at a 100 s suite, dask 7,061 s at 971 s, pygments 524 s at 20 s with 5,303 tests); a project takes
  50 x that / 3 workers (sphinx 13,370 s modelled, 14,264 s measured; dask 117,700 s modelled, 117,553 s measured).
- Map size grows with tests and with coverage per test (median map: pvlib 1.5 MB, sphinx 49 MB, dask 156 MB, sympy
  180 MB, sqlalchemy 770-805 MB); a worker that loads its map holds several times the JSON size.

## Memory

| Lane | Expected peak | Basis |
|---|---|---|
| B1 xarray, 3 workers bound to cores 0-2 | 12-16 GB | its suite's size is not measured at these commits (B1b's older xarray versions had 6,000-10,000 tests; the current one is larger), taken as dask-sized (15.4 GB with 3 workers); its 2026-12-01 run reached 11.8 GB without loading a map |
| Held-out, 2 workers on 8 cores (4 recording processes per map) | 4-10 GB; packaging unknown | boto3 (1,627 tests), urllib3, s3transfer, fsspec (under 4,000 tests) are pvlib/sphinx-sized; networkx (9,729 tests) between sphinx and dask; packaging has 64,207 tests (few lines each): its map size has no precedent here |
| Both together | **16-26 GB against 24 GB of RAM in the machine** (the 24 GB unit limit is per unit; the machine has 24 GB in all) | plus the side slice and the OS (about 1-2 GB) |

So the two together would sit at or above the machine's memory at their peaks. The sqlalchemy OOM (22.6 GB) shows
what happens there. It could be made safe only with: the side slice held to one lane of at most 2 GB (as now); a
watcher that stops the held-out lane between pairs when the machine's available memory falls below about 4 GB; and
packaging run alone (not beside xarray) unless its first pairs show a small map. xarray's own peak is not known until
its first pairs run (b1.py records each pair's memory since 2026-12-03).

## Disk and /tmp

The results disk has 802 GB free (17% used); per project B1 work folders took 1-28 GB (sympy 28 GB, dask 13 GB), the
held-out projects' selection folders 46 MB-1.8 GB. /tmp is on the same disk; the per-worker temporary folders held up to
84 MB (xarray). /dev/shm (13 GB, 10% used) is used by datasette only. Disk is not a constraint; the guard's 80% rule
stays.

## Is timing on 8 fixed cores comparable with B1?

| Number | Kind | Comparable? |
|---|---|---|
| Misses, failing tests missed, SafeR, selected tests (count), % of the universe's tests | counts and shares | yes: they do not depend on time |
| % of the universe's time (time_share), TestR | ratios of per-test times from the same plain run | mostly: a slowdown that is even over the run cancels; uneven load adds noise |
| base_s, record_s, test_s, selection seconds, tool set-up seconds (NameRTS, EkstaP, TDAD, testmon recording), secs per pair | absolute seconds | **no**, not directly: B1's projects ran on the whole machine with 3 unbound workers; here 2 workers bound to 8 cores, beside a lane running full test suites on 3 others (shared memory bandwidth and caches; in a WSL2 VM, "cores" are vCPUs the host schedules) |
| Overhead ratios (e.g. recording time / suite time, selection + selected run / full run) | ratios of seconds measured at different times | only if the load beside them is steady; xarray's load is not (suites, recordings, tool runs in turn) |

Each worker still records with 4 processes per map, as in B1, so the recording's parallelism per pair is the same;
what differs is what runs beside it. xarray's own absolute seconds are not comparable with the other projects'
either way (each of its workers is bound to one CPU).

## Hours

| Plan | Hours (estimate) |
|---|---|
| B1 xarray alone, 3 workers bound to one CPU each | 50-65 |
| Held-out alone after it, 3 workers on all 12 CPUs (as B1): networkx ~7, boto3 ~19, packaging ~26 (most uncertain), urllib3 ~3, s3transfer ~2, fsspec ~4 | ~61 (45-80) |
| One after the other | ~118 (95-145) |
| Together: held-out on 8 cores with 2 workers (1.5 x longer) beside xarray | ~92 (70-120), bounded by the held-out lane |

**Hours saved: about 25 (range 15-45)**, less if memory forces packaging to run alone or the held-out lane to pause.

## What the paper would have to state

1. The held-out projects ran on the B1 protocol beside another evaluation run (B1 xarray) on the same machine, on a
   disjoint, fixed set of 8 of the VM's 12 vCPUs, with 2 workers; the B1 projects ran on all 12 with 3 workers and
   no other evaluation lane; both with 4 recording processes per map.
2. Which numbers are comparable across the two sets (counts, shares, misses) and which are not (absolute seconds and
   overhead ratios), and that held-out timings are reported apart from, not pooled with, B1's.
3. The machine (WSL2 VM, 12 vCPUs, 24 GB), the memory guard, the side-lane limits while the two ran, and any pair that
   was paused, stopped by memory or retried.
4. xarray: each worker bound to one CPU (the native crash under several CPUs, XARRAY_SEGFAULT.md), the same for every
   tool, so its absolute times stand apart from the other B1 projects'.
5. That the held-out list and criteria were fixed (SELECTION.md, USABLE_PAIRS.md) before any tool ran on them, and
   that the concurrency decision was made before any held-out result existed.
