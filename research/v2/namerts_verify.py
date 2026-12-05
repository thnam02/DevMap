"""(2026-12-06, user) Verification of our NameRTS and EkstaP set-up against NameRTS's own published results
(github.com/ZJU-CTAG/NameRTS @ f1acdae: results/rq1/{namerts,ekstap}/*_RTSTest_*.json, "ground truth"/gt_*.json).
Read-only: nothing is run; our selections are read from the tools' own logs.

For the 8 B1 projects on NameRTS's benchmark commits (our pairs are its (current, true_parent) pairs):
 1. per commit, our selected test FILES in scenario F (the full commit, as NameRTS's evaluation selects) against the
    published selection: equal / ours fewer / ours more, and the files that differ.
    Our selection: each tool's log of its selection run (nr-logs/NameBDP_trees/*.log: NameRTS "Tests to run (k/N): [...]",
    EkstaP "[EkstaziP] Tests to run: k/N: {...}"). Logs are matched to pairs by order: per worker tree (b1-nr-w<i>,
    b1-ek-w<i>), each pair is one set-up log then the S and F selection logs, in the order of rows.w<i>.jsonl. A match
    counts only if the two logs' counts equal the row's stored `files` (S and F).
 2. NameRTS's own metrics (paper, Section 4.1), from our runs and from the published files, beside the paper's
    Table 2: TestR = 1 - T_sel / T_all (test files, pooled over commits), Precision = T_aff / T_sel (T_aff: selected
    files the ground truth marks affected), SafeR = commits whose affected files are all selected / commits.
    TimeR is not comparable (our times include our own harness and machine) and is left to the published file.
 3. every pair-scenario where our NameRTS run misses a failing test: is that test's file in NameRTS's published
    selection for that commit (and in the ground truth's affected files)?
  python namerts_verify.py            -> results/namerts_verify.json
  python namerts_verify.py report     -> results/NAMERTS_VERIFICATION.md.gen (tables; the hand-written findings are added in
                                         NAMERTS_VERIFICATION.md), results/namerts_verify_status.json (verified / provisional)
"""
import ast
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
NR = os.path.join(W, "NameRTS")
PROJ = {"dask": ("DAS", "dask"), "loguru": ("LOG", "loguru"), "pvlib": ("PVL", "pvlib"), "pylint": ("PYL", "pylint"),
        "seaborn": ("SE", "seaborn"), "sphinx": ("SPH", "sphinx"), "sympy": ("SY", "sympy"), "xarray": ("XA", "xarray")}
PAPER = {  # Table 2 (arXiv 2605.25356v1): TestR, Precision, TimeR, SafeR (%)
    "namerts": {"dask": (51.82, 63.69, 29.15, 100.0), "loguru": (55.56, 89.72, 46.66, 100.0),
                "pvlib": (94.33, 61.29, 78.59, 100.0), "pylint": (79.75, 51.10, 30.30, 98.0),
                "seaborn": (82.88, 98.29, 75.68, 100.0), "sphinx": (50.47, 47.35, 9.89, 98.0),
                "sympy": (73.51, 45.47, 32.66, 100.0), "xarray": (66.28, 77.06, 49.11, 100.0)},
    "ekstap": {"dask": (0.00, 30.69, -3.34, 100.0), "loguru": (9.97, 44.28, 6.47, 100.0),
               "pvlib": (9.90, 3.85, 5.47, 100.0), "pylint": (6.00, 11.06, -1.54, 100.0),
               "seaborn": (26.55, 22.91, 20.73, 100.0), "sphinx": (2.00, 23.94, -3.15, 100.0),
               "sympy": (0.00, 12.05, -3.08, 100.0), "xarray": (3.93, 27.05, 0.52, 100.0)}}
SUMMARY = re.compile(r"\n=+ [^=\n]*? in [\d.]+s(?: \([^)]*\))? =+")


def _literal(lines, i, start):
    buf, j = start, i
    while True:
        try:
            return ast.literal_eval(buf.strip())
        except (SyntaxError, ValueError):
            j += 1
            if j >= len(lines) or j - i > 50000:
                return None
            buf += "\n" + lines[j]


