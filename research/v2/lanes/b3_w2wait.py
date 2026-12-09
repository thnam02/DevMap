#!/usr/bin/env python3
"""b3_w2wait.py (user, 2026-12-09): starts B3's third sympy worker (tmux b3-w2: b3_run.sh 2, unit b3-w2 on CPUs 6,7 from
overnight/b3.cpus.b3-w2, the sympy cap of overnight/b3.memmax.sympy, 10G) only when all of these hold:
  1. B1 sqlalchemy and its suite-limit reruns are done: overnight/sqla.done is a file (sqla_lane.sh replaces the
     directory by the file only after the limit reruns);
  2. the dask window is done: overnight/dask_window.done;
  3. no window is open: neither overnight/main.window nor overnight/b3.pause exists (the quiet-machine window pauses B3
     anyway; the worker is not started into it);
  4. MemAvailable above 12 GB at three checks in a row, a minute apart;
  5. the measured per-worker peak leaves room, at each of those checks: MemAvailable, less what the running workers can
     still grow to their measured peak, less one more such peak, stays above B3's memory guard pause line (5 GB). The
     peak is the highest PSS peak measured on any sympy row so far (set-up `instance_steps` or case `steps`,
     `pss_peak_mb`); a running worker's current size is the PSS of its unit's processes.
CPUs 6,7 (core 3): the held-out lane, which used them, has ended; CPUs 0-5, which sqlalchemy frees, go to its tool rerun
(sqla_rerun.sh, CPUs 0-5) after the dask window. Same fixed order (SYMPY_ORDER.json), claims, locks, cap, guard and
deadline as the other two workers (b3.py; b3_run.sh with the rundone check). At the start it also starts the
memory-pressure sidecar again so that it reads rows.w2 (mempressure.py LANES "b3-w2"; its state is on disk).
It starts nothing while overnight/b3.stop, b3.stopped, b3.done or a b3.memkill.<UNIT> exists, or after the deadline;
then it ends and says why. Runs in tmux b3-w2wait while overnight/b3.w2-wait exists (resume_all.sh); removes that file
when it ends. Decisions go to overnight.log."""
import glob
import json
import os
import subprocess
import time

H = os.path.expanduser("~")
OV = os.path.join(H, "proviso-work", "v2", "overnight")
R = os.path.join(H, "proviso-dev", "research", "v2", "results", "b3")
FLAG = os.path.join(OV, "b3.w2-wait")
NEED_MB = 12 * 1024
GUARD_MB = 5 * 1024   # b3.py PAUSE_BELOW_AVAIL_MB
DEADLINE = "2026-12-18T00:00:00Z"
CG = f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service/app.slice"
RUNNING = ("b3", "b3-w1")


def say(msg):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} {msg}"
    print(line, flush=True)
    with open(os.path.join(H, "proviso-logs", "overnight.log"), "a") as fh:
        fh.write(line + "\n")


def avail_mb():
    for line in open("/proc/meminfo"):
        if line.startswith("MemAvailable:"):
            return int(line.split()[1]) // 1024
    return 0


def blocked():
    return ([f for f in ("b3.stop", "b3.stopped", "b3.done") if os.path.exists(os.path.join(OV, f))]
            + sorted(os.path.basename(f) for f in glob.glob(os.path.join(OV, "b3.memkill.*"))))


def peak_mb():
    """(highest PSS peak MB over every sympy row's set-up and case steps, where)"""
    best = (0, None)
    for p in sorted(glob.glob(os.path.join(R, "rows.w*.jsonl"))):
        for line in open(p):
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("repo") != "sympy__sympy":
                continue
            for part in ("instance_steps", "steps"):
                for v in (r.get(part) or {}).values():
                    if (v.get("pss_peak_mb") or 0) > best[0]:
                        best = (v["pss_peak_mb"], r["instance"])
    return best


