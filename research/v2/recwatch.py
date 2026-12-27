"""recwatch.py (user, 2026-12-01): recording watchdog, harness only (the tool is not changed).

A recording is Proviso's recorder run by a lane: the fork server `python -m dc_engine.forkrec` with its forked workers,
or the per-file `python -m pytest -p dc_engine.covplugin` runs. It is stalled when for 15 minutes (STALL_S) no worker
starts, its workers use no CPU (under 1 s in all) and write nothing, and no part of its map is written. Then the
watchdog
  1. records the state of every process of the recording (as results/v25/RECORDER_HANG_926c6ed2cb.md: status, threads
     and what each is blocked on, open pipes, sockets and files) and the test files in flight, in
     results/stalls/<project>-<pair>-<n>.json, one line in results/recorder_stalls.jsonl, and ~/proviso-logs/recwatch.log;
  2. kills the recording: the recorder's process subtree and the processes it left behind (parent gone, started from
     the recording's tree). The job itself is not killed: the recorder runs in the job's own process group, so killing
     that group would kill the lane;
  3. tells the job (overnight/recwatch/stalled/<reg>.json): pipeline.covmap retries the recording once; after a second
     stall it raises RecorderStalled and the lane marks the pair "recorder stalled" and moves on.
A recording whose job has no registration (it started before this code) is recorded and reported but not killed: the
old code would keep the incomplete map. Every stall is committed (recorder_stalls.jsonl and the state file).

  python research/v2/recwatch.py watch      the daemon (tmux recwatch)
  python research/v2/recwatch.py counts     stalls per project"""
from __future__ import annotations

import glob
import json
import os
import re
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
D = os.path.join(W, "overnight", "recwatch")
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
STALLS = os.path.join(RES, "recorder_stalls.jsonl")
STATE_DIR = os.path.join(RES, "stalls")
LOG = os.path.expanduser("~/proviso-logs/recwatch.log")
STALL_S = int(os.environ.get("RECWATCH_STALL_S", "900"))
POLL_S = 60
HZ = os.sysconf("SC_CLK_TCK")
DEV = os.path.expanduser("~/proviso-dev")


class RecorderStalled(RuntimeError):
    """The recording stalled twice (recwatch); the pair is marked "recorder stalled"."""


# ------------------------------------------------------------------------------------- the job's side (pipeline)

def where(out):
    """(project, pair) from a map path: .../<project>/b1/<pair12>/[valuerts-T/]covmap.json, .../b1b/<instance>/..."""
    parts = os.path.normpath(out).split(os.sep)
    for k, p in enumerate(parts):
        if p == "b1" and k + 1 < len(parts) and k > 0:
            return parts[k - 1], parts[k + 1]
        if p == "b1b" and k + 1 < len(parts):
            return "b1b " + parts[k + 1].rsplit("-", 1)[0], parts[k + 1]
    return "?", os.path.basename(os.path.dirname(out))


def begin(out, attempt):
    os.makedirs(os.path.join(D, "active"), exist_ok=True)
    reg = f"{os.getpid()}-{int(time.time() * 1000)}"
    project, pair = where(out)
    json.dump({"reg": reg, "pid": os.getpid(), "out": out, "project": project, "pair": pair, "attempt": attempt,
               "started": time.time()}, open(os.path.join(D, "active", f"{reg}.json"), "w"))
    return reg


def end(reg):
    """The watchdog's verdict for this recording (None: it did not stall)."""
    try:
        os.remove(os.path.join(D, "active", f"{reg}.json"))
    except OSError:
        pass
    p = os.path.join(D, "stalled", f"{reg}.json")
    if os.path.exists(p):
        v = json.load(open(p))
        os.remove(p)
        return v
    return None


# ------------------------------------------------------------------------------------------------ the daemon

def _rd(p):
    try:
        return open(p).read()
    except Exception as e:  # noqa: BLE001
        return f"<{type(e).__name__}>"


