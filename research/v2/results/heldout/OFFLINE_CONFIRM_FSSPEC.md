# fsspec: the offline check pair

Written by `research/v2/heldout_offline_confirm.py` (user, 2026-12-06) before fsspec's timed run. Check pair 06f0a251c1c4 (parent 601d6221e20e, rank 0); the probe's offline run was at 06f0a251c1c4, the newest qualifying commit.

## (a) every tool ran to the end offline

| check | value | passes |
|---|---|---|
| row status | ok | yes |
| network | offline: `unshare -rnm sh -c 'ip link set lo up && ip link add nsdrop type dummy && ip addr add 192.0.2.1/32 dev nsdrop && ip link set nsdrop up && ip route add 240.0.0.0/4 dev nsdrop && mount --bind "$1" /etc/hosts && shift && exec "$@"' sh /home/thnam/proviso-work/v2/heldout/netns-hosts` | yes |
| S run_all | 3582 selected | yes |
| S proviso | 927 selected | yes |
| S traditional | 3582 selected | yes |
| S testmon | 105 selected | yes |
| S namerts | 895 selected | yes |
| S tdad | 129 selected | yes |
| F run_all | 3582 selected | yes |
| F proviso | 927 selected | yes |
| F traditional | 3582 selected | yes |
| F testmon | 105 selected | yes |
| F namerts | 895 selected | yes |
| F tdad | 198 selected | yes |
| testmon's recording | 75.3 s | yes |
| NameRTS's set-up | 67.3 s | yes |
| TDAD's index | 1.8 s | yes |

## (b) the plain run against the probe's offline run

| check | value | passes |
|---|---|---|
| failing in the probe's offline run (failures + errors) | 1 | yes |
| failing in the plain run at the parent | 1 (row: 1) | yes |
| same tests as the probe's (parent) | yes | yes |
| failing in the plain run at the commit (F) | 1 | yes |
| same tests as the probe's (commit, the probe's own commit) | yes | yes |
| failing tests left out of the universe | universe 3582 = 3583 plain-run outcomes - 1 failing - tests in 0 files that fail to collect: 3582 | yes |

(b) is a pass condition here: yes, the check pair is the probe's commit.

**Result: passed** ((a) passes; (b) passes).
