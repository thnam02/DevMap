"""v26_fewer.py (user, 2026-12-19): every Track E row (B1, held-out, B1b, B3; counted or not) where v2.6.0 default
selects fewer tests than the every-switch-off check on the same row: the tests removed, whether any removed test is a
confirmed failing test (the same failing set under both rules; the rules differ only in whether a miss shows) and
whether v2.6.0 then misses more than the check under either rule, whether the row is a B3 whole-session collection
failure, and the switch responsible where Track C's per-switch records (results of v26_eval.py, $W/v26eval) hold the
row: each switch alone that selects fewer than off. Stored data only (Track E's side files and rows).

  python v26_fewer.py   (venv-v26, cwd ~/devmap-v26/research/v2) -> results/v26/FEWER_THAN_OFF.md, fewer_than_off.json"""
import collections
import json
import os
import re
import sys
import time

sys.path.insert(0, os.getcwd())
import v26_report as R  # noqa: E402
import pipeline as PL  # noqa: E402

E = R.E
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
SW = ["F1", "F3", "F5", "F6"]


def trackc(bench, proj, i, sc):
    if bench == "b1":
        f = os.path.join(W, "v26eval", "b1", proj, i[:12] + ".json")
    elif bench == "b1b":
        f = os.path.join(W, "v26eval", "b1b", i + ".json")
    elif bench == "b3":
        f = os.path.join(W, "v26eval", "b3", re.sub(r"[^A-Za-z0-9_.-]+", "_", i.replace("::", "_")) + ".json")
    else:
        return None
    if not os.path.exists(f):
        return None
    s = (json.load(open(f)).get(sc) or {})
    if not isinstance(s.get("off"), dict):
        return None
    n = lambda k: (s.get(k) or {}).get("n_raw")
    off = n("off")
    return {"off": off, "default": n("default"), **{k: n(k) for k in SW},
            "responsible": [k for k in SW if off is not None and n(k) is not None and n(k) < off]}


