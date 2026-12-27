"""ordering_followup_tmcg_1226.py (user, 26 Dec): results/stats/ORDERING_FOLLOWUP.md (and ordering_followup.json) with
testmon's 24 Dec re-recorded selections in both parts. Exploratory, as the follow-up itself (PLAN.md section 13). Stored
data only; ordering_followup.py and ordering.py are run unchanged, through two substitutions.

Part 1 of ordering_followup.py recomputes B1b's cases from ordering.py's cases(); parts 2 and 3 read ordering.json, which
ordering_tmcg_1225.py regenerated on 24/25 Dec with testmon's re-recorded entries. Here, in part 1, for the B1b cases
whose pair was re-recorded on 24 Dec (paper_numbers_20261224.load_paper's tmcg cases: sphinx and pylint-4339), testmon's
entry (tools.testmon: missed_visible, missed, validity) is the re-recorded one and testmon's selection (testmon and
testmon_always_added) is read from the re-recording's selection side file (paper_numbers_20261224.TM_SEL), as
ordering_tmcg_1225.py / paper_numbers_20261224._tm_order did for ordering.json. Base durations, failing tests, ValueRTS
and every other case: as ordering.py reads them, unchanged.

  check-old   the same path with the old inputs (the counted row's testmon entry and its own selection file, part 2/3
              from ordering.pre-tmcg-20261225.json) to /dev/shm/of1226/old, compared byte for byte with the stored
              ORDERING_FOLLOWUP.md (c9bb63b92) and ordering_followup.json (8f2b45377)
  check       the new inputs (re-recorded testmon in part 1, the current ordering.json) to /dev/shm/of1226/new
  write       as check, then the current files kept as ORDERING_FOLLOWUP.pre-tmcg-20261226.md /
              ordering_followup.pre-tmcg-20261226.json (kept copies that already exist must equal the current files)
              and the new ones copied into results/stats
"""
import contextlib
import copy
import io
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SHM = "/dev/shm/of1226"
OLD_MD, OLD_JS = "c9bb63b92", "8f2b45377"


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("check-old", "check", "write"):
        sys.exit(__doc__)
    import paper_numbers_20261224 as PN
    import ordering as O
    import ordering_followup as F
    stats = os.path.join(PN.RES, "stats")
    keep = [(os.path.join(stats, "ORDERING_FOLLOWUP.md"), os.path.join(stats, "ORDERING_FOLLOWUP.pre-tmcg-20261226.md")),
            (os.path.join(stats, "ordering_followup.json"),
             os.path.join(stats, "ordering_followup.pre-tmcg-20261226.json"))]
    if mode == "write":   # the kept copies may already exist (committed first) only if equal to the current files
        for a, b in keep:
            if os.path.exists(b) and open(a, "rb").read() != open(b, "rb").read():
                sys.exit(f"{b} exists and differs from {a}: not overwritten")
    PN.tm_selections()
    pcases, _ = PN.load_paper()
    old_rows = {(c["bench"], c["id"]): c["row"] for c in PN._ORIG_LOAD("v2.5.1")[0]}
    byk = {(c["bench"], c["row"]["id"], c["sc"]): c for c in pcases if c["breaking"] and c["tmcg"] and c["bench"] == "B1b"}

    orig_cases, orig_sel_of = O.cases, O.sel_of
    subst = []

    def cases():
        out = []
        for c in orig_cases():
            k = (c["bench"], c["row"]["id"], c["sc"])
            pc = byk.get(k)
            if pc is None:
                out.append(c)
                continue
            sc = c["sc"]
            if mode == "check-old":
                src = old_rows[(pc["bench"], pc["id"])]
                f = ((src.get(sc) or {}).get("selections") or {}).get("file")
            else:
                src = pc["row"]
                f = PN.TM_SEL.get((pc["bench"], pc["id"], sc))
            row = copy.deepcopy(c["row"])
            x = row[sc]
            e = ((src.get(sc) or {}).get("tools") or {}).get("testmon")
            x.setdefault("tools", {})
            if e is None:
                x["tools"].pop("testmon", None)
            else:
                x["tools"]["testmon"] = copy.deepcopy(e)
            x["selections"] = {**(x.get("selections") or {}), "_tm_file": f}
            c2 = {**c, "row": row}
            # base durations as ordering_tmcg_1225 used them (the paper row's base) must be the ones read here
            b_here, b_pn = O.base_outcomes(c2)[1], O.base_outcomes(pc)[1]
            subst.append({"key": [c["project"], c["row"]["id"][:40], sc], "selection_file": f,
                          "base_same": b_here == b_pn,
                          "total_same": ((x["tools"].get("run_all") or {}).get("test_s")
                                         == ((pc["row"][sc].get("tools") or {}).get("run_all") or {}).get("test_s"))})
            out.append(c2)
        return out

    def sel_of(rel, key):
        if isinstance(rel, dict) and "_tm_file" in rel and key in ("testmon", "testmon_always_added"):
            return orig_sel_of(rel["_tm_file"], key) if rel["_tm_file"] else "missing"
        return orig_sel_of(rel, key)

    O.cases, O.sel_of = cases, sel_of
    sub = {"check-old": "old", "check": "new", "write": "write"}[mode]
    out = os.path.join(SHM, sub)
    os.makedirs(out, exist_ok=True)
    src_js = os.path.join(stats, "ordering.pre-tmcg-20261225.json" if mode == "check-old" else "ordering.json")
    shutil.copy2(src_js, os.path.join(out, "ordering.json"))
    F.OUT = out
    with contextlib.redirect_stdout(io.StringIO()):
        F.main()
    md, js = os.path.join(out, "ORDERING_FOLLOWUP.md"), os.path.join(out, "ordering_followup.json")
    nsub = len(subst)
    bad = [s for s in subst if not (s["base_same"] and s["total_same"])]
    print(f"part 1 B1b cases with testmon substituted: {nsub}; base/total differing from the paper row: {len(bad)}")
    if mode == "check-old":
        for path, commit, name in ((md, OLD_MD, "ORDERING_FOLLOWUP.md"), (js, OLD_JS, "ordering_followup.json")):
            stored = subprocess.run(["git", "show", f"{commit}:research/v2/results/stats/{name}"], cwd=HERE,
                                    capture_output=True, check=True).stdout
            print(f"{name}: {'identical' if open(path, 'rb').read() == stored else 'DIFFERS'} to {commit}")
        return
    # consistency of the two parts: part 1's testmon / ValueRTS T1 against ordering.json's (the source of parts 2, 3)
    oj = {(r.get("bench"), r.get("id"), r.get("sc")): r for r in json.load(open(os.path.join(out, "ordering.json")))["cases"]}
    p = json.load(open(js))
    agree, n, dis = 0, 0, []
    for r in p["part1_b1b"]:
        o = oj.get(("B1b", r["id"], r["sc"]))
        if not o or "tools" not in o:
            continue
        for tool, tk, og in (("testmon", "testmon", "O1"), ("valuerts", "v2.6.0", "O2")):
            for g in ("file", "test"):
                a = r[f"{tool}_{g}"]["T1"]
                b = ((o["tools"].get(tk) or {}).get("orders", {}).get(f"{og}/{g}") or {}).get("T1")
                if b is None and a is None:
                    continue
                n += 1
                if a is not None and b is not None and abs(a - b) < 1e-12:
                    agree += 1
                else:
                    dis.append([r["project"], r["id"][:40], r["sc"], tool, g, a, b])
    print(f"part 1 T1 equal to ordering.json's: {agree} of {n}")
    for d in dis[:20]:
        print("  differs:", d)
    note = (f"**Regenerated {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} by "
            f"`research/v2/ordering_followup_tmcg_1226.py {mode}` (user, 26 Dec) with testmon's 24 Dec re-recordings "
            f"in both parts.** Parts 2 and 3: the current `ordering.json` (ordering_tmcg_1225.py, 24 Dec re-recordings "
            f"in 171 cases). Part 1: in the {nsub} re-recorded B1b cases (sphinx, pylint-4339) testmon's selection "
            "(incl. testmon_always_added) and caught tests from the re-recording, as for ordering.json; everything else "
            "as ordering.py reads it. Checks: the same path with the old inputs reproduces the previous version "
            f"(ORDERING_FOLLOWUP.md {OLD_MD}, ordering_followup.json {OLD_JS}) byte for byte; part 1's T1 equals "
            f"ordering.json's (testmon O1, ValueRTS O2, file and test) in {agree} of {n}. The version before this one: "
            "`ORDERING_FOLLOWUP.pre-tmcg-20261226.md`.")
    rule = ("**Scoring rule: the visible rule is the main scoring (a failing test counts as caught unless it is in the "
            "tool's `missed_visible`); every figure here is on it. The original rule (`missed`) is beside it in "
            "ordering.json (`T1_original`).**")
    s = open(md, encoding="utf-8").read().split("\n")
    s[2:2] = [rule, "", note, ""]
    open(md, "w", encoding="utf-8").write("\n".join(s))
    p["tmcg_20261226"] = {"substituted_b1b": subst, "part1_vs_ordering_json_T1": [agree, n], "differs": dis}
    json.dump(p, open(js, "w"), default=str, indent=1)
    if mode == "write":
        for a, b in keep:
            if not os.path.exists(b):
                shutil.copy2(a, b)
        shutil.copy2(md, keep[0][0])
        shutil.copy2(js, keep[1][0])
    print(md, js)


if __name__ == "__main__":
    main()