def parse_log(f):
    txt = open(f, errors="replace").read()
    lines = txt.split("\n")
    m = re.search(r"_(\d+(?:\.\d+)?)\.log$", f)
    t = re.search(r"trees/(b1-(?:nr|ek)-w\d+)\b", txt)
    out = {"file": os.path.basename(f), "born": float(m.group(1)) if m else os.path.getmtime(f),
           "tree": t.group(1) if t else None, "pytest": bool(SUMMARY.search(txt)), "nr": None, "ek": None}
    for i, line in enumerate(lines):
        m = re.search(r"\[EkstaziP\] Tests to run: (\d+)/(\d+):\s*(.*)$", line)
        if m:
            v = _literal(lines, i, m.group(3)) if m.group(3).strip() else _literal(lines, i + 1, lines[i + 1])
            out["ek"] = [int(m.group(1)), int(m.group(2)), sorted(v) if v is not None else None]
        m = re.search(r"Tests to run \((\d+)/(\d+)\): (.*)$", line)
        if m:
            v = _literal(lines, i, m.group(3))
            out["nr"] = [int(m.group(1)), int(m.group(2)), sorted(v) if v is not None else None]
    return out


def rows_by_worker(proj):
    out = {}
    for f in sorted(glob.glob(os.path.join(RES, "b1", proj, "rows.w*.jsonl"))):
        w = re.search(r"rows\.w(\d+)\.jsonl", f).group(1)
        out[w] = [json.loads(x) for x in open(f) if x.strip()]
    return out


def our_selections(proj):
    """{(commit, tool): {"S": [k, N, files], "F": [...]}} for the pairs whose logs match the row's counts."""
    logs = [parse_log(f) for f in glob.glob(os.path.join(W, proj, "nr-logs", "NameBDP_trees", "*.log"))]
    sel, stats = {}, {}
    for tool, key, short in (("namerts", "nr", "nr"), ("ekstap", "ek", "ek")):
        matched = unmatched = 0
        for w, rows in rows_by_worker(proj).items():
            L = sorted((x for x in logs if x["tree"] == f"b1-{short}-w{w}" and x[key]), key=lambda x: x["born"])
            ok_rows = [r for r in rows if r.get("status") == "ok"]
            # in order: each pair is a set-up log, then the S and F selection logs. A row takes the first two
            # consecutive logs (from where the previous row ended) whose counts equal its stored S and F `files`,
            # preferring the position right after one set-up log (the usual triple).
            pos = 0
            for r in ok_rows:
                want = [((r.get(sc) or {}).get("tools") or {}).get(tool, {}).get("files") for sc in ("S", "F")]
                cands = [j for j in range(pos, len(L) - 1) if [L[j][key][0], L[j + 1][key][0]] == want]
                pref = [j for j in cands if (j - pos) % 3 == 1]
                hit = (pref or cands or [None])[0]
                if hit is None:
                    unmatched += 1
                    continue
                pos = hit + 2
                sel[(r["id"], tool)] = {"S": L[hit][key], "F": L[hit + 1][key]}
                matched += 1
        stats[tool] = {"matched": matched, "unmatched": unmatched}
    return sel, stats


def metrics(entries):
    """entries: [(selected files, all-file count, affected files)] -> TestR, Precision, SafeR (%)."""
    ts = sum(len(s) for s, n, a in entries)
    ta = sum(n for s, n, a in entries)
    aff = sum(len(set(s) & set(a)) for s, n, a in entries)
    safe = sum(set(a) <= set(s) for s, n, a in entries)
    return {"commits": len(entries), "TestR": round(100 * (1 - ts / ta), 2) if ta else None,
            "Precision": round(100 * aff / ts, 2) if ts else None,
            "SafeR": round(100 * safe / len(entries), 1) if entries else None,
            "unsafe_commits": [i for i, (s, n, a) in enumerate(entries) if not set(a) <= set(s)]}


