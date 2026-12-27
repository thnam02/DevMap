"""papercheck1224_item2.py (user, 2026-12-24, PAPER_CHECKS_1224 items 2 and 3): regenerate stats/CAUSES_ALL_TOOLS.md
and stats/AFFECTED_VS_FAILING.md with NameRTS's final rows, and recompute the reconciliation figures (r1, r2) on them.
Stored data only; nothing is run; stats_causes.py and stats_affected.py are used unchanged (imported, read only).

NameRTS's final rows (namerts_final.py, NAMERTS_FINAL.md): per pair-scenario, the isolated entry where the pair has one
(nriso_compare.pairs + namerts_final.iso_index/find_iso/usable: no error, not listed as not run by a memory record, a
selection), else the stored single-process entry. Here the isolated entry replaces NameRTS's entry in a copy of each
case's row (S and F for B1 and held-out, R for B1b, A for B3) before stats_causes.run / stats_affected.write read it.
The other tools' entries are unchanged.

The affected-tests measure needs `skipped_func` (stats_affected: tests of ValueRTS's map reference that the tool skips),
which the isolated entries do not carry; the reference test lists are not stored per row (counts only), so it cannot be
recomputed without decoding maps (the fair pass, not run). It is inferred from the single-process entry where the two
selections allow it: isolated files equal to the single-process files -> the same values; a superset of a safe
single-process selection -> safe (0); a subset of an unsafe one -> unsafe (the single-process count as a lower bound).
Otherwise not computable, with that reason. NameRTS selects whole files, so per test and per file agree.

Run with PART8_PLAIN=1 (as the 19 Dec files: plain reference, the fair pass's file is not on this machine).
  python papercheck1224_item2.py check   -> the same pipeline without the substitution, into /dev/shm (reproduction)
  python papercheck1224_item2.py write   -> results/stats/CAUSES_ALL_TOOLS.md, AFFECTED_VS_FAILING.md,
                                            explore_part8_causes.namerts_final.json, explore_part8_affected.namerts_final.json,
                                            papercheck1224_item2.json (substitution counts, r1 on the final rows)
"""
import collections
import copy
import json
import os
import sys
import time

