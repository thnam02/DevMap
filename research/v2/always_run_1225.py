"""always_run_1225.py (user, 23 Dec ~19:05Z; run 25 Dec; PLAN.md section 17): what ValueRTS's "always-run for other
reasons" tests are in loguru, pylint and datasette, with counts, time shares and the three largest groups by time.
Exploratory. Stored data only (maps, selections, plain-run outcomes, the projects' git objects read with git show);
no test runs, no row changed.

Data, as item 4 of 23 Dec (NIGHT_WATCH_1221.md 2026-12-23T19:03Z; scratchpad analyse.py): every row of
results/b1/<p>/rerun-v2.6.0/rows.jsonl with status ok, scenarios S and F whose proviso entry has "selected" and no
timeout; the row's map (rerun.map); the v2.6.0 selection (selections_rerun side file, key "v2.6.0"; None = full suite);
the plain run's base_outcomes.json beside the map ({test: [passed, base_s]}); universe_s of the row.

Kinds (PLAN.md 17), each test one kind, first match:
  own       map entry not "unrecorded", its own always flag set. Sub-kind from the test file at the row's parent
            commit (static, "likely"): subprocess (file has subprocess / Popen / sys.executable / os.system),
            process/fork (multiprocessing / Process( / os.fork / ProcessPool); if the test file shows neither, the same
            read of the conftest.py files above it (added after the first run; recorded in the md), else "reason not
            established".
  fixture   map entry not "unrecorded", own flag not set, one of its fx keys an always key of __fixtures__.
  -- the column of item 4 is own + fixture --
  nomap-param   in the universe and the selection, no map entry, id has "[...]" and the same file::function has map
                entries with other parameters (parametrised ids that differ between runs)
  nomap-gen     no map entry, no map entry of the same file::function (generated at collection / not seen at record)
Time: base durations of selected tests that passed in the plain run, over universe_s; a full-suite selection counts 0
(item 4's rule). Per scenario, then mean / median over scenarios. Groups: file::function (parameters dropped).
Also beside: tests in every non-full v2.6.0 selection of the project.

  always_run_1225.py OUTDIR [PROJECT ...]   -> OUTDIR/always_run_1225.json and OUTDIR/ALWAYS_RUN_1225.md
"""
import collections
import json
import os
import re
import statistics as st
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
PROJ = ["loguru", "pylint", "datasette"]
ITEM4 = {"loguru": (8.436, 11.546), "pylint": (6.722, 7.885), "datasette": (6.882, 7.605)}   # 23 Dec, mean/median %
SUBP = re.compile(r"\bsubprocess\b|\bPopen\b|sys\.executable|os\.system\(|\bpexpect\b")
PROC = re.compile(r"\bmultiprocessing\b|\bProcess\(|os\.fork\(|ProcessPool|\bconcurrent\.futures\b|\bjoblib\b")


def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def base_outcomes(mp):
    d = os.path.dirname(os.path.join(W, mp))
    for _ in range(3):
        p = os.path.join(d, "base_outcomes.json")
        if os.path.exists(p):
            return json.load(open(p))
        d = os.path.dirname(d)
    return {}


def func_of(n):
    return n.split("[", 1)[0]


_SRC = {}


def _show(proj, commit, f):
    p = subprocess.run(["git", "-C", os.path.join(W, proj, "src"), "show", f"{commit}:{f}"], capture_output=True,
                       text=True)
    return p.stdout if p.returncode == 0 else None


def src_kind(proj, commit, f):
    """the test file first; if it shows no process use, the conftest.py files above it (fixtures it may use)"""
    k = (proj, commit, f)
    if k not in _SRC:
        t = _show(proj, commit, f)
        parts = f.split("/")[:-1]
        confs = [c for c in ("/".join(parts[:i] + ["conftest.py"]) for i in range(len(parts), -1, -1))]
        if t is None:
            _SRC[k] = "test file not readable"
        elif SUBP.search(t):
            _SRC[k] = "subprocess (likely: the test file starts processes)"
        elif PROC.search(t):
            _SRC[k] = "process/fork (likely: the test file uses multiprocessing or fork)"
        else:
            _SRC[k] = "reason not established (no subprocess/process use in the test file or its conftest.py)"
            for c in confs:
                ct = _show(proj, commit, c)
                if ct and SUBP.search(ct):
                    _SRC[k] = "subprocess (likely: a conftest.py fixture above the test file starts processes)"
                    break
                if ct and PROC.search(ct):
                    _SRC[k] = "process/fork (likely: a conftest.py above the test file uses multiprocessing or fork)"
                    break
    return _SRC[k]


