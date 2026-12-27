"""stats_final.py (user, 25 Dec 2026): the planned statistics (results/stats/PLAN.md part A: A1 McNemar, A2 Wilcoxon,
Holm main family with the end-to-end tests, original-rule family, A4 sensitivity) on the FINAL rows, written as
results/stats/STATS_FINAL.md + results/stats/stats_final.json. A new script, not an edit: stats_ab.py's own part_a and
write_a are called unchanged; STATS.md and stats.json are not touched. Stored data only: no tool or test is run, no row
or result file is changed; temporaries only under /dev/shm/st_final (removed at the end).

Final rows (one row per case of the paper's case set, stats_ab.load: B1 608, B1b 184, B3 322, held-out 300):
  ValueRTS  the v2.6.0 default rows (Track E, rerun-v2.6.0), as paper_numbers_20261224.load_paper;
  testmon   the 24 Dec re-recorded entries substituted (cwdguard-20261224), as load_paper;
  NameRTS   the final rows (isolated entry where the pair has one), as load_paper; EkstaP, traditional: counted entries.
End-to-end share (PLAN "Cost": (selection_s + test_s) / universe_s), the final tool's times:
  ValueRTS  B1 S: results/papercheck1224/e2e_final_rows.jsonl, block E20261224T092109Z (rc 0, warm rc 0),
            select.first_s (the first selection after a v2.6.2 recording) + the Track E row's test_s, over its universe_s
            (as TRACKF_E2E_FINAL.md's "ValueRTS v2.6.2, first selection after recording");
  testmon   B1 S: Track F's selection_s (trackf_e2e.last_ok of rows.jsonl + rows_makeup.jsonl); datasette's 52 from
            results/papercheck1224/tm_ds_timing_rows.jsonl block M20261224T184118Z; test_s from the re-recorded entry
            where re-recorded; over the v2.5.1 row's universe_s (as TRACKF_E2E_FINAL.md's testmon row);
  NameRTS, EkstaP, traditional rule  B1 S: their stored end-to-end share (end_to_end.ratio on the final row), the only
            times there are for these tools (inferred input; marked in the report);
  B1b, B3, held-out  no final-tool time for ValueRTS (Track E's selection times are timing_unusable; Track F and the
            E block time B1 S only): no end-to-end value, so those A2 e2e tests are not testable (PLAN: "a test that
            cannot be computed is reported as not testable and left out of the family").
Check: the ValueRTS and testmon medians / means are compared with trackf_e2e_final.json's.

  ~/proviso-work/venv-stats/bin/python stats_final.py OUTDIR    (OUTDIR/STATS_FINAL.md, OUTDIR/stats_final.json)
  env STATS_FINAL_NBOOT=N overrides the resamples (tests only; the report states the number used)
"""
from __future__ import annotations

import copy
import json
import os
import shutil
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paper_numbers_20261224 as PN  # noqa: E402
import stats_ab as SA  # noqa: E402
import trackf_e2e as TE  # noqa: E402

RES = SA.RES
TMP = "/dev/shm/st_final"
PC = os.path.join(RES, "papercheck1224")
E_BLOCK, M_BLOCK = "E20261224T092109Z", "M20261224T184118Z"
VR_FINAL = "ValueRTS v2.6.2, first selection after recording"
TM_FINAL = "testmon (24 Dec re-recorded rows; datasette re-timed in this block)"
STORED_E2E = ("namerts", "ekstap", "traditional")
FINAL = {}   # (B1 key) -> {"proviso": share, "testmon": share}
INFO = {}


def jl(p):
    return [json.loads(x) for x in open(p) if x.strip()]


