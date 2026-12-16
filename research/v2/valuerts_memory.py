"""valuerts_memory.py (user, 2026-12-16): ValueRTS's own memory and time for its v2.5.1 selection on B1 sqlalchemy,
from the stored maps, apart from the B1 worker. SQLALCHEMY_OOM.md's 11.6 GB is that worker's maximum resident size
(`worker_maxrss_mb`): one process that loads ValueRTS's map and runs all six tools' selections in itself. This script
measures ValueRTS alone. Nothing in src/ changes; no test is run; no map is recorded.

Pairs (the rule is fixed here, before the run): the B1 sqlalchemy rows of format .../2.5.1 with status ok whose pair
folder has covmap.json and both S_selections.json and F_selections.json with a "proviso" entry, ordered by rank then
id; random.Random(20261216).sample(those, 5), then by rank.

Per pair and scenario (S, then F), in a tree of its own at P (`vmem`), with the import-time state (.dc-engine) removed
first so the call is cold: the tree is put in the scenario's state by the driver, then a fresh process (the project's
interpreter) loads the pair's stored map (PL.jload, as B1) and makes one ValueRTS selection call (impact.selection,
as B1's cold call). The driver samples that process and its children every 0.2 s (RSS and PSS from
/proc/<pid>/smaps_rollup, summed over the process tree), and splits the samples at the moment the step reports the
map loaded: "load" (interpreter start and the map load) and "rest" (the selection). The step reports its own
resident high-water mark (VmHWM) after the load and at the end, the load time and the selection time (wall and
monotonic). The selection (before the cut to the universe) is compared with the stored v2.5.1 one in
<scenario>_selections.json ("proviso"); any difference stops the run (exit 3) before the next pair.

For comparison, `jsonload` runs a plain `json.load` of each chosen pair's map in a fresh process of the same
interpreter, measured the same way.

  python research/v2/valuerts_memory.py pairs                 the chosen pairs (prints them)
  python research/v2/valuerts_memory.py measure               -> results/valuerts_memory/sqlalchemy.json
  python research/v2/valuerts_memory.py step MAP TREE OUT     internal: the measured process
  python research/v2/valuerts_memory.py jsonstep MAP OUT      internal: the plain json.load process
  python research/v2/valuerts_memory.py report                -> results/VALUERTS_MEMORY.md (with TOOL_COST's peaks)
Run from the worktree at proviso-v2.5.1 (PROVISO_WORK, PROVISO_TAG, PROVISO_WORKERS as tool_cost.py's main runs)."""
from __future__ import annotations

import glob
import json
import os
import random
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PROJECT = "sqlalchemy"
SEED, N = 20261216, 5
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
OUTD = os.path.join(RES, "valuerts_memory")
PAGE = os.sysconf("SC_PAGE_SIZE")
TAG = "2.5.1"


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _status_kb(key, pid="self"):
    try:
        for line in open(f"/proc/{pid}/status"):
            if line.startswith(key + ":"):
                return int(line.split()[1])
    except (OSError, ValueError):
        pass
    return None


def _mb(kb):
    return None if kb is None else round(kb / 1024)


# ------------------------------------------------------------------------------------------------- the measured steps

def step(mapf, tree, out):
    import resource
    t0, m0 = time.time(), time.monotonic()
    import b1
    b1.use(PROJECT)
    PL = b1.PL
    imported_mb = _mb(_status_kb("VmRSS"))
    t1, m1 = time.time(), time.monotonic()
    cov = PL.jload(mapf)
    t2, m2 = time.time(), time.monotonic()
    loaded = {"t": t2, "vmhwm_mb": _mb(_status_kb("VmHWM")), "vmrss_mb": _mb(_status_kb("VmRSS"))}
    json.dump(loaded, open(out + ".loaded.tmp", "w"))
    os.replace(out + ".loaded.tmp", out + ".loaded")
    sel, why = b1.I.selection(tree, cov, PL.PY)
    t3, m3 = time.time(), time.monotonic()
    ru_s, ru_c = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
    doc = {"imports_s": round(t1 - t0, 2), "rss_after_imports_mb": imported_mb,
           "load_s": round(t2 - t1, 2), "load_mono_s": round(m2 - m1, 2),
           "select_s": round(t3 - t2, 2), "select_mono_s": round(m3 - m2, 2),
           "vmhwm_after_load_mb": loaded["vmhwm_mb"], "vmrss_after_load_mb": loaded["vmrss_mb"],
           "vmhwm_end_mb": _mb(_status_kb("VmHWM")), "vmrss_end_mb": _mb(_status_kb("VmRSS")),
           "maxrss_self_mb": round(ru_s.ru_maxrss / 1024), "maxrss_children_mb": round(ru_c.ru_maxrss / 1024),
           "full": sel is None, "reason": why.get("reason"),
           "selection": None if sel is None else sorted(sel)}
    json.dump(doc, open(out + ".tmp", "w"))
    os.replace(out + ".tmp", out)


