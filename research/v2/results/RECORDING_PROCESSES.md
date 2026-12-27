# ValueRTS recordings: recording processes and CPU set, per benchmark and project

**Updated 2026-12-27 (user; documentation only, no result row changed).** What changed:
- New section "Track F": the timing block's recordings, 4 processes for every project.
- New table "Final counts per project" in the B1c section, from each pair's latest row in `tools.jsonl`.
- The step-4 table's pylint and sympy lines. They showed 40 pylint and 4 sympy pairs at 31 processes; these were rerun
  at 11 on 24 December after this file was first written (B1C_PREREG.md, "pylint and sympy: ValueRTS rerun at 11
  recording processes"). All 52 pairs of each project are now at 11.
- Everything else is as written on 24 December.

Written 2026-12-24 by hand (read-only fact-finding; nothing run, nothing changed; user's decision of 24 Dec ~05:45Z,
B1C_PREREG.md "Recording processes and the 40-pair comparison", item 2). Sources: stored rows, launch scripts
(`~/proviso-logs/bin/*.sh` on the PC, `research/v2/cloud/*.sh` on the cloud), resume.log / b1.log / b1b.log, notes.

How the count is set: `pipeline.WORKERS` = `PROVISO_WORKERS`, unset `os.cpu_count() - 1` (pipeline.py:96; the CPU set
is not looked at). b1.py records each pair's map with `WORKERS // B1_PAIR_WORKERS` processes (b1.py:879) and, from
2026-12-03, writes that number to the row (`mem.record_processes`, b1.py:883). valuerts_only.py passes
`PROVISO_WORKERS` itself (valuerts_only.py:372/403/430). b1b.py and b3.py record with `WORKERS` (b1.covmap_at with no
count, b1b.py:283, b3.py:551). "No binding" below means: no taskset/AllowedCPUs in the unit or script, so all 12 CPUs of
the PC's WSL (CPU weight and quota are not a CPU set and are not listed).

Only the recordings whose maps the stored ValueRTS rows use are listed. The v2.6.0 / v2.6.2 rows (Track E, v26_rerun.py,
v262_rerun.py) redo the selection on these stored maps: no recording (their docstrings). The original B1 rows of
sqlglot-seaborn and sympy (`rows.w*.jsonl`, v2.3.2, 3 workers x 4) are superseded for ValueRTS by the redo maps below.

## B1 (PC, 12 CPUs)

| Project | Processes | CPU set (CPUs) | Rows | Source |
|---|---|---|---|---|
| sqlglot, pygments, loguru, pvlib | 4 | no binding (12); side slice | 52, 52, 50, 50 | v2.5 redo maps (MAP_SOURCE_V251.md; rows `record_s` = "map from valuerts-v2.5"); vo_queue.sh `run side-vo-$p ... "PROVISO_WORKERS=4"`, 2026-11-30 (resume.log "vo_queue: side-vo-<p> ... exit 0") |
| pylint | 4 | no binding (12); side slice | 50 (43 v2.5 map, 7 v2.5.1 map) | 43: vo_queue.sh as above; 7: lane251b.sh:159 `PROVISO_WORKERS=4`, recorded 2026-12-01 17:47-18:00Z (row `map_reused.recorded`; re-scored later by sqla_side2.sh, no recording) |
| datasette | 4 | no binding (12); side slice | 52 (25 v2.5 map, 17 + 10 v2.5.1) | 25: vo_queue.sh; 17: vo251_queue.sh:66 `PROVISO_WORKERS=4` (2026-12-01 00:44-06:54Z); 10: shm_rerec.sh `PROVISO_WORKERS=4` (12-01 09:11Z) |
| seaborn | 4 | no binding (12); side slice | 50 | lane251b.sh:167 / vo251_all.sh:123 `PROVISO_WORKERS=4`; resume.log 2026-12-01 22:22Z |
| sympy | 12 | no binding (12); main slice, CPUQuota 1200% | 50 | b1v251_queue.sh (unit vo-sympy-main, `-E PROVISO_WORKERS=12`), 2026-12-15 13:12Z to 12-16 03:07Z (resume.log) |
| sphinx | 4 | no binding (12) | 50: 22 b1.py, 28 re-recorded | 22: b1.log "B1 sphinx N=50 workers=3" 2026-12-01 04:59Z, b1run_v25.sh `PROVISO_WORKERS=12`, 12 // 3 = 4 (no row field); 28: shm_rerec.sh `PROVISO_WORKERS=4` (row `rerecorded`, 12-01 10:42Z) |
| dask | 4 | no binding (12) | 50 (47 + 3) | 47: b1.log "B1 dask N=50 workers=3" 2026-12-01 10:13Z, 12 // 3 = 4 (no row field); 3: row `mem.record_processes` = 4, rerun 2026-12-10 21:33Z (after_sqla4.sh:206, no taskset; ENV_NOTES.md "3 workers, 12 recording processes, 4 per map, not bound") |
| xarray | 4 | CPU 9 (1) | 50 | row `mem.record_processes` = 4 (50/50); row `timing_note_beside` "1 worker on CPU 9 (4 recording processes)" on all 50 (beside.sh/beside2.sh/beside3.sh `taskset -c 9 ... PW_xarray=4`) |
| sqlalchemy | 4 | 0-5 (6) for ranks 2-51; no binding (12) for ranks 0-1 | 52 | row `mem.record_processes` = 4 (52/52); RESTART_PLAN.md; sqla_lane.sh / resume_all.sh `taskset -c 0-5 ... PW_sqlalchemy=4`; resume.log 2026-12-03 06:06:09Z "beside: sqlalchemy bound to CPUs 0-5 from its pair rank 2 on" (rank 2 bound during its pair) |

## B1b (PC)

ValueRTS rows: `b1b/valuerts-v2.5.1/rows.jsonl` (270, six repositories) and B1b sympy in `b1b/rows.w*.jsonl` (25, format
2.5.1). Recording time from the row's `valuerts_only.at` / map's `recorded`. sidebind.sh pinned side-slice processes
to CPUs 6-8 from 2026-12-03 05:11Z until `sqla.done` (2026-12-10 18:41Z).

| Repository | Processes | CPU set (CPUs) | Rows | Source |
|---|---|---|---|---|
| seaborn | 4 | no binding (12) | 21 | row `timing_unusable` "side slice (nice 19, CPU weight 1)"; b1b_redo_resume.sh:13 `PROVISO_WORKERS=4`; recorded 12-02 or 12-03 before 05:11Z |
| flask | 4 | no binding (12) | 10 (1 re-scored on its 12-02 map) | as seaborn |
| xarray | 4 | no binding (12) | 107 | as seaborn |
| pylint | 4 | no binding (12) | 40 (all re-scored on their 12-02 maps by sqla_side.sh, `--map-from v2.5.1`, no recording) | map `recorded` 2026-12-02 16:47-17:42Z, b1b_redo_resume.sh `PROVISO_WORKERS=4` |
| pytest | 4 (6 rows); 1 (1 row) | no binding (12) | 7 | 6: b1b_redo_resume.sh `PROVISO_WORKERS=4`, recorded 12-11 (after sqla.done); 1: sqla_side.sh `PROVISO_WORKERS=1`, CPUQuota 100%, 12-03 before 05:11Z |
| sphinx | 4 (28 rows); 1 (57 rows) | 28: no binding (12); 57: 6-8 (3) | 85 | 28: as seaborn; 57: lane2.sh `PROVISO_WORKERS=1`, CPUQuota 100%, row note "lane 2 (1 CPU, ..., 1 recording process)", recorded 12-03 inside the sidebind window |
| sympy | 4 per map (3 workers, 12 at once) | no binding (12); main slice (capped.sh) | 25 | b1b.log "== B1b v2.5.1 sympy__sympy ... workers=3 PROVISO_WORKERS=4" (12-15, 12-16 06:14Z slot_1216.sh, 12-18 09:46Z b1b_freeze_rerun.sh); no row field |

## B3 (PC)

Every case: b3_unit.sh `-E PROVISO_WORKERS=${PROVISO_WORKERS:-4}`, `taskset -c $CPUS` (CPUs from `overnight/b3.cpus.<unit>`),
CPUQuota 200%. No launcher in `~/proviso-logs/bin` or `lanes/` sets PROVISO_WORKERS for B3, so 4 is the default
taken; the rows have no count field. CPU set from each row's `timing_note_beside` ("1 worker on CPUs ..."). The map is
recorded per instance (b3.py:551, b1.covmap_at reuses a map of the same commit), so the CPU set of the instance's first
case (`first_case_of_instance`) is the recording's; counts below are those cases (444 ok rows; 5 not-runnable/error rows
have no note).

