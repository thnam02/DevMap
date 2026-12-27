"""stats_final_20261227.py (user, 2026-12-27): stats_final.py, unchanged, on the same final rows with ONE testmon entry
added in memory: B1b pytest-dev__pytest-11125, scenario R, whose stored entry is "not installed"; the entry is the trial's
(results/b1b/testmon-11125-trial-20261227/result.json, score.testmon). No stored row and no earlier result file is changed.

  python stats_final_20261227.py control DIR   without the entry: must equal results/stats/stats_final.json
  python stats_final_20261227.py run DIR       with it -> results/stats/STATS_FINAL_20261227.md + .json
DIR: a scratch directory of the run's own."""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paper_numbers_20261224 as PN  # noqa: E402
import stats_final as SF  # noqa: E402

ID = "pytest-dev__pytest-11125"
TRIAL = os.path.join("results", "b1b", "testmon-11125-trial-20261227", "result.json")
ST = os.path.join(HERE, "results", "stats")
NEW = os.path.join(ST, "STATS_FINAL_20261227")
FAMILIES = ("main", "original", "sensitivity")
ADDED = {}


def add_entry():
    entry = json.load(open(os.path.join(HERE, TRIAL)))["score"]["testmon"]
    load = PN.load_paper

    def load_paper(rowset=None):
        cases, notes = load(rowset)
        if not ADDED:
            hit = [c for c in cases if c["bench"] == "B1b" and c["id"] == ID]
            assert len(hit) == 1 and hit[0]["sc"] == "R" and not hit[0].get("freeze")
            tools = hit[0]["row"]["R"]["tools"]
            assert tools["testmon"] == {"error": "not installed"}, tools["testmon"]
            assert "missed_visible" in entry and "missed" in entry and "error" not in entry
            ADDED.update(case=ID, scenario="R", source="research/v2/" + TRIAL, was=tools["testmon"],
                         entry=copy.deepcopy(entry))
            tools["testmon"] = copy.deepcopy(entry)
        return cases, notes
    PN.load_paper = load_paper


def b1b(cases):
    out = {}
    for lab, cs in (("breaking", [c for c in cases if c["bench"] == "B1b" and c["breaking"]]),
                    ("all", [c for c in cases if c["bench"] == "B1b"])):
        v = [x for x in (SF.value(c, "testmon") for c in cs) if x is not None and x["ok"] is not None]
        o = [x for x in (SF.value(c, "testmon", "original") for c in cs) if x is not None and x["ok"] is not None]
        sh = sorted(x["share"] for x in v if x["share"] is not None)
        out[lab] = {"cases": len(cs), "with_entry": len(v), "complete_main_rule": sum(x["ok"] for x in v),
                    "complete_original_rule": sum(x["ok"] for x in o), "share_n": len(sh),
                    "share_mean": sum(sh) / len(sh), "share_median": SF.statistics.median(sh)}
    return out


def differences(old, new):
    out = []
    for fam in FAMILIES:
        for k in sorted(set(old[fam]) | set(new[fam])):
            a, b = old[fam].get(k) or {}, new[fam].get(k) or {}
            if a != b:
                pa, pb = a.get("p_holm"), b.get("p_holm")
                out.append({"family": fam, "test": k, "n": [a.get("n"), b.get("n")], "p": [a.get("p"), b.get("p")],
                            "p_holm": [pa, pb], "decision_changes": (pa is not None and pa < 0.05) != (pb is not None and pb < 0.05)
                            or (pa is None) != (pb is None)})
    return out


def main(mode, d):
    SF.TMP = os.path.join("/dev/shm", f"st_final_20261227_{mode}")
    if mode == "run":
        assert not os.path.exists(NEW + ".md") and not os.path.exists(NEW + ".json")
        add_entry()
    SF.main(d)
    new = json.load(open(os.path.join(d, "stats_final.json")))
    old = json.load(open(os.path.join(ST, "stats_final.json")))
    dif = differences(old, new)
    if mode == "control":
        same = {k: old[k] == new[k] for k in (*FAMILIES, "exploratory", "counts", "descriptive", "family_sizes")}
        print("control equals stats_final.json:", all(same.values()), same)
        return
    assert ADDED
    new["added_entry"] = ADDED
    new["b1b_testmon"] = b1b(PN.STATE["cases"])
    new["against_stats_final_json"] = dif
    new["final_inputs"]["script"] = "research/v2/stats_final_20261227.py (stats_final.py unchanged)"
    e, x = ADDED["entry"], new["b1b_testmon"]
    md = open(os.path.join(d, "STATS_FINAL.md")).read().split("\n")
    note = ["", f"**One entry added (user, 2026-12-27).** As STATS_FINAL.md (25 Dec), plus testmon's entry for B1b "
            f"`{ID}`, scenario R (stored as \"not installed\"): {e['selected']:,} tests selected, {100 * e['time_share']:.1f}% "
            f"of test time, {len(e['missed_visible'])} failing tests missed (original rule {len(e['missed'])}), from "
            f"`{TRIAL}`. Written by `stats_final_20261227.py`, which runs `stats_final.py` unchanged. No stored row was changed."]
    md[1:1] = note
    md = "\n".join(md).rstrip("\n").split("\n")
    md += ["", "## Against STATS_FINAL.md (25 Dec)", "",
           "testmon on B1b, with the added entry:", "",
           "| Cases | n | complete, main rule | complete, original rule | share mean | share median |", "|---|---|---|---|---|---|"]
    for lab, v in x.items():
        md.append(f"| {lab} | {v['with_entry']} of {v['cases']} | {v['complete_main_rule']} | {v['complete_original_rule']} | "
                  f"{100 * v['share_mean']:.2f}% | {100 * v['share_median']:.2f}% |")
    md += ["", "Tests that change at all (every family; every other test is identical):", "",
           "| Family | Test | n | p | Holm p | decision changes |", "|---|---|---|---|---|---|"]
    for r in dif:
        md.append(f"| {r['family']} | {r['test']} | {r['n'][0]} → {r['n'][1]} | {SF._pv(r['p'][0])} → {SF._pv(r['p'][1])} | "
                  f"{SF._pv(r['p_holm'][0])} → {SF._pv(r['p_holm'][1])} | {'YES' if r['decision_changes'] else 'no'} |")
    for p, text in ((NEW + ".json", json.dumps(new, indent=1, default=str)), (NEW + ".md", "\n".join(md) + "\n")):
        with open(p + ".new", "w") as fh:
            fh.write(text)
        os.replace(p + ".new", p)
    print(json.dumps({"b1b": x, "changed": dif, "families": new["family_sizes"]}, indent=1))


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("control", "run"):
        sys.exit(__doc__)
    main(*sys.argv[1:])
