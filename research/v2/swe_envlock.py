"""swe_envlock.py (user, 2026-12-06): one lock per SWE environment ($PROVISO_WORK/swe/envs/<env>), shared by B3, the
B1b reruns and the side lane's jobs that use these environments. A job installs into or runs an environment only while
it holds that environment's lock: $PROVISO_WORK/swe/envlocks/<env>.lock (flock, exclusive).

  hold(py, wait_busy=False, log=print)   take the lock of the environment `py` belongs to (blocking); a lock this
                                         process holds on another environment is released first. With wait_busy, also
                                         wait while another process runs from that environment (a job started before
                                         this lock existed holds none). The lock lasts until release() or process end.
  release()                              release the lock this process holds
  busy(py)                               [(pid, command)] of other processes running from that environment

An interpreter outside $PROVISO_WORK/swe/envs (not a SWE environment) takes no lock."""
from __future__ import annotations

import fcntl
import os
import time

SWE = os.path.join(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"), "swe")
ENVS = os.path.join(SWE, "envs")
LOCKS = os.path.join(SWE, "envlocks")
_held = {}   # env name -> open lock file


def env_of(py: str):
    """The environment's directory for an interpreter path (not resolved: SWE environments' python is a symlink)."""
    d = os.path.dirname(os.path.dirname(os.path.abspath(py)))
    return d if os.path.dirname(d) == ENVS else None


def busy(py: str) -> list:
    d = env_of(py)
    if not d:
        return []
    me, out = os.getpid(), []
    for q in os.listdir("/proc"):
        if not q.isdigit() or int(q) == me:
            continue
        try:
            cmd = open(f"/proc/{q}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace")
        except OSError:
            continue
        if d + os.sep in cmd:
            out.append((int(q), cmd[:200]))
    return out


def release():
    for name, fh in list(_held.items()):
        try:
            fcntl.flock(fh, fcntl.LOCK_UN)
            fh.close()
        finally:
            _held.pop(name, None)


def hold(py: str, wait_busy: bool = False, log=print) -> dict:
    d = env_of(py)
    if not d:
        return {}
    name = os.path.basename(d)
    if name in _held:
        return {"env": name, "lock_wait_s": 0.0}
    release()
    os.makedirs(LOCKS, exist_ok=True)
    fh = open(os.path.join(LOCKS, name + ".lock"), "a")
    t = time.time()
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        log(f"swe_envlock: waiting for the lock of environment {name}")
        fcntl.flock(fh, fcntl.LOCK_EX)
    _held[name] = fh
    out = {"env": name, "lock_wait_s": round(time.time() - t, 1)}
    if wait_busy:
        t, said = time.time(), False
        while True:
            b = busy(py)
            if not b:
                break
            if not said:
                log(f"swe_envlock: environment {name} is in use by {len(b)} other process(es) (first: pid {b[0][0]} "
                    f"{b[0][1][:120]}); waiting")
                said = True
            time.sleep(30)
        out["busy_wait_s"] = round(time.time() - t, 1)
    return out
