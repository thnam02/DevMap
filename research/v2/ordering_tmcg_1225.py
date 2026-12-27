"""ordering_tmcg_1225.py (user, night of 25 Dec): results/stats/ORDERING.md (and ordering.json) with testmon's rows from
the 24 Dec re-recordings. Exploratory, as ORDERING.md itself (PLAN.md section 13). Stored data only.

Everything as ordering.py wrote it (results/stats/ordering.json, 21 Dec) except testmon's entry in the cases whose pair
was re-recorded on 24 Dec (B1 datasette, B1b sphinx and pylint-4339, B3 sphinx): there testmon's selection is the
re-recording's (its selection side file, incl. testmon_always_added) and its caught failing tests come from the
re-recorded entry (missed_visible; missed beside), measured with ordering.py's own order/t1 functions, exactly as
paper_numbers_20261224.item9c computed them (whose old-selection check gave the stored T1 on 30 of 30). All other
tools and cases are the stored rows of ordering.json, unchanged. The report is ordering.report's.

  ordering_tmcg_1225.py check   output to /dev/shm/or1225 only
  ordering_tmcg_1225.py write   the current files kept as ORDERING.pre-tmcg-20261225.md / ordering.pre-tmcg-20261225.json
                                (refuses to overwrite them), then ORDERING.md and ordering.json written
  ordering_tmcg_1225.py rewrite the same from the kept 21 Dec copies (which must exist; they are not touched)
"""
import copy
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("check", "write", "rewrite"):
        sys.exit(__doc__)
    import paper_numbers_20261224 as PN
    import ordering as OR
    out = "/dev/shm/or1225" if mode == "check" else os.path.join(PN.RES, "stats")
    os.makedirs(out, exist_ok=True)
    src_js = os.path.join(PN.RES, "stats", "ordering.json")
    src_md = os.path.join(PN.RES, "stats", "ORDERING.md")
    keep = [(src_md, os.path.join(PN.RES, "stats", "ORDERING.pre-tmcg-20261225.md")),
            (src_js, os.path.join(PN.RES, "stats", "ordering.pre-tmcg-20261225.json"))]
    if mode == "write":
        for _, b in keep:
            if os.path.exists(b):
                sys.exit(f"{b} exists: not overwritten")
    if mode == "rewrite":   # the kept 21 Dec files are the source (ordering.json is already the regenerated one)
        if not all(os.path.exists(b) for _, b in keep):
            sys.exit("kept files missing: use write")
        src_md, src_js = keep[0][1], keep[1][1]
    PN.tm_selections()
    cases, _ = PN.load_paper()
    st = json.load(open(src_js))
    rows = st["cases"]
    old_cases = {(c["bench"], c["id"]): c for c in PN._ORIG_LOAD("v2.5.1")[0]}
    byk = {(c["bench"], c["row"]["id"], c["sc"]): c for c in cases if c["breaking"]}
    new_rows, rep, val = [], [], []
    for r in rows:
        c = byk.get((r.get("bench"), r.get("id"), r.get("sc")))
        if c is None or not c["tmcg"] or "tools" not in r:
            new_rows.append(r)
            continue
        oc = {**c, "row": old_cases[(c["bench"], c["id"])]["row"]}
        eo = PN._tm_order(oc, PN._tm_old_list(oc["row"], c["sc"]), OR)   # the old selection: must give the stored T1
        so = (r["tools"].get("testmon") or {}).get("orders", {})
        if eo is not None:
            val.append(all((so.get(k) or {}).get("T1") == v["T1"] for k, v in eo["orders"].items()))
        en = PN._tm_order(c, PN._tm_new_list(c, c["sc"]), OR)
        r2 = copy.deepcopy(r)
        if en is not None:
            en["source"] = "24 Dec re-recording (cwdguard-20261224)"
            r2["tools"]["testmon"] = en
        rep.append({"key": [r["bench"], r["project"], r["id"][:40], r["sc"]],
                    "old_T1_O1_file": (so.get("O1/file") or {}).get("T1"),
                    "new_T1_O1_file": None if en is None else en["orders"]["O1/file"]["T1"]})
        new_rows.append(r2)
    text, prim = OR.report(new_rows)
    note = (f"**Regenerated {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} by `research/v2/ordering_tmcg_1225.py "
            f"{mode}` (user, 25 Dec) with testmon's 24 Dec re-recordings** in {len(rep)} re-recorded cases (B1 "
            "datasette, B1b sphinx and pylint-4339, B3 sphinx): testmon's selection and caught tests from the "
            f"re-recording; check: the old selection recomputed this way gives the stored T1 in {sum(val)} of "
            f"{len(val)} of these cases. Every other tool and case: ordering.json of 21 Dec, unchanged. The version "
            "before this one: `ORDERING.pre-tmcg-20261225.md`.")
    s = text.split("\n")
    s[2:2] = ["**Scoring rule: the visible rule is the main scoring (a failing test counts as caught unless it is in "
              "the tool's `missed_visible`); the original rule (`missed`) is beside it in ordering.json "
              "(`T1_original`).**", "", note, ""]
    if mode == "write":
        for a, b in keep:
            shutil.copy2(a, b)
    js = os.path.join(out, "ordering.json")
    json.dump({"plan": "PLAN.md 13", "cases": new_rows, "primary": prim,
               "tmcg_20261225": {"rerecorded": rep, "old_selection_check": [sum(val), len(val)]}},
              open(js + ".new", "w"), default=str)
    os.replace(js + ".new", js)
    open(os.path.join(out, "ORDERING.md"), "w").write("\n".join(s))
    print(os.path.join(out, "ORDERING.md"), js, f"rerecorded {len(rep)} check {sum(val)}/{len(val)}")


if __name__ == "__main__":
    main()
