"""(2026-12-06, user) Audit of every stored row of B1, B1b and held-out: did NameRTS's, EkstaP's and testmon's set-up
run to the end, or was it cut short (e.g. killed for memory)? Read-only: nothing is run, no row is changed.

NameRTS, EkstaP: the set-up's own log (WORK/nr-logs/NameBDP_trees/NameBDP_trees_<epoch>.log). The log of a row is the
last set-up log of its worker's tree (b1-nr-w<i> / b1-ek-w<i>, i = the rows file's worker) created before the pair's
cache directory (nr-cache / ek-cache) was last written, and no earlier than the row's own set-up time before it. A
set-up log is complete when every `xargs -a tests_to_run.txt pytest` run in it ends with a pytest summary line and no
pytest-xdist worker crashed. B1b rows rescored by namerts_rerun.py (option a) take the rerun's own log.
testmon: the harness keeps no log of its recording run unless it recorded nothing, so the pair's database
(<pair>/testmondata) is checked instead: tests recorded against the tests with an outcome in the plain run at the
parent (base_outcomes.json). A recording cut short records a fraction; below 95% is listed.
  python tool_setup_audit.py   -> results/tool_setup_audit.json, results/TOOL_SETUP_AUDIT.md
"""
import glob
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
import nrlog   # (2026-12-12, user) stored logs may be gzip-compressed

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
PAT = (r"bash -c 'xargs -a tests_to_run.txt pytest|Subprocess finished with return code|"
       r" in [0-9.]+s( \([^)]*\))?|node down|crashed worker|terminated by signal [0-9]+|"
       r"Interrupted: [0-9]+ errors? during collection|^[A-Za-z_.]*(Error|Exception): ")
ERRLINE = re.compile(r"^[A-Za-z_.]*(Error|Exception): ")
SUMMARY = re.compile(r"^=+ [^=]*? in [0-9.]+s( \([^)]*\))? =+$")
ANSI = re.compile("\x1b\\[[0-9;]*m")   # a project's --color=yes (dask) colours the summary line
TM_MIN = 0.95


def born(f):
    m = re.search(r"_(\d+(?:\.\d+)?)\.log$", f)
    return float(m.group(1)) if m else nrlog.getmtime(f)


def sets():
    """(set, project, worker, row, WORK, pair dir, scenario keys) for every stored ok row."""
    for f in sorted(glob.glob(os.path.join(RES, "b1", "*", "rows.w*.jsonl"))):
        p, w = f.split(os.sep)[-2], re.search(r"rows\.w(\d+)", f).group(1)
        for l in open(f):
            if l.strip():
                r = json.loads(l)
                if r.get("status") == "ok":
                    yield "B1", p, w, r, os.path.join(W, p), os.path.join(W, p, "b1", r["id"][:12]), ("S", "F")
    for f in sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))):
        w = re.search(r"rows\.w(\d+)", f).group(1)
        for l in open(f):
            if l.strip():
                r = json.loads(l)
                if r.get("status") == "ok":
                    wk = os.path.join(W, f"b1b-{r['repo']}")
                    yield "B1b", r["repo"], w, r, wk, os.path.join(wk, "b1b", r["id"]), ("R",)
    for f in sorted(glob.glob(os.path.join(RES, "heldout", "b1", "*", "rows.w*.jsonl"))):
        p, w = f.split(os.sep)[-2], re.search(r"rows\.w(\d+)", f).group(1)
        for l in open(f):
            if l.strip():
                r = json.loads(l)
                if r.get("status") == "ok":
                    yield "held-out", p, w, r, os.path.join(W, p), os.path.join(W, p, "b1", r["id"][:12]), ("S", "F")


_logs = {}


def logs_of(work):
    if work not in _logs:
        _logs[work] = sorted((born(f), f) for f in nrlog.glob(os.path.join(work, "nr-logs", "NameBDP_trees", "*.log")))
    return _logs[work]


