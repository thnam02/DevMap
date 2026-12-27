"""Re-run NameRTS only (initial run and selection) on B1b instances where its run was interrupted at collection, with
the test files that fail to collect at the base version left out of its test list (option a: NAMERTS_EXCLUDE, applied
by namerts_driver.py to NameRTS's test-file list; NameRTS's own logic unchanged). The other tools' results stay.

  python research/v2/namerts_rerun.py run ID [ID ...]     # $PROVISO_WORK/b1b-<repo>/nrfix/<id>.json
  python research/v2/namerts_rerun.py all                 # every instance marked namerts did_not_run
  python research/v2/namerts_rerun.py write-rows [--force ID ...]   # re-runs into R.tools (rows already written: only --force ids)
  python research/v2/namerts_rerun.py relog ID=LOGFILE ...           # correct a record's log (RERUN_TOOL picks the records)

Checks before scoring (else the row stays "tool did not run"): NameRTS's pytest run executed tests (its log: not
interrupted, some passed/failed); its dynamic data (`use_critical`, collected while the tests run) names project files;
its static graph (`dep_dict`) is not empty."""
from __future__ import annotations

import collections
import glob
import json
import os
import re
import sys
import time
import nrlog   # (2026-12-12, user) stored logs may be gzip-compressed

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import rescore_v232 as RS  # noqa: E402


def parse_log(f):
    txt = nrlog.open(f, errors="replace").read()
    summ = re.findall(r"\n=+ ([^=\n]*? in [\d.]+s(?: \([^)]*\))?) =+", txt)
    if not summ:
        return None, txt
    return {"summary": summ[-1], "interrupted": bool(re.search(r"Interrupted: \d+ errors? during collection", txt)),
            "file": os.path.basename(f)}, txt


def run_log(tree, since):
    """The pytest log of the run started at `since`. (2026-11-30) A log file is named by its creation time
    (NameBDP_trees_<epoch>.log): only logs created during this run count, the first with a summary. The earlier
    rule (modified after since - 5 s) also took the previous instance's log, finished within those 5 s, since every
    instance runs in the same tree."""
    cands = []
    for f in nrlog.glob(os.path.join(PL.WORK, "nr-logs", "NameBDP_trees", "*.log")):
        m = re.search(r"_(\d+(?:\.\d+)?)\.log$", f)
        born = float(m.group(1)) if m else nrlog.getmtime(f)
        if born >= since - 1:
            cands.append((born, f))
    for _, f in sorted(cands):
        out, txt = parse_log(f)
        if out and tree in txt:
            return out
    return None


TOOL = os.environ.get("RERUN_TOOL", "namerts")   # namerts | ekstap
SUB = {"namerts": ("nrfix", "nr-cache-fix", "nrfix"), "ekstap": ("ekfix", "ek-cache-fix", "ekfix")}[TOOL]


