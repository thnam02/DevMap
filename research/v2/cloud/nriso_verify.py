"""cloud/nriso_verify.py (user, 2026-12-21): before NameRTS's isolated results are merged into any table, for every
NameRTS job whose record says success (results/cloud/jobs/nriso-BENCH-NAME.json, exit 0; set-aside records excluded):
its row count must equal the number of cases it was given. Cases given = namerts_isolation.py's own case list for the
job (NRISO_FULL=1): B1 b1_pairs(project), B1b b1b_ids for the repo, B3 the stored ok cases with a NameRTS entry
(run_b3's list); less the pairs the user decided not to run (DECIDED). Rows = entries of that bench and project in the
job's output (results/cloud/nriso/BENCH-NAME.json) without an error. A job that falls short is listed; its results
are not merged into a table until the shortfall is explained.
  python cloud/nriso_verify.py        -> results/cloud/nriso/VERIFY.md and verify.json; exit 1 if any job falls short"""
from __future__ import annotations

import glob
import json
import os
import re
import sys
import time

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, V)
os.environ["NRISO_FULL"] = "1"
J = os.path.join(V, "results", "cloud", "jobs")
O = os.path.join(V, "results", "cloud", "nriso")
# (user decisions) pairs not run in isolation, by the user's decision: not counted as given
DECIDED = {("b1", "dask"): "chunk 3's pairs: did not run in isolation (memory), user 2026-12-21",
           ("b1", "sympy"): "did not run in isolation (memory), user 2026-12-21"}


def given(bench, name):
    import namerts_isolation as NI
    if bench == "b1":
        return {f"B1/{name}/{r['id'][:12]}" for _, r, _ in NI.b1_pairs(name)}
    if bench == "b1b":
        import rescore_v232 as RS
        os.environ["NRISO_REPOS"] = name
        return {f"B1b/{i}" for i in NI.b1b_ids(RS._b1b().rows())}
    import b3
    import b3_testmon_rerun as TM
    stored = TM.stored_rows()
    out = set()
    for x, cs in b3.cases():
        if x["repo"] != name:
            continue
        out |= {f"B3/{c['id']}" for c in cs if c["id"] in stored and stored[c["id"]][1].get("status") == "ok"
                and isinstance(((stored[c["id"]][1].get("A") or {}).get("tools") or {}).get("namerts"), dict)
                and "selected" in stored[c["id"]][1]["A"]["tools"]["namerts"]}
    return out


def main():
    out, short = [], []
    for f in sorted(glob.glob(os.path.join(J, "nriso-*.json"))):
        base = os.path.basename(f)[len("nriso-"):-5]
        if ".aside" in base or base.endswith(".note") or re.search(r"-c\d+$", base):   # chunk records: the merged one counts
            continue
        rec = json.load(open(f))
        if rec.get("exit") != 0:
            continue
        bench, name = base.split("-", 1)
        res_f = os.path.join(O, f"{bench}-{name}.json")
        res = json.load(open(res_f)).get("pairs", {}) if os.path.exists(res_f) else {}
        g = given(bench, name)
        prefix = {"b1": f"B1/{name}/", "b1b": "B1b/", "b3": "B3/"}[bench]
        have = {k for k, v in res.items() if k in g and "error" not in v}
        err = {k for k, v in res.items() if k in g and "error" in v}
        missing = sorted(g - have)
        row = {"job": f"nriso-{base}", "record": rec.get("result") or "success", "given": len(g), "rows": len(have),
               "errors": len(err), "missing": missing[:40], "missing_n": len(missing),
               "decided": DECIDED.get((bench, name)), "other_entries_in_file": len([k for k in res if not k.startswith(prefix)])}
        out.append(row)
        if missing:
            short.append(row)
    json.dump({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "jobs": out}, open(os.path.join(O, "verify.json"), "w"),
              indent=1)
    L = ["# NameRTS isolated jobs: rows against cases given", "",
         f"Checked {time.strftime('%Y-%m-%d %H:%M', time.gmtime())}Z (cloud/nriso_verify.py; user, 2026-12-21: before any "
         "merge into a table). Jobs whose record says success only; cases given = namerts_isolation.py's own list.", "",
         "| job | cases given | rows | rows with an error | missing | note |", "|---|---|---|---|---|---|"]
    for r in out:
        L.append(f"| {r['job']} | {r['given']} | {r['rows']} | {r['errors']} | {r['missing_n']} | {r['decided'] or ''} |")
    L += ["", f"**Falling short: {len(short)} job(s)**" + (": " + ", ".join(r["job"] for r in short) if short else ".")]
    open(os.path.join(O, "VERIFY.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))
    sys.exit(1 if short else 0)


if __name__ == "__main__":
    main()
