# WSL restart plan (2026-12-03): 25.4 GB cap -> 28 GB

Why: the running WSL VM still has the old cap (`free -m`: 24,844 MB total). `C:\Users\Admin\.wslconfig` already holds
`memory=28GB`, `swap=4GB`, `processors=12` (set 2026-11-29); it takes effect only when WSL restarts. Windows host
before the restart: 31.8 GB total, 2.6 GB free, of which the WSL VM (vmmemWSL) held 20.6 GB; no Windows program above
1.1 GB (largest: Memory Compression 1.2 GB, claude 1.0 GB, a second vmmem 0.25 GB). With 28 GB for WSL, Windows keeps
about 3.8 GB.

Nothing is restarted until every run below has stopped at a pair boundary and everything is pushed. The restart itself
is run by the user (`wsl --shutdown` in Windows PowerShell), not by Claude.

## A. What was running before the stop (2026-12-03 ~16:50Z) and how each one starts again

Start order after the restart: A1, then A2, then A3, then A4 (each line is one command, run in WSL as user `thnam`).
Unit names, tmux names and log files are the ones used before, so every log continues.

### A1. Loggers and guards (no reaction to a run ending)

| # | tmux | What | Start command |
|---|---|---|---|
| 1 | loadmon | load average log (`load.log`) | `tmux new-session -d -s loadmon "bash ~/proviso-logs/bin/loadmon.sh >> ~/proviso-logs/load.log"` |
| 2 | memmon | memory log (`mem.log`) | `tmux new-session -d -s memmon "bash ~/proviso-logs/bin/memmon.sh >> ~/proviso-logs/mem.log"` |
| 3 | sidewatch | side-lane guard (`sidewatch2.sh`): MemAvailable < 4 GB pause side lanes (side.pause), < 2 GB freeze side units; unit b1 > 18 GB pause side lanes (b1.mempause); disk > 80% pause | `tmux new-session -d -s sidewatch "bash ~/proviso-logs/bin/sidewatch2.sh >> ~/proviso-logs/sidewatch.log 2>&1"` |
| 4 | recwatch | recorder watch | `tmux new-session -d -s recwatch "cd /home/thnam/proviso-dev && RESCORE_RESULTS=/home/thnam/proviso-dev/research/v2/results PROVISO_WORK=/home/thnam/proviso-work/v2 nice -n 5 python3 research/v2/recwatch.py watch >> /home/thnam/proviso-logs/recwatch.log 2>&1"` |
| 5 | progress | progress.json every 30 min, committed and pushed | `tmux new-session -d -s progress "bash ~/proviso-logs/bin/progress_loop.sh >> ~/proviso-logs/progress.log 2>&1"` |
| 6 | b1memfine | unit b1 memory every 5 s (`b1memfine.log`) | `tmux new-session -d -s b1memfine "bash ~/proviso-logs/bin/b1memfine.sh"` |
| 7 | b1, b1b | `tail -f` views of b1.log and b1b.log (optional) | `tmux new-session -d -s b1 "tail -f ~/proviso-logs/b1.log"`; `tmux new-session -d -s b1b "tail -f ~/proviso-logs/b1b.log"` |

(The tmux sessions `heldout` and `b1v25` held only `sleep infinity`; they need not be recreated.)

### A2. B1 sqlalchemy (main slice, unit b1) and its watchers

Before: `rm -f ~/proviso-work/v2/sqlalchemy/b1-stop-sqlalchemy` (the stop file set for the restart; with it, b1.py stops
before its first pair).

