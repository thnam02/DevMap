"""b1c_smoke.py (user, 2026-12-22; B1C_PREREG.md step 4): the smoke test of a tool before it touches B1c.

B1's own pair runner (b1.run_pair, through b1c_tools.run: the tag's ValueRTS, the per-pair check) on ONE B1 pair (never a
B1c pair: B1c excludes B1's commits), with only the tools under test switched on beside ValueRTS and the traditional
rule (B1C_TOOLS). The plain runs are made afresh in a scratch folder (PL.WORK/b1smoke/ID12, tree "smoke-..."). Each
tool's selection per scenario (tests selected, files selected) is compared with the stored B1 row of the same pair
(results/b1/PROJECT/rows.w*.jsonl, not superseded). Selection counts only: no score, no comparison between tools.

  B1C_TOOLS=namerts python b1c_smoke.py PROJECT B1_RANK      -> results/b1c/smoke/TOOLS-PROJECT-rRANK.json"""
import glob
import json
import os
import shutil
import sys
import time

if len(sys.argv) != 3:
    sys.exit(__doc__)
NAME, RANK = sys.argv[1], int(sys.argv[2])
sys.argv = ["b1c_tools.py"]
import b1c_tools as T  # noqa: E402

C, PL = T.C, T.PL
HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = sorted(T.TOOLS)


def stored_row():
    # (2026-12-23) a superseded entry is the old row itself plus its "superseded" reason; a pair rerun under the same id
    # (B1 datasette, 28 Nov: every pair re-run) keeps its rank and id, so the old row is matched by its whole content
    sup = set()
    f = os.path.join(HERE, "results", "b1", NAME, "superseded.jsonl")
    if os.path.exists(f):
        for x in open(f):
            if x.strip():
                d = json.loads(x)
                d.pop("superseded", None)
                sup.add(json.dumps(d, sort_keys=True))
    got = None
    for f in sorted(glob.glob(os.path.join(HERE, "results", "b1", NAME, "rows.w*.jsonl"))):
        for x in open(f):
            r = json.loads(x)
            if r.get("rank") == RANK and r.get("status") == "ok" and json.dumps(r, sort_keys=True) not in sup:
                got = r
    return got


def main():
    C.use(NAME)
    ref = stored_row()
    if ref is None:
        sys.exit(f"no stored B1 row for {NAME} rank {RANK}")
    cpus = os.environ.get("B1C_CPUS")
    if cpus:
        os.sched_setaffinity(0, {int(c) for c in cpus.split(",")})
    out_dir = os.path.join(PL.WORK, "b1smoke", ref["id"][:12])
    tree = f"smoke-{'-'.join(TOOLS)}-r{RANK}"
    t = time.time()
    try:
        row = T.run(ref["parent"], ref["id"], None, tree, out_dir)
        err = None
    except Exception as e:  # noqa: BLE001
        row, err = {}, repr(e)[:500]
    cmp = {}
    for sc in ("S", "F"):
        for tool in TOOLS:
            new = ((row.get(sc) or {}).get("tools") or {}).get(tool)
            old = ((ref.get(sc) or {}).get("tools") or {}).get(tool)
            pick = (lambda d: None if not isinstance(d, dict) else {k: d.get(k) for k in ("selected", "files", "error")})
            cmp[f"{sc} {tool}"] = {"smoke": pick(new), "stored_b1": pick(old),
                                   "same": pick(new) is not None and pick(new) == pick(old)}
    extra = {k: row.get(k) for k in ("namerts_init_s", "ekstap_init_s", "record_s", "testmon_record_s", "base_s", "secs",
                                     "tools_available", "status", "error", "warm_base") if k in row}
    res = {"project": NAME, "b1_rank": RANK, "id": ref["id"], "parent": ref["parent"], "tools": TOOLS, "error": err,
           "compare": cmp, "all_same": all(v["same"] for v in cmp.values()), "secs": round(time.time() - t, 1),
           "stored_b1": {k: ref.get(k) for k in ("namerts_init_s", "ekstap_init_s", "secs")}, "run": extra,
           "machine": os.environ.get("B1C_MACHINE", "pc"), "tag": T.TAG, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    od = os.path.join(HERE, "results", "b1c", "smoke")
    os.makedirs(od, exist_ok=True)
    with open(os.path.join(od, f"{'-'.join(TOOLS)}-{NAME}-r{RANK}.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    shutil.rmtree(os.path.join(PL.WORK, "trees", tree), ignore_errors=True)
    print(json.dumps({"all_same": res["all_same"], "error": err, "compare": cmp}))


if __name__ == "__main__":
    main()
