# Recorder hang: datasette 926c6ed2cb, v2.5.1 redo (2026-12-01)

Captured 2026-12-01T06:51:40Z (read-only: /proc and files) before the unit side-vo-v251-datasette was stopped. py-spy and gdb are not installed, and nothing was installed for this; /proc/<pid>/stack and /proc/<pid>/syscall were not readable (ptrace_scope 1, not root). The tool was not changed.

## What happened

- **Job:** ValueRTS-only redo on proviso-v2.5.1 (`valuerts_only.py b1 datasette --tag v2.5.1`), side slice, recording the map at P for pair 926c6ed2cb (P = 6dd5297b34, "Allow extra_template_vars to resolve to None") in tree `datasette/trees/vo-v2.5.1`, with the fork server (`dc_engine.forkrec`, 4 workers, file timeout 0: `PROVISO_RECORD_FILE_TIMEOUT` unset, as for every v2 result).
- **Recorder log (vo.log):** the previous pair's row was written at 02:00:51 (`266eaddb73`, its map 2666 tests); nothing after it. The recording of 926c6ed2cb wrote its per-file parts (`dc-record-ecd8p5e0/part<i>.json`, one per test file, collection order) until 02:06:26 and nothing after.
- **Test files in flight** (no part written; the three forked workers): `tests/test_stored_queries.py` (part 63), `tests/test_table_api.py` (part 65), `tests/test_table_count.py` (part 66; its worker holds `pytest-2821/test_count_where___where_id_2_0/counts.db` open). Parts 67 to 78 (`tests/test_table_html.py` to `tests/test_write_wrapper.py`) were created between 02:05:04 and 02:06:26 and are empty (0 bytes): those files' recordings ended without writing their part.
- **`/dev/shm` was full:** 13G of 13G (100%), all of it in `/dev/shm/proviso-tmp-datasette` (the TMPDIR the harness gives datasette jobs): 182,022 entries, almost all `datasette_temp_*.db` with their `-wal` and `-shm` files (69,673 / 55,699 / 55,699). They accumulated across datasette jobs (cumulative by hour of last write: 2026-11-28 09h 0 MB, 2026-11-30 10h 1210 MB, 2026-11-30 11h 3942 MB, 2026-11-30 12h 1951 MB, 2026-11-30 16h 1971 MB, 2026-12-01 00h 701 MB, 2026-12-01 01h 2260 MB, 2026-12-01 02h 184 MB), so the filesystem filled during this recording, around 02:05. The empty parts 67-78 fit writes failing on a full filesystem. Likely chain (not proven without a Python stack): the tests' SQLite writes in `/dev/shm` failed, and the three workers were left waiting on locks and the event loop; the fork server waits for them without a limit (file timeout 0), and the main process waits on the fork server's pipe. Why the temp databases are never removed: datasette removes them at interpreter exit, and a forked recording worker ends with `os._exit` (forkrec), which skips exit handlers; this is reported, not changed.
- **Leftover server:** `python -m datasette --memory -p 8041`, started by `tests/test_cli_serve_server.py::test_serve_localhost_http` (its environment's PYTEST_CURRENT_TEST) in this recording, still listening on :8041 with its parent gone. Nothing reads its output pipe; it was not what blocked the recording.

## Process state at capture

Start times are computed from /proc's elapsed time, which runs about 9 minutes behind the wall clock in this WSL instance (the forked workers show 01:52Z, while the part files they follow carry 02:01 to 02:06 and the previous row 02:00:51); the order and the idle time are what matter.

### main (valuerts_only.py) (pid 524762)

- started 00:28:58Z (elapsed 382 min), CPU time 00:04:15, state S (sleeping), 1 threads, RSS 522560 kB, context switches 51377 voluntary / 2363 involuntary
- blocked on (wchan): `anon_pipe_read`; kernel stack: <PermissionError: [Errno 13] Permission denied>
- command: `/home/thnam/proviso-work/venv/bin/python research/v2/valuerts_only.py b1 datasette --tag v2.5.1`
- pipes and sockets: fd 5 pipe:[45834541]
- other open files: `/home/thnam/proviso-logs/vo.log`

### forkrec server (pid 703541)

- started 01:50:56Z (elapsed 300 min), CPU time 00:01:08, state S (sleeping), 1 threads, RSS 28560 kB, context switches 3446149 voluntary / 1005 involuntary
- blocked on (wchan): `hrtimer_nanosleep`; kernel stack: <PermissionError: [Errno 13] Permission denied>
- command: `/home/thnam/proviso-work/venv/bin/python -m dc_engine.forkrec`
- pipes and sockets: fd 0 pipe:[45834540], fd 1 pipe:[45834541]

### forkrec child 1 (pid 707685)

- started 01:52:13Z (elapsed 299 min), CPU time 00:00:03, state S (sleeping), 50 threads, RSS 169580 kB, context switches 537 voluntary / 110 involuntary
- blocked on (wchan): `futex_do_wait`; kernel stack: <PermissionError: [Errno 13] Permission denied>
- command: `/home/thnam/proviso-work/venv/bin/python -m dc_engine.forkrec`
- threads: 49 x S `futex_do_wait`, 1 x S `do_epoll_wait`; main thread `futex_do_wait`, CPU ticks 104
- pipes and sockets: fd 12 anon_inode:[eventpoll], fd 13 socket:[45827858] unix (unnamed), fd 14 socket:[45827859] unix (unnamed), fd 20 anon_inode:[eventpoll], fd 21 socket:[45827934] unix (unnamed), fd 22 socket:[45827935] unix (unnamed)
- open SQLite files: 20 (e.g. `/dev/shm/proviso-tmp-datasette/datasette_temp_4pmsr5aq.db`)
- other open files: `/dev/shm/proviso-tmp-datasette/#135493676 (deleted)`, `/dev/shm/proviso-tmp-datasette/#135493677 (deleted)`

### forkrec child 2 (pid 707702)

- started 01:52:13Z (elapsed 299 min), CPU time 00:00:02, state S (sleeping), 28 threads, RSS 141180 kB, context switches 1971 voluntary / 142 involuntary
- blocked on (wchan): `futex_do_wait`; kernel stack: <PermissionError: [Errno 13] Permission denied>
- command: `/home/thnam/proviso-work/venv/bin/python -m dc_engine.forkrec`
- threads: 27 x S `futex_do_wait`, 1 x S `do_epoll_wait`; main thread `futex_do_wait`, CPU ticks 163
- pipes and sockets: fd 12 anon_inode:[eventpoll], fd 13 socket:[45834980] unix (unnamed), fd 14 socket:[45834981] unix (unnamed), fd 20 anon_inode:[eventpoll], fd 21 socket:[45835020] unix (unnamed), fd 22 socket:[45835021] unix (unnamed)
- open SQLite files: 8 (e.g. `/dev/shm/proviso-tmp-datasette/datasette_temp_27wxzz29.db`)
- other open files: `/dev/shm/proviso-tmp-datasette/#135493692 (deleted)`, `/dev/shm/proviso-tmp-datasette/#135493693 (deleted)`

### forkrec child 3 (pid 707896)

- started 01:52:16Z (elapsed 299 min), CPU time 00:00:01, state S (sleeping), 14 threads, RSS 128952 kB, context switches 975 voluntary / 53 involuntary
- blocked on (wchan): `do_epoll_wait`; kernel stack: <PermissionError: [Errno 13] Permission denied>
- command: `/home/thnam/proviso-work/venv/bin/python -m dc_engine.forkrec`
- threads: 13 x S `futex_do_wait`, 1 x S `do_epoll_wait`; main thread `do_epoll_wait`, CPU ticks 98
- pipes and sockets: fd 12 anon_inode:[eventpoll], fd 13 socket:[45827932] unix (unnamed), fd 14 socket:[45827933] unix (unnamed)
- open SQLite files: 2 (e.g. `/dev/shm/proviso-tmp-datasette/datasette_temp_eg99oot5.db`)
- other open files: `/dev/shm/proviso-tmp-datasette/#135513135 (deleted)`, `/dev/shm/proviso-tmp-datasette/#135513136 (deleted)`

### leftover datasette server (pid 697942)

- started 01:48:49Z (elapsed 302 min), CPU time 00:00:27, state S (sleeping), 14 threads, RSS 151524 kB, context switches 177996 voluntary / 831 involuntary
- blocked on (wchan): `do_epoll_wait`; kernel stack: <PermissionError: [Errno 13] Permission denied>
- command: `/home/thnam/proviso-work/venv/bin/python -m datasette --memory -p 8041`
- threads: 13 x S `futex_do_wait`, 1 x S `do_epoll_wait`; main thread `do_epoll_wait`, CPU ticks 2109
- pipes and sockets: fd 1 pipe:[45808353], fd 2 pipe:[45808353], fd 3 anon_inode:[eventpoll], fd 4 socket:[45814561] unix (unnamed), fd 5 socket:[45814562] unix (unnamed), fd 11 socket:[45814563] tcp local :8041 remote :0 LISTEN
- open SQLite files: 1 (e.g. `/dev/shm/proviso-tmp-datasette/datasette_temp_v5ze4y2k.db`)

## Parts written by the recording

76 part files; the last writes at 02:06:24, 02:06:25, 02:06:26.

Raw capture: `~/proviso-logs/hang-926c6ed2cb.json` (not in the repository).

## Tool findings (reported, not fixed)

1. **The recorder's forked workers exit without running the tests' cleanup.** `dc_engine/forkrec.py` ends each forked
   worker with `os._exit(rc)` after `pytest.main`, which skips the interpreter's exit handlers (`atexit`, finalizers).
   Temporary files that a test suite removes at interpreter exit are therefore left behind after every recording. Here
   that was 182,022 entries (13 GB) in datasette's TMPDIR (`/dev/shm/proviso-tmp-datasette`): 69,673
   `datasette_temp_*.db` with 55,699 `-wal` and 55,699 `-shm` files, from the datasette recordings of 2026-11-30 and
   2026-12-01 (by hour of last write: 11-30 10h-12h, the v2.5 redo, 7.1 GB; 11-30 16h, 2.0 GB; 12-01 00h-02h, the v2.5.1
   redo, 3.1 GB). B1's own lane empties each worker's TMPDIR after each pair (`b1.cleanup_after_pair`), which is why the
   B1 datasette run of 11-28 left nothing; the redo lanes did not, so the files piled up until `/dev/shm` was full.
   Where else it is easy to measure (2026-12-01 07:50Z): `/tmp` holds 5,518 top-level entries, among them 411
   `sphinx-err-*.log` and 262 `tmp*-sphinx-imgmath` folders from sphinx's test runs (B1 sphinx, main slice), and 3,499
   other `tmp*` entries not attributed to a project. The other projects' recordings use `/tmp`, on the results disk
   (13% used), so they had no effect on memory.
2. **The recorder waits on its workers with no time limit.** With `PROVISO_RECORD_FILE_TIMEOUT` unset (as for every v2
   result), the fork server (`forkrec.main`, timeout 0) waits on each worker for as long as it runs, and `record.forked`
   waits on the fork server's output pipe. A worker that blocks (here three, each waiting on a lock after the filesystem
   filled) therefore stalls the whole recording, and nothing reports it: the job sat for 4 h 45 min. A file whose
   worker ends without writing its part (the 12 empty parts here) is left out of the map (`result()` returns `{}` when
   the timeout setting is off), so its tests are missing from the map rather than marked always.

Harness measures taken (2026-12-01): the recording watchdog (`research/v2/recwatch.py`), per-pair cleanup in every
recording lane (`research/v2/pairclean.py`), and a disk rule in the guard (`sidewatch2.sh`: /dev/shm, /tmp or the
results disk above 80% pauses the lanes between items and raises an event).
