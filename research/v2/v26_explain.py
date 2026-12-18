"""v26_explain.py (user, 2026-12-16): for the gate table, per fix, the 5 development pairs with the largest increase in
tests selected, with the reason the tool gives for each. Track C (v26_eval.py) keeps the selections and their scores
but not the whole reason, so the chosen pairs are selected again here, with every switch off and with the fix, and
the tool's own account is kept: `why["reason"]` when it falls back to the full suite, and otherwise impact.impact_report
(the edited functions, the import-time values that changed, the tests that depend on it) with the parts of `why` that
make the selection (import_state_changed, order_in_file, snapshot_off_files, new_source_files, agent_tests). Each run
must give the same raw selection as Track C's record for that configuration, or the record says so (`equal_track_c`).

The pick (fixed here, before any explain run): the B1 development projects' Track C records (v26_eval's B1_DEV; no
held-out project, no B1b or B3). For each configuration in FIXES and each pair, the increase is the configuration's
selected count minus off's (Score "selected": the selection cut to the universe plus the missing and edited tests),
the larger of the pair's scenarios (S on a tie). Pairs with an increase above 0, by increase, then project and id;
the first 5.

  v26_explain.py pick              -> <PROVISO_WORK>/v26eval/explain/picks.json (from the records measured so far)
  v26_explain.py run [PROJECT]     -> <PROVISO_WORK>/v26eval/explain/<project>/<id12>-<sc>.json (the picks not yet
                                      explained, or whose Track C counts changed since)
  v26_explain.py queue             -> the picks still to explain, one "PROJECT ID12 SC" line each: pairs picked for F3
                                      or default first, then the rest (user, 2026-12-18)
  v26_explain.py run-pair PROJECT ID12 SC -> that one pick only (lanes/v26_explain_pairs.sh runs each in a process and
                                      unit of its own, so one pair's memory is never added to the next's)
(user, 2026-12-18) The map is read with impact.load_map under F6 (the compact loader, which F6's gate row shows leaves
every selection unchanged), for every configuration; equal_track_c still checks each selection against Track C's.
The tree is the pair's (as Track C) in a tree of its own ("v26x"), with cold import-time caches; the plain map is
used for every configuration (F6 changes only how the map is read, and Track C checks it selects the same).
Run from the v26 worktree (~/devmap-v26/research/v2), as v26_eval.py."""
from __future__ import annotations

import collections
import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v26_eval as V   # noqa: E402

FIXES = ["F1", "F3", "F5", "F6", "F2", "default", "default+F2"]
TOP = 5
KEEP = 30   # list items kept per part of `why`


def out_dir():
    return os.environ.get("V26X_OUT") or os.path.join(V.work_out(), "explain")   # V26X_OUT: a test run's folder


def _sel(rec):
    return ((rec or {}).get("score") or {}).get("selected")