| # | tmux | What | Start command |
|---|---|---|---|
| 1 | sqlalane | the lane: unit b1, 1 worker, 4 recording processes, CPUs 0-5, v2.5.1, CPUQuota 1200%, MemoryMax 24G, nice 10 | `tmux new-session -d -s sqlalane "bash ~/proviso-logs/bin/capped.sh b1 ~/proviso-logs/b1.log /usr/bin/taskset -c 0-5 /usr/bin/env B1_WORKERS_sqlalchemy=1 PW_sqlalchemy=4 B1_VER=2.5.1 /bin/bash ~/proviso-logs/bin/b1run_v25.sh 50 sqlalchemy"` |
| 2 | sqlarestart | restart rule (worker RSS > 9 GB in a pair's last phase: stop at that boundary, relaunch in a fresh process); writes overnight/sqla.done as a file only at the real end | `tmux new-session -d -s sqlarestart "bash ~/proviso-logs/bin/sqla_lane.sh"` |
| 3 | sidebind | side lanes on CPUs 6-8, unit b1 on 0-5, every 30 s, until sqla.done is a file | `tmux new-session -d -s sidebind "bash ~/proviso-logs/bin/sidebind.sh"` |
| 4 | stallwatch | stall report (never kills) | `tmux new-session -d -s stallwatch "bash ~/proviso-logs/bin/stallwatch.sh sqlalchemy"` |

### A3. B1 xarray beside sqlalchemy (unit b1x)

Before: `mv ~/proviso-work/v2/overnight/beside.end ~/proviso-work/v2/overnight/beside.end.restart-20261203` if the stop
left one (beside2.sh writes it when xarray's unit ends; beside3.sh refuses to start while it exists, and after_sqla3.sh
would take it as "xarray beside sqlalchemy has ended"). beside3.sh removes xarray's stop file itself.

| # | tmux | What | Start command |
|---|---|---|---|
| 1 | beside | `beside3.sh`: unit b1x, 1 worker, CPU 9, 4 recording processes, v2.5.1, MemoryMax 5632 MB, no swap, nice 10; guard: b1 + b1x (anon) > 19 GB pause xarray between pairs (b1-pause-xarray), < 18 GB lifted; at sqlalchemy's real end, xarray stops at its next boundary and beside.end is written | `tmux new-session -d -s beside "bash ~/proviso-logs/bin/beside3.sh"` (after unit b1 is active) |

### A4. Waiters for what follows (they react to sqla.done as a file, beside.end, xarray's end)

| # | tmux | What | Start command |
|---|---|---|---|
| 1 | aftersqla4 | the queue after sqlalchemy (section C; replaced after_sqla3.sh on 2026-12-07) | `tmux new-session -d -s aftersqla4 "bash ~/proviso-logs/bin/after_sqla4.sh"` |
| 2 | visend | visible scoring rule for sqlalchemy and xarray at their ends | `tmux new-session -d -s visend "bash ~/proviso-logs/bin/vis_end.sh"` |
| 3 | misswatch | every new ValueRTS v2.5.1 miss reported and diagnosed (every 10 min) | `tmux new-session -d -s misswatch "bash ~/proviso-logs/bin/misswatch.sh"` |
| 4 | misscause | MISS_CAUSES every 2 h (side slice; waits at its gate for the v2.5.1 ablation) | `tmux new-session -d -s misscause "bash ~/proviso-logs/bin/miss_causes_run.sh; echo '[miss_causes_run finished]'; sleep infinity"` |

Side lanes: none to restart. TOOL_COST's side list finished (16:48Z); B3's patch download (`b3_fetch.sh`) finished before
the stop (section B). `overnight/side.hold` stays (set when sqlalchemy started; after_sqla4.sh removes it when
dask's window after sqlalchemy closes). The held-out lane's own check steps pass it (SIDE_HOLD_EXEMPT=1, 2026-12-07).

## B. State of each run at the stop

The planned restart did not happen as planned: at 2026-12-03 17:31Z the PC was switched off by accident (user; see
b1b/ENV_NOTES.md). WSL came back on 2026-12-05 with 28 GB; on request .wslconfig is back to memory=25400MB (backup
`.wslconfig.bak-20261205`), so the runs resume at the cap every earlier pair used.

| Run | ok rows | At the stop | Resumes at |
|---|---|---|---|
| B1 sqlalchemy (unit b1) | 8/50 | in pair 93b3ac6aba15, no row; folder moved aside as `93b3ac6aba15.interrupted-20261203T1731Z` (its map is not reused) | the first pair without a row (93b3ac6aba15, redone from the start) |
| B1 xarray beside (unit b1x) | 9/50 | stopped at its pair boundary after rank 8 (99a1ad2144cf, 17:25:20Z); beside.end written | rank 9 (5f47a0398665) |

Side lanes: none running at the stop. Lost: the interrupted sqlalchemy pair (about 1 h 28 min) and the time the PC was off.

From 2026-12-05 both runs and every helper are started by `~/proviso-logs/bin/resume_all.sh` (MODE now | boot |
dry-run), in section A's order, each only if it is not running already. The user unit `proviso-resume.service`
(enabled; WSL boot, after 30 s) runs `resume_all.sh boot`. It does nothing when unit b1 or b1x is already active, refuses
when WSL does not see about 24,844 MB (MemTotal 24,300-25,300 MB), moves an interrupted pair's folder aside (dask's
too), and once sqlalchemy has finished (`sqla.done` is a file; 2026-12-07) resumes the loggers and guards, the held-out
lane, the B3 starter and section C's queue (`after_sqla4.sh`, resumable by its done markers) instead of refusing. It writes
"RESUMED AFTER BOOT" (or "NOT RESUMED ...") to overnight.log; details in `~/proviso-logs/resume.log`. A heartbeat
(`heartbeat.sh`, tmux heartbeat) commits and pushes `results/HEARTBEAT.txt` every 30 minutes: time, units alive, ok
rows per B1 project; since 2026-12-07 also "waiting:", a lane step with no CPU for 30 minutes and no guard pausing it,
named with what holds it (`research/v2/stallcheck.py`; LANE WAITING lines in overnight.log).

## C. The queue after B1 sqlalchemy (user, 2026-12-07: the held-out and B3 lanes are never parked)

`after_sqla4.sh` (tmux aftersqla4), replacing `after_sqla3.sh`, in order:
1. When sqlalchemy really ends (`sqla.done` a file, no sqlalchemy lane): SQLALCHEMY_OOM.md and sqlalchemy's timing notes.
2. **The dask window.** dask's 3 pairs alone on the main slice with dask's normal setup (3 workers, 12 recording
   processes). Every other lane pauses at its boundary for that time: `overnight/main.window` (the held-out lane waits at
   its pair boundary and starts no check or run), `overnight/b3.pause` (B3 between cases), `side.hold` kept and each side
   unit frozen only once it is idle at its gate. No lane is ever forced: a lane not at its boundary after 90 minutes is
   reported ("not at their boundary after 90 min ... not forced; waiting") and waited for (user, 2026-12-07). B1 xarray
   stops at its own boundary (beside3.sh). dask starts once every lane is at its boundary. Each step is logged to
   overnight.log as it happens: "MAIN WINDOW: ... at its boundary after N min", "B1 DASK: pair ... started" and the
   pair lines, "MAIN WINDOW closes", and at about 5 and 15 minutes after the close which lanes have resumed. If B1 xarray has not finished, its rest (3 workers, CPUs 9-11) runs in this
   window too. **Estimate: up to about 1 h to reach the boundaries (a held-out pair or a B3 case in flight), then about
   2 h for the 3 pairs (dask's pairs: 7,061 s median, 7,981 s max, 3 at once); about 2-3 h in all.**
3. The window closes: the held-out lane and B3 go on, with workers by the existing rules (held-out: each project's
   check-pair peak, a third worker after xarray by third_worker(); B3: a second worker once xarray has finished).
   Side lanes released (side.hold removed); the B1b redo resumes (6 deferred pytest instances first). MISS_CAUSES (tmux misscause), stopped by the side-lane drop of 2026-12-06T17:42Z, comes back here at the lowest priority: each item waits while the B1b redo (tmux redorest) runs. Until then `overnight/misscause.after-sqla` keeps it off, at boot resume too (user, 2026-12-07). B1 sqlalchemy's
   NameRTS/EkstaP rerun (`sqla_rerun.sh`, waiting for dask3.done) starts by itself.
   B3's CPUs: `overnight/b3.cpus.<unit>` names them for b3_unit.sh (b3: the two least used of sqlalchemy's cores 0-5, chosen by `b3_rebind.sh` from an hour of `coremon.sh` per-core use; b3-w1: core 9 once B1 xarray is done; user, 2026-12-07).
4. NameRTS's isolation measurement, pilot and dask registry-keyword rerun (`nriso_main.sh`, tmux nrisomain) beside the
   lanes, under its 16 GB cap: each run starts only when MemAvailable is at least 18 GB and no window is open, holds
   main_rerun.lock for that run only, and is the first the kernel kills (OOMScoreAdjust 950). Every record carries
   "ran beside" (NRISO_TIMING_NOTE) and the reports say so. It stops before the full NameRTS rerun (the user's go).
5. **The quiet-machine window**: the main-slice TOOL_COST runs (`toolcost_main.sh`), then the end-to-end timing
   (`e2e_main.sh`), with the other lanes paused as in 2; sqla_rerun is frozen between its tool runs (main_rerun.lock),
   NameRTS's runs wait before their next unit. **When:** `overnight/quiet_window.at` - when the held-out lane is done and
   B3's non-sympy phase is done, or at its `latest` time (proposed 2026-12-13T00:00Z), whichever comes first; a line
   `now` starts it at once. **Estimate: about 15-18 h** (TOOL_COST about 8.6 h, one pair's time per project for
   sqlalchemy, xarray, dask, sympy and sqlglot; end-to-end about 6-7 h from the plain-run times, 3 pairs per project;
   up to 1 h to reach the boundaries).
6. `b1v251_queue.sh` last (limit reruns, B1b sympy, the sympy redo), once the held-out lane and B3 have ended.

The held-out lane no longer stops or refuses to start when sqlalchemy ends (`heldout_lane.sh`, 2026-12-07).

### Before 2026-12-07: `after_sqla3.sh`, in order:
1. SQLALCHEMY_OOM.md and sqlalchemy's timing notes; side lanes released (side.hold removed); the B1b redo resumes on
   the side lane (6 deferred pytest instances first).
2. After xarray beside sqlalchemy has stopped (beside.end): dask's 3 pairs alone on the main slice (dask's normal setup:
   3 workers, 12 recording processes), then the rest of B1 xarray with 3 workers bound to CPUs 9-11.
3. TOOL_COST main-slice memory runs (`toolcost_main.sh`): sqlalchemy, xarray, dask, sympy, datasette, sqlglot, one at a
   time, nothing timed beside them. A failed step in 2 or 3 is logged and the next runs.
4. Held-out projects in list order (networkx, boto3, packaging, urllib3, s3transfer, fsspec) after the no-change and
   "every tool ran" checks on networkx are reported; waits for `overnight/heldout.ready` (held-out harness dry-tested;
   not yet built).
5. B3, non-sympy cases first; waits for `overnight/b3.ready` (patches downloaded, B3 runner dry-tested; not yet built).
6. `b1v251_queue.sh` last (limit reruns, B1b sympy, the sympy redo).

## D. Post-restart checklist (one verification command each, run in WSL)

1. Memory WSL sees (expect about 24,844 MB): `free -m | sed -n 2p`
2. Boot service ran: `systemctl --user status proviso-resume --no-pager | head -5; grep RESUMED ~/proviso-logs/overnight.log | tail -1`
3. Units: `systemctl --user is-active b1 b1x` (both active)
4. Every helper (18 tmux sessions: section A's 16, plus heartbeat and the b1b log tail): `tmux ls`
5. Pairs started where expected: `tail -3 ~/proviso-logs/b1.log ~/proviso-logs/b1x.log`
6. Guards: `systemctl --user show b1x -p MemoryMax -p AllowedCPUs; taskset -cp $(systemctl --user show b1 -p MainPID --value)`
7. Heartbeat pushed: `git -C ~/proviso-dev log -1 --format='%h %s' -- research/v2/results/HEARTBEAT.txt; git -C ~/proviso-dev status -sb | head -1`
