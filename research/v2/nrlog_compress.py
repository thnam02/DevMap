"""(2026-12-12, user) Compress finished NameRTS/EkstaP per-run logs (WORK/<work>/nr-logs/NameBDP_trees/*.log) that no
running or queued job reads, so their space inside WSL's virtual disk is free for reuse (drive C: holds the disk).

  python nrlog_compress.py plan [GROUPS]          -> candidates and what is left out, with reasons (changes nothing)
  python nrlog_compress.py run [GROUPS]           -> compress the candidates, smallest first within each group

GROUPS (comma-separated, in this order by default): b1, heldout, b3-other, b3-sympy, b1b-sympy.
          Named only (user, 2026-12-20, cleanup before a WSL restart): b1-rest (B1_LEFT's projects: sqlalchemy, sphinx,
          xarray, dask; the reruns they were left for are no longer queued on the PC) and b1b-other (B1b's non-sympy
          repositories). Same rules: 2 h old, not open, verified before the log is removed.
  b1        B1 projects that are complete and not queued to run again: pvlib pygments loguru datasette sqlglot pylint
            seaborn sympy. Left out: sqlalchemy (the option (b) rerun of ranks 0-14 runs on it), sphinx, xarray and dask
            (their 1800 s limit reruns are still queued in b1v251_queue.sh). B1b's other repositories are not a group.
  heldout   the six held-out projects (boto3 fsspec networkx packaging s3transfer urllib3).
  b3-other  B3's non-sympy repositories (every case finished).
  b3-sympy  B3 sympy logs of an instance whose every case has a row (b3.cases()) and that no worker has in progress
            (results/b3/inprogress*.json). A log carries no instance id, so it is assigned by its worker (the tree
            b1-nr-w<i> / b1-ek-w<i> in the log) and time: it belongs to instance X when X was claimed by that worker
            (results/b3/claims/X.json: worker, since) and the log was born at or after X's start (the claim's time or
            X's directory's birth, less 60 s) and last written by X's end (the newest file in X's directory, plus
            300 s). A log is a candidate only when exactly one finished instance owns it and no unfinished instance of
            the same worker overlaps it. Anything else (no tree, born before any claim, an overlap) is left and listed.
  b1b-sympy (user, 2026-12-17, after C: filled on 12-16) B1b sympy's v2.5.1 run (slot_1216, from NRLOG_B1B_SINCE,
            2026-12-16T06:14:20Z): logs of an instance that has its row. Rows are read from the running worktree's
            results (NRLOG_B1B_RES, ~/devmap-v251-b1b/research/v2/results/b1b). A log is assigned by its worker (the
            tree b1-nr-w<i> / b1-ek-w<i>, as b3-sympy) and time: worker i's finished instances are taken in the order
            of rows.w<i>.jsonl; instance X ends when its R_selections.json was written (once, as X finishes) plus
            300 s and starts where the worker's previous finished instance ended (the run's start for the first). A
            log is a candidate when it was born and last written inside one such span. A log written after the
            worker's last finished instance belongs to the instance in progress and is left, as is a log with no tree
            or born before the run.
Every group: only logs last written 2 h or more ago, and never a file any process has open (checked again right
before each one). The ones that another queued or running job reads are only those created during that job's own run
(b1.tool_run_interrupted, namerts_isolation.py, tool_cost.py, b1_tool_rerun.py: mtime after their start), which are
never old enough to be candidates. The readers of stored logs use nrlog.py (883dcfe5 and the commits after it).

Per log, one at a time: drive C:'s free space (/mnt/c) must stay 1.5 GB above a quarter of the log's size, else
wait; the log is read once and written to X.log.gz.tmp (gzip level 6) while its sha256 and size are taken; the .tmp is
decompressed and its sha256 and size must match, and the log's size and mtime must be unchanged; the .tmp becomes
X.log.gz with the log's mtime; a manifest line (results/nrlog_manifest.jsonl: both sha256s and sizes) is written and
fsynced; only then is X.log removed. Any mismatch: the .tmp is removed, the log stays, and it is reported.
Overnight.log and nightwatch.alerts get a line when 10 GB, then every further 10 GB, have been made reusable."""
import glob
import gzip
import hashlib
import json
import os
import re
import sys
import time

V = os.path.dirname(os.path.abspath(__file__))
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
RES = os.path.join(V, "results")
MAN = os.path.join(RES, "nrlog_manifest.jsonl")
LOGS = os.path.expanduser("~/proviso-logs")
B1 = "pvlib pygments loguru datasette sqlglot pylint seaborn sympy".split()
B1_LEFT = {"sqlalchemy": "the option (b) rerun of ranks 0-14 runs on it",
           "sphinx": "its 1800 s limit reruns are queued (b1v251_queue.sh)",
           "xarray": "its 1800 s limit reruns are queued (b1v251_queue.sh)",
           "dask": "its 1800 s limit reruns are queued (b1v251_queue.sh)"}
