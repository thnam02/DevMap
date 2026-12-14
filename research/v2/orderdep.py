"""orderdep.py (user, 2026-12-01): order-dependent failing tests, read-only (the tool is not changed, scoring is not
changed). A failing test of a breaking pair (B1: S or F; B1b: R) is order-dependent when it also fails with its test file
run alone (plain pytest, as the plain run: the outcomes plugin, no recorder, no xdist) at the parent (B1b: the fixed
commit), where the full plain run passed it.

  orderdep.py run b1 PROJECT | run b1b REPO   -> <PROVISO_WORK>/orderdep/<kind>-<project>.jsonl (one record per pair and file)
  orderdep.py run b3 REPO                     -> (user, 2026-12-07) B3: each broken test's file alone at the instance's base
                                                 (base + reference tests, as the case ran), under the environment's lock
  orderdep.py redo b3 REPO                    -> runs again the files with tests "not run alone" (ids holding the tree path)
  orderdep.py bisect PROJECT COMMIT TEST      -> <PROVISO_WORK>/orderdep/bisect-<commit12>.json: which earlier test of the
                                                 full plain run (collection order, one process) makes TEST pass
  orderdep.py write                           -> results/ORDER_DEPENDENT.md, results/order_dependent.json
  excluded(kind, project, pair) / summary(...)   for the reports' second column (order-dependent tests excluded)"""
from __future__ import annotations

import glob
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
OD = os.path.join(W, "orderdep")
LIST = os.path.join(RES, "order_dependent.json")


def _alone(tree, files, out):
    import pipeline as PL
    try:
        return PL.run_tests(tree, out, files, timeout=int(os.environ.get("PROVISO_TEST_TIMEOUT", "1800")))
    except subprocess.TimeoutExpired:
        return None


def _gate(item):
    try:
        import pairclean
        import sidegate
        pairclean.wait_disk()
        sidegate.gate(item)
    except ImportError:
        pass


def _done(path):
    return {(x["pair"], x["file"]) for x in (json.loads(l) for l in open(path) if l.strip())} if os.path.exists(path) else set()


def _verdict(fail, outcomes):
    """fail: failing entries of this file in the scenario; outcomes: the file alone at the parent."""
    if outcomes is None:
        return {t: "timeout alone" for t in fail}
    if not outcomes:   # (user, 2026-12-14) the file alone gave no outcomes (e.g. stopped at start-up twice): an error,
        return {t: "error: no outcomes alone" for t in fail}   # never "passes alone" or "not run alone"
    out = {}
    for t in fail:
        if "::" not in t:   # a whole-file entry (collection error in the scenario)
            bad = t in outcomes and not outcomes[t][0]
            out[t] = "fails alone" if bad else "passes alone"
        elif t not in outcomes:
            fe = outcomes.get(t.split("::", 1)[0])
            out[t] = "fails alone" if fe is not None and not fe[0] else "not run alone"
        else:
            out[t] = "passes alone" if outcomes[t][0] else "fails alone"
    return out


