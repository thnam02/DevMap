"""callfail_replay.py (user, 2026-12-24): results/stats/PLAN.md section 14, exploratory. ValueRTS v2.6.2's default
selection against the variant callfail-always (a test whose map entry has "ok": false is selected whenever package code
changed, as an `always` entry is), replayed from the stored recordings only (stored maps, base outcomes, confirmed
failures; no test is run, no recording is redone) on B1 (S and F), B1b (R) and B3 (A). Not held-out, not B1c.

The variant is the side branch explore/callfail-always (from proviso-v2.6.2, worktree ~/proviso-work/cfa-wt, one
change in impact._selection behind PROVISO_CALLFAIL_ALWAYS; "0" gives v2.6.2's selection). Both configurations run from
that branch's src in one process, on one tree and one map load per item:
  default   PROVISO_CALLFAIL_ALWAYS=0, PROVISO_FIX/OFF/MODE unset (v2.6.2 as released)
  callfail  PROVISO_CALLFAIL_ALWAYS=1, the same otherwise
Items, trees, universes and scoring are Track E's (v26_rerun.py through v262_rerun.setup, as abl262.py uses them), with
b1.score and the visible rule; the SafeR reference counts (skipped_*) are not computed (not used here). The default is
checked on every item against Track E's stored v2.6.0 raw default selection (<sc>.selections_rerun, configuration
"v2.6.0") and its scored entry (rerun-v2.6.0/rows.jsonl).

Records (one per item, appended, resumable): <PROVISO_WORK>/cfareplay/<bench>[_<project>].jsonl
B1b: where no B1b worker tree still holds the map's fixed commit, it is rebuilt (fetch_or_rebuild) and used only if
its commit id equals the map's; such records carry fixed_commit_rebuilt. With CFA_SUBSTITUTE=1 (a second pass) a rebuilt
commit whose id differs stands in for the map's commit in memory (fixed_commit_rebuilt.substituted_for); those items are
reported apart.
Gate before each item: no timing block (v262_rerun._timing_blocks), C: free at least 8.5 GiB (else this job's own tree
is deleted and it waits), then sidegate. Run under nice 19 / ionice idle with a memory cap.

  callfail_replay.py preflight | b1 PROJECT | b1b | b3 | status
  callfail_replay.py write      results/CALLFAIL_ALWAYS_REPLAY.md and .json from the records"""
from __future__ import annotations

import contextlib
import json
import os
import statistics
import subprocess
import sys
import time

WT = os.path.expanduser("~/proviso-work/cfa-wt")
os.environ["V262_TREE"] = WT            # v262_rerun imports the branch's src before anything else
BRANCH = "explore/callfail-always"
BR_COMMIT = "2bb9d7ec1184d1a3b4b5ddb976b3e5b1e5cc2181"
SWITCH = "PROVISO_CALLFAIL_ALWAYS"
CONFS = [("default", "0"), ("callfail", "1")]
KEYS = ("PROVISO_FIX", "PROVISO_OFF", "PROVISO_MODE", SWITCH)
C_STOP = 8.5            # GiB
WAIT_S = 300

import v262_rerun as G  # noqa: E402
from dc_engine import impact as I  # noqa: E402

R, V, PL = G.R, G.V, G.PL
RES = R.RES
OUT = os.path.join(PL.BASE_WORK, "cfareplay")
B1_ORDER = ["pvlib", "pygments", "loguru", "datasette", "sqlglot", "pylint", "seaborn", "sympy", "sphinx", "xarray",
            "dask", "sqlalchemy"]
LOG = os.path.join(OUT, "run.log")


