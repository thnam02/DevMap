# The held-out namespace from packaging on (NETNS2), checked on the probe's suites

Written by `research/v2/netns_verify.py` (user, 2026-12-06). Each project's plain suite at its newest qualifying commit, run as the selection probe ran it, in `heldout_b1.py`'s NETNS2: loopback only, `localhost.` resolving as on the host (a bind-mounted hosts file), and a default route to a dummy device so that connections to unroutable addresses time out as on the host. One CPU, nice 19 (side lane), beside the main-slice lanes, so the seconds are not comparable with the probe's.

| Project | Tests (NETNS2) | Suite s (NETNS2) | Probe online / offline s | Tests whose outcome differs from the probe's online run | ... from its first offline run (NETNS) |
|---|---|---|---|---|---|
| urllib3 | not run | | | | | |
| packaging | not run | | | | | |
| s3transfer | not run | | | | | |
| fsspec | not run | | | | | |
| boto3 | not run | | | | | |
