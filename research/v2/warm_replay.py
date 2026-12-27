"""warm_replay.py (user, 2026-12-21, tool freeze lifted for one round, ITEM 1): evidence for branch perf/warm-base
(the base snapshot taken at the end of recording). The branch's src is imported (WARM_SRC, default ~/proviso-warm/src)
with the tag's harness (Track E's v26_rerun.py, test mode: nothing of Track E is written). No change under any src of
eval-pc, no test run, no environment changed.

  replay (evidence c, and d's per-pair seconds): every Track E item (B1 and held-out pairs: scenarios S and F; B1b R;
          B3 A), in Track E's tree with its stored map, universe and map renaming. Per item, as a recording on the branch
          would leave it: the tree's snapshot cache is emptied, impact.warm_base(tree, map, interpreter) is called under
          v2.6.0's release switches (timed: the seconds the recording step gains), then v2.6.0's selection runs for each
          scenario with importstate.base_snapshot and importstate.snapshot watched (the cache key it computes, and
          whether it took any base sample itself). The raw selection is compared with Track E's stored v2.6.0
          selection (<sc>.selections_rerun). The base snapshot does not depend on the working tree (it exports the base
          revision with git archive), so warming after the scenario's change is applied takes what recording takes.
  rec P [--heldout] (evidence b and d): one pair per project (the project's first Track E pair by rank), recorded
          afresh with the branch (b1.covmap_at: the lane's recording, into this script's own folder; no stored map is
          touched), recording timed with and without the warm part; then the pair's change (S) is applied and the
          first selection runs watched as above: it must read the cache and take no base sample.
  report  results/warm_base/WARM_BASE.md and warm_base.json from the rows.

Rows: results/warm_base/replay-<bench>.jsonl, rec.jsonl (WB_OUT=<dir>: under <dir>/results instead; the cloud units).
Every row carries machine ("pc" or "cloud"); no figure here enters a timing table (if the change is adopted, the timing
block reruns ValueRTS's recording and first-selection rows).

(user, 2026-12-21, round 2) WB_ROUND=2: the branch also does the import-only pass and the per-base analyses at recording
(impact.warm_base). All four caches are emptied before warming, each step's seconds and what the first selection still
does itself (base samples, import-only passes, analyses computed) go to the row; rows under results/warm_base2 and
results/cloud/warm_base2; report -> results/warm_base2/REPLAY.md. Unset: round 1, as before.

  python warm_replay.py b1 PROJECT | heldout PROJECT | b1b [REPO] | b3 [REPO]
  python warm_replay.py rec PROJECT [--heldout]
  python warm_replay.py report
"""
from __future__ import annotations

import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TAG = os.path.expanduser("~/devmap-v26")
TAGR = os.path.join(TAG, "research", "v2")
SRC = os.environ.get("WARM_SRC") or os.path.expanduser("~/proviso-warm/src")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
MACHINE = "cloud" if os.environ.get("PROVISO_MACHINE") == "cloud" else "pc"
RES = os.path.join(HERE, "results")
OUTR = os.path.join(os.environ["WB_OUT"], "results") if os.environ.get("WB_OUT") else \
    os.path.join(RES, "warm_base2" if os.environ.get("WB_ROUND") == "2" else "warm_base")
