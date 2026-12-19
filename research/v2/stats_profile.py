"""(user, 2026-12-19) PLAN.md section 7: the benchmark profile, B1 against held-out. Exploratory, decided after the
held-out results were seen; descriptive only, reporting only (nothing about the tool is chosen because of it).

  python research/v2/stats_profile.py      # (venv-stats) results/stats/BENCH_PROFILE.md, results/stats/bench_profile.json

Stored data only: no tool and no test is run, src/ is not changed. Pairs as stats_ab.load (v2.5.1 rows), scenario S.
Changes read with `git` from the project clones (GIT_NO_LAZY_FETCH=1, as import_split: a missing object makes the
pair "undecided", it is never fetched). The import-time class is import_split.classify, unchanged. The summary at the
end of BENCH_PROFILE.md is written by hand from the tables, between the SUMMARY markers, and kept on a rewrite."""
from __future__ import annotations

import collections
import json
import os
import re
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stats_ab as SA  # noqa: E402
import import_split as IS  # noqa: E402
import stats_x59 as X59  # noqa: E402

OUT_MD = os.path.join(SA.OUT, "BENCH_PROFILE.md")
OUT_JSON = os.path.join(SA.OUT, "bench_profile.json")
BENCHES = ["B1", "held-out"]
TOOLS = ["testmon", "namerts", "ekstap", "traditional", "tdad"]
NAME = {**SA.NAME, "traditional": "traditional rule", "tdad": "TDAD"}
SPLIT = ["import-time only", "both", "function body only"]
OTHER = ["docstring/formatting only", "no package source file", "undecided"]
VERSION_RE = re.compile(r"^[+-](?![+-]{2} )\s*__version__\s*(:[^=]*)?=")
DIFF_PTS = 0.10
SUM_A, SUM_B = "<!-- SUMMARY -->", "<!-- /SUMMARY -->"


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def v26_rows():
    """{(bench, project): {id: row}} of Track E's rerun-v2.6.0 rows (ValueRTS v2.6.0 default), or {} when unreadable."""
    out = {}
    try:
        import v26_rerun as E
    except Exception as e:  # noqa: BLE001
        print("v2.6.0 rows not read:", e, flush=True)
        return out
    for bench, key in (("B1", "b1"), ("held-out", "heldout")):
        base = os.path.join(E.out_root(), *({"b1": ["b1"], "heldout": ["heldout", "b1"]}[key]))
        for p in sorted(os.listdir(base)) if os.path.isdir(base) else []:
            f = os.path.join(E.rows_dir(key, p, "rerun-v2.6.0"), "rows.jsonl")
            if os.path.exists(f):
                out[(bench, p)] = {r["id"]: r for r in E.V.rows_of([f])}
    return out


def change(repo, pkg, par, c):
    """(class, changes a source file: True/False/None, changes a tracked __version__: True/False/None, why)."""
    try:
        names = IS.git(repo, "diff", "--name-only", "--no-renames", par, c)
        if names.returncode:
            raise IS.Missing("diff: " + names.stderr.decode(errors="replace")[:120])
        files = {f: (IS.show(repo, par, f), IS.show(repo, c, f)) for f in names.stdout.decode().split()
                 if IS.in_pkg(f, pkg)}
        cl = IS.classify(files, pkg)["class"]
        src = any(o != n for o, n in files.values())
    except IS.Missing as e:
        cl, src, why = "undecided", None, str(e)
    else:
        why = None
    d = IS.git(repo, "diff", "-U0", "--no-color", par, c)
    ver = None if d.returncode else any(VERSION_RE.match(ln) for ln in d.stdout.decode(errors="replace").splitlines())
    return cl, src, ver, why


