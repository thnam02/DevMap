"""b3_mapcommit_identity.py (user, 2026-12-18): read-only. The 31 B3 rows whose instance map was recorded again
(results/audit/b3_mapcommit.json), selected with every switch off at the map's own commit (Track C's records: the 6
sample rows in v26eval/b3, the other 25 in v26eval_mapcommit/b3), against the stored v2.5.1 row.
Each row is "not comparable" (the stored row's own map no longer exists): neither matched nor failed. Listed per row:
selected (new / stored), raw tests only in the stored selection and only in the new one, the verdict (complete = no
visible miss, the main rule; the original rule beside).
Stop rule (user): a row stops when its verdict differs from the stored v2.5.1 verdict (complete against incomplete),
or the selected count differs by more than 1% of the universe; smaller differences are listed.
  b3_mapcommit_identity.py -> results/audit/b3_mapcommit_identity.json and .md; exit 3 on a stop
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
TP = re.compile(r"/[^/\s\[\]]+/trees/[^/\s\[\]]+")


def det(n):
    return TP.sub("<tree>", n)


def main():
    import b3_missdiag as MD
    rows = {}
    for f in sorted(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl"))):
        for l in open(f):
            if l.strip():
                r = json.loads(l)
                rows[r["id"]] = r
    ids = [i for x in json.load(open(os.path.join(RES, "audit", "b3_mapcommit.json"))) if x["verdict"] == "passes"
           for i in x["rows"]]
    out, stops, pending, noselect = [], [], [], []
    for i in ids:
        r = rows[i]
        if not (r.get("status") == "ok" and isinstance(r.get("A"), dict) and "tools" in r["A"]):
            noselect.append(i)   # not reproduced: no stored ValueRTS selection to compare
            continue
        name = re.sub(r"[^A-Za-z0-9_.-]+", "_", i) + ".json"
        rec = None
        for d in ("v26eval", "v26eval_mapcommit"):
            p = os.path.join(W, d, "b3", name)
            if os.path.exists(p):
                x = json.load(open(p))
                if x.get("base_commit_used") and x.get("base_commit_stored"):
                    rec = (d, x)
        if rec is None:
            pending.append(i)
            continue
        d, x = rec
        off = x["A"]["off"]
        st = r["A"]["tools"]["proviso"]
        sraw = (json.load(open(os.path.join(MD.case_dir(r), "A_selections.json"))) or {}).get("proviso", "missing")
        nraw = off.get("raw")
        U = r.get("universe") if isinstance(r.get("universe"), int) else len(r.get("universe") or [])
        so = no = None
        if sraw not in (None, "missing") and nraw is not None:
            a, b = {det(n) for n in sraw}, {det(n) for n in nraw}
            so, no = sorted(a - b), sorted(b - a)
        sel_n, sel_s = off["score"].get("selected"), st.get("selected")
        v_n = "complete" if not off["score"].get("missed_visible") else "incomplete"
        v_s = "complete" if not st.get("missed_visible") else "incomplete"
        e = {"id": i, "counted": bool(r.get("reproduced")) and (r.get("inclusion") or {}).get("included", True),
             "record": d, "map_commit": x["base_commit_used"], "row_commit": x["base_commit_stored"],
             "selected_new": sel_n, "selected_stored": sel_s, "universe": U,
             "selected_diff_pct_universe": None if not U or sel_n is None or sel_s is None else round(100 * abs(sel_n - sel_s) / U, 3),
             "full_new": nraw is None, "full_stored": sraw is None,
             "stored_only": so, "new_only": no, "verdict_new": v_n, "verdict_stored": v_s,
             "missed_original_stored": len(st.get("missed") or []),
             "status": "not comparable: the stored row's own map no longer exists (instance map re-recorded 12-14/15)"}
        why = []
        if v_n != v_s:
            why.append(f"verdict {v_s} -> {v_n}")
        if e["selected_diff_pct_universe"] is not None and e["selected_diff_pct_universe"] > 1:
            why.append(f"selected {sel_s} -> {sel_n} ({e['selected_diff_pct_universe']}% of the universe {U})")
        if (nraw is None) != (sraw is None):
            why.append("full suite on one side")
        if why:
            e["stop"] = why
            stops.append(f"{i}: {'; '.join(why)}")
        out.append(e)
    json.dump({"rows": out, "stops": stops, "pending": pending, "no_stored_selection": noselect}, open(os.path.join(RES, "audit", "b3_mapcommit_identity.json"), "w"), indent=1)
    L = ["# B3 rows on a re-recorded instance map: every switch off at the map's own commit against the stored v2.5.1 row",
         "", "Written by `research/v2/b3_mapcommit_identity.py` (read-only). Each row is **not comparable**: the stored "
         "row's own map no longer exists (instance map re-recorded 12-14/15); neither matched nor failed. Stop rule "
         "(user): a verdict change (complete against incomplete, visible rule) or a selected difference above 1% of "
         "the universe.", "",
         f"Rows {len(ids)}: no stored selection (not reproduced) {len(noselect)}; compared {len(out)}, not yet run {len(pending)}; raw selection equal {sum(1 for e in out if e['stored_only'] == [] and e['new_only'] == [])}; "
         f"stops {len(stops)}.", "",
         "| Row | Counted | Selected new / stored | % of universe | Only stored | Only new | Verdict new / stored |",
         "|---|---|---|---|---|---|---|"]
    for e in out:
        L.append(f"| {e['id'][:70]} | {'yes' if e['counted'] else 'no'} | {e['selected_new']} / {e['selected_stored']} | "
                 f"{e['selected_diff_pct_universe']} | {'-' if e['stored_only'] is None else len(e['stored_only'])} | "
                 f"{'-' if e['new_only'] is None else len(e['new_only'])} | {e['verdict_new']} / {e['verdict_stored']}"
                 f"{' **STOP**' if 'stop' in e else ''} |")
    L += ["", "Full suite on both sides shows `-` for the only-stored / only-new counts.", "",
          "No stored selection (not reproduced, nothing to compare): " + (", ".join(noselect) or "none") + "."]
    if stops:
        L += ["", "Stops:"] + [f"- {s}" for s in stops]
    open(os.path.join(RES, "audit", "b3_mapcommit_identity.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[4:6]))
    for s in stops:
        print("STOP", s)
    sys.exit(3 if stops else 0)


if __name__ == "__main__":
    main()