def log(*a):
    line = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + " ".join(str(x) for x in a)
    print(line, flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(LOG, "a") as fh:
        fh.write(line + "\n")


def git(*a):
    return subprocess.run(["git", "-C", WT, *a], capture_output=True, text=True).stdout.strip()


def preflight(rel=None):
    bad = []
    head = git("rev-parse", "HEAD")
    if head != BR_COMMIT:
        bad.append(f"branch worktree HEAD is {head[:12]}, not {BR_COMMIT[:12]}")
    if git("status", "--porcelain", "--", "src"):
        bad.append("src/ has uncommitted changes")
    diff = git("diff", "--name-only", "proviso-v2.6.2", "HEAD", "--", "src").split()
    if diff != ["src/dc_engine/impact.py"]:
        bad.append(f"branch differs from proviso-v2.6.2 in {diff}")
    if not os.path.realpath(I.__file__).startswith(os.path.realpath(WT) + os.sep):
        bad.append(f"dc_engine from {I.__file__}")
    if bad:
        sys.exit("callfail_replay preflight: " + "; ".join(bad))
    return {"commit": head[:12], "tag": BRANCH, "src_dirty": False}


@contextlib.contextmanager
def env_all(env):
    old = {k: os.environ.get(k) for k in KEYS}
    for k in KEYS:
        os.environ.pop(k, None)
    os.environ.update(env)
    try:
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


CUR = {"bench": None, "id": None}
REBUILT = {}


def fetch_or_rebuild(tree, src, want):
    """B1b: the map's fixed commit from the B1b worker trees (rescore_v232._fetch_commit, as Track E); where no worker
    tree still has it, rebuilt by rescore_v232._fixed_commit (base + test patch + fix, same identity and dates, as
    impacted.py and miss_causes.py do) and used only if the rebuilt commit id equals the map's (same content)."""
    import rescore_v232 as RS
    got = _FETCH(tree, src, want)
    if got or CUR["bench"] != "b1b" or not want:
        return got
    import swe_probe as P
    if "meta" not in CUR:
        CUR["meta"] = P.load_instances()
    fc = RS._fixed_commit(tree, src, CUR["meta"][CUR["id"]])
    REBUILT[CUR["id"]] = {"rebuilt": fc, "equal": fc == want}
    if fc == want:
        return fc
    if os.environ.get("CFA_SUBSTITUTE") == "1" and fc and CUR.get("cov") is not None:
        # second pass only (user's task: report what this changes): the rebuilt commit stands in for the map's, in
        # memory (the stored map is not changed); such items are reported apart, and used only where the default's
        # raw selection equals Track E's stored one
        CUR["cov"].setdefault("__base__", {})["commit"] = fc
        REBUILT[CUR["id"]]["substituted_for"] = want
        return fc
    return ""


def gate(item):
    w = item.split()
    CUR["bench"], CUR["id"] = (w[1], w[2]) if len(w) >= 3 else (None, None)
    said = set()
    while True:
        why = []
        tb = G._timing_blocks()
        if tb:
            why.append("timing block " + ",".join(tb))
        cf = G.c_free()
        if cf < C_STOP:
            G.after_row()   # this job's own tree only (trees/cfa and its cache folder)
            cf = G.c_free()
            if cf < C_STOP:
                why.append(f"C: free {cf:.2f} GiB (under {C_STOP})")
        if not why:
            break
        k = "; ".join(why)
        if k not in said:
            log("WAIT before", item, ":", k)
            said.add(k)
        time.sleep(WAIT_S)
    G._ORIG_GATE(item)
    log("item", item, f"C: {G.c_free():.2f} GiB")


# the plain-run outcomes file each item reads (for its skips file)
_LAST_BASE = {"path": None}
_jload = PL.jload


def _jload_seen(p, *a, **k):
    x = _jload(p, *a, **k)
    if x is not None and str(p).endswith("base_outcomes.json"):
        _LAST_BASE["path"] = p
    return x


PL.jload = _jload_seen


def skips_of():
    p = _LAST_BASE["path"]
    if not p or not os.path.exists(p + ".skips"):
        return None
    try:
        s = json.load(open(p + ".skips"))
    except ValueError:
        return None
    return s if isinstance(s, dict) else {k: "?" for k in s}


def redo(tree, cov, ctx, caches, rel):
    import b1
    import visible
    U, missing = b1.universe_at(cov, ctx.base, PL.failing(ctx.base), ctx.udef)
    cov, renamed = R.retree(cov, U, ctx.redo)
    if renamed:
        missing = sorted(set(U) - set(I.tests_of(cov)))
    tests = I.tests_of(cov)
    flagged = {n for n, v in tests.items() if v.get("ok") is False}
    always = {n for n, v in tests.items() if v.get("always")}
    edited = {n for n in U if n.split("::", 1)[0] in set(ctx.edited)}
    out = {}
    for name, val in CONFS:
        caches.use("on")
        with env_all({SWITCH: val}):
            t = time.time()
            sel, why = I.selection(tree, cov, PL.PY)
            secs = round(time.time() - t, 2)
        raw = None if sel is None else sorted(sel)
        S = set(U) if sel is None else set(PL.within(sel, U)) | set(missing)
        extra = {"full": sel is None, "reason": why.get("reason"), "selection_s": secs,
                 "changed_functions": len(why.get("changed_functions", [])),
                 "import_state_changed": len(why.get("import_state_changed", []))}
        e = b1.score({"proviso": S}, {"proviso": extra}, set(U), ctx.plain, ctx.truth, {}, ctx.edited)["proviso"]
        vs = {"tools": {"proviso": e}}
        visible.annotate_sc(vs, lambda t_, raw=raw: {"proviso": raw})
        if ctx.session:
            e["missed_visible"] = [] if e.get("selected") else list(e.get("missed") or [])
        if R.NOT_IN_HISTORY in str(why.get("reason") or ""):
            e = {"not_valid": f"refused: {why.get('reason')}"}
        out[name] = {"raw": raw, "entry": e, "S": S | edited}
    caches.done()
    d, v = out["default"]["S"], out["callfail"]["S"]
    sk = skips_of()
    added = []
    for n in sorted(v - d):
        o = ctx.base.get(n)
        kind = ("absent" if o is None else "failed" if not o[0] else
                (f"skip:{sk[n]}" if sk is not None and n in sk else "passed" if sk is not None
                 else "passed_or_skipped"))
        added.append([n, kind, round(float(o[1] or 0), 4) if o and o[0] else 0.0, n in flagged])
    check = {"universe": len(U), "failing": len(ctx.truth), "map_missing": len(missing), "renamed_tree_paths": renamed,
             "flagged_in_map": len(flagged), "flagged_in_universe": len(flagged & set(U)),
             "flagged_always_too": len(flagged & always), "skips_file": sk is not None,
             "base_outcomes": _LAST_BASE["path"], "removed": len(d - v), "added": added}
    return out, check


_E = {}


def track_e_row(bench, proj, rid):
    k = (bench, proj)
    if k not in _E:
        _E[k] = {r["id"]: r for r in V.rows_of([os.path.join(R.rows_dir(bench, proj, "rerun-v2.6.0"), "rows.jsonl")])}
    return _E[k].get(rid)


SAME_KEYS = ("selected", "time_share", "test_s", "full")


def new_rows(row, scens, res, checks, rel, src, meta, bench, proj, b3_universe=None):
    te = track_e_row(bench, proj, row["id"])
    rec = {"id": row["id"], **{k: row[k] for k in ("parent", "repo", "instance", "rank") if k in row},
           "map": meta.get("map"), "scenarios": list(scens),
           "proviso": {"branch": BRANCH, "commit": BR_COMMIT, "base_tag": "proviso-v2.6.2"},
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "track_e": None if te is None else {k: te.get(k) for k in ("status", "not_valid", "included", "inclusion",
                                                                       "collect_failure", "reproduced")}}
    for k in ("included", "inclusion", "collect_failure", "reproduced", "status"):
        if k in row:
            rec[k] = row[k]
    if row["id"] in REBUILT:
        rec["fixed_commit_rebuilt"] = REBUILT[row["id"]]
    for sc in scens:
        ent = {n: res[sc][n]["entry"] for n, _ in CONFS}
        ch = dict(checks[sc])
        stored_raw, stored_e = "missing", None
        if te and sc in te:
            stored_e = (te[sc].get("tools") or {}).get("proviso")
            f = (te[sc].get("selections_rerun") or {}).get("file")
            x = V.jl(os.path.join(PL.BASE_WORK, f)) if f else None
            if x is not None and "v2.6.0" in x:
                stored_raw = x["v2.6.0"]
        mine = res[sc]["default"]["raw"]
        ch["track_e_raw_equal"] = None if stored_raw == "missing" else (
            mine == (None if stored_raw is None else sorted(stored_raw)))
        if stored_e is not None and "not_valid" not in ent["default"]:
            dif = {k: [ent["default"].get(k), stored_e.get(k)] for k in SAME_KEYS
                   if k in stored_e and ent["default"].get(k) != stored_e.get(k)}
            for k in ("missed", "missed_visible"):
                if k in stored_e and sorted(ent["default"].get(k) or []) != sorted(stored_e.get(k) or []):
                    dif[k] = [len(ent["default"].get(k) or []), len(stored_e.get(k) or [])]
            ch["track_e_entry_differs"] = dif
        else:
            ch["track_e_entry_differs"] = None if stored_e is None else "not valid"
        ch["raw_len"] = {n: (None if res[sc][n]["raw"] is None else len(res[sc][n]["raw"])) for n, _ in CONFS}
        rec[sc] = ent
        rec.setdefault("check", {})[sc] = ch
    if bench == "b3":
        import b3 as B3
        A = row["A"]
        rec["b3"] = {}
        for k, e in rec["A"].items():
            try:
                rec["b3"][k] = B3.summary({"failing": A.get("failing"), "visible_rule": A.get("visible_rule"),
                                           "tools": {"proviso": e}}, row.get("universe_s"), b3_universe).get("proviso")
            except Exception as x:  # noqa: BLE001
                rec["b3"][k] = {"error": repr(x)[:200]}
    return {"cfa": rec}


def out_path(bench, proj):
    return os.path.join(OUT, f"{bench}_{proj}.jsonl" if proj else f"{bench}.jsonl")


def records(bench, proj):
    return {r["id"]: r for r in V.rows_of([out_path(bench, proj)])}


def done_ids(bench, proj):
    return set(records(bench, proj))


def append_row(bench, proj, conf_dir, rec):
    os.makedirs(OUT, exist_ok=True)
    with open(out_path(bench, proj), "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    G.after_row()


def _summary(res, checks, scens):
    return {sc: {"raw": {n: (None if res[sc][n]["raw"] is None else len(res[sc][n]["raw"])) for n, _ in CONFS},
                 "added": len(checks[sc]["added"])} for sc in scens}


_FETCH = None


def setup():
    global _FETCH
    import rescore_v232 as RS
    _FETCH = RS._fetch_commit
    RS._fetch_commit = fetch_or_rebuild
    G.setup([("cfa", "cfa")], "cfa", "cfaside")
    _lm = R.load_map

    def load_map(path, rel_):
        cov = _lm(path, rel_)
        CUR["cov"] = cov
        return cov
    R.load_map = load_map
    R.redo, R.new_rows, R.append_row, R.done_ids, R.preflight, R._summary = (redo, new_rows, append_row, done_ids,
                                                                             preflight, _summary)
    V.gate = gate
    R.V.gate = gate


def status():
    import abl251 as A
    for p in B1_ORDER:
        print(f"b1 {p:12} {len(done_ids('b1', p)):4} of {len(A.v251_rows(p))}")
    print(f"b1b {'':11} {len(done_ids('b1b', None)):4} of {len(R.b1b_rows())}")
    print(f"b3 {'':12} {len(done_ids('b3', None)):4} of {len(R.b3_rows())}")


# ------------------------------------------------------------------------------------------------- report

def _pct(x):
    return round(100 * x, 2)


def _kind(k):
    return "xfail" if k == "skip:xfail" else k


def group(items, sc):
    """Aggregates for one scenario over (record) items; an item with a refused (not valid) entry is left out."""
    g = {"items": 0, "not_valid": 0, "complete_visible": {}, "complete_original": {}, "full_suite": {},
         "time_share_mean_pct": {}, "time_share_median_pct": {}, "made_complete_visible": [],
         "made_complete_original": [], "made_incomplete": [], "items_changed": 0, "added_tests": 0,
         "added_by_plain_outcome": {}, "added_time_s": 0.0, "added_time_share_mean_pct": 0.0,
         "items_without_skips_file": 0, "removed_tests": 0, "check_raw_equal": {"true": 0, "false": 0, "none": 0},
         "check_entry_differs": 0, "mismatch_ids": [], "selection_s_median": {}}
    ts = {n: [] for n, _ in CONFS}
    secs = {n: [] for n, _ in CONFS}
    adds = []
    for r in items:
        if sc not in r:
            continue
        e = r[sc]
        if any("not_valid" in e[n] for n, _ in CONFS):
            g["not_valid"] += 1
            continue
        ch = r["check"][sc]
        g["items"] += 1
        for n, _ in CONFS:
            g["complete_visible"][n] = g["complete_visible"].get(n, 0) + (not e[n].get("missed_visible"))
            g["complete_original"][n] = g["complete_original"].get(n, 0) + (not e[n].get("missed"))
            g["full_suite"][n] = g["full_suite"].get(n, 0) + bool(e[n].get("full"))
            ts[n].append(e[n].get("time_share") or 0)
            secs[n].append(e[n].get("selection_s") or 0)
        d, v = e["default"], e["callfail"]
        tag = r["id"] if "repo" not in r else r["id"]
        if d.get("missed_visible") and not v.get("missed_visible"):
            g["made_complete_visible"].append(tag)
        if d.get("missed") and not v.get("missed"):
            g["made_complete_original"].append(tag)
        if (not d.get("missed_visible") and v.get("missed_visible")) or (not d.get("missed") and v.get("missed")):
            g["made_incomplete"].append(tag)
        a = ch["added"]
        g["items_changed"] += bool(a)
        g["added_tests"] += len(a)
        g["removed_tests"] += ch["removed"]
        g["items_without_skips_file"] += not ch["skips_file"]
        for n_, k, t, _ in a:
            k = _kind(k)
            g["added_by_plain_outcome"][k] = g["added_by_plain_outcome"].get(k, 0) + 1
            g["added_time_s"] += t
            g.setdefault("added_time_s_by_plain_outcome", {})
            g["added_time_s_by_plain_outcome"][k] = g["added_time_s_by_plain_outcome"].get(k, 0) + t
        adds.append((v.get("time_share") or 0) - (d.get("time_share") or 0))
        x = ch["track_e_raw_equal"]
        g["check_raw_equal"]["none" if x is None else "true" if x else "false"] += 1
        if ch["track_e_entry_differs"]:
            g["check_entry_differs"] += 1
        if x is False or ch["track_e_entry_differs"]:
            g["mismatch_ids"].append([r["id"], x, ch["track_e_entry_differs"]])
    if g["items"]:
        for n, _ in CONFS:
            g["time_share_mean_pct"][n] = _pct(statistics.mean(ts[n]))
            g["time_share_median_pct"][n] = _pct(statistics.median(ts[n]))
            g["selection_s_median"][n] = round(statistics.median(secs[n]), 2)
        g["added_time_share_mean_pct"] = round(100 * statistics.mean(adds), 4)
        g["added_time_share_max_pct"] = round(100 * max(adds), 4)
    g["added_time_s"] = round(g["added_time_s"], 2)
    g["added_time_s_by_plain_outcome"] = {k: round(v, 2) for k, v in g.get("added_time_s_by_plain_outcome", {}).items()}
    return g


def write():
    import abl251 as A
    groups = {}
    b1all = {p: list(records("b1", p).values()) for p in B1_ORDER}
    n_rows = {"b1": {p: len(A.v251_rows(p)) for p in B1_ORDER}, "b1b": len(R.b1b_rows()), "b3": len(R.b3_rows())}
    for sc in ("S", "F"):
        groups[f"B1 {sc}"] = group([r for p in B1_ORDER for r in b1all[p]], sc)
        for p in B1_ORDER:
            groups[f"B1 {sc} {p}"] = group(b1all[p], sc)
    subst = {}
    for bench, sc in (("b1b", "R"), ("b3", "A")):
        recs0 = list(records(bench, None).values())
        extra = [r for r in recs0 if r.get("track_e") is None]   # rows added to the benchmark after Track E
        recs0 = [r for r in recs0 if r.get("track_e") is not None]
        if extra:
            groups[f"{bench.upper()} rows added after Track E (not in the rows above)"] = group(extra, sc)
        sub = [r for r in recs0 if (r.get("fixed_commit_rebuilt") or {}).get("substituted_for")]
        ver = [r for r in sub if r["check"][sc]["track_e_raw_equal"] is True and not r["check"][sc]["track_e_entry_differs"]]
        recs = [r for r in recs0 if r not in sub]
        inc = [r for r in recs if (r.get("inclusion") or {}).get("included")]
        groups[f"{bench.upper()} counted"] = group(inc, sc)
        groups[f"{bench.upper()} all items"] = group(recs, sc)
        if sub:
            inc_v = inc + [r for r in ver if (r.get("inclusion") or {}).get("included")]
            groups[f"{bench.upper()} counted, with substituted commits"] = group(inc_v, sc)
            groups[f"{bench.upper()} all items, with substituted commits"] = group(recs + ver, sc)
            subst[bench] = {"substituted": len(sub), "default_equals_track_e": len(ver),
                            "not_verified": sorted(r["id"] for r in sub if r not in ver),
                            "substituted_counted": sum(1 for r in sub if (r.get("inclusion") or {}).get("included")),
                            "verified_counted": sum(1 for r in ver if (r.get("inclusion") or {}).get("included"))}
        for repo in sorted({r.get("repo") for r in recs}):
            groups[f"{bench.upper()} counted {repo}"] = group([r for r in inc if r.get("repo") == repo], sc)
    done = {"b1": {p: len(b1all[p]) for p in B1_ORDER}, "b1b": len(records("b1b", None)),
            "b3": len(records("b3", None))}
    out = {"plan": "results/stats/PLAN.md section 14", "script": "research/v2/callfail_replay.py",
           "branch": BRANCH, "branch_commit": BR_COMMIT, "base_tag": "proviso-v2.6.2",
           "written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "items_done": done, "items_to_do": n_rows,
           "substituted_commits": subst, "groups": groups}
    pj = os.path.join(RES, "CALLFAIL_ALWAYS_REPLAY.json")
    open(pj + ".new", "w").write(json.dumps(out, indent=1) + "\n")
    os.replace(pj + ".new", pj)
    L = ["# Call-phase failures always run: exploratory replay (callfail-always against v2.6.2 default)", "",
         "Rule: complete cases are given under the visible rule first (no `missed_visible`), the original rule "
         "beside (no `missed`).", "",
         f"Written {out['written']} by `research/v2/callfail_replay.py`, definition in results/stats/PLAN.md section "
         f"14 (committed before any number). Exploratory: not a tool change, not chosen on held-out; held-out and "
         f"B1c were not read. Variant: branch `{BRANCH}` at {BR_COMMIT[:12]} (from proviso-v2.6.2, one change in "
         "impact._selection: a map entry with `ok: false` is selected whenever package code changed, as an `always` "
         "entry is). Default: the same src with PROVISO_CALLFAIL_ALWAYS=0, i.e. v2.6.2 as released. Stored maps, base "
         "outcomes and confirmed failures only (Track E's items, trees, universes, b1.score, visible rule); no test "
         "was run. B1b and B3: `counted` = rows the inclusion rule admits (the reported rows), all items beside.", "",
         "Time share = b1.score's `time_share` (plain-run durations of selected tests over the universe's), in %.", ""]
    L += ["## Summary per benchmark", "",
          "| Benchmark | items | complete, visible (default -> variant) | complete, original | time share mean % | "
          "time share median % | items changed | added tests | of which plain-run skip or xfail | added, other plain "
          "outcome |", "|---|---|---|---|---|---|---|---|---|---|"]

    def row(name, g):
        if not g["items"]:
            return f"| {name} | 0 | - | - | - | - | - | - | - | - |"
        cv, co = g["complete_visible"], g["complete_original"]
        tm, md = g["time_share_mean_pct"], g["time_share_median_pct"]
        by = g["added_by_plain_outcome"]
        sk = sum(v for k, v in by.items() if k.startswith("skip:") or k == "xfail")
        other = ", ".join(f"{k} {v}" for k, v in sorted(by.items()) if not (k.startswith("skip:") or k == "xfail"))
        skc = (f"{sk} ({', '.join(f'{k} {v}' for k, v in sorted(by.items()) if k.startswith('skip:') or k == 'xfail')})"
               if sk else "0")
        if g["items_without_skips_file"]:
            skc += f"; {g['items_without_skips_file']} of {g['items']} items have no skips file"
        return (f"| {name} | {g['items']}{' (+' + str(g['not_valid']) + ' not valid)' if g['not_valid'] else ''} | "
                f"{cv['default']} -> {cv['callfail']} | {co['default']} -> {co['callfail']} | "
                f"{tm['default']} -> {tm['callfail']} | {md['default']} -> {md['callfail']} | {g['items_changed']} | "
                f"{g['added_tests']} | {skc} | {other or '-'} |")
    for k in ("B1 S", "B1 F", "B1B counted", "B1B all items", "B1B counted, with substituted commits",
              "B1B all items, with substituted commits", "B3 counted", "B3 all items",
              "B3 rows added after Track E (not in the rows above)"):
        if k in groups:
            L.append(row(k, groups[k]))
    L += ["", "B1b items whose map's fixed commit no worker tree holds any more and whose rebuild gives another commit "
          "id: the rebuilt commit stands in for the map's (in memory). They are left out of the plain rows and given "
          "in the `with substituted commits` rows only where the default's raw selection and scored entry equal Track "
          f"E's stored v2.6.0 ones: {json.dumps(subst)}."]
    L += ["", "Plain-run time of the added tests (s, summed over items), by plain outcome: "
          + "; ".join(f"{k}: {json.dumps(groups[k].get('added_time_s_by_plain_outcome', {}))}"
                      for k in ("B1 S", "B1 F", "B1B counted, with substituted commits", "B3 counted")
                      if k in groups) + ". An xfail test runs its body, so its plain time is counted; a call-phase "
          "skip takes about none."]
    L += ["", "## B1 per project", "",
          "| Project, scenario | items | complete, visible | complete, original | time share mean % | time share median % "
          "| items changed | added tests | added, plain outcome |", "|---|---|---|---|---|---|---|---|---|"]
    for sc in ("S", "F"):
        for p in B1_ORDER:
            g = groups[f"B1 {sc} {p}"]
            if not g["items"]:
                L.append(f"| {p} {sc} | 0 | | | | | | | |")
                continue
            cv, co = g["complete_visible"], g["complete_original"]
            tm, md = g["time_share_mean_pct"], g["time_share_median_pct"]
            by = ", ".join(f"{k} {v}" for k, v in sorted(g["added_by_plain_outcome"].items())) or "-"
            L.append(f"| {p} {sc} | {g['items']} | {cv['default']} -> {cv['callfail']} | {co['default']} -> "
                     f"{co['callfail']} | {tm['default']} -> {tm['callfail']} | {md['default']} -> {md['callfail']} | "
                     f"{g['items_changed']} | {g['added_tests']} | {by} |")
    L += ["", "## B1b and B3 per repository (counted rows)", "",
          "| Benchmark, repository | items | complete, visible | complete, original | time share mean % | "
          "time share median % | items changed | added tests | added, plain outcome |",
          "|---|---|---|---|---|---|---|---|---|"]
    for k, g in groups.items():
        if (k.startswith("B1B counted ") or k.startswith("B3 counted ")) and g["items"]:
            cv, co = g["complete_visible"], g["complete_original"]
            tm, md = g["time_share_mean_pct"], g["time_share_median_pct"]
            by = ", ".join(f"{k2} {v}" for k2, v in sorted(g["added_by_plain_outcome"].items())) or "-"
            L.append(f"| {k.replace(' counted', '')} | {g['items']} | {cv['default']} -> {cv['callfail']} | "
                     f"{co['default']} -> {co['callfail']} | {tm['default']} -> {tm['callfail']} | {md['default']} -> "
                     f"{md['callfail']} | {g['items_changed']} | {g['added_tests']} | {by} |")
    L += ["", "## Cases the variant changes", ""]
    for k in ("B1 S", "B1 F", "B1B counted", "B1B all items", "B3 counted", "B3 all items"):
        g = groups[k]
        L.append(f"- {k}: made complete (visible) {len(g['made_complete_visible'])}: "
                 f"{', '.join(x[:60] for x in g['made_complete_visible']) or 'none'}; made complete (original) "
                 f"{len(g['made_complete_original'])}: {', '.join(x[:60] for x in g['made_complete_original']) or 'none'}"
                 f"; made incomplete {len(g['made_incomplete'])}; tests removed from a selection "
                 f"{g['removed_tests']}; added time mean {g.get('added_time_share_mean_pct', 0)} pp, max "
                 f"{g.get('added_time_share_max_pct', 0)} pp")
    L += ["", "## Check: the default replay against Track E's stored v2.6.0 default", ""]
    for k in ("B1 S", "B1 F", "B1B all items", "B1B all items, with substituted commits", "B3 all items"):
        if k not in groups:
            continue
        g = groups[k]
        c = g["check_raw_equal"]
        L.append(f"- {k}: raw selection equal {c['true']}, differs {c['false']}, no stored side file {c['none']}; "
                 f"scored entry differs {g['check_entry_differs']}"
                 + (f"; mismatches: {json.dumps(g['mismatch_ids'])[:1500]}" if g["mismatch_ids"] else ""))
    L += ["", "## Items done", "", f"- {json.dumps(done)} of {json.dumps(n_rows)}", ""]
    pm = os.path.join(RES, "CALLFAIL_ALWAYS_REPLAY.md")
    open(pm + ".new", "w").write("\n".join(L) + "\n")
    os.replace(pm + ".new", pm)
    print(pm)
    print(pj)


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "preflight":
        print(json.dumps(preflight()))
    elif a[0] == "status":
        status()
    elif a[0] == "write":
        write()
    elif a[0] in ("b1", "b1b", "b3"):
        setup()
        preflight()
        sys.argv = [sys.argv[0]] + a
        R.main()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