def jsonstep(mapf, out):
    import resource
    t0, m0 = time.time(), time.monotonic()
    with open(mapf) as fh:
        d = json.load(fh)
    t1, m1 = time.time(), time.monotonic()
    doc = {"load_s": round(t1 - t0, 2), "load_mono_s": round(m1 - m0, 2), "keys": len(d),
           "vmhwm_end_mb": _mb(_status_kb("VmHWM")), "vmrss_end_mb": _mb(_status_kb("VmRSS")),
           "maxrss_self_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)}
    json.dump(doc, open(out + ".tmp", "w"))
    os.replace(out + ".tmp", out)


# ------------------------------------------------------------------------------------------------------ the driver

def _tree_pids(root):
    """root and all its descendants (by /proc/<pid>/task/*/children)."""
    out, todo = [], [root]
    while todo:
        q = todo.pop()
        out.append(q)
        for f in glob.glob(f"/proc/{q}/task/*/children"):
            try:
                todo += [int(x) for x in open(f).read().split()]
            except (OSError, ValueError):
                pass
    return out


def _sample(root):
    """(RSS sum MB, PSS sum MB, largest single RSS MB, processes) over root's process tree."""
    rss = pss = big = n = 0
    for q in _tree_pids(root):
        try:
            r = int(open(f"/proc/{q}/statm").read().split()[1]) * PAGE
        except (OSError, ValueError, IndexError):
            continue
        n += 1
        rss += r
        big = max(big, r)
        try:
            for line in open(f"/proc/{q}/smaps_rollup"):
                if line.startswith("Pss:"):
                    pss += int(line.split()[1]) * 1024
                    break
        except OSError:
            pass
    return rss / 1048576, pss / 1048576, big / 1048576, n


def _run_sampled(cmd, out, log):
    """Run cmd (a fresh process), sampling its process tree every 0.2 s; samples split at out + '.loaded'."""
    for f in (out, out + ".loaded"):
        if os.path.exists(f):
            os.remove(f)
    t, tm = time.time(), time.monotonic()
    pr = subprocess.Popen(cmd, stdout=open(log, "w"), stderr=subprocess.STDOUT)
    pk = {"load": [0, 0, 0, 0], "rest": [0, 0, 0, 0]}
    samples = 0
    while pr.poll() is None:
        ph = "rest" if os.path.exists(out + ".loaded") else "load"
        s = _sample(pr.pid)
        pk[ph] = [max(a, b) for a, b in zip(pk[ph], s)]
        samples += 1
        time.sleep(0.2)
    res = {"rc": pr.returncode, "wall_s": round(time.time() - t, 1), "wall_mono_s": round(time.monotonic() - tm, 1),
           "samples": samples}
    for ph, (rss, pss, big, n) in pk.items():
        res[f"{ph}_rss_sum_peak_mb"], res[f"{ph}_pss_sum_peak_mb"] = round(rss), round(pss)
        res[f"{ph}_largest_rss_mb"], res[f"{ph}_processes_max"] = round(big), n
    return res


def _rows():
    out = []
    for f in sorted(glob.glob(os.path.join(RES, "b1", PROJECT, "rows.w*.jsonl"))):
        for line in open(f):
            if line.strip():
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    return out


def pairs(work):
    """The rule above: the eligible rows, then the seeded sample of N, by rank."""
    ok = []
    for r in _rows():
        if r.get("status") != "ok" or not str(r.get("format", "")).endswith("/" + TAG):
            continue
        d = os.path.join(work, "b1", r["id"][:12])
        if not os.path.exists(os.path.join(d, "covmap.json")):
            continue
        sels = [os.path.join(d, f"{sc}_selections.json") for sc in ("S", "F")]
        if not all(os.path.exists(f) and "proviso" in json.load(open(f)) for f in sels):
            continue
        ok.append(r)
    ok = sorted({r["id"]: r for r in ok}.values(), key=lambda r: (r.get("rank", 10 ** 9), r["id"]))
    pick = random.Random(SEED).sample(ok, N)
    return len(ok), sorted(pick, key=lambda r: (r.get("rank", 10 ** 9), r["id"]))


def _diff(a, b):
    if a is None or b is None:
        return ([] if a == b else ["<full suite>" if a is None else f"<{len(a)} tests>"],
                [] if a == b else ["<full suite>" if b is None else f"<{len(b)} tests>"])
    return sorted(set(a) - set(b)), sorted(set(b) - set(a))


def _save(doc):
    os.makedirs(OUTD, exist_ok=True)
    path = os.path.join(OUTD, f"{PROJECT}.json")
    json.dump(doc, open(path + ".tmp", "w"), indent=1, sort_keys=True)
    os.replace(path + ".tmp", path)


def _beside():
    try:
        u = subprocess.run(["systemctl", "--user", "list-units", "--type=service", "--state=running", "--no-legend"],
                           capture_output=True, text=True).stdout.split("\n")
        return sorted(x.split()[0] for x in u if x.strip() and not x.split()[0].startswith(("dbus", "wsl-keepalive")))
    except OSError:
        return []


def measure():
    import b1
    b1.use(PROJECT)
    PL = b1.PL
    n_ok, pick = pairs(PL.WORK)
    D = os.path.join(PL.WORK, "valuerts_memory")
    os.makedirs(D, exist_ok=True)
    doc = {"project": PROJECT, "proviso": os.environ.get("PROVISO_TAG"), "python": PL.PY, "started": _now(),
           "rule": f"rows of format .../{TAG}, status ok, with covmap.json and S/F_selections.json ('proviso'); "
                   f"random.Random({SEED}).sample(by rank then id, {N}), then by rank",
           "eligible": n_ok, "pairs": [r["id"] for r in pick], "ranks": [r.get("rank") for r in pick],
           "mem_available_mb_at_start": None, "beside_at_start": _beside(), "status": "running", "results": {}, "jsonload": {}}
    try:
        doc["mem_available_mb_at_start"] = int(next(l for l in open("/proc/meminfo")
                                                    if l.startswith("MemAvailable")).split()[1]) // 1024
    except (OSError, StopIteration, ValueError):
        pass
    _save(doc)
    tree = PL.make_tree("vmem", pick[0]["parent"])
    b1.use_targets(tree)
    if PL.CFG.get("sync"):
        PL.CFG["sync"](tree, PL.PY)
    for r in pick:
        c, p = r["id"], r["parent"]
        d = os.path.join(PL.WORK, "b1", c[:12])
        mapf = os.path.join(d, "covmap.json")
        rec = {"rank": r.get("rank"), "parent": p, "map_mb": round(os.path.getsize(mapf) / 1048576, 1),
               "beside": _beside(), "scenarios": {}}
        for sc in ("S", "F"):
            b1.to_parent(tree, p)
            (b1.apply_source if sc == "S" else b1.apply_full)(tree, p, c)
            shutil.rmtree(os.path.join(tree, ".dc-engine"), ignore_errors=True)   # cold: no import-time state kept
            out = os.path.join(D, f"{c[:12]}-{sc}.json")
            res = _run_sampled([PL.PY, os.path.abspath(__file__), "step", mapf, tree, out], out,
                               os.path.join(D, f"{c[:12]}-{sc}.log"))
            st = json.load(open(out)) if res["rc"] == 0 and os.path.exists(out) else {}
            ref = json.load(open(os.path.join(d, f"{sc}_selections.json")))["proviso"]
            sel = st.pop("selection", "<no result>")
            if res["rc"] == 0 and st:
                only_new, only_stored = _diff(sel, ref)
                res["equal"] = not only_new and not only_stored
                res["selected"] = None if sel is None else len(sel)
                res["stored_selected"] = None if ref is None else len(ref)
                res["only_new"], res["only_stored"] = only_new[:50], only_stored[:50]
            else:
                res["equal"] = False
            res.update(st)
            rec["scenarios"][sc] = res
            print(_now(), PROJECT, c[:12], sc, "equal" if res["equal"] else "DIFFERS/FAILED",
                  {k: res.get(k) for k in ("rc", "load_s", "select_s", "load_pss_sum_peak_mb", "rest_pss_sum_peak_mb",
                                           "vmhwm_end_mb")}, flush=True)
            b1.to_parent(tree, p)
            doc["results"][c] = rec
            _save(doc)
            if not res["equal"]:
                doc["status"] = f"stopped: {c[:12]} {sc} differs from the stored v{TAG} selection or failed"
                doc["ended"] = _now()
                _save(doc)
                return 3
        out = os.path.join(D, f"{c[:12]}-json.json")
        jr = _run_sampled([PL.PY, os.path.abspath(__file__), "jsonstep", mapf, out], out,   # no split: all "load"
                          os.path.join(D, f"{c[:12]}-json.log"))
        if jr["rc"] == 0 and os.path.exists(out):
            jr.update(json.load(open(out)))
        doc["jsonload"][c] = jr
        print(_now(), PROJECT, c[:12], "json.load", {k: jr.get(k) for k in ("rc", "load_s", "load_pss_sum_peak_mb",
                                                                           "vmhwm_end_mb")}, flush=True)
        _save(doc)
    doc["status"], doc["ended"] = "done", _now()
    _save(doc)
    return 0


def report():
    """results/VALUERTS_MEMORY.md from results/valuerts_memory/sqlalchemy.json and the stored TOOL_COST recordings
    (results/toolcost/<project>.json, steps vr_record and vr_select). MB is MiB (kB / 1024); the 4 GB of F6 is 4096 MB."""
    d = json.load(open(os.path.join(OUTD, f"{PROJECT}.json")))
    L = ["# ValueRTS's own memory on B1 sqlalchemy (v2.5.1)", "",
         f"Written {_now()} by `research/v2/valuerts_memory.py report` from results/valuerts_memory/{PROJECT}.json "
         f"(`measure`, {d.get('started')} to {d.get('ended')}, status {d.get('status')}).", "",
         "**Scoring rule:** none. This report measures memory and time only, and no test is run.", ""]
    rs = d["results"]
    pss = [sc["rest_pss_sum_peak_mb"] for r in rs.values() for sc in r["scenarios"].values()]
    hwm = [sc["vmhwm_end_mb"] for r in rs.values() for sc in r["scenarios"].values()]
    lpss = [sc["load_pss_sum_peak_mb"] for r in rs.values() for sc in r["scenarios"].values()]
    eq = [sc["equal"] for r in rs.values() for sc in r["scenarios"].values()]
    jl = d.get("jsonload") or {}
    L += ["## Answer", "",
          "- **The 11.6 GB figure.** It is not ValueRTS's own peak. It is the B1 worker's maximum resident size "
          "(`worker_maxrss_mb` 11,645 MB, results/b1/SQLALCHEMY_OOM.md): one process that loads ValueRTS's map and "
          "runs all six tools' selections inside itself.",
          f"- **ValueRTS's own selection peak.** Across {len(pss)} cold selections ({len(rs)} pairs, scenarios S and "
          f"F), each in a fresh process: **{min(pss):,} to {max(pss):,} MB** PSS of the process tree, and "
          f"{min(hwm):,} to {max(hwm):,} MB as VmHWM of the process.",
          f"- **Most of that peak is the map load.** Load alone peaks at {min(lpss):,} to {max(lpss):,} MB, and a "
          "plain `json.load` of the same map peaks at "
          f"{min(v['load_pss_sum_peak_mb'] for v in jl.values()):,} to "
          f"{max(v['load_pss_sum_peak_mb'] for v in jl.values()):,} MB. The selection itself adds about "
          f"{min(p - l for p, l in zip(pss, lpss)):,} to {max(p - l for p, l in zip(pss, lpss)):,} MB.",
          f"- **Selections reproduced.** {sum(eq)} of {len(eq)} selections equal the stored v2.5.1 ones.",
          f"- **F6's condition** (ValueRTS's own selection peak above 4 GB, 4,096 MB): "
          f"{'**met**' if max(max(pss), max(hwm)) > 4096 else 'not met'}. The highest PSS is {max(pss):,} MB and "
          f"the highest VmHWM is {max(hwm):,} MB. {sum(1 for p in pss if p > 4096)} of {len(pss)} selections "
          f"peak above 4,096 MB by PSS, and {sum(1 for h in hwm if h > 4096)} of {len(hwm)} by VmHWM.", ""]
    L += ["## Set-up", "",
          f"- **Pairs.** {d.get('rule')}. Ranks {d.get('ranks')} of {d.get('eligible')} eligible.",
          f"- **Version.** {d.get('proviso')}, the project's interpreter ({d.get('python')}).",
          "- **Process.** Each selection runs in a fresh process, cold: the tree's import-time state was removed first.",
          "- **Unit.** vrmem on the main slice: MemoryMax 14G, no swap, CPUQuota 1200%.",
          f"- **Beside it at the start:** {', '.join(d.get('beside_at_start') or [])}. MemAvailable at the start was "
          f"{d.get('mem_available_mb_at_start'):,} MB. Memory peaks are per process tree; the times were measured "
          "beside those units.", "",
          "## Per pair and scenario", "",
          "| Rank | Pair | Map MB | Sc. | Selected (stored) | Equal | Load s | Select s | Load PSS peak MB | "
          "Peak PSS MB (whole call) | VmHWM after load MB | VmHWM end MB |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c, r in sorted(rs.items(), key=lambda kv: kv[1].get("rank", 0)):
        for s, x in sorted(r["scenarios"].items(), reverse=True):
            n = lambda v: "full suite" if v is None else f"{v:,}"
            L.append(f"| {r.get('rank')} | {c[:12]} | {r.get('map_mb')} | {s} | {n(x['selected'])} "
                     f"({n(x['stored_selected'])}) | {'yes' if x['equal'] else '**no**'} | {x['load_s']} | "
                     f"{x['select_s']} | {x['load_pss_sum_peak_mb']:,} | {x['rest_pss_sum_peak_mb']:,} | "
                     f"{x['vmhwm_after_load_mb']:,} | {x['vmhwm_end_mb']:,} |")
    L += ["", "\"Load\" covers the interpreter start and the map load. \"Whole call\" is the highest point after the map "
          "is loaded, so it includes the loaded map.", "",
          "## A plain json.load of the same maps", "",
          "| Pair | Keys | Load s | PSS peak MB | VmHWM MB |", "|---|---|---|---|---|"]
    for c, v in jl.items():
        L.append(f"| {c[:12]} | {v.get('keys'):,} | {v['load_s']} | {v['load_pss_sum_peak_mb']:,} | {v['vmhwm_end_mb']:,} |")
    L += ["", "## Beside it: ValueRTS in the stored TOOL_COST recordings, every project", "",
          "These come from one measured pair per project (results/toolcost/<project>.json). Recording peaks are listed "
          "beside selection peaks, as the largest process's RSS.", "",
          "| Recording (file) | Map MB | Recording peak MB | Selection peak MB | RSS after map load MB |", "|---|---|---|---|---|"]
    for f in sorted(glob.glob(os.path.join(RES, "toolcost", "*.json"))):
        try:
            t = json.load(open(f))
        except ValueError:
            continue
        st = t.get("steps") or {}
        rec, sel = st.get("vr_record") or {}, st.get("vr_select") or {}
        if not rec and not sel:
            continue
        L.append(f"| {os.path.basename(f)[:-5]} | {rec.get('map_mb', '')} | "
                 f"{rec.get('largest_process_mb', rec.get('rss_sum_peak_mb', '')):,} | "
                 f"{sel.get('largest_process_mb', sel.get('rss_sum_peak_mb', '')):,} | {sel.get('rss_after_map_load_mb', '')} |")
    open(os.path.join(RES, "VALUERTS_MEMORY.md"), "w").write("\n".join(L) + "\n")
    print("written", os.path.join(RES, "VALUERTS_MEMORY.md"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "step":
        step(*a[1:4])
    elif a[0] == "jsonstep":
        jsonstep(*a[1:3])
    elif a[0] == "pairs":
        import b1
        b1.use(PROJECT)
        n, pick = pairs(os.path.join(b1.PL.BASE_WORK, PROJECT))
        print(f"{n} eligible; chosen:")
        for r in pick:
            print(r.get("rank"), r["id"])
    elif a[0] == "measure":
        sys.exit(measure())
    elif a[0] == "report":
        report()
    else:
        sys.exit(__doc__)
