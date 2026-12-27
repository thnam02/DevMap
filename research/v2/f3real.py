"""f3real.py PROJECT ID12 (user, 2026-12-18, item 2b): F3 in an ordinary developer checkout.
A real `git clone` (not --shared) of the project's repository in /tmp/f3real/<project>; the pair's own map (recorded at
the parent P). State 1, "uncommitted": HEAD at P, the commit's non-test files written over it (Track C's scenario S).
State 2, "committed": `git checkout` of the commit itself (HEAD at C, test files too). In each state, every switch off and
F3, each with cold import-time caches. Prints one JSON line per run: tests selected, reason, the changed import-time
keys (dunder ones apart), and the version values the tree itself gives."""
import json, os, shutil, subprocess, sys, time
sys.path.insert(0, os.path.expanduser("~/devmap-v26/research/v2"))
import v26_eval as V
import pipeline as PL, b1
from dc_engine import impact as I
name, cid = sys.argv[1], sys.argv[2]
b1.use(name); PL.PY = V.b1_python(name)
rec = json.load(open(os.path.join(V.work_out(), "b1", name, cid[:12] + ".json")))
C, P = rec["id"], rec["parent"]
mp = os.path.join(PL.BASE_WORK, rec["map"])
src = PL.src_repo()
root = f"/tmp/f3real/{name}"
shutil.rmtree(root, ignore_errors=True); os.makedirs(os.path.dirname(root), exist_ok=True)
subprocess.run(["git", "clone", "-q", "--no-local", src, root], check=True)   # a real clone: own objects, no alternates
g = lambda *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True, check=True).stdout
g("checkout", "-q", "-f", P)
with V.fixes("F6"):
    cov = I.load_map(mp)
q = {"dask": "import dask; print(json.dumps([dask.__version__, dask.__git_revision__]))",
     "sphinx": "import sphinx; print(json.dumps([sphinx.__version__, sphinx.__display_version__]))"}.get(name)
def versions():
    if not q: return None
    r = subprocess.run([PL.PY, "-c", "import json; " + q], cwd="/tmp", capture_output=True, text=True,
                       env={**os.environ, "PYTHONPATH": root})
    return (r.stdout.strip() or r.stderr.strip()[-200:])
def one(state):
    for cfg, fx in (("off", ""), ("F3", "F3")):
        shutil.rmtree(os.path.join(root, I.STATE_DIR), ignore_errors=True)   # cold caches per run
        with V.fixes(fx):
            t = time.time()
            sel, why = I.selection(root, cov, PL.PY)
        keys = why.get("import_state_changed") or []
        dun = [k for k in keys if k.split(":", 1)[1].split(".")[-1].startswith("__")]
        print(json.dumps({"project": name, "pair": C[:12], "state": state, "head": g("rev-parse", "--short", "HEAD").strip(),
                          "config": cfg, "selected": None if sel is None else len(sel), "reason": why.get("reason"),
                          "import_state_n": why.get("import_state_n"), "dunders_changed": dun,
                          "import_state_changed": keys[:12], "covered": [k for k in (why.get("import_state_covered") or []) if "__" in k][:8],
                          "tree_versions": versions(), "secs": round(time.time() - t, 1)}), flush=True)
for st, f in b1._changed(root, P, C):
    if I._is_test_path(f): continue
    path = os.path.join(root, f)
    if st == "D":
        os.path.exists(path) and os.remove(path)
    else:
        os.makedirs(os.path.dirname(path) or root, exist_ok=True)
        open(path, "wb").write(subprocess.run(["git", "-C", root, "show", f"{C}:{f}"], capture_output=True).stdout)
one("uncommitted (HEAD at the parent)")
g("checkout", "-q", "-f", C)
one("committed (HEAD at the commit)")
shutil.rmtree(root, ignore_errors=True)
