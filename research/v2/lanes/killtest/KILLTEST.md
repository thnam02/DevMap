# Kill-order test on a throwaway slice (2026-12-06, 08:10Z)

The user asked (2026-12-06) to confirm that a B3 case in progress when sqlalchemy peaks is the first lane killed (after the
side lane), that the kill is detected and logged, and that the case is retried once later, on a throwaway test unit,
not a real lane.

Set-up (`run.sh`):
- A transient slice `b3killtest.slice` with MemoryMax 1500 MB and no swap, outside app.slice.
- Stand-in units holding memory, with the lanes' OOMScoreAdjust:
  - kt-side: 900, 250 MB
  - kt-b3: 800
  - kt-heldout: 700, 250 MB
  - kt-xarray: 500, 150 MB
  - kt-sqla: 200, 100 MB, then a peak of +700 MB in 50 MB steps
- kt-b3 has b3_unit.sh's properties (MemoryMax 4G, no swap, OOMScoreAdjust 800, OOMPolicy=continue). It runs the real
  `b3.run()` worker loop (`harness.py`, worker index 7, output in the test folder) on two fake instances:
  - fake-1's case holds 300 MB in a child process, as a pytest run would, until it ends.
  - fake-2's case returns at once.
- The peak starts when B3's case is in progress.

Output:

```
slice memory.max 1572864000 swap.max 0
b3case.ready heldout.ready side.ready sqla.ready xarray.ready
slice memory.current before the peak: 1085 MB
08:10:21.650 sqlalchemy stand-in peaks (+700 MB in 50 MB steps)
08:10:24.456 +2.8s kt-side: oom_kill 0 -> gone (unit inactive: its only process was killed)
08:10:26.193 +4.5s kt-b3: oom_kill 0 -> 1 (unit active)
unit states: side inactive, b3 inactive (run done), heldout active, xarray active, sqla active
===== harness log (B3's own lines)
2026-12-06T08:10:21Z case fake-1::test/kill: child holds 300 MB (as a pytest run) until it ends
2026-12-06T08:10:26Z case fake-1::test/kill: child ended with -9
2026-12-06T08:10:26Z B3: case fake-1::test/kill killed for memory (attempt 1); retried once later
2026-12-06T08:10:26Z case fake-2::test/kill: runs to the end
2026-12-06T08:10:26Z fake-2::test/kill ok broken 0; ValueRTS None/None missed 0 (0.0 s)
2026-12-06T08:10:26Z case fake-1::test/kill: runs to the end
2026-12-06T08:10:26Z fake-1::test/kill ok broken 0; ValueRTS None/None missed 0 (0.0 s)
2026-12-06T08:10:26Z B3 run done (guard pauses 0, 0 s)
2026-12-06T08:10:26Z b3.run(7) returned 0
===== killed.jsonl
{"id": "fake-1::test/kill", "instance": "fake-1", "step": "case", "attempt": 1, "kills": [{"t": 1796544626.040399, "task": "python", "pid": 27489, "memcg": "/wsl-user/distro-167/user.slice/user-1000.slice/user@1000.service/b3killtest.slice/kt-b3.service"}], "steps": {}, "logged": "2026-12-06T08:10:26Z"}
===== rows.w7.jsonl (id, status, attempt, reproduced)
fake-2::test/kill ok attempt 1 reproduced True
fake-1::test/kill ok attempt 2 reproduced True
```

Result:
1. **Kill order.** The side stand-in was killed first (+2.8 s), then B3's case process (+4.5 s). Held-out, xarray and
   sqlalchemy were not touched, and sqlalchemy's peak completed.
2. **Detection.** B3 saw the kill in its own cgroup's memory.events, wrote it to killed.jsonl with the kernel's kill
   record, and logged "killed for memory (attempt 1); retried once later".
3. **Retry.** The case was rerun after the next instance (attempt 2). Only that rerun became a row. The killed attempt
   is in killed.jsonl only.

Limits of the test:
- **This was an OOM inside one memory cgroup.** A machine-wide OOM picks its victim by the same rule. The kernel scores
  each process as its memory plus OOMScoreAdjust/1000 of the limit; for a machine-wide OOM the limit is RAM (24.8 GB).
- **So each step of the kill order is worth about 2.5 GB of RAM.** A process of a lower-scored lane is killed before a
  B3 process only if it is more than about 2.5 GB larger. For example, a 3.5 GB held-out worker beside a 0.5 GB B3
  process would go first.
