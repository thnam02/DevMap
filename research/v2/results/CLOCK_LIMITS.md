# Time limits and the two clocks (WSL)

Written 2026-12-11 by hand, from a read-only check of the system log, timesyncd and the harness code. Nothing was corrected.

**The time limits are on the monotonic clock and were about 0 to 8% shorter in real time.** The 1,800 s and 3,600 s
suite limits (PROVISO_TEST_TIMEOUT), and every other `subprocess.run(timeout=...)` limit, are timed by the monotonic
clock. WSL's monotonic clock (clocksource tsc) ran fast against real time for hours at a time:
- 0 to 8.6% fast in the hours measured;
- about 4.9% fast over 10 Dec;
- about 0 in stretches with no clock steps.

So a limit fired that much earlier in real time. Four of the five B3 sympy suite timeouts ran 3,330-3,390 real seconds;
the one in a stretch with no steps ran 3,600.2 s. The limits and the clock source stay as they are for the rest of B3
sympy, B1b sympy and the second window (user, 2026-12-11).

**Which clock is right.** The wall clock (`time.time()`) is the reference:
- systemd-timesyncd keeps it on ntp.ubuntu.com, polling every 32 s;
- it steps back 0.4-3.6 s whenever the fast monotonic clock has pulled it ahead;
- it is never more than one step (at most 3.6 s) off real time;
- on 11 Dec it matched the Windows clock to 0.16 s;
- a 150 s monotonic sleep took 146.9 wall seconds (11 Dec 18:2xZ).

Which figures this touches:
- **Wall clock, accurate to about ±3.6 s:**
  - the harness's own durations: base_s, run_s, record_s, tool set-up and selection times, pair secs;
  - B3 step times;
  - end-to-end wall_s;
  - tool-cost step times.
- **Monotonic, overstated by the same 0-8.6%:**
  - pytest's own per-test durations (universe_s, test_s, call_s, fixture_s, the test part of FINISH_CHECK_TIME);
  - the held-out set-up secs.
- **Not affected:**
  - ratios within one run (time_share, test_s / universe_s);
  - memory figures.
- **From the second window on:** end_to_end.py, tool_cost.py and maps_v251.py write each duration on both clocks (`*_mono_s` beside the unchanged wall field).

**Backward clock steps by day,** from the system journal (realtime minus monotonic per entry, within a boot):

| Day (UTC) | Backward steps (≥ 0.05 s) | Of which ≥ 1 s | Total | Largest single step |
|---|---|---|---|---|
| 9 Dec (from 03:44Z) | 478 | 42 | −338.4 s | −2.11 s (03:44:50Z) |
| 10 Dec | 2,697 | 1,554 | −4,155.3 s | −3.56 s (13:17:58Z) |
| 11 Dec (to 18:12Z) | 694 | 401 | −1,169.1 s | −3.60 s (01:24:10Z) |

- One forward step: +0.74 s, 10 Dec 13:27:54Z.
- Step sizes: median 1.24 s, p90 2.49 s.
- Wall/monotonic ratio per boot: 0.998, 0.978, 0.949, 0.965.

**Gaps in the record.**
- The system journal only covers 9 Dec 03:44Z onward; older files were rotated away.
- Before that, the syslog copy shows clock corrections ("Clock change detected") in every logged hour since 27 Nov. Their sizes can't be recovered, because syslog has no monotonic time.
- There is no syslog at all from 3 Dec 17:31Z to 5 Dec 04:50Z (35.3 h).
- Breaks within the journal: 9 Dec 18:49-19:42Z, 10 Dec 10:40-10:42Z and 14:43-15:10Z (power cuts and restarts).

**Worst overstatement of a monotonic-timed interval** (9-11 Dec), and how early a limit could fire:

| Interval | Worst |
|---|---|
| 30 min | 158 s |
| 1 h | 313 s (a 3,600 s limit fired after ~3,290 real s) |
| 10,000 s | 853 s |
| 3.5 h | 1,071 s |
| 24 h | 4,912 s |