| Repository | Processes | CPU set of the recording case (instances) | Rows |
|---|---|---|---|
| flask | 4 | 3,6 (4); 3,7 (2) | 9 |
| pylint | 4 | 2,4 (2); 3,6 (9); 3,7 (2) | 29 with a note (28 ok, 1 error) |
| pytest | 4 | 3,6 (4); 3,7 (2) | 10 |
| seaborn | 4 | 2,4 (2); 3,6 (9); 3,7 (2) | 31 |
| sphinx | 4 | 10,11 (25); 2,4 (8); 3,6 (10); 3,7 (3); 9 (12) | 130 |
| sympy | 4 | 10,11 (21); 6,7 (21); 9 (20) | 140 |
| xarray | 4 | 10,11 (9); 2,4 (8); 3,6 (9); 3,7 (3); 9 (5) | 95 |

## Held-out (PC)

heldout_lane.sh `taskset -c $CORES`, `CORES=6,7,8,10,11`, `PROVISO_WORKERS = 4 x workers`, `B1_PAIR_WORKERS = workers`.
Row fields `mem.record_processes` and `lane_workers.recording_processes_per_map` = 4 on every row; timing note names
the CPUs.

| Project | Processes per map | Workers (maps at once) | CPU set (CPUs) | Rows |
|---|---|---|---|---|
| boto3 | 4 | 1 (28 rows), 2 (22 rows) | 6,7,8,10,11 (5) | 50 |
| fsspec | 4 | 3 | 6,7,8,10,11 (5) | 50 |
| networkx | 4 | 1 (no `lane_workers`; note "1 worker ... 4 recording processes") | 6,7,8,10,11 (5) | 50 |
| packaging, s3transfer, urllib3 | 4 | 3 | 6,7,8,10,11 (5) | 50 each |

