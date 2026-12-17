"""(user, 2026-12-17) Track C completeness: for every benchmark, project and configuration, the planned scenario rows
(counted: v26_write.coverage's rule) against the rows measured (a score for that configuration), the rows with an error
for it, and every Track C unit whose memory peak reached the side slice's 2 GB cap (the journal's peak; 2.0G), with
whether it finished, was killed, and whether its project lost rows. Read only.

  python v26_completeness.py [OUT_MD]   (default results/V26_COMPLETENESS.md; JSON beside it in results/v26)
"""
from __future__ import annotations

import collections
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import v26_eval as V  # noqa: E402
import v26_write as WR  # noqa: E402

CAP_MB = 2040   # the journal prints 2.0G for anything from 2,000 to 2,048 MB


def main():
    out_md = sys.argv[1] if len(sys.argv) > 1 else os.path.join(V.RES, "V26_COMPLETENESS.md")
    data = collections.defaultdict(list)
    for b, p, i, sc, recs, x in WR.items():
        data[b].append((p, i, sc, recs, x))
    cov = WR.coverage(data)
    cfgs = ["off"] + WR.FIX_ROWS
    tab = {}
    for b in ("b1", "b1b", "b3"):
        for p, (meas_all, planned) in sorted((cov.get(b) or {}).items()):
            rows = [r for r in data.get(b, []) if r[0] == p]
            per = {}
            for c in cfgs:
                per[c] = {"measured": sum(1 for r in rows if "score" in (r[3].get(c) or {})),
                          "error": sum(1 for r in rows if "error" in (r[3].get(c) or {}))}
            tab[f"{b} {p}"] = {"bench": b, "project": p, "planned": planned, "all_configs": meas_all, "per_config": per,
                               "row_errors": sum(1 for r in rows if "error" in r[4])}
    peaks = WR.unit_peaks()
    side = [u for u in peaks if u["unit"].startswith(("v26eval-select", "v26x")) and u["peak_mb"] >= CAP_MB]
    capped = []
    for u in side:
        name = u["unit"]
        if name.startswith("v26eval-select-"):
            rest = name[len("v26eval-select-"):]
            b, _, p = rest.partition("-")
            keys = [k for k in tab if k.startswith(f"{b} ") and (not p or k == f"{b} {p}")]
        else:
            keys = []
        lost = {k: tab[k]["planned"] - tab[k]["all_configs"] for k in keys if tab[k]["planned"] > tab[k]["all_configs"]}
        capped.append({**u, "outcome": "killed (oom-kill)" if u["oom"] else "finished",
                       "projects": keys, "rows_missing": lost})
    res = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "table": tab, "capped_runs": capped}
    json.dump(res, open(os.path.join(V.OUTR, "completeness.json"), "w"), indent=1)
    L = ["# Track C completeness (user, 2026-12-17)", "",
         f"Written {res['written']} by `research/v2/v26_completeness.py` from Track C's records and the systemd journal. "
         "Planned: counted scenario rows (B1 every v2.5.1 scenario row, B1b the counted instances, B3 the sample). "
         "Measured: rows with a score for the configuration. Errors: rows whose record for the configuration is an "
         "error. Main-slice items still queued (b1 sympy running; sqlalchemy, b3 sympy, b1b sympy, dask, xarray's 16 "
         "rows) are counted as they stand now.", "",
         "| Bench | Project | Planned | All configurations | " + " | ".join(cfgs) + " | Missing |",
         "|---|---|---|---|" + "---|" * len(cfgs) + "---|"]
    for k, v in tab.items():
        cells = [f"{v['per_config'][c]['measured']}" + (f" ({v['per_config'][c]['error']} err)" if v['per_config'][c]['error'] else "")
                 for c in cfgs]
        L.append(f"| {v['bench'].upper()} | {v['project']} | {v['planned']} | {v['all_configs']} | " + " | ".join(cells)
                 + f" | {v['planned'] - v['all_configs'] or ''} |")
    L += ["", "## Runs that reached the 2 GB cap (side slice; the journal's memory peak)", "",
          "| Unit | Ended (UTC) | Peak MB | Outcome | Rows missing in its project(s) |", "|---|---|---|---|---|"]
    for u in capped:
        L.append(f"| {u['unit']} | {u['at']} | {u['peak_mb']:,.0f} | {u['outcome']} | "
                 + (", ".join(f"{k}: {n}" for k, n in u["rows_missing"].items()) or "none") + " |")
    open(out_md, "w").write("\n".join(L) + "\n")
    print(out_md)
    print("\n".join(L))


if __name__ == "__main__":
    main()