OUTW = os.path.join(os.environ["WB_OUT"], "work") if os.environ.get("WB_OUT") else os.path.join(W, "warm_base")
ROUND2 = os.environ.get("WB_ROUND") == "2"
DIRN = "warm_base2" if ROUND2 else "warm_base"
IDS = [x for x in os.environ.get("WB_IDS", "").split(",") if x] or None
KNOWN = os.path.join(RES, "audit", "design_audit.json")   # the rows known not to reproduce (9a)


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def report():
    """WARM_BASE.md: (b) cache hit per project, (c) identity per benchmark with every difference listed, (d) seconds."""
    import collections
    import statistics
    rows = {}
    for f in sorted(os.listdir(OUTR)) if os.path.isdir(OUTR) else []:
        if f.startswith("replay-") and f.endswith(".jsonl"):
            rows[f[7:-6]] = [json.loads(l) for l in open(os.path.join(OUTR, f)) if l.strip()]
    for d in sorted(os.listdir(os.path.join(RES, "cloud", DIRN))) if os.path.isdir(os.path.join(RES, "cloud", DIRN)) else []:
        p = os.path.join(RES, "cloud", DIRN, d, "results")
        for f in sorted(os.listdir(p)) if os.path.isdir(p) else []:
            if f.startswith("replay-") and f.endswith(".jsonl"):
                rows.setdefault(f[7:-6], []).extend(json.loads(l) for l in open(os.path.join(p, f)) if l.strip())
    # (2026-12-21) B1b pylint's 20 rows whose cloud replay ran in a copied work folder (the harness's tree-path rename did
    # not apply: NIGHT_WATCH_1221.md, 16:55Z) were replayed from the original path: those rows count instead
    p20 = os.path.join(RES, "warm_base", "pylint20", "replay-b1b.jsonl")
    if os.path.exists(p20) and not ROUND2:
        new = {(r["id"], r["sc"]): r for r in (json.loads(l) for l in open(p20) if l.strip())}
        rows["b1b"] = [new.pop((r["id"], r["sc"]), r) for r in rows.get("b1b", [])]
    if ROUND2:
        return report2(rows)
    rec = []
    for p in [os.path.join(OUTR, "rec.jsonl")] + [os.path.join(RES, "cloud", DIRN, d, "results", "rec.jsonl")
                                                   for d in (os.listdir(os.path.join(RES, "cloud", DIRN))
                                                             if os.path.isdir(os.path.join(RES, "cloud", DIRN)) else [])]:
        if os.path.exists(p):
            rec += [json.loads(l) for l in open(p) if l.strip()]
    L = ["# Warm base snapshot at recording time (branch perf/warm-base): evidence", "",
         f"Generated by `research/v2/warm_replay.py report` at {now()}. Branch src as imported by the runs: "
         "see each row's `src`. No figure here is a timing-table figure.", ""]
    # (b)
    L += ["## (b) Cache hit after recording, one pair per project", "",
          "| Bench | Project | Pair | Machine | Recorded (s) | of which warming (s) | Cache file key = first selection's key | "
          "Base samples taken by the first selection | import_funcs_of passes (s) | First selection (s) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rec, key=lambda r: (r["bench"], r["project"])):
        L.append(f"| {r['bench']} | {r['project']} | {r['id'][:10]} | {r['machine']} | {r.get('record_s')} | "
                 f"{r.get('warm_s')} | {r.get('key_equal')} | {r.get('base_samples')} | "
                 f"{r.get('import_funcs_passes')} ({r.get('import_funcs_s')}) | {r.get('selection_s')} |")
    # (c)
    known = set()
    try:
        k = json.load(open(KNOWN))
        # design_audit.json (9a): trace_check.not_equal and no_stored_selection, and rows_not_counted, each a list of
        # [bench, project, id, scenario]
        tc = k.get("trace_check") or {}
        for x in tc.get("not_equal", []) + tc.get("no_stored_selection", []) + k.get("rows_not_counted", []):
            known.add(tuple(x))
    except (OSError, ValueError, AttributeError):
        pass
    L += ["", "## (c) Selection identity against Track E's stored v2.6.0 selections", "",
          "| Bench | Scenarios | Identical | Differ | Stored selection missing | Errors | Cache hit (no base sample) |",
          "|---|---|---|---|---|---|---|"]
    diffs = []
    for b, rs in sorted(rows.items()):
        c = collections.Counter("error" if r.get("error") else "missing" if r.get("stored_missing") else
                                "identical" if r.get("identical") else "differ" for r in rs)
        hit = sum(1 for r in rs if r.get("base_samples") == 0 and r.get("key_equal"))
        L.append(f"| {b} | {len(rs)} | {c['identical']} | {c['differ']} | {c['missing']} | {c['error']} | {hit} of {len(rs)} |")
        diffs += [r for r in rs if r.get("error") or (not r.get("identical") and not r.get("stored_missing"))]
    L += ["", "Rows that are not identical (or failed), each with whether it is one of the rows already known not to "
          "reproduce (design audit 9a):", ""]
    if not diffs:
        L.append("None.")
    for r in diffs:
        kn = (r["bench"], r["project"], r["id"], r["sc"]) in known
        L.append(f"- {r['bench']} {r['project']} {r['id']} {r['sc']}: "
                 + (f"error {r['error']}" if r.get("error") else f"selected {r.get('n_new')} vs stored {r.get('n_stored')}")
                 + (" — known not to reproduce" if kn else " — **not explained**"))
    # (d)
    L += ["", "## (d) Seconds the recording step gains, per project", "",
          "Warming seconds per item (one warm per pair or instance), from the replay; the machine is named. The first "
          "selection after recording no longer takes these seconds when its import-time comparison runs; when it does not "
          "run (no module-level edit), they are spent at recording and not saved.", "",
          "| Bench | Project | Machine | Items | Warm s median | mean | max | Selections that needed the base | "
          "import_funcs_of s per item, median (not warmed) |",
          "|---|---|---|---|---|---|---|---|---|"]
    per = collections.defaultdict(list)
    fun = collections.defaultdict(list)
    need = collections.Counter()
    for b, rs in rows.items():
        seen = set()
        for r in rs:
            k = (b, r["project"], r["machine"])
            if r.get("needed_base"):
                need[k] += 1
            if r.get("import_funcs_passes"):
                fun[k].append(r.get("import_funcs_s") or 0)
            if r["id"] in seen or r.get("warm_s") is None:
                continue
            seen.add(r["id"])
            per[k].append(r["warm_s"])
    for k, v in sorted(per.items()):
        L.append(f"| {k[0]} | {k[1]} | {k[2]} | {len(v)} | {statistics.median(v):.1f} | {statistics.mean(v):.1f} | "
                 f"{max(v):.1f} | {need[k]} | " + (f"{statistics.median(fun[k]):.1f} ({len(fun[k])})" if fun[k] else "—") + " |")
    os.makedirs(OUTR, exist_ok=True)
    open(os.path.join(OUTR, "WARM_BASE.md"), "w").write("\n".join(L) + "\n")
    json.dump({"rec": rec, "replay_counts": {b: len(rs) for b, rs in rows.items()},
               "not_identical": diffs, "warm_s": {" ".join(k): v for k, v in per.items()}},
              open(os.path.join(OUTR, "warm_base.json"), "w"), indent=1)
    print("\n".join(L))


def report2(rows):
    """(round 2) REPLAY.md: identity per benchmark against round 1's expected counts, steps left to the selection, seconds."""
    import collections
    import statistics
    want = {"b1": 1216, "b1b": 295, "b3": 374, "heldout": 600}    # round 1's rows (B3: 366 stored, 8 without a stored selection)
    uniq = {b: {(r["project"], r["id"], r["sc"]): r for r in rs} for b, rs in rows.items()}
    L = ["# Warm base round 2: full replay against the stored v2.6.0 selections (warm_replay.py, WB_ROUND=2)", "",
         f"Branch src: {', '.join(sorted({r['src'] for u in uniq.values() for r in u.values()}))}. No figure here is a timing-table figure.", "",
         "| Benchmark | rows | of | identical | differ | no stored selection | errors | first selection did none of the three steps |", "|---" * 8 + "|"]
    diffs = []
    for b, n in want.items():
        rs = list(uniq.get(b, {}).values())
        bad = [r for r in rs if r.get("error") or r.get("warm_error") or r["identical"] is False]
        diffs += bad
        L.append(f"| {b} | {len(rs)} | {n} | {sum(r['identical'] is True for r in rs)} | {sum(r['identical'] is False for r in rs)} | "
                 f"{sum(bool(r['stored_missing']) for r in rs)} | {sum(bool(r.get('error') or r.get('warm_error')) for r in rs)} | "
                 f"{sum(not (r['base_samples'] or r['import_funcs_passes'] or r['analyses']) for r in rs)} |")
    L += ["", "Rows that differ or failed:", ""] + [f"- {r['bench']} {r['project']} {r['id']} {r['sc']}: selected {r['n_new']}, stored {r['n_stored']}" for r in diffs]
    L += [] if diffs else ["None."]
    L += ["", "| Benchmark | project | machine | items | base snapshot, median s | import-only pass | per-base analyses | all three |", "|---" * 8 + "|"]
    per = collections.defaultdict(dict)
    for b, u in uniq.items():
        for r in u.values():
            per[(b, r["project"], r["machine"])][r["id"]] = r
    for k, u in sorted(per.items()):
        m = lambda f: statistics.median(f(r["warm_steps"]) for r in u.values())  # noqa: E731,B023
        L.append(f"| {k[0]} | {k[1]} | {k[2]} | {len(u)} | {m(lambda x: x.get('base', 0)):.1f} | {m(lambda x: x.get('import', 0)):.1f} | "
                 f"{m(lambda x: x.get('patterns', 0) + x.get('names', 0)):.1f} | {m(lambda x: sum(x.values())):.1f} |")
    os.makedirs(OUTR, exist_ok=True)
    open(os.path.join(OUTR, "REPLAY.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if len(sys.argv) > 1 and sys.argv[1] == "report":
    report()
    sys.exit(0)

# the tag's harness first, then the branch's src (not the tag's, not this checkout's)
sys.path = [TAGR, SRC] + [p for p in sys.path if os.path.abspath(p or ".") != HERE]
os.environ.setdefault("V26E_TEST_OUT", os.path.join(W, "warm_base", "te-test-out"))
os.environ.setdefault("V26E_TEST_RELEASE", os.path.join(RES, "v26", "release.json"))
os.chdir(TAGR)
import v26_rerun as R  # noqa: E402
import v26_eval as V  # noqa: E402
from dc_engine import impact as I  # noqa: E402
from dc_engine import importstate as S  # noqa: E402

assert os.path.realpath(I.__file__).startswith(os.path.realpath(SRC)), I.__file__
assert hasattr(I, "warm_base"), "the branch's src is not the one imported"
R.TREE = os.environ.get("WB_TREE") or "wb"
SWITCH = "off" if os.environ.get("PROVISO_WARM_BASE", "1").strip() == "0" else "on"
FRESH = {"item": True, "warm_s": None, "head": None}
SRC_COMMIT = os.environ.get("WARM_SRC_COMMIT") or os.popen(f"git -C {os.path.dirname(SRC)} rev-parse --short=12 HEAD").read().strip()


class Watch:
    """The selection's base_snapshot calls (their cache keys) and the snapshots taken inside them (base samples: the
    ones the warm step takes instead). Beside them, importstate.import_funcs_of (a separate import-only pass over the
    base, with its own cache file, import_funcs.json, which the change does not warm): its seconds and its own pass."""

    def __init__(self, tree):
        self.tree, self.keys, self.base_samples = os.path.realpath(tree), [], 0
        self.funcs_calls, self.funcs_passes, self.funcs_s, self.other = 0, 0, 0.0, 0
        self.where, self.analyses = None, 0
        self._b, self._s, self._f = S.base_snapshot, S.snapshot, S.import_funcs_of
        self._n, self._p = I._name_index_uncached, I._computed_lookup_patterns_uncached

    def __enter__(self):
        def b(root, files, python, cache_path, rev="HEAD"):
            tops = sorted({f.split("/", 1)[0] for f in files})
            self.keys.append(S.cache_key(root, tops, python, files, rev) + S._snapshot_fixes())
            self.where = "base"
            try:
                return self._b(root, files, python, cache_path, rev)
            finally:
                self.where = None

        def f(*a, **k):
            self.funcs_calls += 1
            self.where = "funcs"
            t = time.time()
            try:
                return self._f(*a, **k)
            finally:
                self.funcs_s += time.time() - t
                self.where = None

        def s(root, *a, **k):
            if os.path.realpath(root) != self.tree:
                if self.where == "base":
                    self.base_samples += 1
                elif self.where == "funcs":
                    self.funcs_passes += 1
                else:
                    self.other += 1
            return self._s(root, *a, **k)
        S.base_snapshot, S.snapshot, S.import_funcs_of = b, s, f

        def count(g):
            def w(*a, **k):
                self.analyses += 1
                return g(*a, **k)
            return w
        I._name_index_uncached, I._computed_lookup_patterns_uncached = count(self._n), count(self._p)
        return self

    def __exit__(self, *a):
        S.base_snapshot, S.snapshot, S.import_funcs_of = self._b, self._s, self._f
        I._name_index_uncached, I._computed_lookup_patterns_uncached = self._n, self._p

    def fields(self):
        return {"base_samples": self.base_samples, "import_funcs_calls": self.funcs_calls,
                "import_funcs_passes": self.funcs_passes, "import_funcs_s": round(self.funcs_s, 2),
                "other_outside_snapshots": self.other, "analyses": self.analyses}


def cache_file(tree):
    return os.path.join(tree, I.STATE_DIR, "importstate_base.json")


def clear_caches(tree):
    for f in V.CACHE_FILES + (("lookup_patterns.json", "names_index3.json", "importstate_cur.json") if ROUND2 else ()):
        p = os.path.join(tree, I.STATE_DIR, f)
        if os.path.exists(p):
            os.remove(p)


def warm_timed(tree, cov, py):
    """impact.warm_base with the seconds of each of its steps (outermost calls)."""
    steps, saved = {}, []
    for mod, name, key in ((S, "base_snapshot", "base"), (S, "import_funcs_of", "import"),
                           (I, "_computed_lookup_patterns", "patterns"), (I, "_name_index", "names")):
        f = getattr(mod, name)
        saved.append((mod, name, f))

        def w(*a, _f=f, _k=key, **k):
            t = time.time()
            try:
                return _f(*a, **k)
            finally:
                steps[_k] = round(steps.get(_k, 0) + time.time() - t, 2)
        setattr(mod, name, w)
    try:
        return I.warm_base(tree, cov, py), steps
    finally:
        for mod, name, f in saved:
            setattr(mod, name, f)


def warm_redo(tree, cov, ctx, caches, rel):
    import b1
    import pipeline as PL
    U, missing = b1.universe_at(cov, ctx.base, PL.failing(ctx.base), ctx.udef)
    cov, renamed = R.retree(cov, U, ctx.redo)
    rec = {}
    with R.env_of(rel["env"]["v2.6.0"]):
        if FRESH["item"]:   # once per pair or instance: what the recording leaves
            clear_caches(tree)
            t = time.time()
            try:
                # (user, 2026-12-21, warm_onoff.py) PROVISO_WARM_BASE=0: the switch off, nothing taken at recording
                snap, FRESH["steps"] = warm_timed(tree, cov, PL.PY) if SWITCH == "on" else (None, {})
                FRESH["warm_ok"] = snap is not None if SWITCH == "on" else None
            except Exception as e:  # noqa: BLE001
                FRESH["warm_ok"] = False
                rec["warm_error"] = repr(e)[:300]
            FRESH["warm_s"] = round(time.time() - t, 2)
            try:
                FRESH["head"] = json.load(open(cache_file(tree)))["head"]
            except (OSError, ValueError, KeyError):
                FRESH["head"] = None
            FRESH["item"] = False
        # (22 Dec, dask F row) WB_AFFINITY=warm:CPUS or first:CPUS: this process's CPUs (which the snapshot
        # subprocesses inherit) become CPUS after warming, or after the pair's first selection
        aff = os.environ.get("WB_AFFINITY", "")
        if aff.startswith("warm:") and not FRESH.get("aff_done"):
            os.sched_setaffinity(0, {int(c) for c in aff[5:].split(",")})
            FRESH["aff_done"] = True
        t = time.time()
        with Watch(tree) as w:
            sel, why = I.selection(tree, cov, PL.PY)
        if aff.startswith("first:") and not FRESH.get("aff_done"):
            os.sched_setaffinity(0, {int(c) for c in aff[6:].split(",")})
            FRESH["aff_done"] = True
        rec["selection_s"] = round(time.time() - t, 2)
    rec.update({"raw": None if sel is None else sorted(sel), "reason": why.get("reason"), "keys": w.keys,
                **w.fields(), "warm_steps": FRESH.get("steps"), "warm_s": FRESH["warm_s"], "warm_ok": FRESH.get("warm_ok"),
                "head": FRESH["head"], "renamed": renamed})
    if os.environ.get("WB_WHY"):   # (22 Dec, dask F row) the selection's whole explanation: changed files and keys
        rec["why"] = {k: (v[:400] if isinstance(v, list) else v) for k, v in (why or {}).items()}
    return {"v2.6.0": rec}, {"equal": True}


def stored_v26(bench, proj, rid, sc):
    import pipeline as PL
    p = {"b1": os.path.join(RES, "b1", proj or "-", "rerun-v2.6.0", "rows.jsonl"),
         "heldout": os.path.join(RES, "heldout", "b1", proj or "-", "rerun-v2.6.0", "rows.jsonl"),
         "b1b": os.path.join(RES, "b1b", "rerun-v2.6.0", "rows.jsonl"),
         "b3": os.path.join(RES, "b3", "rerun-v2.6.0", "rows.jsonl")}[bench]
    for line in open(p):
        r = json.loads(line)
        if r["id"] != rid:
            continue
        rel = (r.get(sc) or {}).get("selections_rerun")
        rel = rel.get("file") if isinstance(rel, dict) else rel
        f = rel and (rel if os.path.isabs(rel) else os.path.join(PL.BASE_WORK, rel))
        if not f or not os.path.exists(f):
            return "missing"
        v = json.load(open(f)).get("v2.6.0", "missing")
        return v if v == "missing" or v is None else sorted(v)
    return "missing"


def warm_new_rows(row, scens, res, checks, rel, src, meta, bench, proj, b3_universe=None):
    import collections
    pj = proj or row.get("repo") or "-"
    for sc in scens:
        rec = (res.get(sc) or {}).get("v2.6.0")
        if rec is None:
            continue
        st = stored_v26(bench, proj if bench in ("b1", "heldout") else None, row["id"], sc)
        out = {"at": now(), "machine": MACHINE, "src": SRC_COMMIT, "bench": bench, "project": pj, "id": row["id"],
               "sc": sc, "stored_missing": st == "missing", "identical": None if st == "missing" else st == rec["raw"],
               "full": rec["raw"] is None, "n_new": None if rec["raw"] is None else len(rec["raw"]),
               "n_stored": None if st in ("missing", None) else len(st), "reason": rec["reason"],
               "warm_s": rec["warm_s"], "warm_ok": rec["warm_ok"], "warm_error": rec.get("warm_error"),
               "key_equal": bool(rec["keys"]) and all(k == rec["head"] for k in rec["keys"]),
               "needed_base": bool(rec["keys"]), "selection_s": rec["selection_s"],
               **{k: rec[k] for k in ("base_samples", "import_funcs_calls", "import_funcs_passes", "import_funcs_s",
                                      "other_outside_snapshots", "analyses", "warm_steps")}}
        if os.environ.get("WB_RAW"):
            out.update({"switch": SWITCH, "raw": rec["raw"], "stored": st, "keys": rec["keys"], "head": rec["head"]})
        if os.environ.get("WB_WHY"):
            out["why"] = rec.get("why")
        if not rec["keys"]:
            out["key_equal"] = None   # the selection did not need the base snapshot (no module-level edit)
        if out["identical"] is False:
            out["diff"] = {"only_new": sorted(set(rec["raw"] or []) - set(st or []))[:50],
                           "only_stored": sorted(set(st or []) - set(rec["raw"] or []))[:50]}
        os.makedirs(OUTR, exist_ok=True)
        with open(os.path.join(OUTR, f"replay-{bench}.jsonl"), "a") as fh:
            fh.write(json.dumps(out) + "\n")
        R._log("warm_replay", bench, pj, row["id"][:10], sc,
               "identical" if out["identical"] else "stored missing" if out["stored_missing"] else "DIFFERS",
               f"warm {out['warm_s']} s, base samples {out['base_samples']}, key equal {out['key_equal']}")
    FRESH["item"] = True
    return collections.defaultdict(lambda: None)


def done(bench, proj):
    p = os.path.join(OUTR, f"replay-{bench}.jsonl")
    if not os.path.exists(p):
        return set()
    return {json.loads(l)["id"] for l in open(p) if l.strip()
            and (proj is None or bench not in ("b1", "heldout") or json.loads(l)["project"] == proj)}


def install():
    R.redo = warm_redo
    R.new_rows = warm_new_rows
    R.append_row = lambda *a, **k: None
    R.done_ids = lambda bench, proj: done(bench, proj if bench in ("b1", "heldout") else None)
    R._summary = lambda *a, **k: ""


def _netns(name):
    """A held-out project selects (and records) inside the network namespace its rows ran in (as design_audit.py)."""
    import heldout_b1 as H
    if name in H.ONLINE or os.environ.get("HELDOUT_NETNS") in ("1", "2"):
        return
    ns = H.netns(name)
    if ns is H.NETNS2:
        H.netns_hosts()
    os.environ["HELDOUT_NETNS"] = "2" if ns is H.NETNS2 else "1"
    os.execvp(ns[0], ns + [sys.executable, os.path.abspath(__file__)] + sys.argv[1:])


def rec_one(name, heldout=False):
    """(b) One pair of the project recorded afresh with the branch, then its first selection watched."""
    import abl251 as A
    import b1
    import pipeline as PL
    from dc_engine import record as REC
    bench = "heldout" if heldout else "b1"
    if heldout:
        _netns(name)
        import heldout_b1 as H
        b1m = H.register()
        b1m.use(name)
        PL.PY = os.path.join(H.HW, name, "b1-venv", "bin", "python")
        rows = R.heldout_rows(name)
    else:
        b1.use(name)
        PL.PY = V.b1_python(name)
        rows = {i: (None, r) for i, r in A.v251_rows(name).items()}
    r = sorted(rows.values(), key=lambda x: x[1].get("rank", 0))[0][1]
    p, c = r["parent"], r["id"]
    tree = PL.make_tree("wbrec", p)
    b1.use_targets(tree)
    clear_caches(tree)
    out = os.path.join(OUTW, "rec", bench, name, c[:12], "covmap.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    spent = {}
    orig = I.warm_base

    def timed(*a, **k):
        t = time.time()
        try:
            return orig(*a, **k)
        finally:
            spent["warm_s"] = round(time.time() - t, 2)
    I.warm_base = timed
    rel = R.load_release()
    try:
        with R.env_of(rel["env"]["v2.6.0"]):
            t = time.time()
            cov = b1.covmap_at(tree, out, p)
            record_s = round(time.time() - t, 2)
    finally:
        I.warm_base = orig
    head = None
    try:
        head = json.load(open(cache_file(tree)))["head"]
    except (OSError, ValueError, KeyError):
        pass
    b1.to_parent(tree, p)
    b1.apply_source(tree, p, c)
    with R.env_of(rel["env"]["v2.6.0"]):
        t = time.time()
        with Watch(tree) as w:
            sel, why = I.selection(tree, cov, PL.PY)
        sel_s = round(time.time() - t, 2)
    b1.to_parent(tree, p)
    row = {"at": now(), "machine": MACHINE, "src": SRC_COMMIT, "bench": bench, "project": name, "id": c,
           "record_s": record_s, "warm_s": spent.get("warm_s"), "cache_written": head is not None,
           "needed_base": bool(w.keys), "key_equal": (bool(w.keys) and all(k == head for k in w.keys)) if w.keys else
           (head is not None and head == _expected_key(tree, cov, PL.PY)),
           **w.fields(), "selection_s": sel_s, "full": sel is None, "reason": why.get("reason"),
           "map": os.path.relpath(out, W)}
    os.makedirs(OUTR, exist_ok=True)
    with open(os.path.join(OUTR, "rec.jsonl"), "a") as fh:
        fh.write(json.dumps(row) + "\n")
    R._log("warm_replay rec", bench, name, c[:10], json.dumps({k: row[k] for k in ("record_s", "warm_s", "key_equal",
                                                                                   "base_samples", "selection_s")}))
    PL.reset(tree)


def _expected_key(tree, cov, py):
    """The key the selection's base_snapshot call computes (map_base's revision, _snapshot_files): used when the first
    selection did not need the snapshot (no module-level edit in the pair's change)."""
    base, _ = I.map_base(tree, cov)
    files = I._snapshot_files(cov)
    tops = sorted({f.split("/", 1)[0] for f in files})
    return S.cache_key(tree, tops, py, files, base) + S._snapshot_fixes()


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("b1", "b1b", "b3", "heldout", "rec"):
        sys.exit(__doc__)
    if a[0] == "rec":
        return rec_one(a[1], heldout="--heldout" in a)
    install()
    if a[0] == "heldout":
        _netns(a[1])
        return R.rerun_b1(a[1], bench="heldout", ids=IDS)
    if a[0] == "b1":
        R.rerun_b1(a[1], ids=IDS)
    elif a[0] == "b1b":
        R.rerun_b1b(a[1] if len(a) > 1 else None, ids=IDS)
    else:
        R.rerun_b3(a[1] if len(a) > 1 else None, ids=IDS)


if __name__ == "__main__":
    main()
