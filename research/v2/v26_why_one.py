"""v26_why_one.py (user, 2026-12-19): for one B3 row, ValueRTS's selection with given switch settings, keeping the
selection's own account (import-state keys changed, changed functions) and both import-state snapshots (the base
export's and the working tree's) of each setting, so a key that one setting counts as changed can be traced to its two
values. Stored data only: the tree is set up as Track E sets it (v26_rerun.rerun_b3: the base commit, the agent's
patch, the stored map); the snapshot caches are kept in OUT (not beside the tree), nothing goes to results/, no SWE
environment is changed.

  python v26_why_one.py ID OUT LABEL=PROVISO_FIX ...   (venv-v26, cwd ~/devmap-v26/research/v2)
  -> OUT/<LABEL>/why.json, OUT/<LABEL>/importstate_base.json, importstate_cur.json"""
import contextlib
import json
import os
import shutil
import sys

rid, out = sys.argv[1:3]
settings = [a.split("=", 1) for a in sys.argv[3:]]
os.makedirs(out, exist_ok=True)
os.environ["V26E_TEST_OUT"] = os.path.join(out, "testout")
sys.path.insert(0, os.getcwd())
import v26_rerun as E  # noqa: E402
import b1  # noqa: E402
import b3 as B3  # noqa: E402
import b1b  # noqa: E402
import b3_missdiag as MD  # noqa: E402
import pipeline as PL  # noqa: E402
import rescore_v232 as RS  # noqa: E402
from dc_engine import impact as I  # noqa: E402

rel = json.load(open(os.path.join(E.V.OUTR, "release.json")))
rf, r = E.b3_rows()[rid]
x, c = MD.case_of(r["id"])
envs = b1b.envs_ok()
B3.configure(r["repo"], x["version"], envs[(r["repo"], x["version"])])
mp = os.path.join(PL.WORK, "b3", r["instance"], "covmap.json")
tree = os.path.join(PL.WORK, "trees", E.TREE)
fc = E.V.b3_map_commits().get(r["id"], r["base_commit_tree"])
caches = E.V.Caches(tree)
caches.keep = os.path.join(out, "caches")
try:
    if not RS._fetch_commit(tree, PL.REPOS[PL.REPO]["url"], fc):
        sys.exit("base commit not in the tree")

    def base_text(p_):
        p_ = os.path.join(tree, p_)
        return open(p_, errors="surrogateescape").read() if os.path.isfile(p_) else None
    _, agent = MD.agent_patch(r, x, c, base_text)
    B3.apply_forward(tree, agent)
    cov = E.load_map(mp, rel)
    for label, fix in settings:
        caches.use(label)
        with E.env_of({"PROVISO_FIX": fix}):
            sel, why = I.selection(tree, cov, PL.PY)
        d = os.path.join(out, label)
        os.makedirs(d, exist_ok=True)
        for f in ("importstate_base.json", "importstate_cur.json"):
            p = os.path.join(tree, I.STATE_DIR, f)
            if os.path.exists(p):
                shutil.copyfile(p, os.path.join(d, f))
        json.dump({"fix": fix, "selected": None if sel is None else len(sel), "why": why}, open(os.path.join(d, "why.json"), "w"),
                  indent=1, default=str)
        print(label, "selected", None if sel is None else len(sel), "import_state_changed", why.get("import_state_changed"))
    caches.use(None)
finally:
    with contextlib.suppress(Exception):
        b1.to_parent(tree, fc)
