# s3transfer: the offline check pair

Written by `research/v2/heldout_offline_confirm.py` (user, 2026-12-06) before s3transfer's timed run. Check pair 3f46a178efdf (parent cddafab89e1d, rank 0); the probe's offline run was at 3f46a178efdf, the newest qualifying commit.

## (a) every tool ran to the end offline

| check | value | passes |
|---|---|---|
| row status | ok | yes |
| network | offline: `unshare -rnm sh -c 'ip link set lo up && ip link add nsdrop type dummy && ip addr add 192.0.2.1/32 dev nsdrop && ip link set nsdrop up && ip route add 240.0.0.0/4 dev nsdrop && mount --bind "$1" /etc/hosts && shift && exec "$@"' sh /home/thnam/proviso-work/v2/heldout/netns-hosts` | yes |
| S run_all | 748 selected | yes |
| S proviso | 51 selected | yes |
| S traditional | 748 selected | yes |
| S testmon | 61 selected | yes |
| S namerts | 0 selected | yes |
| S tdad | 50 selected | yes |
| F run_all | 748 selected | yes |
| F proviso | 51 selected | yes |
| F traditional | 748 selected | yes |
| F testmon | 61 selected | yes |
| F namerts | 0 selected | yes |
| F tdad | 50 selected | yes |
| testmon's recording | 33.6 s | yes |
| NameRTS's set-up | 36.6 s | yes |
| TDAD's index | 1.3 s | yes |

## (b) the plain run against the probe's offline run

| check | value | passes |
|---|---|---|
| failing in the probe's offline run (failures + errors) | 57 | yes |
| failing in the plain run at the parent | 57 (row: 57) | yes |
| same tests as the probe's (parent) | yes | yes |
| failing in the plain run at the commit (F) | 57 | yes |
| same tests as the probe's (commit, the probe's own commit) | yes | yes |
| failing tests left out of the universe | universe 748 = 805 plain-run outcomes - 57 failing - tests in 0 files that fail to collect: 748 | yes |

(b) is a pass condition here: yes, the check pair is the probe's commit.

**Result: passed** ((a) passes; (b) passes).
