"""Re-run NameRTS only (initial run and selection) on B1b instances where its run was interrupted at collection, with
the test files that fail to collect at the base version left out of its test list (option a: NAMERTS_EXCLUDE, applied
by namerts_driver.py to NameRTS's test-file list; NameRTS's own logic unchanged). The other tools' results stay.

  python research/v2/namerts_rerun.py run ID [ID ...]     # $PROVISO_WORK/b1b-<repo>/nrfix/<id>.json
  python research/v2/namerts_rerun.py all                 # every instance marked namerts did_not_run
  python research/v2/namerts_rerun.py write-rows          # replace R.tools.namerts where the re-run passed the checks

Checks before scoring (else the row stays "tool did not run"): NameRTS's pytest run executed tests (its log: not
interrupted, some passed/failed); its dynamic data (`use_critical`, collected while the tests run) names project files;
its static graph (`dep_dict`) is not empty."""
from __future__ import annotations

import glob
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import rescore_v232 as RS  # noqa: E402


def run_log(tree, since):
    out = None
    for f in glob.glob(os.path.join(PL.WORK, "nr-logs", "NameBDP_trees", "*.log")):
        if os.path.getmtime(f) < since - 5:
            continue
        txt = open(f, errors="replace").read()
        if tree not in txt:
            continue
        summ = re.findall(r"\n=+ ([^=\n]*? in [\d.]+s(?: \([^)]*\))?) =+", txt)
        if summ:
            out = {"summary": summ[-1], "interrupted": bool(re.search(r"Interrupted: \d+ errors? during collection", txt)),
                   "file": os.path.basename(f)}
    return out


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
    res = {"id": r["id"], "repo": repo, "option": "a: failing-to-collect test files left out of NameRTS's test list",
           "excluded_files": excl}
    tree = os.path.join(PL.WORK, "trees", "nrfix")
    want = (cov.get("__base__") or {}).get("commit", "")
    fc = RS._fetch_commit(tree, P.repo_clone(repo), want) or RS._fixed_commit(tree, P.repo_clone(repo), x)
    if fc != want:
        res["error"] = f"fixed commit {fc[:10]} is not the map's {want[:10]}"
        return res
    cache = os.path.join(d, "nr-cache-fix")
    os.environ["NAMERTS_EXCLUDE"] = ",".join(excl)
    try:
        t0 = time.time()
        try:
            PL.nrinit(tree, cache)
            res["init_s"] = round(time.time() - t0, 1)
        except Exception as e:  # noqa: BLE001
            res["init_error"] = repr(e)[:300]
        lg = run_log(tree, t0)
        res["log"] = lg
        dep = PL.jload(os.path.join(cache, "dependencies.json"), {}) or {}
        uc = dep.get("use_critical") or {}
        proj = {f for v in uc.values() if isinstance(v, dict) for refs in v.values() for f, *_ in refs
                if isinstance(f, str) and not f.startswith("/")}
        res["dynamic_project_files"] = len(proj)
        res["static_files"] = len(dep.get("dep_dict") or {})
        ran = bool(lg and not lg["interrupted"] and re.search(r"\d+ (passed|failed)", lg["summary"]))
        res["ran"] = ran
        res["checks"] = {"run executed tests": ran, "dynamic data names project files": bool(proj),
                         "static graph not empty": bool(res["static_files"])}
        if all(res["checks"].values()) and "init_error" not in res:
            B.reverse(tree, fc, B.source_part(x["patch"]))
            try:
                got = PL.namerts("select", tree, cache)
            finally:
                b1.to_parent(tree, fc)
            sel = {n for n in universe if n.split("::", 1)[0] in set(got)}
            sc = b1.score({"namerts": sel}, {"namerts": {"files": len(set(got))}}, universe, plain, truth, {})["namerts"]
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
        return write_rows()
    ids = a[1:] if a[0] == "run" else sorted(i for i, r in rows.items() if r.get("status") == "ok" and
                                              ((r.get("R") or {}).get("tools") or {}).get("namerts", {}).get("did_not_run"))
    for i in ids:
        r = rows[i]
        B.configure(r["repo"], envs[(r["repo"], r["version"])])
        out = os.path.join(PL.WORK, "nrfix", f"{i}.json")
        if os.path.exists(out):
            continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        res = one(r, meta, envs)
        PL.jdump(res, out)
        old = (r["R"]["tools"].get("namerts") or {})
        print(time.strftime("%H:%M:%S"), i, "excluded", len(res.get("excluded_files", [])), "| log:",
              (res.get("log") or {}).get("summary"), "| checks", res.get("checks"), "| selected",
              (res.get("score") or {}).get("selected"), "/", r.get("universe"), "missed",
              len((res.get("score") or {}).get("missed") or []), "of", len(r["R"].get("failing") or []),
              "| before: selected", old.get("selected"), "missed", len(old.get("missed") or []), flush=True)


def write_rows():
    B = RS._b1b()
    import swe_probe as P
    n = 0
    for path in sorted(glob.glob(os.path.join(B.OUT, "rows.w*.jsonl"))):
        rows = [json.loads(l) for l in open(path) if l.strip()]
        ch = False
        for r in rows:
            f = os.path.join(PL.BASE_WORK, f"b1b-{r['repo']}", "nrfix", f"{r['id']}.json")
            res = PL.jload(f)
            t = ((r.get("R") or {}).get("tools") or {})
            if not res or "namerts" not in t:
                continue
            t["namerts_original"] = t["namerts"]
            if res.get("score"):
                t["namerts"] = {**res["score"], "rerun": {"option": res["option"], "excluded_files": res["excluded_files"],
                                                          "log": (res.get("log") or {}).get("summary")}}
            else:
                t["namerts"] = {**t["namerts_original"], "did_not_run": "tool did not run (re-run checks failed: "
                                + ", ".join(k for k, v in (res.get("checks") or {}).items() if not v) + ")",
                                "rerun": {"option": res.get("option"), "excluded_files": res.get("excluded_files")}}
            ch = True
            n += 1
        if ch:
            open(path, "w").writelines(json.dumps(r) + "\n" for r in rows)
    print("rows updated:", n)


if __name__ == "__main__":
    main()