def build_final(cases):
    eb = {b["block"]: b for b in jl(os.path.join(PC, "e2e_final_blocks.jsonl"))}
    mb = {b["block"]: b for b in jl(os.path.join(PC, "tm_ds_timing_blocks.jsonl"))}
    assert not eb[E_BLOCK].get("discarded") and not mb[M_BLOCK].get("discarded")
    first = {x["key"]: x for x in jl(os.path.join(PC, "e2e_final_rows.jsonl"))
             if x["block"] == E_BLOCK and x["select"].get("rc") == 0 and x["warm"].get("rc") == 0}
    tds = {x["key"]: x for x in jl(os.path.join(PC, "tm_ds_timing_rows.jsonl")) if x.get("ok") and x["block"] == M_BLOCK}
    tf = TE.last_ok(["rows.jsonl", "rows_makeup.jsonl"])
    c26 = {f"b1/{c['project']}/{c['id']}/S": c for c in cases if c["bench"] == "B1"}
    c25 = {f"b1/{c['project']}/{c['id']}/S": c for c in PN._ORIG_LOAD("v2.5.1")[0] if c["bench"] == "B1"}

    def ent(c, t):
        return (((c or {}).get("row") or {}).get("S") or {}).get("tools", {}).get(t)
    miss = []
    for k, c6 in sorted(c26.items()):
        c5, d, f = c25.get(k), tf.get(k) or {}, first.get(k)
        p6, tmn = ent(c6, "proviso"), ent(c6, "testmon")
        u6, u5 = c6["row"].get("universe_s"), (c5 or {}).get("row", {}).get("universe_s")
        et, q = d.get("testmon"), tds.get(k)
        out = {}
        if f and p6 and p6.get("test_s") is not None and u6:
            out["proviso"] = (f["select"]["first_s"] + p6["test_s"]) / u6
        if et and tmn and tmn.get("test_s") is not None and u5:
            sel = q["select"]["selection_s"] if q else et["selection_s"]
            out["testmon"] = (sel + tmn["test_s"]) / u5
        if len(out) < 2:
            miss.append(k)
        FINAL[k] = out
    js = json.load(open(os.path.join(RES, "trackf_e2e_final.json")))["all"]
    chk = {}
    for t, n in (("proviso", VR_FINAL), ("testmon", TM_FINAL)):
        v = [x[t] for x in FINAL.values() if t in x]
        chk[t] = {"n": len(v), "median": round(statistics.median(v), 6), "mean": round(statistics.mean(v), 6),
                  "stored_n": js[n]["n"], "stored_median": round(js[n]["median"], 6), "stored_mean": round(js[n]["mean"], 6)}
        chk[t]["equal"] = (chk[t]["n"] == chk[t]["stored_n"] and abs(chk[t]["median"] - chk[t]["stored_median"]) < 1e-9
                           and abs(chk[t]["mean"] - chk[t]["stored_mean"]) < 1e-9)
    INFO.update({"items": len(FINAL), "missing": miss, "e_block_items": len(first), "m_block_items": len(tds),
                 "check_against_trackf_e2e_final_json": chk})


def value(c, tool, rule="visible", od=False):
    v = PN.value(c, tool, rule, od)   # final rows; e2e None
    if v is None:
        return None
    e2e = None
    if c["bench"] == "B1" and c["sc"] == "S":
        k = f"b1/{c['project']}/{c['id']}/S"
        if tool in ("proviso", "testmon"):
            e2e = FINAL.get(k, {}).get(tool)
        elif tool in STORED_E2E:
            o = PN._ORIG_VALUE(c, tool, rule, od)
            e2e = None if o is None else o.get("e2e")
    return {**v, "e2e": e2e}


def decisions(old, new):
    out = []
    for fam in ("main", "original", "sensitivity"):
        for k in sorted(set(old[fam]) | set(new[fam])):
            a, b = old[fam].get(k) or {}, new[fam].get(k) or {}
            pa, pb = a.get("p_holm"), b.get("p_holm")
            sa = None if pa is None else pa < 0.05
            sb = None if pb is None else pb < 0.05
            if sa != sb:
                out.append({"family": fam, "test": k, "stats_md_p_holm": pa, "final_p_holm": pb,
                            "stats_md": {None: "not testable", True: "significant", False: "not significant"}[sa],
                            "final": {None: "not testable", True: "significant", False: "not significant"}[sb]})
    return out


def _pv(p):
    return "–" if p is None else ("<0.0001" if p < 1e-4 else f"{p:.4f}")