def pick():
    w = V.work_out()
    inc = collections.defaultdict(dict)   # config -> {(project, id): (increase, sc, off n, config n)}
    for name in V.B1_DEV:
        for f in sorted(glob.glob(os.path.join(w, "b1", name, "*.json"))):
            x = V.jl(f) or {}
            for sc in ("S", "F"):
                recs = x.get(sc)
                if not isinstance(recs, dict) or _sel(recs.get("off")) is None:
                    continue
                for c in FIXES:
                    if _sel(recs.get(c)) is None:
                        continue
                    d = _sel(recs[c]) - _sel(recs["off"])
                    key = (name, x["id"])
                    if d > 0 and (key not in inc[c] or d > inc[c][key][0]):
                        inc[c][key] = (d, sc, _sel(recs["off"]), _sel(recs[c]))
    picks = {}
    for c in FIXES:
        top = sorted(inc[c].items(), key=lambda kv: (-kv[1][0], kv[0][0], kv[0][1]))[:TOP]
        picks[c] = [{"project": p, "id": i, "scenario": sc, "increase": d, "off_selected": a, "selected": b}
                    for (p, i), (d, sc, a, b) in top]
    doc = {"rule": __doc__.split("The pick (fixed here, before any explain run): ")[1].split("\n\n")[0].replace("\n", " "),
           "written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "pairs_with_an_increase": {c: len(inc[c]) for c in FIXES}, "picks": picks}
    os.makedirs(out_dir(), exist_ok=True)
    tmp = os.path.join(out_dir(), "picks.json.tmp")
    json.dump(doc, open(tmp, "w"), indent=1)
    os.replace(tmp, os.path.join(out_dir(), "picks.json"))
    for c in FIXES:
        print(c, [(p["project"], p["id"][:10], p["scenario"], p["increase"]) for p in picks[c]])


def _account(I, tree, cov, sel, why):
    rep = []
    try:
        rep = I.impact_report(tree, cov, why, sel)
    except Exception as e:  # noqa: BLE001
        rep = [f"(impact_report failed: {e!r:.200})"]
    out = {"n_raw": None if sel is None else len(sel), "reason": why.get("reason"), "impact_report": rep}
    if "import_state_n" in why:
        out["import_state_n"] = why["import_state_n"]
    if "order_in_file" in why:
        out["order_in_file"] = why["order_in_file"]
    if "agent_tests" in why:
        out["agent_tests_n"] = len(why["agent_tests"] or [])
    if "shared_test_code" in why:
        out["shared_test_code"] = str(why["shared_test_code"])[:300]
    for k in ("import_state_changed", "snapshot_off_files", "new_source_files", "deleted_source_files",
              "changed_functions", "files"):
        if k in why:
            out[k] = why[k][:KEEP]
            out[k + "_n"] = len(why[k])
    return out


def _want(only=None, pair=None):
    doc = V.jl(os.path.join(out_dir(), "picks.json"))
    if not doc:
        sys.exit("v26_explain: no picks.json (run `pick` first)")
    want = collections.defaultdict(lambda: collections.defaultdict(set))   # project -> (id, sc) -> configs
    for c, ps in doc["picks"].items():
        for p in ps:
            if only in (None, p["project"]) and (pair is None or (p["id"][:12], p["scenario"]) == pair):
                want[p["project"]][(p["id"], p["scenario"])].add(c)
    return want


def _done(name, c_id, sc, cfgs):
    f = os.path.join(out_dir(), name, f"{c_id[:12]}-{sc}.json")
    recs = (V.jl(os.path.join(V.work_out(), "b1", name, f"{c_id[:12]}.json")) or {}).get(sc) or {}
    old = V.jl(f) or {}
    return all(k in old.get("configs", {}) and old["configs"][k].get("track_c_n_raw") == (recs.get(k) or {}).get("n_raw")
               for k in ["off"] + sorted(cfgs))


def queue():
    """The picks not yet explained: pairs picked for F3 or default first, then the others; by project, id, scenario."""
    want = _want()
    todo = [(name, c_id, sc, cfgs) for name in want for (c_id, sc), cfgs in want[name].items()
            if not _done(name, c_id, sc, cfgs)]
    for name, c_id, sc, cfgs in sorted(todo, key=lambda t: (not (t[3] & {"F3", "default"}), t[0], t[1], t[2])):
        print(name, c_id[:12], sc)


def run(only=None, pair=None):
    import abl251 as A
    import b1
    import pipeline as PL
    from dc_engine import impact as I
    want = _want(only, pair)
    if pair is not None and not want:
        sys.exit(f"v26_explain: {only} {pair} is not a pick")
    for name in sorted(want):
        b1.use(name)
        PL.PY = V.b1_python(name)
        rows = A.v251_rows(name)
        tree = None
        for (c_id, sc), cfgs in sorted(want[name].items()):
            f = os.path.join(out_dir(), name, f"{c_id[:12]}-{sc}.json")
            tc = V.jl(os.path.join(V.work_out(), "b1", name, f"{c_id[:12]}.json")) or {}
            recs = tc.get(sc) or {}
            old = V.jl(f) or {}
            need = ["off"] + sorted(cfgs)
            if all(k in old.get("configs", {}) and old["configs"][k].get("track_c_n_raw") == (recs.get(k) or {}).get(
                    "n_raw") for k in need):
                continue
            V.gate(f"v26explain b1 {name} {c_id[:10]} {sc}")
            r = rows[c_id]
            p = r["parent"]
            mp, kind = A.map_of(PL.WORK, name, r)
            tree = PL.make_tree("v26x", p)
            b1.use_targets(tree)
            b1.to_parent(tree, p)
            if sc == "S":
                b1.apply_source(tree, p, c_id)
            else:
                b1.apply_full(tree, p, c_id)
            caches = V.Caches(tree)
            res = {"project": name, "id": c_id, "parent": p, "scenario": sc, "map": os.path.relpath(mp, PL.BASE_WORK),
                   "map_kind": kind, "python": PL.PY, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                   "configs": {}, **V.src_state()}
            with V.fixes(dict(V.CONFIGS)["F6"]):   # the compact loader (user, 2026-12-18)
                cov = I.load_map(mp)
            res["map_loader"] = "impact.load_map under F6 (compact)"
            raws = {}
            for name_c in need:
                fx = dict(V.CONFIGS)[name_c]
                caches.use(V.SNAPKEY[name_c])
                with V.fixes(fx):
                    t = time.time()
                    try:
                        sel, why = I.selection(tree, cov, PL.PY)
                        acc = _account(I, tree, cov, sel, why)
                    except Exception as e:  # noqa: BLE001
                        res["configs"][name_c] = {"error": repr(e)[:300]}
                        continue
                acc["secs"] = round(time.time() - t, 2)
                stored = (recs.get(name_c) or {}).get("raw")
                acc["track_c_n_raw"] = (recs.get(name_c) or {}).get("n_raw")
                acc["equal_track_c"] = (None if sel is None else sorted(sel)) == stored
                raws[name_c] = None if sel is None else set(sel)
                res["configs"][name_c] = acc
            caches.done()
            off_keys = set((res["configs"].get("off") or {}).get("import_state_changed") or [])
            for name_c in need[1:]:
                acc = res["configs"].get(name_c)
                if not acc or "error" in acc or "off" not in raws:
                    continue
                a, b = raws["off"], raws.get(name_c)
                if b is None:
                    acc["added_vs_off"] = "the full suite"
                else:
                    add = sorted(b - (a or set()))
                    per = collections.Counter(t.split("::", 1)[0] for t in add)
                    acc["added_vs_off"] = {"tests": len(add), "files": len(per), "top_files": per.most_common(6)}
                acc["import_keys_added_vs_off"] = sorted(set(acc.get("import_state_changed") or []) - off_keys)[:KEEP]
            b1.to_parent(tree, p)
            os.makedirs(os.path.dirname(f), exist_ok=True)
            json.dump(res, open(f + ".tmp", "w"), indent=1)
            os.replace(f + ".tmp", f)
            print(time.strftime("%H:%M:%S"), "explain", name, c_id[:10], sc,
                  {k: (v.get("n_raw"), v.get("equal_track_c")) if "error" not in v else "ERR"
                   for k, v in res["configs"].items()}, flush=True)
        if tree:
            PL.reset(tree)


def main():
    a = sys.argv[1:]
    if a[:1] == ["pick"]:
        pick()
    elif a[:1] == ["run"]:
        run(a[1] if len(a) > 1 else None)
    elif a[:1] == ["queue"]:
        queue()
    elif a[:1] == ["run-pair"] and len(a) == 4:
        run(a[1], (a[2][:12], a[3]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