def collect():
    import b1
    import pipeline as PL
    cases, _ = SA.load()
    cases = [c for c in cases if c["bench"] in BENCHES]
    v26 = v26_rows()
    pairs, registered = [], False
    for c in sorted(cases, key=lambda c: (BENCHES.index(c["bench"]), c["project"], c["id"])):
        if c["bench"] == "held-out" and not registered:
            import heldout_b1 as H
            H.register()
            registered = True
        if (PL.CFG or {}).get("_profile_name") != c["project"]:
            b1.use(c["project"])
            PL.CFG["_profile_name"] = c["project"]
        r = c["row"]
        repo, pkg = os.path.join(PL.WORK, "src"), PL.CFG["pkg"]
        cl, src, ver, why = change(repo, pkg, r["parent"], c["id"])
        ref = c["stored"] if c["redo"] and c.get("stored") else r
        vr = SA.value(c, "proviso")
        n6 = (v26.get((c["bench"], c["project"])) or {}).get(c["id"])
        e6 = ((n6 or {}).get("S") or {}).get("tools", {}).get("proviso") if n6 else None
        tools = {}
        for t in TOOLS:
            v = SA.value(c, t)
            tools[t] = None if v is None else v.get("share")
        pairs.append({
            "bench": c["bench"], "project": c["project"], "id": c["id"],
            "full_s": X59.full_s(c), "tests": ref.get("universe") if isinstance(ref.get("universe"), int) else None,
            "breaking": c["breaking"], "class": cl, "src": src, "why": why,
            "release_merge": SA.release_merge(c["project"], c["id"], r), "version": ver,
            "vr251": None if vr is None else vr.get("share"),
            "vr26": e6.get("time_share") if isinstance(e6, dict) and "error" not in e6 else None,
            "tools": tools})
        if len(pairs) % 100 == 0:
            print(now(), len(pairs), flush=True)
    return pairs


