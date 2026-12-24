"""research/v2/diag1224/tm_crashdiag.py (2026-12-24): scratch driver of the testmon cut-off diagnosis (sphinx-10021,
loguru B1c rank 43, pylint-4339, B1 dask). Runs on copies only (trees and SWE environment copies in /dev/shm/dx1224),
through tm_cwdguard_1224.py functions; outputs under ~/proviso-work/dx1224/<case>/. Not used by any pipeline stage."""
import json
import os
import shutil
import subprocess
import sys
import time

V = os.environ.get("DX_V") or os.path.expanduser("~/proviso-dev/research/v2")
sys.path.insert(0, V)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tm_cwdguard_1224 as M  # noqa: E402
import pipeline as PL  # noqa: E402

M.SHM = "/dev/shm/dx1224"
M.LOG = os.path.join(os.environ.get("DX_OUTD") or os.path.expanduser("~/proviso-work/dx1224"), "dx.log")
OUTD = os.environ.get("DX_OUTD") or os.path.expanduser("~/proviso-work/dx1224")
WRAP = os.path.dirname(os.path.abspath(__file__)) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dxwrap.py")) else os.path.join(OUTD, "plug")
WI = 9


def db_counts(db):
    if not os.path.exists(db):
        return None
    rec, listed = M.db_names(db)
    return {"recorded": len(rec), "listed": len(listed)}, rec


def run(case_dir, name, tree, args, env, wrap=True):
    out = os.path.join(case_dir, name)
    for f in (".testmondata", ".testmondata-wal", ".testmondata-shm"):
        p = os.path.join(tree, f)
        if os.path.exists(p):
            os.remove(p)
    wj = out + ".dxwrap.jsonl"
    if os.path.exists(wj):
        os.remove(wj)
    if wrap:
        env = {**env, "DXWRAP_OUT": wj, "PYTHONPATH": env.get("PYTHONPATH", "") + os.pathsep + WRAP}
        if os.environ.get("DXWRAP_KILL_AFTER"):
            env["DXWRAP_KILL_AFTER"] = os.environ["DXWRAP_KILL_AFTER"]
        if os.environ.get("DXWRAP_STOP_AFTER"):
            env["DXWRAP_STOP_AFTER"] = os.environ["DXWRAP_STOP_AFTER"]
        args = args[:3] + ["-p", "dxwrap"] + args[3:]
    t = time.time()
    r = subprocess.run(args, cwd=tree, env=env, capture_output=True, text=True, timeout=7200)
    secs = round(time.time() - t, 1)
    open(out + ".stdout.txt", "w").write(r.stdout)
    open(out + ".stderr.txt", "w").write(r.stderr)
    res = {"variant": name, "args": args, "rc": r.returncode, "secs": secs,
           "summary": (r.stdout.strip().splitlines() or [""])[-1][-300:],
           "internalerror": "INTERNALERROR" in r.stdout + r.stderr}
    mo = os.path.join(case_dir, name + ".mainonly")
    os.makedirs(mo, exist_ok=True)
    if os.path.exists(os.path.join(tree, ".testmondata")):
        shutil.copy(os.path.join(tree, ".testmondata"), os.path.join(mo, "testmondata"))
        res["main_file_only"] = db_counts(os.path.join(mo, "testmondata"))[0]
        res["wal_bytes"] = os.path.getsize(os.path.join(tree, ".testmondata-wal")) if os.path.exists(os.path.join(tree, ".testmondata-wal")) else None
    c = db_counts(os.path.join(tree, ".testmondata"))
    if c:
        res.update(c[0])
        db_keep = out + ".testmondata"
        try:
            import sqlite3
            con = sqlite3.connect(os.path.join(tree, ".testmondata"))
            con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            con.close()
        except Exception:  # noqa: BLE001
            pass
        shutil.copy(os.path.join(tree, ".testmondata"), db_keep)
        res["recorded_names"] = sorted(c[1])
    PL.reset(tree)
    shutil.rmtree(os.path.join(tree, ".pytest_cache"), ignore_errors=True)
    M.log("dx", name, {k: v for k, v in res.items() if k not in ("recorded_names", "args")})
    return res


