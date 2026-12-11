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
