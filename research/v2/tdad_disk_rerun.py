"""(user, 2026-12-08) TDAD on B1 sphinx's 7 breaking pairs whose TDAD entry is OSError(28, 'No space left on device'):
a machine failure (the disk was full when the pairs ran), not a tool limit. TDAD again, static: index at P, select on
the changed source files with cap 50, no test run; both scenarios of each pair (S and F share TDAD's index), scored as
b1.scenario scores them. sympy stays "did not complete" (not touched here).

The tree is a clone of its own (W/tdadcap/trees/b1-sphinx-diskrerun, `git clone --shared` of sphinx's source clone);
the lanes' trees are never touched. Per pair, as b1.py does it:
  P checked out, .tdad removed, T.index(tree)
  per scenario: the change applied (b1.apply_source / b1.apply_full), the reference sets (b1.affected, on the map the
  row's v2.5.1 re-record used) and rts.Change's files taken, the tree back at P (.tdad kept), then
  T.select(tree, files, 50) and T.expand(..., universe)
Scored by b1.score against the row's stored failing tests, universe (P's plain run, as the row) and plain times
(base_outcomes.json), F's edited test files; missed_visible by visible.annotate_sc with TDAD's own selection.
Checks before a pair is applied: the universe has the row's size; the changed source files the row's changed_src_py;
the reference sets the row's ref sizes; NameRTS and EkstaP, re-scored from the row's own side file with the same
universe, times and reference sets, give their stored entries (so the scoring is the row's). TDAD's selection is also
compared with the one in the re-record's side file (that redo reran TDAD's selection but kept the row's error).

  python tdad_disk_rerun.py run     -> results/b1/sphinx/tdad_disk_rerun.json
  python tdad_disk_rerun.py apply   rows rewritten (TDAD's entries of S and F, rescore_status, visible_rule, tdad_rerun);
                                    each old row -> superseded.jsonl beside it
"""
import copy
import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipeline as PL  # noqa: E402
import tdad_select as T  # noqa: E402
import tdad_uncapped as TU  # noqa: E402
import visible as V  # noqa: E402
from dc_engine import impact as I  # noqa: E402

PROJ = "sphinx"
IDS = ["1156555fcc63", "4c89a82c1db1", "5e0b3ef9e17b", "8923f086769e", "dcfaa98e8072", "f1941789674e", "ff3e1d23e308"]
RESD = os.path.join(HERE, "results", "b1", PROJ)
OUT = os.path.join(RESD, "tdad_disk_rerun.json")
W = PL.BASE_WORK
WHY = ("TDAD's stored entry was OSError(28, 'No space left on device'): the disk was full when the pair ran (a machine "
       "failure, not a tool limit); TDAD rerun static (index at P, select on the changed source files, cap 50, no test "
       "run) by tdad_disk_rerun.py (user, 2026-12-08)")
KEYS = ("selected", "testr", "time_share", "test_s", "missed", "skipped_exec", "skipped_exec_files",
        "skipped_func", "skipped_func_files")


def rows():
    """{id: (rows file, line index, row)} for the 7 pairs, the last line of each id."""
    out = {}
    for f in sorted(glob.glob(os.path.join(RESD, "rows.w*.jsonl"))):
        for i, line in enumerate(open(f)):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r["id"][:12] in IDS:
                out[r["id"]] = (f, i, r)
    return out


def same(a, b):
    diff = {}
    for k in KEYS:
        if k in a or k in b:
            x, y = a.get(k), b.get(k)
            if k == "missed":
                x, y = sorted(x or []), sorted(y or [])
            if x != y:
                diff[k] = {"rerun": x if k != "missed" else len(x), "stored": y if k != "missed" else len(y)}
    return diff


