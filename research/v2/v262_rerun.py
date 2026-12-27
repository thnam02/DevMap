"""v262_rerun.py (user, 2026-12-23): the order-in-file replay of Track E (v26_rerun.py) with the final tool
proviso-v2.6.2 (47a4243395ab, worktree ~/devmap-v262, its src imported before anything else as b1c_tools.py does), on
the four benchmarks Track E covered (B1, held-out, B1b, B3), from the stored recordings only (stored maps, base
outcomes, confirmed failures): no test is run, no recording is redone, no environment is touched.

Only the tag and the tool change. v26_rerun.py's code does everything else unchanged (rows chosen, trees built,
scoring, checks), with these settings replaced:
  configurations  check (every switch off: compared with the stored v2.5.1 entry, as Track E) and v2.6.2+order
                  (PROVISO_FIX=default,F2: v2.6.0+order's switches; v2.6.2's selection code equals v2.6.0's, the tag adds
                  only impact.warm_base, a recording step); Track E's v2.6.0 default configuration is not redone
  rows            beside Track E's, in folders orderinfile-v2.6.2 (B1 results/b1/<p>/orderinfile-v2.6.2/rows.jsonl,
                  held-out results/heldout/b1/<p>/..., B1b results/b1b/..., B3 results/b3/...)
  side files      <PROVISO_WORK>/v262rerun/<bench>/<project>/<id>/<sc>_selections.json (Track E's v26rerun/ untouched)
  tree            trees/v262o, deleted (with its cache folder) as soon as each item's row is written
  gate            before each item (V.gate): no timing block running (tmux session or active systemd user unit whose
                  name holds trackf, timing, slot or b1b and runs something), C: free above 12.5 GiB (at 12.5 or less
                  this job's own trees are deleted and it waits, checking every 5 min; logged in ~/proviso-logs/v262.log
                  only), then sidegate (side.pause)
The comparison with the stored v2.6.0+order rows is orderinfile_cmp.py's.

  v262_rerun.py preflight | b1 PROJECT | heldout PROJECT | b1b [REPO] | b3 [REPO] | status
  v262_rerun.py watch     the timing-block reading for the held-out namespace (every 60 s, until killed)
Run with nice -n 19 ionice -c3 under a 14G memory cap (lanes/v262_jobs.sh)."""
from __future__ import annotations

import atexit
import contextlib
import glob
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.environ.get("V262_TREE") or os.path.expanduser("~/devmap-v262")
COMMIT = "47a4243395ab19f62e881fe64fb1a26951486ca3"   # proviso-v2.6.2, the final tool (user, 2026-12-22)
TAG, VERSION = "proviso-v2.6.2", "2.6.2"
sys.path[:0] = [os.path.join(WT, "src"), HERE]
from dc_engine import impact as I, importstate as IS  # noqa: E402,E401
assert os.path.realpath(I.__file__).startswith(os.path.realpath(WT) + os.sep), I.__file__
assert os.path.realpath(IS.__file__).startswith(os.path.realpath(WT) + os.sep), IS.__file__
import v26_rerun as R  # noqa: E402
import v26_eval as V  # noqa: E402
import pipeline as PL  # noqa: E402

LOG = os.path.expanduser(os.environ.get("V262_LOG") or "~/proviso-logs/v262.log")
GiB = 1 << 30
C_MIN = 12.5            # GiB (the harness's "GB", cdisk_watch.sh): at or below, own trees deleted and the job waits
TIMING_WORDS = ("trackf", "timing", "slot", "b1b")
IDLE_CMDS = {"bash", "sh", "zsh", "dash", "tail", "less"}
WAIT_S = 300
_ORIG_GATE = V.gate


def log(*a):
    line = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + " ".join(str(x) for x in a)
    print(line, flush=True)
    with open(LOG, "a") as fh:
        fh.write(line + "\n")


def c_free():
    s = os.statvfs("/mnt/c")
    return s.f_bavail * s.f_frsize / GiB


def _children(pid):
    try:
        return open(f"/proc/{pid}/task/{pid}/children").read().split()
    except OSError:
        return []


WATCH = os.path.join(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"), "overnight",
                     "v262.timingblock")   # written by `v262_rerun.py watch` (this job's own file)


def timing_blocks():
    """Inside a held-out network namespace tmux and the user's systemd cannot be reached: the watcher's last reading
    (`v262_rerun.py watch`, every 60 s, started by lanes/v262_jobs.sh) is used; a missing or stale one (over 300 s)
    counts as a block."""
    if os.environ.get("HELDOUT_NETNS"):
        try:
            x = json.load(open(WATCH))
            if time.time() - x["at"] <= 300:
                return x["blocks"]
        except (OSError, ValueError, KeyError):
            pass
        return ["watcher reading missing or stale"]
    return _timing_blocks()


def watch():
    while True:
        x = {"at": time.time(), "blocks": _timing_blocks()}
        open(WATCH + ".new", "w").write(json.dumps(x))
        os.replace(WATCH + ".new", WATCH)
        time.sleep(60)


