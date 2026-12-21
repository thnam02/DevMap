"""cloud/envcopy_check.py ROOT_A ROOT_B REPO... (cloud, user 2026-12-21 ~03:50Z: "make a copy of the environment so both
can run at once ... Check that both copies give the same test ids on one pair before using the second"). For each
repository: the first B3 row of results/b3/rerun-v2.6.0/rows.jsonl (one pair), its instance's base commit checked out
in a fresh shared clone (a temporary folder; the stored clones are only read), and the test files its test patch
touches that exist at the base commit collected with `pytest --collect-only -q` by the environment's python under each
root (ROOT/swe/envs/<repo>__<version>), the checkout first on PYTHONPATH. Equal: the sorted test ids are identical.
Writes results/cloud/envcopy_check.json; exit 0 only if every repository is equal."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import time

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A, B, REPOS = sys.argv[1], sys.argv[2], sys.argv[3:]


def inst_of():
    out = {}
    for l in open(os.path.join(A, "swe", "instances.jsonl")):
        x = json.loads(l)
        out[x["instance_id"]] = x
    return out


def collect(py, tree, files):
    env = dict(os.environ, PYTHONPATH=tree, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([py, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", *files], cwd=tree,
                       env=env, capture_output=True, text=True, timeout=1800)
    ids = sorted(l.strip() for l in p.stdout.splitlines() if "::" in l)
    return {"rc": p.returncode, "ids": ids, "tail": (p.stdout + p.stderr)[-400:]}


def main():
    meta = inst_of()
    rows = [json.loads(l) for l in open(os.path.join(V, "results", "b3", "rerun-v2.6.0", "rows.jsonl")) if l.strip()]
    res, ok = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "root_a": A, "root_b": B, "repos": {}}, True
    for repo in REPOS:
        r = next((r for r in rows if r.get("repo") == repo or r["id"].startswith(repo + "-")), None)
        iid = r["id"].split("::")[0] if r else None
        x = meta.get(iid) if iid else None
        if not x:
            res["repos"][repo] = {"error": "no B3 row or instance"}; ok = False; continue
        env = f"{repo}__{x['version']}"
        files = sorted(set(re.findall(r"^diff --git a/(\S+) b/", x.get("test_patch") or "", re.M)))
        with tempfile.TemporaryDirectory(prefix="envcheck-") as td:
            tree = os.path.join(td, "t")
            subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", os.path.join(A, "swe", "repos", repo), tree],
                           check=True)
            subprocess.run(["git", "-C", tree, "checkout", "-q", x["base_commit"]], check=True)
            files = [f for f in files if os.path.exists(os.path.join(tree, f))]
            ca = collect(os.path.join(A, "swe", "envs", env, "bin", "python"), tree, files)
            cb = collect(os.path.join(B, "swe", "envs", env, "bin", "python"), tree, files)
        eq = bool(ca["ids"]) and ca["ids"] == cb["ids"] and ca["rc"] == cb["rc"]
        ok &= eq
        res["repos"][repo] = {"row": r["id"], "instance": iid, "env": env, "files": files, "equal": eq,
                              "tests_a": len(ca["ids"]), "tests_b": len(cb["ids"]), "rc_a": ca["rc"], "rc_b": cb["rc"],
                              **({} if eq else {"tail_a": ca["tail"], "tail_b": cb["tail"]})}
        print(repo, env, "equal" if eq else "DIFFER", len(ca["ids"]), len(cb["ids"]), flush=True)
    res["equal"] = ok
    out = os.path.join(V, "results", "cloud", "envcopy_check.json")
    json.dump(res, open(out + ".new", "w"), indent=1)
    os.replace(out + ".new", out)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