def one(c, r, d, src):
    import b1
    p = r["parent"]
    for k in ("S", "F"):
        if not str(r[k]["tools"]["tdad"].get("error", "")).startswith("OSError(28"):
            raise RuntimeError(f"{k}: the stored TDAD entry is not the disk-full error")
    pair = os.path.join(PL.WORK, "b1", c[:12])
    cmap = os.path.join(W, (r.get("rerecorded") or {}).get("map") or f"{PROJ}/b1/{c[:12]}/covmap.json")
    U, plain, how = TU.universe(os.path.join(pair, "base_outcomes.json"), r.get("universe_def") or "plain", cmap,
                                r.get("universe"))
    cov = PL.jload(cmap)
    TU.at(d, p, src)
    prep = {}
    for k in ("S", "F"):   # each scenario's change, reference sets and files first: apply_full's reset clears .tdad
        if k == "S":
            changed = b1.apply_source(d, p, c)
        else:
            b1.apply_full(d, p, c)
            changed = [f for _, f in b1._changed(d, p, c)]
        ref, ch = b1.affected(d, cov, U)
        prep[k] = (ref, ch.files, ch.files or changed,
                   [f for f in changed if I._is_test_path(f) and f.endswith(".py")] if k == "F" else [])
        b1.to_parent(d, p)
    idx_s = TU.index(d)   # then TDAD's index on the tree at P, as b1's TDAD tree (it stays at P for both scenarios)
    graph = os.path.join(d, ".tdad", "graph.pkl")
    o = {"parent": p, "index_s": idx_s, "universe": len(U), "universe_ok": len(U) == r.get("universe"),
         "universe_def": how, "map": os.path.relpath(cmap, W), "scen": {}}
    for k in ("S", "F"):
        s = r[k]
        ref, chfiles, files, edited_tests = prep[k]
        if not os.path.exists(graph):
            raise RuntimeError("TDAD's index is missing before the selection")
        t = time.time()
        got = T.select(d, files, 50)
        secs = round(time.time() - t, 2)
        ch = type("Ch", (), {"files": chfiles})
        side = PL.jload(os.path.join(W, (s.get("selections") or {}).get("file") or "-"), {}) or {}
        sets = {"tdad": T.expand(got, U)}
        for t_ in ("namerts", "ekstap"):
            if isinstance(side.get(t_), list):
                sets[t_] = {n for n in U if n.split("::", 1)[0] in set(side[t_])}
        sc = b1.score(sets, {"tdad": {"selection_s": secs}}, U, plain, s.get("failing") or [], ref, edited_tests)
        tmp = {"tools": {"tdad": sc["tdad"]}}
        V.annotate_sc(tmp, lambda t_: {"tdad": sorted(got)})
        ref_sizes = {kk: (None if v is None else len(v)) for kk, v in ref.items()}
        checks = {"files": len(ch.files), "files_ok": len(ch.files) == s.get("changed_src_py"),
                  "ref": ref_sizes, "ref_ok": ref_sizes == s.get("ref"),
                  "rescored": {t_: same(sc[t_], s["tools"].get(t_) or {}) for t_ in sets if t_ != "tdad"},
                  "same_selection_as_rerec_side_file": (sorted(side["tdad"]) == sorted(got))
                  if isinstance(side.get("tdad"), list) else None}
        checks["index_present"] = os.path.exists(graph)
        checks["nonempty_selection"] = bool(got)
        if k == "F":   # b1 passes both scenarios the same files and the same index at P: the same selection
            checks["same_selection_as_S"] = sorted(got) == o["scen"]["S"]["selection"]
        checks["ok"] = (o["universe_ok"] and checks["files_ok"] and checks["ref_ok"] and checks["index_present"]
                        and checks["nonempty_selection"] and checks.get("same_selection_as_S", True)
                        and bool(checks["rescored"]) and not any(checks["rescored"].values()))
        o["scen"][k] = {"files": sorted(files), "selection": sorted(got), "entry": sc["tdad"],
                        "visible_basis": (tmp["visible_rule"].get("file_level") or {}).get("tdad"), "checks": checks}
    o["ok"] = all(o["scen"][k]["checks"]["ok"] for k in o["scen"])
    return o


def run():
    import b1
    b1.use(PROJ)
    src = PL.src_repo()
    d = TU.clone(src, "b1-sphinx-diskrerun")
    res = {"why": WHY, "started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tree": os.path.relpath(d, W),
           "pairs": {}}
    for c, (_, _, r) in sorted(rows().items(), key=lambda kv: kv[1][2].get("rank", 0)):
        try:
            res["pairs"][c] = one(c, r, d, src)
        except Exception as e:  # noqa: BLE001
            res["pairs"][c] = {"error": repr(e)[:500], "ok": False}
        q = res["pairs"][c]
        print(time.strftime("%H:%M:%S"), c[:12], "ok" if q.get("ok") else "NOT OK", q.get("error") or
              {k: (v["entry"]["selected"], len(v["entry"]["missed"]), len(v["entry"]["missed_visible"]))
               for k, v in q["scen"].items()}, flush=True)
        json.dump(res, open(OUT + ".tmp", "w"), indent=1)
        os.replace(OUT + ".tmp", OUT)
    res["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    json.dump(res, open(OUT + ".tmp", "w"), indent=1)
    os.replace(OUT + ".tmp", OUT)


def apply():
    res = json.load(open(OUT))
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    by_file = {}
    for c, (f, i, r) in rows().items():
        q = res["pairs"].get(c) or {}
        if not q.get("ok"):
            print(c[:12], "not applied: checks failed or no result")
            continue
        by_file.setdefault(f, {})[i] = (c, r, q)
    for f, todo in by_file.items():
        lines = open(f).read().splitlines()
        old = []
        for i, (c, r, q) in todo.items():
            new = copy.deepcopy(r)
            for k in ("S", "F"):
                e = q["scen"][k]
                new[k]["tools"]["tdad"] = e["entry"]
                new[k].setdefault("rescore_status", {})["tdad"] = "rerun static 2026-12-08 (tdad_disk_rerun.py)"
                vr = new[k].setdefault("visible_rule", {"rule": V.RULE_ID})
                if e["visible_basis"]:
                    vr.setdefault("file_level", {})["tdad"] = e["visible_basis"]
            new["tdad_rerun"] = {"at": at, "why": WHY, "index_s": q["index_s"], "tree": res["tree"],
                                 "timing": "side slice (nice 19, CPU weight 1): index and selection times not used "
                                           "for overhead",
                                 "result": "results/b1/sphinx/tdad_disk_rerun.json",
                                 "old_row": "superseded.jsonl (beside this rows file)"}
            lines[i] = json.dumps(new)
            old.append(r)
            print(c[:12], "applied:", {k: (q["scen"][k]["entry"]["selected"], len(q["scen"][k]["entry"]["missed"]))
                                      for k in ("S", "F")})
        tmp = f + ".tmp"
        open(tmp, "w").write("\n".join(lines) + "\n")
        os.replace(tmp, f)
        with open(os.path.join(os.path.dirname(f), "superseded.jsonl"), "a") as fh:
            for r in old:
                fh.write(json.dumps({"superseded": f"superseded {at}: {WHY}", **r}) + "\n")


if __name__ == "__main__":
    {"run": run, "apply": apply}[sys.argv[1]]()
