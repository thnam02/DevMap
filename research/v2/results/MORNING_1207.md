# Morning report, 2026-12-07 (night of 2026-12-06/07; written 00:00Z)

Times are UTC (local = UTC+7). The night ran from about 17:45Z to 23:45Z. There was no restart: WSL has been up since
2026-12-05 about 17:09Z. One call from Windows into WSL timed out at 23:47Z and answered on retry; no lane was
affected. The tool stayed frozen at v2.5.1, with no change under src/. No lane waited on anything (heartbeat
"waiting: none" all night). The dask window has not opened: sqlalchemy is still running.

## a. Rows per project and end estimates

| Lane | Project | ok rows at 17:56Z | ok rows at 23:45Z | Of | Estimated end |
|---|---|---|---|---|---|
| B1 main (CPUs 0-5) | sqlalchemy | 24 | 25 | 50 | 25 pairs left: about 57 h at the earlier 8,200 s per pair (2026-12-09 about 09:00Z), about 83 h at the last two pairs' 11,900 s (2026-12-10 about 11:00Z) |
| B1 beside (CPU 9) | xarray | 35 | 38 | 50 | 12 pairs left at about 5,600 s: around 2026-12-07 18:30Z |
| held-out (CPUs 6-8, 10-11) | boto3 | 0 | 10 | 50 | 40 pairs left, 2 at a time at 4,148 s median: around 2026-12-07 23:00Z; then packaging |
| B3 (CPUs 3, 6) | 449 cases | 72 | 110 | 449 | see the daily line (section c) |

- progress.json's own estimates (sqlalchemy 17.8 h, xarray 5.1 h left) do not match the pair times; the estimates
  above are from the stored rows' pair times.
- **Slower pairs on the B1 lanes.** sqlalchemy's last two pairs took 10,898 s (8b3f58444cfc) and 12,818 s
  (1a0083657400), against 8,209 and 8,231 s for the two before. xarray's last four took 5,181-5,963 s, against
  4,581-4,896 s earlier. The slow pairs ran while B3 (since 14:58Z) and boto3's 2 workers (since 17:24Z) ran beside.
  B3's CPU 3 is one of sqlalchemy's CPUs 0-5. Every row carries its beside note. Nothing was changed.

### boto3's rows (2 workers, NameRTS one process, provisional)

| Pair | Pair time (s) | Pair peak (MB) | S: failing / ValueRTS selected of 1,537 / missed | F: same |
|---|---|---|---|---|
| 8367ea93808b | 4,843.7 | 2,273 | 0 / 0 / 0 | 0 / 0 / 0 |
| c810942ef93d | 4,145.6 | 2,348 | 0 / 0 / 0 | 0 / 0 / 0 |
| a0eb97d2bd10 | 4,078.5 | 2,351 | 0 / 0 / 0 | 0 / 0 / 0 |
| 7c4ea12f1336 | 4,056.8 | 2,355 | 0 / 0 / 0 | 0 / 0 / 0 |
| 22ba32b4b053 | 4,153.5 | 2,353 | 0 / 0 / 0 | 0 / 0 / 0 |
| 1ed03968e753 | 4,839.7 | 2,274 | 0 / 0 / 0 | 0 / 0 / 0 |
| 52040c72bf13 | 4,149.4 | 2,341 | 0 / 0 / 0 | 0 / 0 / 0 |
| b0ef46593f83 | 4,080.1 | 2,348 | 0 / 0 / 0 | 0 / 0 / 0 |
| 51cc771b0f04 | 4,053.3 | 2,352 | 0 / 0 / 0 | 0 / 0 / 0 |
| 79109820731d | 4,154.6 | 2,355 | 0 / 0 / 0 | 0 / 0 / 0 |

- No test fails in any of the 10 pairs, in S or F, so no tool can miss. ValueRTS selects no test in any of them.
- Pair peaks stay at 2,273-2,355 MB, inside the 2-worker band; the lane's 5 GB cap was not reached.

## b. ValueRTS misses

None overnight, on any lane: sqlalchemy's and xarray's pairs missed 0, boto3 had no failing test, and no
`HELDOUT MISS` was logged.

## c. B3 daily line (23:40Z)

> rows 110 of 449; error 1, not reproduced: SWE-bench log artifact 9, not reproduced: other 4, not runnable 5,
> reproduced 91; killed for memory (not results) 0; guard pauses today 0; sympy cases 0 of 140; ok 104;
> collect_failure session 12, files 3; inclusion: sphinx ran 19, counted 10; xarray ran 26, counted 15; pylint ran
> 25, counted 12; seaborn ran 21, counted 8; pytest ran 10, counted 8; flask ran 9, counted 0 (all 8 reproduced
> excluded: >10% failing at base and universe under 5 s); forecast counted 205 (190-216) outside the 140 unforecast
> sympy cases (rate 91/110; small sample, cases cluster by instance)

- All 110 rows have b3_format 2. The B3 unit started at 14:58Z, after the causal collection-failure test (87bf625,
  14:31Z), so every row since then, the night's 38 included, was written by it.
- Collection failures: session level 12, file level 3. The split per repository and per agent submission is in
  `results/b3/report.md`. It was last written at about 17:10Z, before the night's rows; I will regenerate it with
  the next report.

## d. Memory-guard pauses per lane (17:24Z-23:45Z)

| Lane | Pauses | When (paused - lifted) | Effect |
|---|---|---|---|
| held-out (boto3) | 3 | 17:31:26-17:35:50, 17:41:56-17:45:59, 18:33:03-18:35:04 | waited between pairs, 2-4.5 min each. The worker drop rule did not fire: never more than 2 within one hour |
| B3 | 0 | - | - |
| B1 xarray (beside guard) | 0 | - | - |
| B1 sqlalchemy (b1 > 18 GB) | 0 | - | - |
| side lanes | 1 | 17:33:02-17:36:02 (MemAvailable 4,070 MB) | paused between items |

No guard paused anything after 18:35Z. The lowest MemAvailable at a pause was 5,014 MB (17:41:56Z).

## e. The side-lane drop rule fired at 17:42:37Z (not reported at the time)

- guardpause.sh counted 3 pause events within an hour: held-out 17:31:26, side 17:33:02, held-out 17:41:56. Under your
  rule of 2026-12-05/06 ("more than twice in an hour: drop the side lane first and report"), it set
  `overnight/nrchain_f.stop`. No NameRTS side rerun was running.
- It is still waiting to stop the MISS_CAUSES runner (tmux misscause) between items. Its unit mc-b1b-23 has been frozen
  by the held-out lane since 17:24Z (2 workers), until xarray finishes. So the drop completes when xarray finishes,
  around 18:30Z today, and then "SIDE DROPPED" is logged. Main lanes, held-out and B3 are untouched.
- I did not report it at 17:42Z, because my overnight watcher did not look for "GUARD PAUSES" or "SIDE DROP" lines.
  It does now.

## f. Questions (none urgent)

1. **MISS_CAUSES after the drop.** When xarray finishes, the frozen runner is thawed and then stopped by the drop
   rule, instead of going on. Should it stay off, or come back when memory allows (after sqlalchemy)? Boot resume
   would restart it; I have changed nothing.
2. **B1b redo at the dask window's close.** The redo runs on the side slice and is not part of the drop (only the
   NameRTS side reruns and MISS_CAUSES are). It starts as planned when the dask window closes, unless you say
   otherwise.
