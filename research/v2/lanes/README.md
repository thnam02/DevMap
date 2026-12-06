# Lane scripts and guards (copies)

These files run the evaluation lanes from `~/proviso-logs/bin` on the PC, outside git. They are copied here because
they are part of how the results were produced (user, 2026-12-06). `lanes_sync.sh` keeps the copies in step: every
10 minutes it commits each file that changed, alone (tmux `lanes-sync`, started by `resume_all.sh`).

| File | Role |
|---|---|
| `resume_all.sh` | restarts every lane and loop after a restart of the machine or WSL |
| `b3_run.sh` | the B3 lane, one worker (non-sympy first; sympy only after the user's go, deadline 2026-12-18 00:00Z) |
| `b3_unit.sh` | one B3 worker unit: MemoryMax 4 GB, no swap, OOMScoreAdjust 800, nice 10, least busy CPUs |
| `b3_start.py` | starts B3's workers by the fit rule (MemAvailable above 8 GB at three checks in a row; worker 1 after B1 xarray) |
| `b3_daily.sh` | B3's line for the morning report (results/b3/DAILY.md, 23:40Z) |
| `heldout_lane.sh` | the held-out lane (workers by memory; pause rule on MemAvailable: below 5 GB, lifted above 7 GB) |
| `heldout_switch.sh` | moved the held-out lane onto its new script at boto3's pair boundary |
| `sidewatch2.sh` | the side lanes' guard (MemAvailable: pause below 4 GB, resume above 6 GB, freeze below 2 GB) |
| `beside3.sh` | B1 xarray beside sqlalchemy, and its guard (unit b1's memory.current + b1x's anon above 19 GB) |
| `guardpause.sh` | drops the side lane after more than 2 guard pauses within an hour |
| `sqla_lane.sh` | B1 sqlalchemy's lane (a fresh worker at a pair boundary when the worker's RSS is above its limit) |
| `heartbeat.sh` | HEARTBEAT.txt every 30 minutes, pushed (a rejected push is rebased and retried) |
| `lanes_sync.sh` | keeps this folder in step |

B3 workers also apply b3.py's own guard between cases (MemAvailable: pause below 5 GB, resume above 7 GB). Kill order
(OOMScoreAdjust): side lanes 900, B3 800, held-out 700, B1 xarray 500, B1 sqlalchemy 200. `killtest/` holds the
throwaway-slice test of that order and of B3's kill detection and retry (KILLTEST.md).