def _timing_blocks():
    """Names of tmux sessions / active systemd user units whose name holds a timing word and that run something: a unit
    that is active, or a session whose pane process is not an idle shell or log viewer, or has a child process."""
    out = []
    r = subprocess.run(["tmux", "list-panes", "-a", "-F", "#{session_name}\t#{pane_pid}\t#{pane_current_command}"],
                       capture_output=True, text=True)
    for line in r.stdout.splitlines():
        try:
            s, pid, cmd = line.split("\t")
        except ValueError:
            continue
        if any(w in s.lower() for w in TIMING_WORDS) and (cmd not in IDLE_CMDS or _children(pid)):
            out.append(f"tmux:{s}({cmd})")
    r = subprocess.run(["systemctl", "--user", "list-units", "--state=active", "--no-legend", "--plain"],
                       capture_output=True, text=True)
    for line in r.stdout.splitlines():
        u = (line.split() or [""])[0]
        if any(w in u.lower() for w in TIMING_WORDS):
            out.append(f"unit:{u}")
    return sorted(set(out))


OWN_TREE_NAMES = ["v262o", "abl262"]   # trees only this job makes (and their v26_eval.Caches folders)


def own_trees():
    out = []
    for n in OWN_TREE_NAMES:
        out += glob.glob(os.path.join(PL.BASE_WORK, "*", "trees", n)) + \
            glob.glob(os.path.join(PL.BASE_WORK, "*", "trees", "." + n + "-v26caches"))
    return sorted(out)


def drop_trees():
    """Between items only: every tree of this job (none is in use at a gate)."""
    for d in own_trees():
        shutil.rmtree(d, ignore_errors=True)


def gate(item):
    said = set()
    while True:
        tb, cf = timing_blocks(), c_free()
        why = []
        if tb:
            why.append("timing block " + ",".join(tb))
        if cf <= C_MIN:
            drop_trees()
            cf = c_free()
            if cf <= C_MIN:
                why.append(f"C: free {cf:.2f} GiB (12.5 or less)")
        if not why:
            break
        key = "; ".join(why)
        if key not in said:
            log("WAIT before", item, ":", key)
            said.add(key)
        time.sleep(WAIT_S)
    _ORIG_GATE(item)   # sidegate: side.pause / side.hold (its state file, inflight/pid<pid>.json, removed at exit)
    log("item", item, f"C: {c_free():.2f} GiB")


def _drop_state():
    import sidegate
    u = sidegate._unit()
    if u == f"pid{os.getpid()}":   # not a service: sidegate named the state file after this process
        with contextlib.suppress(OSError):
            os.remove(os.path.join(sidegate.D, "inflight", f"{u}.json"))


atexit.register(_drop_state)


def setup(confs, tree_name, side_root):
    """v26_rerun with proviso-v2.6.2 and these configurations."""
    R.TAG, R.VERSION, R.TOP, R.TREE = TAG, VERSION, WT, tree_name
    R.git = lambda *a, cwd=WT: subprocess.run(["git", "-C", cwd, *a], capture_output=True, text=True).stdout.strip()
    R.CONFS = confs
    R.NAMES = ["check"] + [c for c, _ in confs]
    R.TIMING_NOTE = ("selection times measured at nice 19 / idle I/O beside other jobs, map caches cold per item: not "
                     "for timing")
    rel = {"tag": TAG, "version": VERSION, "commit": COMMIT, "default_set": list(I.DEFAULT_FIXES),
           "env": {"check": {"PROVISO_FIX": ""}, "v2.6.2+order": {"PROVISO_FIX": "default,F2"}},
           "written": "fixed in v262_rerun.py (no release file)"}
    R.load_release = lambda: rel

    def load_map(path, rel_):
        with R.env_of({"PROVISO_FIX": None}):   # read as the released default reads it (F6's loader)
            return I.load_map(path) if hasattr(I, "load_map") else PL.jload(path)
    R.load_map = load_map

    def side_dir(bench, proj, rid):
        import re
        return os.path.join(PL.BASE_WORK, side_root, bench, proj or "-", re.sub(r"[^A-Za-z0-9_.-]+", "_", rid))
    R.side_dir = side_dir
    V.gate = gate
    R.V.gate = gate
    _reset = PL.reset
    PL.reset = lambda t: _reset(t) if os.path.isdir(os.path.join(t, ".git")) else None

    def _heldout_netns(name):   # v26_rerun's, re-executing this script (not v26_rerun.py) inside the namespace
        import heldout_b1 as H
        if name in H.ONLINE or os.environ.get("HELDOUT_NETNS") in ("1", "2"):
            return
        ns = H.netns(name)
        if ns is H.NETNS2:
            H.netns_hosts()
        os.environ["HELDOUT_NETNS"] = "2" if ns is H.NETNS2 else "1"
        log(f"heldout {name}: selecting inside the network namespace (NETNS{os.environ['HELDOUT_NETNS']})")
        os.execvp(ns[0], ns + [sys.executable, os.path.abspath(sys.argv[0])] + sys.argv[1:])
    R._heldout_netns = _heldout_netns
    return rel


def tree_of():
    """The item's tree and its cache folder (v26_eval.Caches)."""
    t = os.path.join(PL.WORK, "trees", R.TREE)
    return t, os.path.join(os.path.dirname(t), "." + os.path.basename(t) + "-v26caches")


def after_row():
    """The item's row is written: its tree goes."""
    for d in tree_of():
        shutil.rmtree(d, ignore_errors=True)


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "watch":
        watch()
    setup([("v2.6.2+order", "orderinfile-v2.6.2")], "v262o", "v262rerun")
    _append = R.append_row

    def append_row(bench, proj, conf_dir, row):
        _append(bench, proj, conf_dir, row)
        if conf_dir == R.CONFS[-1][1]:
            after_row()
    R.append_row = append_row
    if a[0] == "preflight":
        print(json.dumps(R.preflight(R.load_release())))
        return
    sys.argv = [sys.argv[0]] + a
    R.main()


if __name__ == "__main__":
    main()