HELDOUT = "boto3 fsspec networkx packaging s3transfer urllib3".split()
B1B_OTHER = "pydata__xarray sphinx-doc__sphinx pylint-dev__pylint mwaskom__seaborn pytest-dev__pytest pallets__flask".split()
AGE = 7200
GIB = 1 << 30
TREE = re.compile(rb"trees/b1-(?:nr|ek)-w(\d+)\b")


def nrdir(work):
    return os.path.join(W, work, "nr-logs", "NameBDP_trees")


def plain_logs(work):
    return sorted(glob.glob(os.path.join(nrdir(work), "*.log")))


def open_files():
    out = set()
    for fd in glob.glob("/proc/[0-9]*/fd/*"):
        try:
            out.add(os.readlink(fd))
        except OSError:
            pass
    return out


def born(f):
    m = re.search(r"_(\d+(?:\.\d+)?)\.log$", f)
    return float(m.group(1)) if m else None


def worker_of(f):
    with open(f, "rb") as fh:
        m = TREE.search(fh.read(1 << 20))
    return int(m.group(1)) if m else None


def b3_state():
    """{instance: finished?} for sympy, the claims, and B3's non-sympy repositories."""
    sys.path.insert(0, V)
    import b3   # noqa: E402
    done = set()
    for f in glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl")):
        for line in open(f):
            if line.strip():
                done.add(json.loads(line)["id"])
    inprog = set()
    for f in glob.glob(os.path.join(RES, "b3", "inprogress*.json")):
        inprog.add(json.load(open(f))["instance"])   # unreadable: raise, nothing is compressed
    fin, other = {}, set()
    for x, cs in b3.cases():
        ok = all(c["id"] in done for c in cs) and x["instance"] not in inprog
        if x["repo"] == "sympy__sympy":
            fin[x["instance"]] = ok
        else:
            other.add(x["repo"])
            if not ok:
                raise SystemExit(f"B3 {x['instance']} ({x['repo']}) is not finished: b3-other is not a group now")
    claims = {os.path.basename(f)[:-5]: json.load(open(f)) for f in glob.glob(os.path.join(RES, "b3", "claims", "*.json"))}
    return fin, claims, sorted(other)