def main():
    out = {"source": "github.com/ZJU-CTAG/NameRTS @ f1acdae", "projects": {}}
    for proj, (code, gtname) in PROJ.items():
        pub = {t: {x["current"]: x for x in json.load(open(os.path.join(NR, "results", "rq1", t, f"{pre}_RTSTest_{code}.json")))}
               for t, pre in (("namerts", "NameBDP"), ("ekstap", "EkstaP"))}
        gt = {x["current"]: x for x in json.load(open(os.path.join(NR, "ground truth", f"gt_{gtname}.json")))}
        rows = [r for rs in rows_by_worker(proj).values() for r in rs if r.get("status") == "ok"]
        sel, stats = our_selections(proj)
        P = {"rows": len(rows), "log_match": stats, "tools": {}}
        for tool in ("namerts", "ekstap"):
            cmp_, ours_m, pub_m = [], [], []
            for r in sorted(rows, key=lambda r: r.get("rank") if r.get("rank") is not None else 10 ** 9):
                c = r["id"]
                p = pub[tool].get(c)
                g = gt.get(c)
                o = sel.get((c, tool))
                e = (r.get("F") or {}).get("tools", {}).get(tool, {})
                rec = {"commit": c[:12], "rank": r.get("rank"), "did_not_run": bool(e.get("did_not_run"))}
                if p is None:
                    rec["status"] = "not in the published set"
                elif o is None or o["F"][2] is None:
                    rec["status"] = "our selection not recovered from the logs"
                else:
                    a, b = set(o["F"][2]), set(p["tests_to_run"])
                    rec.update({"ours": len(a), "published": len(b), "only_ours": sorted(a - b), "only_published": sorted(b - a),
                                "status": "equal" if a == b else ("ours fewer" if len(a) < len(b) else
                                                                  "ours more" if len(a) > len(b) else "same size, different files")})
                    if g is not None:
                        ours_m.append((sorted(a), o["F"][1], g["tests_to_run"]))
                if p is not None and g is not None:
                    pub_m.append((p["tests_to_run"], g.get("total_tests") or 0, g["tests_to_run"]))
                cmp_.append(rec)
            cnt = {}
            for x in cmp_:
                cnt[x["status"]] = cnt.get(x["status"], 0) + 1
            P["tools"][tool] = {"counts": cnt, "commits": cmp_, "metrics_ours": metrics(ours_m),
                                "metrics_published_files": metrics(pub_m), "paper": dict(zip(("TestR", "Precision", "TimeR", "SafeR"), PAPER[tool][proj]))}
        # 3. misses
        miss = []
        for r in rows:
            for sc in ("S", "F"):
                e = ((r.get(sc) or {}).get("tools") or {}).get("namerts") or {}
                if e.get("did_not_run") or "error" in e or not e.get("missed"):
                    continue
                p = pub["namerts"].get(r["id"])
                g = gt.get(r["id"])
                o = sel.get((r["id"], "namerts"))
                for t in e["missed"]:
                    f = t.split("::", 1)[0]
                    miss.append({"commit": r["id"][:12], "rank": r.get("rank"), "scenario": sc, "test": t, "file": f,
                                 "visible": t in (e.get("missed_visible") or []),
                                 "in_published": None if p is None else f in set(p["tests_to_run"]),
                                 "in_ground_truth": None if g is None else f in set(g["tests_to_run"]),
                                 "in_ours": None if o is None or o[sc][2] is None else f in set(o[sc][2])})
        P["misses"] = miss
        out["projects"][proj] = P
        print(proj, stats, {t: P["tools"][t]["counts"] for t in P["tools"]}, "misses", len(miss), flush=True)
    json.dump(out, open(os.path.join(RES, "namerts_verify.json.tmp"), "w"), indent=1)
    os.replace(os.path.join(RES, "namerts_verify.json.tmp"), os.path.join(RES, "namerts_verify.json"))


def _pct(a, b):
    return f"{100 * a / b:.0f}%" if b else "—"