def scan(f, tree=None):
    """The set-up log's pytest runs: [{"line", "rc", "summary", "crash", "tree"}] (one per xargs run), or None if it
    has none (in a tree whose name matches the regex `tree`, when given)."""
    out = subprocess.run(nrlog.grep_argv(["-nE", PAT], f), capture_output=True, text=True, errors="replace").stdout
    runs, cur = [], None
    for line in out.splitlines():
        n, _, txt = line.partition(":")
        txt = ANSI.sub("", txt)
        if "bash -c 'xargs -a tests_to_run.txt pytest" in txt:
            m = re.search(r"/trees/([^/ ]+) && conda run", txt)
            if tree and not (m and re.fullmatch(tree, m.group(1))):
                cur = None   # another tree's run: its lines are not ours
                continue
            cur = {"line": int(n), "rc": None, "summary": None, "crash": None, "collect_stop": False,
                   "tree": m.group(1) if m else None}
            runs.append(cur)
        elif cur is not None:
            if "Subprocess finished with return code" in txt and cur["rc"] is None:
                m = re.search(r"return code: (-?\d+)", txt)
                cur["rc"] = int(m.group(1)) if m else None
            elif SUMMARY.match(txt.strip()) and cur["summary"] is None:
                cur["summary"] = txt.strip().strip("=").strip()[:120]
            elif re.search(r"node down|crashed worker|terminated by signal", txt) and cur["crash"] is None:
                cur["crash"] = txt.strip()[-120:]
            elif "during collection" in txt:
                cur["collect_stop"] = True
            elif ERRLINE.match(txt.strip()) and not cur["summary"]:
                cur["error"] = txt.strip()[:160]   # the last error before any summary: why a run ended without one
    return runs or None


def verdict(runs):
    if not runs:
        return "no pytest run in the log"
    bad = [r for r in runs if not r["summary"] or r["crash"]]
    if not bad:
        return "complete"
    b = bad[0]
    return ("cut short: " + (f"pytest-xdist: {b['crash']}" if b["crash"] else "no pytest summary after its pytest run")
            + f" (log line {b['line']}, return code {b['rc']}"
            + (f"; last error: `{b['error']}`" if b.get("error") else "") + ")")


def nr_ek(st, p, w, r, work, d, scs, tool):
    short = {"namerts": "nr", "ekstap": "ek"}[tool]
    es = [((r.get(sc) or {}).get("tools") or {}).get(tool) for sc in scs]
    es = [e for e in es if e is not None]
    if not es:
        return {"status": "tool not run on this row"}
    if any(e.get("did_not_run") for e in es):
        return {"status": "already did not run", "why": next(e["did_not_run"] for e in es if e.get("did_not_run"))[:160]}
    if all("error" in e for e in es):
        return {"status": "error (no result)", "why": str(es[0].get("error"))[:160]}
    rr = next((e.get("rerun") for e in es if isinstance(e.get("rerun"), dict)), None)
    if rr:   # B1b option-a rerun: its own log
        rec = os.path.join(work, f"{short}fix", f"{r['id']}.json")
        lg = (json.load(open(rec)).get("log") or {}) if os.path.exists(rec) else {}
        f = os.path.join(work, "nr-logs", "NameBDP_trees", lg.get("file", "")) if lg.get("file") else None
        if f and nrlog.exists(f):
            runs = scan(f)
            return {"status": verdict(runs), "log": os.path.basename(f), "source": "rerun (option a)", "runs": runs}
        return {"status": "log not found", "source": "rerun (option a)", "why": f"record {rec}: {lg}"}
    cache = os.path.join(d, f"{short}-cache")
    if not os.path.isdir(cache):
        return {"status": "log not found", "why": f"no {short}-cache in the pair directory"}
    hi = os.path.getmtime(cache) + 5
    init_s = r.get(f"{tool}_init_s") or 0
    lo = hi - max(init_s, 900) - 1800
    # the worker's own tree first; then any worker's tree (B1b: the rows file's worker need not be the tree's) or the
    # backfill tree (sqlglot's EkstaP ran later in b1-ekbf)
    for tree, how in ((f"b1-{short}-w{w}", "set-up log by time, the worker's tree"),
                      (f"b1-{short}-w\\d+|b1-{short}bf\\w*", "set-up log by time, another tree")):
        for b, f in reversed(logs_of(work)):
            if b > hi:
                continue
            if b < lo:
                break
            runs = scan(f, tree)
            if runs:
                return {"status": verdict(runs), "log": os.path.basename(f), "source": how, "runs": runs}
    return {"status": "log not found", "why": f"no set-up log of b1-{short}-w* created in the 30 min before the "
                                               f"row's set-up and its cache ({time.strftime('%F %T', time.gmtime(hi))}Z)"}


