# Warm base round 2: notes

## B1 dask 279448836b98, scenario F (replay unit wr2-b1-dask-c1, 21 December 22:38:38Z, cloud)

What the stored replay row records (results/cloud/warm_base2/wr2-b1-dask-c1/results/):

- `reason`: null. `full`: false. 17,156 test ids selected against 1,737 stored; every extra id is under
  `dask/array/_array_expr/` (only additions, nothing removed).
- Warming ran and succeeded (`warm_ok` true, 36.8 s: base 27.8, import 2.7, patterns 1.0, names 5.1); cache key equal;
  0 base samples, 0 import-only passes, 0 analyses at selection; selection took 7.05 s. Scenario S of the same commit,
  in the same process a moment before, was identical (1,737).
- Not a full-suite fallback: in this replay, every full-suite selection is recorded with `full` true, no test ids and
  a reason (for dask: "your edited functions run in 94-100% of the test time" 16 times, "pytest's configuration changed"
  twice). This row has none of these.
- Machine load at that moment (cloud/util.py, every 5 minutes): 22:32:35Z 16 of 16 physical cores busy, CPU demand
  23.0, 106 GiB available; 22:37:35Z 16 of 16, 19.6, 108 GiB. B1c ran 15 plain runs (8 long suites pinned to their own
  cores) beside the four replay units on four reserved cores.
- Reruns, round-2 source fb7ac59b, scratch folders: alone, warming off and on (22:47Z, 22:48Z), and its whole unit in
  the same order, warming off and on (22:59Z, 23:07Z, lighter load): identical each time.

Cause (user, 22 December): facts only; no note on a timeout (the user's guess, which the row does not support).
The stored row does not show its cause: it keeps the reason, not the changed keys, and the CPUs the replay unit
had at 22:38Z were not logged (the B1c scheduler logs its re-pinnings of B1c runs only).

### (a) What the selection saw (22 December, 04:58-05:10Z, cloud, round-2 source fb7ac59b, pair alone, scratch trees)

- Changed files: the commit changes one file, `dask/dataframe/_pyarrow.py` (no test file), so scenarios S and F
  apply the same change. Changed function: `dask/dataframe/_pyarrow.py` line 14.
- The tree: the unit's own (`trees/wr2-b1-dask-c1`), used by no other run (the other units and the probes have trees
  of their own; B1c's dask runs are on the PC). Before each scenario the harness checks out the parent with `-f`
  and runs `git clean -fdqx`, keeping only `.dc-engine` (the tool's caches) and `.tdad` (absent). Now the only
  untracked path is `.dc-engine`. Nothing left by scenario S or another run reaches F except the caches, which S
  used as well. No contamination found.
- Changed import-time keys, CPUs held fixed (warming on, and off): `dask:__git_revision__` only; 1,737 tests,
  identical to the stored selection (probes e1, e4).
- The CPUs changed between the base snapshot and the selection: `dask.system:CPU_COUNT`, `dask.base:CPU_COUNT`,
  `dask.threaded:CPU_COUNT`, `dask.multiprocessing:CPU_COUNT` and `dask:__git_revision__`; exactly 17,156 tests, the
  stored row's selection (the same count), every extra one under `dask/array/_array_expr/`. The tests come in by the
  CPU_COUNT keys (the four are one value: dask's `cpu_count()`, the smallest of the machine's CPUs, the CPUs the
  process may use and its cgroup's CPU quota, computed at import).
  - warming on, CPUs changed after warming (probe e2): S and F both 17,156.
  - warming off, v2.6.0's behaviour, CPUs changed after S's selection (probe e3): S 1,737, F 17,156, the stored
    row's pattern.
  - a first rerun at 04:58Z outside a protected scope, which the B1c scheduler re-pinned while it ran: S and F
    17,156, the same keys.
- The 22:38Z change of the unit's CPUs fits the B1c scheduler's re-pinning (the replay units ran under `taskset` on the
  CPUs it reserved for them, and it re-pins them when its zones change), but is not shown by a log.
- The cache key does not hold the CPUs (as it did not hold the Python, 22 December): a base snapshot taken under
  one CPU set and compared under another counts dask's CPU_COUNT as changed. More tests, none removed.

### Verdict (user, 22 December 2026)

The stress test (b) is not run (user). Verdict: "in v2.6.0 itself: import-time values that depend on the CPUs visible
to the process (dask's CPU_COUNT); shown directly by probes e1 to e4". The final tool stays `proviso-v2.6.2`.

### Stored rows: was a unit's CPU set ever changed between its base work and a selection? (22 December, read-only audit)

The CPU set can change the import-time state only through values computed at import from it. Of the 18 projects only
dask has one (`dask/system.py`: `CPU_COUNT`, re-exported by `dask.base`, `dask.threaded`, `dask.multiprocessing`);
pylint and sphinx compute a CPU count inside functions only, sqlglot's and sqlalchemy's are in setup and nox files.
(A grep of the projects' non-test sources; values reached through dependencies are not covered.) v2.5.1 takes the
snapshot as well; the cache key holds no CPU information in any version.

- B1, B1b, B3 and held-out v2.6.0 reruns (Track E, lanes/v26e.sh): every unit got `CPUQuota=100%` at its start (side units
  also `AllowedCPUs=5`); nothing changes a running v26e unit's quota or affinity. Dask's single run (12-18 23:35Z to
  12-19 01:17Z, main) had CPU_COUNT 1 throughout. Fixed per unit.
- B1 v2.5.1: dask's runs (12-01 10:13Z; 12-10 21:33Z to 12-11 00:41Z) under capped.sh (`CPUQuota=1200%`), no affinity
  change: CPU_COUNT 12 throughout. The one live re-pin of a running unit (beside.sh, 12-03 06:06Z, `taskset -a -p -c 0-5`
  on b1.service) hit sqlalchemy only, after dask's run had ended; sqlalchemy has no CPU-dependent value.
- B3 v2.5.1: workers moved CPUs on 12-07 (b3_move.sh / b3_rebind.sh), by stopping between cases and restarting, never on
  a running case; no B3 project has a CPU-dependent value.
- Held-out v2.5.1: taskset and `CPUQuota=500%` set at each unit's start; switches at pair boundaries; no held-out project
  has a CPU-dependent value.
- Track F: no affinity or quota on its units; each ValueRTS selection removes `.dc-engine` first, so base and current
  snapshot are taken in the same call. Stored Track F rows do not record the CPUs (the final tool's block will).
- Tree reuse: `.dc-engine` survives the harness's clean, and v26_eval.Caches keeps base snapshots per key outside the
  trees, reused across runs. For the stored sets this did not matter (dask ran under one CPU configuration each time);
  for later runs that reuse a tree under another CPU set it would: step 4 compares the CPU set before every selection.

So no stored B1, B1b, B3, held-out or Track F row can carry extra tests for this reason: pinning was fixed per unit
for dask, the only project with a CPU-dependent import-time value. The one row known to differ for it is the round-2
replay's dask F row (the replay unit, re-pinned by the B1c scheduler on the cloud), which is not a stored result.
