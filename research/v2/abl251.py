"""abl251.py (user, 2026-12-01): RQ2's ablation on v2.5.1, selection only, from each pair's v2.5.1 map, one part off
at a time. It replaces b1_ablate_rows.py (v2.3.2 maps; its tools proviso-<variant> in the B1 rows are kept, marked
"v2.3.2, not used for the paper's RQ2 table" in ABLATION.md).

Variants (tool "proviso" = all on, as the v2.5.1 row):
  snapshot    PROVISO_OFF=snapshot                       no import-time comparison
  files       PROVISO_OFF=files                          per-test file records not used
  nameindex   PROVISO_OFF=callers,bindings               the name index's caller step and import bindings
  fallbacks   PROVISO_OFF=config,data,syntax,newfiles    the fallbacks
  nofixattr   the map without fixture attribution        emulated (b1_ablate_rows.no_fixture_attribution)
  traditional PROVISO_MODE=traditional                   the classic "every test that executes changed code" rule
  volatile    PROVISO_OFF=volatile                       (v2.5) run-varying import-time values
  dyndoc      PROVISO_OFF=dyndoc                         (v2.5) docstrings made at import
  testimports PROVISO_OFF=testimports                    (v2.5) names read through test-side imports
  clsnames    PROVISO_OFF=clsnames                       (v2.5) class names a test names
  helpernames PROVISO_OFF=helpernames                    (v2.5.1) an imported test helper's own names
Worker recording (mprecord) is a recorder part: it cannot be switched off offline (results/v25/mpshare_eval.md).

The map: a pair re-selected at v2.5.1 on its v2.5 redo map (record_s "map from valuerts-v2.5") uses that map, one
recorded with v2.5.1 uses valuerts-v2.5.1/covmap.json; a project run in full on v2.5.1 uses the pair's own map. The
universe, confirmed failures, edited test files and the universe tests the map lacks are the row's. Each selection runs
in a tree of its own at P (abl251), the import-time state (.dc-engine) taken fresh per pair. volatile and dyndoc change
how the base snapshot is taken, and the tool's base-snapshot cache is not keyed by PROVISO_OFF, so for those two the
base and current snapshots are taken anew and the all-on ones put back afterwards. As a check, all-on is compared with
the row's own ValueRTS selection (count and misses).

  abl251.py run PROJECT [--only ID ...]   -> results/b1/<p>/ablation-v2.5.1.jsonl (one record per pair, appended)
  abl251.py todo PROJECT                  prints: v2.5.1 rows, pairs still to do
  abl251.py write                         -> results/b1/ABLATION_V251.md
Run from the v2.5.1 worktree (~/devmap-v251-6de5486, PROVISO_TAG=proviso-v2.5.1)."""
from __future__ import annotations

import contextlib
import glob
import json
import os
import shutil
import statistics
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
TAG = "v2.5.1"
B1_ORDER = ["pvlib", "pygments", "loguru", "datasette", "sqlglot", "pylint", "seaborn", "sympy", "sphinx", "xarray",
            "dask", "sqlalchemy"]
NATIVE = ["sphinx", "xarray", "dask", "sqlalchemy"]
VARIANTS = [("snapshot", {"PROVISO_OFF": "snapshot"}), ("files", {"PROVISO_OFF": "files"}),
            ("nameindex", {"PROVISO_OFF": "callers,bindings"}),
            ("fallbacks", {"PROVISO_OFF": "config,data,syntax,newfiles"}), ("nofixattr", {}),
            ("traditional", {"PROVISO_MODE": "traditional"}),
            ("testimports", {"PROVISO_OFF": "testimports"}), ("clsnames", {"PROVISO_OFF": "clsnames"}),
            ("helpernames", {"PROVISO_OFF": "helpernames"}),
            ("volatile", {"PROVISO_OFF": "volatile"}), ("dyndoc", {"PROVISO_OFF": "dyndoc"})]
FRESH_SNAPSHOT = {"volatile", "dyndoc"}
SNAP_FILES = ("importstate_base.json", "importstate_cur.json")
WHAT = {"snapshot": "import-time snapshot", "files": "per-test file records", "nameindex": "name index (callers, bindings)",
        "fallbacks": "fallbacks (config, data, syntax, new files)", "nofixattr": "fixture attribution (map emulated)",
        "traditional": "traditional rule (PROVISO_MODE=traditional)", "volatile": "run-varying values (v2.5)",
        "dyndoc": "docstrings made at import (v2.5)", "testimports": "test-side imports (v2.5)",
        "clsnames": "class names a test names (v2.5)", "helpernames": "test helper's own names (v2.5.1)"}