def _ts(s):
    return time.mktime(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ")) - time.timezone


def b3_sympy_spans(fin, claims):
    spans = {}
    for inst, c in claims.items():
        if inst not in fin:
            continue
        d = os.path.join(W, "b3-sympy__sympy", "b3", inst)
        start = _ts(c["since"])
        try:
            st = os.statx(d) if hasattr(os, "statx") else None
            if st is not None and getattr(st, "stx_btime", None):
                start = min(start, st.stx_btime)
        except OSError:
            pass
        end = float("inf")
        if fin[inst]:
            end = 0.0
            for root, _dirs, files in os.walk(d):
                for n in files + [root]:
                    try:
                        end = max(end, os.lstat(os.path.join(root, n)).st_mtime)
                    except OSError:
                        pass
            end += 300
        spans[inst] = (int(c["worker"]), start - 60, end, fin[inst])
    return spans


B1B_RES = os.environ.get("NRLOG_B1B_RES", os.path.expanduser("~/devmap-v251-b1b/research/v2/results/b1b"))
B1B_SINCE = os.environ.get("NRLOG_B1B_SINCE", "2026-12-16T06:14:20Z")


def b1b_sympy_spans(left):
    """{worker: [(instance, start, end)]} of the v2.5.1 B1b sympy run's finished instances, in row order."""
    spans, since = {}, _ts(B1B_SINCE)
    for f in sorted(glob.glob(os.path.join(B1B_RES, "rows.w*.jsonl"))):
        w = int(re.search(r"rows\.w(\d+)\.jsonl$", f).group(1))
        prev, out = since, []
        for line in open(f):
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("repo") != "sympy__sympy" or (r.get("proviso") or {}).get("version") != "2.5.1":
                continue
            sel = os.path.join(W, "b1b-sympy__sympy", "b1b", r["id"], "R_selections.json")
            end = os.stat(sel).st_mtime + 300 if os.path.exists(sel) else None
            if end is None or end <= prev:
                left.append((f"b1b-sympy worker {w}", f"{r['id']}: no R_selections.json or out of order; "
                                                       f"the worker's later logs are left"))
                break
            out.append((r["id"], prev, end))
            prev = end
        spans[w] = out
    return spans, since


def candidates(groups):
    """[(group, path, size, note)] in order, and [(path or work, why)] left out."""
    now, out, left = time.time(), [], []

    def take(group, work, note_of=None):
        rows = []
        for f in plain_logs(work):
            st = os.stat(f)
            if now - st.st_mtime < AGE:
                left.append((f, "last written under 2 h ago"))
                continue
            note = note_of(f, st) if note_of else ""
            if note is None:
                continue
            rows.append((group, f, st.st_size, note))
        out.extend(sorted(rows, key=lambda r: r[2]))

    for p, why in B1_LEFT.items():
        left.append((os.path.join(W, p), why))
    if "b1" in groups:
        for p in B1:
            take("b1", p)
    if "heldout" in groups:
        for p in HELDOUT:
            take("heldout", p)
    if "b1-rest" in groups:   # (user, 2026-12-20) B1_LEFT's projects: no rerun of them runs or is queued on the PC now
        for p in B1_LEFT:
            take("b1-rest", p)
    if "b1b-other" in groups:   # (user, 2026-12-20) B1b's non-sympy repositories (no B1b job runs or is queued on the PC)
        for r in B1B_OTHER:
            take("b1b-other", f"b1b-{r}")
    if "b3-other" in groups or "b3-sympy" in groups:
        fin, claims, other = b3_state()
        if "b3-other" in groups:
            for r in other:
                take("b3-other", f"b3-{r}")
        if "b3-sympy" in groups:
            spans = b3_sympy_spans(fin, claims)

            def owner(f, st):
                w, b = worker_of(f), born(f)
                if w is None or b is None:
                    left.append((f, "no worker tree or no birth time in the log"))
                    return None
                own = [i for i, (wk, s, e, ok) in spans.items() if wk == w and s <= b and st.st_mtime <= e]
                busy = [i for i, (wk, s, e, ok) in spans.items() if wk == w and not ok and s <= st.st_mtime]
                if busy:
                    left.append((f, f"worker {w}: instance in progress {busy}"))
                    return None
                if len(own) != 1 or not spans[own[0]][3]:
                    left.append((f, f"worker {w}: owner not one finished instance ({own})"))
                    return None
                return own[0]
            take("b3-sympy", "b3-sympy__sympy", owner)
    if "b1b-sympy" in groups:
        bspans, since = b1b_sympy_spans(left)

        def b1b_owner(f, st):
            w, b = worker_of(f), born(f)
            if w is None or b is None:
                left.append((f, "no worker tree or no birth time in the log"))
                return None
            if b < since:
                left.append((f, "born before the v2.5.1 run"))
                return None
            own = [i for i, s_, e in bspans.get(w, []) if s_ <= b and st.st_mtime <= e]
            if len(own) != 1:
                left.append((f, f"worker {w}: not inside one finished instance (in progress, or across two) {own}"))
                return None
            return own[0]
        take("b1b-sympy", "b1b-sympy__sympy", b1b_owner)
    return out, left


def cfree():
    s = os.statvfs("/mnt/c")
    return s.f_bavail * s.f_frsize


def say(msg, alert=False):
    line = f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} NRLOG: {msg}\n"
    for f in ["overnight.log"] + (["nightwatch.alerts"] if alert else []):
        with open(os.path.join(LOGS, f), "a") as fh:
            fh.write(line)
    print(line, end="", flush=True)