def _procs():
    out = {}
    for d in glob.glob("/proc/[0-9]*"):
        pid = int(d[6:])
        try:
            st = open(f"{d}/stat").read()
            cmd = open(f"{d}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="replace").strip()
        except OSError:
            continue
        f = st[st.rindex(")") + 2:].split()
        out[pid] = {"ppid": int(f[1]), "cpu": int(f[11]) + int(f[12]), "start": int(f[19]), "cmd": cmd}
    return out


def _io(pid):
    try:
        for line in open(f"/proc/{pid}/io"):
            if line.startswith("wchar:"):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _desc(procs, root):
    kids = {}
    for p, x in procs.items():
        kids.setdefault(x["ppid"], []).append(p)
    out, todo = [], [root]
    while todo:
        p = todo.pop()
        for c in kids.get(p, []):
            out.append(c)
            todo.append(c)
    return out


def _is_server(x):
    return "dc_engine.forkrec" in x["cmd"]


def _is_filerec(x):
    return "-m pytest" in x["cmd"] and "dc_engine.covplugin" in x["cmd"]


def recordings(procs):
    """{job pid: {"roots": [...], "workers": [...]}}: each job's recorder processes."""
    rec = {}
    for p, x in procs.items():
        par = procs.get(x["ppid"])
        if (_is_server(x) or _is_filerec(x)) and not (par and (_is_server(par) or _is_filerec(par))):
            r = rec.setdefault(x["ppid"], {"roots": [], "workers": []})
            r["roots"].append(p)
            r["workers"] += _desc(procs, p) if _is_server(x) else [p, *_desc(procs, p)]
    return rec


def _sockets():
    m = {}
    for proto in ("tcp", "tcp6"):
        for line in _rd(f"/proc/net/{proto}").splitlines()[1:]:
            c = line.split()
            if len(c) > 9:
                m[c[9]] = f"{proto} :{int(c[1].split(':')[1], 16)} -> :{int(c[2].split(':')[1], 16)} st {c[3]}"
    return m


def state(pid, socks):
    d = f"/proc/{pid}"
    if not os.path.exists(d):
        return {"pid": pid, "gone": True}
    st = {k: v.strip() for k, v in (l.split(":", 1) for l in _rd(f"{d}/status").splitlines() if ":" in l)
          if k in ("Name", "State", "PPid", "Threads", "VmRSS", "voluntary_ctxt_switches", "nonvoluntary_ctxt_switches")}
    th = []
    for t in sorted(glob.glob(f"{d}/task/*"))[:64]:
        s = _rd(f"{t}/stat")
        f = s[s.rindex(")") + 2:].split() if ")" in s else []
        th.append({"tid": int(t.rsplit("/", 1)[1]), "state": f[0] if f else "?", "wchan": _rd(f"{t}/wchan").strip(),
                   "cpu_ticks": int(f[11]) + int(f[12]) if len(f) > 12 else None})
    fds = {}
    for f in glob.glob(f"{d}/fd/*"):
        try:
            tgt = os.readlink(f)
        except OSError:
            continue
        if tgt.startswith("socket:["):
            tgt += " " + socks.get(tgt[8:-1], "")
        fds[f.rsplit("/", 1)[1]] = tgt
    ps = subprocess.run(["ps", "-o", "pid,ppid,pgid,etimes,time,stat,args", "-p", str(pid)], capture_output=True,
                        text=True).stdout.strip().splitlines()[-1:]
    env = _rd(f"{d}/environ").split("\0")
    cur = [e for e in env if e.startswith("PYTEST_CURRENT_TEST=")]
    return {"pid": pid, "ps": ps[0] if ps else "", "status": st, "wchan": _rd(f"{d}/wchan").strip(),
            "stack": _rd(f"{d}/stack").strip()[:500], "cwd": _rd_link(f"{d}/cwd"), "threads": th,
            "fds": dict(sorted(fds.items(), key=lambda kv: int(kv[0]))[:120]), "pytest_current_test": cur}


def _rd_link(p):
    try:
        return os.readlink(p)
    except OSError:
        return None


def _left_behind(procs, tree, since, exclude):
    """Processes whose parent is gone (re-parented to init or the user manager) that were started from the tree."""
    mgr = {p for p, x in procs.items() if x["cmd"].startswith("/lib/systemd/systemd --user") or
           x["cmd"].startswith("/usr/lib/systemd/systemd --user")} | {1}
    out = []
    for p, x in procs.items():
        if p in exclude or x["ppid"] not in mgr or x["start"] < since:
            continue
        env = _rd(f"/proc/{p}/environ")
        if tree and (tree in env or _rd_link(f"/proc/{p}/cwd") == tree):
            out.append(p)
    return out


def in_flight(procs, roots, workers):
    """The test files being recorded: exact for per-file runs (their command line); for the fork server, the parts not
    yet written in its record directory, mapped to the tree's test files in collection order (approximate)."""
    files = []
    for p in roots + workers:
        x = procs.get(p)
        if x and _is_filerec(x):
            files += [a for a in x["cmd"].split() if a.endswith(".py") or "::" in a]
    if files:
        return sorted(set(files)), "exact (command line)"
    srv = next((p for p in roots if p in procs and _is_server(procs[p])), None)
    if srv is None:
        return [], "unknown"
    tree = _rd_link(f"/proc/{srv}/cwd")
    env = dict(e.split("=", 1) for e in _rd(f"/proc/{srv}/environ").split("\0") if "=" in e)
    tmp = env.get("TMPDIR", "/tmp")
    best = None
    for rd in glob.glob(os.path.join(tmp, "dc-record-*")):
        try:
            p0 = json.load(open(os.path.join(rd, "part0.json")))
            f0 = next((k.split("::", 1)[0] for k in p0 if "::" in k), None)
        except (OSError, ValueError):
            continue
        if f0 and tree and os.path.exists(os.path.join(tree, f0)):
            if best is None or os.path.getmtime(rd) > os.path.getmtime(best):
                best = rd
    if not best:
        return [], "unknown (no record directory found)"
    idx = {int(m) for n in os.listdir(best) for m in re.findall(r"^part(\d+)\.json$", n)}
    tests = sorted(os.path.relpath(p, tree) for p in glob.glob(f"{tree}/tests/**/test_*.py", recursive=True))
    miss = [i for i in range(max(idx, default=-1) + 1) if i not in idx]
    return [tests[i] if i < len(tests) else f"part {i}" for i in miss][:20], \
        f"approximate: parts missing in {best} mapped to the tree's test files in sorted order"


def _commit(path, msg):
    rel = os.path.relpath(path, DEV)
    if rel.startswith(".."):
        return
    g = ["git", "-C", DEV, "-c", "user.name=thnam02", "-c", "user.email=tranhainam187@gmail.com"]
    subprocess.run(g + ["add", "--", rel], capture_output=True)
    for _ in range(5):
        if subprocess.run(g + ["commit", "-q", "-m", msg, "--", rel], capture_output=True).returncode == 0:
            break
        time.sleep(15)
    subprocess.run(["git", "-C", DEV, "push", "-q", "origin", "eval-pc"], capture_output=True,
                   env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})


