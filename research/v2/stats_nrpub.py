"""(user, 2026-12-19) PLAN.md section 8, Part 3: NameRTS against its own published selections. Stored data only.

For every commit in NameRTS's published dataset (github.com/ZJU-CTAG/NameRTS @ f1acdae, results/rq1/namerts and
"ground truth") that is also a B1 pair: our NameRTS selection (test files) against the published one, and for every
failing test our NameRTS misses (visible rule; original beside), whether its file is in the published selection and in
the published ground truth's affected files. namerts_verify.py's method, with our selection read from the v2.5.1 rows'
side files (every pair, not only those whose logs matched) or, for a project whose isolation rerun has finished, from
the isolated rows (results/namerts_isolation_full.json).

  python stats_nrpub.py run     -> results/stats/explore_part8_nrpub.json
  python stats_nrpub.py write   -> results/stats/NAMERTS_PUBLISHED_CHECK.md
"""
from __future__ import annotations

import collections
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stats_ab as SA  # noqa: E402
import namerts_verify as NV  # noqa: E402

OUT = SA.OUT
RES = SA.RES
W = SA.W
JS = os.path.join(OUT, "explore_part8_nrpub.json")
MD = os.path.join(OUT, "NAMERTS_PUBLISHED_CHECK.md")
ISO = os.path.join(RES, "namerts_isolation_full.json")


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _files(sel):
    return None if sel is None else sorted({n.split("::", 1)[0] for n in sel})


def _side(row, sc):
    f = ((row.get(sc) or {}).get("selections") or {}).get("file")
    p = os.path.join(W, f) if f else None
    if not p or not os.path.exists(p):
        return "missing"
    return json.load(open(p)).get("namerts", "missing")


def _iso():
    if not os.path.exists(ISO):
        return {}, {}
    d = json.load(open(ISO))["pairs"]
    by = collections.defaultdict(dict)
    for k, v in d.items():
        if v.get("bench") == "B1":
            by[v["project"]][v["id"]] = v
    return by, {"pool": json.load(open(ISO)).get("pool")}


