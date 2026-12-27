"""maps_v251.py (user, 2026-12-11): the second quiet window's first step. B1 pvlib, pygments, loguru, sqlglot and 43 of
pylint's 50 v2.5.1 rows were selected on the pair's v2.5 redo map (`valuerts_only.py --map-from v2.5`; the recorder is
the same in both tags), so `valuerts-v2.5.1/covmap.json` was never written for them and end_to_end.py, which reads that
path, cannot run on them. For the pairs end_to_end.py measures (the 3 lowest-rank v2.5.1 rows, as its `measure` picks
them), this records the map at the pair's parent with the checkout it runs from (the worktree at proviso-v2.5.1: a run
of the frozen tool, not a change to it), as valuerts_only.py records (b1.covmap_at in a fresh tree, PROVISO_WORKERS
processes), then runs ValueRTS's selection and its traditional variant on it in each scenario the stored v2.5.1 row
has (S, F), as valuerts_only.py does (map ids renamed to the plain run's tree first), and compares each full
selection (before the cut to the universe) with the stored one in `valuerts-v2.5.1/<scenario>_selections.json`.

A pair whose selections are all equal: its map becomes `valuerts-v2.5.1/covmap.json`. A pair with any difference: its
map is kept as `valuerts-v2.5.1/covmap.v251-differs.json` (not read by end_to_end.py), every difference is listed, and
the exit code is 3: the window stops before the end-to-end step for that project. A pair that already has
`valuerts-v2.5.1/covmap.json` is not recorded again (its selection is still compared). Report:
results/b1/<project>/valuerts-v2.5.1/maps_v251.json. Nothing in src/ changes; no test is run.

  python research/v2/maps_v251.py PROJECT [N]      (from the worktree at proviso-v2.5.1; env PROVISO_WORK, PROVISO_WORKERS)
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import end_to_end as E  # noqa: E402
import valuerts_only as VO  # noqa: E402

TAG = "v2.5.1"


def _diff(a, b):
    """(only in the new selection, only in the stored one); None stands for the full suite."""
    if a is None or b is None:
        return ([] if a == b else ["<full suite>" if a is None else f"<{len(a)} tests>"],
                [] if a == b else ["<full suite>" if b is None else f"<{len(b)} tests>"])
    return sorted(set(a) - set(b)), sorted(set(b) - set(a))


def run(project, n=3):
    b1.use(project)
    PL = b1.PL
    d0 = b1.res()
    rows = sorted(E._rows([os.path.join(d0, f"valuerts-{TAG}", "rows.jsonl")]).values(),
                  key=lambda r: r.get("rank", 0))[:n]
    stored = VO._stored_rows(d0)
    workers = int(os.environ.get("PROVISO_WORKERS", PL.WORKERS))
    report = {"project": project, "tag": TAG, "proviso": os.environ.get("PROVISO_TAG"), "workers": workers,
              "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "pairs": {}}
    differs = 0
    for nr in rows:
        c, p = nr["id"], nr["parent"]
        r = stored.get(c, nr)
        d = os.path.join(PL.WORK, "b1", c[:12])
        vd = os.path.join(d, f"valuerts-{TAG}")
        final = os.path.join(vd, "covmap.json")
        rec = {"rank": nr.get("rank"), "parent": p, "map_from_row": (nr.get("valuerts_only") or {}).get("record_s")}
        cov_old, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
        u_old, _, u_new = VO._universes(r, cov_old, base)
        tree = PL.make_tree(f"vo-{TAG}", p)
        b1.use_targets(tree)
        if PL.CFG.get("sync"):
            PL.CFG["sync"](tree, PL.PY)
        shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)
        try:
            if os.path.exists(final):
                out, rec["recorded"] = final, "exists (not recorded again)"
            else:
                out = os.path.join(vd, "covmap.recording.json")
                t, tm = time.time(), time.monotonic()   # (2026-12-11, user) the monotonic clock beside the wall clock
                b1.covmap_at(tree, out, p, workers)
                rec["recorded"], rec["record_s"] = True, round(time.time() - t, 1)
                rec["record_mono_s"] = round(time.monotonic() - tm, 1)
            cov = PL.jload(out)
            rt = VO._retree(set(u_new) | set(u_old), [tree])
            covr = VO._retree_map(cov, rt)
            rec["scenarios"], same = {}, True
            for sc in ("S", "F"):
                ref = PL.jload(os.path.join(vd, f"{sc}_selections.json"))
                if ref is None:
                    continue
                b1.to_parent(tree, p)
                if sc == "S":
                    b1.apply_source(tree, p, c)
                else:
                    b1.apply_full(tree, p, c)
                b1._proviso(tree, covr, set(u_new))
                new = {"proviso": b1._LAST_RAW[0]}
                tsel, _ = PL._traditional_selection(tree, covr)
                new["traditional"] = None if tsel is None else sorted(tsel)
                one = {}
                for t in ("proviso", "traditional"):
                    if t not in ref:
                        continue
                    only_new, only_stored = _diff(new[t], ref[t])
                    one[t] = {"equal": not only_new and not only_stored,
                              "selected": None if new[t] is None else len(new[t]),
                              "stored_selected": None if ref[t] is None else len(ref[t]),
                              "only_new": only_new, "only_stored": only_stored}
                    same &= one[t]["equal"]
                rec["scenarios"][sc] = one
            if not rec["scenarios"]:
                same = False
                rec["note"] = "no stored v2.5.1 selection file to compare with"
            rec["equal"] = same
            if out != final:
                dest = final if same else os.path.join(vd, "covmap.v251-differs.json")
                os.replace(out, dest)
                rec["map"] = os.path.relpath(dest, PL.BASE_WORK)
            differs += not same
        except Exception:  # noqa: BLE001
            import traceback
            rec["error"], rec["equal"] = traceback.format_exc()[-1500:], False
            differs += 1
        finally:
            b1.to_parent(tree, p)
        report["pairs"][c] = rec
        print(time.strftime("%H:%M:%S"), project, c[:12], "equal" if rec["equal"] else "DIFFERS",
              rec.get("record_s", rec.get("recorded")), flush=True)
    report["verdict"] = "all equal" if rows and not differs else f"{differs} pair(s) differ or failed" if rows \
        else "no v2.5.1 rows"
    path = os.path.join(d0, f"valuerts-{TAG}", "maps_v251.json")
    json.dump(report, open(path + ".tmp", "w"), indent=1)
    os.replace(path + ".tmp", path)
    print(project, report["verdict"], flush=True)
    return 0 if rows and not differs else 3


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3))