def _log(msg):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + msg + "\n")


def _registration(job):
    for f in glob.glob(os.path.join(D, "active", "*.json")):
        try:
            r = json.load(open(f))
        except (OSError, ValueError):
            continue
        if r.get("pid") == job:
            return r
    return None


def _unit(pid):
    for line in _rd(f"/proc/{pid}/cgroup").splitlines():
        last = line.rsplit("/", 1)[-1]
        if last.endswith(".service"):
            return last[:-8]
    return None


def stall(job, rec, procs, track):
    reg = _registration(job)
    socks = _sockets()
    tree = next((_rd_link(f"/proc/{p}/cwd") for p in rec["roots"] if p in procs), None)
    since = min(procs[p]["start"] for p in rec["roots"] if p in procs)
    left = _left_behind(procs, tree, since, {job, *rec["roots"], *rec["workers"]})
    files, how = in_flight(procs, rec["roots"], rec["workers"])
    if reg:
        project, pair = reg["project"], reg["pair"]
    else:
        project, pair = "?", "?"
        cmd = procs.get(job, {}).get("cmd", "")
        m = re.search(r"b1\.py (\w+)", cmd) or re.search(r"valuerts_only\.py b1b?\s*(\w*)", cmd)
        project = m.group(1) if m else (_unit(job) or "?")
    os.makedirs(STATE_DIR, exist_ok=True)
    n = 1 + sum(1 for _ in glob.glob(os.path.join(STATE_DIR, f"{project.replace(' ', '_')}-{pair[:12]}-*.json")))
    sid = f"{project.replace(' ', '_')}-{pair[:12]}-{n}"
    doc = {"stall_id": sid, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "project": project, "pair": pair,
           "unit": _unit(job), "job": {"pid": job, "cmd": procs.get(job, {}).get("cmd", "")}, "tree": tree,
           "registered": bool(reg), "attempt": (reg or {}).get("attempt"), "idle_s": round(time.time() - track["progress"]),
           "test_files_in_flight": files, "in_flight_how": how,
           "processes": {"job": state(job, socks), **{f"recorder {p}": state(p, socks) for p in rec["roots"]},
                         **{f"worker {p}": state(p, socks) for p in rec["workers"]},
                         **{f"left behind {p}": state(p, socks) for p in left}}}
    killed = []
    if reg:
        for p in sorted(rec["workers"] + left, reverse=True) + rec["roots"]:
            try:
                os.kill(p, signal.SIGKILL)
                killed.append(p)
            except OSError:
                pass
        os.makedirs(os.path.join(D, "stalled"), exist_ok=True)
        json.dump({"stall_id": sid, "test_files_in_flight": files},
                  open(os.path.join(D, "stalled", f"{reg['reg']}.json"), "w"))
        action = f"killed ({len(killed)} processes); the harness retries once (attempt {reg.get('attempt')})"
    else:
        action = "recorded, not killed: the job started before the watchdog code (its old code would keep the incomplete map)"
    doc["action"], doc["killed"] = action, killed
    path = os.path.join(STATE_DIR, f"{sid}.json")
    json.dump(doc, open(path, "w"), indent=1)
    line = {"stall_id": sid, "at": doc["at"], "project": project, "pair": pair, "unit": doc["unit"],
            "attempt": doc["attempt"], "test_files_in_flight": files[:6], "idle_s": doc["idle_s"], "action": action,
            "state": os.path.relpath(path, RES)}
    with open(STALLS, "a") as fh:
        fh.write(json.dumps(line) + "\n")
    _log(f"STALL {sid} {action}; in flight: {files[:6]}")
    with open(os.path.expanduser("~/proviso-logs/overnight.log"), "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) +
                 f" RECORDER STALL: {project} {pair[:12]} ({doc['unit']}): {action}; in flight: {', '.join(files[:4])}\n")
    _commit(path, f"stalls/{sid}.json: process state of a stalled recording ({project} {pair[:12]})")
    _commit(STALLS, f"recorder_stalls.jsonl: {project} {pair[:12]} stalled ({'killed, retried' if reg else 'not killed'})")