def main(outdir):
    t0 = time.time()
    if os.environ.get("STATS_FINAL_NBOOT"):
        SA.NBOOT = int(os.environ["STATS_FINAL_NBOOT"])
    shutil.rmtree(TMP, ignore_errors=True)
    os.makedirs(TMP)
    os.makedirs(outdir, exist_ok=True)
    PN.install()
    cases, _ = PN.load_paper()
    build_final(cases)
    SA.value = value
    SA.OUT = TMP
    SA._VIS.clear()
    SA.part_a("v2.6.0")   # writes TMP/stats.json and TMP/STATS.md (stats_ab's own write_a)
    res = json.load(open(os.path.join(TMP, "stats.json")))
    md = open(os.path.join(TMP, "STATS.md")).read().split("\n")
    old = json.load(open(os.path.join(RES, "stats", "stats.json")))
    dec = decisions(old, res)
    # B1 ValueRTS vs testmon in the narrower families, for the report
    M = res["main"]
    k = "A1 B1 ValueRTS vs testmon"
    no_e2e = {x: v["p"] for x, v in M.items() if v.get("p") is not None and " e2e " not in x}
    tm_e2e = dict(no_e2e, **{x: v["p"] for x, v in M.items() if v.get("p") is not None and x == "A2 B1 e2e ValueRTS vs testmon"})
    alt = {"share only (no e2e test)": {"size": len(no_e2e), "p_holm": SA.holm(no_e2e).get(k)},
           "share + B1 e2e ValueRTS vs testmon only": {"size": len(tm_e2e), "p_holm": SA.holm(tm_e2e).get(k)}}
    e2e_keys = [x for x in M if x.startswith("A2 ") and " e2e " in x]
    res["final_inputs"] = {
        "script": "research/v2/stats_final.py", "nboot": SA.NBOOT,
        "rows": "paper_numbers_20261224.load_paper: Track E rerun-v2.6.0 base; testmon cwdguard-20261224 substituted; "
                "NameRTS final rows; EkstaP/traditional counted entries",
        "load_paper_state": {"testmon_substituted": dict(PN.STATE["tm"]), "missing_v26": dict(PN.STATE["missing_v26"]),
                             "namerts_isolated": dict(PN.STATE["nr"]), "namerts_unusable": dict(PN.STATE["nr_unusable"]),
                             "other_fields_differ": PN.STATE["differ"], "tm_new_rows_unused": PN.STATE["tm_new_rows_unused"]},
        "e2e": INFO, "e2e_tests": {x: {"n": M[x].get("n"), "testable": M[x]["testable"], "p": M[x].get("p"),
                                       "p_holm": M[x].get("p_holm")} for x in e2e_keys},
        "b1_testmon_alt_families": alt, "decision_changes_vs_stats_md": dec,
        "stats_md_family_sizes": old["family_sizes"]}
    res["written"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    res["rowset"] = "final"
    # ------------------------------------------------------------------------------------------- the md
    O = res["original"]
    out, in_main = [], False
    st = res["final_inputs"]["load_paper_state"]
    ch = INFO["check_against_trackf_e2e_final_json"]
    for line in md:
        if line.startswith("# Statistics on the headline comparisons"):
            out += ["# Statistics on the headline comparisons (final rows)", "",
                    "**Scoring rule: the visible rule (`missed_visible`) is the main figure; the original rule (`missed`) "
                    "beside it in brackets [orig. …] in the main A1 tables, and in full in its own Holm family below.**"]
            continue
        if line.startswith("Written "):
            line = line.replace("by `research/v2/stats_ab.py a`", "by `research/v2/stats_final.py` (stats_ab.py's own "
                                "part_a and write_a, unchanged, on the final rows)")
            if SA.NBOOT != 10000:
                line += f" **TEST RUN: {SA.NBOOT} resamples.**"
        if line.startswith("**Rows.**"):
            line = ("**Rows (final).** The paper's case set (stats_ab.load: B1 608 pairs, B1b 184, B3 322, held-out 300), "
                    "one row per case as paper_numbers_20261224.load_paper reads it: **ValueRTS** = the v2.6.0 default "
                    "rows (Track E, `rerun-v2.6.0`), whose selections equal the final tool's (cases without one: "
                    f"{sum(st['missing_v26'].values())}); **testmon** = the 24 Dec re-recorded entries substituted "
                    "(cwdguard-20261224: " + ", ".join(f"{a} {b}" for a, b in st["testmon_substituted"].items())
                    + f"; other fields differing from the counted row: {len(st['other_fields_differ'])}; B1 dask's 2 short "
                    "pairs as recorded); **NameRTS** = the final rows (isolated entry where the pair has one: "
                    + ", ".join(f"{a} {b}" for a, b in st["namerts_isolated"].items()) + "); **EkstaP, traditional "
                    "rule** = the counted entries. A tool entry that did not run or has an error is left out of that "
                    "tool's pairs.")
        if line.startswith("**Definitions.**"):
            out.append(line.replace("End-to-end share: (selection time + selected-test time) / universe time "
                                    "(END_TO_END.md); ValueRTS with its cold call including the per-base part (B3: its "
                                    "cold call).", "End-to-end share: (selection time + selected-test time) / universe "
                                    "time (PLAN \"Cost\"); final times, see below."))
            out += ["", "**End-to-end, final times** (B1 scenario S only): ValueRTS = the first selection after a v2.6.2 "
                    f"recording (`results/papercheck1224/e2e_final_rows.jsonl`, block {E_BLOCK}, "
                    f"{INFO['e_block_items']} items, `select.first_s`) + the Track E row's `test_s`, over its `universe_s`; "
                    "testmon = Track F's selection time (datasette's 52: `tm_ds_timing_rows.jsonl`, block "
                    f"{M_BLOCK}, {INFO['m_block_items']} items) + the re-recorded `test_s`, over the v2.5.1 row's "
                    "`universe_s` (as `results/trackf_e2e_final.json`; check: ValueRTS median/mean "
                    f"{100 * ch['proviso']['median']:.2f}% / {100 * ch['proviso']['mean']:.2f}% n {ch['proviso']['n']}, "
                    f"testmon {100 * ch['testmon']['median']:.2f}% / {100 * ch['testmon']['mean']:.2f}% n "
                    f"{ch['testmon']['n']}; equal to the json: {ch['proviso']['equal'] and ch['testmon']['equal']}). "
                    "**Inferred input:** NameRTS, EkstaP and the traditional rule have no final-condition time; their "
                    "B1 end-to-end shares are their stored ones (`end_to_end.ratio` on the final row; the traditional "
                    "rule has no selection time), set against ValueRTS's final time. **B1b, B3 and held-out have no "
                    "final-tool end-to-end time** (Track E's selection times are timing_unusable; the final timing "
                    "block covers B1 S only), so their A2 end-to-end tests are not testable and are not in the family "
                    "(PLAN section 2, Holm). PLAN's \"cold incl. base\" variant is not used: the final tool's first "
                    "selection after a recording is the timed final setting (TRACKF_E2E_FINAL.md)."]
            continue
        if line.startswith("**Holm families.**"):
            line += (f" STATS.md (v2.5.1 rows, stored times): main {old['family_sizes']['main']}, original "
                     f"{old['family_sizes']['original']}, sensitivity {old['family_sizes']['sensitivity']}. The main "
                     f"family here is the plan's family (A1 + A2 share + A2 e2e) on the final rows: the "
                     f"{sum(1 for x in e2e_keys if not M[x]['testable'])} e2e tests without a final time are not testable.")
        if line.startswith("## A1. Safety") or line.startswith("### A1, B3 per project"):
            in_main = True
        elif line.startswith("### A1 under the original rule") or line.startswith("## A2"):
            in_main = False
        if in_main and line.startswith("| A1 "):
            cells = line.split(" | ")
            key = cells[0][2:]
            o = O.get(key + " (original rule)") or {}
            if o.get("n") and (M.get(key) or {}).get("n") and len(cells) == 8:
                cells[3] += f" [orig. {o['valuerts_complete']}]"
                cells[4] += f" [orig. {o['other_complete']}]"
                cells[-1] = cells[-1][:-2] + f" [orig. {_pv(o.get('p_holm'))}] |"
            line = " | ".join(cells)
        out.append(line)
    L = ["", "## Final against STATS.md", "",
         f"Main family: {res['family_sizes']['main']} testable tests here (STATS.md {old['family_sizes']['main']}); "
         f"original rule {res['family_sizes']['original']} ({old['family_sizes']['original']}); sensitivity "
         f"{res['family_sizes']['sensitivity']} ({old['family_sizes']['sensitivity']}).", "",
         "A2 end-to-end tests of the plan on the final rows:", "", "| Test | n | testable | p | Holm p | STATS.md Holm p |",
         "|---|---|---|---|---|---|"]
    for x in e2e_keys:
        L.append(f"| {x} | {M[x].get('n', 0)} | {'yes' if M[x]['testable'] else 'no'} | {_pv(M[x].get('p'))} | "
                 f"{_pv(M[x].get('p_holm'))} | {_pv((old['main'].get(x) or {}).get('p_holm'))} |")
    L += ["", f"A1 B1 ValueRTS vs testmon (visible): raw p {_pv(M[k].get('p'))}, Holm {_pv(M[k].get('p_holm'))} in this "
          f"family ({res['family_sizes']['main']} tests); STATS.md {_pv(old['main'][k].get('p_holm'))} "
          f"({old['family_sizes']['main']} tests). Narrower families, for comparison only: "
          + "; ".join(f"{a}: {v['size']} tests, Holm {_pv(v['p_holm'])}" for a, v in alt.items()) + ".", "",
          "Tests whose decision at 0.05 after Holm differs from STATS.md (every family):", ""]
    if dec:
        L += ["| Family | Test | STATS.md Holm p | final Holm p | STATS.md | final |", "|---|---|---|---|---|---|"]
        for d in dec:
            L.append(f"| {d['family']} | {d['test']} | {_pv(d['stats_md_p_holm'])} | {_pv(d['final_p_holm'])} | "
                     f"{d['stats_md']} | {d['final']} |")
    else:
        L.append("None.")
    text = "\n".join(out).rstrip("\n") + "\n" + "\n".join(L) + "\n"
    mdp, jsp = os.path.join(outdir, "STATS_FINAL.md"), os.path.join(outdir, "stats_final.json")
    for p in (mdp, jsp):
        if os.path.exists(p):
            sys.exit(f"{p} exists: keep a dated copy first")
    res["seconds"] = round(time.time() - t0)
    json.dump(res, open(jsp + ".new", "w"), indent=1, default=str)
    os.replace(jsp + ".new", jsp)
    open(mdp + ".new", "w").write(text)
    os.replace(mdp + ".new", mdp)
    shutil.rmtree(TMP, ignore_errors=True)
    print("wrote", mdp, jsp, res["seconds"], "s; family", res["family_sizes"], "; decision changes", len(dec))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
