"""(user, 2026-12-18) Exploratory X4: the import-time split on B1, B1b and B3, with B3's incomplete cases by cause.
Definitions: results/stats/PLAN.md section 5 (committed before this script). Stored data only: no tool or test is run.

  python stats_import.py compute   -> results/stats/explore_import.json
  python stats_import.py write     -> the X4 section of results/stats/STATS.md (between its markers)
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
import import_split as IS  # noqa: E402

RES = SA.RES
OUT = os.path.join(RES, "stats", "explore_import.json")
STATS_MD = os.path.join(RES, "stats", "STATS.md")
MARK, END = "<!-- X4 import-time -->", "<!-- /X4 -->"
TOOLS = ["proviso", "testmon", "namerts", "ekstap", "traditional"]
NAME = {"proviso": "ValueRTS", "testmon": "testmon", "namerts": "NameRTS", "ekstap": "EkstaP",
        "traditional": "traditional rule"}
IMPORT = {"import-time only", "both"}
REST = {"function body only", "docstring/formatting only", "no package source file"}

TM_MAP = {
    "not linked: an earlier test of the same file ran the changed code in the recording (cache)": "cache",
    "not linked: no test of its file ran the changed code before it": "no record",
    "not linked: the test reads source files as text and runs none of their code": "test_files",
    "no record for the test in testmon's database": "file-level ids",
}
TM_ORDER = ["file-level ids", "no record", "cache", "test_files"]
VR_ORDER = ["shared build", "per-file cache", "name lookup", "cross-file state", "file-level id", "not linked",
            "not traced"]


def vr_label(lab):
    if lab.startswith("shared build"):
        return "shared build"
    if lab.startswith("cache:"):
        return "per-file cache"
    if lab.startswith("not linked;"):
        return "not linked"
    if "file-level id" in lab:
        return "file-level id"
    if lab.startswith("its own record has a changed function"):
        return "not traced"
    if lab in ("cross-file state", "name lookup"):
        return lab
    return None


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ------------------------------------------------------------------------------------------------------ classes
def classes():
    out = {}
    for bench, fn in (("B1", IS.b1_changes), ("B1b", IS.b1b_changes), ("B3", IS.b3_changes)):
        for proj, r, files, pkg, err in fn():
            if err:
                ch = {"class": "undecided", "kinds": [], "why": err, "unparsable": []}
            else:
                c = IS.classify(files, pkg)
                ch = {"class": c["class"], "kinds": c["kinds"],
                      "unparsable": sorted(p for p, v in c["files"].items() if v.get("status") == "unparsable")}
            out[(bench, r["id"])] = ch
    return out


def subset(cls):
    return "import-time" if cls in IMPORT else "rest" if cls in REST else "undecided"


# ------------------------------------------------------------------------------------------------------- tables
def table(cases, rule="visible"):
    t = {"n_cases": len(cases), "tools": {}, "mcnemar": {}}
    for tool in TOOLS:
        vals = [v["ok"] for v in (SA.value(c, tool, rule) for c in cases) if v and v["ok"] is not None]
        k, n = sum(vals), len(vals)
        t["tools"][tool] = {"complete": k, "n": n, "wilson": SA.wilson(k, n)}
    for other in ("testmon", "namerts"):
        rows = []
        for c in cases:
            v, o = SA.value(c, "proviso", rule), SA.value(c, other, rule)
            if v and o and v["ok"] is not None and o["ok"] is not None:
                rows.append((v["ok"], o["ok"]))
        b = sum(1 for a, x in rows if a and not x)
        cc = sum(1 for a, x in rows if x and not a)
        both = sum(1 for a, x in rows if a and x)
        t["mcnemar"][other] = {"n": len(rows), "both": both, "valuerts_only": b, "other_only": cc,
                               "neither": len(rows) - both - b - cc, "p": SA.mcnemar(b, cc)}
    return t


def split_tables(cases, cl):
    out = {}
    for s in ("import-time", "rest"):
        sub = [c for c in cases if subset(cl[(c["bench"], c["id"])]["class"]) == s]
        out[s] = {"visible": table(sub), "original": table(sub, "original")}
    und = [c for c in cases if subset(cl[(c["bench"], c["id"])]["class"]) == "undecided"]
    out["undecided"] = {"n": len(und), "visible": table(und) if und else None}
    return out


def share(cases, cl):
    net = {}
    for s in ("import-time", "rest", "undecided"):
        m = table([c for c in cases if subset(cl[(c["bench"], c["id"])]["class"]) == s])["mcnemar"]["testmon"]
        net[s] = {"valuerts_only": m["valuerts_only"], "testmon_only": m["other_only"],
                  "net": m["valuerts_only"] - m["other_only"]}
    tot = net["import-time"]["net"] + net["rest"]["net"]
    ok = tot > 0 and net["import-time"]["net"] >= 0 and net["rest"]["net"] >= 0
    return {"by_subset": net, "total_net": tot, "share_import_time": round(net["import-time"]["net"] / tot, 4) if ok else None,
            "why_no_share": None if ok else "total net not positive, or the two subsets' nets have opposite signs"}


# ------------------------------------------------------------------------------------------------------- causes
def _match(key, ids):
    if key in ids:
        return key
    k = key.replace("::", " ").split()
    inst, sub = k[0], k[-1].split("/")[-1]
    hit = [i for i in ids if i.split("::")[0].endswith(inst.split("__")[-1]) and i.split("/")[-1].startswith(sub)]
    return hit[0] if len(hit) == 1 else None


def diagnoses(ids):
    """{tool: {case id: {cause: missed tests}}} from the stored diagnoses (PLAN 5)."""
    sd = json.load(open(os.path.join(RES, "fix_estimate", "sympy_diag.json")))
    tw = json.load(open(os.path.join(RES, "b3", "testmon_why.json")))["cases"]
    out = {"testmon": {}, "proviso": {}}
    unmatched = []
    for e in sd["testmon"]:
        i = _match(e["case"], ids)
        if not i:
            unmatched.append(("testmon", e["case"]))
            continue
        d = collections.Counter()
        for lab, n in e["cause_counts"].items():
            d[TM_MAP.get(lab, "unmapped: " + lab)] += n
        out["testmon"][i] = dict(d)
    for e in sd["valuerts"]:
        i = _match(e["case"], ids)
        if not i:
            unmatched.append(("proviso", e["case"]))
            continue
        d = collections.Counter()
        for lab, n in e["cause_counts"].items():
            d[vr_label(lab) or "unmapped: " + lab] += n
        out["proviso"][i] = dict(d)
    for key, e in tw.items():
        i = _match(key, ids)
        if not i:
            unmatched.append(("proviso", key))
            continue
        d = collections.Counter()
        for lab, n in (e.get("causes") or {}).items():
            if n:
                d[vr_label(lab) or "unmapped: " + lab] += n
        out["proviso"][i] = dict(d)
    return out, unmatched


def one_cause(counts, order):
    best = max(counts.values())
    top = [c for c in counts if counts[c] == best]
    return min(top, key=lambda c: order.index(c) if c in order else len(order))


def causes(b3cases, cl):
    ids = {c["id"] for c in b3cases}
    dg, unmatched = diagnoses(ids)
    res = {"cases": [], "unmatched_diagnoses": unmatched, "diagnosed_but_complete": []}
    for tool, order in (("testmon", TM_ORDER), ("proviso", VR_ORDER)):
        inc = set()
        for c in b3cases:
            v = SA.value(c, tool)
            if v and v["ok"] is False:
                inc.add(c["id"])
                d = dg[tool].get(c["id"])
                cause = one_cause(d, order) if d else "not diagnosed"
                res["cases"].append({"tool": tool, "id": c["id"], "project": c["project"],
                                     "subset": subset(cl[("B3", c["id"])]["class"]),
                                     "class": cl[("B3", c["id"])]["class"], "cause": cause,
                                     "counts": d, "mixed": bool(d) and len(d) > 1})
        res["diagnosed_but_complete"] += [{"tool": tool, "id": i} for i in sorted(set(dg[tool]) - inc)]
    tab = collections.defaultdict(collections.Counter)
    for e in res["cases"]:
        tab[(e["tool"], e["cause"])][e["subset"]] += 1
    res["table"] = [{"tool": t, "cause": c, **dict(v)} for (t, c), v in sorted(tab.items())]
    return res


# ------------------------------------------------------------------------------------------------------ compute
def compute():
    cases, notes = SA.load()
    cl = classes()
    B = {"B1": [c for c in cases if c["bench"] == "B1" and c["breaking"]],
         "B1b": [c for c in cases if c["bench"] == "B1b"],
         "B3": [c for c in cases if c["bench"] == "B3"]}
    missing = [(b, c["id"]) for b, cs in B.items() for c in cs if (b, c["id"]) not in cl]
    for b, i in missing:
        cl[(b, i)] = {"class": "undecided", "kinds": [], "why": "no classified change for this case", "unparsable": []}
    res = {"written": now(), "plan": "results/stats/PLAN.md section 5", "n": {b: len(cs) for b, cs in B.items()},
           "classes": {b: dict(collections.Counter(cl[(b, c["id"])]["class"] for c in cs)) for b, cs in B.items()},
           "undecided": {b: [{"id": c["id"], "project": c["project"], **cl[(b, c["id"])]} for c in cs
                             if subset(cl[(b, c["id"])]["class"]) == "undecided"] for b, cs in B.items()},
           "unclassified": missing, "benchmarks": {}, "b3_projects": {}, "share": {}}
    for b, cs in B.items():
        res["benchmarks"][b] = split_tables(cs, cl)
        res["share"][b] = share(cs, cl)
    for p in sorted({c["project"] for c in B["B3"]}):
        res["b3_projects"][p] = split_tables([c for c in B["B3"] if c["project"] == p], cl)
    res["b3_causes"] = causes(B["B3"], cl)
    res["case_subsets"] = {b: {c["id"]: subset(cl[(b, c["id"])]["class"]) for c in cs} for b, cs in B.items()}
    json.dump(res, open(OUT + ".new", "w"), indent=1, default=str)
    os.replace(OUT + ".new", OUT)
    print("wrote", OUT, json.dumps(res["n"]), json.dumps(res["classes"]))


# -------------------------------------------------------------------------------------------------------- write
def _w(t):
    if not t["n"]:
        return "– (0)"
    lo, hi = t["wilson"]
    return f"{t['complete']}/{t['n']} ({100 * t['complete'] / t['n']:.1f}%; {100 * lo:.1f}–{100 * hi:.1f}%)"


def _p(p):
    return "–" if p is None else "<0.0001" if p < 0.0001 else f"{p:.4f}"


def _rows(label, st):
    L = []
    for s in ("import-time", "rest"):
        v, o = st[s]["visible"], st[s]["original"]
        m1, m2 = v["mcnemar"]["testmon"], v["mcnemar"]["namerts"]
        L.append(f"| {label} | {s} | {v['n_cases']} | " + " | ".join(_w(v["tools"][t]) for t in TOOLS) +
                 f" | {m1['n']}: {m1['both']}/{m1['valuerts_only']}/{m1['other_only']}/{m1['neither']}, p {_p(m1['p'])}"
                 f" | {m2['n']}: {m2['both']}/{m2['valuerts_only']}/{m2['other_only']}/{m2['neither']}, p {_p(m2['p'])}"
                 f" | {o['tools']['proviso']['complete']} / {o['tools']['testmon']['complete']} / {o['tools']['namerts']['complete']} |")
    return L


HEAD = ("| Benchmark | Subset | Cases | " + " | ".join(f"{NAME[t]} complete (Wilson 95%)" for t in TOOLS) +
        " | ValueRTS vs testmon: n: both/VR only/testmon only/neither, McNemar p | ValueRTS vs NameRTS: n: both/VR only/"
        "NameRTS only/neither, McNemar p | Original rule: complete ValueRTS / testmon / NameRTS |")
SEP = "|" + "---|" * (3 + len(TOOLS) + 3)


def write():
    r = json.load(open(OUT))
    L = [MARK, "## X4. The import-time split (exploratory; user, 2026-12-18; outside every Holm family, raw p only)", "",
         f"Written {r['written']} by `research/v2/stats_import.py` from stored rows, by PLAN.md section 5 (committed before "
         "computing). Complete: the visible rule (the original rule's counts in the last column). Import-time: "
         "`results/b1/IMPORT_TIME_RULE.md` as `import_split.py` applies it: a change is in the import-time subset when it "
         "changes module-level statements, class bodies, the decorators, signatures or defaults of a `def`, a class's "
         "decorators, bases or keywords, or adds or removes a `def`, class or file (class \"import-time only\" or \"both\"); "
         "the rest are \"function body only\", \"docstring/formatting only\" and \"no package source file\". Undecided "
         "changes (a package file that does not parse on one side) are in neither subset.", "",
         "**Counts.** " + "; ".join(
             f"{b}: {n} cases ({', '.join(f'{k} {v}' for k, v in sorted(r['classes'][b].items()))})"
             for b, n in r["n"].items()) + ".", ""]
    for b in ("B1", "B1b", "B3"):
        u = r["undecided"][b]
        if u:
            L.append(f"Undecided in {b} ({len(u)}): " + "; ".join(
                f"`{x['id']}` ({', '.join(x.get('unparsable') or []) or x.get('why', '')})" for x in u) + ".")
    L += ["", "### X4.1 B1 (breaking pairs, scenario S) and B1b (scenario R)", "", HEAD, SEP]
    L += _rows("B1", r["benchmarks"]["B1"]) + _rows("B1b", r["benchmarks"]["B1b"])
    L += ["", "### X4.2 B3 (counted cases, scenario A), overall and per project", "", HEAD, SEP]
    L += _rows("B3", r["benchmarks"]["B3"])
    for p, st in r["b3_projects"].items():
        L += _rows(f"B3 {p}", st)
    c = r["b3_causes"]
    L += ["", "### X4.3 B3: every incomplete case, one cause and one subset (visible rule)", "",
          "| Tool | Cause | Import-time | Rest | Undecided | All |", "|---|---|---|---|---|---|"]
    for e in c["table"]:
        a, b_, u = e.get("import-time", 0), e.get("rest", 0), e.get("undecided", 0)
        L.append(f"| {NAME[e['tool']]} | {e['cause']} | {a} | {b_} | {u} | {a + b_ + u} |")
    L += ["", "Cases (cause: the one holding most missed tests; mixed cases show every count):", ""]
    for e in sorted(c["cases"], key=lambda e: (e["tool"], e["cause"], e["id"])):
        cnt = ", ".join(f"{k} {v}" for k, v in (e["counts"] or {}).items())
        L.append(f"- {NAME[e['tool']]} `{e['id']}`: {e['cause']}; {e['subset']} ({e['class']})"
                 + (f"; mixed: {cnt}" if e["mixed"] else ""))
    if c["diagnosed_but_complete"]:
        L += ["", "Diagnosed earlier but complete under the current rows (not counted): " +
              "; ".join(f"{NAME[x['tool']]} `{x['id']}`" for x in c["diagnosed_but_complete"]) + "."]
    if c["unmatched_diagnoses"]:
        L += ["", "Stored diagnoses that match no counted case: " +
              "; ".join(f"{NAME[t]} `{k}`" for t, k in c["unmatched_diagnoses"]) + "."]
    L += ["", "### X4.4 Share of ValueRTS's advantage over testmon in the import-time subset", "",
          "| Benchmark | Import-time: VR only / testmon only (net) | Rest: VR only / testmon only (net) | Undecided (net) | "
          "Share of the net advantage in the import-time subset |", "|---|---|---|---|---|"]
    for b, s in r["share"].items():
        x, y, u = s["by_subset"]["import-time"], s["by_subset"]["rest"], s["by_subset"]["undecided"]
        sh = f"{100 * s['share_import_time']:.0f}%" if s["share_import_time"] is not None else f"– ({s['why_no_share']})"
        L.append(f"| {b} | {x['valuerts_only']} / {x['testmon_only']} ({x['net']:+d}) | {y['valuerts_only']} / "
                 f"{y['testmon_only']} ({y['net']:+d}) | {u['valuerts_only']} / {u['testmon_only']} ({u['net']:+d}) | {sh} |")
    L += ["", END]
    txt = open(STATS_MD).read()
    if MARK in txt:
        pre, rest = txt.split(MARK, 1)
        post = rest.split(END, 1)[1] if END in rest else ""
        txt = pre.rstrip() + "\n\n" + "\n".join(L) + post
    else:
        txt = txt.rstrip() + "\n\n" + "\n".join(L) + "\n"
    open(STATS_MD + ".new", "w").write(txt)
    os.replace(STATS_MD + ".new", STATS_MD)
    print("\n".join(L[:12]))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["compute"]:
        compute()
    elif a[:1] == ["write"]:
        write()
    else:
        sys.exit(__doc__)
