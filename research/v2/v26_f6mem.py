"""v26_f6mem.py (user, 2026-12-16): F6 goes into the default set provided Track C shows identical selections on every
item and its memory and time are reported before and after. This measures them on B1 sqlalchemy with the v26 code,
the same way and on the same 5 pairs as valuerts_memory.py (VALUERTS_MEMORY.md: its seeded sample, its sampler):
per pair and scenario (S, then F), two fresh processes, each loading the pair's stored map and making one cold
ValueRTS selection call:
  off   PROVISO_FIX=""    the map read with json.load (PL.jload, as B1): "before"
  F6    PROVISO_FIX=F6    the map read with impact.load_map (the compact loader): "after"
Order (fixed here): off first for the 1st, 3rd and 5th pair, F6 first for the 2nd and 4th. Each process's tree is put
in the scenario's state with no import-time state kept (cold), as valuerts_memory.py. The driver samples the process
tree every 0.2 s (RSS and PSS summed), split at the moment the map is loaded ("load", "rest"); the process reports
its VmHWM, load time and selection time. Both selections must equal the stored v2.5.1 one; a difference or a failure
stops the run (exit 3). Nothing in src/ changes; no test is run; no map is recorded.

  python research/v2/v26_f6mem.py measure        -> results/valuerts_memory/sqlalchemy-f6.json
  python research/v2/v26_f6mem.py step CFG MAP TREE OUT     internal: the measured process
Run from the v26 worktree (its src has F6) with the project's interpreter, on the main slice (the "off" process
peaks near 4.5 GB)."""
from __future__ import annotations

import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import valuerts_memory as M   # noqa: E402

FIX = {"off": "", "F6": "F6"}


def step(cfg, mapf, tree, out):
    import resource
    t0 = time.time()
    import b1
    b1.use(M.PROJECT)
    PL = b1.PL
    imported_mb = M._mb(M._status_kb("VmRSS"))
    t1, m1 = time.time(), time.monotonic()
    cov = PL.jload(mapf) if cfg == "off" else b1.I.load_map(mapf)
    t2, m2 = time.time(), time.monotonic()
    loaded = {"t": t2, "vmhwm_mb": M._mb(M._status_kb("VmHWM")), "vmrss_mb": M._mb(M._status_kb("VmRSS"))}
    json.dump(loaded, open(out + ".loaded.tmp", "w"))
    os.replace(out + ".loaded.tmp", out + ".loaded")
    sel, why = b1.I.selection(tree, cov, PL.PY)
    t3, m3 = time.time(), time.monotonic()
    ru = resource.getrusage(resource.RUSAGE_SELF)
    doc = {"config": cfg, "proviso_fix": os.environ.get("PROVISO_FIX"), "imports_s": round(t1 - t0, 2),
           "rss_after_imports_mb": imported_mb, "load_s": round(t2 - t1, 2), "load_mono_s": round(m2 - m1, 2),
           "select_s": round(t3 - t2, 2), "select_mono_s": round(m3 - m2, 2),
           "vmhwm_after_load_mb": loaded["vmhwm_mb"], "vmrss_after_load_mb": loaded["vmrss_mb"],
           "vmhwm_end_mb": M._mb(M._status_kb("VmHWM")), "vmrss_end_mb": M._mb(M._status_kb("VmRSS")),
           "maxrss_self_mb": round(ru.ru_maxrss / 1024), "full": sel is None, "reason": why.get("reason"),
           "selection": None if sel is None else sorted(sel)}
    json.dump(doc, open(out + ".tmp", "w"))
    os.replace(out + ".tmp", out)


def _src():
    import subprocess
    root = os.path.dirname(os.path.dirname(HERE))
    head = subprocess.run(["git", "-C", root, "rev-parse", "--short=10", "HEAD"], capture_output=True, text=True)
    dirty = subprocess.run(["git", "-C", root, "status", "--porcelain", "--", "src"], capture_output=True, text=True)
    import dc_engine
    return {"src_head": head.stdout.strip(), "src_dirty": bool(dirty.stdout.strip()),
            "dc_engine": os.path.dirname(dc_engine.__file__)}