def watch():
    track = {}   # job pid -> {"cpu", "io", "pids", "progress", "reported"}
    _log(f"watch start (stall after {STALL_S} s without progress)")
    while True:
        procs = _procs()
        recs = recordings(procs)
        now = time.time()
        for job, rec in recs.items():
            cpu = sum(procs[p]["cpu"] for p in rec["workers"] if p in procs)
            io = sum(_io(p) for p in rec["workers"])
            pids = set(rec["workers"])
            t = track.get(job)
            if t is None or not (set(rec["roots"]) & t["roots"]):
                track[job] = {"cpu": cpu, "io": io, "pids": pids, "roots": set(rec["roots"]), "progress": now,
                              "reported": False}
                continue
            if cpu - t["cpu"] >= HZ or io != t["io"] or pids - t["pids"]:
                t.update(cpu=cpu, io=io, pids=pids, progress=now, reported=False)
            elif now - t["progress"] >= STALL_S and not t["reported"]:
                try:
                    stall(job, rec, procs, t)
                except Exception as e:  # noqa: BLE001
                    _log(f"stall handling failed for job {job}: {e!r}")
                t["reported"] = True
        for job in [j for j in track if j not in recs]:
            del track[job]
        time.sleep(POLL_S)


def counts():
    out = {}
    for line in (open(STALLS) if os.path.exists(STALLS) else []):
        try:
            x = json.loads(line)
        except ValueError:
            continue
        out[x["project"]] = out.get(x["project"], 0) + 1
    return out


def line(project):
    """One line for a report: the project's recorder stalls."""
    n = counts().get(project, 0)
    return f"Recorder stalls (recwatch, results/recorder_stalls.jsonl): {n}" + \
        ("; a stalled pair's timing is not used for overhead." if n else ".")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "watch":
        watch()
    elif a and a[0] == "counts":
        print(json.dumps(counts(), indent=1))
    else:
        sys.exit(__doc__)
