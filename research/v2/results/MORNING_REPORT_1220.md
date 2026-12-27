# Morning report, 2026-12-20 (as of 02:14Z)

## Track F

- **Done (11 of 18):** dask, datasette, loguru, pvlib, pygments, pylint, seaborn, sphinx, sqlalchemy, sqlglot. Each ran in one try with exit 0, and no block was discarded.
  - pygments ran in two blocks (17:18Z and 17:56Z) on 12-19, which is within the testmon decision.
- **Running:** sympy, 16 of 50 rows. It spent its first ~55 min on the testmon recording run and now times about 16 rows an hour.
- **Left:** xarray (50 rows), then the held-out projects: boto3, fsspec, networkx, packaging, s3transfer, urllib3 (100 rows each).
- **Expected end:** sympy around 04:20Z, xarray around 06:00Z, Track F as a whole about **08:00-10:00Z**. This is uncertain because xarray and the held-out projects have no Track F time yet. sqlalchemy alone took 3 h 46 min.
- **After Track F, automatically, in this order:**
  1. the testmon make-up block for pygments and sqlglot (option a: environment copy, import check first), about 1 h;
  2. paper_checks.py, then PAPER_CHECKS.md;
  3. the B3 testmon reruns and NameRTS isolation;
  4. the shared trace;
  5. the rest of the queue.

## Testmon pre-checks per project (Track F environment)

| Project | Pre-check | testmon timed in |
|---|---|---|
| dask, datasette, loguru, pvlib | ran before the pre-check existed; rows rc 0 | own env / shared venv (datasette) |
| pygments | not timed (your decision, audit 364e8a2d) | make-up block, env copy without httpcore/httpx |
| pylint, seaborn, sphinx, sqlalchemy, sympy | valid | own env |
| sqlglot | not valid: package list differs (httpcore 1.0, httpx 0.29), as expected | make-up block, env copy |
| xarray, held-out | pending | - |

## Not timed, skipped, or waiting for you

- **Not timed:** testmon on pygments and sqlglot only, as decided. No project was recorded as not timed after failed tries.
- **Skipped:** nothing.
- **Waiting for you:** nothing blocks the queue.
  - FYI: `~/proviso-logs/bin/resume_all.sh` dates from 12-09 and knows nothing of Track F. I left it unchanged; `lanes/nw_resume.sh` covers tonight.

## Decisions taken (full list with times: results/NIGHT_WATCH_1220.md)

- 18:57Z: gate3 armed. It took over Track F at the seaborn->sphinx boundary at 19:17Z with no block interrupted. The night queue and the heartbeat job line also started.
- 19:15Z: fix to my own resume script. Its first check removed gate3's handover hold during seaborn's block. I set the hold again before the boundary and fixed the script; the handover then went cleanly.
- 19:54Z: fix to the heartbeat job line. heartbeat.sh rewrites HEARTBEAT.txt and was erasing it; the line is now added after each rewrite and pushed.
- 23:44Z: the sqlglot pre-check failed. Default applied: three ValueRTS settings timed, testmon not timed. This was already your decision; the gate's own check missed that because it ran from the wrong folder. Same outcome.
- None of the problem defaults (third failed try, disk under 12 GB, memory cap, ambiguous definition, 1% reproduction) were triggered. C: has 19 GB free.

## Results that change a number in the paper

- None tonight. Track F has written timing rows only; no timing table, paper check or simulation has been computed yet.
- The first new numbers will come from PAPER_CHECKS.md, after Track F and the make-up block.

## Scripts written and committed overnight (none run yet)

- paper_checks.py (adf0ca86)
- trackf.py make-up mode (cf393a6b, bd53ae7f)
- trace10.py (f0a59334), trace10_ident.py (f1fd3382), sim10.py (54efcf77)
- lanes/trace10_run.sh (60e98fa0, 66d80730)
- lanes/night_queue.sh (d891e34e), lanes/trackf_gate3.sh (a429bf3d)
- TOOL_ADJUSTMENTS.md make-up row (dc8fa7b9)
