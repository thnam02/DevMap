"""(user, 2026-12-20) Equivalence check of a project's cloud environment against the PC, before any of its work moves
to the cloud: the full suite at the parent of the project's first 2 Track F pairs (as B1's plain run: PL.run_tests,
one process, the project's Python and test targets, datasette's tmpfs TMPDIR, held-out projects offline in their
namespace) compared with the PC's stored outcomes of the same pairs (WORK/b1/<id>/base_outcomes.json): the same test
ids, and the same pass/fail for each. Writes results/cloud_equiv/<bench>-<project>.json (machine "cloud").

  python cloud/equiv.py ids BENCH PROJECT     (on the PC: the 2 pairs, to copy their stored outcomes)
  python cloud/equiv.py run BENCH PROJECT     (on the cloud, with ~/proviso-work/venv-v26/bin/python)

SWE repositories (B1b and B3 share the SWE environments, swe/envs): BENCH b1b, PROJECT the repository (sympy__sympy).
The 2 instances are the repository's first 2 counted B1b rows (status ok, by id) with stored base outcomes; each is
set up as b1b.run_instance sets it up (configure with the instance's environment, fixed_tree in worker tree 9, the
same test-folder fallback), then its full suite is run as there and compared with WORK/b1b/<id>/base_outcomes.json.
The environment is the cloud's copy; nothing on the PC is touched."""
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


def swe_instances(repo):
    import b1b as BB
    import swe_probe as P
    meta = P.load_instances()
    if not isinstance(meta, dict):
        meta = {x["instance_id"]: x for x in meta}
    rows = BB.rows()
    out = []
    for i in sorted(rows):
        r = rows[i]
        if r.get("status") == "ok" and r.get("repo") == repo and i in meta and \
                os.path.exists(os.path.join(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"),
                                            f"b1b-{repo}", "b1b", i, "base_outcomes.json")):
            out.append(meta[i])
        if len(out) == 2:
            break
    return out


def run_swe(repo):
    import b1b as BB
    import pipeline as PL
    envs = BB.envs_ok()
    os.makedirs(OUT, exist_ok=True)
    res = {"bench": "b1b", "project": repo, "machine": "cloud", "host": socket.gethostname(), "pairs": [],
           "covers": "the SWE environments B1b and B3 use", "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for x in swe_instances(repo):
        py = envs[(repo, x["version"])]
        PL.WORK = os.path.join(PL.BASE_WORK, f"b1b-{repo}")
        BB.configure(repo, py)
        stored = PL.jload(os.path.join(PL.WORK, "b1b", x["instance_id"], "base_outcomes.json")) or {}
        tree, f, inst = BB.fixed_tree(x, 9)
        if not any(os.path.exists(os.path.join(tree, t_)) for t_ in PL.CFG["targets"]):
            alt = os.path.join(PL.CFG["pkg"], "tests")
            if os.path.isdir(os.path.join(tree, alt)):
                PL.CFG["targets"] = [alt]
                PL.CFG["test_dirs"] = alt
        t0 = time.time()
        got = PL.run_tests(tree, os.path.join(PL.WORK, "equiv_outcomes.json"))
        res["pairs"].append(_compare(x["instance_id"], x["base_commit"], stored, got, round(time.time() - t0, 1)))
        res["pairs"][-1]["python"] = py
    _finish(res, "b1b", repo)


def _compare(i, parent, stored, got, secs):
    only_cloud, only_pc = sorted(set(got) - set(stored)), sorted(set(stored) - set(got))
    diff = sorted(n for n in set(got) & set(stored) if bool(got[n][0]) != bool(stored[n][0]))
    return {"id": i, "parent": parent, "tests_pc": len(stored), "tests_cloud": len(got),
            "failing_pc": sum(1 for v in stored.values() if not v[0]),
            "failing_cloud": sum(1 for v in got.values() if not v[0]),
            "only_cloud": only_cloud[:200], "only_cloud_n": len(only_cloud),
            "only_pc": only_pc[:200], "only_pc_n": len(only_pc),
            "pass_fail_differs": [[n, bool(stored[n][0]), bool(got[n][0])] for n in diff[:200]],
            "pass_fail_differs_n": len(diff), "cloud_suite_s": secs,
            "note": "time not for any timing table (machine cloud)"}


def _finish(res, bench, project):
    _finish(res, bench, project)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["ids"] and len(a) == 3 and a[1] == "b1b":
        for x in swe_instances(a[2]):
            print(x["instance_id"], x["base_commit"])
    elif a[:1] == ["ids"] and len(a) == 3:
        for i, parent in pairs(a[1], a[2]):
            print(i, parent)
    elif a[:1] == ["run"] and len(a) == 3:
        run(a[1], a[2])
    else:
        sys.exit(__doc__)