def unit_pss_mb(unit):
    try:
        pids = [int(x) for x in open(os.path.join(CG, unit + ".service", "cgroup.procs")).read().split()]
    except OSError:
        return None
    kb = 0
    for pid in pids:
        try:
            for line in open(f"/proc/{pid}/smaps_rollup"):
                if line.startswith("Pss:"):
                    kb += int(line.split()[1])
        except OSError:
            pass
    return kb // 1024


def active(unit):
    return subprocess.run(["systemctl", "--user", "is-active", "-q", unit]).returncode == 0


def end(msg):
    say("B3 W2 WAIT: " + msg)
    try:
        os.remove(FLAG)
    except OSError:
        pass
    raise SystemExit(0)


def main():
    say("B3 W2 WAIT starts (user, 2026-12-09): the third sympy worker (CPUs 6,7, 10G) waits for B1 sqlalchemy and its "
        "limit reruns (sqla.done a file), the dask window (dask_window.done), no open window, MemAvailable above 12 GB at "
        "3 checks a minute apart, and room for the measured per-worker peak above the 5 GB guard line")
    ok, last_said, last_why = 0, 0, ""
    while True:
        if blocked():
            end(f"not started: {', '.join(blocked())} exists")
        if time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) >= DEADLINE:
            end("not started: the sympy deadline passed")
        wait = [w for w, c in (("B1 sqlalchemy or its limit reruns not done (sqla.done not a file)",
                                not os.path.isfile(os.path.join(OV, "sqla.done"))),
                               ("the dask window not done", not os.path.exists(os.path.join(OV, "dask_window.done"))),
                               ("a window is open (main.window or b3.pause)",
                                os.path.exists(os.path.join(OV, "main.window")) or os.path.exists(os.path.join(OV, "b3.pause"))))
                if c]
        if wait:
            ok = 0
            why = "; ".join(wait)
            if why != last_why or time.time() - last_said > 6 * 3600:
                say("B3 W2 WAIT: waiting (" + why + ")")
                last_said, last_why = time.time(), why
            time.sleep(300)
            continue
        pk, where = peak_mb()
        av = avail_mb()
        grow = 0
        for u in RUNNING:
            if active(u):
                now = unit_pss_mb(u)
                grow += max(0, pk - (now or 0))
        room = av - grow - pk
        fits = av > NEED_MB and room >= GUARD_MB
        ok = ok + 1 if fits else 0
        why = (f"MemAvailable {av} MB, running workers can still grow {grow} MB, one more peak {pk} MB ({where}): "
               f"{room} MB left against the 5 GB guard line")
        if not fits and (why[:40] != last_why[:40] and time.time() - last_said > 3600):
            say("B3 W2 WAIT: no room yet: " + why)
            last_said, last_why = time.time(), why
        if ok >= 3:
            open(os.path.join(OV, "b3.cpus.b3-w2"), "w").write("6,7\n")
            subprocess.run(["tmux", "kill-session", "-t", "=mempressure"], capture_output=True)
            subprocess.run(["systemd-run", "--user", "--scope", "--quiet", "--collect", "--slice=app-tmux.slice", "tmux",
                            "new-session", "-d", "-s", "mempressure",
                            f"cd {H}/proviso-dev/research/v2 && PROVISO_WORK={H}/proviso-work/v2 python3 -u mempressure.py "
                            f"watch >> {H}/proviso-logs/mempressure.log 2>&1"])
            subprocess.run(["systemd-run", "--user", "--scope", "--quiet", "--collect", "--slice=app-tmux.slice", "tmux",
                            "new-session", "-d", "-s", "b3-w2",
                            f"bash {H}/proviso-logs/bin/b3_run.sh 2 >> {H}/proviso-logs/b3_lane.log 2>&1"])
            time.sleep(2)
            alive = subprocess.run(["tmux", "has-session", "-t", "=b3-w2"], capture_output=True).returncode == 0
            end(f"third worker {'started' if alive else 'FAILED to start'} (tmux b3-w2, unit b3-w2, CPUs 6,7, 10G): "
                + why + "; at 3 checks")
        time.sleep(60)


if __name__ == "__main__":
    main()