def mm(v):
    return (round(100 * st.mean(v), 3), round(100 * st.median(v), 3)) if v else (None, None)


def project(proj):
    rows = [r for r in jl(os.path.join(R, "b1", proj, "rerun-v2.6.0", "rows.jsonl")) if r.get("status") == "ok"]
    per = []                                  # per scenario: {kind: share}, {group: share}
    tests = collections.defaultdict(dict)     # kind -> test -> scenarios in a selection
    gtime = collections.defaultdict(lambda: collections.defaultdict(float))   # kind -> group -> summed share
    fxkeys = collections.Counter()
    sels = []
    for r in rows:
        mp = (r.get("rerun") or {}).get("map")
        if not mp or not os.path.exists(os.path.join(W, mp)):
            continue
        m = json.load(open(os.path.join(W, mp)))
        fxa = {k for k, v in (m.get("__fixtures__") or {}).items() if v.get("always")}
        mfun = collections.defaultdict(set)
        for n in m:
            if not n.startswith("__"):
                mfun[func_of(n)].add(n)
        bo = base_outcomes(mp)
        tot = r.get("universe_s") or 0
        for sc in ("S", "F"):
            x = r.get(sc) or {}
            e = (x.get("tools") or {}).get("proviso")
            if not isinstance(e, dict) or "selected" not in e or x.get("timeout"):
                continue
            ref = (x.get("selections_rerun") or {}).get("file")
            if not ref or not tot:
                continue
            sel = json.load(open(os.path.join(W, ref))).get("v2.6.0", "missing")
            if sel == "missing":
                continue
            share = collections.Counter()
            if sel is None:
                per.append({"full": True, "share": share})
                continue
            S = set(sel)
            sels.append(S)
            for n in S:
                v = m.get(n)
                if isinstance(v, dict) and v.get("unrecorded"):
                    continue
                if isinstance(v, dict):
                    if v.get("always"):
                        kind = "own: " + src_kind(proj, r["parent"], n.split("::", 1)[0])
                    else:
                        hit = [k for k in (v.get("fx") or ()) if k in fxa]
                        if not hit:
                            continue
                        kind = "fixture"
                        for k in hit:
                            fxkeys[k] += 1
                elif n in bo:
                    if "[" in n and mfun.get(func_of(n)):
                        kind = "nomap-param"
                    elif not mfun.get(func_of(n)):
                        kind = "nomap-gen"
                    else:
                        kind = "nomap-other"
                else:
                    continue
                t = bo.get(n)
                s = (t[1] or 0) / tot if t and t[0] else 0.0
                share[kind] += s
                tests[kind][n] = tests[kind].get(n, 0) + 1
                gtime[kind][func_of(n)] += s
            per.append({"full": False, "share": share})
    n = len(per)
    kinds = sorted(tests)
    col = [sum(v for k, v in p["share"].items() if k.startswith("own") or k == "fixture") for p in per]
    every = set.intersection(*sels) if sels else set()
    out = {"scenarios": n, "full_suite_scenarios": sum(p["full"] for p in per), "column_mean_median": mm(col),
           "item4_23dec": ITEM4.get(proj), "kinds": {}, "fixture_keys": fxkeys.most_common(10),
           "in_every_selection": {"n": len(every), "tests": sorted(every)[:40]}}
    for k in kinds:
        out["kinds"][k] = {"distinct_tests": len(tests[k]), "share_mean_median": mm([p["share"].get(k, 0.0) for p in per]),
                           "top3_groups": [(g, round(100 * t / n, 3)) for g, t in
                                           sorted(gtime[k].items(), key=lambda z: -z[1])[:3]],
                           "groups": len(gtime[k])}
    allg = collections.defaultdict(float)
    for k in kinds:
        if k.startswith("own") or k == "fixture":
            for g, t in gtime[k].items():
                allg[g] += t
    out["column_top3_groups"] = [(g, round(100 * t / n, 3)) for g, t in sorted(allg.items(), key=lambda z: -z[1])[:3]]
    return out


