"""causes_regen_1225.py (user, night of 25 Dec): regenerate results/stats/CAUSES_ALL_TOOLS.md and
AFFECTED_VS_FAILING.md (with their JSON) with the re-recorded testmon rows of 24 Dec, everything else as the current
files have it.

The current files come from causes_regen_1224.py -> papercheck1224_item2.py write (the rows of stats_ab.load("v2.5.1"),
NameRTS's final rows substituted, PART8_PLAIN=1, stats_causes.py 547d15b66). This script runs the same pipeline with one
change: in every case whose pair was re-recorded on 24 Dec (stats_tmcg_20261224.new_rows(): B1 datasette 52, B1b
sphinx 85 + pylint-4339, B3 sphinx 84), the testmon entries are those of the re-recording
(regen_tmcg_20261224.transplant, as paper_numbers_20261224.load_paper does; a redo case whose testmon status said "not"
gets stats_tmcg_20261224.MARK). ValueRTS, EkstaP, NameRTS final rows and the cause rules are unchanged. Stored data only.

testmon's new incomplete cases that stats_causes classes "not diagnosed" get the 24 Dec read-only diagnosis
(paper_numbers_20261224.NEW_MISS_CAUSES, NIGHT_WATCH_1221.md 2026-12-24T08:01Z) listed beside, in a closing section.

  causes_regen_1225.py keep    the current files copied to *.pre-tmcg-20261225.* (refuses to overwrite one)
  causes_regen_1225.py check   the whole run, output to /dev/shm/cr1225 only
  causes_regen_1225.py write   results/stats/CAUSES_ALL_TOOLS.md, AFFECTED_VS_FAILING.md and their JSON
"""
import copy
import json
import os
import shutil
import sys
import time

os.environ.setdefault("PART8_PLAIN", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "stats")
KEEP = [("CAUSES_ALL_TOOLS.md", "CAUSES_ALL_TOOLS.pre-tmcg-20261225.md"),
        ("AFFECTED_VS_FAILING.md", "AFFECTED_VS_FAILING.pre-tmcg-20261225.md"),
        ("explore_part8_causes.namerts_final.json", "explore_part8_causes.namerts_final.pre-tmcg-20261225.json"),
        ("explore_part8_affected.namerts_final.json", "explore_part8_affected.namerts_final.pre-tmcg-20261225.json"),
        ("papercheck1224_item2.json", "papercheck1224_item2.pre-tmcg-20261225.json")]
TMP = "/dev/shm/cr1225"
RULE = ("**Scoring rule: the visible rule is the main scoring (`missed_visible`); the original rule (`missed`) is beside "
        "it where a table gives both.**")


def keep():
    for a, b in KEEP:
        if os.path.exists(os.path.join(OUT, b)):
            sys.exit(f"{b} exists: not overwritten")
    for a, b in KEEP:
        shutil.copy2(os.path.join(OUT, a), os.path.join(OUT, b))
        print(os.path.join(OUT, b))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "keep":
        return keep()
    if mode not in ("check", "write"):
        sys.exit(__doc__)
    if mode == "write":
        for _, b in KEEP:
            if not os.path.exists(os.path.join(OUT, b)):
                sys.exit(f"{b} missing: run keep (and commit it) first")
    sys.path.insert(0, HERE)
    sys.argv = ["papercheck1224_item2.py", "write"]   # item2's write pipeline (NameRTS final rows substituted)
    import papercheck1224_item2 as PI
    import stats_ab as SA
    import stats_causes as SC
    import stats_affected as SF
    import stats_tmcg_20261224 as TM
    import regen_tmcg_20261224 as RT
    import paper_numbers_20261224 as PN   # NEW_MISS_CAUSES only (its import sets nothing used here)
    SA.load = PI.load   # paper_numbers' import wrapped SA.load / SA.value: item2's loader is the base here
    if mode == "check":
        os.makedirs(TMP, exist_ok=True)
        SC.JS, SC.MD = os.path.join(TMP, "explore_part8_causes.namerts_final.json"), os.path.join(TMP, "CAUSES_ALL_TOOLS.md")
        SF.JS, SF.MD = os.path.join(TMP, "explore_part8_affected.namerts_final.json"), os.path.join(TMP, "AFFECTED_VS_FAILING.md")
        PI.INFO = os.path.join(TMP, "papercheck1224_item2.json")
    NR = TM.new_rows()
    stat = {"substituted": 0, "redo_marked": 0, "other_fields_differ": 0, "new_rows_unused": 0}
    base_load, cache, seen = PI.load, {}, set()

    def load(rowset="v2.5.1"):
        if rowset in cache:
            return cache[rowset]
        cases, notes = base_load(rowset)
        orig = {(c["bench"], c["id"]): c["row"] for c in PI._ORIG_LOAD(rowset)[0]}   # before NameRTS substitution
        out = []
        for c in cases:
            k = (c["bench"], c["id"])
            if k not in NR:
                out.append(c)
                continue
            seen.add(k)
            row = copy.deepcopy(c["row"])
            if TM._strip(NR[k]) != TM._strip(orig[k]):
                stat["other_fields_differ"] += 1
            RT.transplant(c["bench"], row, NR[k], count=False)
            sc = c["sc"]
            st = (row.get(sc) or {}).get("rescore_status") or {}
            if c.get("redo") and isinstance(st.get("testmon"), str) and st["testmon"].startswith("not"):
                row[sc]["rescore_status"]["testmon"] = TM.MARK
                stat["redo_marked"] += 1
            stat["substituted"] += 1
            stat[f"substituted {c['bench']}"] = stat.get(f"substituted {c['bench']}", 0) + 1
            out.append({**c, "row": row})
        stat["new_rows_unused"] = sum(1 for k in NR if k not in seen)
        notes = {**notes, "rows": (notes.get("rows", "") + "; testmon: 24 Dec re-recordings substituted").lstrip("; ")}
        cache[rowset] = (out, notes)
        return out, notes

    SA.load = load
    PI.load = load
    PI.main()
    note = (f"**Regenerated {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} by `research/v2/causes_regen_1225.py "
            f"{mode}` (user, 25 Dec) with testmon's 24 Dec re-recordings** substituted in {stat['substituted']} cases "
            "(B1 datasette, B1b sphinx and pylint-4339, B3 sphinx; regen_tmcg_20261224.transplant); ValueRTS, EkstaP, "
            "NameRTS final rows and the cause rules (stats_causes.py) unchanged. The version before this one: "
            "`{kept}`.")
    extra = ["", "## testmon's new incomplete cases: the 24 Dec read-only diagnosis beside", "",
             "stats_causes classes cases it cannot match to a stored diagnosis \"not diagnosed\". For testmon's cases "
             "that are incomplete only with the re-recorded rows, the read-only check of the new databases "
             "(NIGHT_WATCH_1221.md 2026-12-24T08:01Z) found:", ""]
    extra += [f"- {b} {i}: {why}" for (b, i), why in PN.NEW_MISS_CAUSES.items()]
    for md, kept in ((SC.MD, KEEP[0][1]), (SF.MD, KEEP[1][1])):
        s = open(md).read().split("\n")
        s[2:2] = [RULE, "", note.replace("{kept}", kept), ""]
        if md == SC.MD:
            s += extra
        open(md, "w").write("\n".join(s) + "\n")
    info = json.load(open(PI.INFO))
    info["tmcg_20261225"] = stat
    json.dump(info, open(PI.INFO, "w"), indent=1, default=str)
    print(json.dumps(stat))


if __name__ == "__main__":
    main()
