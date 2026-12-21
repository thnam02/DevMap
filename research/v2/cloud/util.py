"""cloud/util.py (user, 2026-12-21 ~18:40Z): "every check, log busy cores, free memory, jobs waiting and why". One line (10 s
sample) to ~/cloud-logs/util.log; `python cloud/util.py loop` writes one every 5 minutes. Counts of jobs only: nothing of
the tool comparison."""
import glob
import json
import os
import subprocess
import sys
import time

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, V)
import b1c as C  # noqa: E402
from cloud import b1c_sched as S  # noqa: E402

H = "/home/thnam"


def stat():
    out = {}
    for l in open("/proc/stat"):
        f = l.split()
        if f[0].startswith("cpu") and f[0] != "cpu":
            v = list(map(int, f[1:9]))
            out[int(f[0][3:])] = (sum(v) - v[3] - v[4], sum(v))
    return out


def procs(pat):
    r = subprocess.run(["pgrep", "-af", pat], capture_output=True, text=True).stdout
    return [l.split() for l in r.splitlines() if len(l.split()) > 2 and l.split()[2].endswith((".sh",))]


def line():
    a = stat()
    time.sleep(10)
    b = stat()
    busy = {c: (b[c][0] - a[c][0]) / max(1, b[c][1] - a[c][1]) for c in b}
    cores = sum(max(busy[c] for c in core) >= 0.5 for core in S.PHYS)
    mem = int(next(l.split()[1] for l in open("/proc/meminfo") if l.startswith("MemAvailable"))) // 1048576
    top = int(open(S.CAPF).read()) if os.path.exists(S.CAPF) else S.CORES
    fl = S.inflight()
    run = {}
    for p, r, _ in fl.values():
        run.setdefault(p, []).append(r)
    slot = {f[6]: 1 for f in procs("cloud/slot.sh [0-9]+ [0-9]+ [a-z]+ ") if len(f) > 6 and f[2].endswith("slot.sh")}
    nl = sum(len(v) for p, v in run.items() if S.is_long(p))
    wait = []
    try:
        pins = json.load(open(S.PINF))
        rc = open(S.WRC).read().strip()
    except (OSError, ValueError):
        pins, rc = {}, ""
    held = {c for i in pins.values() for c in S.PHYS[i]} | {int(x) for x in rc.split(",") if x}
    short = [c for core in S.PHYS for c in core if c not in held]
    for p in C.START:
        if C.machine_of(p) != "cloud" or C.cands(p) is None:
            continue
        n = len(C.to_run(p, run.get(p, [])))
        if n:
            why = "one at a time (shared environment)" if p in S.ONE_AT_A_TIME and run.get(p) else \
                f"{nl} long runs, {S.LONG_MAX} places with a core each" if S.is_long(p) and nl >= S.LONG_MAX else \
                f"{len(fl) - nl} short runs in {len(short)} places" if not S.is_long(p) else "starts at the next round"
            wait.append(f"{p} {n} ({why})")
    k = [x for x in slot if x.startswith("b1c-")]
    wr = [os.path.basename(d)[3:-8] for d in glob.glob(f"{S.CG}/cj-wr2-*.service") + glob.glob(f"{S.CG}/cj-wp2-*.service")]
    nr = [os.path.basename(d)[3:-8] for d in glob.glob(f"{S.CG}/cj-nriso-*.service")]
    try:
        ws = open(f"{H}/cloud-queue/wr2.state").read().strip()
    except OSError:
        ws = "?"
    full = f"{len(rc.split(',')) // 2 if rc else 0} cores reserved"
    left = 7 - len(open(f"{H}/cloud-queue/nr_fill.done").read().split()) if os.path.exists(f"{H}/cloud-queue/nr_fill.done") else 7
    why16 = open(S.CAP16).read().strip() if os.path.exists(S.CAP16) else ""
    out = (f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} busy: {cores} of {len(S.PHYS)} cores, {sum(busy.values()):.1f} CPUs; "
           f"available {mem} GiB; B1c {len(fl)} of {top} ({nl} long){' [16: ' + why16 + ']' if why16 else ''}, {len(k)} waiting for a slot; "
           f"B1c candidates waiting: {'; '.join(wait) or 'none'}; round 2: {len(wr)} units active, replay {ws} ({full}); "
           f"NameRTS: {len(nr)} running, {sum(x.startswith('nriso-') for x in slot)} waiting, {left} jobs not handed over (only when no B1c run and no replay unit waits)")
    with open(f"{H}/cloud-logs/util.log", "a") as fh:
        fh.write(out + "\n")
    return out


if __name__ == "__main__":
    while True:
        print(line(), flush=True)
        if sys.argv[1:] != ["loop"]:
            break
        time.sleep(290)
