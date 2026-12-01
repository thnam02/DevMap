# Maps recorded while /dev/shm was filling (2026-12-01)

Written 2026-12-01 11:53Z by `research/v2/shm_window.py`.

## The window

Nothing logged /dev/shm's use, so it is reconstructed from the leftover files' last-write times (results/v25/RECORDER_HANG_926c6ed2cb.md): cumulative 9.1 GB (73% of 12.13 GiB) after 11-30 16h, 9.8 GB at 12-01 01:00, 12.0 GB (97%) at 02:00, full at about 02:05 (the hung recording's parts are empty from 02:05:04). Spreading each hour's growth over the datasette recordings that wrote it (about 110 MB each), 90% was crossed at about 01:37Z (between the recordings ending 01:36:15 and 01:38:39). It stayed full until the files were removed at 06:55:01Z. Window used here, conservatively: maps written from 01:36:00 to 06:58Z (a sphinx map written 06:57 was recording before 06:55).

Which recordings used /dev/shm: only datasette's (its TMPDIR); every other project records with /tmp on the results disk. A full /dev/shm still reached the others through memory and POSIX semaphores, so they are checked and re-recorded too.

## Every map against its plain run

| Map | Written | In window | Plain-run tests | Map tests | Missing tests | Missing files | Defects (missing, not always) | Always | Not ok | No functions |
|---|---|---|---|---|---|---|---|---|---|---|
| datasette/b1/a8e13cc489b4/valuerts-v2.5.1 | 00:46:43 | no | 2844 | 2849 | 0 | 0 | 0 | 11 | 13 | 110 |
| datasette/b1/c435a8003069/valuerts-v2.5.1 | 00:48:51 | no | 2844 | 2849 | 0 | 0 | 0 | 11 | 13 | 110 |
| datasette/b1/95dc7f90701e/valuerts-v2.5.1 | 00:51:20 | no | 2844 | 2849 | 0 | 0 | 0 | 11 | 14 | 110 |
| datasette/b1/d0836ddedc50/valuerts-v2.5.1 | 00:53:43 | no | 2844 | 2849 | 0 | 0 | 0 | 11 | 12 | 110 |
| datasette/b1/e1a4e036355d/valuerts-v2.5.1 | 00:56:08 | no | 2844 | 2849 | 0 | 0 | 0 | 11 | 13 | 110 |
| datasette/b1/7deb302aea0f/valuerts-v2.5.1 | 00:58:34 | no | 2836 | 2841 | 0 | 0 | 0 | 11 | 15 | 110 |
| datasette/b1/8e17729ff3cd/valuerts-v2.5.1 | 01:00:56 | no | 2836 | 2841 | 0 | 0 | 0 | 11 | 13 | 110 |
| datasette/b1/90f2f1910f26/valuerts-v2.5.1 | 01:03:32 | no | 2836 | 2841 | 0 | 0 | 0 | 11 | 13 | 110 |
| datasette/b1/34a7c28ba38b/valuerts-v2.5.1 | 01:05:53 | no | 2836 | 2840 | 0 | 0 | 0 | 11 | 12 | 110 |
| datasette/b1/aa8c2e36f73b/valuerts-v2.5.1 | 01:15:06 | no | 2836 | 2840 | 0 | 0 | 0 | 11 | 12 | 110 |
| datasette/b1/5c9aa3e52ae3/valuerts-v2.5.1 | 01:17:27 | no | 2835 | 2839 | 0 | 0 | 0 | 11 | 12 | 110 |
| datasette/b1/83cef452ea76/valuerts-v2.5.1 | 01:19:38 | no | 2831 | 2834 | 0 | 0 | 0 | 11 | 11 | 110 |
| datasette/b1/d9f9ed50276f/valuerts-v2.5.1 | 01:21:46 | no | 2824 | 2826 | 0 | 0 | 0 | 11 | 10 | 110 |
| datasette/b1/287e8ba3b298/valuerts-v2.5.1 | 01:25:21 | no | 2823 | 2826 | 0 | 0 | 0 | 11 | 10 | 110 |
| datasette/b1/d9457d782e0f/valuerts-v2.5.1 | 01:27:42 | no | 2822 | 2824 | 0 | 0 | 0 | 11 | 11 | 110 |
| datasette/b1/25886343588b/valuerts-v2.5.1 | 01:31:58 | no | 2817 | 2819 | 0 | 0 | 0 | 11 | 11 | 110 |
| datasette/b1/b80535c48a21/valuerts-v2.5.1 | 01:34:08 | no | 2817 | 2819 | 0 | 0 | 0 | 11 | 12 | 110 |
| sympy/b1/d10bf4a174b2 | 02:38:45 | yes | 13361 | 13363 | 0 | 0 | 0 | 2 | 720 | 0 |
| sympy/b1/cf7fec37fe80 | 03:01:30 | yes | 13360 | 13362 | 0 | 0 | 0 | 2 | 718 | 0 |
| sphinx/b1/f265d50a14e9 | 05:03:07 | yes | 2318 | 2329 | 0 | 0 | 0 | 0 | 21 | 25 |
| sphinx/b1/342b30e1de39 | 05:03:07 | yes | 2315 | 2329 | 0 | 0 | 0 | 0 | 21 | 25 |
| sphinx/b1/11a0ddca44fe | 05:03:07 | yes | 2319 | 2329 | 0 | 0 | 0 | 0 | 25 | 29 |
| sphinx/b1/9664829e1baa | 05:15:04 | yes | 2319 | 2329 | 0 | 0 | 0 | 0 | 21 | 25 |
| sphinx/b1/8dd7a23feceb | 05:15:39 | yes | 2316 | 2329 | 0 | 0 | 0 | 0 | 21 | 25 |
| sphinx/b1/c76c2ad63c17 | 05:15:39 | yes | 2319 | 2329 | 0 | 0 | 0 | 0 | 21 | 25 |
| sphinx/b1/44a98961b281 | 05:27:15 | yes | 2323 | 2331 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/2b5c693c86cf | 05:27:55 | yes | 2329 | 2337 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/f578eedb106f | 05:28:29 | yes | 2322 | 2330 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/5e0b3ef9e17b | 05:39:51 | yes | 2329 | 2337 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/f3e8999a5336 | 05:41:01 | yes | 2329 | 2337 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/046151a2d5ae | 05:41:02 | yes | 2329 | 2337 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/99e5ccb22f60 | 05:53:19 | yes | 2329 | 2337 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/8923f086769e | 05:53:45 | yes | 2329 | 2337 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/ad3f3cc062ed | 05:53:49 | yes | 2329 | 2337 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/10a7a6c56919 | 06:05:56 | yes | 2330 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/4c89a82c1db1 | 06:06:37 | yes | 2330 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/f224e043bc42 | 06:07:12 | yes | 2330 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/e281d26b5e7f | 06:18:46 | yes | 2330 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/f1941789674e | 06:20:05 | yes | 2329 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/c58caeffd71a | 06:20:06 | yes | 2329 | 2338 | 0 | 0 | 0 | 0 | 22 | 28 |
| sphinx/b1/2e8cedb8b616 | 06:31:45 | yes | 2330 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/3dec8620aea3 | 06:32:57 | yes | 2330 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/dcfaa98e8072 | 06:33:32 | yes | 2330 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/a4a8accbd5c5 | 06:44:56 | yes | 2330 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/1156555fcc63 | 06:45:46 | yes | 2330 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/ff3e1d23e308 | 06:46:40 | yes | 2330 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |
| sphinx/b1/b5870e6904d4 | 06:57:37 | yes | 2330 | 2338 | 0 | 0 | 0 | 0 | 19 | 25 |

**Defects (a plain-run test neither recorded nor marked always): 0.**

## The 12 test files whose outputs were written empty (hung recording of 926c6ed2cb)

No map was written by that recording (it was stopped). Had it finished, `record.forked` reads each file's part; with `PROVISO_RECORD_FILE_TIMEOUT` unset (every v2 result), a part that cannot be read gives `{}`: the file's tests are **missing** from the map, not marked unrecorded/always and not recorded with no functions (`record.py`: `return _unrecorded(...) if FILE_TIMEOUT else {}`). On the plain-run universe the harness then adds them to every ValueRTS selection (`b1.add_missing`); on a map-defined universe they would drop out of the universe. Their tests in that pair's plain run:

- `tests/test_table_html.py`: 97 tests
- `tests/test_table_resource_identity.py`: 36 tests
- `tests/test_tasks_endpoint.py`: 6 tests
- `tests/test_template_context.py`: 20 tests
- `tests/test_token_handler.py`: 22 tests
- `tests/test_tracer.py`: 6 tests
- `tests/test_utils.py`: 225 tests
- `tests/test_utils_check_callable.py`: 11 tests
- `tests/test_utils_permissions.py`: 10 tests
- `tests/test_utils_sql_analysis.py`: 19 tests
- `tests/test_write_sql_operation_decisions.py`: 9 tests
- `tests/test_write_wrapper.py`: 28 tests

Example: `tests/test_table_html.py`, part 67, created at 02:05:04 with 0 bytes: its 97 plain-run tests would have no entry in the map at all.

## Re-recorded (old rows kept as superseded)

Every pair below: the old row (map recorded in the window) and the new row (map recorded again). The new row replaces the old one whatever the result, better or worse; the old row stays in superseded.jsonl.

| Pair | Scenario | ValueRTS selected (old -> new) | Missed (old -> new) | Traditional selected | |
|---|---|---|---|---|---|
| datasette 05ca128c0286 | S | 2152 -> 2152 | 0 -> 0 | 2796 -> 2796 | same |
| datasette 05ca128c0286 | F | 2796 -> 2796 | 0 -> 0 | 2796 -> 2796 | same |
| datasette 266eaddb7370 | S | 2258 -> 2258 | 0 -> 0 | 2664 -> 2664 | same |
| datasette 266eaddb7370 | F | 2269 -> 2269 | 0 -> 0 | 2664 -> 2664 | same |
| datasette 29a2e6605d5f | S | 2064 -> 2074 | 0 -> 0 | 2808 -> 2808 | CHANGED |
| datasette 29a2e6605d5f | F | 2067 -> 2077 | 0 -> 0 | 2808 -> 2808 | CHANGED |
| datasette 2eb2571fee3d | S | 531 -> 531 | 0 -> 0 | 2693 -> 2693 | same |
| datasette 2eb2571fee3d | F | 531 -> 531 | 0 -> 0 | 2693 -> 2693 | same |
| datasette 8614bb777992 | S | 2266 -> 2772 | 0 -> 0 | 2772 -> 2772 | CHANGED |
| datasette 8614bb777992 | F | 2272 -> 2772 | 0 -> 0 | 2772 -> 2772 | CHANGED |
| datasette 9bce2eec7c2b | S | 2098 -> 2098 | 0 -> 0 | 2749 -> 2749 | same |
| datasette 9bce2eec7c2b | F | 2749 -> 2749 | 0 -> 0 | 2749 -> 2749 | same |
| datasette 9cdf95ac2c47 | S | 513 -> 513 | 0 -> 0 | 2693 -> 2693 | same |
| datasette 9cdf95ac2c47 | F | 524 -> 524 | 0 -> 0 | 2693 -> 2693 | same |
| datasette caf238aac86e | S | 1520 -> 1520 | 0 -> 0 | 1518 -> 1518 | same |
| datasette caf238aac86e | F | 1734 -> 1734 | 0 -> 0 | 1732 -> 1732 | same |
| datasette d2098e9f84f3 | S | 173 -> 173 | 0 -> 0 | 173 -> 173 | same |
| datasette d2098e9f84f3 | F | 206 -> 206 | 0 -> 0 | 206 -> 206 | same |
| datasette daf1989ebe95 | S | 1988 -> 2697 | 0 -> 0 | 2697 -> 2697 | CHANGED |
| datasette daf1989ebe95 | F | 2697 -> 2697 | 0 -> 0 | 2697 -> 2697 | same |
| sympy cf7fec37fe80 | S | 10 -> 10 | 0 -> 0 | 8 -> 8 | same |
| sympy cf7fec37fe80 | F | 81 -> 81 | 0 -> 0 | 79 -> 79 | same |
| sympy d10bf4a174b2 | S | 635 -> 634 | 0 -> 0 | 13361 -> 13361 | CHANGED |
| sympy d10bf4a174b2 | F | 730 -> 729 | 0 -> 0 | 13361 -> 13361 | CHANGED |
| sphinx 046151a2d5ae | S | 0 -> 0 | 0 -> 0 | 0 -> 0 | same |
| sphinx 046151a2d5ae | F | 429 -> 429 | 0 -> 0 | 429 -> 429 | same |
| sphinx 10a7a6c56919 | S | 302 -> 302 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx 10a7a6c56919 | F | 302 -> 302 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx 1156555fcc63 | S | 1694 -> 1694 | 1 -> 1 | 2330 -> 2330 | same |
| sphinx 1156555fcc63 | F | 1695 -> 1695 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx 11a0ddca44fe | S | 2319 -> 2319 | 0 -> 0 | 2319 -> 2319 | same |
| sphinx 11a0ddca44fe | F | 2319 -> 2319 | 0 -> 0 | 2319 -> 2319 | same |
| sphinx 2b5c693c86cf | S | 751 -> 751 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx 2b5c693c86cf | F | 751 -> 751 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx 2e8cedb8b616 | S | 249 -> 249 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx 2e8cedb8b616 | F | 249 -> 249 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx 342b30e1de39 | S | 627 -> 627 | 0 -> 0 | 2315 -> 2315 | same |
| sphinx 342b30e1de39 | F | 633 -> 633 | 0 -> 0 | 2315 -> 2315 | same |
| sphinx 3dec8620aea3 | S | 192 -> 192 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx 3dec8620aea3 | F | 192 -> 192 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx 44a98961b281 | S | 2323 -> 2323 | 0 -> 0 | 2323 -> 2323 | same |
| sphinx 44a98961b281 | F | 2323 -> 2323 | 0 -> 0 | 2323 -> 2323 | same |
| sphinx 4c89a82c1db1 | S | 1694 -> 1694 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx 4c89a82c1db1 | F | 1694 -> 1694 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx 5e0b3ef9e17b | S | 259 -> 259 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx 5e0b3ef9e17b | F | 260 -> 260 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx 8923f086769e | S | 272 -> 272 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx 8923f086769e | F | 275 -> 275 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx 8dd7a23feceb | S | 38 -> 38 | 0 -> 0 | 2316 -> 2316 | same |
| sphinx 8dd7a23feceb | F | 60 -> 60 | 0 -> 0 | 2316 -> 2316 | same |
| sphinx 9664829e1baa | S | 39 -> 39 | 0 -> 0 | 39 -> 39 | same |
| sphinx 9664829e1baa | F | 39 -> 39 | 0 -> 0 | 39 -> 39 | same |
| sphinx 99e5ccb22f60 | S | 248 -> 248 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx 99e5ccb22f60 | F | 248 -> 248 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx a4a8accbd5c5 | S | 262 -> 262 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx a4a8accbd5c5 | F | 262 -> 262 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx ad3f3cc062ed | S | 796 -> 796 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx ad3f3cc062ed | F | 796 -> 796 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx b5870e6904d4 | S | 249 -> 249 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx b5870e6904d4 | F | 249 -> 249 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx c58caeffd71a | S | 262 -> 262 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx c58caeffd71a | F | 262 -> 262 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx c76c2ad63c17 | S | 34 -> 34 | 0 -> 0 | 2319 -> 2319 | same |
| sphinx c76c2ad63c17 | F | 34 -> 34 | 0 -> 0 | 2319 -> 2319 | same |
| sphinx dcfaa98e8072 | S | 1694 -> 1694 | 1 -> 1 | 2330 -> 2330 | same |
| sphinx dcfaa98e8072 | F | 1694 -> 1694 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx e281d26b5e7f | S | 262 -> 262 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx e281d26b5e7f | F | 262 -> 262 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx f1941789674e | S | 262 -> 262 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx f1941789674e | F | 266 -> 266 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx f224e043bc42 | S | 251 -> 251 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx f224e043bc42 | F | 251 -> 251 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx f265d50a14e9 | S | 2318 -> 2318 | 0 -> 0 | 2318 -> 2318 | same |
| sphinx f265d50a14e9 | F | 2318 -> 2318 | 0 -> 0 | 2318 -> 2318 | same |
| sphinx f3e8999a5336 | S | 248 -> 248 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx f3e8999a5336 | F | 252 -> 252 | 0 -> 0 | 2329 -> 2329 | same |
| sphinx f578eedb106f | S | 162 -> 162 | 0 -> 0 | 162 -> 162 | same |
| sphinx f578eedb106f | F | 178 -> 178 | 0 -> 0 | 178 -> 178 | same |
| sphinx ff3e1d23e308 | S | 356 -> 356 | 0 -> 0 | 2330 -> 2330 | same |
| sphinx ff3e1d23e308 | F | 370 -> 370 | 0 -> 0 | 2330 -> 2330 | same |

