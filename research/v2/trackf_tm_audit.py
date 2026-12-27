"""trackf_tm_audit.py (user, 2026-12-21): did each Track F testmon recording run the whole suite? Track F kept only
the times of its testmon recordings, not their databases, and its units ran at the user manager's soft open-file limit
1024 (the datasette suite stopped at 1024). For the newest testmon recording of each project (recordings.jsonl, a
re-recording replaces the one it supersedes), the recording is made again at the same commit, tree and python as
trackf.record_project does, under the same limit (the unit is started with LimitNOFILE=1024:524288 by the runner), and
its database's distinct test count is compared with the project's plain run at that parent (the B1 / held-out row's
base_tests and universe). Not a timing run: no time is reported, nothing is written to recordings.jsonl, the database is
removed after counting. Writes results/trackf/tm_audit.jsonl (one line per recording).

  python trackf_tm_audit.py plan                -> the recordings to check
  python trackf_tm_audit.py run                 -> each one in turn (child per project, offline namespace for held-out)
  python trackf_tm_audit.py one BENCH PROJECT ID   (the child)
"""
import json, os, sqlite3, subprocess, sys, time, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import trackf as TF
RES = os.path.join(HERE, "results"); OUT = os.path.join(RES, "trackf", "tm_audit.jsonl")


def plan():
    rec = [json.loads(l) for l in open(os.path.join(RES, "trackf", "recordings.jsonl"))]
    newest = {}
    for x in rec:
        if x["version"] == "testmon":
            newest[(x["bench"], x["project"])] = x   # file order: a later recording (a re-recording) wins
    return list(newest.values())


def one(bench, project, rid):
    b1m, PL, py = TF.setup(bench, project)
    PL.PY = py
    rows = {i: r for b, p, i, sc, r, st in TF.items() if b == bench and p == project}
    r = rows[rid]
    tree = PL.make_tree("tmaudit", r["parent"])
    b1m.use_targets(tree)
    if PL.CFG.get("sync"):
        PL.CFG["sync"](tree, py)
    b1m.to_parent(tree, r["parent"])
    d = os.path.join(TF.WORKD, "tmaudit", bench, project)
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    out = {"bench": bench, "project": project, "id": rid, "parent": r["parent"],
           "base_tests": r.get("base_tests"), "universe": r.get("universe")}
    import resource
    out["nofile"] = list(resource.getrlimit(resource.RLIMIT_NOFILE))
    try:
        db = PL.testmon(tree, os.path.join(d, "testmondata"))
        out["recorded"] = bool(db)
    except Exception as e:
        db, out["recorded"], out["error"] = None, False, repr(e)[:400]
    lp = getattr(PL, "LAST_PYTEST", [None])[0]
    if lp:
        keep = os.path.join(TF.WORKD, "pytest-out", "tmaudit", bench, project)
        os.makedirs(keep, exist_ok=True)
        f = os.path.join(keep, f"testmon-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.txt")
        open(f, "w").write(f"exit {lp['rc']}\n== stdout\n{lp['stdout'] or ''}\n== stderr\n{lp['stderr'] or ''}\n")
        out.update({"pytest_rc": lp["rc"], "pytest_out": f})
    if db and os.path.exists(db):
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        out["tests"] = c.execute("select count(distinct test_name) from test_execution").fetchone()[0]
        out["failed"] = c.execute("select count(*) from test_execution where failed").fetchone()[0]
        c.close()
    out["short"] = out.get("tests") is None or (out.get("universe") is not None and out["tests"] < out["universe"])
    shutil.rmtree(d, ignore_errors=True)
    print(json.dumps(out))


def run():
    done = {(x["bench"], x["project"]) for x in map(json.loads, open(OUT))} if os.path.exists(OUT) else set()
    for x in plan():
        b, p, rid = x["bench"], x["project"], x["id"]
        if (b, p) in done:
            continue
        _, _, py = TF.setup(b, p)
        cmd = TF.netns_prefix(b, p) + [py, os.path.abspath(__file__), "one", b, p, rid]
        r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
        line = (r.stdout.strip().splitlines() or [""])[-1]
        try:
            rec = json.loads(line)
        except ValueError:
            rec = {"bench": b, "project": p, "id": rid, "error": (r.stderr or "")[-1500:], "rc": r.returncode, "short": None}
        rec["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(OUT, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(b, p, rec.get("tests"), rec.get("universe"), "SHORT" if rec.get("short") else "", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "plan":
        for x in plan():
            print(x["bench"], x["project"], x["id"], x["block"])
    elif a[0] == "run":
        run()
    elif a[0] == "one":
        one(*a[1:4])
