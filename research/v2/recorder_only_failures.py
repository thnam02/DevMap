"""(2026-12-24) Read-only: the ValueRTS map entries whose test passed in the plain run but failed under the recorder
(results/RECORDER_ONLY_FAILURES.md).

Maps: the ones the Track E v2.6.0 rows name (`rerun.map`) for B1b and B3. An entry counts when the map has `ok: false`
and no `unrecorded`, the base outcomes beside the map say passed, and the test is not in the `.skips` file beside them
(only maps that have one: B1b sympy and B3; elsewhere a call-phase skip also reads as passed). For each entry the
script also reads, with `git show` on the stored trees' objects (nothing checked out), the source line that the report
names as the condition of its group.

  python recorder_only_failures.py OUT.json
"""
import glob
import json
import os
import re
import subprocess
import sys

R = os.path.expanduser("~/proviso-dev/research/v2/results")
W = os.path.expanduser("~/proviso-work/v2")

# project -> (file, pattern, file, pattern): the two source facts the report's mechanism for that group rests on
CHECK = {
    "sympy__sympy": ("sympy/physics/mechanics/tests/test_functions.py", r"^Vector\.simp = True",
                     "sympy/physics/mechanics/tests/test_joint.py", r"angle\.xreplace\(\{omega: 1\}\) == 0"),
    "pylint-dev__pylint": ("tests/test_regr.py", r"^sys\.path\.insert\(1, REGR_DATA\)",
                           "tests/checkers/unittest_imports.py", r'ast_from_module_name\("init_wildcard", REGR_DATA\)'),
    "sphinx-doc__sphinx": ("tests/utils.py", r'HTTPServer\(\("localhost", 7777\)',
                           "tests/utils.py", r"ssl\.wrap_socket\("),
    "mwaskom__seaborn": ("seaborn/_core/plot.py", r"mpl\.colors\.colorConverter\.colors\[code\] = color",
                         "tests/_core/test_plot.py", r"same_color\(p\._figure\.axes\[0\]\.get_facecolor\(\), color\)"),
}


def maps():
    out = {}
    for bench, p in (("B1b", R + "/b1b/rerun-v2.6.0/rows.jsonl"), ("B3", R + "/b3/rerun-v2.6.0/rows.jsonl")):
        for line in open(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            m = (r.get("rerun") or {}).get("map")
            if m:
                out.setdefault(m, {"bench": bench, "proj": r.get("repo"), "ids": []})["ids"].append(r["id"])
    return out


def outcomes(mp):
    d = os.path.dirname(os.path.join(W, mp))
    for _ in range(3):
        p = os.path.join(d, "base_outcomes.json")
        if os.path.exists(p):
            return p
        d = os.path.dirname(d)
    return None


def show(proj, commit, path):
    for t in sorted(glob.glob(f"{W}/b3-{proj}/trees/*") + glob.glob(f"{W}/b1b-{proj}/trees/*")):
        r = subprocess.run(["git", "-C", t, "show", f"{commit}:{path}"], capture_output=True, text=True)
        if r.returncode == 0:
            return r.stdout
    return None


def main(out_path):
    rows = []
    n_maps = 0
    for mp, x in sorted(maps().items()):
        bop = outcomes(mp)
        if not bop or not os.path.exists(bop + ".skips"):
            continue
        n_maps += 1
        bo = json.load(open(bop))
        sk = json.load(open(bop + ".skips"))
        sk = sk if isinstance(sk, dict) else {k: "?" for k in sk}
        m = json.load(open(os.path.join(W, mp)))
        commit = (m.get("__base__") or {}).get("commit")
        for n, e in m.items():
            if n.startswith("__") or e.get("ok") is not False or e.get("unrecorded"):
                continue
            o = bo.get(n)
            if n in sk or not (o and o[0]):
                continue
            rows.append({"bench": x["bench"], "proj": x["proj"], "map": mp, "rows": x["ids"], "base_commit": commit,
                         "test": n, "funcs": len(e.get("funcs") or []), "fx": len(e.get("fx") or []),
                         "rec_time": e.get("time"), "plain_time": o[1]})
        del m
    src = {}
    for r in rows:
        key = (r["proj"], r["base_commit"])
        if key not in src and r["proj"] in CHECK:
            f1, p1, f2, p2 = CHECK[r["proj"]]
            s1 = show(r["proj"], r["base_commit"], f1)
            s2 = s1 if f2 == f1 else show(r["proj"], r["base_commit"], f2)
            src[key] = [bool(s1 and re.search(p1, s1, re.M)), bool(s2 and re.search(p2, s2, re.M))]
        r["source_check"] = src.get(key)
    json.dump({"maps_with_skips_file": n_maps, "entries": rows}, open(out_path, "w"), indent=1)
    print("maps with a skips file:", n_maps, "entries:", len(rows))
    for r in rows:
        print(r["bench"], r["map"].split("/")[2], r["test"], r["funcs"], r["fx"], r["source_check"])


if __name__ == "__main__":
    main(sys.argv[1])