os.environ.setdefault("PART8_PLAIN", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stats_ab as SA  # noqa: E402
import stats_causes as SC  # noqa: E402
import stats_affected as SF  # noqa: E402
import namerts_final as NF  # noqa: E402
import nriso_compare as NC  # noqa: E402
import stats_nrpub as NP  # noqa: E402

MODE = sys.argv[1] if len(sys.argv) > 1 else "write"
OUT = SA.OUT
if MODE == "check":
    OUT = "/dev/shm/pc1224/item2check"
    os.makedirs(OUT, exist_ok=True)
SC.JS = os.path.join(OUT, "explore_part8_causes.namerts_final.json" if MODE == "write" else "explore_part8_causes.json")
SC.MD = os.path.join(OUT, "CAUSES_ALL_TOOLS.md")
SF.JS = os.path.join(OUT, "explore_part8_affected.namerts_final.json" if MODE == "write" else "explore_part8_affected.json")
SF.MD = os.path.join(OUT, "AFFECTED_VS_FAILING.md")
INFO = os.path.join(OUT, "papercheck1224_item2.json")

STATS = {"substituted": collections.Counter(), "iso_not_usable": collections.Counter(),
         "affected": collections.Counter(), "stored_equals_v26_row": collections.Counter()}
NOINFER = "_pc1224_noinfer"
_ORIG_LOAD = SA.load
_CACHE = {}


def infer(stored, ie, row, sc):
    """skipped_func / skipped_func_files for the isolated entry ie from the single-process entry (see the docstring)"""
    k, kf = (stored or {}).get("skipped_func"), (stored or {}).get("skipped_func_files")
    if k is None:
        return None, None, "single-process entry has no reference count"
    side = NP._side(row, sc)
    if side == "missing":
        return None, None, "single-process selection not stored"
    if side is None:
        return None, None, "single-process selection is the whole suite"
    S, I = set(NP._files(side)), set(ie.get("selected_files") or [])
    if I == S:
        return k, kf, "same files"
    if I >= S and k == 0:
        return 0, 0, "superset of a safe selection"
    if I <= S and k > 0:
        return k, kf, "subset of an unsafe selection (count: lower bound)"
    return None, None, "files differ, not inferable"


def load(rowset="v2.5.1"):
    if rowset in _CACHE:
        return _CACHE[rowset]
    cases, notes = _ORIG_LOAD(rowset)
    if MODE != "write":
        _CACHE[rowset] = (cases, notes)
        return cases, notes
    ps, _ = NC.pairs()
    idx = NF.iso_index(ps, NC.memory_skipped())
    out = []
    for c in cases:
        iso = NF.find_iso(idx, c["bench"], c["project"], str(c["id"]))
        if not iso:
            out.append(c)
            continue
        r = dict(c["row"])
        for sc in ("S", "F", "R", "A"):
            x = r.get(sc)
            if not isinstance(x, dict) or sc not in iso:
                continue
            ie = iso.get(sc)
            if not NF.usable(ie):
                STATS["iso_not_usable"][f"{c['bench']} {sc}"] += 1
                continue
            stored = (x.get("tools") or {}).get("namerts")
            e = copy.deepcopy(ie)
            e["namerts_mode"] = "isolated (final rows)"
            k, kf, why = infer(stored, ie, c["row"], sc)
            e["skipped_func"], e["skipped_func_files"], e["skipped_func_inferred"] = k, kf, why
            if k is None:
                e[NOINFER] = why
            STATS["affected"][f"{c['bench']} {sc}: {why}"] += 1
            r[sc] = {**x, "tools": {**(x.get("tools") or {}), "namerts": e}}
            STATS["substituted"][f"{c['bench']} {sc}"] += 1
        out.append({**c, "row": r})
    _CACHE[rowset] = (out, notes)
    return out, notes


SA.load = load

# the not-computable reason for an isolated entry whose reference count is not inferable
_ORIG_ENTRY, _ORIG_NOREF, _CUR = SF.entry, SF._noref, {}


def entry(c, sc, tool):
    _CUR["tool"] = tool
    return _ORIG_ENTRY(c, sc, tool)


def noref(row, sc):
    e = ((row.get(sc) or {}).get("tools") or {}).get("namerts") or {}
    if _CUR.get("tool") == "namerts" and e.get(NOINFER):
        return "isolated entry (final rows): reference count not stored and not inferable (" + e[NOINFER] + ")"
    return _ORIG_NOREF(row, sc)


SF.entry, SF._noref = entry, noref


def iso_by_project():
    """stats_nrpub._iso's shape ({project: {case id: pair record}}) from the final rows' isolated records, B1"""
    ps, _ = NC.pairs()
    idx = NF.iso_index(ps, NC.memory_skipped())
    by = collections.defaultdict(dict)
    for c, sc in SF.items():
        if c["bench"] == "B1" and sc == "F":
            iso = NF.find_iso(idx, "B1", c["project"], str(c["id"]))
            if iso:
                by[c["project"]][c["id"]] = {"isolated": iso}
    return by, {}


if MODE == "write":
    NP._iso = iso_by_project


def r1_final():
    """r1 (NameRTS's ground truth, scenario F, commits in its published dataset) with NameRTS's final rows: the isolated
    F selection where usable, else the stored single-process selection; r2 (its published selection) beside"""
    import namerts_verify as NV
    ps, _ = NC.pairs()
    idx = NF.iso_index(ps, NC.memory_skipped())
    cases = {(c["project"], c["id"]): c for c, sc in SF.items() if c["bench"] == "B1" and sc == "F"}
    res, pooled = {}, collections.Counter()
    for proj, (code, gtname) in NV.PROJ.items():
        pub = {x["current"]: x for x in json.load(open(os.path.join(NV.NR, "results", "rq1", "namerts",
                                                                   f"NameBDP_RTSTest_{code}.json")))}
        gt = {x["current"]: x for x in json.load(open(os.path.join(NV.NR, "ground truth", f"gt_{gtname}.json")))}
        C = collections.Counter()
        unsafe = []
        for (p, i), c in sorted(cases.items()):
            if p != proj or i not in pub or i not in gt:
                continue
            g = set(gt[i]["tests_to_run"])
            C["commits"] += 1
            C["r2_published_safe"] += g <= set(pub[i]["tests_to_run"])
            iso = NF.find_iso(idx, "B1", proj, str(i))
            ie = (iso or {}).get("F")
            if NF.usable(ie) and ie.get("selected_files") is not None:
                sel, mode = set(ie["selected_files"]), "isolated"
            else:
                s = NP._side(c["row"], "F")
                if s == "missing":
                    C["final_no_selection"] += 1
                    continue
                sel, mode = (None if s is None else set(NP._files(s))), "single"
            ok = sel is None or g <= sel
            C["final_n"] += 1
            C["final_safe"] += ok
            C[f"final_{mode}_n"] += 1
            C[f"final_{mode}_safe"] += ok
            if not ok:
                unsafe.append({"commit": i[:12], "mode": mode, "missing_files": sorted(g - sel)[:10]})
        res[proj] = {"counts": dict(C), "unsafe": unsafe}
        pooled.update(C)
    return {"projects": res, "pooled": dict(pooled)}


def stamp(path, what):
    t = open(path).read()
    for a in ("explore_part8_causes", "explore_part8_affected"):   # the JSON written here (the 19 Dec JSON is kept)
        t = t.replace(f"`results/stats/{a}.json`", f"`results/stats/{a}.namerts_final.json`")
    t = t.replace("(NameRTS one process)", "(NameRTS final rows)").replace("(NameRTS one process unless said)",
                                                                       "(NameRTS final rows)")
    s = t.split("\n")
    note = (f"**Regenerated {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} by `research/v2/papercheck1224_item2.py "
            f"write` (user, 24 Dec) with NameRTS's final rows** (NAMERTS_FINAL.md: the isolated entry where the pair "
            f"has one, else the stored single-process entry); {what} The 19 Dec version: "
            f"`{os.path.basename(path)[:-3]}_20261219.md`.")
    s.insert(2, note)
    s.insert(3, "")
    open(path, "w").write("\n".join(s))


def main():
    SC.run()
    SC.write()
    SF.write()
    info = {"mode": MODE, "written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            **{k: dict(v) for k, v in STATS.items()}}
    if MODE == "write":
        info["r1_final"] = r1_final()
        stamp(SC.MD, "testmon, EkstaP and ValueRTS unchanged. Causes of NameRTS's isolated misses come from the stored "
                     "diagnoses where the same test was diagnosed, else \"not diagnosed\".")
        stamp(SF.MD, "NameRTS's affected-tests values for isolated entries are inferred from the single-process entry "
                     "where the selections allow it (papercheck1224_item2.py docstring), else not computable; the "
                     "reconciliation's \"r1 isolated\" column reads every isolated record (PC and cloud), the r1 final "
                     "rows are in papercheck1224_item2.json.")
    json.dump(info, open(INFO, "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in info.items() if k != "r1_final"}, indent=1, default=str))
    if "r1_final" in info:
        print(json.dumps(info["r1_final"]["pooled"]), {p: v["counts"] for p, v in info["r1_final"]["projects"].items()})


if __name__ == "__main__":
    main()
