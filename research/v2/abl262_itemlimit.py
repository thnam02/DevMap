"""abl262_itemlimit.py (user, 2026-12-25): the ablation's item time limit (ABLATION_V262_PLAN.md section 2). Every
minute, for each ablation process (abl262.py b1|b1b|b3, abl262_part.py run), its item state (sidegate's
overnight/inflight/pid<PID>.json: item and start time at its gate) is read; an item running 2 hours or more gets a
timed-out record appended to the lane's own records file (with the variant folders its caches show, as far as they
go), then the process is stopped. The lane's runner restarts it where it has a restart left; where none starts within
2 minutes, this script starts the same command in its own lane (same limits). A timed-out item counts as done for
resume (abl262.py, abl262_part.py), so it is never tried again in the lane.

  abl262_itemlimit.py watch [--once]     (log lines to V262_LOG)
"""
from __future__ import annotations

import calendar
import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
LOG = os.environ.get("V262_LOG", os.path.expanduser("~/proviso-logs/v262.log"))
INFL = os.path.join(WORK, "overnight", "inflight")
LIMIT = 2 * 3600
DRY = os.environ.get("ABL_LIMIT_DRY") == "1"   # test: print, do nothing
PY = os.path.expanduser("~/proviso-work/venv-v26/bin/python")
RES = os.path.join(HERE, "results")


def log(msg):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + f" abl262_itemlimit: {msg}\n")


def procs():
    """[(pid, argv after the interpreter)] of the ablation processes."""
    out = []
    for d in glob.glob("/proc/[0-9]*"):
        try:
            argv = open(os.path.join(d, "cmdline"), "rb").read().split(b"\0")
        except OSError:
            continue
        argv = [a.decode(errors="replace") for a in argv if a]
        if len(argv) >= 3 and argv[0].endswith("python") and argv[1] in ("abl262.py", "abl262_part.py",
                                                                          "abl262_rebuilt.py", "abl262_b3rebuilt.py",
                                                                          "abl262_b3split.py"):
            if (argv[1] == "abl262.py" and argv[2] in ("b1", "b1b", "b3")) or argv[2] == "run":
                out.append((int(os.path.basename(d)), argv[1:]))
    return out


def out_file(args):
    if args[0] == "abl262_b3split.py":
        return os.path.join(WORK, "abl262parts", f"b3-lane{args[2]}.jsonl"), "b3", None
    if args[0] == "abl262_b3rebuilt.py":
        return os.path.join(WORK, "abl262parts", "b3rebuilt.jsonl"), "b3", None
    if args[0] == "abl262_rebuilt.py":
        return os.path.join(WORK, "abl262parts", f"rebuilt-{args[2]}.jsonl"), "b1b", args[2]
    if args[0] == "abl262_part.py":
        return os.path.join(WORK, "abl262parts", f"b1b-{args[2]}.jsonl"), "b1b", args[2]
    bench = args[1]
    if bench == "b1":
        return os.path.join(RES, "b1", args[2], "ablation-v2.6.2.jsonl"), "b1", args[2]
    return os.path.join(RES, bench, "ablation-v2.6.2.jsonl"), bench, (args[2] if len(args) > 2 else None)


def tree_dirs(bench, proj, item_id):
    if bench == "b1":
        base = os.path.join(WORK, proj, "trees")
    else:
        repo = item_id.split("::")[0].rsplit("-", 1)[0]
        base = os.path.join(WORK, f"{bench}-{repo}", "trees")
    return base


def progress(base):
    """The newest file of each variant cache folder of the lane's trees (abl262 / abl262p)."""
    parts = []
    for c in glob.glob(os.path.join(base, ".abl262*-v26caches")):
        for v in sorted(os.listdir(c)):
            fs = glob.glob(os.path.join(c, v, "*"))
            if fs:
                t = max(os.path.getmtime(f) for f in fs)
                parts.append((t, v))
    parts.sort()
    return [f"{v} {time.strftime('%H:%M:%SZ', time.gmtime(t))}" for t, v in parts]


