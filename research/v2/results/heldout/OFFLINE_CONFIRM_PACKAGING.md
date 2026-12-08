# packaging: the offline check pair

Written by `research/v2/heldout_offline_confirm.py` (user, 2026-12-06) before packaging's timed run. Check pair efc0071b27d2 (parent a6308d48ab46, rank 5); the probe's offline run was at 38b09627c236, the newest qualifying commit.

## (a) every tool ran to the end offline

| check | value | passes |
|---|---|---|
| row status | ok | yes |
| network | offline: `unshare -rnm sh -c 'ip link set lo up && ip link add nsdrop type dummy && ip addr add 192.0.2.1/32 dev nsdrop && ip link set nsdrop up && ip route add 240.0.0.0/4 dev nsdrop && mount --bind "$1" /etc/hosts && shift && exec "$@"' sh /home/thnam/proviso-work/v2/heldout/netns-hosts` | yes |
| S run_all | 64199 selected | yes |
| S proviso | 9200 selected | yes |
| S traditional | 64199 selected | yes |
| S testmon | 9165 selected | yes |
| S namerts | 63782 selected | yes |
| S tdad | 0 selected | yes |
| F run_all | 64199 selected | yes |
| F proviso | 9210 selected | yes |
| F traditional | 64199 selected | yes |
| F testmon | 9173 selected | yes |
| F namerts | 63782 selected | yes |
| F tdad | 3723 selected | yes |
| testmon's recording | 262.4 s | yes |
| NameRTS's set-up | 42.1 s | yes |
| TDAD's index | 1.6 s | yes |

## (b) the plain run against the probe's offline run

| check | value | passes |
|---|---|---|
| failing in the probe's offline run (failures + errors) | 0 | yes |
| failing in the plain run at the parent | 0 (row: 0) | yes |
| same tests as the probe's (parent) | yes | yes |
| failing in the plain run at the commit (F) | 0 | yes |
| same tests as the probe's (commit) | yes | yes |
| failing tests left out of the universe | universe 64199 = 64199 plain-run outcomes - 0 failing - tests in 0 files that fail to collect: 64199 | yes |

(b) is a pass condition here: no, the check pair is not the probe's commit (reported only).

**Result: passed** ((a) passes; (b) passes).
