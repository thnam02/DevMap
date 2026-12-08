#!/usr/bin/env python3
"""b3_w1wait.py (user, 2026-12-08): starts B3's second worker in the sympy phase (tmux b3-w1: b3_run.sh 1, unit b3-w1
on CPU 9, the sympy cap of overnight/b3.memmax.sympy) only when all of these hold:
  1. (dropped, user 2026-12-09: B1 sqlalchemy's end, overnight/sqla.done, is no longer waited for);
  2. the first sympy instance has been measured: worker 0 wrote its first sympy row, and twice that instance's peak
     fits under 12 GB, so the 12 GB of item 3 holds room for two such workers; otherwise it starts nothing, says so and
     ends. The peak is the PSS peak of the step's processes (`pss_peak_mb`) over its set-up, `instance_steps`, and its
     first case, `steps` (user 2026-12-09; it was the unit's cgroup peak, which counts page cache: sympy-22005 had
     cgroup 6,212 MB, PSS 3,933 MB);
  3. MemAvailable above 12 GB at three checks in a row, a minute apart.
Once started, the second worker pauses at a case boundary when MemAvailable falls below the guard's pause line
(b3.py's memory guard, as before).
It starts nothing while overnight/b3.stop, b3.stopped, b3.done or a b3.memkill.<UNIT> exists, or after the deadline;
then it ends and says why. Runs in tmux b3-w1wait while overnight/b3.w1-wait exists (resume_all.sh); removes that file
when it ends. Decisions go to overnight.log."""
import glob
import json
import os
import subprocess
import time

H = os.path.expanduser("~")
OV = os.path.join(H, "proviso-work", "v2", "overnight")
R = os.path.join(H, "proviso-dev", "research", "v2", "results", "b3")
FLAG = os.path.join(OV, "b3.w1-wait")
NEED_MB = 12 * 1024
DEADLINE = "2026-12-18T00:00:00Z"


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


def first_peak():
    """(instance, peak MB) of worker 0's first sympy instance, from its first row with instance_steps; None before."""
    p = os.path.join(R, "rows.w0.jsonl")
    if not os.path.exists(p):
        return None
    for line in open(p):
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("repo") == "sympy__sympy" and r.get("instance_steps"):
            pk = max([v.get("pss_peak_mb") or 0 for v in (r.get("instance_steps") or {}).values()]
                     + [v.get("pss_peak_mb") or 0 for v in (r.get("steps") or {}).values()])
            return r["instance"], pk
    return None


def end(msg):
    say("B3 W1 WAIT: " + msg)
    try:
        os.remove(FLAG)
    except OSError:
        pass
    raise SystemExit(0)


def main():
    say("B3 W1 WAIT starts (rule of 2026-12-09, user): the second worker waits for the first sympy instance's PSS "
        "peak (twice it under 12 GB) and MemAvailable above 12 GB at 3 checks a minute apart; B1 sqlalchemy's end "
        "is no longer a condition")
    ok, last_said, told = 0, 0, set()
    while True:
        if blocked():
            end(f"not started: {', '.join(blocked())} exists")
        if time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) >= DEADLINE:
            end("not started: the sympy deadline passed")
        fp = first_peak()
        sq = True   # (user, 2026-12-09) B1 sqlalchemy's end is no longer waited for
        if fp and 2 * fp[1] > NEED_MB:
            end(f"not started: the first sympy instance ({fp[0]}) had a PSS peak of {fp[1]} MB; two such workers do not fit "
                f"under 12 GB; waiting for the user")
        if fp and "peak" not in told:
            say(f"B3 W1 WAIT: first sympy instance {fp[0]} had a PSS peak of {fp[1]} MB: room for two under 12 GB")
            told.add("peak")
        if not (fp and sq):
            ok = 0
            if time.time() - last_said > 6 * 3600:
                say("B3 W1 WAIT: waiting (" + ", ".join(x for x, y in (("B1 sqlalchemy not finished", not sq),
                                                                       ("first sympy instance not measured", not fp)) if y) + ")")
                last_said = time.time()
            time.sleep(300)
            continue
        av = avail_mb()
        ok = ok + 1 if av > NEED_MB else 0
        if ok >= 3:
            subprocess.run(["systemd-run", "--user", "--scope", "--quiet", "--collect", "--slice=app-tmux.slice", "tmux",
                            "new-session", "-d", "-s", "b3-w1",
                            f"bash {H}/proviso-logs/bin/b3_run.sh 1 >> {H}/proviso-logs/b3_lane.log 2>&1"])
            time.sleep(2)
            alive = subprocess.run(["tmux", "has-session", "-t", "=b3-w1"], capture_output=True).returncode == 0
            end(f"second worker {'started' if alive else 'FAILED to start'} (tmux b3-w1, unit b3-w1, CPU 9): "
                f"first sympy instance PSS peak {fp[1]} MB, MemAvailable {av} MB above 12 GB at 3 checks")
        time.sleep(60)


if __name__ == "__main__":
    main()