def one(r, meta, envs):
    B = RS._b1b()
    import swe_probe as P
    repo = r["repo"]
    x = meta[r["id"]]
    B.configure(repo, envs[(repo, r["version"])])
    d = os.path.join(PL.WORK, "b1b", r["id"])
    cov, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
    universe = set(PL.universe_of(cov, PL.failing(base)))
    plain = {k: tt for k, (ok_, tt) in base.items()}
    truth = set(r["R"].get("failing") or [])
    excl = sorted(n for n, (ok_, _) in base.items() if "::" not in n and not ok_)
    res = {"id": r["id"], "repo": repo, "tool": TOOL,
           "option": f"a: failing-to-collect test files left out of {TOOL}'s test list", "excluded_files": excl}
    tree = os.path.join(PL.WORK, "trees", SUB[2])
    want = (cov.get("__base__") or {}).get("commit", "")
    fc = RS._fetch_commit(tree, P.repo_clone(repo), want) or RS._fixed_commit(tree, P.repo_clone(repo), x)
    if fc != want:
        res["error"] = f"fixed commit {fc[:10]} is not the map's {want[:10]}"
        return res
    cache = os.path.join(d, SUB[1])
    os.environ["NAMERTS_EXCLUDE"] = ",".join(excl)
    try:
        t0 = time.time()
        try:
            PL.nrinit(tree, cache) if TOOL == "namerts" else b1.ekstap("init", tree, cache)
            res["init_s"] = round(time.time() - t0, 1)
        except Exception as e:  # noqa: BLE001
            res["init_error"] = repr(e)[:300]
        lg = run_log(tree, t0)
        res["log"] = lg
        dep = PL.jload(os.path.join(cache, "dependencies.json"), {}) or {}
        res["static_files"] = len(dep.get("dep_dict") or {})
        ran = bool(lg and not lg["interrupted"] and re.search(r"\d+ (passed|failed)", lg["summary"]))
        res["ran"] = ran
        if TOOL == "namerts":
            # NameRTS's per-test runtime data: use_critical (names each test file used while it ran, with their files)
            uc = dep.get("use_critical") or {}
            proj = {f for v in uc.values() if isinstance(v, dict) for refs in v.values() for f, *_ in refs
                    if isinstance(f, str) and not f.startswith("/")}
            res["dynamic_field"], res["dynamic_project_files"] = "use_critical", len(proj)
            dyn_ok = bool(proj)
        else:
            # EkstaP (EkstaziP) keeps no per-test runtime record (its use_critical is empty by design, also where it
            # ran fine); its runtime data is dynamic_deps: the test files its run imported
            dd = dep.get("dynamic_deps") or {}
            tf = {t for v in dd.values() if isinstance(v, dict) for refs in v.values() for t, *_ in refs
                  if isinstance(t, str) and not t.startswith("/")}
            res["dynamic_field"], res["dynamic_project_files"] = "dynamic_deps (test files imported)", len(tf)
            dyn_ok = bool(tf)
        res["checks"] = {"run executed tests": ran, f"dynamic data ({res['dynamic_field']}) names project files": dyn_ok,
                         "static graph not empty": bool(res["static_files"])}
        if all(res["checks"].values()) and "init_error" not in res:
            B.reverse(tree, fc, B.source_part(x["patch"]))
            try:
                got = PL.namerts("select", tree, cache) if TOOL == "namerts" else b1.ekstap("select", tree, cache)
            finally:
                b1.to_parent(tree, fc)
            res["selection_raw"] = sorted(got)   # (2026-11-28) the tool's full selection (test files), before the cut
            sel = {n for n in universe if n.split("::", 1)[0] in set(got)}
            sc = b1.score({TOOL: sel}, {TOOL: {"files": len(set(got))}}, universe, plain, truth, {})[TOOL]
            res["score"] = {k: sc[k] for k in ("selected", "files", "time_share", "missed", "testr")}
            res["selected_files"] = len(set(got))
        else:
            res["status"] = "tool did not run (checks failed)"
    finally:
        os.environ.pop("NAMERTS_EXCLUDE", None)
    return res


def main():
    a = sys.argv[1:]
    B = RS._b1b()
    import swe_probe as P
    meta, envs = P.load_instances(), B.envs_ok()
    rows = B.rows()
    if a[0] == "write-rows":
        return write_rows(set(a[a.index("--force") + 1:]) if "--force" in a else set())
    if a[0] == "relog":
        return relog(a[1:])
    ids = a[1:] if a[0] == "run" else sorted(i for i, r in rows.items() if r.get("status") == "ok" and
                                              ((r.get("R") or {}).get("tools") or {}).get(TOOL, {}).get("did_not_run"))
    for i in ids:
        r = rows[i]
        B.configure(r["repo"], envs[(r["repo"], r["version"])])
        out = os.path.join(PL.WORK, SUB[0], f"{i}.json")
        if os.path.exists(out):
            continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        import sidegate   # waits here, between instances, while the memory guard pauses side lanes
        sidegate.gate(i)
        res = one(r, meta, envs)
        PL.jdump(res, out)
        old = (r["R"]["tools"].get(TOOL) or {})
        print(time.strftime("%H:%M:%S"), i, "excluded", len(res.get("excluded_files", [])), "| log:",
              (res.get("log") or {}).get("summary"), "| checks", res.get("checks"), "| selected",
              (res.get("score") or {}).get("selected"), "/", r.get("universe"), "missed",
              len((res.get("score") or {}).get("missed") or []), "of", len(r["R"].get("failing") or []),
              "| before: selected", old.get("selected"), "missed", len(old.get("missed") or []), flush=True)