def tm(st, p, w, r, work, d, scs):
    es = [((r.get(sc) or {}).get("tools") or {}).get("testmon") for sc in scs]
    es = [e for e in es if e is not None]
    if not es:
        return {"status": "tool not run on this row"}
    if all("error" in e for e in es):
        return {"status": "error (no result)", "why": str(es[0].get("error"))[:160]}
    db = os.path.join(d, "testmondata")
    base = os.path.join(d, "base_outcomes.json")
    if not (os.path.exists(db) and os.path.exists(base)):
        return {"status": "database not found"}
    try:
        c = sqlite3.connect(f"file:{db}?mode=ro&immutable=1", uri=True)
        names = {x for (x,) in c.execute("select distinct test_name from test_execution")}
        c.close()
    except sqlite3.Error as e:
        return {"status": "database unreadable", "why": repr(e)[:160]}
    plain = [k for k in json.load(open(base)) if "::" in k]
    n = len(names)
    ratio = n / len(plain) if plain else None
    # a recording cut short loses the files after the point where it stopped (pytest runs them in path order), so
    # its last test file has nothing recorded; a naming or recording difference leaves gaps elsewhere
    pf = sorted({k.split("::")[0] for k in plain})
    rf = {x.split("::")[0] for x in names}
    missing = [f for f in pf if f not in rf]
    out = {"recorded": n, "plain": len(plain), "ratio": None if ratio is None else round(ratio, 4),
           "files_without_record": len(missing), "files": len(pf), "last_file_recorded": bool(pf) and pf[-1] in rf,
           "missing_sample": missing[:5]}
    if missing and pf.index(missing[0]) + len(missing) == len(pf):   # every file from one point on: where it stopped
        out["stops_after"] = pf[pf.index(missing[0]) - 1] if pf.index(missing[0]) else None
    if any("as_is" in e for e in es) and st == "B1b" and p == "pytest-dev__pytest":
        out["note"] = "row rescored from a re-recorded database (testmon_pytest_rerecord.py); this is the original"
    if ratio is not None and ratio >= TM_MIN:
        out["status"] = "complete"
    elif out["last_file_recorded"]:
        out["status"] = "fewer than 95%, but its last test file is recorded: not cut short"
    else:
        out["status"] = "recorded fewer than 95% and not its last test file: cut short"
    return out


def main():
    res = []
    t0 = time.time()
    only = os.environ.get("AUDIT_ONLY")   # a trial on one project; the result file is then not written
    for st, p, w, r, work, d, scs in sets():
        if only and p != only:
            continue
        rec ={"set": st, "project": p, "worker": w, "id": r["id"], "rank": r.get("rank")}
        for tool in ("namerts", "ekstap"):
            rec[tool] = nr_ek(st, p, w, r, work, d, scs, tool)
        rec["testmon"] = tm(st, p, w, r, work, d, scs)
        res.append(rec)
        print(f"{time.time() - t0:7.0f}s {st} {p} {r['id'][:12]}", {t: rec[t]["status"][:40] for t in ("namerts", "ekstap", "testmon")},
              flush=True)
    # A log matched to two rows means the time match fails for that tree (sqlglot's EkstaP backfill ran in one tree,
    # b1-ekbf, in its own order). Then every set-up log of that tree is checked instead: if there are at least as many
    # as rows and all are complete, each row's set-up is complete whichever log is its own.
    used = {}
    for x in res:
        for t in ("namerts", "ekstap"):
            if x[t].get("log"):
                used.setdefault((x["set"], x["project"], t, x[t]["log"]), []).append(x)
    for st, p, t in {(k[0], k[1], k[2]) for k, v in used.items() if len(v) > 1}:
        xs = [x for x in res if x["set"] == st and x["project"] == p and x[t].get("source", "").endswith("another tree")]
        trees = {r_["tree"] for x in xs for r_ in (x[t].get("runs") or []) if r_.get("tree")}
        work = os.path.join(W, p) if st != "B1b" else os.path.join(W, f"b1b-{p}")
        allruns = [(f, scan(f, "|".join(re.escape(tr) for tr in trees))) for _, f in logs_of(work)] if trees else []
        allruns = [(f, rs) for f, rs in allruns if rs]
        ok = sum(1 for f, rs in allruns if verdict(rs) == "complete")
        for x in xs:
            if allruns and ok == len(allruns) >= len(xs):
                x[t] = {"status": "complete", "source": f"every set-up log of {', '.join(sorted(trees))} is complete "
                                                       f"({ok} logs for {len(xs)} rows; matched by count, not by time)"}
            else:
                x[t] = {"status": "log not found", "why": f"time match ambiguous in {', '.join(sorted(trees))}; "
                                                          f"{ok} of {len(allruns)} of its set-up logs complete"}
        print(st, p, t, "duplicate time matches: tree check", ok, "of", len(allruns), "complete for", len(xs), "rows",
              flush=True)
    out = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows": res}
    if only:
        return
    json.dump(out, open(os.path.join(RES, "tool_setup_audit.json.tmp"), "w"), indent=1)
    os.replace(os.path.join(RES, "tool_setup_audit.json.tmp"), os.path.join(RES, "tool_setup_audit.json"))


