"""pairclean.py (user, 2026-12-01): after each pair, what its test runs left behind is removed, in every lane that
records (B1 does this in b1.cleanup_after_pair; the ValueRTS-only redo and B1b now do it too). The tool is not changed.

lane_tmpdir(label): a TMPDIR of the lane's own, a 'proviso-tmp-<label>' folder under the lane's TMPDIR (/dev/shm for
datasette) or /tmp, set in os.environ (pipeline.env passes it to every test run and recording), emptied after each pair.
clean(tmp, trees): processes a test started and left running (pipeline.env's PROVISO_PY in their environment; working
directory under one of the lane's trees or its TMPDIR) are killed, and the TMPDIR is emptied. Returns what was removed."""
from __future__ import annotations

import os
import shutil
import signal

DISK_PAUSE = os.path.join(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"), "overnight",
                          "disk.pause")


def lane_tmpdir(label):
    base = os.environ.get("TMPDIR") or "/tmp"
    if os.path.basename(base.rstrip("/")).startswith("proviso-tmp"):
        d = os.path.join(base, label)
    else:
        d = os.path.join(base, f"proviso-tmp-{label}")
    os.makedirs(d, exist_ok=True)
    os.environ["TMPDIR"] = d
    return d


def _ancestors():
    out, p = set(), os.getpid()
    while p > 1:
        out.add(p)
        try:
            p = int(open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[1])
        except (OSError, ValueError, IndexError):
            break
    return out


def clean(tmp, trees=()):
    anc, killed = _ancestors(), []
    roots = [os.path.realpath(t) + "/" for t in trees if t] + ([os.path.realpath(tmp) + "/"] if tmp else [])
    for pid in (int(x) for x in os.listdir("/proc") if x.isdigit()):
        if pid in anc:
            continue
        try:
            if b"PROVISO_PY=" not in open(f"/proc/{pid}/environ", "rb").read():
                continue
            cwd = os.path.realpath(os.readlink(f"/proc/{pid}/cwd")) + "/"
        except OSError:
            continue
        if any(cwd.startswith(r) for r in roots):
            try:
                cmd = open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace")[:120]
                os.kill(pid, signal.SIGKILL)
                killed.append(cmd.strip())
            except OSError:
                pass
    n, size = 0, 0
    if tmp and os.path.isdir(tmp):
        for root, _, files in os.walk(tmp):
            for f in files:
                n += 1
                try:
                    size += os.lstat(os.path.join(root, f)).st_size
                except OSError:
                    pass
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp, exist_ok=True)
    return {"killed": killed[:10], "killed_n": len(killed), "tmp_files": n, "tmp_mb": round(size / 1048576, 1)}


def wait_disk():
    """Between items: wait while the guard's disk rule holds (overnight/disk.pause: /dev/shm, /tmp or the results disk
    above 80% full)."""
    import time
    while os.path.exists(DISK_PAUSE):
        time.sleep(60)