def relog(pairs):
    """(2026-11-30) Correct the log of existing re-run records, no tool run: ID=LOGFILE names the run's own pytest log
    (in nr-logs/NameBDP_trees of the instance's repository). The record keeps the old entry under log_corrected; the
    'run executed tests' check is taken again from the right log."""
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    for p in pairs:
        i, fn = p.split("=", 1)
        d = os.path.join(PL.BASE_WORK, f"b1b-{i.rsplit('-', 1)[0]}")
        out = os.path.join(d, SUB[0], f"{i}.json")
        res = PL.jload(out)
        lg, _ = parse_log(os.path.join(d, "nr-logs", "NameBDP_trees", fn))
        if not res or not lg:
            print(i, "no record or no summary in", fn, flush=True)
            continue
        ran = bool(not lg["interrupted"] and re.search(r"\d+ (passed|failed)", lg["summary"]))
        res["log_corrected"] = {"was": res.get("log"), "at": now,
                                "why": "the first lookup took the previous instance's log (same tree, finished within "
                                       "its 5 s tolerance); this is the run's own log"}
        res["log"], res["ran"] = lg, ran
        res.setdefault("checks", {})["run executed tests"] = ran
        PL.jdump(res, out)
        print(i, "log ->", fn, lg["summary"], "| ran", ran, "| checks", res["checks"], flush=True)


def write_rows(force=frozenset()):
    """Both tools' re-runs into the rows; each row changed is first copied to superseded.jsonl, marked. Rows already
    written are skipped, except ids in force (a re-run record corrected since)."""
    B = RS._b1b()
    n, sup = collections.Counter(), []
    for path in sorted(glob.glob(os.path.join(B.OUT, "rows.w*.jsonl"))):
        rows = [json.loads(l) for l in open(path) if l.strip()]
        ch = False
        for k, r in enumerate(rows):
            t = ((r.get("R") or {}).get("tools") or {})
            res_by = {tool: PL.jload(os.path.join(PL.BASE_WORK, f"b1b-{r['repo']}", sub, f"{r['id']}.json"))
                      for tool, sub in (("namerts", "nrfix"), ("ekstap", "ekfix"))}
            res_by = {tool: v for tool, v in res_by.items()
                      if v and tool in t and (not t[tool].get("rerun") or r["id"] in force)}
            if not res_by:
                continue
            why = ("superseded 2026-11-30: " + " and ".join(res_by) + " re-run record corrected (its log)") \
                if r["id"] in force else ("superseded 2026-11-28: " + " and ".join(res_by) + " re-run with the test "
                                          "files that fail to collect at base left out of their test list")
            sup.append({"superseded": why, **json.loads(json.dumps(r))})
            for tool, res in res_by.items():
                old = t[tool]
                if res.get("score"):
                    t[tool] = {**res["score"], "rerun": {"option": res["option"], "excluded_files": res["excluded_files"],
                                                         "log": (res.get("log") or {}).get("summary"),
                                                         "dynamic_field": res.get("dynamic_field")}}
                    n[f"{tool} scored"] += 1
                else:
                    t[tool] = {**old, "did_not_run": "tool did not run (re-run checks failed: "
                               + ", ".join(k for k, v in (res.get("checks") or {}).items() if not v) + ")",
                               "rerun": {"option": res.get("option"), "excluded_files": res.get("excluded_files")}}
                    n[f"{tool} still did not run"] += 1
            ch = True
        if ch:
            open(path, "w").writelines(json.dumps(r) + "\n" for r in rows)
    if sup:
        open(os.path.join(B.OUT, "superseded.jsonl"), "a").writelines(json.dumps(r) + "\n" for r in sup)
    print(dict(n), "rows superseded:", len(sup))


if __name__ == "__main__":
    main()
