#!/usr/bin/env python3
"""b3_start.py (user, 2026-12-06, the B3 lane's go): starts B3's workers by the fit rule, then exits.

  1. Worker 0 (tmux b3: b3_run.sh 0) as soon as the fit check allows: MemAvailable above 8 GB at three checks in a row
     one minute apart (user, 2026-12-06: MemAvailable, so reclaimable page cache does not count as used). This may be
     before B1 xarray finishes.
  2. Worker 1 (tmux b3-w1: b3_run.sh 1) once B1 xarray has finished (overnight/xarray_freed.json has the key
     heldout_third_worker; or unit b1x inactive with 50 ok xarray rows), by the same fit check, while worker 0 still
     has non-sympy cases (no overnight/b3.phase1.w0). b3.py makes it take only instances on a SWE environment other
     than worker 0's.
Nothing starts while overnight/b3.stop, b3.stopped, b3.done or a b3.memkill.<UNIT> (user, 2026-12-08) exists. Decisions go to overnight.log.
Runs in tmux b3-start (resume_all.sh starts it again after a restart; a running lane is never started twice: its lock)."""
import glob
import json
import os
import subprocess
import sys
import time

H = os.path.expanduser("~")
DEV = os.path.join(H, "proviso-dev", "research", "v2")
OV = os.path.join(H, "proviso-work", "v2", "overnight")
sys.path.insert(0, DEV)
os.environ.setdefault("PROVISO_WORK", os.path.join(H, "proviso-work", "v2"))
import b3  # noqa: E402

START_AVAIL_MB = 8 * 1024   # MemAvailable (user, 2026-12-06)


def say(msg):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}"
    print(line, flush=True)
    with open(os.path.join(H, "proviso-logs", "overnight.log"), "a") as fh:
        fh.write(line + "\n")


def blocked():
    return ([f for f in ("b3.stop", "b3.stopped", "b3.done") if os.path.exists(os.path.join(OV, f))]
            + sorted(os.path.basename(f) for f in glob.glob(os.path.join(OV, "b3.memkill.*"))))


def tmux_alive(name):
    return subprocess.run(["tmux", "has-session", "-t", "=" + name], capture_output=True).returncode == 0


def start(name, worker):
    cmd = f"bash {H}/proviso-logs/bin/b3_run.sh {worker} >> {H}/proviso-logs/b3_lane.log 2>&1"
    subprocess.run(["systemd-run", "--user", "--scope", "--quiet", "--collect", "--slice=app-tmux.slice",
                    "tmux", "new-session", "-d", "-s", name, cmd])
    time.sleep(2)
    return tmux_alive(name)


def wait_fit(what):
    ok, last_said = 0, 0
    while True:
        if blocked():
            say(f"B3 START: {what} not started ({', '.join(blocked())} exists)")
            return False
        av = b3.mem_available_mb()
        ok = ok + 1 if av > START_AVAIL_MB else 0
        if ok >= 3:
            say(f"B3 START: {what} fits: MemAvailable {av} MB above {START_AVAIL_MB} MB at 3 checks a minute apart "
                f"(the lanes' memory.current {b3.lanes_mb()} MB with page cache)")
            return True
        if time.time() - last_said > 1800:
            say(f"B3 START: {what} waits for the fit check: MemAvailable {av} MB ({ok} of 3 checks in a row above {START_AVAIL_MB} MB)")
            last_said = time.time()
        time.sleep(60)


def xarray_finished():
    try:
        if "heldout_third_worker" in json.load(open(os.path.join(OV, "xarray_freed.json"))):
            return True
    except (OSError, ValueError):
        pass
    if subprocess.run(["systemctl", "--user", "is-active", "-q", "b1x"]).returncode == 0:
        return False
    n = 0
    for f in glob.glob(os.path.join(DEV, "results", "b1", "xarray", "rows.w*.jsonl")):
        for line in open(f):
            try:
                n += json.loads(line).get("status") == "ok"
            except ValueError:
                pass
    return n >= 50


def main():
    if not tmux_alive("b3") and not os.path.exists(os.path.join(OV, "b3.phase1.w0")):
        if not wait_fit("worker 0"):
            return
        say("B3 START: worker 0 " + ("started (tmux b3)" if start("b3", 0) else "FAILED to start (tmux b3)"))
    said = False
    while not xarray_finished():
        if not said:
            say("B3 START: worker 1 waits for B1 xarray to finish (overnight/xarray_freed.json)")
            said = True
        time.sleep(120)
    if os.path.exists(os.path.join(OV, "b3.phase1.w0")):
        say("B3 START: B1 xarray finished; worker 1 not started: worker 0 has no non-sympy case left")
        return
    say("B3 START: B1 xarray finished; worker 1 is started if it fits by the same rule")
    if not wait_fit("worker 1"):
        return
    if os.path.exists(os.path.join(OV, "b3.phase1.w0")):
        say("B3 START: worker 1 not started: worker 0 has no non-sympy case left")
        return
    say("B3 START: worker 1 " + ("started (tmux b3-w1)" if start("b3-w1", 1) else "FAILED to start (tmux b3-w1)"))


if __name__ == "__main__":
    main()
