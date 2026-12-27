# The held-out namespace from packaging on (NETNS2), checked on the probe's suites

Written by `research/v2/netns_verify.py` (user, 2026-12-06). Each project's plain suite at its newest qualifying commit, run as the selection probe ran it, in `heldout_b1.py`'s NETNS2: loopback only, `localhost.` resolving as on the host (a bind-mounted hosts file), and a route for 240.0.0.0/4 to a dummy device, so that a connection there times out as on the host (urllib3's tarpit); every other outside address has no route, as in NETNS. One CPU, nice 19 (side lane), beside the main-slice lanes, so the seconds are not comparable with the probe's.

| Project | Tests (NETNS2) | Suite s (NETNS2) | Probe online / offline s | Tests whose outcome differs from the probe's online run | ... from its first offline run (NETNS) |
|---|---|---|---|---|---|
| urllib3 | 3047 (2433 passed, 0 failed, 0 errors, 614 skipped) | 58.2 s | 59.1 s / 55.7 s | **0** | 32 |
| packaging | 64207 (64204 passed, 0 failed, 0 errors, 3 skipped) | 41.1 s | 41.3 s / 40.9 s | **0** | 0 |
| s3transfer | 820 (682 passed, 0 failed, 57 errors, 81 skipped) | 34.3 s | 62.9 s / 35.0 s | **0** | 0 |
| fsspec | 3753 (3509 passed, 1 failed, 0 errors, 243 skipped) | 66.0 s | 60.3 s / 67.2 s | **1** | 0 |
| boto3 | did not finish: killed (rc -9) by the side unit's 2 GB memory limit (OOM killer, journal) | 404.4 s | | | |

fsspec, differing from the online run:

- `fsspec.implementations.tests.test_reference::test_async_cat_file_ranges`: online passed, NETNS2 failure: fsspec.implementations.reference.ReferenceNotReachable: Reference "reference_time/0" failed to fetch target https://noaa-nwm-retro-v2-0-pds.s3.amazonaws.com/full_physics/2017/201704010000.CHRTOUT_DOMA

## First version, with a default route to the dummy device (not used for any row)

Same check, 2026-12-06 04:51-05:26Z. Outcomes matched as below, but every outside connection timed out as online instead of failing at once: botocore's credential lookup (instance metadata) waited about 2 s per client, so s3transfer's suite took 58 s (29 s of test time more than in NETNS, in 14 tests) and boto3's reached 17% in 1,877 s (566 s for its whole suite in NETNS) before the side unit's memory limit killed it. The route was narrowed to 240.0.0.0/4 before any project ran in NETNS2.

| Project | Tests (NETNS2) | Suite s (NETNS2) | Probe online / offline s | Tests whose outcome differs from the probe's online run | ... from its first offline run (NETNS) |
|---|---|---|---|---|---|
| urllib3 | 3047 (2433 passed, 0 failed, 0 errors, 614 skipped) | 57.8 s | 59.1 s / 55.7 s | **0** | 32 |
| packaging | 64207 (64204 passed, 0 failed, 0 errors, 3 skipped) | 39.8 s | 41.3 s / 40.9 s | **0** | 0 |
| s3transfer | 820 (682 passed, 0 failed, 57 errors, 81 skipped) | 63.9 s | 62.9 s / 35.0 s | **0** | 0 |
| fsspec | 3753 (3509 passed, 1 failed, 0 errors, 243 skipped) | 67.7 s | 60.3 s / 67.2 s | **1** | 0 |
| boto3 | did not finish: killed (rc -9) by the side unit's 2 GB memory limit (OOM killer, journal) | 1877.0 s | | | |
