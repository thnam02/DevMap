"""(user, 2026-12-20) Equivalence check of a project's cloud environment against the PC, before any of its work moves
to the cloud: the full suite at the parent of the project's first 2 Track F pairs (as B1's plain run: PL.run_tests,
one process, the project's Python and test targets, datasette's tmpfs TMPDIR, held-out projects offline in their
namespace) compared with the PC's stored outcomes of the same pairs (WORK/b1/<id>/base_outcomes.json): the same test
ids, and the same pass/fail for each. Writes results/cloud_equiv/<bench>-<project>.json (machine "cloud").

  python cloud/equiv.py ids BENCH PROJECT     (on the PC: the 2 pairs, to copy their stored outcomes)
  python cloud/equiv.py run BENCH PROJECT     (on the cloud, with ~/proviso-work/venv-v26/bin/python)"""
import json
import os
import platform
import socket
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
os.chdir(HERE)
import trackf as T  # noqa: E402

OUT = os.path.join(HERE, "results", "cloud_equiv")


def pairs(bench, project):
    seen = []
    for b, p, i, sc, r, st in T.items():
        if b == bench and p == project and i not in [x[0] for x in seen]:
            seen.append((i, r["parent"]))
        if len(seen) == 2:
            break
    return seen


def run(bench, project):
    if bench == "heldout" and not os.environ.get("EQUIV_IN_NS"):
        pre = T.netns_prefix(bench, project)
        if pre:   # offline, as the PC ran it: start again inside the project's namespace
            os.execvpe(pre[0], pre + [sys.executable, os.path.abspath(__file__), "run", bench, project],
                       {**os.environ, "EQUIV_IN_NS": "1"})
    b1m, PL, py = T.setup(bench, project)
    PL.PY = py
    os.makedirs(OUT, exist_ok=True)
    res = {"bench": bench, "project": project, "machine": "cloud", "host": socket.gethostname(),
           "python": py, "offline_namespace": bool(os.environ.get("EQUIV_IN_NS")), "tmpdir": os.environ.get("TMPDIR"),
           "pairs": [], "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for i, parent in pairs(bench, project):
        stored = PL.jload(os.path.join(PL.WORK, "b1", i[:12], "base_outcomes.json")) or {}
        tree = PL.make_tree("equiv", parent)
        b1m.use_targets(tree)
        if PL.CFG.get("sync"):
            PL.CFG["sync"](tree, py)
        b1m.to_parent(tree, parent)
        t0 = time.time()
        got = PL.run_tests(tree, os.path.join(PL.WORK, "equiv_outcomes.json"))
        secs = round(time.time() - t0, 1)
        only_cloud, only_pc = sorted(set(got) - set(stored)), sorted(set(stored) - set(got))
        diff = sorted(n for n in set(got) & set(stored) if bool(got[n][0]) != bool(stored[n][0]))
        res["pairs"].append({"id": i, "parent": parent, "tests_pc": len(stored), "tests_cloud": len(got),
                             "failing_pc": sum(1 for v in stored.values() if not v[0]),
                             "failing_cloud": sum(1 for v in got.values() if not v[0]),
                             "only_cloud": only_cloud[:200], "only_cloud_n": len(only_cloud),
                             "only_pc": only_pc[:200], "only_pc_n": len(only_pc),
                             "pass_fail_differs": [[n, bool(stored[n][0]), bool(got[n][0])] for n in diff[:200]],
                             "pass_fail_differs_n": len(diff), "cloud_suite_s": secs,
                             "note": "time not for any timing table (machine cloud)"})
        b1m.to_parent(tree, parent)
    res["equal"] = bool(res["pairs"]) and all(not (x["only_cloud_n"] or x["only_pc_n"] or x["pass_fail_differs_n"])
                                              for x in res["pairs"])
    json.dump(res, open(os.path.join(OUT, f"{bench}-{project}.json"), "w"), indent=1)
    print(bench, project, "EQUAL" if res["equal"] else "DIFFERS",
          [(x["tests_pc"], x["tests_cloud"], x["only_pc_n"], x["only_cloud_n"], x["pass_fail_differs_n"]) for x in res["pairs"]])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["ids"] and len(a) == 3:
        for i, parent in pairs(a[1], a[2]):
            print(i, parent)
    elif a[:1] == ["run"] and len(a) == 3:
        run(a[1], a[2])
    else:
        sys.exit(__doc__)
