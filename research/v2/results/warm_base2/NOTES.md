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

On a timeout under load: no analysis step of the tool has a time limit that ends in a full-suite selection in the
code read so far (the 600 s limits in impact.py belong to the sqlglot ripple runner; covplugin.py waits at most 3 s
for child processes' coverage files at recording). The row is not a full-suite selection and records no reason, so a
"timeout, then full suite" note would not describe it. The cause is not known. Held for the user (22 December).
