"""b1c_tools.py (user, 2026-12-21; results/B1C_PREREG.md, step 4): the tools on one frozen B1c pair, by B1's own code
(b1.run_pair) with the tagged ValueRTS (proviso-v2.6.2, its worktree's src imported before anything else).

  - The pair's plain runs are not repeated: every outcomes file the step-2 run stored for it (base, S, F, the 3 + 3
    re-runs) is read back, and the tree has the same name and path as in step 2. An outcomes file that is not stored
    is run and listed in the row (plain_runs_made).
  - warm_check.py on every selection: recording and selection must share the interpreter, the tool process's Python,
    HOME, PATH and value budget,
    else the cached base is deleted, a fresh one is taken and the row is marked (row["warm_base"]).
  - (user, 2026-12-22) The CPU set is fixed for the whole pair, for every tool: the run's affinity is set once at its
    start (b1c.b1_settings: B1C_CPU / B1C_CPUS, as the plain runs) and recorded in the row (cpu_set, at start and at
    end); warm_check compares it (affinity, count, cgroup cpu.max) between recording and every selection. The cloud
    scheduler never re-pins a tool run (key b1ct-...) while it runs; a change seen at the end marks the row.
  - Refuses unless the project's pair list is frozen (results/b1c/PROJECT/pairs.json) and holds the pair, the machine is
    the project's, the environment is B1's, and the project's go file overnight/b1c-tools.go.d/PROJECT exists and holds
    the sha256 of that pairs.json (user, 2026-12-22: the go file is written per project, only for a frozen list).
  - (user, 2026-12-22) The tools of a run: B1C_TOOLS (comma-separated; default "testmon"; ValueRTS and the traditional
    rule always run, through b1.run_pair). Step 4 begins with ValueRTS and testmon on every pair of the frozen projects
    (the first two pairs of each give the step-3 estimate; those rows are real step-4 rows). The other tools (NameRTS,
    EkstaP, pytest-impacted, order-in-file) are connected separately, smoke-tested on a B1 pair first, and run on the
    pairs ValueRTS and testmon have finished.
Rows: results/b1c/PROJECT/tools.jsonl. Nothing here scores or summarises.

  python b1c_tools.py pair PROJECT RANK"""
import gzip
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TAG, WT = "proviso-v2.6.2", os.environ.get("B1C_TAG_TREE") or os.path.expanduser("~/devmap-v262")
COMMIT = "47a4243395ab19f62e881fe64fb1a26951486ca3"     # (user, 2026-12-22) the final tool
sys.path[:0] = [os.path.join(WT, "src"), HERE]
from dc_engine import impact as I, importstate as IS, record as REC  # noqa: E402,E401
import b1c as C  # noqa: E402
import warm_check  # noqa: E402
B, PL = C.B, C.PL
# (2026-12-22) MALLOC_ARENA_MAX from the job's environment reaches the test runs, as cloud/envpass.py does for the plain
# runs (sqlglot: ~/cloud-queue/unit_props); here, so that envpass.py (which imports pipeline first) is not needed
if os.environ.get("MALLOC_ARENA_MAX"):
    _ENV = PL.env

    def _env(*a, **k):
        e = _ENV(*a, **k)
        e.setdefault("MALLOC_ARENA_MAX", os.environ["MALLOC_ARENA_MAX"])
        return e
    PL.env = _env