def variants(case_dir, tree, vs, d):
    base = PL.jload(os.path.join(d, "base_outcomes.json"))
    if base is None and os.path.exists(os.path.join(d, "base_outcomes.json.gz")):
        import gzip
        base = json.load(gzip.open(os.path.join(d, "base_outcomes.json.gz"), "rt"))
    base = base or {}
    plain = {M.norm(n) for n in base if "::" in n}
    results = {}
    hargs = [PL.PY, "-m", "pytest", "--testmon", "-p", "no:randomly", "--tb=no", "-q", "-p", "cwdguard",
             "--continue-on-collection-errors", *PL._testmon_args(tree), *PL.CFG["pytest_args"], *PL.CFG["targets"]]
    henv = PL.env(tree, [PL.PLUG], CWDGUARD_OUT=os.path.join(case_dir, "cwdguard.json"))
    for v in vs:
        if v == "collect":
            col = M.collect_only(tree)
            json.dump(sorted(col), open(os.path.join(case_dir, "collected.json"), "w"))
            results["collect"] = {"collected_incl_skipped": len(col)}
            continue
        if v == "harness":
            res = run(case_dir, "harness", tree, list(hargs), dict(henv))
        elif v == "harness_nowrap":
            res = run(case_dir, "harness_nowrap", tree, list(hargs), dict(henv), wrap=False)
        elif v == "plain":
            penv = {"PATH": os.path.dirname(PL.PY) + os.pathsep + "/usr/bin:/bin", "HOME": os.environ["HOME"],
                    "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
            res = run(case_dir, "plain", tree, [PL.PY, "-m", "pytest", "--testmon"], penv, wrap=False)
        elif v.startswith("plainargs:"):
            penv = {"PATH": os.path.dirname(PL.PY) + os.pathsep + "/usr/bin:/bin", "HOME": os.environ["HOME"],
                    "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
            res = run(case_dir, "plain", tree, [PL.PY, "-m", "pytest", "--testmon", *v.split(":", 1)[1].split(",")],
                      penv, wrap=False)
        elif v.startswith("nt:") or v == "nt":
            penv = {"PATH": os.path.dirname(PL.PY) + os.pathsep + "/usr/bin:/bin", "HOME": os.environ["HOME"],
                    "TMPDIR": os.environ.get("TMPDIR", "/tmp")}
            extra = [x for x in v.split(":", 1)[1].split(",") if x] if ":" in v else []
            res = run(case_dir, "nt", tree, [PL.PY, "-m", "pytest", "-p", "no:cacheprovider", *extra], penv, wrap=False)
        elif v.startswith("adjdesel:"):
            des = [x for x in v.split(":", 1)[1].split(",") if x]
            a = list(hargs)
            i = a.index("--continue-on-collection-errors") + 1
            a[i:i] = [f"--deselect={x}" for x in des]
            res = run(case_dir, "adjdesel", tree, a, dict(henv))
            res["deselected"] = des
        elif v.startswith("adjusted:"):
            ign = [x for x in v.split(":", 1)[1].split(",") if x]
            a = list(hargs)
            i = a.index("--continue-on-collection-errors") + 1
            a[i:i] = [f"--ignore={x}" for x in ign]
            res = run(case_dir, "adjusted", tree, a, dict(henv))
            res["ignored"] = ign
        else:
            raise SystemExit("variant? " + v)
        rn = {M.norm(x) for x in res.pop("recorded_names", [])}
        res["plain_tests"] = len(plain)
        res["plain_recorded"] = len(plain & rn)
        res["plain_not_recorded"] = len(plain - rn)
        res["plain_not_recorded_examples"] = sorted(plain - rn)[:15]
        cf = os.path.join(case_dir, "collected.json")
        if os.path.exists(cf):
            col = {M.norm(x) for x in json.load(open(cf))}
            res["collected_not_recorded"] = len(col - rn)
            res["collected_not_recorded_examples"] = sorted(col - rn)[:10]
        results[v.split(":")[0]] = res
        json.dump(results, open(os.path.join(case_dir, "results.json"), "w"), indent=1, default=str)
    return results


def swe(cid, vs):
    import b1b
    import b3  # noqa: F401
    import swe_probe as P
    c = next(c for c in M.all_cases() if c[0] == "B1b" and c[2] == cid)
    bench, proj, cid, row, stored, d, db_old = c
    case_dir = os.path.join(OUTD, cid)
    os.makedirs(case_dir, exist_ok=True)
    py = M.env_copy(b1b.envs_ok()[(row["repo"], row["version"])], WI)
    try:
        b1b.configure(row["repo"], py)
        M.set_tmp(WI)
        tree = os.path.join(M.wdir(WI), "tree")
        cov_old = PL.jload(os.path.join(d, "covmap.json"))
        want = ((cov_old.get("__base__") or {}).get("commit") or "").strip()
        f, inst = M.swe_tree(P.load_instances()[cid], tree, True, want)
        M.log("dx tree", cid, f[:10], want[:10], M.SWE_HOW[0], inst)
        res = variants(case_dir, tree, vs, d)
        res["_meta"] = {"f": f, "want": want, "tree": M.SWE_HOW[0], "py_copy": py, "targets": PL.CFG["targets"],
                        "pytest_args": PL.CFG["pytest_args"], "testmon_args": PL._testmon_args(tree)}
        json.dump(res, open(os.path.join(case_dir, "results.json"), "w"), indent=1, default=str)
    finally:
        M.cleanup(WI)
        shutil.rmtree(os.path.dirname(os.path.dirname(py)), ignore_errors=True)
        shutil.rmtree(os.path.join(M.wdir(WI), "tree"), ignore_errors=True)


def b1case(proj, id12, vs):
    import b1
    c = next(c for c in M.all_cases() if c[0] == "B1" and c[1] == proj and c[2].startswith(id12))
    bench, proj, cid, row, stored, d, db_old = c
    case_dir = os.path.join(OUTD, f"{proj}-{id12}")
    os.makedirs(case_dir, exist_ok=True)
    b1.use(proj)
    PL.PY = M.B1_PY[proj]
    b1._FP = None
    p = row["parent"]
    M.set_tmp(WI)
    tree = os.path.join(M.wdir(WI), f"tree-{proj}")
    try:
        M.clone_tree(PL.src_repo(), tree)
        PL.plain_checkout(tree, p)
        b1.to_parent(tree, p)
        b1.use_targets(tree)
        if os.environ.get("DX_TARGETS"):
            PL.CFG["targets"] = os.environ["DX_TARGETS"].split(",")
        res = variants(case_dir, tree, vs, d)
        res["_meta"] = {"parent": p, "targets": PL.CFG["targets"], "pytest_args": PL.CFG["pytest_args"]}
        json.dump(res, open(os.path.join(case_dir, "results.json"), "w"), indent=1, default=str)
    finally:
        M.cleanup(WI)
        shutil.rmtree(tree, ignore_errors=True)


def b1x(proj, d, parent, py, vs):
    """A B1/B1c pair given by folder and parent (no case list needed)."""
    import b1
    case_dir = os.path.join(OUTD, f"{proj}-{os.path.basename(d.rstrip('/'))}")
    os.makedirs(case_dir, exist_ok=True)
    b1.use(proj)
    PL.PY = py
    b1._FP = None
    M.set_tmp(WI)
    tree = os.path.join(M.wdir(WI), f"tree-{proj}")
    try:
        M.clone_tree(PL.src_repo(), tree)
        PL.plain_checkout(tree, parent)
        b1.to_parent(tree, parent)
        b1.use_targets(tree)
        if os.environ.get("DX_TARGETS"):
            PL.CFG["targets"] = os.environ["DX_TARGETS"].split(",")
        res = variants(case_dir, tree, vs, d)
        res["_meta"] = {"parent": parent, "targets": PL.CFG["targets"], "pytest_args": PL.CFG["pytest_args"],
                        "py": py, "src": PL.src_repo()}
        json.dump(res, open(os.path.join(case_dir, "results.json"), "w"), indent=1, default=str)
    finally:
        M.cleanup(WI)
        shutil.rmtree(tree, ignore_errors=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "swe":
        swe(a[1], a[2:])
    elif a[0] == "b1x":
        b1x(a[1], a[2], a[3], a[4], a[5:])
    elif a[0] == "b1":
        b1case(a[1], a[2], a[3:])