def out_path(name):
    return os.path.join(RES, "b1", name, f"ablation-{TAG}.jsonl")


def v251_rows(name):
    """The project's v2.5.1 rows (status ok): the redo rows, or its own rows when it ran in full on v2.5.1."""
    d = os.path.join(RES, "b1", name)
    paths = [os.path.join(d, f"valuerts-{TAG}", "rows.jsonl")] if name not in NATIVE else \
        sorted(glob.glob(os.path.join(d, "rows.w*.jsonl")))
    out = {}
    for p in paths:
        for line in (open(p) if os.path.exists(p) else []):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("status") == "ok" and (name not in NATIVE or str(r.get("format", "")).endswith("/2.5.1")):
                out[r["id"]] = r
    return out


def _scs(r):
    return [sc for sc in ("S", "F") if sc in r and not r[sc].get("timeout") and "proviso" in (r[sc].get("tools") or {})]


def _records(name):
    recs = {}
    for line in (open(out_path(name)) if os.path.exists(out_path(name)) else []):
        try:
            x = json.loads(line)
        except ValueError:
            continue
        recs[x["id"]] = x   # the last record per pair
    return recs


def todo(name):
    recs = _records(name)
    return [r for r in v251_rows(name).values()
            if r["id"] not in recs or "error" in recs[r["id"]]   # a pair that failed is tried again on the next pass
            or sorted(recs[r["id"]].get("scenarios", [])) != sorted(_scs(r))]


def map_of(work, name, r):
    d = os.path.join(work, "b1", r["id"][:12])
    if name in NATIVE:
        return os.path.join(d, "covmap.json"), "the pair's own map (run in full on v2.5.1)"
    if str(r.get("record_s", "")).startswith("map from valuerts-v2.5"):
        return os.path.join(d, "valuerts-v2.5", "covmap.json"), "its v2.5 redo map (same recorder)"
    return os.path.join(d, f"valuerts-{TAG}", "covmap.json"), "recorded with v2.5.1"


