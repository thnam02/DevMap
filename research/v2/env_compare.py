"""env_compare.py (user, 2026-12-21, before B1c step 4): does ValueRTS's recording step (with the base snapshot it warms)
run with the same interpreter and environment variables as its selection step? Runs, in B1's harness order and one
process (b1._run_pair: covmap_at, then the change, then two selections), with src of the tagged tool, on the project's
first counted B1 pair, and writes down every Python process the tool starts: which step started it, the interpreter, and
the complete environment it was given (the tool and the harness build these from scratch; nothing else reaches the child).
  PYTHONPATH=<tag worktree>/src python env_compare.py PROJECT  -> results/warm_base/env/<PROJECT>.json   (no timing used)"""
import collections, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SRC = os.path.realpath(os.environ["ENVCMP_SRC"])
import b1, trackf as T                                                                         # noqa: E402,E401
import pipeline as PL                                                                          # noqa: E402
sys.path.insert(0, SRC)
for m in [m for m in sys.modules if m.split(".")[0] == "dc_engine"]:
    del sys.modules[m]
from dc_engine import impact as I, importstate as IS, record as REC                             # noqa: E402
assert os.path.realpath(IS.__file__).startswith(SRC)
PL.I, PL.IS, PL.REC, b1.I = I, IS, REC, I
P = sys.argv[1]
STEP, SEEN = ["setup"], []
_run, _popen = subprocess.run, subprocess.Popen


def note(cmd, k):
    cmd = [str(x) for x in cmd] if isinstance(cmd, (list, tuple)) else [str(cmd)]
    if not os.path.basename(cmd[0]).startswith("python"):
        return
    kind = "snapshot" if any(x.endswith("importstate.py") for x in cmd) else "forkrec" if "dc_engine.forkrec" in cmd \
        else "collect" if "--collect-only" in cmd else "pytest" if "pytest" in cmd else "version" if "-c" in cmd else "other"
    env = k.get("env")
    SEEN.append({"step": STEP[0], "kind": kind, "python": cmd[0], "cwd": k.get("cwd"), "env": dict(env) if env is not None else
                 "inherits the harness process"})


class Popen(_popen):
    def __init__(self, cmd, *a, **k):
        note(cmd, k)
        super().__init__(cmd, *a, **k)


subprocess.Popen = Popen     # subprocess.run goes through it
_, PL, PL.PY = T.setup("b1", P)
b1.use(P)
_, _, py = T.setup("b1", P)
PL.PY = py
r = next(x[4] for x in T.items() if x[0] == "b1" and x[1] == P)
tree = PL.make_tree("envcmp", r["parent"]); b1.use_targets(tree)
if PL.CFG.get("sync"):
    PL.CFG["sync"](tree, py)
b1.to_parent(tree, r["parent"])
import shutil                                                                                  # noqa: E402
shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
d = tempfile.mkdtemp(prefix="envcmp-")
before = dict(os.environ)
STEP[0] = "recording"
cov = b1.covmap_at(tree, os.path.join(d, "covmap.json"), r["parent"], 1)
mid = dict(os.environ)
b1.apply_source(tree, r["parent"], r["id"])
STEP[0] = "selection"
I.selection(tree, cov, PL.PY)
after = dict(os.environ)
STEP[0] = "done"
b1.to_parent(tree, r["parent"])
shutil.rmtree(d, ignore_errors=True)
SNAP = [s for s in SEEN if s["kind"] == "snapshot"]


def table(sel):
    out = collections.defaultdict(lambda: collections.defaultdict(set))
    for s in sel:
        for k, v in s["env"].items():
            out[s["step"]][k].add(v)
    return out


t = table(SNAP)
names = sorted({k for s in t.values() for k in s})
doc = {"project": P, "pair": r["id"], "src": SRC, "commit": _run(["git", "-C", SRC, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
       "processes": {f"{s} {k}": n for (s, k), n in sorted(collections.Counter((x["step"], x["kind"]) for x in SEEN).items())},
       "interpreters": {s: sorted({x["python"] for x in SEEN if x["step"] == s}) for s in ("recording", "selection")},
       "harness_env_changed_between_steps": sorted(k for k in set(before) | set(after) if not before.get(k) == mid.get(k) == after.get(k)),
       "snapshot_env": {k: {s: sorted(t[s].get(k, []))[:12] or None for s in ("recording", "selection")} for k in names},
       "snapshot_names_only_in_one_step": [k for k in names if bool(t["recording"].get(k)) != bool(t["selection"].get(k))],
       "test_run_env": {k: v for x in SEEN if x["kind"] == "forkrec" for k, v in x["env"].items()},
       "harness_names": sorted(before)}
o = os.path.join(HERE, "results", "warm_base", "env"); os.makedirs(o, exist_ok=True)
json.dump(doc, open(os.path.join(o, P + ".json"), "w"), indent=1)
print(json.dumps({k: v for k, v in doc.items() if k != "harness_names"}, indent=1))