def run_b1(name):
    import b1
    import pipeline as PL
    import pairclean
    b1.use(name)
    os.makedirs(OD, exist_ok=True)
    path = os.path.join(OD, f"b1-{name}.jsonl")
    done = _done(path)
    tmp = pairclean.lane_tmpdir(f"orderdep-{name}")
    pairs = {}
    for r in b1.rows(name, any_version=True).values():
        if r.get("status") != "ok":
            continue
        fails = set()
        for sc in ("S", "F"):
            fails |= set((r.get(sc) or {}).get("failing") or [])
        if fails:
            pairs[r["id"]] = (r["parent"], fails)
    tree = None
    for c, (p, fails) in sorted(pairs.items()):
        files = sorted({t.split("::", 1)[0] for t in fails})
        todo = [f for f in files if (c, f) not in done]
        if not todo:
            continue
        _gate(f"orderdep {name} {c[:10]}")
        tree = PL.make_tree("orderdep", p)
        b1.use_targets(tree)
        if PL.CFG.get("sync"):
            PL.CFG["sync"](tree, PL.PY)
        for f in todo:
            b1.to_parent(tree, p)
            t0 = time.time()
            outc = _alone(tree, [f], os.path.join(tmp, "alone.json"))
            fl = sorted(t for t in fails if t.split("::", 1)[0] == f)
            v = _verdict(fl, outc)
            rec = {"kind": "b1", "project": name, "pair": c, "parent": p, "file": f, "failing": fl, "alone": v,
                   "order_dependent": sorted(t for t, x in v.items() if x == "fails alone"),
                   "secs": round(time.time() - t0, 1), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            with open(path, "a") as fh:
                fh.write(json.dumps(rec) + "\n")
            print(time.strftime("%H:%M:%S"), name, c[:10], f, f"{len(rec['order_dependent'])} of {len(fl)} order-dependent",
                  f"{rec['secs']} s", flush=True)
        pairclean.clean(tmp, [tree])
    if tree:
        PL.reset(tree)


def run_b1b(repo):
    import pipeline as PL
    import pairclean
    import rescore_v232 as RS
    import swe_probe as P
    B = RS._b1b()
    meta, envs = P.load_instances(), B.envs_ok()
    os.makedirs(OD, exist_ok=True)
    path = os.path.join(OD, f"b1b-{repo}.jsonl")
    done = _done(path)
    tmp = pairclean.lane_tmpdir(f"orderdep-{repo}")
    rows = {}
    for r in B.rows().values():
        if r.get("repo") == repo and r.get("status") == "ok" and (r.get("R") or {}).get("failing"):
            rows[r["id"]] = r
    for i, r in sorted(rows.items()):
        fails = set(r["R"]["failing"])
        files = sorted({t.split("::", 1)[0] for t in fails})
        todo = [f for f in files if (i, f) not in done]
        if not todo:
            continue
        _gate(f"orderdep b1b {i}")
        B.configure(repo, envs[(repo, r["version"])])
        d = os.path.join(PL.WORK, "b1b", i)
        cov = PL.jload(os.path.join(d, "covmap.json")) or {}
        tree = os.path.join(PL.WORK, "trees", "orderdep")
        want = (cov.get("__base__") or {}).get("commit", "")
        fc = RS._fetch_commit(tree, P.repo_clone(repo), want) or RS._fixed_commit(tree, P.repo_clone(repo), meta[i])
        for f in todo:
            import b1
            b1.to_parent(tree, fc)
            t0 = time.time()
            outc = _alone(tree, [f], os.path.join(tmp, "alone.json"))
            fl = sorted(t for t in fails if t.split("::", 1)[0] == f)
            v = _verdict(fl, outc)
            rec = {"kind": "b1b", "project": repo, "pair": i, "parent": fc, "file": f, "failing": fl, "alone": v,
                   "order_dependent": sorted(t for t, x in v.items() if x == "fails alone"),
                   "secs": round(time.time() - t0, 1), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            with open(path, "a") as fh:
                fh.write(json.dumps(rec) + "\n")
            print(time.strftime("%H:%M:%S"), repo, i, f, f"{len(rec['order_dependent'])} of {len(fl)} order-dependent",
                  f"{rec['secs']} s", flush=True)
        pairclean.clean(tmp, [tree])


def _tree_norm(s):
    """B3 test ids that hold the tree's own path (pylint's and flask's parametrised ids) name the lane's tree, trees/wN;
    the check runs in trees/wod. The tree's name is replaced so that the same test matches in both."""
    import re
    return re.sub(r"(/b3-[^/]+/trees/)w(?:\d+|od|md)(?=[/\]-])", r"\1@", s)


def redo_b3(repo):
    """(user, 2026-12-07) Runs again the files whose verdicts include "not run alone" (ids with the tree's path, before
    _tree_norm); the old records are kept in a .bak file next to the records."""
    path = os.path.join(OD, f"b3-{repo}.jsonl")
    recs = [json.loads(l) for l in open(path) if l.strip()]
    keep = [x for x in recs if "not run alone" not in x["alone"].values()]
    bak = path + time.strftime(".bak-%Y%m%dT%H%M%SZ", time.gmtime())
    os.rename(path, bak)
    with open(path, "w") as fh:
        fh.writelines(json.dumps(x) + "\n" for x in keep)
    print(time.strftime("%H:%M:%S"), f"redo: {len(recs) - len(keep)} records with tests not run alone; old file {bak}", flush=True)
    run_b3(repo)


def run_b3(repo):
    """(user, 2026-12-07) B3 as B1b: every reproduced case's broken tests (scenario A; session-level collection failures
    are not individual tests and are left out), each test file run alone at the instance's base. One instance at a time
    under its SWE environment's lock (swe_envlock: B3 holds it for a whole instance, so this runs between B3's
    instances); a file is run once per instance and its verdict applies to every case of the instance."""
    import b1
    import b1b
    import b3 as B3
    import pairclean
    import pipeline as PL
    import swe_envlock
    meta, envs = B3.P.load_instances(), b1b.envs_ok()
    B3.STEPS = B3.STEPS or B3.Steps()   # base_tree times its install step, as in a B3 run
    os.makedirs(OD, exist_ok=True)
    path = os.path.join(OD, f"b3-{repo}.jsonl")
    done = _done(path)
    tmp = pairclean.lane_tmpdir(f"orderdep-b3-{repo}")
    by_inst = {}
    for r in B3.rows().values():
        A = r.get("A") or {}
        if (r.get("repo") == repo and r.get("status") == "ok" and r.get("reproduced") and A.get("failing")
                and r.get("collect_failure") != "session"):
            by_inst.setdefault(r["instance"], []).append(r)
    for inst, rs in sorted(by_inst.items()):
        todo = {}
        for r in rs:
            for t in r["A"]["failing"]:
                f = t.split("::", 1)[0]
                if (r["id"], f) not in done and r not in todo.get(f, []):
                    todo.setdefault(f, []).append(r)
        if not todo:
            continue
        ver = rs[0].get("version") or meta[inst].get("version")
        py = envs.get((repo, ver))
        if not py:
            print(time.strftime("%H:%M:%S"), inst, "no working SWE environment", flush=True)
            continue
        _gate(f"orderdep b3 {inst}")
        swe_envlock.hold(py, wait_busy=True, log=lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True))
        try:
            B3.configure(repo, ver, py)
            tree, fc, _ = B3.base_tree(meta[inst], "od")
            if any(r.get("base_commit_tree") not in (None, fc) for r in rs):
                print(time.strftime("%H:%M:%S"), inst, f"base tree {fc[:12]} differs from the rows'", flush=True)
            for f, rr in sorted(todo.items()):
                b1.to_parent(tree, fc)
                t0 = time.time()
                outc = _alone(tree, [f], os.path.join(tmp, "alone.json"))
                secs = round(time.time() - t0, 1)
                if outc is not None:   # parametrised ids can hold the tree's path (trees/w0 in the lane, trees/wod here)
                    outc = {_tree_norm(k): x for k, x in outc.items()}
                for r in rr:
                    fl = sorted(t for t in r["A"]["failing"] if t.split("::", 1)[0] == f)
                    vn = _verdict([_tree_norm(t) for t in fl], outc)
                    v = {t: vn[_tree_norm(t)] for t in fl}
                    rec = {"kind": "b3", "project": repo, "pair": r["id"], "instance": inst, "parent": fc, "file": f,
                           "failing": fl, "alone": v, "order_dependent": sorted(t for t, x in v.items() if x == "fails alone"),
                           "secs": secs, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
                    with open(path, "a") as fh:
                        fh.write(json.dumps(rec) + "\n")
                    print(time.strftime("%H:%M:%S"), r["id"], f, f"{len(rec['order_dependent'])} of {len(fl)} order-dependent",
                          f"{secs} s", flush=True)
            b1.to_parent(tree, fc)
        finally:
            swe_envlock.release()
        pairclean.clean(tmp, [])


def bisect(name, commit, test):
    """The earliest prefix of the full plain run (collection order, one process) after which TEST passes, narrowed to one
    file and then to one test of that file."""
    import b1
    import pipeline as PL
    b1.use(name)
    tree = PL.make_tree("bisect", commit)
    b1.use_targets(tree)
    b1.to_parent(tree, commit)
    e = PL.env(tree, [])
    r = subprocess.run([PL.PY, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider", "-p", "no:randomly",
                        *PL.CFG["pytest_args"], *PL.CFG["targets"]], cwd=tree, env=e, capture_output=True, text=True,
                       timeout=1800)
    ids = [l.strip() for l in r.stdout.splitlines() if "::" in l and not l.startswith(" ")]
    k = ids.index(test)
    before = ids[:k]
    files = list(dict.fromkeys(i.split("::", 1)[0] for i in before))
    tmp = os.path.join(OD, "bisect.json")
    os.makedirs(OD, exist_ok=True)
    log = []

    def passes(targets):
        b1.to_parent(tree, commit)
        o = _alone(tree, [*targets, test], tmp) or {}
        ok = bool(o.get(test, [False])[0])
        log.append({"targets": len(targets), "first": targets[:1], "last": targets[-1:], "passes": ok})
        print(time.strftime("%H:%M:%S"), len(targets), "targets ->", ok, flush=True)
        return ok
    res = {"project": name, "commit": commit, "test": test, "tests_before": len(before), "files_before": len(files),
           "alone": passes([]), "full_prefix": None}
    res["full_prefix"] = passes(files)
    if res["full_prefix"] and not res["alone"]:
        lo, hi = 0, len(files)   # smallest n with files[:n] + test passing
        while lo < hi:
            mid = (lo + hi) // 2
            if passes(files[:mid]):
                hi = mid
            else:
                lo = mid + 1
        f = files[lo - 1]
        res["enabler_file"] = f
        res["enabler_file_alone_passes"] = passes([f])
        tests_f = [i for i in before if i.split("::", 1)[0] == f]
        lo, hi = 0, len(tests_f)
        while lo < hi:
            mid = (lo + hi) // 2
            if passes(tests_f[:mid]):
                hi = mid
            else:
                lo = mid + 1
        res["enabler_test"] = tests_f[lo - 1] if lo else None
        res["enabler_test_alone_passes"] = passes([res["enabler_test"]]) if res["enabler_test"] else None
    res["log"] = log
    out = os.path.join(OD, f"bisect-{commit[:12]}.json")
    json.dump(res, open(out, "w"), indent=1)
    print(out, {k: v for k, v in res.items() if k != "log"})


# ------------------------------------------------------------------------------------------------- results

def _records():
    out = []
    for f in sorted(glob.glob(os.path.join(OD, "*.jsonl"))):
        out += [json.loads(l) for l in open(f) if l.strip()]
    return out


def _missers():
    """{(kind, project, pair): {test: [tool labels that missed it]}} over every row version of the pair."""
    m = {}

    def add(kind, project, r, label_of):
        for sc in ("S", "F", "R", "A"):
            for tool, e in (((r.get(sc) or {}).get("tools")) or {}).items():
                for t in (e or {}).get("missed") or []:
                    m.setdefault((kind, project, r["id"]), {}).setdefault(t, set()).add(label_of(tool))
    for d in glob.glob(os.path.join(RES, "b1", "*")):
        p = os.path.basename(d)
        for f in glob.glob(os.path.join(d, "rows.w*.jsonl")):
            for line in open(f):
                r = json.loads(line)
                v = str(r.get("format", "")).split("/", 1)[-1]
                add("b1", p, r, lambda t, v=v: f"{t} ({'v2.3.2' if v.startswith('2.3') else 'v' + v} row)")
        f = os.path.join(d, "valuerts-v2.5.1", "rows.jsonl")
        for line in (open(f) if os.path.exists(f) else []):
            add("b1", p, json.loads(line), lambda t: f"{t} (v2.5.1 redo row)")
    for f in glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl")):
        for line in open(f):
            r = json.loads(line)
            add("b1b", r.get("repo"), r, lambda t: t)
    for f in glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl")):   # (2026-12-07) B3, scenario A
        for line in open(f):
            r = json.loads(line)
            add("b3", r.get("repo"), r, lambda t: t)
    return m


def write():
    recs = _records()
    od = {}
    for x in recs:
        for t in x["order_dependent"]:
            od.setdefault(x["kind"], {}).setdefault(x["project"], {}).setdefault(x["pair"], []).append(t)
    json.dump(od, open(LIST, "w"), indent=1)
    miss = _missers()
    L = ["# Order-dependent failing tests", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/orderdep.py` (read-only; the tool "
         "and the scoring are not changed). A failing test of a breaking pair (B1: scenarios S and F; B1b: R) is "
         "**order-dependent** when it also fails with its test file run alone (plain pytest as in the plain run: no "
         "recorder, no xdist) at the parent (B1b: the fixed commit; B3: the instance's base with the reference tests), "
         "where the full plain run passed it. B3: scenario A's broken tests; session-level collection failures are left "
         "out. The reports keep their counts and add a second column with these tests excluded.", ""]
    by = {}
    for x in recs:
        k = (x["kind"], x["project"])
        b = by.setdefault(k, {"pairs": set(), "files": 0, "tests": 0, "od": 0})
        b["pairs"].add(x["pair"])
        b["files"] += 1
        b["tests"] += len(x["failing"])
        b["od"] += len(x["order_dependent"])
    L += ["| Set | Project | Breaking pairs checked | Files run alone | Failing entries | Order-dependent |", "|---|---|---|---|---|---|"]
    for (k, p), b in sorted(by.items()):
        L.append(f"| {k} | {p} | {len(b['pairs'])} | {b['files']} | {b['tests']} | {b['od']} |")
    L += ["", "## Every order-dependent test", "", "| Set | Project | Pair | Test | Missed by |", "|---|---|---|---|---|"]
    for x in recs:
        for t in x["order_dependent"]:
            tools = sorted(miss.get((x["kind"], x["project"], x["pair"]), {}).get(t, []))
            pair = x["pair"] if x["kind"] == "b3" else x["pair"][:12]
            L.append(f"| {x['kind']} | {x['project']} | {pair} | `{t}` | {', '.join(tools) or 'none'} |")
    other = [(x, t, v) for x in recs for t, v in x["alone"].items() if v in ("timeout alone", "not run alone", "error: no outcomes alone")]
    if other:
        L += ["", "Not decided (the file alone timed out, gave no outcomes, or the test was not run alone): " +
              "; ".join(f"{x['project']} {x['pair'][:12]} `{t}` ({v})" for x, t, v in other[:60]), ""]
    open(os.path.join(RES, "ORDER_DEPENDENT.md"), "w").write("\n".join(L) + "\n")
    print(LIST, sum(len(v) for p in od.values() for q in p.values() for v in q.values()), "order-dependent tests")


_OD = None


def excluded(kind, project, pair):
    """Order-dependent failing tests of a pair (empty until orderdep has checked it)."""
    global _OD
    if _OD is None:
        try:
            _OD = json.load(open(LIST))
        except (OSError, ValueError):
            _OD = {}
    return set((_OD.get(kind, {}).get(project, {}) or {}).get(pair, []))


def missed_wo(kind, project, pair, missed):
    """A tool's missed list with the pair's order-dependent tests left out."""
    ex = excluded(kind, project, pair)
    return [t for t in (missed or []) if t not in ex]


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "run" and a[1] == "b1":
        run_b1(a[2])
    elif a[0] == "run" and a[1] == "b1b":
        run_b1b(a[2])
    elif a[0] == "run" and a[1] == "b3":
        run_b3(a[2])
    elif a[0] == "redo" and a[1] == "b3":
        redo_b3(a[2])
    elif a[0] == "bisect":
        bisect(a[1], a[2], a[3])
    elif a[0] == "write":
        write()
    else:
        sys.exit(__doc__)