## Track F (timing block, PC, 19-21 December 2026)

One ValueRTS recording per project and block; 4 processes on every successful one (23 of 23, all 18 projects). Source:
`results/trackf/recordings.jsonl`, rows with `version` "v2.5.1" (recorder the same at v2.6.0), field `result.processes`;
set by `RECORD_PROCS = 4` (trackf.py:116). The rows have no CPU-set field.

| Projects | Processes | Successful recordings |
|---|---|---|
| B1: dask, loguru, pvlib, pylint, seaborn, sphinx, sqlalchemy, sqlglot, sympy, xarray | 4 | 1 each (pvlib: one more failed, rc 1, no count) |
| B1: pygments | 4 | 2 |
| B1: datasette | 4 | 4 |
| Held-out: fsspec, networkx, packaging, s3transfer, urllib3 | 4 | 1 each |
| Held-out: boto3 | 4 | 2 |

sympy differs between the two: its B1 benchmark maps were recorded with 12 processes (B1 table above), its Track F
recording with 4.

## B1c (cloud: 32 logical CPUs; PC: 12)

### Final counts per project (added 2026-12-27)

Each pair's latest row in `results/b1c/<project>/tools.jsonl`, field `mem.record_processes`; all of these rows are from
the cloud.

| Project | Pairs | At 31 | At 11 |
|---|---|---|---|
| dask | 58 | 0 | 58 |
| datasette | 55 | 8 | 47 |
| loguru | 57 | 53 | 4 |
| pvlib | 55 | 55 | 0 |
| pygments | 57 | 57 | 0 |
| pylint | 52 | 0 | 52 |
| seaborn | 51 | 51 | 0 |
| sphinx | 51 | 37 | 14 |
| sqlalchemy | 56 | 0 | 56 |
| sqlglot | 57 | 57 | 0 |
| sympy | 52 | 0 | 52 |
| xarray | 56 | 44 | 12 |
| **All** | **657** | **362** | **295** |