assert B.I is I and PL.I is I and PL.REC is REC and os.path.realpath(I.__file__).startswith(os.path.realpath(WT) + os.sep)
GO_DIR = os.path.join(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"), "overnight", "b1c-tools.go.d")
TOOLS = set(filter(None, os.environ.get("B1C_TOOLS", "testmon").split(",")))
# (2026-12-22) B1C_ROUND: a later round of step 4 on a pair whose ValueRTS + testmon row is done (e.g. "nrek": NameRTS
# and EkstaP). Its rows go to tools-ROUND.jsonl, its files to PL.WORK/b1c-ROUND/ID12, its tree is b1c-ROUND-rRANK, and
# it starts from a copy of the step-4 map (PL.WORK/b1/ID12/covmap.json), which b1.covmap_at reuses: ValueRTS is not
# recorded again (its entries in these rows are a by-product and are not scored). On the cloud NameRTS needs
# PROVISO_WORK as a real path (/home/thnam is a link; NameRTS resolves the project root and refuses paths through it).
ROUND = os.environ.get("B1C_ROUND", "")
SUF = f"-{ROUND}" if ROUND else ""
# (2026-12-24) B1C_RECORD_AGAIN=1 with a ROUND: the round records ValueRTS's map afresh in its own folder instead of
# starting from a copy of the step-4 map (tier 1 d, the 40-pair comparison of 11 against 31 workers, B1C_PREREG.md
# "Worker count on the ten finished projects" (b)): rows to tools-ROUND.jsonl, files to PL.WORK/b1c-ROUND/b1/ID12,
# the step-4 folder checked unchanged as for every round.
RECORD_AGAIN = bool(ROUND) and os.environ.get("B1C_RECORD_AGAIN") == "1"
# (fix, 2026-12-23) b1.run_pair writes every file of a pair to PL.WORK/b1/ID12 whatever out_dir is: in the "nrek" round
# of 22 Dec 20:25-20:33Z that was the step-4 folder, and 46 of datasette's step-4 selection files (ranks 0-20) were
# overwritten (results/b1c/datasette/SELECTION_OVERWRITE.md). A later round now runs with PL.WORK set to its own root
# (PL.WORK/b1c-ROUND), so run_pair's folder is PL.WORK/b1c-ROUND/b1/ID12 (= out_dir), and the step-4 folder is checked
# unchanged after the run (a change makes the row an error).


def listing(d):
    """{file: (size, mtime_ns)} under d."""
    out = {}
    for root, _, fs in os.walk(d):
        for n in fs:
            try:
                st = os.stat(os.path.join(root, n))
            except OSError:
                continue
            out[os.path.relpath(os.path.join(root, n), d)] = (st.st_size, st.st_mtime_ns)
    return out


def stored(path):
    for f, op in ((path, open), (path + ".gz", gzip.open)):
        if os.path.exists(f):
            with op(f, "rt") as fh:
                return json.load(fh)
    return None


def run(p, c, plain_dir, tree_name, out_dir):
    """b1.run_pair on (p, c); plain outcomes from plain_dir, everything new in out_dir. Returns the row."""
    head = subprocess.run(["git", "-C", WT, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != COMMIT:
        sys.exit(f"{WT} is at {head[:12] or '(no git)'}, not at {TAG} ({COMMIT[:12]})")
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)       # no map of an earlier attempt is reused: its warmed base would not be there
    os.makedirs(out_dir)
    step4 = os.path.join(PL.WORK, "b1", c[:12])
    if ROUND:
        src = os.path.join(step4, "covmap.json")
        if not os.path.exists(src):
            raise RuntimeError(f"round {ROUND}: no step-4 map {src}")
        if os.path.realpath(out_dir) != os.path.realpath(os.path.join(PL.WORK, f"b1c-{ROUND}", "b1", c[:12])):
            raise RuntimeError(f"round {ROUND}: out_dir {out_dir} is not PL.WORK/b1c-{ROUND}/b1/ID12")
        if not RECORD_AGAIN:
            shutil.copyfile(src, os.path.join(out_dir, "covmap.json"))
        before = listing(step4)
    read, made = [], []
    o_run, o_tree, o_av, o_work = PL.run_tests, PL.make_tree, B.tools_available, PL.WORK

    def run_tests(tree, out, targets=None, **k):
        got = stored(os.path.join(plain_dir, os.path.basename(out))) if plain_dir else None
        if got:
            PL.LAST_NO_OUTCOMES[0] = PL.LAST_RETRY[0] = None
            read.append(os.path.basename(out))
            return got
        made.append(os.path.basename(out))
        return o_run(tree, os.path.join(out_dir, os.path.basename(out)), targets, **k)
    PL.run_tests = run_tests
    # (fix, 2026-12-23) b1.prepare_assets also makes side trees (b1-nr-w0 for NameRTS, b1-ek-w0 for EkstaP, b1-tdad-w0):
    # under one name per project, concurrent later-round runs of a project checked out over each other's NameRTS/EkstaP
    # tree (datasette nrek, 22 Dec 20:25Z: "NameRTS init failed" in shutil.copy, EkstaP's pyc checksum). Each pair's
    # side trees are now its own: TREE_NAME-b1-nr-w0 and so on
    PL.make_tree = lambda name, *a, **k: o_tree(tree_name if name == "b1-w0" else
                                                (f"{tree_name}-{name}" if name.startswith("b1-") else name), *a, **k)
    B.tools_available = lambda: {k: v and k in TOOLS for k, v in o_av().items()}
    w = warm_check.WarmCheck(B, I, IS)
    try:
        if ROUND:
            PL.WORK = os.path.join(o_work, f"b1c-{ROUND}")    # run_pair's PL.WORK/b1/ID12 is out_dir
        row = B.run_pair(p, c, {}, 0)
    finally:
        w.remove()
        PL.run_tests, PL.make_tree, B.tools_available, PL.WORK = o_run, o_tree, o_av, o_work
    if ROUND:
        after = listing(step4)
        if after != before:
            ch = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
            raise RuntimeError(f"round {ROUND}: the step-4 folder {step4} changed during the run: {ch[:10]}")
    row.update({"warm_base": w.result(), "plain_runs_read": sorted(read), "plain_runs_made": sorted(made),
                "tag": TAG, "tool_commit": COMMIT, "tools_on": sorted(TOOLS), "record_again": RECORD_AGAIN,
                "workers": os.environ.get("PROVISO_WORKERS")})
    return row


def pair(name, rank):
    C.use(name)
    f = os.path.join(C.OUT, name, "pairs.json")
    if not os.path.exists(f):
        sys.exit(f"{name}: pair list not frozen: no tool runs")
    import hashlib
    go = os.path.join(GO_DIR, name)
    if not os.path.exists(go):
        sys.exit(f"no go file {go}: step 4 has not started for {name}")
    if open(go).read().split()[0] != hashlib.sha256(open(f, "rb").read()).hexdigest():
        sys.exit(f"{name}: pairs.json differs from the list the go file was written for")
    doc, x = json.load(open(f)), C.cands(name)[rank]
    if x["id"] not in json.dumps(doc):
        sys.exit(f"{name} rank {rank} is not in the frozen list")
    if os.environ.get("B1C_MACHINE", "pc") != C.machine_of(name):
        sys.exit(f"{name} runs on the {C.machine_of(name)}")
    pr = C.rows(name)[rank]
    tmp, settings = C.b1_settings(name, rank)
    # plain rows written before df06f529 (21 Dec 16:38Z: the first PC rows of dask and sympy) hold no settings: there the
    # row's machine stands in (one machine per name: the PC is one i5-14400F), and the row says the model was not recorded
    plain_cpu = (pr.get("settings") or {}).get("cpu_model")
    if plain_cpu is None and pr.get("machine") != os.environ.get("B1C_MACHINE", "pc"):
        sys.exit(f"{name} rank {rank}: plain run on the {pr.get('machine')} with no settings recorded")
    if plain_cpu is not None and settings["cpu_model"] != plain_cpu:
        sys.exit(f"{name} rank {rank}: plain run on {plain_cpu}, this is {settings['cpu_model']}")
    fp, ok = C.fingerprint_ok(name)
    head = {"id": x["id"], "parent": x["parent"], "rank": rank, "machine": os.environ.get("B1C_MACHINE", "pc"), "env": fp,
            "settings": settings, "plain_start": pr["start"],
            "plain_cpu_model": plain_cpu or f"not recorded (plain row before df06f529; machine {pr.get('machine')})", "start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "cpu_set": warm_check.cpu_set()}    # fixed for the whole pair (b1_settings set the affinity)
    t = time.time()
    if not ok:
        row = {"status": "error", "error": f"environment hash {fp.get('hash')} is not B1's"}
    else:
        try:
            row = run(x["parent"], x["id"], os.path.join(PL.WORK, "b1c", x["id"][:12]), f"b1c{SUF}-r{rank}",
                      os.path.join(PL.WORK, f"b1c-{ROUND}", "b1", x["id"][:12]) if ROUND else
                      os.path.join(PL.WORK, "b1", x["id"][:12]))
            row["plain"] = {"base_s": pr.get("base_s"), "S_run_s": (pr.get("S") or {}).get("run_s"), "F_run_s": (pr.get("F") or {}).get("run_s")}
            for k in ("base_s",):      # read back, not run: the plain run's own time
                row[k] = pr.get(k)
        except Exception as e:  # noqa: BLE001
            row = {"status": "error", "error": repr(e)[:500]}
    end = warm_check.cpu_set()
    row = {**head, **row, "secs": round(time.time() - t, 1), "cpu_set_end": end,
           "cpu_set_changed": end != head["cpu_set"]}
    row["round"] = ROUND or "vt"
    with open(os.path.join(C.OUT, name, f"tools{SUF}.jsonl"), "a") as fh:
        fh.write(json.dumps(row) + "\n")
    shutil.rmtree(tmp, ignore_errors=True)
    for root in [os.path.join(PL.WORK, "trees")] + ([os.path.join(PL.WORK, f"b1c-{ROUND}", "trees")] if ROUND else []):
        # the pair's tree and its side trees (b1c-ROUND-rRANK-b1-nr-w0, ...); a later round's under its own root
        for t in [f"b1c{SUF}-r{rank}"] + [f"b1c{SUF}-r{rank}-b1-{x}-w0" for x in ("nr", "ek", "tdad")]:
            shutil.rmtree(os.path.join(root, t), ignore_errors=True)
    print(json.dumps({k: row.get(k) for k in ("id", "rank", "status", "error", "secs")}))   # no selection, no score


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "pair":
        sys.exit(__doc__)
    pair(sys.argv[2], int(sys.argv[3]))