@contextlib.contextmanager
def _env(**kv):
    old = {k: os.environ.get(k) for k in ("PROVISO_OFF", "PROVISO_MODE")}
    for k in old:
        os.environ.pop(k, None)
    os.environ.update(kv)
    try:
        yield
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def run(name, only=None):
    import b1
    import pipeline as PL
    import b1_ablate_rows as AB
    from dc_engine import impact as I
    b1.use(name)
    rows = sorted(todo(name), key=lambda r: r.get("rank", 0))
    if only:
        rows = [r for r in rows if any(r["id"].startswith(o) for o in only)]
    tree = None
    print(time.strftime("%H:%M:%S"), name, f"{len(rows)} pairs to do", flush=True)
    for r in rows:
        try:
            import sidegate
            sidegate.gate(f"abl251 {name} {r['id'][:10]}")
        except ImportError:
            pass
        t0 = time.time()
        p, c = r["parent"], r["id"]
        d = os.path.join(PL.WORK, "b1", c[:12])
        mp, kind = map_of(PL.WORK, name, r)
        cov, base = PL.jload(mp), PL.jload(os.path.join(d, "base_outcomes.json"))
        rec = {"id": c, "parent": p, "map": os.path.relpath(mp, PL.BASE_WORK), "map_kind": kind, "scenarios": _scs(r),
               "proviso": b1.proviso_version(), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        if not cov or not base or (cov.get("__base__") or {}).get("commit") != p:
            rec["error"] = "no usable map or base outcomes at P"
            _append(name, rec)
            print(c[:10], rec["error"], flush=True)
            continue
        cov_nofix = AB.no_fixture_attribution(cov)
        plain = {k: tt for k, (ok_, tt) in base.items()}
        universe, missing = b1.universe_at(cov, base, PL.failing(base), r.get("universe_def", "map"))
        universe = set(universe)
        rec["universe"] = len(universe)
        tree = PL.make_tree("abl251", p)
        b1.use_targets(tree)
        if PL.CFG.get("sync"):
            PL.CFG["sync"](tree, PL.PY)
        state = os.path.join(tree, I.STATE_DIR)
        shutil.rmtree(state, ignore_errors=True)   # the import-time state taken fresh, as the redo does
        keep = tempfile.mkdtemp(prefix="abl251-snap-")
        try:
            for sc in rec["scenarios"]:
                b1.to_parent(tree, p)
                if sc == "S":
                    b1.apply_source(tree, p, c)
                    edited = []
                else:
                    b1.apply_full(tree, p, c)
                    edited = [f for _, f in b1._changed(tree, p, c) if I._is_test_path(f) and f.endswith(".py")]
                ref, _ = b1.affected(tree, cov, universe)
                sets, extra = {}, {}
                for v, env in [("proviso", {})] + VARIANTS:
                    if v in FRESH_SNAPSHOT:   # base and current snapshots taken anew with the part off
                        for f in SNAP_FILES:
                            if os.path.exists(os.path.join(state, f)):
                                shutil.move(os.path.join(state, f), os.path.join(keep, f))
                    with _env(**env):
                        t = time.time()
                        sel, why = I.selection(tree, cov_nofix if v == "nofixattr" else cov, PL.PY)
                        secs = round(time.time() - t, 2)
                    if v in FRESH_SNAPSHOT:   # the all-on snapshots back
                        for f in SNAP_FILES:
                            if os.path.exists(os.path.join(keep, f)):
                                shutil.move(os.path.join(keep, f), os.path.join(state, f))
                            elif os.path.exists(os.path.join(state, f)):
                                os.remove(os.path.join(state, f))
                    key = "proviso" if v == "proviso" else f"proviso-{v}"
                    sets[key] = set(universe) if sel is None else PL.within(sel, universe)
                    if missing:
                        sets[key] |= set(missing)
                    extra[key] = {"full": sel is None, "selection_s": secs, "reason": why.get("reason")}
                scored = b1.score(sets, extra, universe, plain, set(r[sc]["failing"]), ref, edited)
                mine, row = scored["proviso"], r[sc]["tools"]["proviso"]
                rec[sc] = scored
                rec.setdefault("check", {})[sc] = {
                    "selected": mine["selected"], "row_selected": row.get("selected"), "missed": len(mine["missed"]),
                    "row_missed": len(row.get("missed") or []),
                    "same": mine["selected"] == row.get("selected") and mine["missed"] == row.get("missed")}
            b1.to_parent(tree, p)
        except Exception as e:  # noqa: BLE001
            rec["error"] = repr(e)[:300]
        finally:
            shutil.rmtree(keep, ignore_errors=True)
        rec["secs"] = round(time.time() - t0, 1)
        _append(name, rec)
        print(time.strftime("%H:%M:%S"), name, c[:10], rec.get("error") or
              {sc: {k[8:] or "on": v["selected"] for k, v in rec[sc].items()} for sc in rec["scenarios"]},
              "check", {sc: x["same"] for sc, x in rec.get("check", {}).items()}, f"{rec['secs']} s", flush=True)
    if tree:
        import pipeline as PL
        PL.reset(tree)


def _append(name, rec):
    os.makedirs(os.path.dirname(out_path(name)), exist_ok=True)
    with open(out_path(name), "a") as fh:
        fh.write(json.dumps(rec) + "\n")


# ------------------------------------------------------------------------------------------------- report

def _cell(recs, sc, key):
    ents = [(x[sc][key], x["universe"], x["id"]) for x in recs if sc in x and key in x[sc] and x.get("universe")]
    if not ents:
        return None
    try:
        import orderdep as OD
        wo = [OD.missed_wo("b1", PROJECT[0], i, e.get("missed")) for e, _, i in ents]
    except ImportError:
        wo = [e.get("missed") or [] for e, _, _ in ents]
    ents = [(e, u) for e, u, _ in ents]
    return {"n": len(ents), "pct_tests": statistics.median(100 * e["selected"] / u for e, u in ents),
            "pct_time": statistics.median(100 * e.get("time_share", 0) for e, _ in ents),
            "full": sum(1 for e, u in ents if e.get("full") or e["selected"] >= u),
            "pairs_missed": sum(1 for e, _ in ents if e.get("missed")),
            "tests_missed": sum(len(e.get("missed") or []) for e, _ in ents),
            "pairs_missed_wo": sum(1 for m in wo if m), "tests_missed_wo": sum(len(m) for m in wo)}


PROJECT = [None]   # the project _cell is reporting (for the order-dependent exclusion)


def _mpshare():
    """The sqlglot and loguru tables of results/v25/mpshare_eval.md: variant, S, F, missed."""
    p = os.path.join(RES, "v25", "mpshare_eval.md")
    out, cur = [], None
    for line in (open(p) if os.path.exists(p) else []):
        if line.startswith("## ") and ":" in line and "pairs" in line:
            cur = line[3:].split(":", 1)[0].strip()
        elif cur and line.startswith("| ") and not line.startswith("| Variant") and not line.startswith("|---"):
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) >= 9:
                out.append(f"| {cur} | {c[0]} | {c[6]} | {c[7]} | {c[8]} |")
        elif line.startswith("## "):
            cur = None
    return out


