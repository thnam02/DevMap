# Harness notes

Changes to how the lanes ran, and the time they cost, for the timing reports to state. Times UTC.

## 2026-12-11: the quiet window's TOOL_COST step held by the window's own side.hold

**What happened.** The quiet-machine window (after_sqla4.sh step 5) opened at 00:42:31Z. Its first step, main-slice
TOOL_COST (`toolcost_main.sh`), started unit `toolcost-sqlalchemy` at 00:50:01Z. `tool_cost.py` calls `sidegate.gate()`
before each step, and the unit did not carry `SIDE_HOLD_EXEMPT=1`, so the window's own `side.hold` held it before its
first step (inflight state "waiting"). Nothing was measured. The machine stood idle, with B3 paused and the side lanes held.

**Change (user, 2026-12-11).** `-E SIDE_HOLD_EXEMPT=1` on the tool-cost unit only (lanes/toolcost_main.sh, commit
3df6e03; the copy as it ran is c1257ff). `side.hold` kept holding every side lane (b4apop, B1 sqlalchemy's tool rerun,
NameRTS's isolation runs) for the whole window; `side.pause` (the memory guard) still applies to the tool-cost unit.
The window's other step, the end-to-end timing (`e2e_main.sh`, `end_to_end.py`), does not call the side gate and
needed no exemption.

**Restart (lanes/tcfix_run.sh, commit b4ee549; its log is ~/proviso-logs/bin/resume.log).**

| Time | Event |
|---|---|
| 00:50:01Z | `toolcost-sqlalchemy` held at its first gate; nothing measured |
| 03:30:41Z | the old launcher (`toolcost_main.sh`) and its unit stopped; `after_sqla4.sh` sent SIGSTOP |
| 03:30:42Z | the SIGSTOP did not hold (tmux continues a stopped pane process): `after_sqla4.sh` logged "TOOL_COST main exit 143 (0 not done)" (the stopped launcher), touched `toolcost_main.done` and started the end-to-end timing |
| 03:30:42-03:30:49Z | end-to-end: pvlib, pygments and loguru pairs recorded errors in seconds (their coverage maps are gone) |
| 03:30:51-08:25:07Z | end-to-end: datasette's 3 pairs measured, alone on the main slice inside the window (main.window, b3.pause, side.hold in place) |
| 03:34:24Z | `e2e_main.sh` stopped (SIGSTOP) so it started no project after datasette; `after_sqla4.sh` frozen in scope `tcfix-hold-aftersqla4` so it could not close the window |
| 08:25:10Z | `e2e_main.sh` ended at datasette's project boundary (no pair cut); its main_overlap.json entry closed at that time; `toolcost_main.done` moved aside (`toolcost_main.done.20261211T0330Z-launcher-killed`); the stale `toolcost/sqlalchemy.json` (status running, no steps) kept in overnight/toolcost-stale/ |
| 08:26:10Z | quiet check passed: no unit used 2 s of CPU in 60 s (overnight/tcfix.quietcheck.before-toolcost.txt) |
| 08:26:12Z | the fixed TOOL_COST starts (sqlalchemy done 09:50:57Z) |

**Idle time.** The TOOL_COST step started 7 h 36 min 11 s late (00:50:01Z to 08:26:12Z). In the first 2 h 40 min 41 s
(00:50:01Z to 03:30:42Z) the window measured nothing; from 03:30:42Z to 08:25:10Z it ran the end-to-end timing
(datasette's 3 pairs), so for those pairs the window's order was reversed (end-to-end before TOOL_COST). TOOL_COST
measures memory only, so the order does not change its numbers. B3 was paused for the whole window (from 00:42Z).

**Datasette's end-to-end pairs.** Its 3 pairs stay valid measurements. In `results/end_to_end_gap.json` each one carries
a `window` field that names this window and its measuring times (commit c81218b8; that commit also first records the 3
pairs, because e2e_main.sh was stopped before its own commit for datasette).

## 2026-12-11: the end-to-end timing deferred to a second quiet window (user decision)

The end-to-end timing does not run in this window. It waits for a second quiet window after B3 sympy ends. That window
covers the projects not measured here: pvlib, pygments, loguru and pylint, and the rest of the list (sqlglot, seaborn,
sphinx, xarray, dask, sqlalchemy). The 13 Dec 00:00Z "latest" date in overnight/quiet_window.at was a schedule, not a
rule. **Reasons:** pvlib, pygments, loguru and pylint have no coverage map left (their pairs recorded errors in
seconds); datasette's 3 pairs took 4.9 h, against 6-7 h planned for all of them; and the 18 Dec 00:00Z sympy cut-off
takes priority over the end-to-end timing. `overnight/tcfix.e2e.hold` keeps tcfix_run.sh from running it.

## 2026-12-11: the quiet window closed after dask's TOOL_COST (user decision)

**TOOL_COST in this window.** On the quiet machine it covers sqlalchemy (08:26:12-09:50:57Z), xarray (09:50:59-10:07:59Z)
and dask (10:08:02-11:12:49Z). xarray has no NameRTS memory number: NameRTS's set-up step (`nr_init`) failed there
(rc 1); its other steps ran. sympy, datasette and sqlglot are deferred to the second quiet window, with the end-to-end
timing.

**Idle time.** dask's unit ended at 11:12:49Z. More than about 2 h of TOOL_COST was left (sympy, datasette, sqlglot), so
`toolcost_main.sh` was stopped (SIGSTOP, 10:12:06Z) at that project boundary, to wait for the user. The machine was
idle from 11:12:49Z until the window closed at 14:21:44Z (3 h 8 min 55 s), waiting for that decision. B3 stayed paused.

**Close (times 11 Dec).**

| Time | Event |
|---|---|
| 14:21:15Z | tcfix_run.sh and the stopped `toolcost_main.sh` ended (SIGKILL) at the boundary after dask; sympy's unit never started |
| 14:21:16-14:21:40Z | dask's outputs committed by hand, as the script would have: `tool_cost.py write`, then `toolcost/dask.json` (9d66e87b) and `TOOL_COST.md` (ec2c973e), each on its own; pushed |
| 14:21:43Z | `after_sqla4.sh` thawed (scope `tcfix-hold-aftersqla4`); it logged its old end-to-end child's exit (137, killed at 08:25:10Z) |
| 14:21:44Z | window_close: `main.window` and `b3.pause` removed, frozen units thawed (mc-sqlalchemy, side-vo-v251-b1b, sqlarerun); `quiet.done` touched |
| 14:21:45Z | `side.hold` removed (window_close runs with RELEASE=0 in this step); the side lanes go on |
| 14:21:56Z | B3 worker 0 starts its next case (sympy-21596, nfactorial); worker 1 starts an instance set-up at 14:23:26Z (sympy-24909) |

Nothing runs the end-to-end timing now: `quiet.done` exists, so `after_sqla4.sh` and a restarted queue skip the window's
step 5 (TOOL_COST and end-to-end); tcfix_run.sh has ended; `heldout_b1.sh` (which also calls `e2e_main.sh`) is not
running and the held-out lane is done. `toolcost_main.done` stays absent; the second window starts the deferred work by
hand, after the user approves its plan.

**tcfix_run.sh's log path.** It wrote its log to ~/proviso-logs/bin/resume.log (`L=$B/resume.log`, with B the bin
directory), not ~/proviso-logs/resume.log. Fixed after it ended (lanes/tcfix_run.sh, own commit); its lines stay in
bin/resume.log.

## Deferrals under the standing instruction (user, 2026-12-11)

For the rest of the sympy run, when a choice is between starting or continuing a timing or cost measurement and letting
B3 sympy run, B3 sympy goes first and the measurement is deferred to the second quiet window. Each deferral is recorded
here and reported to the user afterwards. The instruction does not cover changes to src, environments, the fixed order,
scoring or any rule.

| Time | Measurement | Deferred because |
|---|---|---|
| 2026-12-11 18:13:55Z | NameRTS's isolation measurement (nriso_main.sh): the rest of step 1 (dask n=1 ran to its end; dask n=2-8, xarray, datasette, pygments, sqlglot, sqlalchemy), then its pilot and dask's keyword rerun | nrisom-sympy-2 (16 GB cap, 17:50-17:58Z) took MemAvailable to 6,137 MB beside B3's three workers and the 6 GB guard paused worker 2 at 17:57:34Z (lifted 18:01:30Z). Held by nriso_defer.sh at its own gate (main_rerun.lock), nothing killed; released when the second window opens, then it waits for the window by its gate |

## 2026-12-11: correction, the four projects' v2.5.1 coverage maps were never recorded

The section above says pvlib, pygments, loguru and pylint "have no coverage map left". That is wrong: nothing was
removed. Their v2.5.1 redo rows (and sqlglot's) took the map from the v2.5 redo (`valuerts_only.py ... --map-from v2.5`,
from vo251_all.sh and lane251.sh, 1-3 Dec; `valuerts_only.record_s` = "map from valuerts-v2.5" in pvlib 50/50, pygments
52/52, loguru 50/50, sqlglot 52/52, pylint 43/50). With `--map-from` nothing is written to `valuerts-v2.5.1/`, which holds
only S_/F_selections.json; the v2.5 maps are still in `valuerts-v2.5/covmap.json`. end_to_end.py reads only the v2.5.1
path, so sqlglot would fail the same way. The recorder is the same in v2.5 and v2.5.1 (`git diff proviso-v2.5
proviso-v2.5.1 -- src` changes only src/dc_engine/impact.py).

Also found (read-only, 11 Dec): e2e_main.sh gives each unit `TMPDIR=/tmp/...` (the root ext4 disk), where B1 ran datasette
with `TMPDIR=/dev/shm/...` (tmpfs) for its per-test SQLite databases. Datasette's 3 end-to-end pairs ran their universe at
1,704-1,995 s against B1's ~285 s base and 139 s universe for the same pairs; tool_cost.py's /tmp folder shows the same
on the side lane (plain run at the 1,800 s timeout).

## 2026-12-11: harness changes for the second quiet window (user approval, 11 Dec)

Each change has its own commit, made before the window opens.

| Commit | File | Change |
|---|---|---|
| 5dc76fa6 | end_to_end.py | entries marked `not_used` stay in end_to_end_gap.json and are left out of every number |
| 42e441cf | tool_cost.py | datasette's temporary files on tmpfs (/dev/shm) on the main slice, as B1 ran it |
| d4a2dc9e | maps_v251.py (new) | records the v2.5.1 map of each end-to-end pair (3 per project) for pvlib, pygments, loguru, sqlglot and pylint, then compares ValueRTS's and traditional's selection in S and F with the stored v2.5.1 ones; any difference keeps the map as `covmap.v251-differs.json` and stops that project before the end-to-end step |
| bf15d59a | lanes/e2e_main.sh | datasette's temporary files on tmpfs, xarray on one CPU (taskset -c 11), project list from E2E_PROJECTS |
| 684c3420 | lanes/toolcost_main.sh | xarray on one CPU, project list from TC_LIST, the worktree gets this tool_cost.py |
| 35f6a2ad | lanes/nriso_defer.sh (new) | holds NameRTS's isolation measurement at its gate (main_rerun.lock) until the second window (see deferrals) |
| 4ca5ccf7 | lanes/second_window.sh (new) | the window itself (below) |

Results files marked:
- **50faddff** `end_to_end_gap.json`: datasette's first 3 pairs are kept under `<key>@20261211-tmp-on-disk` and marked `not_used`. The reason is that the temporary files were on the root disk, not tmpfs as in B1. The pairs are measured again in the window.
- **2727284e** `toolcost/xarray.json`: `note_plain_crash`. The plain step crashed (SIGSEGV, 0 tests) although it is marked ok, NameRTS's set-up failed (rc 1), and the unit was not bound to one CPU.

**second_window.sh**, armed 18:18:08Z in tmux secondwin:
- From arming, after_sqla4.sh is frozen in scope tcfix-hold-aftersqla4 (its step 6 starts B1b sympy). It is thawed when the window closes.
- Order once tmux b3, b3-w1 and b3-w2 are all gone:
  1. Open the window: main.window, b3.pause and side.hold; side units frozen once idle; nriso.defer removed only after main.window exists.
  2. Quiet check.
  3. Maps with the selection check.
  4. TOOL_COST: sqlglot, sympy, datasette, then xarray again on one CPU. The 11 Dec file is kept as `xarray.multicpu-crashed.json`.
  5. End-to-end, smallest first: pygments, pvlib, loguru, sqlglot, datasette, sphinx, pylint, seaborn, xarray, sqlalchemy, dask. A project stopped at step 3 is left out.
  6. Close.
- Each step is logged to overnight.log and overnight/second_window.json.

## 2026-12-11: time limits on the monotonic clock (read-only finding; nothing corrected)

The 1,800 s and 3,600 s suite limits, and every `subprocess.run(timeout=...)` limit, are on the monotonic clock.
WSL's monotonic clock (tsc) ran 0-8.6% fast against the NTP-disciplined wall clock, so the limits were about 0 to 8%
shorter in real time. Four of the five B3 sympy suite timeouts ran 3,330-3,390 real seconds. By the user's decision
(11 Dec), the limits and the clock source stay as they are for the rest of B3 sympy, B1b sympy and the second window;
no environment or rule change.

Backward wall-clock steps by day:

| Day | Steps | Total | Largest |
|---|---|---|---|
| 9 Dec (from 03:44Z) | 478 | −338 s | −2.1 s |
| 10 Dec | 2,697 | −4,155 s | −3.6 s |
| 11 Dec (to 18:12Z) | 694 | −1,169 s | −3.6 s |

There was one forward step of +0.74 s. The system journal starts on 9 Dec 03:44Z. The syslog shows corrections every
hour from 27 Nov but cannot give their sizes, and has a gap from 3 Dec 17:31Z to 5 Dec 04:50Z.

Details: results/CLOCK_LIMITS.md. From the second window on, durations are written on both clocks. Commits a0d7970d
(end_to_end.py), fd91cb60 (plug/e2e_phases.py), 66f282be (tool_cost.py) and 464af803 (maps_v251.py) add `*_mono_s`
fields beside the unchanged wall fields. b1.py and pipeline.py are untouched.

## 2026-12-11: MISS_CAUSES for sqlalchemy before the v2.5.1 ablation (user decision)

This changes the 1 Dec order for this job only.
- mc_bypass.sh (a1443540, tmux mcbypass) moved overnight/abl251.pending aside at 18:46:11Z, while the mc-sqlalchemy
  unit(s) run. The ablation lane left that flag at 3 Dec 07:28Z and has not run since.
- The flag is put back when any other MISS_CAUSES unit starts, or after 10 min with no mc-sqlalchemy unit. Every other
  side job still yields to the ablation.
- The ablation itself (xarray 50, sqlalchemy 52 and dask 1 pairs left) waits for the user. The intent is that it runs
  after B3 sympy.

## 2026-12-11/12: drive C: low; the queues after B3 sympy (user decisions, 11 Dec)

**Drive C:.** WSL's virtual disk (ext4.vhdx) lives on drive C:.
- At 23:53Z C: had 2.5 GB free, and the virtual disk had grown from 339.4 to 344.7 GB since about 18:50Z.
- The user is freeing space on the Windows side (target 40 GB or more). Until they confirm: the B4a download is held,
  and nothing that writes more than about 1 GB starts.
- cdisk_watch.sh (78a0d330, tmux cdiskwatch) reads C: every 5 min:
  - under 6 GB: alert;
  - under 4 GB: side.hold, plus b3.pause between cases;
  - under 2 GB: other running units frozen, never killed;
  - under 1 GB: B3's units frozen too.
  It made side.hold and b3.pause at 23:53:55Z (2.52 GB free). Nothing is deleted; no WSL shutdown, no compaction.
- second_window.sh (5a1a5de2, re-armed 23:55:32Z while still waiting for B3; after_sqla4 stayed frozen) now waits
  for 20 GB free on C: before opening, or for the user's go. It keeps cdisk_watch.sh's holds and touches
  second_window.closed.

**MISS_CAUSES for sqlalchemy above the 2 GB side limit, once.**
- It was killed at 2G on 11 Dec 18:48:44Z (2.09 GB) while loading a pair's ~800 MB coverage map.
- It waits until B3 sympy has ended, then runs once with MemoryMax 6G at side priority under the memory guard. That
  is above the 2 GB side limit for this one job, because it loads an 800 MB map.
- after_window_side.sh (8ad802e9, tmux afterwin) runs it after the second window. abl251.pending is moved aside for
  it and put back. miss_causes_run.sh's own 2G mc-sqlalchemy unit is frozen meanwhile and thawed after; when the
  flag is finally removed, that unit will be killed at 2G again before writing anything.

**v2.5.1 ablation.** xarray 50, sqlalchemy 52 and dask 1 pairs are left. It waits for B3 sympy to end, then runs in
after_window_side.sh with lane251b.sh's settings plus CPUQuota 100% and no swap.

**Sqlalchemy option (b).** NameRTS and EkstaP, ranks 0-14, one process at a time with the rule on.
- b1_tool_rerun.py (0d37c180): mode "one process" when the pool is 1, and RERUN_TIMING_NOTE kept with each entry.
- sqla_rerun1p.sh (40009a9d, tmux sqlarerun1p) starts after the second window closes, beside B1b sympy, under
  MemoryMax 7G with no swap. The 11 Dec main process reached 4.18 GB, and one-process set-up peaks at 1.44 GB, about
  5.7 GB in all.
- A killed run is not a result and is run again, up to 4 times. Rows are rewritten only when all 15 pairs have both
  tools. The new values are in tools_rerun.<tool>.init_s; the row-level namerts_init_s and ekstap_init_s keep the
  as-is values.

## 2026-12-12: removed inside WSL (user-approved list), and NameRTS/EkstaP logs compressed

**Removed at about 00:06Z (user, 12 Dec), 5.40 GB.** First checked that no process had a file open in them or used
them as its working folder.

| Path | Bytes |
|---|---|
| ~/proviso-work/v2/heldout/boto3/tmp | 2,284,314,624 |
| ~/proviso-work/v2/heldout/setuptools/tmp | 769,400,832 |
| ~/proviso-work/v2/heldout/anyio/tmp | 67,592,192 |
| ~/proviso-work/v2/heldout/fsspec/tmp | 64,675,840 |
| ~/proviso-work/v2/heldout/botocore/tmp | 23,519,232 |
| ~/proviso-work/v2/heldout/aiobotocore/tmp | 11,522,048 |
| /tmp/proviso-tmp-vo-b1b | 652,582,912 |
| ~/.cache/puccinialin | 749,711,360 |
| ~/.cache/pip/http-v2 | 695,291,904 |
| ~/.cache/pylint | 172,486,656 |
| /tmp/pytest-of-thnam | 148,443,136 |
| ~/.pyxbld/temp.linux-x86_64-cpython-312 | 137,760,768 |
| /tmp/proviso-tmp-e2e-datasette | 24,489,984 |

The virtual disk is not sparse, so the files removed inside it return no space to C:. New writes inside WSL reuse
that space before the disk file has to grow.

**NameRTS/EkstaP logs compressed (user, 12 Dec).**
- **Readers** go through nrlog.py (883dcfe5). Each reader was adapted in its own commit: namerts_verify.py (4fa2060d),
  checks_1128.py (985fb31f), b1b_mark_rows.py (6afac45d), namerts_rerun.py (f0a0c9d7), tool_setup_audit.py
  (26f9ca2e), and tri_equiv.py (6dcaf080, 6afd3ac5; it decompresses one log at a time to a temp copy, because it
  runs b1.py's own function on the file).
- b1.py, b3.py and pipeline.py are unchanged. They only read logs created during their own run, which are never old
  enough to be compressed.
- **Compressor:** nrlog_compress.py (3a9127d7), run by nrlog_sweep.sh (578d6054, tmux nrsweep) on the side slice at
  idle CPU and IO.
  - Each log is compressed with gzip -6, and the decompressed stream must have the same sha256 and size.
  - Both are recorded in results/nrlog_manifest.jsonl, fsynced, before the plain file is removed.
  - It skips any open file, and any log written in the last 2 h.
- **Groups, in order:**
  1. B1 pvlib, pygments, loguru, datasette, sqlglot, pylint, seaborn, sympy.
  2. The six held-out projects.
  3. B3's non-sympy repositories.
  4. B3 sympy instances whose every case has a row and that are not in progress. A log is matched to its instance by
     worker and time; when the match is unclear, the log is left.
- **Left out:**
  - B1 sqlalchemy: the option (b) rerun.
  - B1 sphinx, xarray and dask: their limit reruns are queued.
  - All of B1b: B1b sympy is queued.
  - Any unclear B3 sympy log.
- **After the first pass,** B3 sympy's newly finished instances are swept every 30 min.
- cdisk_watch.sh (97723ce4) never freezes nrlog-compress, which keeps 1.5 GB free on C: by itself.

## 2026-12-12 01:07Z: drive C: freed (user decision)

At the user's request (12 Dec), the VALORANT install folder C:\Riot Games\VALORANT\live (33.13 GB) was permanently
deleted from Windows. The game was not running. Riot Client and Vanguard stay installed.
- C: went from 1.17 GB to 34.30 GB free.
- At 01:10:20Z cdisk_watch.sh thawed mc-b1b-23, removed b3.pause and side.hold, and nrlog-compress went on.
- Before that, at 01:03:15Z, B3 worker 0 had stopped for good under B3's own rule: a sympy-24562 case went over its
  4 GB cap, with a kernel memory kill at 00:04:47Z, unrelated to the disk. Its claim on sympy-24562 is kept, so that
  instance's 2 remaining cases wait. Restarting worker 0 waits for the user.

## 2026-12-12 01:16Z: B3 worker 0 restarted; B4a draw and download started (user decisions)

- **Worker 0** was restarted by lanes/b3_w0_resume.sh (2bb874e1) under the usual unit, cap (10G, overnight/b3.memmax.sympy),
  CPUs, guards and deadline.
  - It runs sympy-24562's 2 remaining cases first (B3_ONLY): SWE-Exp_DeepSeek-V3, then mini-v1.0.0_gemini-2.5-pro. The
    gemini case was cut by the memory kill, has no row, and runs again from the start (b3.py attempt 2).
  - It then goes on in the fixed order (b3_run.sh 0).
  - The stop records are kept as b3.memkill.b3.20261212T010315Z and b3.stopped.20261212T010315Z. b3.py and the rule are
    unchanged.
- **The stop.** It was the sympy-phase rule (user, 2026-12-08): a kernel memory kill inside B3's own unit during a case
  stops that worker, with no retry, the cap not raised, and the claim kept. b3_run.sh then does not start the worker
  again while b3.memkill.b3 exists.
  - The kill was at 00:04:47Z, in the full run (ground truth) of the gemini case: python pid 11370, anon-rss
    8,616,180 kB.
  - The unit had been at its 10,240 MB cap since at least 00:03:05Z (memory.events max 6316, oom 1, oom_kill 1).
  - The machine had 15.9 GB of 24 GB in use, so this was the unit's own cap, not machine pressure.
  - The stop message says "4 GB cap"; the cap in force was 10G. The text is older than the cap file.
- **B4a.** b4a_pop.py match and fetch were committed at 91388851 before any session was read, with seed 20261213.
  lanes/b4a_pop_go.sh (2f8e6cfc) started at 01:20Z, after the compression pass passed 20 GB reusable (01:14:34Z).
  - It runs on the side slice: CPU 5, idle CPU and IO scheduling, MemoryMax 2G, at the side gate, pausing for
    main.window.
  - The draw is committed alone, before the download starts.
  - The download stops if over 20 GB (A6.2) or 10 GB, or after 4 h of downloading. It pauses while C: has under
    20 GB free.

## 2026-12-13: FINISH_CHECK_TIME regenerated after the second window, each figure's clock stated (user)

- **Asked:** after the second window closes, from stored data only, regenerate results/b3/FINISH_CHECK_TIME.md on the final B3 rows. Use wall-clock step times wherever a case stores them, and state each figure's clock. Where only pytest durations exist, keep the figure and mark it as up to 8% high. Keep the earlier file beside it.
- **What the rows store** (checked in the frozen B3 code ~/devmap-v251-b3: b3.py, b1.py and pipeline.py time only with `time.time()`):
  - wall clock (W): `selection_s`, `selection_cold_s`, `A.run_s`, `base_s`, `record_s`, `testmon_record_s`, `namerts_init_s`, `ekstap_init_s`, and the `steps` times;
  - pytest's own per-test durations, on the monotonic clock (‡): `test_s` for each tool's selected tests and for run-all;
  - shares within one run (R): `time_share`, `pct_time`.
- **No case stores a wall-clock time for the selected tests,** so every check figure is W + ‡ (traditional and run-all: ‡), marked up to 8% high. Run-all's definition is unchanged (the call-phase sum); the plain run's wall time (`A.run_s`, W) stays beside it.
- **Script first:**
  - finish_check_time.py c6a67f43 adds a Clock column or line to every table and stops if a per-tool `*_s` field has no stated clock.
  - A trial run into /tmp under the side rules succeeded on 13 Dec 12:41Z; its numbers were not read and were deleted.
- **Runner:** lanes/fct_after_window.sh 0a13f15e (tmux fctwait, log ~/proviso-logs/fct_after_window.log).
  1. Waits for overnight/second_window.closed and for no B3 session.
  2. Waits up to 3 h for the rows to be committed by their own lane; if they are not, it alerts and goes on.
  3. Commits the earlier file alone as FINISH_CHECK_TIME.2026-12-10.md, taken from its last commit.
  4. Runs the script under the side rules (CPU 5, idle CPU and IO, MemoryMax 2G).
  5. Commits FINISH_CHECK_TIME.md and then finish_check_time.json, one file per commit, and pushes. Alerts start with "FCT:".
- 2026-12-13, user: run-all stays pytest-timed (‡), on the same basis as the tools' test parts, with the plain run's wall time (W) beside it. The file's notes say why: the wall time includes start-up and collection, which the tools' figures leave out (finish_check_time.py 7c81c3d1).

## 2026-12-14: B3's collect-only check read a start-up error as "collected" (sympy); fix and reruns (user)

**The bug.** `b3.collect_text`, the causal rule's second attempt for file-level collection failures, ran pytest with sympy's `-p noslow` (from 2026-12-08) but without research/v2/plug on its path. pytest stopped at start-up with `ImportError: Error importing plugin "noslow"`, so every failing file was read as collected. Every such sympy case became status "harness", "collection failure transient twice", and was not counted.
- 15 rows are hit: the 14 reported first and sympy-22098 honeycomb.
- The suite timeouts are a separate path; no case is both.

**User's decision (14 Dec):**
- fix the bug after B3's last case;
- selftest the check;
- rerun the hit cases as ordinary B3 cases under every existing rule, with the old rows kept as superseded;
- everything finishes before 18 Dec 00:00Z;
- the second window is held until then. If the reruns and the window compete, B3 goes first.

**Hold.** At 2026-12-14 ~04:40Z second_window.sh, waiting in its B3 loop, was frozen (systemd freeze of its tmux scope, recorded in overnight/second_window.held_scope). The freeze was verified: the cgroup is frozen and the loop's sleep pid does not change. lanes/b3_collectfix.sh thaws it when the reruns are done.

**Job:** lanes/b3_collectfix.sh 8dae1c58, in tmux b3collectfix; log ~/proviso-logs/b3_collectfix.log; alerts start with "B3 COLLECTFIX:". It uses b3_collect_check.py 4fe1b821 and b3_collectfix.py d3676c45. In order:
1. Waits for b3.done.
2. Makes two b3.py commits, changing `collect_text` only: the plugin folder on its path, then a raise when pytest ends before collecting.
3. Runs the selftest with a gate: sympy-20801 MCTS-Refine-7B and sphinx-10451 opendevin, plus the fail-loud test.
4. Checks the fit: now + 14 h must be before the deadline.
5. Supersedes the hit rows.
6. Reruns them on workers 0, 1 and 2 with B3_ONLY.
7. Commits the rows, regenerates report.md, verifies every case has a new row, then thaws the second window.

**Estimate:** about 9 h with three workers at the stored times, 14 h at stored times + 60%. Each instance's set-up is about 1 h (plain run + map), since its tool set-ups are reused.

**Details:** results/b3/COLLECT_CHECK_FIX.md.

## 2026-12-14 (later): every noslow row, the two sphinx start-up rows, orderdep, miss_causes (user)

**User's decisions:**
- Every row that ended on the noslow plugin error is rerun (16 at 10:00Z: the 15 plus sympy-21379 SuperCoder2.0). The plan, selftest and estimate are approved.
- The two sphinx rows reverse the 2026-12-06 harness status for these two rows only, because its reason was wrong: the patch stops pytest at start-up, and the start-up test missed it.
  - sphinx-9602 mini-gemini-2.5-pro: SyntaxError.
  - sphinx-10757 sweagent-claude3.5: circular import.

**Sphinx fix:**
- b3.py's `collect_stage` also recognises a traceback by its `File "...", line N` frame lines when the 50 lines kept start below the header. This is a third b3.py commit, applied by lanes/b3_collectfix.sh (ce226cc9) after B3's last case.
- Selftest: collect_stage_check.py 15df4c19; result b9408cd5. Of 40 stored outputs, 2 change (the sphinx rows); the counted start-up case pytest-11143 codartai is the same.
- Worker 0 reruns the two rows first, as the non-sympy phase ran them (1,800 s, 4G), then joins the sympy reruns.

**orderdep.py (ff713946):** a file run alone that gives no outcomes now gets the verdict "error: no outcomes alone", not "passes alone". ORDER_DEPENDENT.md lists it under "Not decided". No stored record is affected, and no orderdep job was running.

**miss_causes.py (prepared, not applied):**
- The fix: the plugin folder on `_pytest`'s path, and a raise when pytest ends before collecting. It is in ~/proviso-logs/bin/collectfix/miss_causes.fix.py, with base sha in miss_causes.base.sha256.
- It is applied after the reruns. Then the 3 B1 sympy records (4a092029634b, 8fcd3ac17435, d5d4d8e4ddf2 in sympy/misscause) move to superseded and are regenerated, followed by MISS_CAUSES.md.
- B1b has no sympy rows yet, so miss_causes has not run on any B1b sympy row.
- miss_causes_run.sh's side turn yields to the v2.5.1 ablation (overnight/abl251.pending), so under the existing order the regeneration waits for the ablation.

**Estimate:**
- B3: 7 sympy cases left at 10:00Z; it ends about 14:00–17:00Z.
- Reruns, 3 workers: about 9 h at stored times, 14.2 h at stored times + 60%, including about 15 min for the two sphinx cases on worker 0.
- Done by about 15 Dec 08:00Z at the latest. The job's fit check is now + 15 h before 18 Dec 00:00Z.

## 2026-12-14: MISS_CAUSES within 2 GB no longer waits for the v2.5.1 ablation (change to the 1 Dec side order; user)

**The rule from 2026-12-14:** MISS_CAUSES jobs that fit the 2 GB side limit do not wait for the v2.5.1 ablation. The ablation keeps its own place after the second window. Everything else in the side order is unchanged:
- side priority;
- the 2 GB limit;
- the memory guard (sidegate);
- the second window's side.hold, and its freeze of idle side units.

On 11 Dec (mc_bypass.sh) this was done for sqlalchemy only; it is now general.

**How:** lanes/mc_side.sh (422e33e6), in tmux mcside, log resume.log.
- Every checkout's heldout_select._busy() (dev, v2.5, v2.5.1; the last two are frozen) makes a side turn wait while overnight/abl251.pending exists.
- The watcher moves that flag aside (abl251.pending.aside-for-mc) while an mc-* side unit with MemoryMax ≤ 2G is active and no other side unit is.
- It puts the flag back when any other side unit is active (the ablation's included), or when no mc-* unit has been active for 10 minutes.
- An mc-* unit above 2 GB (after_window_side.sh's 6G sqlalchemy run) handles the flag itself, as before.
- Only heldout_select's side turn reads the flag: miss_causes, plus the held-out walk and precheck, which are not running.

**Released:** mc-b1b-23 (miss_causes run b1b, v2.3) had waited since 2026-12-11 18:49Z at pytest-11148. The flag was moved aside at 12:21:41Z.
- It has 3 B1b rows left, none of them sympy: pytest-11148, 11178 and 8428. Their maps are about 65 MB; the 31 done rows had maps up to 99 MB under the same 2 GB unit, and the run peaked at 429 MB.
- Its rows were loaded at its start, with no B1b sympy row among them, so it cannot touch one.
- B1b sympy rows come from b1v251_queue.sh, in after_sqla4.sh. That job has been frozen by the second window since 11 Dec and stays frozen until the window closes, which is after the miss_causes fix.

**The 3 B1 sympy MISS_CAUSES records go before the ablation (user):** this is step 7 of lanes/b3_collectfix.sh (2a80cb22), after the B3 reruns are checked.
1. The miss_causes.py fix, one commit:
   - `_pytest` gets the plugin folder on its path;
   - it raises when pytest ends before collecting.

   The same change is copied into the v2.5 and v2.5.1 checkouts' copies of miss_causes.py (untracked harness copies there).
2. The 3 records (4a092029634b, 8fcd3ac17435, d5d4d8e4ddf2) move to ~/proviso-work/v2/sympy/misscause/superseded.jsonl, verbatim with a "superseded" key.
3. They are regenerated by unit mc-sympy, run as miss_causes_run.sh runs it (side slice, 2G).
4. MISS_CAUSES.md is written and committed.

The second window waits at most 45 min for this, then is thawed.

## 2026-12-15: B3 reruns done; MISS_CAUSES sympy over 2 GB

**B3 reruns:** all 18 have new rows, each ok and reproduced (05:02Z); report.md 5814c1dc; outcome in results/b3/COLLECT_CHECK_FIX.md 31799af8.
- B3 is now 443 ok, 0 harness, 374 reproduced (before: 425 / 18 / 356).
- The second window was released at 05:09:17Z.
- Before the reruns, the job's first run (2026-12-14 16:38Z) stopped at the selftest gate on two of its own bugs, with no row touched:
  - Fixes 2 and 3 went to a stray ~/proviso-dev/b3.py: a relative path after gc's cd. Since removed; step 1 now uses absolute paths and checks each commit (b217372d).
  - The selftest lacked b3's step timer and looked cases up under the run's limit (c9d60b5c, cf7541aa).
- The three b3.py commits are a39b3fbc, c8a67076 and 73b6cd53.

**MISS_CAUSES:** miss_causes.py fix 320d8374, also copied into the v2.5 and v2.5.1 checkouts. The 3 B1 sympy records were superseded.
- Unit mc-sympy, at the 2 GB side limit, wrote 4a092029634b, now a real ImportError in test_qs.py at the pair's changed state.
- It was then killed by the OOM killer at 2 GB (05:08:38Z) before 8fcd3ac17435 and d5d4d8e4ddf2.
- MISS_CAUSES.md 40db2e02 has 28 B1 pairs.
- Per the user's rule ("if it would need more than 2 GB, leave it waiting"), mc-sympy is listed in overnight/mc_side.over2g. mc_side.sh (cfc3bab3) does not release it, so miss_causes_run.sh's mc-sympy waits for the ablation as before. While it waits, the loop's later steps (B1b) wait behind it.

**Not yet decided by the user:** the 3 B1b pytest records written 2026-12-14 12:22Z (pytest-11148, 11178, 8428) stopped at start-up in miss_causes' own tree (`_pytest._version` missing; b1b.keep_generated is not applied there). They are in MISS_CAUSES.md 0fee5448 and later.

## 2026-12-15: mc_side released a unit that needs 6 GB; FCT commit step; the two MISS_CAUSES jobs wait for the user

**mc_side released mc-sqlalchemy by mistake.** From 2026-12-14 14:18Z, mc_side.sh released miss_causes_run.sh's 2G mc-sqlalchemy unit 9 times. It was killed at 2 GB each time; it loads an ~800 MB map, which is known since 11 Dec to need 6 GB.
- Each kill was inside its own cgroup and lost only its own work.
- None happened while the second window was measuring: the 06:23Z run was held at sidegate by side.hold until 13:12Z.
- The pair it kept trying (f1693787ad, v2.5.1) was written at 13:17Z by after_window_side.sh's one-off 6G run (MISS_CAUSES.md 140e919d).
- Fix: at 16:30Z mc-sqlalchemy was added to overnight/mc_side.over2g, so it waits for the ablation as before.

**FINISH_CHECK_TIME after the window.** fct_after_window.sh stopped at 13:18Z: its commit helper had no `git add`, so the kept earlier file (new) could not commit. Fixed in 1e9a8d2f; restarted 16:33Z in tmux fctwait.

**The two MISS_CAUSES jobs approved 2026-12-15** (the 2 B1 sympy records at 4 GB; the 3 B1b pytest records with pytest's generated _version.py) were to run after the window and before the v2.5.1 ablation.
- The ablation started at 13:17:18Z, 5 minutes after the window closed, before the approval.
- It holds side.lock for a whole project: xarray, then sqlalchemy, then dask.
- So neither job has run; the order is for the user to choose.

## 2026-12-15: one-off exception, B1 sympy MISS_CAUSES at 4 GB; B1b pytest records redone (user)

**Exception to the 2 GB side limit, this one job only, as on 11 Dec (sqlalchemy at 6G).** B1 sympy's MISS_CAUSES pair 8fcd3ac17435 runs once with MemoryMax 4G, at side priority under the memory guard.
- Reason: miss_causes_run.sh's mc-sympy was killed at its 2 GB limit (05:08Z).
- d5d4d8e4ddf2, the other record named, was already written at 2 GB at 13:12:45Z, in the five minutes between the window closing and the ablation starting. So only 8fcd3ac17435 is run.
- Not retried if killed.

**Timing.** The user asked for the two jobs after the second window and before the v2.5.1 ablation. The ablation had already started (xarray, 13:17:18Z) when the message came, so they run in the gap between its xarray and sqlalchemy parts (lanes/mc_gap.sh cc71b08f):
- mc-sympy, the loop's own waiting unit, has its limit raised to 4G (`set-property --runtime`). abl251.pending is moved aside only until it has queued for the side lock behind xarray's part.
- mc_gap.sh queues next. Linux queues exclusive flock waiters in order, so the ablation's sqlalchemy part, which asks later, goes after both.
- The B1b redo runs through mc_held_turn.py (a2cfe7de) while mc_gap.sh holds the lock: the memory guard's pause is kept, the lock is checked before each instance, and it refuses to run without the lock.
- Afterwards the loop's later B1b steps go on as before.

**B1b pytest records (3, of 2026-12-14 12:22Z: 11148, 11178, 8428).** miss_causes.py b7257400 writes pytest's generated src/_pytest/_version.py into its tree "mc", as B1b's trees have it (b1.KEEP_ON_CLEAN). How the content was checked:
- B1b kept no copy for these instances.
- Template: all 11 version files in B1b's pytest trees (written 2026-11-28 to 12-11, the span of these runs) are byte-identical to one vcs-versioning template filled with their own version.
- Version: the one part that varies is taken from what testmon recorded in each instance's B1b run (testmondata, table environment: pytest 8.0.dev47+g9bd491bca, 8.0.dev83+g9fccea1b7, 8.0.dev6+gea9b53366). It is checked against `git describe` of that commit; the job raises if they differ.
- The old records are kept in swe/misscause/superseded.jsonl, with their files in superseded-files/.
- A start-up error still raises in miss_causes._pytest (320d8374). mc_gap.sh then sets the record aside, alerts and stops, without regenerating MISS_CAUSES.md.

**Outcome (2026-12-15 17:20Z).**
- mc-sympy got the side lock when the ablation's xarray part ended, and wrote B1 sympy 8fcd3ac17435 at 4G at 17:20:32Z. mc_gap.sh came next and redid the 3 B1b pytest records (17:20:49 to 17:20:55Z). Then the ablation's sqlalchemy part took the lock.
- mc_gap.sh set aside pytest-11178 and stopped without regenerating, because of a false positive in its own check. The check looked for the text `_pytest._version` anywhere in the record, and it matched a test id in ValueRTS's selection, `testing/test_meta.py::test_no_warnings[_pytest._version]`.
- The record itself is sound: no error, the version file was placed (8.0.0.dev83+g9fccea1b7), its file collected, and the missed test failed on its assertion. It was put back by hand after that check.
- MISS_CAUSES.md was then regenerated: 80616429, "B1 pairs: 31": the 30 earlier pairs and the sqlalchemy pair of the 11 Dec one-off run.

## 2026-12-16: ValueRTS memory, the ablation's sqlalchemy part (one-off 14G), B1b sympy v2.5.1 (user)

**Job:** slot_1216.sh (lanes/), tmux slot1216, alerts "SLOT 1216:". It waits until the sqlalchemy tool rerun (sqla_rerun1p.done) and the sympy ValueRTS-only redo (queue/vo251-sympy.done) have ended, then waits for a quiet slot: MemAvailable at least 14,336 MB and no main.window. NameRTS isolation keeps its own memory gate. Then, one after the other:

1. **ValueRTS's own selection memory** (valuerts_memory.py a9b884c7, committed before its numbers).
   - It runs from the worktree at proviso-v2.5.1, in unit vrmem: main slice, MemoryMax 14G, no swap.
   - Pairs: 5 B1 sqlalchemy pairs drawn by `random.Random(20261216)`, under a rule fixed in the script before the run (ranks 4, 13, 28, 35, 48 of 52 eligible).
   - Each scenario (S, F) runs in a fresh, cold process: it loads the stored map and makes one selection call. The process tree is sampled every 0.2 s (RSS and PSS), split at the end of the map load.
   - A plain json.load of each map is measured the same way.
   - A selection that differs from the stored v2.5.1 one stops the job (exit 3) and waits for the user; so does a kill.
   - Checked first on one sphinx pair (side slice, 2G, output to /tmp): both selections equal.
2. **The ablation's sqlalchemy part, once.**
   - abl251.py, unit abl251x-sqlalchemy, the same settings as after_window_side.sh with two changes: MemoryMax 14G and CPUQuota 100% (one CPU).
   - This is a **one-off exception (user 2026-12-16)**: the 6G run was killed on 2026-12-15 at 17:23Z, after 1 of 52 pairs.
   - A kill is reported, not retried; the table then says sqlalchemy is not in the ablation.
   - Its timings carry VO_TIMING_NOTE.
3. **B1b sympy v2.5.1** (25 instances, main slice, capped.sh, 3 workers, suite limit 3600 s).
   - The 12-15 run crashed at start-up: in b1.skip_alarm, PL.WORK was None before a worker's first instance. It wrote 0 rows and was marked done anyway. Fixed in b1b.py 3442bb1d.
   - The v2.5.1 worktree's own harness copy (~/devmap-v251-6de5486/research/v2, copied 12-05) predates noslow and the environment lock. So B1b sympy runs from a worktree of its own, ~/devmap-v251-b1b: at proviso-v2.5.1, src untouched, research/v2 rsynced from eval-pc at start as b3_unit.sh does for B3, and results/ linked to eval-pc's.
   - b1b_run_v25.sh takes the worktree from B1B_WT.
   - b1v251_queue.sh now marks B1b sympy done only when rows were written; otherwise it alerts.
   - The old marker queue/b1b-sympy25.done stays, with b1b-sympy25.done.reason beside it. The new run marks queue/b1b-sympy25.v251.done.

## 2026-12-16: v2.6 fix round decided (user)

**Decision.** One fix round. The freeze at v2.5.1 is lifted for this round only. v2.5.1 and all its results stay untouched as the frozen version, and the paper reports both versions.

**Rules.**
- A new branch and a separate worktree with its own install. Nothing that running jobs use changes, and running jobs keep going.
- One commit per fix, each behind its own switch and with a test that reproduces its case.
- With all switches off, the code must reproduce the v2.5.1 selection exactly on the stored pairs checked, and the tool's test suite must pass.
- No recorder change: selection side only.
- Held-out projects are not used to develop or choose fixes; they run once, after the tag.
- One tag, proviso-v2.6.0, then frozen again.

**Ship rule (fixed before any code).**
- (a) No complete case becomes incomplete.
- (b) Alone, a fix raises the B1 development projects' mean share of test time by at most 3 points.
- The version as a whole may raise it by at most 5 points.
- A fix that fails (b) is reported and left out. The user decides borderline cases, and the thresholds are not adjusted.

**Fixes, schedule and gate:** results/V26_ROUND.md.

**Order.** Benchmark jobs go first on the main slice. No tag before the user answers the gate.

## 2026-12-16 ~03:12Z: run paused by the user ("Pause and save everything and stop wsl"; then "Don't wait, shut it down now")
- The v2.6 round was paused. F1 is committed on v26-round (1422eb22). F3, F5, F2 and F4 are uncommitted in ~/devmap-v26
  and are also saved in ~/proviso-logs/v26-wip-20261216/. Track A was stopped partway and is rerun whole.
- The sympy ValueRTS-only redo on v2.5.1 finished all 50 pairs (queue/vo251-sympy.done).
- The sqlalchemy tool rerun (cfgx1p) was cut by the shutdown in pair 13's EkstaP step (NameRTS for pair 13 is
  written). sqla_rerun1p.sh resumes from tools_rerun_cfgx1p.json. slot_1216.sh had started no item and waits for it.
- proviso-resume.service and wsl-keepalive.service are disabled so WSL stays down. To resume: re-enable both,
  run resume_all.sh, then restart tmux sqlarerun1p (sqla_rerun1p.sh) and slot1216 (slot_1216.sh) by hand.

## 2026-12-16 05:01Z: resumed by the user ("resume the work")
- Git was checked in all four checkouts: clean, with no empty objects.
- proviso-resume and wsl-keepalive were re-enabled, then `resume_all.sh now` ran.
- Started by hand: sqlarerun1p, slot1216, nrsweep, mcside, cdiskwatch. nrisomain came back through resume_all.
- Not restarted: mcgap (its one-off jobs ended 12-15 17:20Z), visend (done 12-10), b3memwatch (B3 done).
- sqla_rerun1p.sh holds at its own start gate, C: >= 20 GB free (C: has 12 GB). On 11 Dec it passed this gate at
  start and kept running below it. slot_1216.sh waits for it, so items 1-3 (memory measurement, sqlalchemy ablation,
  B1b sympy) wait too. Left for the user to decide.
- The v2.6 round resumed: Track A rerun from the start; tool suite runs (all off, F5, F2, F4) on the side slice.

## 2026-12-16 06:07-06:25Z: slot 1216
- **sqlalchemy tool rerun.** Done 06:07Z: all 15 pairs, rows re-scored and committed. The slot then started.
- **Item 1, ValueRTS memory.** Exit 0 with no kill line, and 10 of 10 selections equal the stored ones. Report:
  results/VALUERTS_MEMORY.md 6f291835.
- **A bug in slot_1216.sh.** Its commit helper looped with `for k in ...`, which overwrote the kill count, so item 1
  was logged as "killed" and item 3 (the sqlalchemy ablation) was skipped. Fixed in 92866529. vrmem.done was
  written by hand.
- **Item 2, B1b sympy (25 instances, v2.5.1).** Started 06:14Z as planned, in ~/devmap-v251-b1b.
- **Item 3 has not run.** Its quiet slot was taken by B1b; when it runs is left to the user.

## 2026-12-16 11:25-11:30Z: v2.6 Track C stopped and restarted after a harness fix
- **Found by the identity check.** With every switch off, 28 of pvlib's 100 scenario rows differed from the stored
  v2.5.1 selection (all smaller; 2 lost a visible catch). Cause: v26_eval.py ran B1's import-time snapshot in its own
  interpreter (venv-v26), which cannot import pvlib's dependencies, so no import-time change was found. With
  pvlib's own interpreter the v2.6 src, all switches off, gives the stored selection on the pairs checked (441 = 441,
  29 = 29).
- **Fixes, before any rerun:** fe4f780c (B1 selects in the project's interpreter, as b1run.sh ran it; every record
  names its interpreter) and d89f7eb3 (B1b's tree built as the v2.5.1 redo built it: test folder, pytest's
  _version.py).
- **Stopped:** only the queue script (v26queue.sh, pid 1234741) at 11:25Z; its pygments unit ran on to its last pair
  (11:27Z). Nothing killed mid-pair.
- **Kept apart, not reported:** the pvlib and pygments records made before the fix, moved to
  <PROVISO_WORK>/v26eval-wrongpy-20261216/b1 (README there). Both projects are measured again.
- **Restarted** 11:29Z as lanes/v26queue2.sh (4a37b132), tmux v26queue, same order from pvlib.

## 2026-12-16/17: C: ran out of space; disk guard froze B1b sympy for 5 h 49 min

- Cause: each B1b sympy instance writes a ~1.6 GB NameBDP_trees log (ten so far, 16.8 GB, under
  ~/proviso-work/v2/b1b-sympy__sympy/nr-logs/). ext4 writes to blocks the virtual disk had never used, so
  ext4.vhdx on C: grew (352.6 GB), and C: fell from 6.48 GB free (19:57Z) to 1.38 GB (20:35Z).
- cdisk_watch.sh (rules of 2026-12-11), unchanged, did all of this:
  - 20:11:47Z, under 4 GB: it set side.hold and b3.pause.
  - 20:35:27Z, under 2 GB: it froze b1b-v251, nrisok-dask and v26eval-select-b1-sphinx. They were paused,
    not killed.
- The user was told at 20:10Z and 20:39Z. Nothing was deleted on Windows until the user asked.
- 2026-12-17 ~02:23Z, at the user's instruction ("delete valorant", then "Delete 34gb"):
  - Riot's uninstaller (RiotClientServices.exe --uninstall-product=valorant) opened a Riot Client window
    that waits for a click, and the session could not click it.
  - So C:\Riot Games\VALORANT (33.1 GB) was deleted directly. Riot Vanguard and the Riot Client were left
    installed. C: went to 36.6 GB free.
- 02:24:48Z: the guard thawed all three units and removed side.hold and b3.pause.
- B1b sympy (v2.5.1): each worker was mid-instance at the freeze. Rows were last written at w0 18:28Z,
  w1 17:40Z and w2 17:35Z.
  - Those three instances include 5 h 49 min frozen in their wall times.
  - A suite run in progress at the freeze passed its monotonic 3,600 s limit and times out.
  - Their ids are reported when their rows land. Whether they are rerun is the user's decision; nothing is
    superseded.
- Not handled yet: the B1b sympy NameBDP logs are outside nrlog_sweep.sh's scope. About 15 instances remain,
    at ~1.6 GB each.

## 2026-12-17: why the C: watch did not prevent the freeze, and the fix (user's four follow-ups)

- **Why the 6/4/2/1 GB levels did not prevent it.**
  - At 6 GB the watch only alerted.
  - At 4 GB it held side jobs at their gates and B3 between cases. B1b runs on the main slice and had no pause at any
    level before the 2 GB freeze, which stops an instance partway.
  - C: was read every 5 minutes. One B1b sympy instance writes a ~1.6 GB log in a few minutes, and ext4 put the new
    blocks in areas of the virtual disk it had never used, so the vhdx file grew on C:. C: fell from 6.48 GB
    (19:57Z) to 4.64, 4.23, 2.41 GB, then 1.38 GB at 20:35Z.
  - The log sweeper did not cover B1b sympy (B1b was "not a group" while B1b sympy was queued).
- **Fix: lanes/cdisk_watch.sh 7573cad8** (restarted 02:48Z):
  - Under 6 GB, $PROVISO_WORK/b1b.pause (b1b.py waits on it between instances) and overnight/b3.pause are set.
    Neither cuts an instance or a case, so no timing is broken.
  - C: is read every minute.
  - The flags it made are removed at 8 GB.
  - Side jobs are still held under 4 GB. The 2 GB freeze stays as a last resort.
- **Remaining risk:** an instance already running when C: crosses 6 GB still writes its log, up to ~1.6 GB per B1b
  worker. With three workers in that phase at once, C: could still reach the 2 GB freeze.
- **Sweeper: nrlog_compress.py 7582e286 and lanes/nrlog_sweep.sh 4664f181** (restarted 02:48Z):
  - A new group, b1b-sympy, compresses the logs of finished v2.5.1 B1b sympy instances, never the one in progress.
    Logs are assigned per worker by R_selections.json times.
  - Plan before the first pass: 36 logs, 13.28 GB; the first pass began 02:48Z.
  - It runs on every 30-minute pass.
  - Compressing frees space inside WSL for reuse. It does not shrink ext4.vhdx on C:; whether ext4 reuses those
    blocks before new ones is not guaranteed. So the 6 GB pause is the protection, and the sweep lowers how often
    it is needed.
- **The 24 GB estimate** (12-17 02:24Z) was the raw size, before compression: ~15 more B1b sympy instances at
  ~1.6 GB each. It did not include dask.
  - Recounted: 14 big logs to come (sympy-20428's and 13 instances not started) ≈ 22.6 GB, plus ~1 GB of small logs.
  - Each is ~8% of that once compressed (manifest median 0.082), but only after its instance has finished and the
    log is 2 h old.
  - dask's registry-keyword rerun writes ~37 MB per pair: ~18 pairs left ≈ 0.7 GB. dask is not a sweep group
    (B1_LEFT: its 1800 s reruns are queued); it already holds 5.1 GB of logs.
- **Overlap with the freeze window:** results/disk_freeze_20261216.json, item by item.
  - Only dask's pair 267272a71604 overlaps (timed out): lanes/nriso_dask_freeze_rerun.sh bc6f3829 (tmux
    nrdaskfreeze) reruns it after nriso_main.sh's dask step, behind its 18 GB gate, so after B1b. The error
    record is kept.
  - B1b's three in-flight instances (20428 w0, 23117 w1, 24152 w2) are reported when their rows land, by
    lanes/b1b_freeze_rows.sh 69d62f2c (tmux b1bfreeze).

## NameRTS registry-decorator keywords (user, 2026-12-17)

- **What the option is.** NameRTS's `REGISTRY_DECORATOR_KEYWORDS` (src/config.py), used by its bytecode analysis
  (src/bytecode.py, `has_registry_decorator`): a function whose decorator names one of the keywords is treated as a
  registration (e.g. `@make_meta.register(...)`), so code reached through that registry counts as a dependency.
- **Default in NameRTS.** Off: the module default is an empty set. NameRTS's own evaluation script sets a value per
  repository (`REGISTRY_DECORATOR_KEYWORDS_REPO`, passed by evaluate.py): sympy `{"register"}`, dask `{"register"}`,
  mpl `{"export"}`, empty for xarray, sphinx, pylint, seaborn, pvlib and loguru. Repositories it never configured
  (datasette, pygments, sqlalchemy, sqlglot, the B1b and held-out projects) get the empty default.
- **Ours.** namerts_driver.py sets `{"register"}` for sympy and an empty set for every other project. So every stored
  NameRTS row matches NameRTS's own value except **B1 dask**, which ran with none. The driver's choice predates the
  git history (cleanup commit cc718058, 2026-10-28); no reason for leaving dask out is recorded. The difference was
  found by the settings audit (TOOL_ADJUSTMENTS.md, 2026-12-05).
- **Why it is not applied.** The rows were not changed: a rerun with NameRTS's own value
  (`NAMERTS_REGISTRY_KEYWORDS=register`, driver commit 4adf61a2) was made as a separate measurement and kept beside
  the rows, to be applied only on the user's decision. The first attempt on the side lane was killed for memory and
  is invalid (MORNING_1206.md, namerts_kwregister.side2g-invalid.json). The main-slice rerun (16 GB, one process)
  finished 2026-12-17 08:38Z: results/b1/dask/namerts_kwregister.json (8744309c), not applied.
- **What it changes on dask.** 46 pairs compared (1 not run), 92 scenario results: the selection changed in 18
  (larger in 14); the miss verdict changed in 0; 7 of the 92 scenarios are breaking.
- **Example: pair 9f2d9046a29c (rank 41), scenario S.** The change is `dask/dataframe/backends.py` only. Stored run
  (no keywords): NameRTS selected 0 of 163 test files (its log: changed files `['dask/dataframe/backends.py']`,
  changed tests none, `Tests to run (0/163): []`, no error). With `{"register"}`: 12,105 tests in 70 files. Scenario F:
  247 tests (1 file, the commit's edited test file) against 12,105. The pair is not breaking (0 failing tests in S
  and F), so no verdict changes; ValueRTS selected 9,973, testmon 10,292.

## testmon package check (user, 2026-12-17)

- testmon stores its package list (name and major.minor, `drop_patch_version(get_system_packages())`) in its
  database and re-selects every test when the list at selection differs. The audit (results/AUDIT.md, "testmon
  package lists") found 6 counted B3 rows affected or suspect: pydata__xarray-6744 (4 cases, every test selected) and
  sphinx-9602/-10757 (selection failed, database from an earlier run).
- **Guard, pipeline.py 22a1eea7:** testmon_select compares the database's list with the environment's (testmon's own
  function, same interpreter and PYTHONPATH as the selection) before selecting; result in the row's testmon status;
  a mismatch is "testmon not valid", no selection.
- **Rerun:** b3_testmon_rerun.py 6870973a via lanes/b3tm_after.sh ea489f07 (tmux b3tm): after "V26C: end" and the main
  rerun lock; environment copied (under its lock), database and selection in the copy; old rows to
  b3/superseded.jsonl, new rows counted. Reason: the stored database's package list differed from the environment at
  selection.

## Track C: B1 dask moved to the main slice; per-configuration memory (user, 2026-12-17)

- The side-slice item `v26eval select b1 dask` was killed by the kernel at its 2 GB cap (09:41:38Z, 62 s in; two processes: the select process, 1.33 GB anon, and four `importstate.py` children, about 170 MB anon each). It was in its first selection call: one set of engine temp folders from 09:40:46 and none later, and no snapshot cache was ever saved, so F1 was never reached. The configurations before F1 (off, F5, F2) share one cache key; the first, off (every switch off), was running.
- The same cap also killed B1 xarray's select (05:45:05Z, after 42 of 50 pairs: 84 of 100 scenario rows) and the explain run for xarray (09:52:41Z). Not moved: the user decides.
- `v26_eval.py` 7a07a31b: with V26_MEMPEAK=1, each configuration's selection step records its peak (cgroup memory.peak reset per step, and the sampled RSS of the process tree). Off by default, so the other items are unchanged.
- `lanes/v26c_main.sh` f6f82209 (second version): the items in overnight/v26c_extra.list (now only v26c-b1-dask) run once each with V26_MEMPEAK=1 after the B1b sympy items and before explain and the final table. Handover by `lanes/v26c_handover.sh` a3a7ea8d at 11:08:39Z: the first version's bash was stopped while v26c-b1-sympy ran; the unit was not touched; the second version adopted it.
- `v26_write.py` 9d9e6e4d: a peak memory column in the gate table and a memory section (per configuration where recorded; the journal's peak per Track C unit for comparison); `--without=` for a preliminary table (d44f9c91: without dask, sympy and sqlalchemy).

## NameRTS full isolation rerun queued (user, 2026-12-17)

- `lanes/nriso_full.sh` 561c4c9c, tmux nrisofull: waits for "V26C: end", then per run MemAvailable >= 18 GB, no main.window, C: >= 10 GB free, and main_rerun.lock; 16 GB units. xarray memory check (n = 2, 4 under a second key), then B1 (datasette 60, loguru 40, pvlib 30, pygments 60, seaborn 30, sphinx 30, sqlglot 51; xarray only if it fits), B1b (seaborn, sphinx, flask n = 2 unmeasured, xarray if it fits), B3 (sphinx, seaborn, flask; xarray if it fits; B3 work on SWE env copies `.nriso`). Rows are not replaced; results/namerts_isolation_full.json and NAMERTS_ISOLATION_FULL.md (both configurations side by side). Alert "NRISO FULL B1" when B1 is done.

## Night watch (user, 2026-12-18): decisions taken under the night-watch prompt (times UTC, WSL clock)

- 19:01Z **Regeneration trial started** (lanes/regen_lane.sh 08ae4412, regen_run.py d2e3bacd; v2.5.1 root prepared,
  5 MB). Targets: ValueRTS B1b pydata__xarray-4879 (as stage 1 runs it), testmon pydata__xarray-7105 (environment
  copy), NameRTS sphinx-doc__sphinx-10353.
- 19:02Z **Trial testmon and NameRTS targets "not regenerable" on the lane's own environment**: `uv` not on the units'
  PATH, and NameRTS's dependencies (NAMERTS_DEPS) not set. A harness fault, not a verdict. Their rows are kept; both
  targets were run again with the environment fixed (retrial, beside the first rows; regen_run.py aca12af1 adds
  REGEN_RETRY with REGEN_RETRY_BEFORE, lanes/regen_lane.sh 5600f6e8).
- 19:03Z **Stage 1 stopped right after it started by itself, and restarted after the retrial.** The lane had run every
  pair with the B1 venv; the B1 redo ran each project in its own environment (lane251b.sh: B1 venv for sqlglot,
  pygments, datasette; $W/nrbench-venvs/<project> with NameRTS deps 3.13 for the others, sqlalchemy without deps).
  Two B1 pairs had run in the wrong environment (pvlib b4916e11dd9a S, loguru dcf42d962567 F; both "agrees"). The
  lane's bash was stopped (no unit was killed: the pair in flight finished), and the lane now picks each pair's
  environment (`regen_run.py next`). The two rows are kept; the pairs run again first in stage 1 (tag suffix -s1r),
  and the report takes the later row.
- 19:06Z **Retrial**: testmon xarray-7105 "not regenerable": testmon's own package check found the database's package
  list differs from the environment copy's (the runner's designed outcome, not a disagreement); NameRTS sphinx-10353
  agrees. C: lost 0 MB and the virtual disk grew 0 MB over the trial and over the retrial (ext4 use +8 to +179 MB per
  pair, mostly the redo trees, removed when the lane leaves a project). Rule met (no disagreement, under 0.5 GB):
  **stage 1 started** by itself at 19:06:44Z.
- 19:06Z **lanes/nightguard.sh 6e31c40f** (tmux nightguard): the guard rules not covered elsewhere: side jobs held
  (overnight/side.hold) under 8 GB free on C: and on steady swap growth. MemAvailable under 2 GB stays with the
  existing guards (sidewatch2 pauses side jobs under 4 GB and freezes them under 2 GB; v26c_main freezes the Track C
  item under 2.5 GB); the 6 GB pause of log-producing jobs stays with cdisk_watch.
- **Import-time analysis (X4)** done: PLAN.md 31e09da8 (definitions first), stats_import.py (committed before the run),
  STATS.md 8bea0194, explore_import.json 3dbc5a05. Note: its B1b count is 179, not STATS.md's 177: the loader takes
  two rows of the B1b sympy v2.5.1 run in progress. To rerun when B1b sympy ends.
- 19:12Z **Regeneration stage 1, B1 sympy pairs killed at the 2 GB side cap** within seconds each (map load). Not a
  disagreement: listed in results/audit/regen_deferred.txt, deferred to the main slice after the fix-round and
  isolation queues (user rule (c)); the lane goes on.
- 19:20Z **v26_write.py 2669b6b3** (copied into ~/devmap-v26/research/v2, where v26c_main runs it last): identity
  counts after the path rename (tree paths in test ids replaced by one placeholder, as the redo's `_retree` does),
  and a section on the cases F2 leaves incomplete with their stored diagnosis. Tested on a preliminary copy in /tmp
  (without dask, sympy, sqlalchemy): B1 896 rows, 886 equal, **896 after the rename**; B3 47 of 47; **B1b 159 rows,
  141 equal, 158 after the rename**.
- **Stop rule (identity mismatch the rename does not explain): B1b pylint-dev__pylint-4492.** Track C's off run
  (and every configuration) falls back to the full suite ("your edited functions run in 90% of the test time"); the
  stored v2.5.1 entry has an explicit selection (1,364 raw ids, full False). Scored the same (1,241 selected, time
  share 1.0, visible misses equal). Not investigated further: left for the user. The final gate table is written
  by v26c_main when Track C ends but **not committed as final** while this is open; nothing else is stopped.
- The 4 B3 sphinx cases F2 leaves incomplete, from MISS_DIAGNOSIS_B3.notes.md: sphinx-10323 gpt-4o (2 left, name
  lookup of a renamed method, section G), sphinx-10449 lingma-72b (246 left, import-time NameError `Config`,
  section H), sphinx-9591 patchpilot and sphinx-9698 lingma-7b (2 left each, the two apidoc tests, cross-file
  module cache, section F).
- 19:25Z **Track F runner written, not run**: trackf.py 2e03280f and lanes/trackf_block.sh 5f5530dc, to V26_ROUND.md's
  final plan. `plan` gives 1,208 items (B1 S 608, held-out S 300, held-out F 300) in 18 projects; nothing was written
  (counts only). `block` refused as it must: no tag proviso-v2.6.0, no release.json, no go file
  ($W/overnight/trackf.go, made by hand on the user's go), and ~/devmap-v26d (the default worktree for v2.6.0) lacks
  the harness files the steps import (b1.py, heldout_b1.py, abl251.py, recwatch.py): they are copied, or another
  worktree named in TRACKF_WT_V260, at the tag. Settings per item rotate by k mod 4; each ValueRTS call is cold in a
  new process with its parts timed inside (warm = per-change, stated); blocks wait 5 quiet minutes and are discarded
  if another unit ran.
- 19:36Z **Regeneration stage 1 STOPPED by its stop rule** (verdict disagreement), as designed: the lane exited and
  no unit runs. Target: B1b v2.5.1 redo pylint-dev__pylint-4175, scenario R, ValueRTS: stored 54 selected / 3 files,
  regenerated 63 / 4; misses and visible misses the same (none). Read-only look afterwards: the raw selections are
  identical (69 ids, the same set, also after the tree-path rename), so the difference arises in the cut to the
  universe (pylint's test ids that hold a tree path; the redo renamed them to its plain-run tree, `_retree`), not in
  the selection. Not investigated further and nothing rerun: left for the user, with stage 1 (80 targets pending when
  it stopped) and stage 2. Regeneration rows so far kept in results/audit/regen_rows.jsonl.
- 21:42Z **dask pair freeze rerun done** (lanes/nriso_dask_freeze_rerun.sh, tmux nrdaskfreeze): pair 267272a71604 run
  again, ok (exit 0); the timed-out record kept in results/b1/dask/namerts_kwregister.freeze-timeout.json. It ran
  before B1b sympy ended, not after as the night-watch order lists it: the script (set up 12-17) waits only for its
  own gate (MemAvailable >= 18 GB, no main-slice window, main_rerun.lock), which memory met while B1b sympy and
  Track C's B3 sympy ran. Nothing was stopped or changed for it; noted for the user.
- 21:45Z **dask keyword apply done** (tmux nrkwapply, on its own gate after the dask freeze rerun): NameRTS's dask
  entries with its registry keyword `register` (rows.w1/w2 8cda1b0d, 9e25b5e3; old rows in superseded.jsonl e609f2ad;
  before/after ad06eb04). dask: 98 -> 100 scenarios measured, missed_visible 0 -> 0, time share mean 0.567 -> 0.624;
  all B1: missed_visible 27 -> 27. Ran before b3tm (which waits for Track C's end), per the queues' own gates.

## 2026-12-18 01:30-01:50Z — user's decisions on the two stops (regen pylint-4175, identity pylint-4492) and the test_files question

- 01:33Z regen_run.py e9fa32de: every run also renames `<work>/<project>/trees/vo*` paths to the plain run's tree (as `_retree` does for the redo's own trees); REGEN_RESCORE=1 re-scores from each target's regenerated selections file (no selection made again). lanes/regen_lane.sh 1c674f79: `rescore` mode (4175 first; stop unless it agrees; then every agreeing ValueRTS target; stage 1 resumes only if none changed). Installed atomically in regen-root; started in tmux `regenrs` on the side slice.
- 01:34Z pylint-4175 R re-scored: **agrees** (stored 54/3 files, re-scored 54/3; was 63/4). Recorded as the path-id artifact: the replay of the stored v2.5.1 map (recorded in trees/vo-v2.5.1) left those tree-path ids un-renamed, so 9 tests fell out of the cut and came back as "missing from the map".
- 01:34-01:41Z the agreeing targets re-scored: 2 changed, both B1 pylint "v2.5.1 redo" S rows: 38b63ac1d9c1 118→107 selected, 9→8 files; c66868215665 861→850, 16→14; missed 0 and missed_visible 0 both ways, verdict unchanged. In both the stored row's S.new_map_missing holds 11 tree-path tests (trees/b1-w2, trees/b1-w0) that the stored redo counted as "missing from the map"; with the wider rename the map covers them and the regenerated raw selection does not hold them. The user's condition ("confirm none changes") is not met: **stage 1 not resumed; stopped for the user.** results/audit/regen_rescore.jsonl.
- 01:36Z pylint-4492 identity (read-only), v26_identity.py cdc2a1b3 (V26ID_SHARE records the shortcut's figure): v2.5.1 code (regen-root, src = tag proviso-v2.5.1 file by file, 46/46) and v2.6 code (devmap-v26 72496f9be0, switches off), 2 cold + 1 warm each, Track C's inputs (stored map valuerts-v2.5.1/covmap.json, 12-02T16:53Z): all 6 runs fall back to the full suite, figure 90.356% (91.7271 of 101.5170 s; 670 of 1,364 tests reach the 18 edited functions); codes agree. Stored row (12-03 redo) went past the shortcut and selected all 1,364 explicitly. v26_share4492.py f18afd22: the same formula on the map with the redo's id rename (_retree_map): 662 tests reach, 91.1016 s = 89.740%, under 90%. Test times are identical (101.517 s total); the difference is 8 test_crash/test_package ids whose fixture links break when the rename renames the fixture keys but not the references inside the test entries. Not closed: the user's closing condition named test times; this is the rename (same family as 4175). Results eaed6a5a, f053c9d2, e462206b.
- 01:45Z sympy test_files (read-only), b3_testfiles_why.py 4d828476 / results/b3/testfiles_why.txt c26e2e12: in all 26 sympy_diag testmon entries where testmon misses test_code_quality.py::test_files, ValueRTS selects it by the v2.3 code-read rule (impact._data_readers code=True: changed .py files that are not test modules, tests that read them as data): test_files' record lists 1,489-1,492 files it opened (every source file) and a changed .py file is among them in all 26.

## 2026-12-18 02:00-02:30Z — user's decisions (regen rows, pylint-4492), scope and near-threshold work

- 02:03Z (user) B1 pylint 38b63ac1d9c1 and c66868215665: the path-id artifact in the stored rows; stored rows unchanged. regen_run.py d71a89c5: a selected-count difference stops the run unless the path rename explains it (the stored redo's tree-path tests counted as missing from the map, found in it now, the difference exactly those tests: result "agrees after the path rename"); verdict differences always stop. Stage 1 resumed 02:03Z (tmux regen1b), done 02:21Z: 184 ValueRTS targets regenerated, none stopped, none needed the new rule; 36 pairs stay deferred to the main slice (killed at the 2 GB cap 12-17 19:12-19:23Z: sympy 21, dask 8, sqlalchemy 5 (incl. B1b sympy), xarray 3). Stage 2 keeps its condition.
- 02:10Z (user) pylint-4492 closed: the stored v2.5.1 redo renamed the map's tree-path fixture keys but not the references inside 8 test_crash/test_package entries, which moved the 90% shortcut figure from 90.356% to 89.740%; v2.5.1 and v2.6 code agree; the scored result is the same. v26_write.py 535649fb lists it in the identity section as explained (counted as matched).
- 02:12Z NEW STOP (identity, B3): the preliminary gate table (test copy) shows 6 B3 sympy rows of Track C's sample differing, "full suite on one side", 2 with visible misses differing: 21379 amazon-q, 22402 OpenHands, 22456 agentless_lite, 22714 mini-v0, 24562 blackbox, 24661 mini-v1. Every configuration returned "the dependency map was recorded at commit X, which is not in the current history". Cause: the instance's covmap.json was re-recorded on 12-14/15 (B3 harness-fix reruns of other cases of the same instance) at a new "base with the reference tests" commit; the stored row's base_commit_tree is the earlier sibling commit (same parent, same source; it differs only by .dc-engine cache files committed into it). The stored rows' own maps are no longer on disk. treepath_scope.json: 31 ok B3 rows (23 counted) have a base commit other than their instance map's (sympy 25, sphinx 5, xarray 1). Not acted on: for the user. Also missed on my part: the B3 sympy Track C items ended 22:12Z and I did not rerun the preliminary table then.
- 02:20Z NEW (Track C B1b sympy): every v26c-b1b-sympy pass (every 30 min) found 0 rows: v26_eval.b1b_rows reads only results/b1b/valuerts-v2.5.1/rows.jsonl; B1b sympy's own v2.5.1 run writes results/b1b/rows.w*.jsonl (24 rows so far, format .../2.5.1). As it stands the final pass will add no B1b sympy row to the gate table. Not changed: for the user.
- 02:18Z scope of the tree-path artifact (treepath_scope.py 949f7c5d; results/audit/treepath_scope.json 384e14f8, .txt e92c4872): B1 pylint v2.5.1 redo: 86 scenario rows count tree-path tests as missing from the map (10-11 per row), 78 of them for tests ValueRTS did not select (traditional 44). Without them: ValueRTS pylint time share mean 41.829% -> 41.349%, median 32.525% -> 31.945% (0.58 pt, over 0.5: told the user, nothing changed); traditional mean 66.364 -> 66.054, median 100 -> 100; all B1 v2.5.1 rows ValueRTS mean 35.179 -> 35.119, median 15.720 unchanged; misses unchanged (0 among them). v2.3.2 pylint rows (B1 50, B1b 44, B3 34): map and plain run name the same tree in every one with both files on disk (9 without files). B1b pylint v2.5.1 redo rows: no tree-path test counted as missing. Fixture-key break: only in B1b pylint redo maps (18 of 40 have tree-path fixture keys); no other project's redo map has tree-path fixture keys (flask: 1 of 10 maps has tree-path test ids, no fixture keys). Projects with tree-path test ids: results/TREE_PATH_IDS.md (f30912ed, 2026-12-03) already lists them (B1 pvlib, seaborn, pylint redo; B1b seaborn, flask redo, xarray, pylint redo, sphinx).
- 02:27Z share_scan.py 4f9078d5 / lanes/share_scan.sh d79cb6cd started (tmux sharescan, side slice): the 90% shortcut's figure for every B1 (development), B1b (counted + B1b sympy's own rows so far) and B3 (every counted case) row, v2.5.1 code from regen-root, Track C's tree building in trees/shs, stopped before the snapshot.
- test_files: 26 sympy_diag entries = the 21 cases where test_files is the case's only testmon cause (STATS.md X4.3) + 5 mixed cases that X4.3's one-cause rule assigns to cache (3), file-level ids (1), no record (1).
- 03:46Z share_scan B1b sympy stopped by me at 6 of 24 rows (unit shs-b1b-sympy--sympy-1797562844): from 03:01Z it waited on swe/envlocks/sympy__sympy__1.9.lock, held by the running B1b sympy worker 1 (the environment guard, as intended). The lane logged it as "done"; it is not: the 18 rows left (and B1b sympy's last rows) run after B1b ends (`share_scan.py run b1b sympy__sympy`, completed rows skipped), then the report again. B1 sqlalchemy was killed at the 2 GB cap (listed, not retried).
- 03:54Z share_scan done (B1b sympy 6 of 24 rows; B1 sqlalchemy killed at the 2 GB cap, no rows): 1,599 rows, figure computed for 1,533, 45 within 2 points of 90% (B1 24 = 12 pairs × S/F: datasette 10, pylint 8, xarray 4, seaborn 2; B1b 10: pylint 5, sphinx 3, seaborn 1, xarray 1; B3 11: sphinx 5, xarray 3, sympy 2, pylint 1); 17 below 90, 28 at or above. results/audit/share_scan.md d7fe1772, .json 97c508d0. share_check.py (committed before its numbers): the recomputed shortcut agrees with the stored ValueRTS entry on every row with a figure (B1 1,083, B1b 164, B3 285) except pylint-4492 (closed); share_check.json 5234336c. No near-threshold B3 row is on a re-recorded instance map. Rows without a figure: the selection returned earlier (pytest configuration change 20, map commit not in the tree's history 20 B3 rows, files no longer parse, data files).

## 2026-12-18 04:47Z-05:25Z: the user's decisions on the pylint figure, B3 map commits, Track C's B1b reader

**Track C's B1b reader (decision 3)** 04:47Z, v26_eval.py 7e9da70a (copied to ~/devmap-v26 and the regen root):
`b1b_rows()` also reads B1b sympy's own v2.5.1 rows (results/b1b/rows.w*.jsonl, format .../2.5.1, status ok). Read:
294 rows, 24 sympy (all included), no id twice; B1b sympy had written 24 of its 25 instances. The three disk-freeze
instances (20428, 23117, 24152) are recorded as "pending its disk-freeze rerun" while their live row is the recorded
freeze row (same secs as results/disk_freeze_20261216.json): no selection, not counted; selected once the rerun row is
the live one. Track C's next pass (05:00Z) took B1b sympy up with it. share_scan.py f47e9968: no row read twice.

**B3 rows on a re-recorded map (decision 2, option a)**:
- b3_mapcommit_check.py 4342fcab -> results/audit/b3_mapcommit.json/.md e8dc5fb3 (commit title cut to
  "results/audit/:" by a quoting slip; content as named): 13 instances, 31 rows (23 counted); every pair of commits
  has the same parent and differs only in .dc-engine/ files (1-6 files). Excluded: none.
- v26_eval.py 9b3b3416: a row listed there is selected at the map's own commit (`base_commit_used`,
  `base_commit_stored`); lanes/b3_mapcommit_run.sh 9c28556c started 04:53Z: Track C's 6 sample rows again (earlier
  records kept in v26eval/b3/superseded-20261218), then all 31 into v26eval_mapcommit.
- **STOP (user's rule) 05:17Z**: at the map's own commit 22456 and 22714 are identical; 21379 amazon-q (raw 2069 vs
  stored 2070: stored-only test_demidovich.py::test_limits_simple_4aa; selected 2059 vs 2060) and 22402 OpenHands
  (stored-only 1, new-only 4; selected 639 vs 636) still differ; visible misses equal on both. The full-suite result
  seen at the row's own commit is gone. Likely cause: the map was re-recorded (12-14/15), so its content is not the map
  the stored rows were selected with (that file no longer exists). Stopped: the lane's shell ended (pid 181943), the
  sample unit left to finish its two remaining rows; the all-31 phase not started. Waiting for the user.

**"Not in history" refusal**: v26_rerun.py b7b4899d (Track E: a selection whose reason is the map's commit "not in
the current history" makes the entry `not_valid` and the row status "not valid", counted nowhere; B3 at the map's own
commit as above; the wider tree-path rename, tested on 2 pylint redo maps: 11 tree-path ids missing -> 0);
regen_run.py fc92245b (`_compare` result "not valid"). The Part 2 runner is not written yet: it gets the same refusal
when written, before it runs. Stored rows: mapcommit_scan.py ec8cff01 -> results/audit/mapcommit_scan.json/.md
ba39fbb1/4da78463: B1 608 and held-out 300 rows have their map at the pair's parent; B1b 294 at the instance's own
"fixed version with its tests" commit, each map older than the row's saved selections (none re-recorded after its
row); 0 stored entries anywhere carry the not-in-history reason.

**Pylint correction (decision 1)**:
- Symmetry check treepath_tools.py a4030762 -> results/audit/treepath_tools.json/.md: ValueRTS and traditional are
  affected (both select from the v2.5 redo map in trees/vo-v2.5); testmon not (its redo ids are in vo-v2.5.1, renamed
  by the redo before the cut; all 50 plain-run testmon databases name the universe's tree); NameRTS, EkstaP, TDAD
  select no tree-path id (B1 v2.3.2 and B1b v2.3.2 rows keep no raw selections; the redo re-ran them on all 50 pairs).
- pylint_rescore.py f43cbc7b/9a5fa038/0309f0e4, lanes/pylint_rescore.sh cfc2cda5: run 05:10-05:14Z in the regen root
  (v2.5.1 src), side slice, the regen runner's hooks (wider rename, ValueRTS's selection from the stored selections
  file), each pair's own stored map. Check: first pass stopped on 31cf98e81f24 F (759 -> 757 for 3 tests: one is in
  tests/test_self.py, which F edits, selected under both scorings); the check fixed to leave out edited test files
  (9a5fa038) and run again: 50 rows, 200 entries, 122 changed (78 ValueRTS, 44 traditional), 0 stops, missed and
  visible misses equal everywhere.
- Applied 05:15Z: 39 rows to results/b1/pylint/valuerts-v2.5.1/superseded.jsonl ff853ca3, the re-scored rows counted
  in rows.jsonl bc73df7f (`rescored_20261218`); check 438d131c; before/after pylint_rescore_ba.md 672570fe.
- Before/after: pylint ValueRTS mean 41.829 -> 41.349, median 32.525 -> 31.945; traditional mean 66.364 -> 66.054,
  median 100 -> 100; all B1 (1,216 v2.5.1 entries) ValueRTS 35.767 -> 35.728, median 18.225 unchanged; traditional
  74.688 -> 74.662; misses and visible misses unchanged.
- Reports: lanes/rescore_reports.sh 2fa83430 regenerated VALUERTS_V25, STATS (+stats.json), COMMON_SET,
  IMPORT_TIME_SPLIT (+json, csv), ABLATION_V251, SCORING_VISIBLE, audit/part1.json, old ones as dated copies; all
  changed, several also from data changed since they were last written (12-09 to 12-17), so
  lanes/rescore_reports_base.sh d055cb37 regenerates them on a scratch copy with the pre-re-score pylint rows to
  isolate the re-score's effect (results/audit/rescore_reports_effect.txt).
- Track C's own scoring (v26_eval.py) has no tree-path rename: its pylint entries carry the same artifact on every
  configuration. Identity is not affected (it compares raw selections with tree paths stripped, and visible misses).

## 2026-12-18T07:38Z user's second answer of 2026-12-18 (B3 map commits, reports, status)
### B3 rows on a re-recorded instance map: not comparable (user, 2026-12-18, second answer)

- 31 stored B3 rows (13 sympy, sphinx and xarray instances) were selected with an instance map that was recorded again on 12-14/15. The map's commit and the row's commit differ only in tool cache files (results/audit/b3_mapcommit.md).
- 24 of the 31 have a stored ValueRTS selection. The other 7 were not reproduced, so they have no selection to compare.
- Track C selects them at the re-recorded map's own commit: the 6 sample rows in its own folder, the other 18 in `v26eval_mapcommit` (lanes/b3_mapcommit_rest.sh).
- Labelling in the identity section: "not comparable: the stored row's own map no longer exists (instance map re-recorded 12-14/15)". They are neither matched nor failed. The identity count is over the comparable rows, with the non-comparable count beside it and each row's selection difference listed (results/audit/b3_mapcommit_identity.md).
- They stay in the gate's cost and benefit figures, flagged ‡, because each configuration is compared with off on the same map.
- Stop rule for these rows: a verdict change (complete against incomplete, visible rule), or a selected difference above 1% of the universe. Smaller differences are listed.
- Track E keeps every row's every-switch-off entry beside it (`rerun_off_entry`) and marks these rows `map_rerecorded`. V26_RESULTS.md lists each one with the stored v2.5.1 entry, off on the same map, and v2.6.0, flagged ‡, and keeps them out of its check.
- Two recordings of the same sympy source (commits that differ only in `.dc-engine/` tool files) gave maps that differ slightly. At the map's own commit, 4 of the 6 sample rows still select 1 to 8 tests differently from the stored row, and none changes its verdict.
- In the two rows looked at, the difference is in the functions recorded per test, not in its fixtures. (The map stores functions, classes and fixtures per test; it has no list of files read.)
  - 21379 (amazon-q): `test_demidovich::test_limits_simple_4aa`, selected before, has none of the 5 functions the patch edits in its new record (582 functions, 5 standard fixtures, none in an edited file).
  - 22402 (OpenHands): the 4 tests now selected (`test_assumptions::test_issue_6631`, `test_elliptic_integrals::test_F`, `test_operator::test_operator_inv`, `test_operator::test_unitary`) record `arg.eval` in complexes.py, which the patch edits. `test_complexes::test_transpose`, selected before, no longer records an edited function.
  - The old maps no longer exist, so their records cannot be read.
  - Likely cause, not confirmed: sympy's result caches (`cacheit`), which make whether a function runs depend on what ran before it in the same process.

### Reports regenerated with all current data (user, 2026-12-18)

- Generators as in lanes/rescore_reports.sh, run on the side slice. Every changed file's old version is kept beside it, dated.
- The three disk-freeze B1b sympy instances (20428, 23117, 24152) are named as pending their rerun. Until the rerun lands, the rule of 2026-12-17 applies: the timed-out tool's entry is an error and left out, the other selections are counted as stored, and their timings are in no time figure.
- The reports are regenerated again when the reruns land.

Commits: 84222dab 1b8cb23a d8874a62 (the other 25 rows, run from 07:30Z in tmux b3mcrest), eb0d9129 5039da5d (gate table), 37065913 7a6b5d98 (Track E), 6c836ec6 0b179af3 (freeze wording).

## 2026-12-18 08:45Z exploratory X5-X9 (user: "exploratory, decided after the main results were seen")

- PLAN.md section 6 (8c50bd3f) fixed every definition before any number; script stats_x59.py 2dd8b22c, then d3d20f2c (B1b cases with no reference failing test left out of X5/X6 as the plan says; Track C map paths relative to the work folder), 76caccf9 and 4f7a04fe (map-size cut for X8's file sizes at 120 MB, so the 2 GB unit is not killed; a syntax slip in 76caccf9 fixed in 4f7a04fe). Side slice 2 GB, started with MemAvailable >= 8 GB.
- Numbers: results/stats/explore_x59.json; text: STATS.md between <!-- X5-X9 --> markers. Held-out reported like the rest; nothing chosen from it.
- X8 is partial for B1 dask (30 of 100 pair-scenarios) and xarray (84 of 100): Track C's main-slice queue (overnight/v26c_extra.list) runs dask now, then xarray; recompute X8 when both are in. X8's file sizes are lower bounds where the map is over 120 MB (all sqlalchemy).

## 2026-12-18 09:50Z Track C ended; near-final gate table committed

- V26C: end at 09:45:32Z. v26c-write wrote the near-final table (title as the user set it); committed V26_GATE.md b7446ef8, gate.json 3487c64e. Measured B1 1216/1216, B1b 181/184 (3 pending), B3 84/84. Every row ships by the rule except F2 and default+F2 (over (b), optional mode, off by default); made incomplete 0 everywhere.
- v26c-explain-run was OOM-killed at its 6G unit (09:45:21Z, peak 6.0G) on the 4th picked pair (dask done 2, sqlalchemy 0950f18cd3 done, then killed). Not retried (the main loop's rule). The per-fix explanation section lists the picked pairs left unexplained. Rerunning needs more memory than the approved 6 GB or a change to the script: NEEDS USER.
- B1B FREEZE RERUN started 09:46:11Z (20428, 23117, 24152); gatefinal waits for its done file.

## 2026-12-18 13:20Z final gate table

- B1B FREEZE RERUN done 13:13:56Z, exit 0, all three ok (20428 12459 s, 23117 12317 s, 24152 11376 s); the freeze rows are kept beside the reruns. gatefinal ran v26c-b1b-sympy-final (exit 0) and v26c-write-final (exit 0) at 13:15Z.
- 21 cells changed (gate_final_diff.txt): B1b rows 181 -> 184 everywhere; B1b mean time share base 44.4 -> 43.8, every fix's B1b change in pp the same (F2 and default+F2 +10.0 pp); identity B1b 184 checked, all matched after the rename; peak-memory list +2 units, and the 12-17 v26eval-select-b1-sphinx unit dropped out because the journal no longer holds it (its 2,048 MB row stays in V26_GATE.near-final.md).
- Tag condition (user): no complete case made incomplete (made incomplete 0 for every configuration, B1b 0 of 184), no fix crosses the ship-rule line (verdicts identical). Tag waits for the user.

## 2026-12-18 13:40Z reports regenerated after the three B1b disk-freeze reruns

- rescore_reports.sh 95efbeb1 (fixed first: 6fbdbbfa keeps X5-X9, which stats_explore's write dropped, and never overwrites a dated copy; 95efbeb1 compares explore_x59.json); stats_ab.py d63d06ae: the freeze sentence follows the rows read; STATS.md written again.
- Before/after: results/audit/reports_20261218_ba2.md. No Holm flip; B1b testmon/NameRTS/EkstaP each +1 instance run, missed counts unchanged; B1b sympy traditional-mode median % time 87.9 -> 26.2 (22 -> 25 rows timed, 11 of 25 run the full suite). X8 complete (dask, xarray 100 of 100).

## 2026-12-18 14:10Z explain step rerun; F3 and version-control values; table fixes

- Explain: v26_explain.py ff0dd570 (run-pair, queue, compact loader), lanes/v26_explain_pairs.sh f9419d61: 6 pairs left (4 sqlalchemy F3/default, then 2 sqlalchemy F2), one 6 GB unit each, peaks 2.5-2.7 GB, all equal to Track C. The 12 "not explained yet" lines were these 6 pairs (each listed under two configurations); dask 7751beb218 was explained before the 09:45Z kill.
- Gate table 0c586664 / gate.json 65fa9272: explanations; B1 sphinx F2-left causes link MISS_DIAGNOSIS_SPHINX.md (v26_write.py 8436c53e); __version__ table on all 12 projects with other version values (v26_f3version.py 68d77f9d, bd1933db; f3_version.json 1fe0cb5f); peak-memory list keeps earlier gate files' units (v26_write.py, after the journal dropped 14). No ship-rule or identity cell changed.
- F3 study results/v26/F3_VCS_VALUES.md: base export has no .git, so dask __git_revision__ is None there and a hash in the tree; flagged in all 20 dask pairs with a snapshot, adds 0 tests (no reader). Real clone (f3real.py c6f4f726): F3 = off in 4 pairs x 2 states. sqlalchemy's 4 pairs: release commits editing tracked __version__; the 5,900 tests are by-name readers (DBAPI __version__). No code change proposed for VCS values (F3 does not select on every commit); waiting for the user.

## 2026-12-18 15:30-16:10Z — the tag (user: "F3 ships as it is ... Go for the tag") and the queue after it

- 15:40Z V26_ROUND.md e745d521: release decision before the tag (default set F1,F3,F5,F6; F2 optional; F4 dropped;
  final gate table 9b011524 then 0c586664; F3's three known limits: git-derived versions treated as run-varying, dask's
  `__git_revision__` always flagged, readers of a dunder found by name).
- 15:43Z devmap-v26d: a7ebd14b "v2.6.0: version string (no other change from cff3f9e9)": impact.VERSION still read
  2.5.1, which the harness writes into every row's format and version (as v2.5 did in 91cdb645).
- 15:44-15:49Z suite at a7ebd14b, side slice: 385 passed, 3 skipped with PROVISO_FIX unset and with "".
- 15:52Z **proviso-v2.6.0 = a7ebd14b** (v26-round fast-forwarded to v26-default; tag and both branches pushed).
  record.py identical at both tags. release.json ac6a61c6. Track D in V26_ROUND.md 907e3f75. Frozen again from here:
  no src change for any reason without the user's go.
- F3/F5 tests (results/v26/f3f5_tests.txt 7ca1b283): test_changed_version_is_seen_with_f3_only and
  test_helper_name_from_a_library_matches_only_without_f5 fail on proviso-v2.5.1 and pass on proviso-v2.6.0 (6 of 9
  of the two files fail on v2.5.1; 9 of 9 pass on v2.6.0).
- ~/devmap-v26d/research/v2: b1.py, pipeline.py, heldout_b1.py, abl251.py, recwatch.py copied from eval-pc (Track F
  imports them from the v2.6.0 worktree; src untouched).
- 15:56Z lanes/b3tm_after.sh 4e61f3fc: the B3 testmon rerun had exited 1 at 13:13Z without running (`--unit=b3tm-run`
  reached b3_testmon_rerun.py as its argument: the script's name was inside $U). Fixed, and the lane now checks
  main.window before taking main_rerun.lock (it held the lock while waiting, which would have blocked Track F).
  Restarted in tmux b3tm2; it waits for main.window to go (after Track F).
- 15:57Z **lanes/after_tag.sh f801326f started (tmux aftertag)**: main.window opened ("Track E and Track F"), so
  NameRTS's isolation queue starts no new run (nrisof-pvlib, started 15:53:47Z before the window, finishes). Track E side
  queue (B1 without sympy, sqlalchemy, dask, xarray; held-out; B1b and B3 without sympy) started; main queue (B1 sympy,
  sqlalchemy, dask, xarray, B3 sympy, B1b sympy) after the NameRTS run. B1 xarray and dask moved to the main slice:
  Track C's selections of both were killed at the 2 GB side cap. Then the every-switch-off check over all Track E rows
  (any difference not on a re-recorded B3 map stops before Track F), the go file, the two timer loops that start side
  units (miss_causes_run.sh, nrlog_sweep.sh) paused with SIGSTOP between their units for Track F's duration, one Track F
  block per project, main.window removed at the end.

## 2026-12-18 16:40Z: items d and e prepared (user, 2026-12-18 "go ahead and prepare them now")
- Item 1 (answer): a7ebd14b differs from the gate-table commit 72496f9b by two commits, not only the version string: cff3f9e9
  (the switch reader: PROVISO_FIX unset means the default set F1,F3,F5,F6) and a7ebd14b (VERSION 2.5.1 -> 2.6.0). Under
  src: 2 files changed, 55 insertions, 7 deletions (impact.py, importstate.py). Track C passed every switch string
  explicitly ("", "F1", ..., "F1,F3,F5,F6", "F1,F3,F5,F6,F2"), which both readers treat alike, so no measured selection
  depends on the change.
- Regeneration (lanes/regen_lane.sh dd2ae28c, 9f727d38):
  - every mode waits before each pair while a Track F block is open (trackf_block.sh or a trackf-* unit);
  - stage2auto (tmux regen2a): after overnight/trackf.go, checks every 30 min: nrlog_compress plan b1b-sympy 0
    candidates and projected C: free >= 12 GB (each to-run target at its kind's largest trial pair: testmon 173 MB,
    NameRTS 106 MB, re-recorded map 68 MB; need less the virtual disk's slack, from C: free). At 16:26Z: 63 testmon,
    64 NameRTS, 57 maps, need 22.6 GB, slack 45.3 GB, C: free 31.0 GB -> projection 31.0 GB: holds. Then stage 2 on
    the side slice;
  - deferred (tmux regendef): the 36 pairs killed at the 2 GB side cap, main slice (MemoryMax 6G, CPUQuota 100%, nice
    19, CPUWeight 1, idle IO, OOMScoreAdjust 1000), under main_rerun.lock, after after_tag.done, nriso_full.done and
    stage 2; tag suffix -s1d; a 6 GB kill goes to results/audit/regen_deferred_main.txt and an alert, not retried.
- Part 2 (part2_run.py 5682890d, lanes/part2_lane.sh f353383a, b1.py 768fe16b B1_IDS, tmux part2):
  - own work folder ($W/part2/work: maps, outcomes, testmon and NameRTS data recorded fresh; clones, SWE envs and locks,
    held-out envs, overnight/ linked), own results folder ($W/part2/results: inputs linked, rows real), worktrees at
    proviso-v2.5.1 and proviso-v2.6.0 with eval-pc's harness; held-out from root-v251h with the held-out lane's frozen
    harness (~/devmap-v251-heldout) plus B1_IDS as in 768fe16b (networkx and boto3 ran from 6de5486's copy; here the
    held-out copy as well);
  - per case: v2.5.1 step (the benchmark's harness, PROVISO_PHASES=1), then v2.6.0 step: valuerts_only (own recording)
    for B1 and B1b; v26_rerun.py selection on the step-1 map for B1-H and B3 (no ValueRTS-only mode for B3 or the
    held-out offline harness; record.py equal at both tags);
  - three workers, longest first; one case per project or SWE repo at a time; MemAvailable >= 8000 MB; part2.pause;
    waits while a Track F block is open; PROVISO_WORKERS 4 per case; caps as each lane (24G B1/B1b, 5120M B1-H, 4G
    B3); a failed or killed step is recorded and not retried;
  - collect: rows copied to results/audit/part2/rows, summary.json (ValueRTS v2.5.1 vs v2.6.0 per case, the 7 covered
    re-run entries, refused not-in-history entries as not_valid), PART2.md, phases.py part2;
  - gate: after_tag.done, nriso_full.done, no b3tm_after.sh, no regen_lane.sh, no main.window; holds main_rerun.lock;
    then the sqlalchemy ablation once as slot_1216 set it (14G, one CPU, side.lock, quiet slot).

## 2026-12-18 17:35Z: Track E's v2.6.0 column is PROVISO_FIX unset; Part 2 smoke test (user, 2026-12-18)
- Track E's "v2.6.0" column already ran with PROVISO_FIX unset at the tagged commit: release.json v2.6.0 -> null,
  v26_rerun.env_of removes the variable, and the tagged impact/importstate _fixes_on reads it at each call (unset: the
  default set). Nothing switched, nothing rerun.
- Check on the first finished project, B1 pvlib (v26_unset_check.py; results/v26/unset_vs_explicit_pvlib.json): a
  throwaway Track E run with PROVISO_FIX=F1,F3,F5,F6 (V26E_TEST_OUT=$W/tri/v26e-explicit, main slice 2G, one CPU, nice
  19) against Track E's own: 100 pair-scenarios (50 pairs, S and F), 100 identical, 0 different ("v2.6.0" and "check").
- Part 2 smoke test (part2_run.py smoke, 5c00be4b): B1 loguru 83c9d118 (rank 5, not in the sample), side slice (2G,
  CPU 5, idle, one recording process), throwaway PART2_HOME=$W/tri/part2smoke (removed after; log kept at
  ~/proviso-logs/part2-smoke-20261218.log). v2.5.1 step 711 s, v2.6.0 step (valuerts_only, own recording 92 s) 102 s,
  collect and phases.py part2 ran. Map, testmon database and NameRTS cache recorded fresh; nothing written outside the
  throwaway folder but overnight/inflight records. No runner problem found; nothing fixed. Every tool's selection and
  miss count as stored; universe 1497 against 1498 stored: test_filesink_rotation.py::test_time_rotation_reopening_native
  failed in the fresh base run ([True]) and in S ([False]), a clock-dependent rotation test, left out as any test failing
  in the base run. Not exercised: the B1-H, B1b and B3 paths, and v26_rerun as a Part 2 step.

## 2026-12-18 17:55Z: Part 2 smoke cases for held-out, B1b and B3 (user, 2026-12-18)
- Environment rule applied to Part 2 itself (part2_run.py 24c8f8b4): B1b and B3 cases never install into a live SWE
  environment; each case gets a fresh cp -a copy in the Part 2 work folder, taken under the live lock (waiting while a
  job uses it, as regen_run._swe_copy), and takes the copy's own lock; swe/repos copied once; swe/ in the work folder is
  real (the folder set up at 16:35Z linked the live swe/: that link removed before any write). Smoke mode also copies
  the project's clone and waits during Track F blocks. B1 and held-out runs change neither venv nor clone (checked
  after the loguru and packaging cases).
- lanes/part2_smoke.sh 5550e182 (tmux p2smoke): held-out now; B1b pallets__flask-5014 and B3
  pallets__flask-4045::lite/20250207_aegis_o3mini only after after_tag.done: a side-slice unit would slow Track E's side
  queue (same CPU) and hold off a Track F block's 5 quiet minutes, so no window exists before Track F ends.
- Held-out packaging f4c6fa75 (rank 23, not in the sample), side slice, throwaway folder:
  - first run: v2.5.1 step ok (605 s); v2.6.0 step exited 0 in 0.4 s with no row: v26_rerun --ids matches held-out
    and B1 ids on their first 12 characters, the runner passed the full hash. Runner fix 6d3e4cfb: 12-character ids for
    the held-out v2.6.0 step, and any step that ends 0 without writing its case's row now counts as failed (rc 99,
    alert). B1 v2.6.0 goes through valuerts_only (prefix match, worked); B3 matches full ids (correct as passed);
  - second run (17:39-17:49Z): both steps ok, offline in NETNS2; every tool's selection and miss count equal to the
    stored row (universe 63808; ValueRTS 0 selected, EkstaP 63808); v2.6.0 and its check equal (raw_equal) in S and F.
  - Folders removed; logs ~/proviso-logs/part2-smoke-heldout-packaging{,2}.{log,out}.

## 2026-12-18 18:10Z: rows planned against rows written, everywhere (user, 2026-12-18)
- Track F: already had it. after_tag.sh compares each project's planned items (trackf.items) with trackf.done_keys()
  after every block; an incomplete block runs again, twice at most, then an alert and Track F stops.
- Part 2: had it since 6d3e4cfb (a step that exits 0 without its case's row: rc 99, alert, not retried).
- Track E: did not have it. after_tag.sh read only each item's exit code and, before Track F, whether a rows file
  existed; v26_rerun.py logs an error on a row and goes on, so an exit 0 could hide missing rows. Added beside the
  running after_tag.sh (its running copy cannot be changed): v26e_guard.py fb9e3b56 (planned: v26_rerun's own row
  lists less B1 and held-out rows with no scenario to redo; written: ids in both configurations) and lanes/v26e_guard.sh
  b2eb437c (tmux te-guard): every item that exits 0 is checked; fewer written than planned -> alert and the item
  appended to overnight/after_tag.failed, which after_tag.sh reads before Track F (Track F then does not start).
  Checked at start: B1 pvlib 50 of 50, B1 pygments 52 of 52. Exit 4 on an unfinished item (loguru 39 of 50), 0 on pvlib.
- Regeneration: did not have it. lanes/regen_lane.sh 2d51916b: a pair that exits 0 without adding a row to
  regen_rows.jsonl or regen_rescore.jsonl counts as failed (alert, left for review, the lane's failure count).
- Found on the way: part2_run.py, part2_lane.sh and part2_smoke.sh alerted into overnight/nightwatch.alerts, not
  ~/proviso-logs/nightwatch.alerts, the file the night watch reads (fixed 11481570, 11c8e5e0, 1d0cdf97). Only the
  smoke lines of 17:28-17:49Z went there; no other job's alert. Waiting lanes restarted on the new files with nothing in
  flight (regen2a, regendef, part2; p2smoke as ~/proviso-logs/bin/part2_smoke_b1b_b3.sh, B1b and B3 only).

## 2026-12-19 04:35Z: Track F after Track E's check, by class (user, 2026-12-19)

- User's decision: Track F starts when Track E ends without holding for the check rows, provided every differing row
  is (a) identical after the tree-path rename, (b) identical selection with another field differing, or (c) a
  selection differing by at most 1% of the universe with the same verdict under both rules. A row outside these, or
  any changed verdict, holds Track F and goes to the user.
- v26_report.py (2e0776e9) classifies every differing check row (re-recorded B3 maps included) and lists it in
  V26_RESULTS.md; `v26_report.py classes` exits 5 when a row is outside (a)-(c) or a verdict changed. It also gives
  complete counts under both rules. Copied into ~/devmap-v26/research/v2, where after_tag.sh runs it.
- lanes/trackf_gate.sh (d94f1347, tmux trackfgate, started 04:15Z): holds main_rerun.lock from its start, so nothing
  takes the main slice between after_tag.sh's exit and Track F; puts main.window back within a second when
  after_tag.sh removes it on the held-check path; runs `classes`; then Track F as after_tag.sh's part b (copied
  unchanged), loops continued, main.window removed, after_tag.done made. Any other after_tag.sh failure is left
  for the user. Tested on a simulated after_tag.sh (window absent 0.55 s, lock held throughout).
- At 04:20Z: 34 differing rows (a 22: B1 pylint; b 10; c 2: B3 sphinx-11445 enginelabs 1 of 1851, sympy-21379
  amazon-q 1 of 9848 (re-recorded map)); no verdict changed.

## 2026-12-19 04:40Z: user's item 2 (stored data only, side slice)

- v26_switch_one.py (43dacd1b): one row's selection per switch alone in Track E's test mode (rows to a throwaway
  folder, Track E's scratch tree of the repository, no SWE environment changed). B3 pylint-4492 sweagent
  claude-3.5-sonnet (not in Track C's sample): off/F3/F5/F6 select 1240, F1 alone and the default set 1077; F1
  removes one import-state key (5 -> 4) and 163 tests in 16 files; session-level collection failure, so the visible
  rule shows it in any selection and the original rule counts the 163 tests left out. Reported to the user; nothing
  else done with it.
- sphinx-11445 enginelabs: the stored v2.5.1 selection had tests/test_ext_intersphinx.py::test_inspect_main_url,
  every rerun since (Track E's check, and off/F1/F3/F5/F6/default now) does not. Its map entry's only link to the
  change is a read of tests/test-server.lock (written by sphinx's test HTTP server, not in git): most likely the file
  was in the tree when v2.5.1 selected. sympy-20801: base_outcomes.json was re-recorded on 12-14 17:07Z (B3 sympy
  reruns); the three rows scored on 12-09 kept the old durations (1526.33 s), Track E reads the new (1422.42 s).
- v26_heldout_shares.py (35307f51) -> results/v26/HELDOUT_SHARES.md (ae462dc2). Reporting only.
- C: question: ~/proviso-logs/bin/vhdx_log.sh (tmux vhdxlog, read only) logs the virtual disk size, ext4 used and C:
  free every 15 min to ~/proviso-logs/vhdx.log.

## 2026-12-19 05:00Z: follow-ups (user, 2026-12-19)

- pylint-4492 and F1 (v26_why_one.py fef91c68, throwaway folder): the key F1 removes is `pylint.config:PYLINTRC`
  (`find_pylintrc()` at import). Base export without top-level files (F1 off): PYLINTRC = None; working tree:
  <tree>/pylintrc; with F1 the export has pylintrc too and the two differ only by location. An artefact of the base
  copy, as the user expected.
- v26_fewer.py (226b6d62) -> results/v26/FEWER_THAN_OFF.md (a06d258a): 35 Track E scenario rows select fewer under
  v2.6.0 than off (B1 none; held-out s3transfer 1; B1b xarray 1, pylint 19; B3 pylint 14); one removes failing tests,
  pylint-4492 (whole-session failure). To be rerun when B3 sympy and B1b sympy rows are in.
- HELDOUT_SHARES.md (1ded1170) with the other tools; V26_ROUND.md 67451a4c: held-out release-merge cost through F3,
  nothing changed (frozen; held-out not used for choices).
- Regeneration stage 2: if the 12 GB projection does not hold once vhdx.log shows how the virtual disk grows, propose a
  reduced stage 2 (random sample, seed 20261217, ids committed first, sized to fit) to the user instead of waiting.

## 2026-12-19 06:00Z: fewer-than-off rows, one selection per switch (user, 2026-12-19)

lanes/fewer_switch.sh (78eeb9a4), v26_switch_one.py (024eea3b), throwaway copies in ~/proviso-work/v2/tri/fewer-switch/,
side slice. Pylint rows drawn with random.Random(20261217).sample(sorted 19 rows without a Track C record, 3).
- held-out s3transfer e4c1f404a22e F: **F5** removes 2 (tests/unit/test_tasks.py::TestTask::test_repr, ::test_transfer_id).
  Changed import-time names s3transfer.futures:get_context and s3transfer.tasks:start_as_current_context are imported from
  botocore.context; the test file imports botocore's get_context itself, which matched the package's name without F5.
- B1b pydata__xarray-5731 R: **F5** removes 14, all in xarray/tests/test_computation.py. Changed names
  xarray.core.parallel/pycompat:is_dask_collection come from dask; the test file does `from dask import is_dask_collection`.
- B1b pylint-5730 R (297 removed), B3 pylint-4492::test/20240728_sweagent_gpt4o A (165), B3
  pylint-4970::verified/20240820_honeycomb A (205): **F1** alone in each; the one import-state key F1 drops is
  pylint.config:PYLINTRC, as pylint-4492's first case.
None of the five shows another switch or another key; no failing test is removed in any of them.

## 2026-12-19 09:20Z: second held-out probe, walk conditions (user, 2026-12-19)

The rule choices in results/HELDOUT2_RULE.md (B1-H = the original six; the mechanical reading of "developed or debugged
on"; the 40-of-50 pre-check) are agreed as written. The probe (heldout2_select.py) yields only to jobs that are actually
running, not to overnight/abl251.pending: a Track F block (its step is stopped when a block opens, since a block waits
for 5 quiet minutes with no other unit, and the candidate is probed again from the start afterwards), and any other
active job unit (Track E, the testmon reruns, NameRTS isolation, regeneration, Part 2, side jobs). Side slice 2 GB, not
raised: a candidate that cannot install, collect or be timed there is "needs the main slice to probe" (the user decides
at the end) and the walk moves on. A side-slice suite time within 30% of 600 s (420-780 s) is "to be re-timed on the main
slice", not rejected. At most rank 150; stop at the first two that pass. Clones single-branch, blobs on demand (no depth
limit: the 50 qualifying commits need the first-parent history before the fixed date); a rejected candidate's clone and
environments removed at once; the walk stops if C: falls under 15 GB. Nothing runs on any candidate beyond the probe.

## 2026-12-19 10:40Z: side jobs before a Track F block (user, 2026-12-19)

- 10:04Z: the gate paused miss_causes_run.sh and nrlog_sweep.sh itself and started Track F (block dask, 10:04:57Z).
  mc-b1b-251 had ended on its own (it wrote MISS_CAUSES.md); nothing was stopped by hand, the gate did not give up, and
  no restart of Track F was needed. The user's go to stop the idle mc-b1b-251 was therefore not used.
- The second held-out probe (heldout2-probe) is stopped until Track F ends (its idle unit counts as another unit for
  trackf.py's settle); agreed by the user. Restart after after_tag.done.
- **Standing rule (user, 2026-12-19):** before a Track F block, a side loop may be paused and a side unit stopped when it
  is idle and holds no case in progress; both are resumed when Track F ends. A unit with a case in progress is never
  stopped: wait for it or ask the user. If the gate gives up and removes main.window, Track F is restarted through the
  gate with the same checks (every differing Track E row in class a, b or c, no changed verdict), recorded here.

## 2026-12-19 11:40Z: Track F's settle could never be quiet (harness fix 9f555ab9)

Block dask (try 1, unit trackf-20261219T100457) waited in settle from 10:04:57Z to 11:32Z without measuring anything:
trackf.others() counted wsl-keepalive.service and the tmux server's scope (app-tmux.slice/run-*.scope since the 12-16
resume), neither of which ever ends. trackf.py now ignores those two (the load-average check stays). The stuck unit was
stopped by hand at 11:32:50Z (settling only: no row, no timing started); the gate's loop counted it as try 1 and started
try 2 (trackf-20261219T113251) with the fix, which settled and is measuring. dask has tries 2 and 3 left.

## 2026-12-19T12:24Z PLAN.md section 8 (exploratory, decided after the main results were seen)
- Definitions committed first (PLAN.md f0672ffd, addendum 8a 0bab8c0e), then the scripts (stats_causes.py 3061f845,
  stats_nrpub.py c9c2b9df, stats_affected.py aa168384), before any number.
- Nothing is computed during Track F: its blocks run back to back and any extra unit or load holds or discards a block.
  lanes/part8_run.sh (1e550a5c, tmux part8) waits for after_tag.done with no trackf unit, then runs each step as a
  side-slice unit (part8-*, 2G, CPU 5, idle); heldout2's probe gives way to those units (_busy2).

## 2026-12-19T13:03Z Track F held between projects for plain Part 1 and Part 2 (user, urgent: tables before 04:00Z 12-20)
- trackf_block.sh (4b59f88d) waits before a block while overnight/trackf.hold exists; the gate calls it afresh per
  project, so the running datasette block is not touched. Hold set 13:02Z; it takes effect when datasette's block ends.
- lanes/part8_plain.sh (4ae1f034, tmux part8plain): in the hold, side slice, stored rows only: stats_affected.py write
  with PART8_PLAIN=1 (plain reference, per test and per file, every table marked "plain reference, fair variant
  pending"; r1 and r2 of the reconciliation), then stats_causes.py run and write, then Part 1 written again with the
  causes. At most 60 minutes from the hold taking effect; then it stops its own unit and removes the hold.
- The fair variant, Part 3 and r3 run after Track F as planned (part8_run.sh).

## 2026-12-19T14:01Z NameRTS isolation for B1 sphinx and sqlglot in a Track F hold (user, urgent)
- The plain section 8 run (13:36-13:37Z) held Track F for 30 s; loguru's block then ran and completed (50/50).
- Hold set again 14:01Z (overnight/trackf.hold); it takes effect when pvlib's block ends. lanes/nriso_hold.sh (4809ad5e,
  tmux nrisohold) then runs namerts_isolation.py b1 sphinx, then sqlglot, with nriso_full.sh's pools, interpreters and
  unit settings (main slice, 16 GB), holding main_rerun.lock; nriso_full.sh itself stays at its main-window gate and
  resumes per pair later. sqlglot is skipped if 52 x 135 s would take the hold past 5 h. After each project:
  nriso_quick.py project (a6ed985c) on the side slice, committed; then the pooled B1 NameRTS figures (isolated rows
  for the projects done), then the hold is removed.

## 2026-12-19T18:12Z Track F: testmon on pygments and sqlglot (user's decision)
- pygments' first block (17:18-17:56Z): 52 rows, the three ValueRTS settings timed; testmon failed on every row
  (package list differs: httpcore 1.0, httpx 0.29 in the shared venv since 2026-11-28 01:54Z, not in its database).
- Decision (user, 2026-12-19), option 1: trackf.py 1db75460: testmon not timed on pygments and sqlglot ("not timed:
  package list differs (audit 364e8a2d)", no time written); a row is complete on the three ValueRTS settings; try 1's
  rows count (pygments 52/52). The shared venv is not changed.
- lanes/trackf_gate2.sh (1767a024, tmux trackfgate2) takes over from trackf_gate.sh at the next boundary (old gate held
  before its next block, stopped there; no block interrupted), and before each remaining project runs trackf.py tmcheck PROJECT (one row, outside any block, on the main slice; results/trackf/tmcheck.jsonl). A project that fails is not
  started and is reported; pygments and sqlglot go on (testmon not timed there).
- After Track F: a make-up block timing testmon alone on pygments and sqlglot, not started before the user picks the
  way (environment copy without httpcore/httpx, or re-recorded databases).
- Reporting: every timing table with testmon states per project the environment testmon was timed in, and marks
  pygments and sqlglot until the make-up block is done (TOOL_ADJUSTMENTS.md row).

- 2026-12-20T08:19Z (user's choice, 2026-12-20): the miss-causes unit mc-b1b-251 (miss_causes.py run b1b, v2.5.1 checkout) stopped.
  It had sat idle since 07:22Z (0.16 s of CPU) waiting for the v2.5.1 ablation before its sympy case, which kept the
  quiet re-recording block (lanes/trackf_rerec.sh) from ever finding no other unit. It was before a case, not in one;
  its loop was paused first (SIGSTOP) and is continued after the block; records are per pair, so the loop's next pass
  does the case.

- 2026-12-20T09:24Z (user, 2026-12-20): datasette's temporary folder is B1's tmpfs one, `TMPDIR=/dev/shm/proviso-tmp-datasette`, for
  every tool on datasette (also recorded in results/TOOL_ADJUSTMENTS.md). Every B1-side job set it (b1run.sh,
  lane251.sh, e2e_main.sh, miss_causes_run.sh); Track F did not (trackf_block.sh passes only HOME and PATH), so its
  datasette recordings wrote SQLite fixture databases to /tmp on the virtual disk: ValueRTS 1,431 s, repeated at
  1,432 s on 12-20 (per-file sum 5,270 s; test_permissions.py 1,037 s against 17-42 s with tmpfs). trackf.py 5711929c
  sets it in setup() for datasette, so every step and child inherits it, and rows name it (tmpdir). The suite, the
  ValueRTS recording and the testmon recording are timed again in one quiet block (trackf_rerec.sh, reason given in
  the rows); the earlier rows stay. Track F's datasette selection rows ran no tests (selection only; testmon's
  selection is `pytest --co`, collection only, and datasette's conftest writes nothing at collection), so none is redone.
  No other project had a temporary-folder or similar test-environment setting in B1 that Track F lacks.

- 2026-12-20T09:35Z (user, 2026-12-20): NameRTS isolation release rule: the 20 GB condition withdrawn. After the datasette block, a compression pass (finished B1 logs; the case just ended), then the trace main part and both simulations BEFORE NameRTS isolation (priority: datasette, trace, NameRTS), then NameRTS one case at a time: each case its rows pushed, its own logs compressed (nrlog_compress.py case, d62672dc), C: and virtual-disk free space recorded (~/proviso-logs/nriso_disk.jsonl); hold if C: under 12.5 GB or C: fell more than 0.5 GB in a case. lanes/nriso_ctl.sh; night_queue.sh is stopped at its wait so the trace main part need not wait for nriso_full.done. 12 GB rule unchanged.

## 2026-12-20 12:05Z: cloud handover, first hour (decisions and faults)
- Priorities (user, 11:30Z): trace rows first on the cloud (cloud/slot.sh: trace jobs take CPUs first; a waiting job never holds the lock), NameRTS takes the rest; B1 NameRTS pairs in 4 processes side by side per project (namerts_isolation.py NRISO_IDS/NRISO_TREE/NRISO_ASIS), B1 large trace in 3 chunks.
- Faults of the check script, all mine, fixed and the checks run again: run()/pairs() lost (c43ba12b), _finish calling itself (be5c69dd), 900 s default suite timeout cut sympy, dask, sqlalchemy and SWE sympy (d85dde99: 3,600 s, the suite limit); test ids holding the tree path (flask, pylint) compared without it (ee012f35).
- Trace inputs missing on the cloud at first: $W/v26rerun (Track E's stored selections) and uv's editable-build cache (SWE pytest's original version). 19 traced scenarios not reproduced for that reason were kept aside (rows-*.stored-missing-1.jsonl, not used); both inputs copied and verified; rows reproduce since (pytest B1b 7/7, B3 8/8).
- NameRTS on the cloud: every pair failed ("not under project root": /home/thnam is a link there and NameRTS takes the root from the real working directory). Error records kept aside (*.home-link-error-1.json). Replacing the link by a bind mount was refused by the permission check; instead the cloud NameRTS jobs run with the work folder's real path (3ffaf231).
- B1 sqlglot: the check differs (~160 optimizer/executor tests fail in the check's run on the cloud); a plain run and the check's own settings on those two files give the PC's stored result on both machines. Third run started 12:02Z; the PC keeps sqlglot until it is explained.
- B1 datasette: the check's run collected 847 of 2,798 tests on the cloud: not explained yet; the PC keeps it.
- SWE pylint: 3 tests differ in pass/fail on one pair after the id fix; the PC keeps it.

## 2026-12-20 12:45Z: cleanup before the WSL restart (user go)
Deleted (19.8 GiB): /tmp temp, scratch git copies and pytest temp; __pycache__/.pytest_cache inside work trees that no environment points into; ~/.cache/uv/archive-v0, ~/.cache/pip, ~/proviso-scratch; 483 work trees of the projects whose cloud equivalence check passed (B1 pygments pvlib loguru sphinx seaborn, held-out packaging urllib3 fsspec s3transfer networkx, SWE xarray pytest sphinx seaborn in b1b-/b3-), except trackf* trees (timing), mc (PC miss-causes loop), trees an environment installs from, and any tree written in the last 2 h; the isolation runs' NameRTS caches (nr-cache-iso, -isocheck, -isomeasure-*) of those projects. The run's other NameRTS caches (nr-cache, nr-cache-fix, nr-cache-blacklist, nr-cache-asis-check) were kept: the main runs' caches are B3's base recordings (clean_candidates.py reads them) and reruns read them. List: ~/proviso-work/v2/cleanup-20261220.plan.json.
Compressed, not deleted: the plain NameRTS logs of B1 sqlalchemy/sphinx/xarray/dask, B1b non-sympy, held-out and B3 non-sympy (nrlog_compress.py groups b1-rest, b1b-other, 7632eef5; manifest 5b120124, 0 mismatches). B3 sympy's unattributed logs stay plain (6.38 GiB).

## 2026-12-20 16:45Z: after the WSL restart (user compacted the disk)
- Restarted per RESUME_20261220.md (resume_all boot service, nw_resume, cloudhandover2, cloudpull, monitors). The cloud had little to do from ~12:50Z to 16:14Z: the handover runs on the PC, so the verdicts of sympy (pass), SWE sympy (pass), sqlalchemy (differs) and dask (fault) were not acted on until 16:14Z.
- B1 xarray check: the cloud's suite crashed in libhdf5 (SIGSEGV, 0 outcomes, kernel log). B1 xarray runs with B1_BIND_CORE on the PC; the check runs again on one CPU (EQUIV_CPU, 02cbbbb7). First result kept as *.unbound-1.
- B1 sqlalchemy check: 6,402 ids differ only by the SQLite version in the test class name (3_54_1 PC, 3_55_0 cloud: the two uv builds of CPython 3.12.16 bundle different SQLite); pass/fail differs 0. Not moved (the rule is a pass); for the user.
- B1 dask check: the suite hit the 3,600 s limit on the cloud (no verdict). Stays on the PC.
- PC trace: the side step of 10:23Z failed for every B1b/B3 unit (cloud_moved import) though marked done; lanes/trace_pc_rest.sh (8bb7285c, a294da8a) runs the PC's remaining units: B1 dask, sqlalchemy (main, 6G); B1b/B3 flask, pylint (side). First start passed the side properties as one argument (IFS); the B1b pylint unit ran without the side limits (it finished; trace only, 0.65 GB); fixed and restarted.
- Datasette Track F suite (R20261220T115631Z) cause: open-file limit. trackf units run with the user manager's soft limit 1024 (DefaultLimitNOFILESoft=1024); B1's units set LimitNOFILE=65536. At 1024 the suite stops with pytest INTERNALERROR (Errno 24) after ~840 tests (exit 3); at 10240 it runs 2,798 with 2 failing (ds_suite_diag.py 013281d5/a5202adb; outputs in results/trackf/ds_suite_diag). The cloud check (ssh/tmux, 1024) failed the same way. testmon at 1024 still records all 2,853 executions. Not re-recorded (user).

## 2026-12-20 17:20Z: open-file limit 65536 (user, 2026-12-21 message)

- Track F units (trackf_block.sh, trackf_gate2.sh, trackf_gate3.sh, trackf_rerec.sh) run with LimitNOFILE=65536, as
  B1's units had; datasette's plain-suite recording stopped at the 1024 default (INTERNALERROR, Errno 24 after 842
  tests). Its two valid recordings (v2.5.1, testmon) are kept; the suite is re-recorded in a quiet block
  (after_trace_main.sh). Track F now keeps each block's pytest output and exit code (WORKD/pytest-out, row fields
  pytest_rc / pytest_out, nofile).
- Cloud: every job unit (cloud/cjob.sh) and every equivalence check (cloud/equiv_one.sh) at 65536. Checks rerun:
  sqlglot, datasette, dask (alone: 4 CPUs declared).
- Cloud: the PC's exact CPython builds (3.12.16 / 3.13.18, 2026-11-24, SQLite 3.54.1, OpenSSL 3.5.9) copied to
  /home/thnam/pc-python (sha256 of every file equal) and put under nrbench-venvs/sqlalchemy, nrbench-venvs/pylint and the
  9 swe/envs/pylint-dev__pylint__* only (nothing was using them; originals in ~/cloud-queue/pcpy/*.orig). Every other
  cloud environment keeps the cloud's build. Spelling packages as the PC's (aspell 0.60.8.1-1build1, aspell-en
  2020.12.07-0-1, dictionaries-common 1.29.7, enchant-2 2.3.3-2build2, hunspell-en-us 1:2020.12.07-2, libaspell15,
  libenchant-2-2 2.3.3-2build2, libhunspell-1.7-0 1.7.2+really1.7.2-10build3; languages en, en_AU, en_CA, en_GB, en_US).
  Flask path normaliser fixed (fa2470d0). Checks rerun: sqlalchemy, B1 pylint, SWE pylint, flask.
- Self-driving cloud: cloud/autodrive.sh acts on verdicts and starts NameRTS isolation and the trace on the cloud; the
  PC's cloud_handover.sh only reports, pushes and keeps pc-hold markers while a PC unit of a project runs.
- Trace before the check passes (PLAN 10d.1): the PC's main trace loop stopped after B1 dask (the unit in progress
  finishes); 3 sqlalchemy rows on the PC, then the cloud repeats them once its ids match.
