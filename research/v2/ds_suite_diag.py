"""ds_suite_diag.py (user, 2026-12-20): why Track F's datasette suite recording (block R20261220T115631Z) ran 832 of
2,798 tests with 159 failing. Diagnosis only: nothing is recorded, no row or timing table is touched.

  python ds_suite_diag.py run MODE OUT_DIR
  python ds_suite_diag.py testmon LABEL OUT_DIR   -> pipeline.testmon at the same tree, as trackf's testmon step; the
                                                    database's test count (Track F keeps only the times, not the database)

Runs datasette's full suite at the Track F tree (trees/trackf-rec, the parent 8614bb77) exactly as pipeline.run_tests
builds it (same python, plugins, args, targets via b1.use_targets, env via pipeline.env), and keeps the whole output,
the exit code, the outcomes and the command and environment (MODE trackf: TMPDIR=/dev/shm/proviso-tmp-datasette as
trackf.setup sets it; MODE b1: TMPDIR=<that>/w0 as b1._worker_tmpdir gives B1's worker 0). Writes OUT_DIR/MODE.*"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
mode, out = sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
import trackf as TF
b1m, PL, py = TF.setup("b1", "datasette")
PL.PY = py
if mode == "b1":
    os.environ["TMPDIR"] = os.path.join(TF.DATASETTE_TMP, "w0"); os.makedirs(os.environ["TMPDIR"], exist_ok=True)
tree = os.path.join(PL.WORK, "trees", "trackf-rec")
b1m.use_targets(tree)
if sys.argv[1] == "testmon":
    import sqlite3
    db = PL.testmon(tree, os.path.join(out, f"{mode}.testmondata"))
    n = {}
    if db and os.path.exists(db):
        c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
        tabs = [r[0] for r in c.execute("select name from sqlite_master where type='table'")]
        for t in tabs:
            cols = [r[1] for r in c.execute(f"pragma table_info({t})")]
            if "test_name" in cols:
                n[t] = c.execute(f"select count(distinct test_name) from {t}").fetchone()[0]
            if "failed" in cols:
                n[t + ".failed"] = c.execute(f"select count(*) from {t} where failed").fetchone()[0]
    json.dump({"label": mode, "db": db, "counts": n}, open(os.path.join(out, f"{mode}.testmon.json"), "w"), indent=1)
    print(mode, "testmon", n)
    sys.exit(0)
oc = os.path.join(out, f"{mode}.outcomes.json")
e = PL.env(tree, [PL.PLUG]); e["OUTCOMES_OUT"] = oc
cmd = [py, "-m", "pytest", "-p", "no:cacheprovider", "-p", "outcomes", *PL.PYTEST, *PL.CFG["pytest_args"], "-rfE",
       *PL.CFG["targets"]]
# -rfE only adds the short summary of failures and errors at the end (no change to what runs)
t = time.time()
with open(os.path.join(out, f"{mode}.output.txt"), "w") as fh:
    r = subprocess.run(cmd, cwd=tree, env=e, stdout=fh, stderr=subprocess.STDOUT, timeout=3600)
got = json.load(open(oc)) if os.path.exists(oc) else {}
json.dump({"mode": mode, "rc": r.returncode, "secs": round(time.time() - t, 1), "tests": len(got),
           "failing": len(PL.failing(got)), "cmd": cmd, "cwd": tree,
           "env": {k: v for k, v in sorted(e.items()) if not any(s in k.upper() for s in ("TOKEN", "KEY", "SECRET", "PASS"))}},
          open(os.path.join(out, f"{mode}.json"), "w"), indent=1)
print(mode, "rc", r.returncode, "tests", len(got), "failing", len(PL.failing(got)))