The text below on rows, standing rows and what is not established is as of 24 December ~05:50Z, except the pylint and
sympy lines of the step-4 table. Which row scoring reads was declared later that day (B1C_PREREG.md, "Which B1c row
scoring reads").

### Rows and CPU sets

Row fields: `mem.record_processes` (b1.py:883), `cpu_set` / `cpu_set_end` (affinity at the pair's start and end,
b1c_tools.py:179/193; `cpu_max` "1200000/100000" = a 12-CPU quota, "max" none), `workers` (= PROVISO_WORKERS, written
from 24 Dec). Standing = not in `tools_superseded.jsonl` and ValueRTS not in a `tools_pertool.jsonl` entry's
`superseded_tools`. 31 = PROVISO_WORKERS unset (os.cpu_count() - 1); 11 = PROVISO_WORKERS=11 (cloud/b1ct_sched.py
launch() from 23 Dec ~11:50Z; cloud/sqlrerun.sh, vrlane.sh, cmp40lane.sh, tmcglane.sh). No row in a group differs
in count; CPU sets differ where listed. `cpu_set_changed` is true on 4 rows (loguru, pvlib, xarray rank 0 of the
first pairs) with the same CPUs at start and end.

Step 4 (`tools.jsonl`), standing ValueRTS rows (ranks in brackets where a rank has two standing rows):

| Project | First round: processes, CPU set (rows) | Reruns: processes, CPU set (rows) | Superseded ValueRTS rows |
|---|---|---|---|
| datasette | 31: 8-15,24-31 (4); 6,8-15,22,24-31 (3); 0,8-16,24-31 (1); 3-15,19-31 (1); 4-15,20-31 (1); 16-26 CPUs [10 rows, 9 ranks] | 11: 20-23,28-31 (8 CPUs) (47) | 68 at 31 |
| loguru | 31: 8-15,24-31 (51); 4-15,20-31 (3) [54 rows, 53 ranks] | 11: 20-23,28-31 (4) | 4 at 31 |
| pvlib | 31: 8-15,24-31 (53); 4-15,20-31 (3) [56 rows, 55 ranks] | none | 0 |
| pygments | 31: 8-15,24-31 (55); 4-15,20-31 (4) [59 rows, 57 ranks] | none | 0 |
| pylint | 31: none standing (updated 2026-12-27) | 11: 20-23,28-31 (42); 20-23,30-31 (4); 20-23,28-29 (4); 20-23,28,30-31 (2) | 53 at 31 (52 pairs; rank 0 has two) |
| seaborn | 31: 8-15,24-31 (48); 4-15,20-31 (2); 3-15,19-31 (1); 6-15,22-31 (1) [52 rows, 51 ranks] | none | 0 |
| sphinx | 31: 8-15,24-31 (36); 4-15,20-31 (1) | 11: 20-23,28-31 (14) | 14 at 31 |
| sqlalchemy | none standing | 11: 30-31 (2 CPUs) (56) | 56 at 31, each on 2 CPUs (n,n+16 for n = 0-7) |
| sqlglot | 31: 8-15,24-31 (55); 4-15,20-31 (2), quota 12 CPUs | none | 0 |
| xarray | 31: one CPU each, CPU 0-7 (46 rows, 44 ranks) | 11: CPU 28 (6), CPU 29 (6) | 12 at 31 (one CPU each) |
| dask | 31 (cloud, 23 Dec 11:29-11:30Z): none standing | 11 (cloud): 0-7,16-19 (37); 8-15,24-27 (21), quota 12 CPUs | 4 at 31 (cloud), 9 at 11 (cloud), 11 at 11 on the PC (0-11) |
| sympy | 31 (cloud, 23 Dec 11:29-11:30Z): none standing (updated 2026-12-27) | 11 (cloud): 0-7,16-19 (27); 8-15,24-27 (25) | 4 at 31 (cloud), 9 at 11 on the PC (0-11) |

Ranks with two standing step-4 rows (same commit; not marked superseded): datasette ranks 0 (31 and a later 11 row)
and 1 (two 31 rows); loguru, pvlib, pylint, seaborn rank 0; pygments ranks 0, 1; xarray ranks 0, 1 (two 31 rows each,
the first from 22 Dec ~12:35Z). Which of the two the scoring reads is not established here.

Other rounds:

| Round (file) | Recording | Processes, CPU set (rows) |
|---|---|---|
| cmp40 (`tools-cmp40.jsonl`, 24 Dec 05:02-05:22Z so far) | yes, recorded again (B1C_RECORD_AGAIN=1, b1c_tools.py:61) | 11, one CPU: datasette 28, 29, 29, 22 (4 ok, 1 error), loguru 28 x3, 29 (4), pvlib 28 (1) |
| tmcg (`tools-tmcg.jsonl`, testmon only) | no: the step-4 map is copied and reused (b1c_tools.py:54-57); the row's `record_processes` 11 is the run's setting, not a recording | setting 11; datasette CPU 22 (29), 23 (28); loguru CPU 21 (1) |
| nrek (`tools-nrek.jsonl`, NameRTS/EkstaP) | no (as tmcg; "its entries in these rows are a by-product and are not scored") | setting 31 (datasette 21 rows, 8-15,24-31) or 11 (all other rows, 20-23,28-31 / 20-23,28-29 / smaller subsets) |

## Not established

- B1 sphinx (22 rows) and dask (47 rows): the per-map count 4 comes from b1.log's "workers=3", b1run_v25.sh's
  `PROVISO_WORKERS=12` and b1.py:879; these rows predate `mem.record_processes`.
- B1 v2.5 redo maps (sqlglot, pygments, loguru, pvlib, pylint 43, datasette 25) and all valuerts_only recordings: the
  count is from the launch scripts only; valuerts_only rows carry no count field.
- B1 sqlalchemy rank 2: bound to 0-5 at 06:06:09Z while its pair was running; whether its recording had started
  before that is not in the row.
- B1b sympy and all B3 rows: no count field; 4 is the launcher's value (B3: its default, with no caller found that sets
  another).
- PC side-slice CPU quota at the time of each side recording: not recorded (only the scripts' CPUQuota where set).
- B1c: which of two standing step-4 rows of the same rank the scoring uses (list above).
- B1c xarray: 46 standing first-round rows (44 ranks) were recorded with 31 processes on one CPU; only 12 ranks were
  rerun at 11. This differs from the 24 Dec amendment's wording "B1c's sqlalchemy and xarray recordings stay as they
  are, at 11 recording processes", which holds for sqlalchemy (56 of 56 at 11) only.
