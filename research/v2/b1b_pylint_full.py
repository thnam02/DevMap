"""b1b_pylint_full.py (user, 2026-12-01): read-only diagnosis. B1b pylint selects the full suite on 27 of 40 instances
at v2.5.1 against 12 at v2.3.2 (V251_EVAL.md section 4). For each instance full at v2.5.1 and not at v2.3.2: the
reason the selection reports, the changed import-time values and functions, and the names that link the extra tests
to them; then which v2.5 part makes it full, by selecting again on the same map with one part off at a time
(PROVISO_OFF=testimports, clsnames, volatile, dyndoc, helpernames). The tool is not changed.

  b1b_pylint_full.py run      -> <PROVISO_WORK>/swe/rescore/diag-pylint-full/<id>.json  (from the v2.5.1 worktree)
  b1b_pylint_full.py write    -> section 6 of results/v25/V251_EVAL.md (replaced if there)"""
from __future__ import annotations

import collections
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
REPO = "pylint-dev__pylint"
OFFS = ["testimports", "clsnames", "volatile", "dyndoc", "helpernames"]
TAG = "diag-pylint-full"
HEAD = "## 6. B1b pylint: the instances that run the full suite at v2.5.1 and not at v2.3.2"


def _rec(tag, i):
    import pipeline as PL
    import swe_probe as P
    return PL.jload(os.path.join(P.WORK, "rescore", tag, f"{i}.json")) or {}


def _sel_set(rec, universe):
    R = rec.get("R") or {}
    if "raw" in R:
        s = R["raw"]
    else:
        s = R.get("ids", R.get("sel"))
    return set(universe) if s is None else set(s) & set(universe)


def instances():
    """(id, universe set) for the B1b pylint instances full at v2.5.1 and not at v2.3.2."""
    import pipeline as PL
    import rescore_v232 as RS
    B = RS._b1b()
    envs = B.envs_ok()
    out = []
    for r in sorted(B.rows().values(), key=lambda r: r["id"]):
        if r.get("repo") != REPO or r.get("status") != "ok" or "tools" not in (r.get("R") or {}):
            continue
        B.configure(REPO, envs[(REPO, r["version"])])
        d = os.path.join(PL.WORK, "b1b", r["id"])
        cov, base = PL.jload(os.path.join(d, "covmap.json")), PL.jload(os.path.join(d, "base_outcomes.json"))
        if not cov or not base:
            continue
        u = set(PL.universe_of(cov, PL.failing(base)))
        new, old = _rec("g6de5486", r["id"]), _rec("v232w", r["id"])
        if "R" not in new or "R" not in old:
            continue
        if _sel_set(new, u) >= u and not _sel_set(old, u) >= u:
            out.append((r, u))
    return out


def _names(key):
    return set(re.findall(r"[A-Za-z_]\w*", key.split(":", 1)[-1]))