def main():
    src = R.sources()
    out = []
    totals = collections.Counter()
    for bench, _ in R.BENCHES:
        for proj, old in sorted(src.get(bench, {}).items()):
            new = R.reruns(bench, proj, "rerun-v2.6.0")
            for i in sorted(old):
                n6 = new.get(i)
                if not n6:
                    continue
                for sc in R._scs(bench, old[i]):
                    totals[bench] += 1
                    x = n6.get(sc) or {}
                    sf = (x.get("selections_rerun") or {}).get("file")
                    side = E.V.jl(os.path.join(PL.BASE_WORK, sf)) if sf else None
                    if not side:
                        out.append({"bench": bench, "project": proj, "id": i, "sc": sc, "error": "no side file"})
                        continue
                    chk, v6 = side.get("check", "missing"), side.get("v2.6.0", "missing")
                    if chk == "missing" or v6 == "missing" or v6 is None:
                        continue   # v2.6.0 full suite (or not stored): never fewer
                    off_e, e6 = x.get("rerun_off_entry") or {}, (x.get("tools") or {}).get("proviso") or {}
                    if chk is None:
                        removed = None   # off selected the whole suite
                        nrem = (off_e.get("selected") or 0) - (e6.get("selected") or 0)
                    else:
                        removed = sorted(set(chk) - set(v6))
                        nrem = len(removed)
                    if nrem <= 0:
                        continue
                    fail = set(x.get("failing") or [])
                    if removed is None:
                        rf = sorted(set(e6.get("missed") or []) - set(off_e.get("missed") or []))
                    else:
                        rf = sorted(set(removed) & fail)
                    more = {k: len(set(e6.get(k) or []) - set(off_e.get(k) or [])) for k in ("missed_visible", "missed")}
                    out.append({"bench": bench, "project": proj, "id": i, "sc": sc, "counted": R._counted(bench, old[i]),
                                "removed": nrem, "off_full": chk is None, "removed_failing": rf,
                                "more_missed": more, "session": old[i].get("collect_failure") == "session",
                                "map_rerecorded": bool(n6.get("map_rerecorded")),
                                "trackc": trackc(bench, proj, i, sc)})
    ok = [x for x in out if "error" not in x]
    flag = [x for x in ok if x["removed_failing"] and not x["session"]]
    L = ["# Rows where v2.6.0 default selects fewer tests than every switch off (Track E)", "",
         f"Written {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} by `research/v2/v26_fewer.py` (user, 2026-12-19). "
         "Every Track E row and scenario, counted or not. Removed: tests the check (every switch off, tagged src) selects "
         "and v2.6.0 does not. Failing: the row's confirmed failing tests (the same set under both rules). Switch: each "
         "switch alone that selects fewer than off in Track C's per-switch records, where Track C ran the row; else not "
         "known.", "",
         f"Scenario rows compared: " + ", ".join(f"{b} {n}" for b, n in totals.items()) + f". Rows with fewer: {len(ok)}; "
         f"with a removed failing test: {sum(1 for x in ok if x['removed_failing'])}, of them not a whole-session "
         f"failure: {len(flag)}.", ""]
    if flag:
        L += ["**Removed failing tests outside a whole-session failure:**", ""] + [
            f"- {x['bench']} {x['project']} {x['id']} {x['sc']}: {len(x['removed_failing'])} failing removed "
            f"({', '.join(x['removed_failing'][:5])}); v2.6.0 misses more: visible {x['more_missed']['missed_visible']}, "
            f"original {x['more_missed']['missed']}" for x in flag] + [""]
    L += ["## By project", "", "| Bench | Project | Rows with fewer | Tests removed (sum) | Median removed | Rows with a removed failing test (whole-session) | Switch (Track C rows) |",
          "|---|---|---|---|---|---|---|"]
    by = collections.defaultdict(list)
    for x in ok:
        by[(x["bench"], x["project"])].append(x)
    for (b, p), xs in sorted(by.items()):
        rem = sorted(x["removed"] for x in xs)
        sw = collections.Counter(s for x in xs if x["trackc"] for s in (x["trackc"]["responsible"] or ["none alone"]))
        unk = sum(1 for x in xs if not x["trackc"])
        L.append(f"| {b} | {p} | {len(xs)} | {sum(rem)} | {rem[len(rem) // 2]} | "
                 f"{sum(1 for x in xs if x['removed_failing'])} ({sum(1 for x in xs if x['removed_failing'] and x['session'])}) | "
                 + (", ".join(f"{k} {v}" for k, v in sw.most_common()) or "–") + (f"; not known {unk}" if unk else "") + " |")
    L += ["", "## Every row", "", "| Bench | Project | Row | Sc | Counted | Removed | Removed failing | v2.6.0 misses more (visible / original) | Whole-session | Switch |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for x in ok:
        rid = x["id"][:12] if x["bench"] in ("b1", "heldout") else x["id"]
        sw = "not known" if not x["trackc"] else (", ".join(x["trackc"]["responsible"]) or "none alone")
        L.append(f"| {x['bench']} | {x['project']} | {rid}{' ‡' if x['map_rerecorded'] else ''} | {x['sc']} | "
                 f"{'yes' if x['counted'] else 'no'} | {x['removed']}{' (off: full suite)' if x['off_full'] else ''} | "
                 f"{len(x['removed_failing'])} | {x['more_missed']['missed_visible']} / {x['more_missed']['missed']} | "
                 f"{'yes' if x['session'] else ''} | {sw} |")
    errs = [x for x in out if "error" in x]
    if errs:
        L += ["", f"Rows without a side file: {len(errs)}."]
    od = os.path.join(R.RES, "v26")
    json.dump({"rows": out, "totals": totals}, open(os.path.join(od, "fewer_than_off.json.new"), "w"), indent=1)
    os.replace(os.path.join(od, "fewer_than_off.json.new"), os.path.join(od, "fewer_than_off.json"))
    open(os.path.join(od, "FEWER_THAN_OFF.md.new"), "w").write("\n".join(L) + "\n")
    os.replace(os.path.join(od, "FEWER_THAN_OFF.md.new"), os.path.join(od, "FEWER_THAN_OFF.md"))
    print("\n".join(L[:12 + len(flag) + 3 + len(by) + 4]))


if __name__ == "__main__":
    main()
