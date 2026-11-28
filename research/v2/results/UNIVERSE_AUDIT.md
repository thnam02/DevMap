# Universe audit: P's plain run against ValueRTS's map

Read-only audit (2026-11-28) of the universe from P's plain run against the universe from ValueRTS's map, on every
finished B1 pair and B1b instance; and the failing tests each scenario dropped as "new tests".

- **universe (rows)**: tests in the map minus tests failing at P (and tests of files that fail to collect at P), `PL.universe_of`.
- **universe (plain)**: tests with an outcome in P's plain run (`base_outcomes.json`), same filter.
- **dropped**: failing tests of a scenario left out of the ground truth as "new tests" (not in the row's universe); **existed at P** = it had an outcome in P's plain run: a ground-truth error.
- Rows store per tool only counts, the missed tests and the skipped counts, not the selected tests: which of testmon, NameRTS, EkstaP and TDAD would have selected a dropped test cannot be read back; ValueRTS and traditional select from the map, which lacks it; run_all runs it.

| Set | Project | Pair | Universe (plain) | Universe (rows) | Identical | Only in plain | Only in map | Dropped failing tests (S/F/R) | Of which existed at P |
|---|---|---|---|---|---|---|---|---|---|
| B1 | sqlglot | 7f1cf60c88 | 1321 | 1321 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | f2b81bfb2d | 1321 | 1321 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 022bb41fc5 | 1321 | 1321 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | aa64321744 | 1321 | 1321 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | b7e515399a | 1320 | 1320 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 6aeb6a0ab7 | 1318 | 1318 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 3096a591d6 | 1315 | 1315 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | f8606fe8f9 | 1315 | 1315 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | f5dd70bff7 | 1314 | 1314 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | e1e0d2e52f | 1314 | 1314 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 818483464b | 1312 | 1312 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | af9915fa4c | 1311 | 1311 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 48beaa64b8 | 1311 | 1311 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 30958d6152 | 1311 | 1311 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 6de29fdce7 | 1311 | 1311 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 5b7b413451 | 1311 | 1311 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | d5d436bc32 | 1311 | 1311 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | e3ed74860f | 1309 | 1309 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | fc8178edd3 | 1309 | 1309 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | ee7567c86d | 1309 | 1309 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 971d004474 | 1309 | 1309 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 50d7ce4a98 | 1309 | 1309 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 51587ffdec | 1309 | 1309 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | c7957e8c86 | 1309 | 1309 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 74d8bec7dd | 1309 | 1309 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | a980f01713 | 1308 | 1308 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 47b94d424a | 1308 | 1308 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 7fb054f17f | 1308 | 1308 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | f337c70ee4 | 1303 | 1303 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | a7fcf9e07f | 1303 | 1303 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 5e6887adc8 | 1302 | 1302 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | fc4964bbe8 | 1299 | 1299 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 8a713b6e49 | 1299 | 1299 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | a6698b765b | 1299 | 1299 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 0ceaf1319e | 1299 | 1299 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | bffcdefc16 | 1298 | 1298 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | b65592b458 | 1298 | 1298 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | b12b50fc06 | 1298 | 1298 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 5fc93a9eab | 1298 | 1298 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 1d2a99b9cc | 1299 | 1299 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 268ad021b8 | 1298 | 1298 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 5fe5606b90 | 1298 | 1298 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 13463de608 | 1298 | 1298 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 06fdfb4d20 | 1298 | 1298 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 5cc5ef046e | 1298 | 1298 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | db3931c8ba | 1298 | 1298 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | fdc0339b21 | 1297 | 1297 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 49d6ed4366 | 1296 | 1296 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 15a77f1d89 | 1295 | 1295 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | c7778cf56d | 1295 | 1295 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | 5d997d94d8 | 1293 | 1293 | yes | 0 | 0 | 0/0 | 0 |
| B1 | sqlglot | cb5d8da1ba | 1293 | 1293 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pygments | a43b45dcf0 | 5339 | 5343 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | d8f14cb395 | 5339 | 5343 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 19c581704c | 5339 | 5343 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 9992e0992a | 5339 | 5343 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | bd225771e8 | 5339 | 5343 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 6a62df1d1f | 5339 | 5343 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | aabba32860 | 5339 | 5343 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | d3441d00a3 | 5325 | 5329 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 8549c5a796 | 5325 | 5329 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | bc57a65d61 | 5324 | 5328 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 82e3442fa3 | 5322 | 5326 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 2f0d713b39 | 5321 | 5325 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 6a7aa837d5 | 5320 | 5324 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 5b57beacc2 | 5319 | 5323 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 57c3727829 | 5318 | 5322 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 7a45519e88 | 5318 | 5322 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 5b7a089b15 | 5317 | 5321 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | f05190042c | 5316 | 5320 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | e1d0cd038c | 5315 | 5319 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 86ee7c61a5 | 5314 | 5318 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | ee289546df | 5308 | 5312 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 8c7866d226 | 5307 | 5311 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | b6aaaca75f | 5306 | 5310 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 9c436b34cc | 5304 | 5308 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 6c2cf2819a | 5304 | 5308 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 6ea4ac5192 | 5303 | 5307 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 1d0e749f63 | 5303 | 5307 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 38c6c59e3f | 5303 | 5307 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | f1a9151581 | 5302 | 5306 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 8882fe3238 | 5301 | 5305 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 7de59ba70c | 5301 | 5305 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 7701d32e46 | 5300 | 5304 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 8cc5e980a0 | 5300 | 5304 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 7c19615049 | 5301 | 5305 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | ce720cb816 | 5299 | 5303 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | c97c0b54f5 | 5298 | 5302 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 53750ec8de | 5298 | 5302 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 2cad264205 | 5298 | 5302 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 5b198488bb | 5298 | 5302 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | dab45b6e44 | 5297 | 5301 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | f7c11a0ff9 | 5297 | 5301 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 85ded1d005 | 5297 | 5301 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | ba6c1d6d6c | 5297 | 5301 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | a21449839c | 5295 | 5299 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | a0204f6906 | 5294 | 5298 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | fa42af4eba | 5294 | 5298 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 4a8a7b2c28 | 5295 | 5299 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 28e58aa93c | 5294 | 5298 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 312dd03faf | 5292 | 5296 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 857e46ae5b | 5291 | 5295 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 760627e545 | 5290 | 5294 | no | 0 | 4 | 0/0 | 0 |
| B1 | pygments | 328319ca34 | 5287 | 5291 | no | 0 | 4 | 0/0 | 0 |
| B1 | datasette | a8e13cc489 | 2844 | 2844 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | c435a80030 | 2844 | 2844 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 95dc7f9070 | 2844 | 2844 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | d0836ddedc | 2844 | 2844 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | e1a4e03635 | 2844 | 2844 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 7deb302aea | 2836 | 2836 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 8e17729ff3 | 2836 | 2836 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 90f2f1910f | 2836 | 2836 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 34a7c28ba3 | 2836 | 2836 | yes | 0 | 0 | 0/1 | 0 |
| B1 | datasette | aa8c2e36f7 | 2836 | 2836 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 5c9aa3e52a | 2835 | 2835 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 83cef452ea | 2831 | 2831 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | d9f9ed5027 | 2824 | 2824 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 287e8ba3b2 | 2823 | 2823 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | d9457d782e | 2822 | 2822 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 2588634358 | 2817 | 2817 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | b80535c48a | 2817 | 2817 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 29a2e6605d | 2808 | 2808 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 05ca128c02 | 2796 | 2796 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 8614bb7779 | 2772 | 2772 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 9bce2eec7c | 2749 | 2749 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | daf1989ebe | 2697 | 2697 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 9cdf95ac2c | 2693 | 2693 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 2eb2571fee | 2693 | 2693 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | caf238aac8 | 2688 | 2688 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | d2098e9f84 | 2677 | 2677 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 266eaddb73 | 2664 | 2664 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 926c6ed2cb | 2648 | 2648 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 6dd5297b34 | 2639 | 2639 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | df4c0fde0f | 2626 | 2626 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | faff4c8820 | 2611 | 2611 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 4bf30aaf8e | 2611 | 2611 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 27b7240f30 | 2611 | 2611 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 82ed8d47f9 | 2602 | 2602 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 920adc6880 | 2601 | 2601 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 374b194ff5 | 2567 | 2567 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 784695aea6 | 2565 | 2565 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | cca08d2886 | 2556 | 2556 | yes | 0 | 0 | 1/0 | 0 |
| B1 | datasette | 0c31778580 | 2545 | 2545 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 1538832830 | 2545 | 2545 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | b338c6f5f6 | 2545 | 2545 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 5e7cdaabbd | 2545 | 2545 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 92c7d4b608 | 2532 | 2532 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | f70edbfa60 | 2531 | 2531 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | e036907fc3 | 2457 | 2457 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 3f8d8417f6 | 2434 | 2434 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | d334539a1e | 2420 | 2420 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 628cec8f0c | 2420 | 2420 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | 506c4bb522 | 2384 | 2384 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | e429bd2efa | 2384 | 2384 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | c6ba7b3298 | 2376 | 2376 | yes | 0 | 0 | 0/0 | 0 |
| B1 | datasette | ceef351622 | 2376 | 2376 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 940b7cfea0 | 1446 | 1446 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | dcf42d9625 | 1446 | 1446 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 76355dd97c | 1446 | 1446 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 268bd3c163 | 1447 | 1447 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 9311c763bb | 1443 | 1443 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 83c9d11899 | 1498 | 1498 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 6af1cafaa2 | 1498 | 1498 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 80f05fd263 | 1497 | 1497 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 91e3646e8c | 1497 | 1497 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 3a901de465 | 1499 | 1499 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 46fd1b3c59 | 1499 | 1499 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 08e7ccc8c7 | 1500 | 1500 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 8c3c8e4544 | 1499 | 1499 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 636666265c | 1508 | 1508 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 620772ad02 | 1507 | 1507 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 11cc211966 | 1507 | 1507 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 31d02f046d | 1514 | 1514 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 280e584e94 | 1514 | 1514 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | ed0daf8b63 | 1515 | 1515 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | a486a6c004 | 1523 | 1523 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 296af975d8 | 1529 | 1529 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 06e0d3adfe | 1530 | 1530 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | a068c14ba6 | 1529 | 1529 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 5f3c3e9687 | 1500 | 1500 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | ab33cc0101 | 1500 | 1500 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 24c551305f | 1519 | 1519 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 57dbda17cf | 1519 | 1519 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | ef12cbbaf5 | 1519 | 1519 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | dfe9607a23 | 1519 | 1519 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | c490ce0534 | 1519 | 1519 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 7455a070e5 | 1521 | 1521 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 148da56181 | 1522 | 1522 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | b64e1d537f | 1522 | 1522 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | f3830e1cc6 | 1523 | 1523 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 3ace6db5a8 | 1524 | 1524 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 2f7007afcb | 1524 | 1524 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | b2a5f7328b | 1523 | 1523 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 258326b747 | 1529 | 1529 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | e17479bd07 | 1532 | 1532 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 7b6f6e3741 | 1533 | 1533 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 7748b6cde6 | 1538 | 1538 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | f64b9e37ab | 1540 | 1540 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | ab794fe877 | 1542 | 1542 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | bc2ec9abe9 | 1543 | 1543 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 8854a12c8a | 1558 | 1558 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 6219f2ffea | 1561 | 1561 | yes | 0 | 0 | 0/1 | 0 |
| B1 | loguru | 7608a014df | 1565 | 1565 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 2e789f7a4b | 1565 | 1565 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 8a4e85993a | 1565 | 1565 | yes | 0 | 0 | 0/0 | 0 |
| B1 | loguru | 92952b912c | 1565 | 1565 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | b4916e11dd | 1375 | 1375 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 4b25801587 | 1372 | 1372 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 40a213b741 | 1374 | 1374 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | ae7de9738e | 1374 | 1374 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 432c3b32bb | 1373 | 1373 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 9f5ac3f19d | 1370 | 1370 | yes | 0 | 0 | 0/1 | 0 |
| B1 | pvlib | c18c796705 | 1370 | 1370 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 0b6e1690a6 | 1369 | 1369 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 56911eea99 | 1369 | 1369 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 7e34a320c4 | 1371 | 1371 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 7fb818b43f | 1371 | 1371 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 665a076ca7 | 1371 | 1371 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 496b568199 | 1374 | 1374 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 1428b6b33b | 1374 | 1374 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 47b8df2ad5 | 1377 | 1377 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | cb8be87666 | 1378 | 1378 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 2093264f6f | 1378 | 1378 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | a89e3c46ca | 1379 | 1379 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | bedd9e13e3 | 1379 | 1379 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | f33be832ec | 1379 | 1379 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 3b352617b6 | 1381 | 1381 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 904faee333 | 1381 | 1381 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | e711e9e78d | 1381 | 1381 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 7b7e3c7b25 | 1381 | 1381 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 5be6b7f7a0 | 1381 | 1381 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 15d09111e2 | 1381 | 1381 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 3bc67a2389 | 1383 | 1383 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 49528aa33d | 1383 | 1383 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 6e6a71bd32 | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | d7023536c4 | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | e4d3aa4f30 | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 4ef2813867 | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 62535f8cf5 | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | b8c56c5e72 | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | c1633dfcc4 | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 908d3da1f8 | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 59d2e8ed7d | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | ded286719f | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 39867da0c6 | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 2aa17b4f0b | 1385 | 1385 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 73b828da98 | 1386 | 1386 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 41d6022c27 | 1387 | 1387 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | a994fb7e63 | 1388 | 1388 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 72404a872a | 1390 | 1390 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 74ded02044 | 1390 | 1390 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | bc67019578 | 1425 | 1425 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 258f78f61c | 1425 | 1425 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 5953f82f30 | 1421 | 1421 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | 90af1f286f | 1421 | 1421 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pvlib | b70fb0f70d | 1426 | 1426 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 0a1044b1d0 | 2000 | 2000 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 38b63ac1d9 | 1999 | 1999 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | c668682156 | 2016 | 2016 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 1e0844804b | 2016 | 2016 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 2bb1a44948 | 2016 | 2016 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 553fd50d7c | 2016 | 2016 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 5f26f32c8e | 2016 | 2016 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 512c8bee6c | 2016 | 2016 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 78666e488d | 2017 | 2017 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | e6cbd41e93 | 2017 | 2017 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | bf9056e227 | 2017 | 2017 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 21cf77eb4e | 2017 | 2017 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 9a6168d304 | 2017 | 2017 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | f98805e130 | 2022 | 2022 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | c23674554a | 2022 | 2022 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | cd7c012ea7 | 2023 | 2023 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 48473141e7 | 2024 | 2024 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 447124279d | 2025 | 2025 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 7422cf32b1 | 2025 | 2025 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 6faf5b4da5 | 2024 | 2024 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 7d6f3f230e | 2024 | 2024 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 77481a6e36 | 2025 | 2025 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 1812899d04 | 2026 | 2026 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | d396616db5 | 2027 | 2027 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | a0c180dbb0 | 2027 | 2027 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 0e406c1fa7 | 2027 | 2027 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 3356e5eac6 | 2027 | 2027 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | eb0cf8af6f | 2027 | 2027 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | ad14b5bf9f | 2027 | 2027 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | ed59632357 | 2027 | 2027 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | d69d13a459 | 2031 | 2031 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 25a0f9e03d | 2041 | 2041 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | b0c50ba7bc | 2041 | 2041 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | cb3f1a456d | 2037 | 2037 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 58092f5273 | 2037 | 2037 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | a964b20b3a | 2037 | 2037 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | eb1658e7ef | 2040 | 2040 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | 8a041aa957 | 2040 | 2040 | yes | 0 | 0 | 0/0 | 0 |
| B1 | pylint | d4ef72cf2f | 2042 | 2042 | yes | 0 | 0 | 0/0 | 0 |
| B1b | mwaskom__seaborn | 2389 | 860 | 860 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 2457 | 648 | 648 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 2576 | 648 | 648 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 2813 | 1193 | 1193 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 2846 | 1123 | 1123 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 2848 | 1125 | 1125 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 2853 | 1124 | 1124 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 2946 | 1158 | 1158 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 2979 | 1165 | 1165 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 2996 | 1178 | 1178 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 3010 | 1179 | 1179 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 3069 | 1211 | 1211 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 3180 | 1876 | 1876 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 3187 | 1878 | 1878 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 3190 | 1883 | 1883 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 3202 | 1879 | 1879 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 3216 | 1927 | 1927 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 3217 | 1928 | 1928 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 3276 | 2098 | 2098 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 3394 | 2225 | 2225 | yes | 0 | 0 | 0 | 0 |
| B1b | mwaskom__seaborn | 3407 | 2226 | 2226 | yes | 0 | 0 | 0 | 0 |
| B1b | pallets__flask | 4045 | 96 | 96 | yes | 0 | 0 | 0 | 0 |
| B1b | pallets__flask | 4074 | 96 | 96 | yes | 0 | 0 | 0 | 0 |
| B1b | pallets__flask | 4160 | 97 | 97 | yes | 0 | 0 | 0 | 0 |
| B1b | pallets__flask | 4169 | 98 | 98 | yes | 0 | 0 | 0 | 0 |
| B1b | pallets__flask | 4575 | 113 | 113 | yes | 0 | 0 | 0 | 0 |
| B1b | pallets__flask | 4642 | 115 | 115 | yes | 0 | 0 | 0 | 0 |
| B1b | pallets__flask | 4935 | 110 | 110 | yes | 0 | 0 | 0 | 0 |
| B1b | pallets__flask | 4992 | 111 | 111 | yes | 0 | 0 | 0 | 0 |
| B1b | pallets__flask | 5014 | 143 | 143 | yes | 0 | 0 | 0 | 0 |
| B1b | pallets__flask | 5063 | 144 | 144 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 2905 | 9148 | 9148 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 2922 | 6099 | 6099 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3095 | 4025 | 4025 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3114 | 4012 | 4012 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3151 | 4014 | 4014 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3156 | 4014 | 4014 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3159 | 4048 | 4048 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3239 | 4058 | 4058 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3302 | 5046 | 5046 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3305 | 4058 | 4058 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3338 | 4048 | 4048 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3364 | 4050 | 4050 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3406 | 5055 | 5055 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3520 | 5064 | 5064 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3527 | 5065 | 5065 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3631 | 5096 | 5096 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3635 | 5090 | 5090 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3637 | 5096 | 5096 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3649 | 5085 | 5085 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3677 | 5093 | 5093 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3733 | 6299 | 6299 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3812 | 5108 | 5108 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3905 | 5768 | 5768 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3976 | 6360 | 6360 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3979 | 6360 | 6360 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 3993 | 8792 | 8792 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4075 | 5644 | 5644 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4094 | 5760 | 5760 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4098 | 5684 | 5684 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4182 | 5760 | 5760 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4184 | 5762 | 5762 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4248 | 5775 | 5775 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4339 | 5940 | 5940 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4356 | 5986 | 5986 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4419 | 6001 | 6001 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4423 | 6178 | 6178 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4442 | 9163 | 9163 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4493 | 8792 | 8792 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4510 | 7194 | 7194 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4629 | 6513 | 6513 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4683 | 6521 | 6521 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4684 | 8763 | 8763 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4687 | 6437 | 6437 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4695 | 6519 | 6519 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4750 | 6526 | 6526 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4758 | 9044 | 9044 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4759 | 8787 | 8787 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4767 | 8767 | 8767 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4802 | 8791 | 8791 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4819 | 8793 | 8793 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4827 | 8805 | 8805 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4879 | 11747 | 11747 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4911 | 9161 | 9161 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4939 | 9251 | 9251 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4940 | 9251 | 9251 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4966 | 9259 | 9259 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 4994 | 9405 | 9405 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5033 | 5981 | 5981 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5126 | 5986 | 5986 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5131 | 5979 | 5979 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5180 | 5984 | 5984 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5187 | 5986 | 5986 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5233 | 6433 | 6433 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5362 | 6051 | 6051 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5365 | 6407 | 6407 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5455 | 6102 | 6102 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5580 | 6112 | 6112 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5662 | 6408 | 6408 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5682 | 6118 | 6118 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 5731 | 6340 | 6340 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6386 | 6830 | 6830 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6394 | 6831 | 6831 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6400 | 6987 | 6987 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6461 | 7011 | 7011 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6548 | 6969 | 6969 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6598 | 6975 | 6975 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6599 | 6972 | 6972 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6601 | 6972 | 6972 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6721 | 11644 | 11644 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6744 | 11672 | 11672 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6798 | 11688 | 11688 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6804 | 11685 | 11685 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6823 | 11689 | 11689 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6857 | 11697 | 11697 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6882 | 11691 | 11691 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6889 | 11695 | 11695 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6938 | 11694 | 11694 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6971 | 11728 | 11728 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6992 | 11723 | 11723 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 6999 | 11703 | 11703 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7003 | 11710 | 11710 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7019 | 10610 | 10610 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7052 | 11742 | 11742 | yes | 0 | 0 | 2 | 0 |
| B1b | pydata__xarray | 7101 | 11728 | 11728 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7105 | 11739 | 11739 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7112 | 11738 | 11738 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7120 | 11732 | 11732 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7147 | 11740 | 11740 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7150 | 11741 | 11741 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7179 | 11810 | 11810 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7203 | 11753 | 11753 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7229 | 11826 | 11826 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7233 | 11812 | 11812 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7347 | 11848 | 11848 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7391 | 11968 | 11968 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7393 | 11950 | 11950 | yes | 0 | 0 | 0 | 0 |
| B1b | pydata__xarray | 7400 | 11966 | 11966 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 4175 | 1328 | 1328 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 4551 | 1281 | 1281 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 4604 | 1285 | 1285 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 4661 | 1308 | 1308 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 4669 | 1290 | 1290 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 4703 | 1311 | 1311 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 4812 | 1349 | 1349 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 4858 | 1376 | 1376 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 4970 | 1206 | 1206 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 5446 | 1300 | 1300 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 5595 | 1011 | 1011 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 5613 | 1012 | 1012 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 5730 | 1295 | 1295 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 5743 | 1296 | 1296 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 5839 | 1289 | 1289 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 5859 | 1290 | 1290 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 5951 | 1302 | 1302 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 6059 | 1333 | 1333 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 6196 | 1379 | 1379 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 6357 | 1383 | 1383 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 6358 | 1383 | 1383 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 6386 | 1386 | 1386 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 6412 | 1391 | 1391 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 6506 | 1395 | 1395 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 6517 | 1407 | 1407 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 6526 | 1410 | 1410 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 6528 | 1418 | 1418 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 6556 | 1413 | 1413 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 8898 | 1842 | 1842 | yes | 0 | 0 | 0 | 0 |
| B1b | pylint-dev__pylint | 8929 | 1849 | 1849 | yes | 0 | 0 | 0 | 0 |
| B1b | pytest-dev__pytest | 11125 | 3402 | 3402 | yes | 0 | 0 | 0 | 0 |
| B1b | pytest-dev__pytest | 11143 | 3416 | 3416 | yes | 0 | 0 | 0 | 0 |
| B1b | pytest-dev__pytest | 11148 | 3414 | 3414 | yes | 0 | 0 | 0 | 0 |
| B1b | pytest-dev__pytest | 11160 | 3418 | 3418 | yes | 0 | 0 | 0 | 0 |
| B1b | pytest-dev__pytest | 11178 | 3419 | 3419 | yes | 0 | 0 | 0 | 0 |
| B1b | pytest-dev__pytest | 11217 | 3419 | 3419 | yes | 0 | 0 | 0 | 0 |
| B1b | pytest-dev__pytest | 8428 | 3409 | 3409 | yes | 0 | 0 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 10021 | 1725 | 1726 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 10449 | 1747 | 1748 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 10451 | 1749 | 1750 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 10457 | 1747 | 1748 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 10492 | 1755 | 1756 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 10551 | 1758 | 1759 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 11109 | 1821 | 1821 | yes | 0 | 0 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 11192 | 1820 | 1820 | yes | 0 | 0 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 11266 | 1819 | 1819 | yes | 0 | 0 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 7961 | 1403 | 1404 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 8284 | 1433 | 1434 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 8509 | 1463 | 1464 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 8638 | 1500 | 1501 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 8713 | 1511 | 1512 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9459 | 1660 | 1661 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9654 | 1659 | 1660 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9658 | 1659 | 1660 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9665 | 1655 | 1656 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9673 | 1657 | 1658 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9698 | 1662 | 1663 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9711 | 1663 | 1664 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9797 | 1658 | 1659 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9798 | 1661 | 1662 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9799 | 1660 | 1661 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9828 | 1667 | 1668 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9829 | 1665 | 1666 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9931 | 1711 | 1712 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9987 | 1724 | 1725 | no | 0 | 1 | 0 | 0 |
| B1b | sphinx-doc__sphinx | 9997 | 1725 | 1726 | no | 0 | 1 | 0 | 0 |

## Summary

- Pairs/instances audited: 499 (0 without map or outcomes).
- Universes identical: 421 of 499.
- Ground-truth errors (a dropped failing test that had an outcome at P): 0.

## Pairs where the universes differ (78)

### B1 pygments a43b45dcf0: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments d8f14cb395: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 19c581704c: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 9992e0992a: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments bd225771e8: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 6a62df1d1f: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments aabba32860: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments d3441d00a3: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 8549c5a796: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments bc57a65d61: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 82e3442fa3: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 2f0d713b39: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 6a7aa837d5: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 5b57beacc2: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 57c3727829: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 7a45519e88: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 5b7a089b15: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments f05190042c: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments e1d0cd038c: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 86ee7c61a5: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments ee289546df: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 8c7866d226: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments b6aaaca75f: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 9c436b34cc: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 6c2cf2819a: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 6ea4ac5192: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 1d0e749f63: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 38c6c59e3f: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments f1a9151581: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 8882fe3238: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 7de59ba70c: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 7701d32e46: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 8cc5e980a0: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 7c19615049: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments ce720cb816: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments c97c0b54f5: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 53750ec8de: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 2cad264205: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 5b198488bb: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments dab45b6e44: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments f7c11a0ff9: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 85ded1d005: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments ba6c1d6d6c: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments a21449839c: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments a0204f6906: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments fa42af4eba: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 4a8a7b2c28: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 28e58aa93c: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 312dd03faf: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 857e46ae5b: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 760627e545: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1 pygments 328319ca34: 0 only in the plain run, 4 only in the map
- only map: `tests/examplefiles/rst/functional.rst::functional.rst`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/broken_tb.txt::broken_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/multiple_tb.txt::multiple_tb.txt`: collected in one run only (same file present in both)
- only map: `tests/snippets/pycon/unterminated_tb.txt::unterminated_tb.txt`: collected in one run only (same file present in both)

### B1b sphinx-doc__sphinx 10021: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 10449: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 10451: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 10457: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 10492: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 10551: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 7961: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 8284: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 8509: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 8638: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 8713: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9459: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9654: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9658: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9665: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9673: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9698: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9711: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9797: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9798: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9799: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9828: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9829: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9931: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9987: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

### B1b sphinx-doc__sphinx 9997: 0 only in the plain run, 1 only in the map
- only map: `sphinx/util/images.py::test_svg`: marked unrecorded in the map (its file timed out or crashed under the recorder)

## Ground-truth errors (0)

None.
