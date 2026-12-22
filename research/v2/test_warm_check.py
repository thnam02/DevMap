"""test_warm_check.py (2026-12-21): b1c_tools.run on one B1 pair (loguru's first; never a B1c pair), in a folder of its own.
  1 as is: context equal, the first selection reads the cached base;
  2-5 HOME, PATH, DC_VALUE_BUDGET, interpreter changed after the recording: the base is deleted, taken fresh, row marked;
  6 (2026-12-22) the CPU set: the process's affinity narrowed after the recording: the same.
In every case the selections must equal case 1's. Run: PROVISO_WORK=<scratch> python test_warm_check.py OUT.json"""
import json, os, shutil, sys  # noqa: E401
import b1c_tools as T
import trackf
B, PL, I = T.B, T.PL, T.I
first = next(r for r in trackf.lines("recordings.jsonl") if r["project"] == "loguru")["id"]
rows = {x[2]: x[4] for x in trackf.items() if x[1] == "loguru"}
r = rows[first]
W0 = os.path.expanduser("~/proviso-work/v2")
B.use("loguru")
PL.PY = os.path.join(W0, "nrbench-venvs", "loguru", "bin", "python")
work = os.path.join(PL.WORK, "wc")
shutil.rmtree(work, ignore_errors=True)
plain = os.path.join(work, "plain")
out, sels = {}, {}
keep = PL.PY
T.TOOLS = set()        # the check only
aff0 = os.sched_getaffinity(0)
for case in ("same", "HOME", "PATH", "DC_VALUE_BUDGET", "interpreter", "cpus"):
    env = dict(os.environ)
    orig = B.covmap_at

    def covmap_at(*a, **k):
        cov = orig(*a, **k)
        if case == "interpreter":
            PL.PY = os.path.join(os.path.dirname(keep), "python3")
        elif case == "DC_VALUE_BUDGET":
            os.environ[case] = "200001"
        elif case == "HOME":
            os.environ[case] = "/tmp"
        elif case == "PATH":
            os.environ[case] += ":/tmp"
        elif case == "cpus":
            os.sched_setaffinity(0, {min(aff0)})
        return cov
    B.covmap_at = covmap_at
    d = os.path.join(PL.WORK, "b1", first[:12])
    try:
        row = T.run(r["parent"], first, plain if case != "same" else None, "wc-tree", d)
    finally:
        B.covmap_at = orig
        os.environ.clear()
        os.environ.update(env)
        PL.PY = keep
        os.sched_setaffinity(0, aff0)
    if case == "same":
        os.makedirs(plain)
        for f in os.listdir(d):
            if "outcomes" in f or f.startswith("rerun_"):
                shutil.copy(os.path.join(d, f), plain)
    sels[case] = {s: json.load(open(os.path.join(PL.BASE_WORK, row[s]["selections"]["file"]))).get("proviso") for s in ("S", "F")}
    w = row["warm_base"]
    out[case] = {"status": row["status"], "read_cache": w["first_selection_read_cache"], "differs": w["differs"], "base_deleted": w["base_deleted"],
                 "S": w["first_by_scenario"]["S"]["base"], "F": w["first_by_scenario"]["F"]["base"], "selections_as_case_1": sels[case] == sels["same"],
                 "plain_runs_made": row["plain_runs_made"], "warm_base": w}
    print(case, {k: v for k, v in out[case].items() if k != "warm_base"}, flush=True)
json.dump(out, open(sys.argv[1], "w"), indent=1)
s = out["same"]
assert s["read_cache"] and not s["differs"] and not s["base_deleted"]
for k in ("HOME", "PATH", "DC_VALUE_BUDGET", "interpreter"):
    assert out[k]["differs"] == [k] and out[k]["base_deleted"] and out[k]["S"] == "taken fresh" and out[k]["selections_as_case_1"] and not out[k]["plain_runs_made"], k
c = out["cpus"]
assert c["differs"] == ["cpu_count", "cpus"] and c["base_deleted"] and c["S"] == "taken fresh" and c["selections_as_case_1"] and not c["plain_runs_made"], "cpus"
print("ALL PASS")