def run():
    import b1
    import pipeline as PL
    import rescore_v232 as RS
    import swe_probe as P
    from dc_engine import impact as I
    B = RS._b1b()
    meta, envs = P.load_instances(), B.envs_ok()
    outdir = os.path.join(P.WORK, "rescore", TAG)
    os.makedirs(outdir, exist_ok=True)
    todo = instances()
    print(time.strftime("%H:%M:%S"), f"{len(todo)} instances full at v2.5.1 and not at v2.3.2", flush=True)
    for r, u in todo:
        f = os.path.join(outdir, f"{r['id']}.json")
        if os.path.exists(f):
            continue
        try:
            import sidegate
            sidegate.gate(f"b1b-pylint-full {r['id']}")
        except ImportError:
            pass
        x = meta[r["id"]]
        B.configure(REPO, envs[(REPO, r["version"])])
        d = os.path.join(PL.WORK, "b1b", r["id"])
        cov = PL.jload(os.path.join(d, "covmap.json"))
        res = {"id": r["id"], "universe": len(u), "src": I.__file__, "version": getattr(I, "VERSION", None)}
        old = _rec("v232w", r["id"]).get("R") or {}
        sel232 = _sel_set(_rec("v232w", r["id"]), u)
        res["v232"] = {"selected": len(sel232), "reason": old.get("reason"), "keys": old.get("keys", [])[:400]}
        tree = os.path.join(PL.WORK, "trees", f"rs-{TAG}")
        try:
            fc = RS._fetch_commit(tree, P.repo_clone(REPO), cov["__base__"]["commit"]) or \
                RS._fixed_commit(tree, P.repo_clone(REPO), x)
            B.reverse(tree, fc, B.source_part(x["patch"]))
            calls = {}
            orig = I._test_side_imports

            def traced(root, tfile):
                got = orig(root, tfile)
                calls[tfile] = list(got)
                return got
            runs = {}
            import shutil
            import tempfile
            state = os.path.join(tree, I.STATE_DIR)
            shutil.rmtree(state, ignore_errors=True)   # import-time state taken fresh per instance
            keep = tempfile.mkdtemp(prefix="pyfull-snap-")
            snap = ("importstate_base.json", "importstate_cur.json")
            for off in [""] + OFFS:
                old_env = os.environ.pop("PROVISO_OFF", None)
                if off:
                    os.environ["PROVISO_OFF"] = off
                fresh = off in ("volatile", "dyndoc")   # they change how the snapshots are taken; the base cache is
                if fresh:                               # not keyed by PROVISO_OFF, so both are taken anew
                    for n in snap:
                        if os.path.exists(os.path.join(state, n)):
                            shutil.move(os.path.join(state, n), os.path.join(keep, n))
                I._test_side_imports = traced if not off else orig
                try:
                    t = time.time()
                    sel, why = I.selection(tree, cov, PL.PY)
                finally:
                    I._test_side_imports = orig
                    os.environ.pop("PROVISO_OFF", None)
                    if old_env is not None:
                        os.environ["PROVISO_OFF"] = old_env
                    if fresh:
                        for n in snap:
                            if os.path.exists(os.path.join(keep, n)):
                                shutil.move(os.path.join(keep, n), os.path.join(state, n))
                            elif os.path.exists(os.path.join(state, n)):
                                os.remove(os.path.join(state, n))
                s = set(u) if sel is None else set(PL.within(sel, u))
                runs[off or "on"] = {"selected": len(s), "full": s >= u, "reason": why.get("reason"),
                                     "secs": round(time.time() - t, 1)}
                if not off:
                    sel251, why251 = s, why
            res["runs"] = runs
            keys = sorted(why251.get("import_state_changed", []))
            changed = set()
            for k in keys:
                changed |= _names(k)
            res["why"] = {k: (v if isinstance(v, (str, int, float, bool, type(None))) else
                              (sorted(v)[:60] if isinstance(v, (set, list, tuple)) else str(v)[:300]))
                          for k, v in why251.items()}
            res["keys"] = keys[:400]
            res["keys_new_vs_v232"] = sorted(set(keys) - set(old.get("keys", [])))[:200]
            res["changed_functions"] = [list(c) for c in why251.get("changed_functions", [])][:100]
            added = sel251 - sel232
            by_file = collections.defaultdict(int)
            for n in added:
                by_file[n.split("::", 1)[0]] += 1
            files = {}
            for tf, n in sorted(by_file.items()):
                own = sorted(I._file_names(os.path.join(tree, tf)) & changed)
                helpers = []
                for g in calls.get(tf, []):
                    hn = getattr(I, "_helper_names", I._file_names)(os.path.join(tree, g))
                    hit = sorted(hn & changed)
                    if hit:
                        helpers.append([g, hit[:10]])
                files[tf] = {"tests": n, "own_names": own[:12], "helper_links": helpers[:6]}
            res["added"] = {"tests": len(added), "files": files}
            b1.to_parent(tree, fc)
        except Exception as e:  # noqa: BLE001
            res["error"] = repr(e)[:300]
        PL.jdump(res, f)
        print(time.strftime("%H:%M:%S"), r["id"], {k: (v["selected"], v["full"]) for k, v in res.get("runs", {}).items()},
              res.get("error", ""), flush=True)