def compress(group, f, note):
    st0 = os.stat(f)
    gz, tmp = f + ".gz", f + ".gz.tmp"
    h, n = hashlib.sha256(), 0
    with open(f, "rb") as src, gzip.open(tmp, "wb", compresslevel=6) as dst:
        while True:
            b = src.read(1 << 20)
            if not b:
                break
            h.update(b)
            n += len(b)
            dst.write(b)
    with open(tmp, "rb") as fh:
        os.fsync(fh.fileno())
    h2, n2 = hashlib.sha256(), 0
    with gzip.open(tmp, "rb") as fh:
        while True:
            b = fh.read(1 << 20)
            if not b:
                break
            h2.update(b)
            n2 += len(b)
    st1 = os.stat(f)
    if (h.hexdigest(), n) != (h2.hexdigest(), n2) or n != st0.st_size or (st1.st_size, st1.st_mtime) != (st0.st_size, st0.st_mtime):
        os.remove(tmp)
        say(f"MISMATCH, kept as it was: {f} (read {n} sha {h.hexdigest()[:12]}, gz {n2} sha {h2.hexdigest()[:12]}, "
            f"size {st0.st_size}->{st1.st_size})", alert=True)
        return 0
    os.utime(tmp, (st0.st_atime, st0.st_mtime))
    os.replace(tmp, gz)
    gsz = os.path.getsize(gz)
    gh = hashlib.sha256()
    with open(gz, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            gh.update(b)
    rec = {"log": os.path.relpath(f, W), "size": n, "sha256": h.hexdigest(), "mtime": st0.st_mtime,
           "gz": os.path.relpath(gz, W), "gz_size": gsz, "gz_sha256": gh.hexdigest(), "group": group,
           "instance": note or None, "verified": "decompressed stream: same sha256 and size",
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    with open(MAN, "a") as fh:
        fh.write(json.dumps(rec) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.remove(f)
    return n - gsz


def run(groups):
    for f in glob.glob(os.path.join(W, "*", "nr-logs", "NameBDP_trees", "*.log.gz.tmp")):
        os.remove(f)   # a run stopped mid-file: its log is still there, unchanged
    todo, left = candidates(groups)
    done = 0
    for line in open(MAN) if os.path.exists(MAN) else []:
        r = json.loads(line)
        done += r["size"] - r["gz_size"]
    step = int(done // (10 * GIB)) + 1
    say(f"run {','.join(groups)}: {len(todo)} logs, {sum(r[2] for r in todo) / GIB:.2f} GB; left out {len(left)}")
    for group, f, size, note in todo:
        if not os.path.exists(f):
            continue
        while cfree() - size // 4 < 1.5 * GIB:
            print(time.strftime("%H:%M:%S"), f"C: {cfree() / GIB:.2f} GB free: waiting before {os.path.basename(f)}", flush=True)
            time.sleep(300)
        if os.path.realpath(f) in open_files() or f in open_files():
            print("open by a process, left:", f, flush=True)
            continue
        if time.time() - os.stat(f).st_mtime < AGE:
            continue
        done += compress(group, f, note)
        print(time.strftime("%H:%M:%S"), group, os.path.relpath(f, W), f"{size / GIB:.2f} GB", f"total {done / GIB:.2f} GB",
              flush=True)
        if done >= step * 10 * GIB:
            say(f"{done / GIB:.1f} GB made reusable inside the virtual disk so far (manifest results/nrlog_manifest.jsonl); "
                f"C: {cfree() / GIB:.2f} GB free", alert=True)
            step += 1
    say(f"run {','.join(groups)} ended: {done / GIB:.2f} GB made reusable in all; C: {cfree() / GIB:.2f} GB free")


def plan(groups):
    todo, left = candidates(groups)
    by = {}
    for g, f, s, note in todo:
        by.setdefault(g, [0, 0])
        by[g][0] += 1
        by[g][1] += s
    print(json.dumps({"candidates": {g: {"logs": n, "gb": round(s / GIB, 2)} for g, (n, s) in by.items()},
                      "total_gb": round(sum(r[2] for r in todo) / GIB, 2),
                      "b3_sympy_instances": sorted({r[3] for r in todo if r[0] == "b3-sympy"}),
                      "left": [[os.path.relpath(f, W), why] for f, why in left]}, indent=1))


def case(name, since, until):
    """(user, 2026-12-20) one finished NameRTS isolation case (a nriso_full.sh unit, its result rows written and
    pushed): its own logs, those born at or after the case's start (less 60 s) and last written by its end (plus
    300 s), in any WORK/*/nr-logs, compressed at once (no 2 h wait: the case is over and nothing reads them), each as
    `run` does (verified, manifest line, original removed after). A log any process has open is left."""
    t0, t1 = float(since) - 60, float(until) + 300
    todo = []
    for f in sorted(glob.glob(os.path.join(W, "*", "nr-logs", "NameBDP_trees", "*.log"))):
        b, st = born(f), os.stat(f)
        if b is not None and b >= t0 and st.st_mtime <= t1:
            todo.append((f, st.st_size))
    say(f"case {name}: {len(todo)} logs, {sum(x[1] for x in todo) / GIB:.2f} GB")
    done = 0
    for f, size in todo:
        while cfree() - size // 4 < 1.5 * GIB:
            print(time.strftime("%H:%M:%S"), f"C: {cfree() / GIB:.2f} GB free: waiting before {os.path.basename(f)}", flush=True)
            time.sleep(300)
        if os.path.realpath(f) in open_files() or f in open_files():
            print("open by a process, left:", f, flush=True)
            continue
        done += compress("nriso-case", f, name)
    say(f"case {name} ended: {done / GIB:.2f} GB made reusable; C: {cfree() / GIB:.2f} GB free")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "case" and len(a) == 4:
        case(a[1], a[2], a[3])
        sys.exit(0)
    gs = (a[1] if len(a) > 1 else "b1,heldout,b3-other,b3-sympy,b1b-sympy").split(",")
    {"plan": plan, "run": run}[a[0]](gs)
