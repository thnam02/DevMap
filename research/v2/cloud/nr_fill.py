"""cloud/nr_fill.py (user, 2026-12-21 ~18:40Z): NameRTS on the cores B1c's plain runs leave free. The queued isolation jobs
(results/cloud/RESUME_C2D.md) in order, the next one handed to cloud/nriso_cloud.sh when no NameRTS job waits for a slot.
cloud/slot.sh starts a job (3 CPUs) only when B1c's runs, the round-2 replay and NameRTS stay within 16 declared CPUs,
none of the first two waits, and 25 GiB stay free beside its reserve; cloud/memguard.sh stops and requeues the youngest
one the moment that fails (nothing is frozen). The replay goes first: no NameRTS job is handed over while a replay unit could
start. B1 dask chunk 3 and B1 sympy are not run (memory, user's decision). Log ~/cloud-logs/nr_fill.log.
(user, 2026-12-23) After those (all handed over by then): the six held-out projects (NameRTS's own mode, offline as every
held-out run: cloud/nriso_cloud.sh heldout), then, lowest priority, B1 xarray again: only its pairs with no isolated
record run (namerts_isolation.py skips the others, cloud/cjob.sh skips chunks recorded with exit 0), under the
three-stop rule counted from its hand-over (~/cloud-queue/stopcount.since/b1-xarray, written then unless it exists:
cloud/memguard.sh). A job's optional 4th field is a tag: its STATE key is BENCH:NAME:TAG (the earlier keys unchanged)."""
import os
import subprocess
import time

H = "/home/thnam"
V = f"{H}/proviso-dev/research/v2"
JOBS = [("b1b", "sympy__sympy", None), ("b1", "xarray", None), ("b1", "dask", "0 1 2"), ("b1b", "sphinx-doc__sphinx", None),
        ("b3", "pydata__xarray", None), ("b3", "sphinx-doc__sphinx", None), ("b3", "sympy__sympy", None)]
# (user, 2026-12-23) held-out first, then the B1 xarray rerun (lowest priority)
JOBS += [("heldout", p, None) for p in ("boto3", "fsspec", "networkx", "packaging", "s3transfer", "urllib3")]
JOBS += [("b1", "xarray", None, "rerun-1223")]
STATE = f"{H}/cloud-queue/nr_fill.done"
SINCE = f"{H}/cloud-queue/stopcount.since"


def key(j):
    return f"{j[0]}:{j[1]}" + (f":{j[3]}" if len(j) > 3 and j[3] else "")


def sh(c):
    return subprocess.run(["bash", "-c", c], capture_output=True, text=True).stdout.strip()


def log(*a):
    with open(f"{H}/cloud-logs/nr_fill.log", "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + " ".join(map(str, a)) + "\n")


def main():
    log("start")
    while True:
        given = open(STATE).read().split() if os.path.exists(STATE) else []
        todo = [j for j in JOBS if key(j) not in given]
        if not todo:
            log("REPORT every NameRTS job handed over")
            return
        waits = sh("pgrep -af 'cloud/slot.sh [0-9]+ [0-9]+ nriso ' | awk '$3 ~ /slot.sh$/' | wc -l")
        used = int(sh("cat /tmp/cloudjobs/* 2>/dev/null | awk '{s += $1} END {print s + 0}'") or 0)
        mem = int(sh("awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo"))
        replay = "waiting" in (open(f"{H}/cloud-queue/wr2.state").read()
                                                                             if os.path.exists(f"{H}/cloud-queue/wr2.state") else "")
        b1c_waits = not (os.path.exists(f"{H}/cloud-queue/b1c.state") and open(f"{H}/cloud-queue/b1c.state").read().startswith("0 "))
        # (user, 2026-12-22) idle cores go to NameRTS: B1c's logical CPUs (b1c.state) and NameRTS's declared ones within 32
        try:
            bcpu = int(open(f"{H}/cloud-queue/b1c.state").read().split(" cpus ")[1].split()[0])
        except (OSError, IndexError, ValueError):
            bcpu = 32
        ncpu = int(sh("cat /tmp/cloudjobs/nriso-* 2>/dev/null | awk '{s += $1} END {print s + 0}'") or 0)
        if waits == "0" and not b1c_waits and bcpu + ncpu + 3 <= 32 and mem >= 41 and not replay:
            b, n, only = todo[0][:3]
            tag = todo[0][3] if len(todo[0]) > 3 else None
            if tag and tag.startswith("rerun") and not os.path.exists(f"{SINCE}/{b}-{n}"):
                # (user, 2026-12-23) a rerun of a left-out job: its memory stops count from now (cloud/memguard.sh)
                os.makedirs(SINCE, exist_ok=True)
                with open(f"{SINCE}/{b}-{n}", "w") as fh:
                    fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n")
            log(f"start {b} {n}{' ' + tag if tag else ''} chunks {only or 'all'}: B1c {bcpu} logical CPUs, NameRTS {ncpu} "
                f"declared, {mem} GiB available")
            subprocess.run(["tmux", "new-session", "-d", "-s", f"nriso-{b}-{n}" + (f"-{tag}" if tag else ""), "NRISO_PAR=2 " +
                            (f"NRISO_ONLY='{only}' " if only else "") + f"bash {V}/cloud/nriso_cloud.sh {b} {n}"])
            with open(STATE, "a") as fh:
                fh.write(key(todo[0]) + "\n")
            time.sleep(240)
        time.sleep(30)


if __name__ == "__main__":
    main()
