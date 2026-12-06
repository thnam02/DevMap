#!/usr/bin/env python3
"""stallcheck.py (user, 2026-12-07): a lane step that has used no CPU for 30 minutes while no guard pauses it is
reported as "waiting on <what>". heartbeat.sh runs it every 30 minutes: its stdout is the "waiting:" part of
HEARTBEAT.txt; overnight.log gets a LANE WAITING line when a wait is first seen or what it waits on changes, and a
"LANE WAITING ended" line when the step uses CPU again or ends. (boto3's no-change check waited 11.7 h on
overnight/side.hold on 2026-12-06 while the heartbeat showed only "checks".)

  python3 stallcheck.py            one pass (prints the HEARTBEAT part, writes overnight.log lines)
  python3 stallcheck.py --dry-run  one pass, prints what it would log, keeps no state

Lane steps: every service under the user manager's app.slice and its sub-slices (each lane starts its steps with
systemd-run there: b1, b1x, b1h, b1h-chk, b3, b3-w<N>, the side units, ...). tmux scopes are not services.
No CPU: under 1 s of CPU time (the unit's cgroup cpu.stat usage_usec) since the last pass that saw more, over 30 min or
longer. A unit seen for the first time, or started again (new InvocationID), counts from that pass.
Paused by a guard (not reported): the unit is frozen; overnight/b1-pause-<project> exists for a project its processes
run; overnight/side.pause exists (the memory guard pauses side lanes); overnight/b3.pause or B3's memory guard holds a
B3 unit; overnight/main.window exists (a planned main-slice window) for the units that wait for it.
What: the side-lane gate (overnight/inflight/<unit>.json "waiting": side.hold or side.pause); else, from the unit's
processes, a file lock (named by path), disk I/O, or a sleep, with the command and its kernel wait channel.
State: overnight/stallcheck.json."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time

H = os.path.expanduser("~")
OV = os.path.join(os.environ.get("PROVISO_WORK") or os.path.join(H, "proviso-work", "v2"), "overnight")
STATE = os.path.join(OV, "stallcheck.json")
LOG = os.path.join(H, "proviso-logs", "overnight.log")
UID = os.getuid()
APP = f"/sys/fs/cgroup/user.slice/user-{UID}.slice/user@{UID}.service/app.slice"
IDLE_S = 1800
CPU_MIN_USEC = 1_000_000
WINDOW_UNITS = re.compile(r"^(b1h|b1h-chk|b3|b3-w\d+|side-.*|mc-.*|nriso.*)$")
NOT_LANE = re.compile(r"keep-?alive")   # the keep-alives idle by design; they are not lane steps


def units():
    """{unit: cgroup dir} for every service under app.slice."""
    out = {}
    for root, dirs, _ in os.walk(APP):
        for d in list(dirs):
            if d.endswith(".service") and not NOT_LANE.search(d):
                out[d[:-len(".service")]] = os.path.join(root, d)
                dirs.remove(d)
    return out


def _read(p, default=""):
    try:
        return open(p).read()
    except OSError:
        return default


def usage_usec(cg):
    m = re.search(r"^usage_usec (\d+)", _read(os.path.join(cg, "cpu.stat")), re.M)
    return int(m.group(1)) if m else 0


def procs(cg):
    out = []
    for root, _, files in os.walk(cg):
        if "cgroup.procs" in files:
            out += [int(x) for x in _read(os.path.join(root, "cgroup.procs")).split()]
    return out


def frozen(cg):
    return bool(re.search(r"^frozen 1", _read(os.path.join(cg, "cgroup.events")), re.M))


def invocation(u):
    try:
        return subprocess.run(["systemctl", "--user", "show", u, "-p", "InvocationID", "--value"],
                              capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def cmdline(pid):
    a = _read(f"/proc/{pid}/cmdline").split("\0")
    a = [x for x in a if x]
    if not a:
        return "?"
    words = [os.path.basename(a[0])] + [os.path.basename(x) if x.startswith("/") and x.endswith((".py", ".sh")) else x
                                        for x in a[1:]]
    return " ".join(words)[:140]


def proc_state(pid):
    s = _read(f"/proc/{pid}/stat")
    return s.rsplit(")", 1)[1].split()[0] if ")" in s else "?"


def parent(pid):
    s = _read(f"/proc/{pid}/stat")
    try:
        return int(s.rsplit(")", 1)[1].split()[1])
    except (IndexError, ValueError):
        return 0


def lock_wait(pid):
    """The path of a file lock PID waits for (/proc/locks '->' lines), or None."""
    for line in _read("/proc/locks").splitlines():
        if "->" not in line:
            continue
        f = line.split("->", 1)[1].split()
        if len(f) < 5 or f[3] != str(pid):
            continue
        ino = int(f[4].split(":")[-1])
        fd = f"/proc/{pid}/fd"
        for n in os.listdir(fd) if os.path.isdir(fd) else []:
            try:
                if os.stat(os.path.join(fd, n)).st_ino == ino:
                    return os.readlink(os.path.join(fd, n))
            except OSError:
                pass
        return f"inode {ino}"
    if "lock" in _read(f"/proc/{pid}/wchan"):   # this kernel does not list blocked waiters: name the files it holds open
        fd, paths = f"/proc/{pid}/fd", []
        for n in sorted(os.listdir(fd)) if os.path.isdir(fd) else []:
            try:
                t = os.readlink(os.path.join(fd, n))
            except OSError:
                continue
            if t.startswith("/") and not t.startswith(("/dev/", "/proc/")):
                paths.append(t)
        return ", ".join(paths) or "a file it holds open"
    return None


def guard_pause(u, cg, ps):
    """Why a guard (or a planned window) pauses the unit, or None."""
    if frozen(cg):
        return "frozen"
    cmds = " ".join(cmdline(p) for p in ps)
    for f in os.listdir(OV):
        m = re.fullmatch(r"b1-pause-([a-z0-9_]+)", f)
        if m and re.search(rf"\b{re.escape(m.group(1))}\b", cmds):
            return f"overnight/{f}"
    if os.path.exists(os.path.join(OV, "side.pause")) and (u.startswith(("side-", "mc-")) or _gate_state(u) == "waiting"):
        return "overnight/side.pause"
    if re.match(r"^b3(-w\d+)?$", u):
        if os.path.exists(os.path.join(OV, "b3.pause")):
            return "overnight/b3.pause"
        last = ""
        for line in _read(LOG).splitlines()[-3000:]:
            if "B3 GUARD: paused" in line or "B3 GUARD: resumed" in line:
                last = line
        if "B3 GUARD: paused" in last:
            return "B3's memory guard"
    if os.path.exists(os.path.join(OV, "main.window")) and WINDOW_UNITS.match(u):
        return "the main-slice window (overnight/main.window)"
    return None


def _gate_state(u):
    try:
        return json.load(open(os.path.join(OV, "inflight", f"{u}.json"))).get("state")
    except (OSError, ValueError):
        return None


def what(u, ps):
    if _gate_state(u) == "waiting":
        if os.path.exists(os.path.join(OV, "side.hold")):
            return "overnight/side.hold (the side-lane gate, sidegate.py: a lane's own step passes it with SIDE_HOLD_EXEMPT=1)"
        return "the side-lane gate (sidegate.py)"
    pset = set(ps)
    leaves = [p for p in ps if not any(parent(q) == p for q in pset)] or ps
    for p in leaves:
        lk = lock_wait(p)
        if lk:
            return f"a file lock on {lk} ({cmdline(p)})"
    for p in leaves:
        if proc_state(p) == "D":
            return f"disk I/O ({_read(f'/proc/{p}/wchan') or '?'}) in {cmdline(p)}"
    p = leaves[0] if leaves else None
    if p is None:
        return "no process"
    return f"a sleep in {cmdline(p)} (kernel wait: {_read(f'/proc/{p}/wchan') or '?'})"


def _fmt(s):
    return f"{s / 3600:.1f} h" if s >= 5400 else f"{round(s / 60)} min"


def main():
    dry = "--dry-run" in sys.argv
    now = time.time()
    st = {}
    if os.path.exists(STATE):
        try:
            st = json.load(open(STATE))
        except ValueError:
            st = {}
    seen, waiting, lines = {}, [], []
    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now))
    for u, cg in sorted(units().items()):
        ps = procs(cg)
        if not ps:
            continue
        inv, use = invocation(u), usage_usec(cg)
        s = st.get(u)
        if not s or s.get("inv") != inv:
            s = {"inv": inv, "usage": use, "active_at": now, "wait": None}
        elif use - s["usage"] >= CPU_MIN_USEC:
            s.update(usage=use, active_at=now)
        idle = now - s["active_at"]
        w = None
        if idle >= IDLE_S and not guard_pause(u, cg, ps):
            w = what(u, ps)
            desc = cmdline(max(ps))
            waiting.append(f"{u} waiting on {w} (no CPU for {_fmt(idle)})")
            if s.get("wait") != w:
                lines.append(f"{stamp} LANE WAITING: unit {u} ({desc}) has used no CPU for {_fmt(idle)} and no guard "
                             f"pauses it: waiting on {w}")
        elif s.get("wait"):
            lines.append(f"{stamp} LANE WAITING ended: unit {u} "
                         + ("is paused by a guard now" if idle >= IDLE_S else "uses CPU again"))
        s["wait"] = w
        seen[u] = s
    for u, s in st.items():
        if u not in seen and s.get("wait"):
            lines.append(f"{stamp} LANE WAITING ended: unit {u} is no longer running")
    print("waiting: " + ("; ".join(waiting) if waiting else "none"))
    if dry:
        for line in lines:
            print("  would log:", line)
        return
    if lines:
        with open(LOG, "a") as fh:
            fh.write("\n".join(lines) + "\n")
    tmp = STATE + ".tmp"
    json.dump(seen, open(tmp, "w"), indent=1)
    os.replace(tmp, STATE)


if __name__ == "__main__":
    main()