def run():
    cases, _ = SA.load()
    b1 = collections.defaultdict(dict)
    for c in cases:
        if c["bench"] == "B1":
            b1[c["project"]][c["id"]] = c["row"]
    iso, iso_meta = _iso()
    out = {"written": now(), "source": "github.com/ZJU-CTAG/NameRTS @ f1acdae", "isolation_file": iso_meta,
           "projects": {}}
    for proj, (code, gtname) in NV.PROJ.items():
        pub = {x["current"]: x for x in json.load(open(os.path.join(NV.NR, "results", "rq1", "namerts",
                                                                   f"NameBDP_RTSTest_{code}.json")))}
        gt = {x["current"]: x for x in json.load(open(os.path.join(NV.NR, "ground truth", f"gt_{gtname}.json")))}
        rows = b1.get(proj, {})
        ran = [i for i, r in rows.items() if any(SA._entry({"row": r}, sc, "namerts") for sc in ("S", "F"))]
        ip = iso.get(proj, {})
        iso_done = bool(ran) and all(i in ip and not (ip[i].get("isolated") or {}).get("did_not_run") for i in ran)
        mode = "isolated (namerts_isolation_full.json)" if iso_done else "one process (stored rows)"
        envs = collections.Counter(str((r.get("env") or {}).get("python") or (r.get("env") or {}).get("python_version")
                                       or "not recorded") for r in rows.values())
        P = {"mode": mode, "b1_pairs": len(rows), "published_commits": len(pub), "ground_truth_commits": len(gt),
             "isolated_pairs_available": len(ip), "our_python": dict(envs), "pairing": collections.Counter(),
             "scenarios": {}, "misses": []}
        both = sorted((i for i in rows if i in pub), key=lambda i: rows[i].get("rank") or 0)
        P["in_both"] = len(both)
        P["published_not_in_b1"] = sorted(i[:12] for i in pub if i not in rows)
        for i in both:
            r, p = rows[i], pub[i]
            P["pairing"]["our parent = true_parent" if r.get("parent") == p.get("true_parent") else
                         "our parent = direct_parent only" if r.get("parent") == p.get("direct_parent") else
                         "our parent differs from both"] += 1
        P["pairing"] = dict(P["pairing"])
        for sc in ("S", "F"):
            cnt, recs = collections.Counter(), []
            for i in both:
                r, p, g = rows[i], pub[i], gt.get(i)
                e = SA._entry({"row": r}, sc, "namerts")
                if iso_done:
                    x = (ip[i].get("isolated") or {}).get(sc) or {}
                    ours = x.get("selected_files")
                    ours = None if ours is None and x.get("full") else ours
                    miss_v, miss_o = x.get("missed_visible") or [], x.get("missed") or []
                    have = bool(x) and ours is not None
                else:
                    s = _side(r, sc)
                    have = e is not None and s != "missing"
                    ours = None if not have else _files(s)
                    miss_v, miss_o = (e or {}).get("missed_visible") or [], (e or {}).get("missed") or []
                rec = {"commit": i[:12], "rank": r.get("rank")}
                if not have:
                    rec["status"] = "no NameRTS result or selection stored"
                elif ours is None:
                    rec["status"] = "ours: full suite"
                else:
                    a, b = set(ours), set(p["tests_to_run"])
                    rec.update({"ours": len(a), "published": len(b), "only_ours": sorted(a - b),
                                "only_published": sorted(b - a),
                                "status": "equal" if a == b else "ours fewer" if len(a) < len(b) else
                                "ours more" if len(a) > len(b) else "same size, different files"})
                cnt[rec["status"]] += 1
                recs.append(rec)
                pubset, gtset = set(p["tests_to_run"]), set((g or {}).get("tests_to_run") or [])
                for t in sorted(set(miss_v) | set(miss_o)):
                    f = t.split("::", 1)[0]
                    P["misses"].append({"commit": i[:12], "scenario": sc, "test": t, "file": f,
                                        "visible": t in miss_v, "original": t in miss_o,
                                        "in_published": f in pubset, "in_ground_truth": None if g is None else f in gtset,
                                        "in_ours": None if ours is None else f in set(ours)})
            P["scenarios"][sc] = {"counts": dict(cnt), "commits": recs}
        out["projects"][proj] = P
        print(proj, mode, {sc: P["scenarios"][sc]["counts"] for sc in P["scenarios"]}, "misses", len(P["misses"]),
              flush=True)
    json.dump(out, open(JS + ".new", "w"), indent=1, default=str)
    os.replace(JS + ".new", JS)


