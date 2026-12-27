# sqlglot (7f1cf60c88; targets tests)

## Planted bugs: 95 changes, 59 break tests (778 failing tests)

| selector | changes with a missed failure | failing tests missed | test time selected, mean (median) |
|---|---|---|---|
| retest_all | 0 of 59 | 0 | 100.0% (100.0%) |
| name_match | 41 of 59 | 713 | 11.9% (0.6%) |
| static_imports | 13 of 59 | 16 | 63.5% (100.0%) |
| file_coverage | 13 of 59 | 94 | 30.8% (6.1%) |
| testmon | 5 of 59 | 170 | 99.1% (100.0%) |
| func_only | 37 of 59 | 245 | 4.7% (0.0%) |
| func_file | 14 of 59 | 93 | 16.9% (5.2%) |
| proviso | 0 of 59 | 0 | 19.7% (4.5%) |
| namerts (provisional) | 25 of 59 | 91 | 50.9% (20.7%) |
| tdad | 56 of 59 | 743 | 1.1% (0.8%) |
| tdad_nocap | 45 of 59 | 418 | 47.3% (84.4%) |
| proviso_v2 | 0 of 59 | 0 | 19.7% (4.5%) |

End to end (plain s): full suite median 27.4; Proviso median 3.4, mean 7.0; faster on 80 of 95; selection median 1.56 s

## Real commits: 52 changes, 32 break tests (45 failing tests)

| selector | changes with a missed failure | failing tests missed | test time selected, mean (median) |
|---|---|---|---|
| retest_all | 0 of 32 | 0 | 100.0% (100.0%) |
| name_match | 13 of 32 | 18 | 14.6% (0.9%) |
| static_imports | 9 of 32 | 13 | 59.3% (100.0%) |
| file_coverage | 2 of 32 | 2 | 32.2% (5.9%) |
| testmon | 0 of 32 | 0 | 100.0% (100.0%) |
| func_only | 9 of 32 | 10 | 13.5% (1.2%) |
| func_file | 1 of 32 | 1 | 23.6% (6.1%) |
| proviso | 0 of 32 | 0 | 22.6% (7.3%) |
| namerts (provisional) | 14 of 32 | 19 | 46.7% (20.3%) |
| tdad | 29 of 32 | 39 | 0.9% (0.3%) |
| tdad_nocap | 19 of 32 | 24 | 37.6% (2.9%) |
| proviso_v2 | 0 of 32 | 0 | 22.6% (7.3%) |

End to end (plain s): full suite median 31.2; Proviso median 4.9, mean 9.7; faster on 43 of 52; selection median 2.08 s

*(provisional)*: NameRTS's numbers here are provisional until its set-up is verified against NameRTS's published results (results/NAMERTS_VERIFICATION.md, 2026-12-06).