# ------------------------------------------------------------------------------------------------------- tables
def med(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def pct(k, n):
    return f"{k} ({100 * k / n:.1f}%)" if n else f"{k} (–)"


def groups(pairs):
    """[(label, bench, pairs)]: each bench's projects, then the bench."""
    out = []
    for b in BENCHES:
        bp = [p for p in pairs if p["bench"] == b]
        for proj in sorted({p["project"] for p in bp}):
            out.append((proj, b, [p for p in bp if p["project"] == proj]))
        out.append((f"**{b} (all)**", b, bp))
    return out


def item1(g):
    rows = ["| Bench | Project | Pairs | Median full-suite time (s) | Median tests |", "|---|---|---|---|---|"]
    data = {}
    for lab, b, ps in g:
        m, t = med(p["full_s"] for p in ps), med(p["tests"] for p in ps)
        data[f"{b}/{lab}"] = {"pairs": len(ps), "median_full_s": m, "median_tests": t}
        rows.append(f"| {b} | {lab} | {len(ps)} | {'–' if m is None else f'{m:,.1f}'} | {'–' if t is None else f'{t:,.0f}'} |")
    return rows, data


def item2(g):
    rows = ["| Bench | Project | Pairs | Change a package source file | Break at least one test (S) | Source not readable |",
            "|---|---|---|---|---|---|"]
    data = {}
    for lab, b, ps in g:
        n, s, k, u = len(ps), sum(p["src"] is True for p in ps), sum(p["breaking"] for p in ps), sum(p["src"] is None for p in ps)
        data[f"{b}/{lab}"] = {"pairs": n, "source": s, "breaking": k, "source_unknown": u}
        rows.append(f"| {b} | {lab} | {n} | {pct(s, n)} | {pct(k, n)} | {u} |")
    return rows, data


def split(g, only_breaking):
    cols = SPLIT + OTHER
    rows = ["| Bench | Project | Pairs | " + " | ".join(cols) + " | Import-time (only + both) |",
            "|---|---|---|" + "---|" * (len(cols) + 1)]
    data = {}
    for lab, b, ps in g:
        ps = [p for p in ps if p["breaking"]] if only_breaking else ps
        n, cnt = len(ps), collections.Counter(p["class"] for p in ps)
        it = cnt["import-time only"] + cnt["both"]
        data[f"{b}/{lab}"] = {"pairs": n, **{k: cnt[k] for k in cols}, "import_time": it}
        rows.append(f"| {b} | {lab} | {n} | " + " | ".join(pct(cnt[k], n) for k in cols) + f" | {pct(it, n)} |")
    return rows, data


def item5(g):
    rows = ["| Bench | Project | Pairs | Release-merge pairs | Change a tracked `__version__` | Both | Not readable (release / version) |",
            "|---|---|---|---|---|---|---|"]
    data = {}
    for lab, b, ps in g:
        n = len(ps)
        rm, v = sum(p["release_merge"] is True for p in ps), sum(p["version"] is True for p in ps)
        both = sum(p["release_merge"] is True and p["version"] is True for p in ps)
        ur, uv = sum(p["release_merge"] is None for p in ps), sum(p["version"] is None for p in ps)
        data[f"{b}/{lab}"] = {"pairs": n, "release_merge": rm, "version": v, "both": both, "unknown_release": ur,
                              "unknown_version": uv}
        rows.append(f"| {b} | {lab} | {n} | {pct(rm, n)} | {pct(v, n)} | {both} | {ur} / {uv} |")
    return rows, data


def item6(g, ref):
    head = " | ".join(NAME[t] for t in TOOLS)
    rows = [f"| Bench | Project | " + head + " |", "|---|---|" + "---|" * len(TOOLS)]
    data = {}
    for lab, b, ps in g:
        cells, d = [], {}
        for t in TOOLS:
            both = [p for p in ps if p[ref] is not None and p["tools"][t] is not None]
            k = sum(abs(p["tools"][t] - p[ref]) > DIFF_PTS for p in both)
            d[t] = {"pairs": len(both), "differ": k}
            cells.append(f"{k}/{len(both)} ({100 * k / len(both):.0f}%)" if both else "–")
        data[f"{b}/{lab}"] = d
        rows.append(f"| {b} | {lab} | " + " | ".join(cells) + " |")
    return rows, data


def write(pairs):
    g = groups(pairs)
    t1, d1 = item1(g)
    t2, d2 = item2(g)
    t3, d3 = split(g, True)
    t4, d4 = split(g, False)
    t5, d5 = item5(g)
    t6, d6 = item6(g, "vr251")
    t6b, d6b = item6(g, "vr26")
    und = [p for p in pairs if p["why"]]
    keep = ""
    if os.path.exists(OUT_MD):
        s = open(OUT_MD).read()
        if SUM_A in s and SUM_B in s:
            keep = s[s.index(SUM_A) + len(SUM_A):s.index(SUM_B)].strip("\n")
    L = ["# Benchmark profile: B1 against held-out (exploratory)", "",
         "> Exploratory, decided after the held-out results were seen (results/stats/PLAN.md section 7, 2026-12-19). "
         "Descriptive only, reporting only: nothing about the tool is chosen because of it. Stored data only.",
         f"> Generated {now()} by research/v2/stats_profile.py. Pairs: stats_ab.load (v2.5.1 rows), scenario S. "
         "Shares are of the pairs in the row.", "",
         "## Summary: how held-out differs from B1", "", SUM_A, keep, SUM_B, "",
         "## 1. Full-suite time and number of tests", "",
         "Per pair the plain run's `universe_s` and `universe` (a redo row: the stored row's); median over the pairs.", "",
         *t1, "",
         "## 2. Pairs that change a package source file; pairs that break at least one test", "",
         "Source: a path under the package, `.py`, not a test path, whose text differs (import_split.in_pkg). "
         "Breaking: scenario S has a confirmed failing test.", "", *t2, "",
         "## 3. Breaking pairs by the import-time rule", "",
         "results/b1/IMPORT_TIME_RULE.md (f2fa346), import_split.classify unchanged; the classes after the first three "
         "are counted beside.", "", *t3, "",
         "## 4. All pairs by the import-time rule (the base rate)", "", *t4, "",
         "## 5. Release merges and `__version__` changes", "",
         "Release merge: stats_ab.release_merge (merge and a subject naming a release). `__version__`: `git diff -U0` "
         "adds or removes a line assigning `__version__` (tracked files).", "", *t5, "",
         "## 6. How much each tool disagrees with ValueRTS", "",
         f"Pairs where both have a share of test time and the two differ by more than {DIFF_PTS * 100:.0f} points, "
         "of the pairs where both have one. Against ValueRTS v2.5.1 (the stored rows):", "", *t6, "",
         "Beside: against ValueRTS v2.6.0 default (Track E's rerun-v2.6.0 rows, pairs that have one):", "", *t6b, ""]
    if und:
        L += ["## Undecided pairs (a missing object; not fetched)", ""] + \
             [f"- {p['bench']} {p['project']} {p['id'][:12]}: {p['why']}" for p in und] + [""]
    os.makedirs(SA.OUT, exist_ok=True)
    open(OUT_MD + ".new", "w").write("\n".join(L))
    os.replace(OUT_MD + ".new", OUT_MD)
    js = {"generated": now(), "plan": "results/stats/PLAN.md section 7", "diff_points": DIFF_PTS,
          "items": {"1": d1, "2": d2, "3": d3, "4": d4, "5": d5, "6_v251": d6, "6_v260": d6b}, "pairs": pairs}
    open(OUT_JSON + ".new", "w").write(json.dumps(js, indent=1, sort_keys=True))
    os.replace(OUT_JSON + ".new", OUT_JSON)
    print("wrote", OUT_MD, OUT_JSON)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "write":
        write(json.load(open(OUT_JSON))["pairs"])
    else:
        write(collect())


if __name__ == "__main__":
    main()