def report():
    d = json.load(open(os.path.join(RES, "namerts_verify.json")))
    Pj = d["projects"]
    L = ["# NameRTS and EkstaP: our set-up against NameRTS's published results (user, 2026-12-06)", "",
         "Generated by `research/v2/namerts_verify.py report` from `results/namerts_verify.json` (`namerts_verify.py`: "
         "read-only, nothing run). Published: github.com/ZJU-CTAG/NameRTS @ f1acdae (= its current head), "
         "`results/rq1/{namerts,ekstap}` and `ground truth/`. Paper: arXiv 2605.25356v1, Section 4.1 and Table 2.", "",
         "**Status: no project's NameRTS set-up is verified yet. Its NameRTS numbers are provisional in every report.**",
         "The acceptance rule (below) needs our *isolated* runs. Every stored NameRTS run used one process, whereas "
         "NameRTS's own scripts isolate each test file. The isolation pilot (queued on the side lane) and the full "
         "rerun provide those runs. This file holds the one-process comparison now, and will hold the pilot's when it "
         "exists (same method, from its trees' logs).", "",
         "## Method", "",
         "- **Commits.** Our B1 pairs for these 8 projects are exactly NameRTS's benchmark (current, true_parent) "
         "pairs: 50 of 50 for each project, except dask (49) and xarray (17 so far).",
         "- **Our selection.** Read from each tool's own log of its selection run: NameRTS's `Tests to run (k/N)` and "
         "EkstaP's `[EkstaziP] Tests to run: k/N`. Logs are matched to pairs in order, per worker tree. A match "
         "counts only if both logs' counts equal the row's stored S and F file counts.",
         "- **What is compared.** Scenario F (the full commit), which is what NameRTS's evaluation selects for.",
         "- **Metrics** (paper, Section 4.1). All are pooled over commits and counted in test files:",
         "  - TestR = 1 − T_sel / T_all;",
         "  - Precision = T_aff / T_sel, where T_aff is the selected files the ground truth marks affected;",
         "  - SafeR = commits whose affected files are all selected / commits.",
         "  - **Check of our implementation:** applied to the *published* selections, it reproduces the paper's "
         "Table 2 exactly for every project with all 50 commits.",
         "  - TimeR is not comparable: our times include our own harness and machine. It is left to the paper.", ""]
    # 1. selection comparison
    L += ["## 1. Selected files per commit, scenario F: ours against the published", "",
          "| Project | Tool | Commits compared | Equal | Ours fewer | Ours more | Not recovered | Equal share |",
          "|---|---|---|---|---|---|---|---|"]
    for p, P in Pj.items():
        for t in ("namerts", "ekstap"):
            c = P["tools"][t]["counts"]
            n = sum(v for k, v in c.items() if k in ("equal", "ours fewer", "ours more", "same size, different files"))
            L.append(f"| {p} | {'NameRTS' if t == 'namerts' else 'EkstaP'} | {n} | {c.get('equal', 0)} | {c.get('ours fewer', 0)} | "
                     f"{c.get('ours more', 0) + c.get('same size, different files', 0)} | "
                     f"{c.get('our selection not recovered from the logs', 0)} | {_pct(c.get('equal', 0), n)} |")
    L += ["", "Files that differ, summed over commits (most frequent first; the full per-commit lists are in "
          "`namerts_verify.json`):", ""]
    for p, P in Pj.items():
        for t in ("namerts", "ekstap"):
            cm = P["tools"][t]["commits"]
            oo, op = {}, {}
            for c in cm:
                for f in c.get("only_ours", []):
                    oo[f] = oo.get(f, 0) + 1
                for f in c.get("only_published", []):
                    op[f] = op.get(f, 0) + 1
            if not (oo or op):
                continue
            fmt = lambda m: ", ".join(f"`{f}` ×{n}" for f, n in sorted(m.items(), key=lambda x: -x[1])[:6]) + \
                (f" (+{len(m) - 6} more)" if len(m) > 6 else "") if m else "—"
            L.append(f"- **{p}, {'NameRTS' if t == 'namerts' else 'EkstaP'}.** Only ours: {fmt(oo)}. "
                     f"Only published: {fmt(op)}.")
    # 2. metrics
    L += ["", "## 2. NameRTS's own metrics: ours, the published files, and the paper (%)", "",
          "Columns are TestR / Precision / SafeR. *Ours* covers our commits whose selection was recovered. "
          "*Published files* is our implementation applied to NameRTS's published selections. *Paper* is "
          "Table 2, where TimeR is also given.", "",
          "| Project | Tool | Ours (commits) | Published files (commits) | Paper (TimeR) |", "|---|---|---|---|---|"]
    for p, P in Pj.items():
        for t in ("namerts", "ekstap"):
            T = P["tools"][t]
            o, q, pa = T["metrics_ours"], T["metrics_published_files"], T["paper"]
            L.append(f"| {p} | {'NameRTS' if t == 'namerts' else 'EkstaP'} | {o['TestR']} / {o['Precision']} / {o['SafeR']} "
                     f"({o['commits']}) | {q['TestR']} / {q['Precision']} / {q['SafeR']} ({q['commits']}) | "
                     f"{pa['TestR']} / {pa['Precision']} / {pa['SafeR']} ({pa['TimeR']}) |")
    # 3. misses
    L += ["", "## 3. The key table: every NameRTS miss against its published selection", "",
          "This covers every stored NameRTS run (one process) that misses a failing test. The columns are:",
          "- **Published:** is the test's file in NameRTS's published selection for that commit?",
          "- **GT:** is the file among the ground truth's affected files?",
          "- **Our F:** our own F status for that commit.", "",
          "The published selection is for the full commit (our F). Scenario S applies only the commit's source "
          "changes, which NameRTS never published. So for S, *published yes* means: on the full commit, NameRTS (ours "
          "and published alike, where our F equals the published) selects the file; on the source change alone, it "
          "does not.", "",
          "| Project | Commit | Sc. | Failing test | Published | GT | Our F | Verdict |", "|---|---|---|---|---|---|---|---|"]
    yn = lambda v: "—" if v is None else ("yes" if v else "no")
    tally = {}
    for p, P in Pj.items():
        st = {c["commit"]: c.get("status") for c in P["tools"]["namerts"]["commits"]}
        for x in sorted(P["misses"], key=lambda x: (x["rank"] if x["rank"] is not None else 10 ** 9, x["scenario"], x["test"])):
            f_st = st.get(x["commit"])
            if x["in_published"] is None:
                v = "no published selection"
            elif x["scenario"] == "F":
                v = "**from our setup**" if x["in_published"] else "published tool misses it too"
            else:
                v = ("S only: NameRTS misses it from the source change alone (full commit: selected)" if x["in_published"]
                     else "published tool misses it too (not selected on the full commit either)")
            tally[(p, v)] = tally.get((p, v), 0) + 1
            L.append(f"| {p} | {x['commit']} | {x['scenario']} | `{x['test'][:110]}` | {yn(x['in_published'])} | "
                     f"{yn(x['in_ground_truth'])} | {f_st} | {v} |")
    L += ["", "Summary per project:", ""]
    for (p, v), n in sorted(tally.items()):
        L.append(f"- {p}: {n} × {v}")
    L += ["", "No NameRTS miss on dask, pylint or xarray (the 17 rows so far). Sqlalchemy is not a NameRTS benchmark "
          "project, and its stored runs did not run (`b1/NAMERTS_DID_NOT_RUN.md`)."]
    L += ["", "## 4. Acceptance rule and where each project stands", "",
          "**Rule.** A project's set-up counts as verified for a tool when both hold:",
          "- our selection in NameRTS's own mode equals the published one on at least 95% of its commits (NameRTS: "
          "isolated, `-n N --dist=isolation`; EkstaP: one process, as the artifact runs it);",
          "- every remaining difference is explained by a cause outside the tool's logic: Python version, package "
          "versions, a commit that no longer builds, or one of our recorded adjustments.",
          "", "Until then, the project's numbers for that tool are marked provisional in every report.", "",
          "| Project | NameRTS: one process, equal | NameRTS status | EkstaP: equal | EkstaP status |", "|---|---|---|---|---|"]
    status = {}
    for p, P in Pj.items():
        cn, ce = P["tools"]["namerts"]["counts"], P["tools"]["ekstap"]["counts"]
        nn = sum(v for k, v in cn.items() if k != "our selection not recovered from the logs" and k != "not in the published set")
        ne = sum(v for k, v in ce.items() if k != "our selection not recovered from the logs" and k != "not in the published set")
        ek_ok = ne and ce.get("equal", 0) == ne
        status[p] = {"namerts": "provisional", "ekstap": "verified" if ek_ok else "provisional"}
        L.append(f"| {p} | {cn.get('equal', 0)}/{nn} ({_pct(cn.get('equal', 0), nn)}) | provisional: no isolated run yet | "
                 f"{ce.get('equal', 0)}/{ne} ({_pct(ce.get('equal', 0), ne)}) | "
                 + ("**verified** (identical on every commit compared" + (", 17 of 50 so far)" if p == "xarray" else ")") if ek_ok
                    else "provisional: one difference not yet explained") + " |")
    json.dump(status, open(os.path.join(RES, "namerts_verify_status.json"), "w"), indent=1)
    open(os.path.join(RES, "NAMERTS_VERIFICATION.md.gen"), "w").write("\n".join(L) + "\n")
    print("written", os.path.join(RES, "NAMERTS_VERIFICATION.md.gen"))


if __name__ == "__main__":
    report() if sys.argv[1:2] == ["report"] else main()
