# RESUME: cloud machine type change to c2d-standard-32 (2026-12-21, user)

Stopped 16:35-16:41Z. All results are pulled, checksums equal, committed and pushed (260 files). No job runs. Every tmux
session on the cloud is ended. Nothing starts by itself after a boot.

## What ran, and how it stopped
| Job | State |
|---|---|
| B1c xarray rank 3 | finished by itself, row written |
| Warm-base replay B3 sympy | stopped after a finished row: 113 of 123 |
| B1c xarray 6, 7, 8; seaborn 8, 9; pylint 7 | stopped, marker first; partial rows kept (status "stopped"); run again |
| B1c datasette 0, 1 | superseded (TMPDIR fault); run again |

## Queued
1. Warm-base replays: B3 sympy (10 left); B1b xarray has all 107 rows but no job record (run again: it skips finished rows).
2. B1c plain runs of the nine cloud projects.
3. NameRTS isolation: B1 xarray c0, c1; B1 dask c0, c2 (c1's retry marker is in `~/cloud-queue/requeue`; c3 stays aside,
   user decision); B1b sympy; B1b sphinx; B3 xarray; B3 sphinx; B3 sympy after B1b sympy. Held until 1 and 2 no longer
   need the cores. B1 sympy does not run (memory, user decision).

## Restart order
1. PC: put the new address in the `cloud` alias; ssh; check the host key is the same machine's.
2. Checks, nothing started before all pass:
   - `lscpu`: 32 CPUs, 16 cores; `/` 499 GB with about 260 GB free; `/dev/shm` is tmpfs;
   - environments: file-list hash and Python/SQLite of the 13 venvs equal to `~/cloud-baseline.txt`; packages equal to B1's hashes;
   - offline namespace: `kernel.apparmor_restrict_unprivileged_userns = 0`, then `cloud/netns_probe.py` exits 0;
   - queue: `~/cloud-queue/stopped` empty; `prio.hold` and `disk.hold` are recreated by the guards;
   - `/tmp/cloudjobs`, `/tmp/cloudwait*`: empty (stale entries would hold CPUs back).
3. tmux `memguard`, `loadguard`, `diskgrow`.
4. tmux `wbcloud`: `WARM_SRC_COMMIT=534ba2341b7a WB_ONLY="b3:sympy__sympy b1b:pydata__xarray" bash cloud/wb_cloud.sh`.
5. tmux `b1c3`: `venv/bin/python -u cloud/b1c_sched.py` (16 busy cores with the replays, replays first).
6. NameRTS later: `cloud/nriso_cloud.sh` per job, once 4 and 5 no longer need the cores.
`queue.sh` (trace) and `autodrive.sh` (checks) have finished their work and are not needed.
