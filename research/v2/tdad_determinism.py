"""Is TDAD's re-indexing deterministic? For N finished B1 pairs of a project: index the parent twice from scratch (the
.tdad folder removed in between, same tree) and compare TDAD's full selections (node-id bases, before the cut to the
universe, as b1.selections calls it) for the changed source files of scenario S (and F when it changes other files).
No test is run.

  python research/v2/tdad_determinism.py PROJECT [N]      # writes $PROVISO_WORK/<project>/tdad_determinism.json"""
from __future__ import annotations

import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import rts as SEL  # noqa: E402
import tdad_select as T  # noqa: E402


def changed_src(tree, p, c, which):
    b1.to_parent(tree, p)
    if which == "S":
        changed = b1.apply_source(tree, p, c)
    else:
        b1.apply_full(tree, p, c)
        changed = [f for _, f in b1._changed(tree, p, c)]
    ch = SEL.Change(tree, [PL.CFG["pkg"]])
    out = ch.files or changed
    b1.to_parent(tree, p)
    return list(out)


def main(name, n):
    b1.use(name)
    rows = sorted((r for r in b1.rows(name).values() if r.get("status") == "ok"), key=lambda r: r["rank"])[:n]
    res = []
    for r in rows:
        p, c = r["parent"], r["id"]
        tree = PL.make_tree("tdad-det", p)
        b1.use_targets(tree)
        tt = PL.make_tree("tdad-det-idx", p)
        item = {"id": c[:10], "parent": p[:10], "scenarios": {}}
        for which in ("S", "F"):
            if which not in r:
                continue
            files = changed_src(tree, p, c, which)
            sels, secs = [], []
            for k in range(2):
                shutil.rmtree(os.path.join(tt, ".tdad"), ignore_errors=True)
                t = time.time()
                T.index(tt)
                secs.append(round(time.time() - t, 1))
                sels.append(set(T.select(tt, files, 50)))
            a, b = sels
            item["scenarios"][which] = {"changed_files": len(files), "first": len(a), "second": len(b),
                                        "identical": a == b, "only_first": sorted(a - b)[:10],
                                        "only_second": sorted(b - a)[:10], "index_s": secs,
                                        "stored_selected": ((r[which].get("tools") or {}).get("tdad") or {}).get("selected")}
        res.append(item)
        print(time.strftime("%H:%M:%S"), name, c[:10], {w: (s["first"], s["second"], s["identical"])
                                                        for w, s in item["scenarios"].items()}, flush=True)
    PL.jdump(res, os.path.join(PL.WORK, "tdad_determinism.json"))
    n_items = sum(len(x["scenarios"]) for x in res)
    n_same = sum(s["identical"] for x in res for s in x["scenarios"].values())
    print(f"TDAD DETERMINISM {name}: {n_same} of {n_items} pair-scenarios give identical selections on two indexings")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 5)