def measure():
    import b1
    b1.use(M.PROJECT)
    PL = b1.PL
    n_ok, pick = M.pairs(PL.WORK)
    D = os.path.join(PL.WORK, "v26_f6mem")
    os.makedirs(D, exist_ok=True)
    path = os.path.join(M.OUTD, f"{M.PROJECT}-f6.json")
    doc = {"project": M.PROJECT, "python": PL.PY, "started": M._now(), **_src(),
           "rule": "valuerts_memory.py's pairs (" + f"random.Random({M.SEED}).sample of {n_ok}, {M.N}" + "); per pair and "
                   "scenario one fresh process per configuration; off first on pairs 1, 3, 5 and F6 first on 2, 4",
           "pairs": [r["id"] for r in pick], "beside_at_start": M._beside(), "status": "running", "results": {}}

    def save():
        os.makedirs(M.OUTD, exist_ok=True)
        json.dump(doc, open(path + ".tmp", "w"), indent=1, sort_keys=True)
        os.replace(path + ".tmp", path)
    save()
    tree = PL.make_tree("vmem6", pick[0]["parent"])
    b1.use_targets(tree)
    for k, r in enumerate(pick):
        c, p = r["id"], r["parent"]
        d = os.path.join(PL.WORK, "b1", c[:12])
        mapf = os.path.join(d, "covmap.json")
        rec = {"rank": r.get("rank"), "map_mb": round(os.path.getsize(mapf) / 1048576, 1), "beside": M._beside(),
               "scenarios": {}}
        order = ["off", "F6"] if k % 2 == 0 else ["F6", "off"]
        for sc in ("S", "F"):
            ref = json.load(open(os.path.join(d, f"{sc}_selections.json")))["proviso"]
            rec["scenarios"][sc] = {}
            for cfg in order:
                b1.to_parent(tree, p)
                (b1.apply_source if sc == "S" else b1.apply_full)(tree, p, c)
                shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)   # cold
                out = os.path.join(D, f"{c[:12]}-{sc}-{cfg}.json")
                old = os.environ.get("PROVISO_FIX")
                os.environ["PROVISO_FIX"] = FIX[cfg]
                try:
                    res = M._run_sampled([PL.PY, os.path.abspath(__file__), "step", cfg, mapf, tree, out], out,
                                         os.path.join(D, f"{c[:12]}-{sc}-{cfg}.log"))
                finally:
                    if old is None:
                        os.environ.pop("PROVISO_FIX", None)
                    else:
                        os.environ["PROVISO_FIX"] = old
                st = json.load(open(out)) if res["rc"] == 0 and os.path.exists(out) else {}
                sel = st.pop("selection", "<no result>")
                res["equal"] = bool(st) and res["rc"] == 0 and M._diff(sel, ref) == ([], [])
                res.update(st)
                rec["scenarios"][sc][cfg] = res
                print(M._now(), c[:12], sc, cfg, "equal" if res["equal"] else "DIFFERS/FAILED",
                      {x: res.get(x) for x in ("rc", "load_s", "select_s", "load_pss_sum_peak_mb",
                                               "rest_pss_sum_peak_mb", "vmhwm_end_mb")}, flush=True)
                b1.to_parent(tree, p)
                doc["results"][c] = rec
                save()
                if not res["equal"]:
                    doc["status"], doc["ended"] = f"stopped: {c[:12]} {sc} {cfg} differs or failed", M._now()
                    save()
                    return 3
    doc["status"], doc["ended"] = "done", M._now()
    save()
    PL.reset(tree)
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["step"]:
        step(*a[1:5])
    elif a[:1] == ["measure"]:
        sys.exit(measure())
    else:
        sys.exit(__doc__)