def write():
    d = json.load(open(JS))
    L = ["# NameRTS against its own published selections", "",
         f"Written {now()} by `research/v2/stats_nrpub.py write` from `results/stats/explore_part8_nrpub.json` (run "
         f"{d['written']}). PLAN.md section 8, Part 3: **exploratory, decided after the main results were seen**; "
         "stored data only, nothing run. Published: " + d["source"] + " (`results/rq1/namerts`, `ground truth`).", "",
         "**Scenario.** NameRTS's published selection is for the whole commit, so our **F** (the whole commit applied "
         "to the parent) is the scenario that corresponds; S (the source change with the commit's test edits held back) "
         "has no published counterpart. S's selections are shown beside, marked, and S's misses are checked against "
         "the same published selection.", ""]
    L += ["## Commits compared and agreement", "",
          "| Project | NameRTS mode used | Commits in both | Scenario | Equal | Ours fewer | Ours more | Same size, other files "
          "| Ours full suite | No result | Equal share |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    tot = collections.Counter()
    for proj, P in d["projects"].items():
        for sc in ("F", "S"):
            c = P["scenarios"][sc]["counts"]
            cmp_ = sum(v for k, v in c.items() if k in ("equal", "ours fewer", "ours more", "same size, different files"))
            share = "—" if not cmp_ else f"{100 * c.get('equal', 0) / cmp_:.0f}%"
            L.append(f"| {proj} | {P['mode']} | {P['in_both']} | {sc}{'' if sc == 'F' else ' (no counterpart)'} | "
                     f"{c.get('equal', 0)} | {c.get('ours fewer', 0)} | {c.get('ours more', 0)} | "
                     f"{c.get('same size, different files', 0)} | {c.get('ours: full suite', 0)} | "
                     f"{c.get('no NameRTS result or selection stored', 0)} | "
                     f"{share} |")
            if sc == "F":
                tot["commits"] += P["in_both"]
                tot["equal"] += c.get("equal", 0)
                tot["compared"] += cmp_
    L += ["", f"F, all projects: {tot['equal']} of {tot['compared']} compared commits equal "
          f"({tot['commits']} commits in both sets).", ""]
    L += ["## Failing tests NameRTS misses in our run, against the published selection", "",
          "| Project | Scenario | Missed (visible) | Missed (original) | Visible misses whose file the published selection "
          "also lacks | Original-rule misses whose file it also lacks | Of those, file in the ground truth's affected files |",
          "|---|---|---|---|---|---|---|"]
    for proj, P in d["projects"].items():
        for sc in ("S", "F"):
            ms = [m for m in P["misses"] if m["scenario"] == sc]
            v = [m for m in ms if m["visible"]]
            o = [m for m in ms if m["original"]]
            L.append(f"| {proj} | {sc} | {len(v)} | {len(o)} | {sum(not m['in_published'] for m in v)} | "
                     f"{sum(not m['in_published'] for m in o)} | "
                     f"{sum(bool(m['in_ground_truth']) for m in o if not m['in_published'])} |")
    L += ["", "Every missed test, one line each:", ""]
    for proj, P in d["projects"].items():
        for m in P["misses"]:
            L.append(f"- {proj} {m['commit']} {m['scenario']}: `{m['test']}` ({'visible' if m['visible'] else 'original rule only'}); "
                     f"file in the published selection: {'yes' if m['in_published'] else 'no'}; in the ground truth: "
                     f"{'—' if m['in_ground_truth'] is None else 'yes' if m['in_ground_truth'] else 'no'}; in ours: "
                     f"{'full suite' if m['in_ours'] is None else 'yes' if m['in_ours'] else 'no'}")
    L += ["", "## Differences in set-up that limit the comparison", ""]
    for proj, P in d["projects"].items():
        L.append(f"- **{proj}**: NameRTS {P['mode']}; our Python {', '.join(f'{k} ({v} pairs)' for k, v in P['our_python'].items())} "
                 "(the published files record no Python version); pairing: "
                 + ", ".join(f"{k} {v}" for k, v in P["pairing"].items())
                 + (f"; published commits not among our B1 pairs: {len(P['published_not_in_b1'])}"
                    if P["published_not_in_b1"] else "") + ".")
    L += ["- **Process mode.** NameRTS's own evaluation isolates each test file (pytest-xdist-isolation); our stored rows "
          "ran its set-up in one process, so a module an earlier file imported is not recorded again for a later file. "
          "Projects marked isolated use the isolation rerun's rows instead.",
          "- **Registry keywords.** dask: NameRTS's own setting has `{\"register\"}`; see results/NAMERTS_VERIFICATION.md "
          "for which rows carry it.",
          "- **Scenario.** Their selection is of the whole commit (our F). Our S holds the commit's test edits back, which "
          "NameRTS's evaluation never does.",
          "- **Package versions and machine.** Ours are the B1 environments (nrbench-venvs); the artifact's are not in "
          "its result files.", ""]
    open(MD + ".new", "w").write("\n".join(L) + "\n")
    os.replace(MD + ".new", MD)


if __name__ == "__main__":
    {"run": run, "write": write}[sys.argv[1]]()
