"""namerts_paired.py (user, 2026-12-23): with NameRTS's final rows (namerts_final.py: the isolated entry where the pair
has one, else the stored single-process entry), recompute PAPER_CHECKS's paired tests of ValueRTS against NameRTS for
B1, B1b and B3 (rowset v2.6.0, stats_ab.load, the paper's case set): A1 complete cases (McNemar, stats_ab.a1, visible
rule) and A2 share of test time (Wilcoxon signed-rank, stats_ab.a2). ValueRTS's values are unchanged (stats_ab.value);
only NameRTS's entry is replaced where an isolated one exists. Stored rows are not changed (copies of the cases).

Also: the scenarios run in both modes (counted cases whose pair has an isolated record for that scenario besides the
stored single-process entry) and how many differ, separately for "both produced a selection" (selected test files, or
the selected count where a side has no file list) and "only one did" (one side did not run).

Check first: NameRTS's value computed from an entry here equals stats_ab.value on every stored entry (B3 included,
where stats_ab reads the row's per-tool summary); the run stops if not.

(2026-12-25) Held-out added now that its isolation has finished (results/cloud/nriso/heldout-*.json; machine "cloud",
no timing claim): A2 only, as stats_ab.part_a (held-out is in the cost family, not the safety family), every pair in
scenario S, with and without fsspec (standing decision); the scenarios run in both modes too. The rule line at the top.

  python namerts_paired.py   -> results/stats/NAMERTS_PAIRED.md, results/stats/namerts_paired.json"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "results", "stats")
BENCHES = ("B1", "B1b", "B3", "held-out")
A1_BENCHES = ("B1", "B1b", "B3")   # (2026-12-25) held-out has no A1 in stats_ab.part_a
HO_NOFS = "held-out without fsspec"


def nr_value(c, e, SA):
    """stats_ab.value(c, "namerts") with NameRTS's entry e for the case's scenario (visible rule)."""
    if c["bench"] != "B3":
        c2 = dict(c)
        r2 = dict(c["row"])
        x2 = dict(r2.get(c["sc"]) or {})
        x2["tools"] = {**(x2.get("tools") or {}), "namerts": e}
        r2[c["sc"]] = x2
        c2["row"] = r2
        v = SA.value(c2, "namerts")
        return None if v is None else {"ok": v["ok"], "share": v["share"]}
    # B3: stats_ab reads the row's summary (b3._vis_view): all_broken_selected under missed_visible, pct_time
    if not isinstance(e, dict) or "error" in e or e.get("did_not_run") or e.get("selected") is None:
        return None
    fail = set(((c["row"].get("A") or {}).get("failing")) or [])
    mv = e.get("missed_visible")
    if mv is None:
        mv = e.get("missed")
    ok = None if not fail or mv is None else not (set(mv) & fail)
    return {"ok": ok, "share": e.get("time_share")}


def main():
    import paper_checks as PC
    import stats_ab as SA
    import namerts_final as NF
    import nriso_compare as NC
    PC.with_rowset("v2.6.0")
    cs = SA.load("v2.6.0")   # paper_checks.load_v26: the v2.6.0 rows (Track E) in the v2.5.1 case set, as PAPER_CHECKS item 4
    cs = cs[0] if isinstance(cs, tuple) else cs
    cs = [c for c in cs if c["bench"] in BENCHES]
    ps, _ = NC.pairs()
    idx = NF.iso_index(ps, NC.memory_skipped())

    # check: this file's NameRTS value on the stored entries = stats_ab.value
    bad = []
    for c in cs:
        stored = ((c["row"].get(c["sc"]) or {}).get("tools") or {}).get("namerts")
        a = SA.value(c, "namerts")
        a = None if a is None else {"ok": a["ok"], "share": a["share"]}
        b = nr_value(c, stored, SA)
        if a != b and not (a and b and a["ok"] == b["ok"] and a["share"] is not None and b["share"] is not None
                           and abs(a["share"] - b["share"]) < 1e-6):
            bad.append((c["bench"], c["project"], c["id"], c["sc"], a, b))
    if bad:
        print(f"CHECK FAILED: {len(bad)} cases where the recomputed stored value differs from stats_ab.value", bad[:5])
        sys.exit(1)

    final, both = [], {b: {"run_both": 0, "both_sel": 0, "both_sel_differ": 0, "both_sel_differ_miss": 0,
                           "one_only": 0, "iso_only": 0, "single_only": 0, "neither": 0} for b in BENCHES}
    for c in cs:
        sc = c["sc"]
        stored = ((c["row"].get(sc) or {}).get("tools") or {}).get("namerts")
        iso = NF.find_iso(idx, c["bench"], c["project"], str(c["id"]))
        ie = (iso or {}).get(sc) if iso else None
        use = ie if NF.usable(ie) else stored
        c2 = copy.copy(c)
        c2["_nr_final"] = nr_value(c, use, SA)
        final.append(c2)
        if iso and sc in iso:
            s = both[c["bench"]]
            s["run_both"] += 1
            ui, us = NF.usable(ie), NF.usable(stored)
            if ui and us:
                s["both_sel"] += 1
                # the stored single-process entries keep counts, not the selected tests: a scenario differs when
                # the selected test count or the selected file count differs
                d = (ie.get("selected"), ie.get("files")) != (stored.get("selected"), stored.get("files"))
                s["both_sel_differ"] += d
                s["both_sel_differ_miss"] += d and set(ie.get("missed_visible") or []) != set(stored.get("missed_visible") or [])
            elif ui or us:
                s["one_only"] += 1
                s["iso_only" if ui else "single_only"] += 1
            else:
                s["neither"] += 1

    orig_value = SA.value

    def value(c, tool, rule="visible", od=False):
        if tool == "namerts" and "_nr_final" in c and rule == "visible" and not od:
            v = c["_nr_final"]
            return None if v is None else {**v, "e2e": None}
        return orig_value(c, tool, rule, od)
    SA.value = value
    res = {}
    try:
        for b in BENCHES + (HO_NOFS,):
            if b == HO_NOFS:
                sub_f = [c for c in final if c["bench"] == "held-out" and c["project"] != "fsspec"]
                sub_s = [c for c in cs if c["bench"] == "held-out" and c["project"] != "fsspec"]
            else:
                sub_f = [c for c in final if c["bench"] == b]
                sub_s = [c for c in cs if c["bench"] == b]
            if b not in A1_BENCHES:
                res[b] = {"a2_final": SA.a2(sub_f, "namerts", "share", label=f"A2 {b} share ValueRTS vs NameRTS (final)"),
                          "a2_stored": SA.a2(sub_s, "namerts", "share", label=f"A2 {b} share ValueRTS vs NameRTS (stored)")}
                if b in both:
                    res[b]["both_modes"] = both[b]
                continue
            # A1 as stats_ab.part_a: B1 on its breaking pairs only ("safety"), B1b and B3 on every case
            saf_f = [c for c in sub_f if c["breaking"]] if b == "B1" else sub_f
            saf_s = [c for c in sub_s if c["breaking"]] if b == "B1" else sub_s
            res[b] = {"a1_final": SA.a1(saf_f, "namerts", label=f"A1 {b} ValueRTS vs NameRTS (final)"),
                      "a1_stored": SA.a1(saf_s, "namerts", label=f"A1 {b} ValueRTS vs NameRTS (stored)"),
                      "a2_final": SA.a2(sub_f, "namerts", "share", label=f"A2 {b} share ValueRTS vs NameRTS (final)"),
                      "a2_stored": SA.a2(sub_s, "namerts", "share", label=f"A2 {b} share ValueRTS vs NameRTS (stored)"),
                      "both_modes": both[b]}
    finally:
        SA.value = orig_value

    pc = lambda v: "—" if v is None else f"{100 * v:.1f}%"  # noqa: E731
    L = ["# ValueRTS against NameRTS with NameRTS's final rows: paired tests and runs in both modes", "",
         "**Scoring rule: missed_visible (the visible rule) is the main figure; the original rule (missed) beside it "
         "in brackets where shown. The tests below are on the visible rule only (the original-rule family is "
         "stats_ab's).**", "",
         "Generated by `research/v2/namerts_paired.py` (user, 2026-12-23). NameRTS's entry per counted case is the final "
         "one of results/stats/NAMERTS_FINAL.md (isolated where the pair has an isolated selection, else the stored "
         "single-process entry); ValueRTS's is unchanged. Rowset v2.6.0 (stats_ab.load), visible rule. A1: complete "
         "cases, McNemar exact (stats_ab.a1); A2: share of test time, Wilcoxon signed-rank (stats_ab.a2). "
         "*Stored* repeats the test with every NameRTS entry single-process (the PAPER_CHECKS.md figures).", "",
         "## A1: complete cases", "",
         "| Bench | NameRTS rows | Cases | ValueRTS / NameRTS complete | ValueRTS only / NameRTS only | p |",
         "|---|---|---|---|---|---|"]
    for b in A1_BENCHES:
        for k, lab in (("a1_stored", "stored"), ("a1_final", "final")):
            a = res[b][k]
            L.append(f"| {b} | {lab} | {a['n']} | {a.get('valuerts_complete')} / {a.get('other_complete')} | "
                     f"{a.get('valuerts_only')} / {a.get('other_only')} | {a.get('p'):.3g} |" if a["n"] else
                     f"| {b} | {lab} | 0 | — | — | — |")
    L += ["", "## A2: share of test time", "",
          "| Bench | NameRTS rows | Cases | Median ValueRTS / NameRTS | Mean ValueRTS / NameRTS | Lower / equal / higher "
          "| p |", "|---|---|---|---|---|---|---|"]
    for b in BENCHES + (HO_NOFS,):
        for k, lab in (("a2_stored", "stored"), ("a2_final", "final")):
            a = res[b][k]
            L.append(f"| {b} | {lab} | {a['n']} | {pc(a.get('valuerts_median'))} / {pc(a.get('other_median'))} | "
                     f"{pc(a.get('valuerts_mean'))} / {pc(a.get('other_mean'))} | {a.get('lower')} / {a.get('equal')} / "
                     f"{a.get('higher')} | {a.get('p'):.3g} |" if a["n"] else f"| {b} | {lab} | 0 | — | — | — | — |")
    L += ["", "## Scenarios run in both modes (counted cases)", "",
          "A scenario is run in both modes when its pair has an isolated record for that scenario besides the stored "
          "single-process entry. *Both produced a selection*: they differ when the selected test files differ (the "
          "selected test count or selected file count, since the stored single-process entries keep counts, not the "
          "selected tests; in brackets, those whose visible-rule misses also differ). *Only one did*: one mode did not "
          "run. A1 uses B1's breaking pairs only and every B1b and B3 case, as stats_ab.part_a; held-out (every pair, "
          "scenario S) has A2 only, as stats_ab.part_a, pooled with and without fsspec.", "",
          "| Bench | Run in both modes | Both produced a selection | of which differ | Only one did (isolated only / "
          "single-process only) | Neither |", "|---|---|---|---|---|---|"]
    for b in BENCHES:
        s = res[b]["both_modes"]
        L.append(f"| {b} | {s['run_both']} | {s['both_sel']} | {s['both_sel_differ']} "
                 f"({s['both_sel_differ_miss']} with different misses) | {s['one_only']} ({s['iso_only']} / {s['single_only']}) "
                 f"| {s['neither']} |")
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "NAMERTS_PAIRED.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    json.dump(res, open(os.path.join(OUT, "namerts_paired.json"), "w"), indent=1, default=str)
    print("\n".join(L))


if __name__ == "__main__":
    main()