def _cause(res):
    """The v2.5 part whose switch-off takes the instance off the full suite (first that does), else 'none alone'."""
    runs = res.get("runs", {})
    hit = [o for o in OFFS if o in runs and not runs[o]["full"]]
    return hit


def write():
    import swe_probe as P
    d = os.path.join(P.WORK, "rescore", TAG)
    recs = [json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".json")] if os.path.isdir(d) else []
    L = [HEAD, "", f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/b1b_pylint_full.py` "
         "(read-only; the tool is not changed). For each B1b pylint instance that selects every test at v2.5.1 "
         "(6de5486) and not at v2.3.2: the reason the selection reports, the changed import-time values, the names that "
         "link the tests v2.5.1 adds to them (the test file's own names, or a test-side file it imports, such as "
         "tests/conftest.py, through the testimports rule), and which v2.5 part makes it full: the instance selected "
         "again on the same map with one part off at a time (PROVISO_OFF=testimports, clsnames, volatile, dyndoc, "
         "helpernames).", ""]
    if not recs:
        return L + ["Not run yet.", ""]
    cnt = collections.Counter()
    L += ["| Instance | Universe | v2.3.2 selects | Reason reported (v2.5.1) | Off-switch that ends the full suite | "
          "Tests added / files | Names behind the added tests (top files) |", "|---|---|---|---|---|---|---|"]
    for res in recs:
        if "error" in res:
            L.append(f"| {res['id']} | {res.get('universe')} | - | error: {res['error'][:120]} | - | - | - |")
            cnt["error"] += 1
            continue
        cause = _cause(res)
        label = " + ".join(cause) if cause else "none alone"
        cnt[label] += 1
        files = res["added"]["files"]
        top = sorted(files.items(), key=lambda kv: -kv[1]["tests"])[:3]
        names = "; ".join(
            f"`{tf}` ({v['tests']}): " + (", ".join(f"via `{g}`: {', '.join(n[:4])}" for g, n in v["helper_links"][:2])
                                           if v["helper_links"] else "") +
            (("; " if v["helper_links"] else "") + "own: " + ", ".join(v["own_names"][:5]) if v["own_names"] else "")
            + ("" if v["helper_links"] or v["own_names"] else "no name link (recorded code)")
            for tf, v in top)
        reason = res["runs"]["on"]["reason"] or "none (selection by values and names)"
        L.append(f"| {res['id']} | {res['universe']} | {res['v232']['selected']} | {reason} | {label} | "
                 f"{res['added']['tests']} / {len(files)} | {names} |")
    L += ["", "Count by cause: " + "; ".join(f"{k}: {n}" for k, n in cnt.most_common()) + ".", ""]
    # the changed values behind the names, per instance
    L += ["Changed import-time values per instance (first 6; new against v2.3.2's keys marked *):", ""]
    for res in recs:
        if "error" in res:
            continue
        new = set(res.get("keys_new_vs_v232", []))
        ks = res.get("keys", [])
        L.append(f"- {res['id']}: {len(ks)} keys ({len(new)} not in v2.3.2's): " +
                 ", ".join(f"`{k}`{'*' if k in new else ''}" for k in ks[:6]) +
                 f"; changed functions {len(res.get('changed_functions', []))}")
    L.append("")
    return L


def write_into_eval():
    p = os.path.join(RES, "v25", "V251_EVAL.md")
    text = open(p).read()
    if HEAD in text:
        text = text[:text.index(HEAD)].rstrip("\n") + "\n"
    open(p, "w").write(text.rstrip("\n") + "\n\n" + "\n".join(write()) + "\n")
    print(p)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "run":
        run()
    elif a and a[0] == "write":
        write_into_eval()
    else:
        sys.exit(__doc__)
