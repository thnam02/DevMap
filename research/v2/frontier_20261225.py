"""frontier_20261225.py (user, 2026-12-25): the paper's main figure and table, results/FRONTIER_20261225.md (+ .json).
Stored rows only: no tool, test or recording is run, no row or result file is changed.

Per benchmark (B1 S, B1b, B3, held-out S, B1c) and per tool (ValueRTS, ValueRTS with order-in-file, testmon, NameRTS,
EkstaP, pytest-impacted default and no-dep-files, traditional rule):
  - breaking cases with a scored entry, complete cases, cases with no failing test selected (visible rule; original
    rule beside);
  - share of test time, mean and median, over the cases the tool ran;
  - the same two share figures on the common set (the cases where every tool has a share), with its size.

Rows (B1, B1b, B3, held-out: the paper's case set, as paper_numbers_20261224.load_paper builds it):
  ValueRTS          the v2.6.0 default rows (Track E, rerun-v2.6.0), whose selections equal the final tool's;
  testmon           the counted entry, the 24 Dec re-recordings substituted (B1 datasette, B1b sphinx + pylint-4339,
                    B3 sphinx; regen_tmcg_20261224.transplant), as PAPER_NUMBERS_20261224;
  NameRTS           the final rows (namerts_final: isolated entry where the pair has a usable one, else single-process);
  EkstaP, traditional rule: the counted entries (traditional selects on ValueRTS's map);
  ValueRTS order-in-file: Track E's v2.6.0+order rows (rerun-v2.6.0-orderinfile; stats_causes.rerun_row), the row's
                    `proviso` entry (the v2.6.2 order-in-file replay still running is not read);
  pytest-impacted   results/impacted/rows.jsonl (cloud rows, pulled 25 Dec, 138bd3a3f), per (bench, id, config) the
                    last row without an error; scenario S (B1, held-out), R (B1b), A (B3; summary A.b3 for the original
                    rule and the share, A.impacted.missed_visible for the visible rule); its stored failing set is
                    checked against the case's (differences counted and reported).
  B1c               the frozen rows (results/b1c/freeze_20261224.json through b1c_score_20261224.load, line-checked)
                    plus the later rounds' rows, chosen exactly as b1c_other_tools_20261225.py chooses them (its
                    later_lines; b1c_score_20261224.later_rows and descr_case); ValueRTS there is the scored
                    proviso-v2.6.2 row; share on core pairs, as the scoring.
Definitions: stats_ab.value (both rules) through paper_numbers_20261224.value / nosel ("no failing test selected":
every failing test missed, namerts_final.tally's definition); B3 by its visible view (b3._vis_view) and summary.
Breaking cases: B1 S and held-out S the pairs whose scenario S has failing tests, B1b and B3 every case (each is
breaking by construction), B1c the frozen breaking label. Share: B1, held-out, B1b, B3 over every case of the
benchmark the tool ran; B1c over the core pairs.

  ~/proviso-work/venv-stats/bin/python frontier_20261225.py run OUT.json OUT.md
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402

import paper_numbers_20261224 as PN  # noqa: E402
import stats_ab as SA  # noqa: E402
import stats_causes as SC  # noqa: E402

RES = os.path.join(HERE, "results")
IMP_ROWS = os.path.join(RES, "impacted", "rows.jsonl")
TOOLS = ["proviso", "order", "testmon", "namerts", "ekstap", "impacted:default", "impacted:no-dep-files", "traditional"]
NAME = {"proviso": "ValueRTS", "order": "ValueRTS order-in-file", "testmon": "testmon", "namerts": "NameRTS",
        "ekstap": "EkstaP", "impacted:default": "pytest-impacted (default)",
        "impacted:no-dep-files": "pytest-impacted (no-dep-files)", "traditional": "traditional rule"}
BENCHES = ["B1 S", "B1b", "B3", "held-out S", "B1c"]
IMP_BENCH = {"B1": "b1", "B1b": "b1b", "B3": "b3", "held-out": "heldout"}
SRC = {
    "proviso": "Track E rerun-v2.6.0 rows (stats_causes.rerun_row): the v2.6.0 default entry",
    "order": "Track E rerun-v2.6.0-orderinfile rows: their `proviso` entry (v2.6.0 + order-in-file)",
    "testmon": "counted entry; the 24 Dec re-recordings substituted (cwdguard-20261224, regen_tmcg_20261224.transplant)",
    "namerts": "namerts_final rows: isolated entry where usable, else the stored single-process entry",
    "ekstap": "counted entry (Track E rerun-v2.6.0 row)",
    "impacted:default": "results/impacted/rows.jsonl, config default",
    "impacted:no-dep-files": "results/impacted/rows.jsonl, config no-dep-files",
    "traditional": "counted entry (Track E rerun-v2.6.0 row; selects on ValueRTS's map)",
}
SRC_B1C = {
    "proviso": "frozen scored ValueRTS row (proviso-v2.6.2), FREEZE_20261224",
    "testmon": "frozen scored testmon row, FREEZE_20261224",
    "traditional": "frozen scored ValueRTS row's traditional entry",
    "order": "results/b1c/<project>/more.jsonl, last ok order row per pair",
    "impacted:default": "results/b1c/<project>/more.jsonl, last ok pytest-impacted default row per pair",
    "impacted:no-dep-files": "results/b1c/<project>/more.jsonl, last ok pytest-impacted no-dep-files row per pair",
    "namerts": "results/b1c/<project>/tools-nrek.jsonl, last ok row per pair (single-process)",
    "ekstap": "results/b1c/<project>/tools-nrek.jsonl, last ok row per pair",
}


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def r4(x):
    return None if x is None else round(float(x), 4)


# ============================================================================================ pytest-impacted rows
def impacted_rows():
    best, counts = {}, collections.Counter()
    for raw in open(IMP_ROWS):
        if not raw.strip():
            continue
        r = json.loads(raw)
        b, cfg = r.get("bench"), r.get("config", "default")
        if "harness_error" in r:
            counts[(b, cfg, "harness_error")] += 1
            continue
        if r.get("error"):
            counts[(b, cfg, "error")] += 1
            best.setdefault((b, str(r["id"]), cfg), None)
            continue
        counts[(b, cfg, "ok rows")] += 1
        best[(b, str(r["id"]), cfg)] = r
    return best, counts


def imp_value(c, cfg, IMP, chk):
    r = IMP.get((IMP_BENCH[c["bench"]], str(c["id"]), cfg))
    if not r:
        return None
    sc = c["sc"]
    x = r.get(sc) or {}
    e = x.get("impacted")
    if not isinstance(e, dict) or "error" in e or e.get("did_not_run"):
        return None
    fail = set(x.get("failing") or [])
    cf = set(((c["row"].get(sc) or {}).get("failing")) or [])
    chk[f"{c['bench']} {cfg}: failing set equal"] += fail == cf
    chk[f"{c['bench']} {cfg}: failing set differs"] += fail != cf
    mv, mo = set(e.get("missed_visible", e.get("missed")) or []), set(e.get("missed") or [])
    if c["bench"] == "B3":
        s = x.get("b3") or {}
        okv = (not (mv & fail)) if fail else None
        oko = s.get("all_broken_selected", (not (mo & fail)) if fail else None)
        share = None if s.get("pct_time") is None else s["pct_time"] / 100
    else:   # as stats_ab.value: complete = the entry's missed list empty (B1b's 9 cases without a stored failing list too)
        okv = None if ("missed_visible" not in e and "missed" not in e) else not mv
        oko = None if "missed" not in e else not mo
        share = e.get("time_share")
    return {"ok_v": okv, "ok_o": oko, "nosel_v": (fail <= mv) if fail else None,
            "nosel_o": (fail <= mo) if fail else None, "share": share}


# ============================================================================================ order-in-file rows
def order_value(c, chk):
    o = SC.rerun_row(c, "rerun-v2.6.0-orderinfile")
    if o is None:
        return None
    sc = c["sc"]
    if c["bench"] == "B3":
        import b3
        vis = b3._vis_view(o).get("proviso")
        orig = (o.get("b3") or {}).get("proviso")
        if vis is None or orig is None:
            return None
        fail = set((o.get("A") or {}).get("failing") or [])
        cf = set((c["row"].get("A") or {}).get("failing") or [])
        chk[f"B3 order: failing set {'equal' if fail == cf else 'differs'}"] += 1
        return {"ok_v": vis.get("all_broken_selected"), "ok_o": orig.get("all_broken_selected"),
                "nosel_v": vis.get("none_broken_selected"), "nosel_o": orig.get("none_broken_selected"),
                "share": None if vis.get("pct_time") is None else vis["pct_time"] / 100}
    x = o.get(sc) or {}
    e = (x.get("tools") or {}).get("proviso")
    if not isinstance(e, dict) or "error" in e or e.get("did_not_run"):
        return None
    fail = set(x.get("failing") or [])
    cf = set(((c["row"].get(sc) or {}).get("failing")) or [])
    chk[f"{c['bench']} order: failing set {'equal' if fail == cf else 'differs'}"] += 1
    mv = e.get("missed_visible", e.get("missed"))
    mo = e.get("missed")
    # as stats_ab.value: complete = the entry's missed list empty (whether or not a failing list is stored)
    return {"ok_v": None if mv is None else not mv,
            "ok_o": None if mo is None else not mo,
            "nosel_v": (fail <= set(mv or [])) if fail and mv is not None else None,
            "nosel_o": (fail <= set(mo or [])) if fail and mo is not None else None,
            "share": e.get("time_share")}


# ============================================================================================ the paper's tools
def pn_value(c, t):
    v, o = PN.value(c, t, "visible"), PN.value(c, t, "original")
    if v is None:
        return None
    return {"ok_v": v["ok"], "ok_o": None if o is None else o["ok"], "nosel_v": PN.nosel(c, t, "visible"),
            "nosel_o": PN.nosel(c, t, "original"), "share": v.get("share")}


def summarize(vals, brk_ids, share_ids, common):
    """vals: {case key: value or None}."""
    b = [vals[k] for k in brk_ids if vals.get(k) is not None and vals[k]["ok_v"] is not None]
    bo = [vals[k] for k in brk_ids if vals.get(k) is not None and vals[k]["ok_o"] is not None]
    sh = [vals[k]["share"] for k in share_ids if vals.get(k) is not None and vals[k]["share"] is not None]
    shc = [vals[k]["share"] for k in common]
    f = lambda xs: {"n": len(xs), "mean": r4(np.mean(xs)) if xs else None,  # noqa: E731
                    "median": r4(np.median(xs)) if xs else None}
    return {"breaking_cases": len(brk_ids), "breaking_scored": len(b), "complete": sum(1 for x in b if x["ok_v"]),
            "no_failing_selected": sum(1 for x in b if x["nosel_v"]),
            "breaking_scored_original": len(bo), "complete_original": sum(1 for x in bo if x["ok_o"]),
            "no_failing_selected_original": sum(1 for x in bo if x["nosel_o"]),
            "share": f(sh), "share_common": f(shc)}


def bench_block(name, keys, brk, share_ids, vals, src, extra=None):
    common = [k for k in share_ids if all(vals[t].get(k) is not None and vals[t][k]["share"] is not None
                                          for t in TOOLS)]
    d = {"cases": len(keys), "breaking_cases": len(brk), "share_cases": len(share_ids), "common_set": len(common),
         "tools": {}, "sources": src}
    for t in TOOLS:
        d["tools"][NAME[t]] = summarize(vals[t], brk, share_ids, common)
    if extra:
        d.update(extra)
    return d


def paper_benches():
    PN.install()
    cases, _ = PN.load_paper()
    IMP, icounts = impacted_rows()
    chk = collections.Counter()
    sets = {"B1 S": "B1", "B1b": "B1b", "B3": "B3", "held-out S": "held-out"}
    out, imp_ran = {}, {}
    for bn, b in sets.items():
        cs = [c for c in cases if c["bench"] == b]
        keys = [(c["project"], str(c["id"]), c["sc"]) for c in cs]
        vals = {t: {} for t in TOOLS}
        src_n = collections.defaultdict(collections.Counter)
        for c, k in zip(cs, keys):
            for t in TOOLS:
                if t == "order":
                    v = order_value(c, chk)
                elif t.startswith("impacted:"):
                    v = imp_value(c, t.split(":", 1)[1], IMP, chk)
                else:
                    v = pn_value(c, t)
                vals[t][k] = v
                if v is not None:
                    if t == "testmon":
                        src_n[t]["24 Dec re-recording" if c.get("tmcg") else "stored recording"] += 1
                    elif t == "namerts":
                        src_n[t]["isolated" if (c.get("nr_iso") or {}).get(c["sc"]) else "single-process"] += 1
                    else:
                        src_n[t]["rows"] += 1
        brk = [k for c, k in zip(cs, keys) if (c["breaking"] if b in ("B1", "held-out") else True)]
        src = {NAME[t]: {"rows": SRC[t], "entries_by_source": dict(src_n[t])} for t in TOOLS}
        ib = IMP_BENCH[b]
        ran = {}
        for cfg in ("default", "no-dep-files"):
            ran[cfg] = {"case_set_pairs_with_entry": sum(1 for k in keys if vals[f"impacted:{cfg}"].get(k) is not None),
                        "case_set_pairs": len(keys),
                        "rows_ok": icounts.get((ib, cfg, "ok rows"), 0), "rows_error": icounts.get((ib, cfg, "error"), 0),
                        "rows_harness_error": icounts.get((ib, cfg, "harness_error"), 0)}
        imp_ran[bn] = ran
        out[bn] = bench_block(bn, keys, brk, keys, vals, src, {"pytest_impacted_ran": ran})
    return out, dict(chk), imp_ran


def b1c_bench():
    import b1c_other_tools_20261225 as OT
    S = OT.S
    fz, cases, _fl, _g = S.load(os.path.join(RES, "b1c", "freeze_20261224.json"), HERE)
    lines, meta = OT.later_lines(fz)
    more, nrek = S.later_rows(fz, lines, "more"), S.later_rows(fz, lines, "nrek")
    S.stats_ab()   # B1c makes no timing claim: end-to-end ratio off (as the scoring)
    keys = [(c["project"], str(c["id"]), "S") for c in cases]
    vals = {t: {} for t in TOOLS}
    t_b1c = {"impacted:default": "impacted:default", "impacted:no-dep-files": "impacted:no-dep-files"}
    for c, k in zip(cases, keys):
        for t in TOOLS:
            tt = t_b1c.get(t, t)
            dc = S.descr_case(c, tt, more, nrek)
            if dc is None:
                vals[t][k] = None
                continue
            v, o = SA.value(dc, tt, "visible"), SA.value(dc, tt, "original")
            if v is None:
                vals[t][k] = None
                continue
            fail = set(dc["row"]["S"].get("failing") or [])
            e = dc["row"]["S"]["tools"][tt]
            mv = set(e.get("missed_visible") or []) & fail
            mo = set(e.get("missed") or []) & fail
            vals[t][k] = {"ok_v": v["ok"], "ok_o": None if o is None else o["ok"],
                          "nosel_v": (fail <= mv) if fail and "missed_visible" in e else None,
                          "nosel_o": (fail <= mo) if fail and "missed" in e else None,
                          "share": v.get("share") if c["part"] == "core" else None}
    brk = [k for c, k in zip(cases, keys) if c["breaking"]]
    core = [k for c, k in zip(cases, keys) if c["part"] == "core"]
    src = {NAME[t]: {"rows": SRC_B1C[t], "entries": sum(1 for k in keys if vals[t].get(k) is not None)} for t in TOOLS}
    ran = {cfg: {"case_set_pairs_with_entry": sum(1 for k in keys if vals[f"impacted:{cfg}"].get(k) is not None),
                 "case_set_pairs": len(keys)} for cfg in ("default", "no-dep-files")}
    later = {f: {k: m.get(k) for k in ("rows", "sha256", "bytes")} for f, m in meta.items()}
    return bench_block("B1c", keys, brk, core, vals, src, {"pytest_impacted_ran": ran, "later_round_files": later})


def run(js, md):
    if os.path.exists(js) or os.path.exists(md):
        sys.exit(f"refused: {js} or {md} exists")
    res = {"written": now(), "script_sha256": hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest(),
           "impacted_rows_sha256": hashlib.sha256(open(IMP_ROWS, "rb").read()).hexdigest()}
    res["benches"], res["checks"], res["pytest_impacted_ran"] = paper_benches()
    res["benches"]["B1c"] = b1c_bench()
    res["pytest_impacted_ran"]["B1c"] = res["benches"]["B1c"]["pytest_impacted_ran"]
    json.dump(res, open(js + ".new", "w"), indent=1, sort_keys=True, default=str)
    os.replace(js + ".new", js)
    write(res, md, os.path.basename(js))


def pct(x):
    return "-" if x is None else f"{100 * x:.1f}%"


def write(res, md, jsname):
    L = ["# Frontier: completeness and share of test time, every tool and benchmark (25 December 2026)", "",
         "**Scoring rule: the visible rule is the main scoring (`missed_visible` empty: complete); the original rule "
         "(`missed` empty) is shown beside it in brackets.**", "",
         f"Written {res['written']} by `research/v2/frontier_20261225.py` (numbers: `{jsname}`). Stored rows only: no "
         "tool, test or recording run; no row changed. Descriptive; no test. Rows per benchmark and tool are listed "
         "under each table (where every cell comes from).", "",
         "Columns: breaking cases with a scored entry (of the benchmark's breaking cases); complete; no failing test "
         "selected (every failing test missed); share of test time mean / median over the cases the tool ran (n); the "
         "same on the common set (the cases where every one of the eight tools has a share; its size in the heading).",
         ""]
    for bn in BENCHES:
        d = res["benches"][bn]
        L += [f"## {bn}", "",
              f"Cases {d['cases']}; breaking {d['breaking_cases']}; cases for the share {d['share_cases']}"
              + (" (core pairs)" if bn == "B1c" else "") + f"; **common set {d['common_set']}**.", "",
              "| tool | breaking scored | complete | no failing test selected | share mean / median (n) | "
              f"common set ({d['common_set']}) mean / median |", "|---|---|---|---|---|---|"]
        for t in TOOLS:
            s = d["tools"][NAME[t]]
            L.append(f"| {NAME[t]} | {s['breaking_scored']} of {s['breaking_cases']} | {s['complete']} "
                     f"({s['complete_original']}) | {s['no_failing_selected']} ({s['no_failing_selected_original']}) | "
                     f"{pct(s['share']['mean'])} / {pct(s['share']['median'])} ({s['share']['n']}) | "
                     f"{pct(s['share_common']['mean'])} / {pct(s['share_common']['median'])} |")
        L += ["", "Where each row comes from:", ""]
        for t in TOOLS:
            sd = d["sources"][NAME[t]]
            extra = sd.get("entries_by_source") or ({"entries": sd["entries"]} if "entries" in sd else {})
            L.append(f"- {NAME[t]}: {sd['rows']}" + (f" ({', '.join(f'{k} {v}' for k, v in extra.items())})" if extra else ""))
        L.append("")
    L += ["## pytest-impacted: pairs each configuration ran", "",
          "Not in any paper table before this file. Case-set pairs with an entry (of the benchmark's cases); rows as "
          "written in results/impacted/rows.jsonl (ok / error / harness error) beside.", "",
          "| benchmark | configuration | case-set pairs with an entry | rows ok / error / harness error |", "|---|---|---|---|"]
    for bn in BENCHES:
        for cfg, r in res["pytest_impacted_ran"][bn].items():
            rows = (f"{r['rows_ok']} / {r['rows_error']} / {r['rows_harness_error']}" if "rows_ok" in r
                    else "B1c rows: more.jsonl")
            L.append(f"| {bn} | {cfg} | {r['case_set_pairs_with_entry']} of {r['case_set_pairs']} | {rows} |")
    L += ["", "## Checks", ""]
    L += [f"- {k}: {v}" for k, v in sorted(res["checks"].items())] or ["- none"]
    open(md + ".new", "w").write("\n".join(L) + "\n")
    os.replace(md + ".new", md)
    print(md)


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[1] != "run":
        sys.exit(__doc__)
    run(sys.argv[2], sys.argv[3])
