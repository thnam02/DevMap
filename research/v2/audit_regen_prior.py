"""(user, 2026-12-17) Before the regeneration runs: what the ValueRTS-only redo (valuerts_only.py, 2026-12-03 on) already
found for the same targets. The redo reran testmon's and NameRTS's selections from the pair's saved tool data (the
stored testmondata and nr-cache, copied) in fresh trees, and checked each against the stored entry (selected, files,
missed: valuerts_only.REPRO); its result is the redo row's `rescore_status` and `reproduction_mismatch`. That is the
same procedure the regeneration was approved to run, on the same inputs.

For each target of audit/regen_sample.json: "reproduced" (selected count, files and missed tests equal), "mismatch"
(the fields that differ, and the stored and redone values), "rerun failed", or for ValueRTS v2.3 entries "not tried"
(the redo redid ValueRTS from a new map on v2.5.1). Also, for testmon: whether the stored database's recorded package
list (its `environment` table, `system_packages`) equals the interpreter's packages now, in testmon's form (name and
major.minor), since testmon treats a different list as a new environment.

  python3 research/v2/audit_regen_prior.py [OUT_JSON]   (default results/audit/regen_prior.json)
"""
import collections
import glob
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

V = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V)
import audit_rescore as A  # noqa: E402

RES, W = A.RES, A.W
VENV = os.path.expanduser("~/proviso-work/venv/bin/python")


def b1_python(project):
    """The interpreter the project's B1 rows ran with (v26_eval.b1_python's rule)."""
    if project in ("sqlglot", "pygments", "datasette"):
        return VENV
    return os.path.join(W, "nrbench-venvs", project, "bin", "python")


# testmon's own computation (testmon/common.py), in the project's interpreter: what it compares with the stored list
PKGS = "from testmon.common import get_system_packages, drop_patch_version\nprint(drop_patch_version(get_system_packages()))"


def now_packages(py, memo={}):
    if py not in memo:
        try:
            memo[py] = subprocess.run([py, "-c", PKGS], capture_output=True, text=True, timeout=120).stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            memo[py] = None
    return memo[py]


def stored_packages(db):
    with tempfile.TemporaryDirectory() as t:
        cp = os.path.join(t, "db")
        shutil.copy(db, cp)
        try:
            c = sqlite3.connect(cp)
            r = c.execute("select system_packages from environment").fetchall()
            c.close()
        except sqlite3.Error:
            return None
    return [x[0] for x in r]


def main():
    out_p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RES, "audit", "regen_prior.json")
    redo = {}
    for f in glob.glob(os.path.join(RES, "b1", "*", "valuerts-v2.5.1", "rows.jsonl")):
        p = f.split(os.sep)[-3]
        for r in A.jl(f):
            redo[("B1", p, r["id"][:12])] = r
    for r in A.jl(os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")):
        redo[("B1b", r["repo"], r["id"])] = r
    plan = A.jload(os.path.join(RES, "audit", "regen_sample.json"))
    out, counts = [], collections.Counter()
    for grp in ("with_miss", "sample_without_miss"):
        for x in plan[grp]:
            b = "B1b" if x["bench"].startswith("B1b") else "B1"
            rec = {"group": grp, **{k: x[k] for k in ("bench", "project", "id", "scenario", "tool")}}
            if x["tool"] in ("proviso", "proviso-v2.3.2"):
                rec["prior"] = "not tried (the redo redid ValueRTS from a new map on v2.5.1)"
            else:
                r = redo.get((b, x["project"], x["id"][:12] if b == "B1" else x["id"]))
                sc = (r or {}).get(x["scenario"]) or {}
                st = str((sc.get("rescore_status") or {}).get(x["tool"], ""))
                e = (sc.get("tools") or {}).get(x["tool"]) or {}
                if not r:
                    rec["prior"] = "no redo row"
                elif st == "re-scored":
                    rec["prior"] = "reproduced"
                elif "reproduction mismatch" in st:
                    rec["prior"] = "mismatch"
                    rec["mismatch"] = e.get("reproduction_mismatch")
                elif "selection rerun failed" in st:
                    rec["prior"] = "rerun failed"
                    rec["error_tail"] = st[-300:]
                else:
                    rec["prior"] = st[:120] or "no status"
                if x["tool"] == "testmon":
                    db = os.path.join(W, x["pair_dir"], "testmondata")
                    stored = stored_packages(db) if os.path.exists(db) else None
                    py = b1_python(x["project"]) if b == "B1" else None
                    now = now_packages(py) if py and os.path.exists(py) else None
                    if stored is not None and now is not None:
                        a, c = set(stored[0].split(", ")) if stored else set(), set(now.split(", "))
                        rec["testmon_env"] = {"same": a == c, "added_since": sorted(c - a)[:12],
                                              "gone_since": sorted(a - c)[:12]}
                    else:
                        rec["testmon_env"] = {"same": None, "why": "B1b: SWE environment (installed project version "
                                              "differs per instance)" if b == "B1b" else "interpreter or db missing"}
            counts[(grp, x["tool"], rec["prior"])] += 1
            out.append(rec)
    res = {"counts": [{"group": g, "tool": t, "prior": p, "n": n} for (g, t, p), n in sorted(counts.items())],
           "targets": out}
    json.dump(res, open(out_p, "w"), indent=1)
    for c in res["counts"]:
        print(c)
    envs = collections.Counter((t["project"], json.dumps(t.get("testmon_env", {}).get("added_since")))
                               for t in out if t["tool"] == "testmon" and t.get("testmon_env", {}).get("same") is False)
    print("testmon env differs:", dict(envs))
    print(out_p)


if __name__ == "__main__":
    main()