def full_id(bench, proj, short, rows_hint):
    """The item's id in the lane's rows (the gate names B1 items by a 10-character prefix)."""
    if bench != "b1":
        return short
    p = os.path.join(RES, "b1", proj, "rerun-v2.6.0", "rows.jsonl")
    if os.path.exists(p):
        for l in open(p):
            if l.strip():
                i = json.loads(l)["id"]
                if i.startswith(short):
                    return i
    return short


def once():
    now = time.time()
    for pid, args in procs():
        f = os.path.join(INFL, f"pid{pid}.json")
        try:
            st = json.load(open(f))
        except (OSError, ValueError):
            continue
        if st.get("state") != "running" or st.get("pid") != pid:
            continue
        t0 = calendar.timegm(time.strptime(st["at"], "%Y-%m-%dT%H:%M:%SZ"))
        if DRY:
            out, bench, proj = out_file(args)
            print(pid, " ".join(args), st["item"], f"{int((now - t0) / 60)} min", os.path.relpath(out, HERE),
                  progress(tree_dirs(bench, proj or st["item"].split()[2], st["item"].split()[-1]))[-3:])
            continue
        if now - t0 < LIMIT:
            continue
        out, bench, proj = out_file(args)
        words = st["item"].split()          # "v26rerun b1 PROJECT ID" / "v26rerun b1b ID" / "v26rerun b3 ID"
        short = words[-1]
        if bench == "b1" and proj is None:
            proj = words[2]
        iid = full_id(bench, proj, short, None)
        prog = progress(tree_dirs(bench, proj, iid))
        rec = {"id": iid, **({"repo": iid.split("::")[0].rsplit("-", 1)[0]} if bench != "b1" else {}),
               "error": f"timed out: still running after 2 h (item limit, ABLATION_V262_PLAN.md, 2026-12-25)",
               "timed_out": True, "item_started": st["at"],
               "stopped": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               "progress_caches": prog, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        with open(out, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        log(f"{st['item']} timed out ({int((now - t0) / 60)} min, started {st['at']}); record appended to "
            f"{os.path.relpath(out, HERE) if out.startswith(HERE) else out}; caches: {', '.join(prog[-4:]) or 'none'}")
        os.kill(pid, 15)
        for _ in range(60):
            if not os.path.exists(f"/proc/{pid}"):
                break
            time.sleep(1)
        log(f"pid {pid} ({' '.join(args)}) stopped")
        time.sleep(120)
        if not any(a == args for _, a in procs()):
            if bench == "b1":
                for d in glob.glob(os.path.join(WORK, proj, "trees", "abl262")) + \
                        glob.glob(os.path.join(WORK, proj, "trees", ".abl262-v26caches")):
                    subprocess.run(["rm", "-rf", d])
            u = f"abl262lane-c{int(time.time())}"
            subprocess.Popen(["systemd-run", "--user", "--scope", "--quiet", f"--unit={u}", "-p", "MemoryMax=14G",
                              "-p", "MemorySwapMax=0", "-p", "CPUQuota=100%", "nice", "-n", "19", "ionice", "-c3",
                              "env", f"PROVISO_WORK={WORK}", f"V262_LOG={LOG}", PY, *args],
                             cwd=HERE, stdout=open(LOG, "a"), stderr=subprocess.STDOUT, start_new_session=True)
            log(f"no restart by its runner: {' '.join(args)} continued in {u}")


def main():
    a = sys.argv[1:]
    if not a or a[0] != "watch":
        sys.exit(__doc__)
    log("start (limit 2 h per item)")
    while True:
        try:
            once()
        except Exception as x:  # noqa: BLE001
            log(f"error {x!r}")
        if "--once" in a:
            return
        time.sleep(60)


if __name__ == "__main__":
    main()
