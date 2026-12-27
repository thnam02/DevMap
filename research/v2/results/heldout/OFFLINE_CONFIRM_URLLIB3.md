# urllib3: the offline check pair

Written by `research/v2/heldout_offline_confirm.py` (user, 2026-12-06) before urllib3's timed run. Check pair d9f9b0ad5b99 (parent 01f386e3fa31, rank 0); the probe's offline run was at d9f9b0ad5b99, the newest qualifying commit.

## (a) every tool ran to the end offline

| check | value | passes |
|---|---|---|
| row status | ok | yes |
| network | offline: `unshare -rnm sh -c 'ip link set lo up && ip link add nsdrop type dummy && ip addr add 192.0.2.1/32 dev nsdrop && ip link set nsdrop up && ip route add 240.0.0.0/4 dev nsdrop && mount --bind "$1" /etc/hosts && shift && exec "$@"' sh /home/thnam/proviso-work/v2/heldout/netns-hosts` | yes |
| S run_all | 2461 selected | yes |
| S proviso | 737 selected | yes |
| S traditional | 737 selected | yes |
| S testmon | 737 selected | yes |
| S namerts | 1337 selected | yes |
| S tdad | 213 selected | yes |
| F run_all | 2461 selected | yes |
| F proviso | 872 selected | yes |
| F traditional | 872 selected | yes |
| F testmon | 874 selected | yes |
| F namerts | 1337 selected | yes |
| F tdad | 444 selected | yes |
| testmon's recording | 61.2 s | yes |
| NameRTS's set-up | 60.5 s | yes |
| TDAD's index | 1.6 s | yes |

## (b) the plain run against the probe's offline run

| check | value | passes |
|---|---|---|
| failing in the probe's offline run (failures + errors) | 0 | yes |
| failing in the plain run at the parent | 0 (row: 0) | yes |
| same tests as the probe's (parent) | yes | yes |
| failing in the plain run at the commit (F) | 0 | yes |
| same tests as the probe's (commit, the probe's own commit) | yes | yes |
| failing tests left out of the universe | universe 2461 = 2461 plain-run outcomes - 0 failing - tests in 0 files that fail to collect: 2461 | yes |

(b) is a pass condition here: yes, the check pair is the probe's commit.

**Result: passed** ((a) passes; (b) passes).
