"""overlap_note.py (user, 2026-12-02): B1 pairs that were being run while a multi-CPU diagnosis ran beside the main
slice, so their timings can be excluded or checked later.

  overlap_note.py check PROJECT    -> results/b1/<project>/timing_overlap.json (pairs, their activity span, the windows)
  overlap_note.py mark PROJECT     adds "timing_note" to those rows in rows.w*.jsonl (only when no b1.py run on the
                                   project is writing rows)
A pair's activity span: from its plain run's start (base_outcomes.json's write time minus the row's base_s, or the
pair folder's first file minus 10 minutes when unknown) to the last file written in its folder."""
from __future__ import annotations

import glob
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
# multi-CPU xarray diagnostics beside the main slice (start, end, what), UTC
WINDOWS = [("2026-12-01T11:53:58Z", "2026-12-01T11:59:28Z", "xarray full plain run, no CPU limit (crash reproduction)"),
           ("2026-12-02T09:01:54Z", "2026-12-02T09:05:39Z", "xarray full plain run, 4 CPUs"),
           ("2026-12-02T09:06:40Z", "2026-12-02T09:15:29Z", "xarray test_backends.py x2 (4 CPUs) and the h5py-blocked try"),
           ("2026-12-02T09:17:40Z", "2026-12-02T09:47:21Z", "xarray test_backends.py arms, 9 runs (4 CPUs)")]
ONE_CPU = [("2026-12-02T08:27:06Z", "2026-12-02T08:49:45Z", "xarray full plain run, 1 CPU"),
           ("2026-12-02T08:50:52Z", "2026-12-02T08:54:14Z", "xarray two files alone x3 caps, 1 CPU"),
           # (2026-12-03, user) the held-out Step 4 pre-check (install + collect-only, side slice, 1 CPU)
           ("2026-12-02T17:45:00Z", "2026-12-02T18:06:14Z", "held-out pre-check (install and collect-only), 1 CPU")]


# (2026-12-03, user) a second main-slice project run beside another (B1 dask's 3 pairs and B1 xarray beside B1
# sqlalchemy): windows written by beside.sh to overnight/main_overlap.json as [start, end or null (still open), what]
MAIN_FILE = os.path.join(W, "overnight", "main_overlap.json")
MAIN = [tuple(w) for w in (json.load(open(MAIN_FILE)) if os.path.exists(MAIN_FILE) else [])]


def _t(s):
    return time.mktime(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ")) - time.timezone


def _rows(project):
    out = {}
    for f in glob.glob(os.path.join(RES, "b1", project, "rows.w*.jsonl")):
        for line in open(f):
            r = json.loads(line)
            out[r["id"][:12]] = r
    return out


def check(project):
    rows = _rows(project)
    res = []
    for d in sorted(glob.glob(os.path.join(W, project, "b1", "*/"))):
        pair = os.path.basename(d.rstrip("/"))
        files = [os.path.join(dp, f) for dp, _, fs in os.walk(d) for f in fs]
        if not files:
            continue
        mt = [os.path.getmtime(f) for f in files]
        r = rows.get(pair)
        b = os.path.join(d, "base_outcomes.json")
        start = (os.path.getmtime(b) - (r.get("base_s") or 0)) if (r and os.path.exists(b) and r.get("base_s")) else min(mt) - 600
        end = max(mt)
        hit = [w[2] for w in WINDOWS if _t(w[0]) < end and _t(w[1]) > start]
        hit1 = [w[2] for w in ONE_CPU if _t(w[0]) < end and _t(w[1]) > start]
        hitm = [w[2] for w in MAIN if _t(w[0]) < end and (w[1] is None or _t(w[1]) > start)]
        if hit or hit1 or hitm:
            res.append({"pair": pair, "row": bool(r), "status": (r or {}).get("status"),
                        "span": [time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(start)),
                                 time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(end))],
                        "multi_cpu": hit, "one_cpu": hit1, "main_beside": hitm})
    out = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "windows_multi_cpu": WINDOWS,
           "windows_one_cpu": ONE_CPU, "windows_main_beside": MAIN, "pairs": res}
    p = os.path.join(RES, "b1", project, "timing_overlap.json")
    json.dump(out, open(p, "w"), indent=1)
    print(p, len(res), "pairs overlap", [x["pair"] for x in res])


def mark(project):
    o = json.load(open(os.path.join(RES, "b1", project, "timing_overlap.json")))
    by = {x["pair"]: x for x in o["pairs"]}
    for f in glob.glob(os.path.join(RES, "b1", project, "rows.w*.jsonl")):
        rows = [json.loads(l) for l in open(f) if l.strip()]
        for r in rows:
            x = by.get(r["id"][:12])
            if x and (x["multi_cpu"] or x["one_cpu"]):
                r["timing_note"] = ("run while diagnostics used the machine beside the main slice ("
                                    + "; ".join(x["multi_cpu"] + [w + " (1 CPU)" for w in x["one_cpu"]])
                                    + f"); pair active {x['span'][0]} to {x['span'][1]}: check or exclude its timings")
            if x and x.get("main_beside"):   # (2026-12-03) its own field, so both notes can stand
                r["timing_note_beside"] = ("run while two main-slice projects ran at once, each on its own CPUs ("
                                           + "; ".join(x["main_beside"]) + f"); pair active {x['span'][0]} to "
                                           f"{x['span'][1]}: absolute seconds (base_s, record_s, testmon_record_s, "
                                           "tool set-up and selection_s, run_s, secs) are not comparable with pairs run "
                                           "alone; time_share is a ratio within the pair's own plain run")
        tmp = f + ".tmp"
        with open(tmp, "w") as fh:
            for r in rows:
                fh.write(json.dumps(r) + "\n")
        os.replace(tmp, f)
    print("marked", len(by))


if __name__ == "__main__":
    {"check": check, "mark": mark}[sys.argv[1]](sys.argv[2])