def write():
    L = ["# RQ2 ablation on v2.5.1 (proviso-v2.5.1, frozen)", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/abl251.py`. Selection only, from "
         "each pair's v2.5.1 map (a pair re-selected at v2.5.1 on its v2.5 redo map uses that map: the recorder is the "
         "same), on the row's universe and confirmed failures, one part off at a time. `all on` is v2.5.1 itself; its "
         "check against the row's own ValueRTS selection is given per project. Per scenario: median % of tests and % "
         "of test time selected; Full suite: scenario-pairs that select every test (S / F); Missed: scenario-pairs with "
         "a missed failing test / failing tests missed (S and F together). The v2.3.2 ablation (tools "
         "`proviso-<variant>` in the B1 rows) is not used for this table (ABLATION.md).", "",
         "For sphinx, xarray, dask and sqlalchemy (run in full on v2.5.1) the `volatile off` row against `all on` is "
         "the comparison that shows what the run-varying mechanism does on real commits.", ""]
    for name in B1_ORDER:
        PROJECT[0] = name
        recs = [x for x in _records(name).values() if "error" not in x]
        rows = v251_rows(name)
        errs = [x for x in _records(name).values() if "error" in x]
        L += [f"## {name}", ""]
        try:
            import recwatch
            L += [recwatch.line(name), ""]
        except Exception:  # noqa: BLE001
            pass
        if not recs:
            L += ["Not run yet" + (f" ({len(rows)} v2.5.1 rows)." if rows else " (no v2.5.1 rows yet)."), ""]
            continue
        chk = [x["check"][sc]["same"] for x in recs for sc in x.get("check", {})]
        kinds = {}
        for x in recs:
            kinds[x["map_kind"]] = kinds.get(x["map_kind"], 0) + 1
        L += [f"{len(recs)} of {len(rows)} pairs" + (f" ({len(errs)} without a usable map)" if errs else "") + "; maps: " +
              ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())) +
              f". All on reproduces the row's ValueRTS selection in {sum(chk)} of {len(chk)} scenario-pairs.", "",
              "| Variant (off) | S % tests | S % time | F % tests | F % time | Full suite (S / F) | Missed (pairs / tests) | "
              "Missed, order-dependent tests excluded |",
              "|---|---|---|---|---|---|---|---|"]
        for v in ["proviso"] + [v for v, _ in VARIANTS]:
            key = "proviso" if v == "proviso" else f"proviso-{v}"
            s, f = _cell(recs, "S", key), _cell(recs, "F", key)
            if not s and not f:
                continue
            g = lambda c, k: "-" if not c else f"{c[k]:.1f}"
            full = f"{s['full'] if s else '-'} / {f['full'] if f else '-'}"
            pm = sum(c["pairs_missed"] for c in (s, f) if c)
            tm = sum(c["tests_missed"] for c in (s, f) if c)
            pm2 = sum(c["pairs_missed_wo"] for c in (s, f) if c)
            tm2 = sum(c["tests_missed_wo"] for c in (s, f) if c)
            L.append(f"| {'all on' if v == 'proviso' else WHAT[v]} | {g(s, 'pct_tests')} | {g(s, 'pct_time')} | "
                     f"{g(f, 'pct_tests')} | {g(f, 'pct_time')} | {full} | {pm} / {tm} | {pm2} / {tm2} |")
        diff = [(x[sc]["proviso-volatile"]["selected"] - x[sc]["proviso"]["selected"])
                for x in recs for sc in x.get("scenarios", []) if sc in x and "proviso-volatile" in x[sc]]
        more = [d for d in diff if d]
        L += ["", f"Volatile off against all on: {len(more)} of {len(diff)} scenario-pairs select differently" +
              (f" (median {statistics.median(more):+.0f} tests where they differ)." if more else "."), ""]
    L += ["## Worker recording (mprecord): not switchable offline", "",
          "Worker recording is a recorder part, so it cannot be turned off on a saved map. The result already measured "
          "with three maps recorded from the same parents (results/v25/mpshare_eval.md; recorder v2.5-dev 28cdcbe, not "
          "v2.5.1) is repeated here:", "",
          "| Project | Variant | S: median % tests / % time | F: median % tests / % time | Missed failing tests (S+F, pairs) |",
          "|---|---|---|---|---|"] + _mpshare() + [""]
    out = os.path.join(RES, "b1", "ABLATION_V251.md")
    open(out, "w").write("\n".join(L) + "\n")
    print(out)


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "run":
        run(a[1], a[a.index("--only") + 1:] if "--only" in a else None)
    elif a[0] == "todo":
        print(len(v251_rows(a[1])), len(todo(a[1])))
    elif a[0] == "write":
        write()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