def report():
    d = json.load(open(os.path.join(RES, "tool_setup_audit.json")))
    rows = d["rows"]
    L = ["# Tool set-up audit: NameRTS, EkstaP and testmon (user, 2026-12-06)", "",
         f"Generated by `research/v2/tool_setup_audit.py` (read-only) at {d['written']}, over every stored ok row of B1, "
         "B1b and held-out at that time (B1 sqlalchemy and xarray and the held-out lane are still running; their later "
         "rows are not in it).", "",
         "**Question.** Did each tool's set-up run to the end? A set-up cut short (e.g. killed for memory) gives a "
         "truncated dependency map, and that row's result for that tool is invalid until rerun.", "",
         "**Method.**",
         "- **NameRTS, EkstaP:** the set-up's own log. A row's log is the last set-up log of its worker's tree "
         "(`b1-nr-w<i>`, `b1-ek-w<i>`) created before the pair's cache directory was written. It is complete when "
         "every `xargs -a tests_to_run.txt pytest` run in it ends with a pytest summary and no pytest-xdist worker "
         "crashed. B1b rows rescored by the option-a rerun take that rerun's own log.",
         "- **testmon:** the harness keeps no log of testmon's recording run (only when it records nothing), so this "
         "cannot be answered from a log. Instead, the pair's testmon database is checked against the tests with an "
         "outcome in the plain run at the parent. A recording cut short loses every file after the point where it "
         "stopped (pytest runs files in path order), so its last test file has nothing recorded: such a database "
         "under 95% counts as cut short. Under 95% with the last file recorded is listed separately, not invalid.",
         "- **Which tree:** a row's worker tree first; then any worker's tree (B1b: a rows file's worker need not be "
         "the tree's) or the backfill tree (`b1-ekbf`: sqlglot's EkstaP ran there later). A log matched to two rows "
         "would show in the matching check below.",
         "- The kernel log is kept only since the last boot (2026-12-05 17:29Z), so it cannot name the cause for "
         "earlier rows; the logs above can.", ""]
    keyset = []
    for x in rows:
        k = (x["set"], x["project"])
        if k not in keyset:
            keyset.append(k)
    L += ["## Summary", "",
          "| Set | Project | Rows | NameRTS: complete / cut short / no log / already did not run | "
          "EkstaP: complete / cut short / no log / already did not run | "
          "testmon: complete / under 95% not cut short / cut short / no database |",
          "|---|---|---|---|---|---|"]
    tot = {}
    for st, p in keyset:
        xs = [x for x in rows if x["set"] == st and x["project"] == p]

        def cnt(tool):
            s = [x[tool]["status"] for x in xs]
            c = (sum(v == "complete" for v in s), sum(v.startswith("cut short") or v == "no pytest run in the log" for v in s),
                 sum(v == "log not found" for v in s), sum(v == "already did not run" for v in s))
            for i, v in enumerate(c):
                tot[(tool, i)] = tot.get((tool, i), 0) + v
            return " / ".join(map(str, c))
        s = [x["testmon"]["status"] for x in xs]
        tc = (sum(v == "complete" for v in s), sum(v.startswith("fewer than 95%") for v in s),
              sum(v.endswith("cut short") and v.startswith("recorded") for v in s),
              sum(v in ("database not found", "database unreadable") for v in s))
        for i, v in enumerate(tc):
            tot[("testmon", i)] = tot.get(("testmon", i), 0) + v
        L.append(f"| {st} | {p} | {len(xs)} | {cnt('namerts')} | {cnt('ekstap')} | {' / '.join(map(str, tc))} |")
    L.append(f"| **all** | | {len(rows)} | " + " | ".join(" / ".join(str(tot.get((t, i), 0)) for i in range(4))
                                                   for t in ("namerts", "ekstap", "testmon")) + " |")
    bad = [(x, t) for x in rows for t in ("namerts", "ekstap")
           if x[t]["status"].startswith("cut short") or x[t]["status"] == "no pytest run in the log"]
    L += ["", "## Set-ups cut short: these rows' results for that tool are invalid until rerun", ""]
    if bad:
        L += ["| Set | Project | Pair | Tool | Log | What the log shows |", "|---|---|---|---|---|---|"]
        for x, t in bad:
            L.append(f"| {x['set']} | {x['project']} | {x['id'][:24]} | {t} | `{x[t].get('log')}` | {x[t]['status']} |")
    else:
        L.append("None: every NameRTS and EkstaP set-up log matched to a stored row ends its pytest run with a summary.")
    used = {}
    for x in rows:
        for t in ("namerts", "ekstap"):
            if x[t].get("log"):
                used.setdefault((x["set"], x["project"], x[t]["log"]), []).append(f"{x['id'][:12]} {t}")
    dup = {k: v for k, v in used.items() if len(v) > 1}
    L += ["", "## Check of the matching: a set-up log matched to more than one row", ""]
    L += ([f"- {k[0]} {k[1]} `{k[2]}`: {', '.join(v)}" for k, v in dup.items()] or
          [f"None: each of the {len(used)} matched logs belongs to one row and one tool."])
    nolog = [(x, t) for x in rows for t in ("namerts", "ekstap") if x[t]["status"] == "log not found"]
    L += ["", "## Rows whose set-up log was not found (not judged)", ""]
    L += ([f"- {x['set']} {x['project']} {x['id'][:24]} {t}: {x[t].get('why', '')}" for x, t in nolog] or ["None."])
    tmb = [x for x in rows if x["testmon"]["status"].startswith("recorded") or x["testmon"]["status"].startswith("database")]
    L += ["", "## testmon recordings cut short, or databases missing: invalid until rerun", ""]
    if tmb:
        L += ["| Set | Project | Pair | Recorded | Plain run | Share | Files without a record | Recording stops after |",
              "|---|---|---|---|---|---|---|---|"]
        for x in tmb:
            m = x["testmon"]
            share = "—" if m.get("ratio") is None else "%.1f%%" % (100 * m["ratio"])
            L.append(f"| {x['set']} | {x['project']} | {x['id'][:24]} | {m.get('recorded', '—')} | {m.get('plain', '—')} | "
                     f"{share} | {m.get('files_without_record', '—')} of {m.get('files', '—')} | "
                     f"`{m.get('stops_after') or '—'}` |")
    else:
        L.append("None: no testmon database lacks its last test file, and every row has one.")
    few = [x for x in rows if x["testmon"]["status"].startswith("fewer than 95%")]
    L += ["", "## testmon: fewer than 95% of the plain run's tests, but not cut short", ""]
    if few:
        grp = {}
        for x in few:
            grp.setdefault((x["set"], x["project"]), []).append(x["testmon"])
        L += ["Each of these databases has its last test file recorded, so the recording ran to its end; the gap is "
              "whole files or tests elsewhere (named differently, or not recorded by testmon). Not invalid by this "
              "audit; listed for the record.", "",
              "| Set | Project | Rows | Share recorded (min–max) | Files without a record (e.g.) |", "|---|---|---|---|---|"]
        for (st, p), ms in grp.items():
            lo, hi = min(m["ratio"] for m in ms), max(m["ratio"] for m in ms)
            eg = ", ".join(f"`{f}`" for f in (ms[0].get("missing_sample") or [])[:3])
            L.append(f"| {st} | {p} | {len(ms)} | {100 * lo:.1f}–{100 * hi:.1f}% | {eg} |")
    else:
        L.append("None.")
    open(os.path.join(RES, "TOOL_SETUP_AUDIT.md.gen"), "w").write("\n".join(L) + "\n")
    print("written", os.path.join(RES, "TOOL_SETUP_AUDIT.md.gen"))


if __name__ == "__main__":
    report() if sys.argv[1:2] == ["report"] else main()