def write(res, path):
    L = ["# ValueRTS's \"always-run for other reasons\" tests: loguru, pylint, datasette", "",
         "**Exploratory (PLAN.md section 17; user, 23 Dec).** Stored data only: no test runs, no row changed. Scoring "
         "rule (visible rule main, original beside) does not apply: this file reports selected tests and test time, "
         "not completeness.", "",
         f"Written {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} by `research/v2/always_run_1225.py`. Rows: "
         "results/b1/<project>/rerun-v2.6.0/rows.jsonl (Track E, v2.6.0), scenarios S and F with a selection; the "
         "row's map; the v2.6.0 selection; the plain run's base durations. Share = summed base seconds of selected "
         "tests that passed in the plain run over the row's universe_s (a full-suite selection counts 0, as item 4 of "
         "23 Dec), mean / median over scenarios.", "",
         "Kinds: **own** = the test's own map entry is marked always (the recorder marks it when the test started a "
         "subprocess running project code or whose arguments it could not read, launched a process, forked, or a "
         "worker record could not be merged; the map does not store which, so the sub-kind is read from the test file "
         "at the parent commit and is *likely*, not established); **fixture** = one of its fixtures is marked always; "
         "own + fixture = item 4's column. Beside the column, also always run because the map does not know them: "
         "**nomap-param** (no entry, a parametrised id whose function has entries with other parameters: ids that "
         "differ between runs), **nomap-gen** (no entry for the function at all: generated at collection or not seen "
         "at record), **nomap-other**. The sub-kind is read per commit, so a test whose file changed between commits "
         "can appear under two sub-kinds (its distinct count in each). **Deviation from PLAN.md 17, recorded:** PLAN.md 17 "
         "reads the test file only; the conftest.py files above it were added after the first run (in /dev/shm, "
         "before this file) showed datasette tests in tests/test_cli_serve_server.py whose file shows no process use "
         "at some commits while their server fixture lives in a conftest.py.", ""]
    for p, x in res.items():
        L += [f"## {p}", "",
              f"{x['scenarios']} scenarios ({x['full_suite_scenarios']} full-suite). Column (own + fixture): mean / "
              f"median {x['column_mean_median'][0]}% / {x['column_mean_median'][1]}% of suite time (item 4, 23 Dec: "
              f"{x['item4_23dec'][0]}% / {x['item4_23dec'][1]}%).", "",
              "| kind | distinct tests | share mean / median % | groups | three largest groups (mean share %) |",
              "|---|---|---|---|---|"]
        for k, v in x["kinds"].items():
            t3 = "; ".join(f"`{g}` {s}" for g, s in v["top3_groups"])
            L.append(f"| {k} | {v['distinct_tests']} | {v['share_mean_median'][0]} / {v['share_mean_median'][1]} | "
                     f"{v['groups']} | {t3} |")
        L += ["", "Three largest groups of the column: " + "; ".join(f"`{g}` {s}%" for g, s in x["column_top3_groups"]) + ".",
              ""]
        if x["fixture_keys"]:
            L += ["Always-marked fixture keys met (scenario-test count): " +
                  "; ".join(f"`{k}` {c}" for k, c in x["fixture_keys"]) + ".", ""]
        L += [f"Tests in every non-full selection of the project: {x['in_every_selection']['n']}.", ""]
    open(path, "w").write("\n".join(L) + "\n")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = {}
    for p in sys.argv[2:] or PROJ:
        t0 = time.time()
        res[p] = project(p)
        print(p, round(time.time() - t0), "s", json.dumps({k: v for k, v in res[p].items() if k != "in_every_selection"}),
              flush=True)
    json.dump(res, open(os.path.join(out, "always_run_1225.json"), "w"), indent=1)
    write(res, os.path.join(out, "ALWAYS_RUN_1225.md"))


if __name__ == "__main__":
    main()
