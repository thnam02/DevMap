# boto3: the offline check pair

Written by `research/v2/heldout_offline_confirm.py` (user, 2026-12-06) before boto3's timed run. Check pair 8367ea93808b (parent 1ed03968e753, rank 0); the probe's offline run was at 8367ea93808b, the newest qualifying commit.

## (a) every tool ran to the end offline

| check | value | passes |
|---|---|---|
| row status | ok | yes |
| network | offline: `unshare -rn sh -c 'ip link set lo up && exec "$@"'` | yes |
| S run_all | 1537 selected | yes |
| S proviso | 0 selected | yes |
| S traditional | 1537 selected | yes |
| S testmon | 500 selected | yes |
| S namerts | 0 selected | yes |
| S tdad | 0 selected | yes |
| F run_all | 1537 selected | yes |
| F proviso | 0 selected | yes |
| F traditional | 1537 selected | yes |
| F testmon | 500 selected | yes |
| F namerts | 0 selected | yes |
| F tdad | 0 selected | yes |
| testmon's recording | 651.1 s | yes |
| NameRTS's set-up | 545.2 s | yes |
| TDAD's index | 1.3 s | yes |

## (b) the plain run against the probe's offline run

| check | value | passes |
|---|---|---|
| failing in the probe's offline run (failures + errors) | 89 | yes |
| failing in the plain run at the parent | 89 (row: 89) | yes |
| same tests as the probe's (parent) | yes | yes |
| failing in the plain run at the commit (F) | 89 | yes |
| same tests as the probe's (commit, the probe's own commit) | yes | yes |
| failing tests left out of the universe | universe 1537 = 1626 plain-run outcomes - 89 failing - tests in 0 files that fail to collect: 1537 | yes |

(b) is a pass condition here: yes, the check pair is the probe's commit.

**Result: passed** ((a) passes; (b) passes).
