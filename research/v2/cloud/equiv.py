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
import re
import os
import platform
import socket
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
os.chdir(HERE)
import trackf as T  # noqa: E402
import pipeline as _PLM  # noqa: E402

# (2026-12-20 night watch) pipeline.env() builds the test runs' environment from scratch: a project's unit setting
# MALLOC_ARENA_MAX (sqlglot, dask: the PC's arena count, TOOL_ADJUSTMENTS.md) is passed on to pytest (cloud only)
_PL_ENV = _PLM.env


def _env_pass(*a, **k):
    e = _PL_ENV(*a, **k)
    for v in ("MALLOC_ARENA_MAX",):
        if os.environ.get(v):
            e.setdefault(v, os.environ[v])
    return e


_PLM.env = _env_pass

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
        # (2026-12-21) the check keeps its pytest output (sqlglot: tests fail only in the check's run)
        _keep_output(PL, "b1b", repo, x["instance_id"])
        res["pairs"].append(_compare(x["instance_id"], x["base_commit"], stored, got, round(time.time() - t0, 1)))
        res["pairs"][-1]["python"] = py
    _finish(res, "b1b", repo)



def _keep_output(PL, b, p, case):
    """The last pytest run's exit code, stdout and stderr (pipeline.LAST_PYTEST) to ~/cloud-logs/equiv-out/."""
    lp = getattr(PL, "LAST_PYTEST", [None])[0]
    if not lp:
        return
    d = os.path.join(os.path.expanduser("~"), "cloud-logs", "equiv-out"); os.makedirs(d, exist_ok=True)
    txt = lambda x: x.decode("utf-8", "replace") if isinstance(x, bytes) else (x or "")
    with open(os.path.join(d, f"{b}-{p}-{case}.txt"), "w") as f:
        f.write(f"exit {lp['rc']} ({lp['what']})\n== stdout\n{txt(lp['stdout'])}\n== stderr\n{txt(lp['stderr'])}\n")

# (2026-12-21) the tree name ends at "/", or at "-" / "]" when the id puts the path straight before the next
# parameter (flask: test_prepare_import[test-/.../trees/w2-test]); the PC trees w0-w8 and the check's w9 hold no "-"
# (2026-12-20 night watch) worker trees end in wN (PC b1-w0, w0-w8; check w9), others hold no "-" (equiv)
_TREE_RE = re.compile(r"/home/(?:thnam|cloud_valuerts)/proviso-work/v2/([^/\]]+)/trees/(?:[^/\]]*?w\d+|[^/\]\-]+)(?=[/\-\]])")


def _norm(d):
    """Test ids with the tree's absolute path in them (parametrized by a path: flask's test_prepare_import, pylint's
    regrtest ids) name the same test on both machines: the home folder (/home/thnam is a link to
    /home/cloud_valuerts on the cloud) and the worker tree (w0-w2 on the PC, w9 for the check) are not part of the
    test. Such ids are compared with that path part replaced by <tree>; every other id as it is."""
    return {_TREE_RE.sub(r"<\1-tree>", k): v for k, v in d.items()}


def _compare(i, parent, stored, got, secs):
    stored, got = _norm(stored), _norm(got)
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
    res["equal"] = bool(res["pairs"]) and all(not (x["only_cloud_n"] or x["only_pc_n"] or x["pass_fail_differs_n"])
                                              for x in res["pairs"])
    json.dump(res, open(os.path.join(OUT, f"{bench}-{project}.json"), "w"), indent=1)
    print(bench, project, "EQUAL" if res["equal"] else "DIFFERS",
          [(x["tests_pc"], x["tests_cloud"], x["only_pc_n"], x["only_cloud_n"], x["pass_fail_differs_n"])
           for x in res["pairs"]])


def pairs(bench, project):
    seen = []
    for b, p, i, sc, r, st in T.items():
        if b == bench and p == project and i not in [x[0] for x in seen]:
            seen.append((i, r["parent"]))
        if len(seen) == 2:
            break
    return seen


def run(bench, project):
    if bench == "b1b":
        return run_swe(project)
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
        # (2026-12-21) the check keeps its pytest output (sqlglot: tests fail only in the check's run)
        _keep_output(PL, bench, project, parent[:12])
        secs = round(time.time() - t0, 1)
        res["pairs"].append(_compare(i, parent, stored, got, secs))
        b1m.to_parent(tree, parent)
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
