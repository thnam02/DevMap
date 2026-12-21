"""design_audit.py (user, 2026-12-21; PLAN.md 9, 9a, 9f and section 13's O2): one traced pass of v2.6.0 default's
selection per row, as trace10.py walks a row (the tag's harness: Track E's tree, map, universe and scoring; held-out left
out of the audit), keeping what Part B, Part E, 9f-1/2/3 and the failure-first ordering's O2 need. No test runs, no
change under src. Part A is not computed here (it waits for the user's go on its hours).

Per scenario, from impact._selection's locals at its return:
  - reproduction (9a): the raw selection against Track E's stored v2.6.0 selection;
  - per selected test: the changed functions its own record holds, those it reaches only through linked records, the
    changed import-time keys it reaches (each key's readers rebuilt with the tool's readers_of and binding rule from the
    locals), test-side name matches, trace10's rule categories (import, data, always, shared, agent);
  - entities (a changed function "f:FILE:LINE" or key "k:KEY"): tests selected, their test time, tests selected by the
    entity alone, and the selection without the entity's alone tests scored as Track E scores (9f-3);
  - full-suite rows (Part B): the reason, its figure (exact 90%-shortcut share; import-time names counted against the
    200 cap), the pytest configuration diff and whether a pytest section changed, and the selection with that one
    fallback turned off (module constant or the tool's PROVISO_OFF switch, in this process only), scored;
  - 9f-2: for function-body-only rows, v2.6.0's extra tests over testmon and each one's cause;
  - Part E: the lines of impact.py executed (sys.monitoring LINE, tool 5, each line once), merged per process.
Rows: results/design_audit/rows-<bench>.jsonl; per-test side files: $PROVISO_WORK/design_audit/<bench>/<project>/;
lines: results/design_audit/lines/<machine>-<bench>-<project>.json.

  python design_audit.py b1 PROJECT | b1b [REPO] | b3 [REPO]           (dev benchmarks: audit + O2)
  python design_audit.py heldout PROJECT                                (held-out: O2 side files only, no audit row)
"""
from __future__ import annotations

import configparser
import json
import os
import re
import sys
import time

import trace10 as T   # the tag's harness on sys.path, cwd at the tag's research/v2

R, V = T.R, T.V
HERE = T.HERE
W = T.W
MACHINE = "cloud" if os.environ.get("PROVISO_MACHINE") == "cloud" else "pc"
OUTR = os.environ.get("DA_OUT") and os.path.join(os.environ["DA_OUT"], "results") or os.path.join(HERE, "results", "design_audit")
OUTW = os.environ.get("DA_OUT") and os.path.join(os.environ["DA_OUT"], "work") or os.path.join(W, "design_audit")
R.TREE = os.environ.get("DA_TREE") or "da"
MODE = {"m": "audit"}
# (user, 2026-12-21 ~05:55Z) held-out trace rows exist only for section 13's ordering: their own folder, marked heldout;
# the cost audit (section 9, 9f), its counterfactuals and its candidate rules never read them
HOUTR = os.path.join(HERE, "results", "ordering_heldout")
HOUTW = os.path.join(W, "ordering_heldout")
STASH: list = []
LINES: set = set()
TOOL = 5
CFG_SECTIONS = {"pyproject.toml": ("tool", "pytest", "ini_options"), "setup.cfg": "tool:pytest", "tox.ini": "pytest",
                "pytest.ini": "pytest"}


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# --------------------------------------------------------------------------------------------- Part E: line coverage
def line_cover(I):
    mon = sys.monitoring
    try:
        mon.use_tool_id(TOOL, "design-audit")
    except ValueError:
        return
    fn = I.__file__

    def cb(code, line):
        if code.co_filename == fn:
            LINES.add(line)
        return mon.DISABLE
    mon.register_callback(TOOL, mon.events.LINE, cb)
    import types

    def codes(c):
        yield c
        for k in c.co_consts:
            if isinstance(k, types.CodeType):
                yield from codes(k)
    for v in list(vars(I).values()):
        fs = []
        if isinstance(v, types.FunctionType) and v.__code__.co_filename == fn:
            fs = [v]
        elif isinstance(v, type) and getattr(v, "__module__", None) == I.__name__:
            fs = [x for x in vars(v).values() if isinstance(x, types.FunctionType)]
        for f in fs:
            for c in codes(f.__code__):
                mon.set_local_events(TOOL, c, mon.events.LINE)


def save_lines(bench, proj):
    d = os.path.join(OUTR, "lines")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, f"{MACHINE}-{bench}-{proj or 'all'}.json")
    old = set(json.load(open(p))["lines"]) if os.path.exists(p) else set()
    json.dump({"file": "src/dc_engine/impact.py", "tag": "a7ebd14b", "lines": sorted(old | LINES)}, open(p + ".new", "w"))
    os.replace(p + ".new", p)


# --------------------------------------------------------------------------------------------- attribution
def key_readers(I, L, root):
    """Each changed key's reader set and test-side names, as _selection's loop builds the union."""
    out = {}
    read_names = L.get("read_names") or set()
    if not read_names:
        return out
    readers_of, by_name = L["readers_of"], L["by_name"]
    prefix, bindings = L["prefix"], L.get("bindings") or {}
    for key in sorted(read_names):
        if key.endswith(".__doc__") and not I._off("dyndoc"):
            rd = set()
            for n in ("__doc__", "getdoc", "doctest"):
                rd |= set(by_name.get(n, set()))
            out[key] = {"readers": rd, "cls": None, "tnames": {"__doc__", "getdoc", "doctest"}}
            continue
        cls = I._key_class(key, prefix)
        attr = key.rsplit(":", 1)[1].rsplit(".", 1)[-1]
        if cls is None:
            kf = I._key_module_file(key, prefix, set(bindings))
            if kf is not None and attr in bindings[kf] and not I._off("bindings"):
                out[key] = {"readers": readers_of(attr, only_file=kf), "cls": None, "tnames": set()}
                continue
            out[key] = {"readers": readers_of(attr), "cls": None, "tnames": {attr}}
        else:
            out[key] = {"readers": readers_of(attr), "cls": {cls, cls.replace("/__init__.py:", ".py:")},
                        "tnames": {attr}}
    return out


def attribute(I, root, L, sel, reasons):
    """Per selected test: own and linked changed functions, keys reached, test-side key names, categories."""
    dep = L["dep"]
    funcs = set(L.get("funcs") or set())
    kr = key_readers(I, L, root)
    allset = set(funcs)
    for v in kr.values():
        allset |= v["readers"]
    fxhit = {}
    tfn = L.get("test_file_names") if isinstance(L.get("test_file_names"), dict) else {}
    names_cache = {}

    def tnames(tfile):
        if tfile in tfn:
            return tfn[tfile]
        if tfile not in names_cache:
            try:
                names_cache[tfile] = set(I._file_names(os.path.join(root, tfile)))
            except Exception:  # noqa: BLE001
                names_cache[tfile] = set()
        return names_cache[tfile]
    out = {}
    for n in sel:
        if n not in dep.tests:
            out[n] = {"own": [], "linked": [], "keys": [], "tkeys": [], "cat": reasons.get(n, [])}
            continue
        own = dep.own(n) & allset
        reach = set(own)
        for k in dep.tests[n].get("fx", ()):
            if k not in fxhit:
                fxhit[k] = (dep.fx[k][0] & allset) if k in dep.fx else set()
            reach |= fxhit[k]
        used = dep.classes(n) if any(v["cls"] for v in kr.values()) else set()
        keys, tkeys = [], []
        names_here = None
        for key, v in kr.items():
            if v["cls"] is not None and not (v["cls"] & used):
                hit = False
            else:
                hit = bool(v["readers"] & reach)
            if hit:
                keys.append(key)
                continue
            if v["tnames"]:
                if names_here is None:
                    names_here = tnames(n.split("::", 1)[0])
                if names_here & v["tnames"] and (v["cls"] is None or v["cls"] & used
                                                 or any(c.rsplit(":", 1)[-1].rsplit(".", 1)[-1] in names_here for c in v["cls"])):
                    tkeys.append(key)
        of = sorted(f"{a}:{b}" for a, b in own & funcs)
        lf = sorted(f"{a}:{b}" for a, b in (reach - own) & funcs)
        out[n] = {"own": of, "linked": lf, "keys": keys, "tkeys": tkeys, "cat": reasons.get(n, []),
                  "always": bool(dep.always(n))}
    return out


def entities(att):
    """entity -> tests it selects; and per test the set of entities and whether another rule also selects it."""
    ent = {}
    for n, a in att.items():
        es = {"f:" + x for x in a["own"] + a["linked"]} | {"k:" + x for x in a["keys"] + a["tkeys"]}
        for e in es:
            ent.setdefault(e, set()).add(n)
    alone = {}
    for n, a in att.items():
        es = {"f:" + x for x in a["own"] + a["linked"]} | {"k:" + x for x in a["keys"] + a["tkeys"]}
        other = bool(set(a["cat"]) - {"func", "import"}) or a.get("always")
        if len(es) == 1 and not other:
            alone.setdefault(next(iter(es)), set()).add(n)
    return ent, alone


# --------------------------------------------------------------------------------------------- Part B helpers
def fallback_kind(reason, L):
    r = reason or ""
    if r.startswith("your edited functions run in"):
        return "shortcut"
    if r.startswith("your change alters") and "values computed at import time" in r:
        return "names_cap"
    if r.startswith("pytest's configuration changed"):
        return "config"
    if "no longer parses" in r:
        return "syntax"
    if r.startswith("a file the code may read changed") or (L.get("data_full") and r == L.get("data_full")):
        return "data"
    return None


def figure(I, L, kind):
    if kind == "shortcut" and "dep" in L and L.get("funcs"):
        dep, funcs = L["dep"], L["funcs"]
        times = {n: (v.get("time") or 0) for n, v in dep.tests.items()}
        total = sum(times.values())
        reached = sum(t for n, t in times.items() if dep.reaches(n, funcs, "funcs"))
        return {"share": round(reached / total, 4) if total else None, "functions": len(funcs)}
    if kind == "names_cap":
        names = L.get("names") or []
        return {"names": len(names), "distinct_attrs": len({k.rsplit(".", 1)[-1].rsplit(":", 1)[-1] for k in names}),
                "cap": I.IMPORT_STATE_MAX_NAMES}
    return None


def counterfactual(I, tree, cov, py, kind):
    old = (I.EARLY_FULL_SHARE, I.IMPORT_STATE_MAX_NAMES, os.environ.get("PROVISO_OFF"))
    try:
        if kind == "shortcut":
            I.EARLY_FULL_SHARE = 1.01
        elif kind == "names_cap":
            I.IMPORT_STATE_MAX_NAMES = 10 ** 9
        else:
            os.environ["PROVISO_OFF"] = ",".join(x for x in [old[2], kind] if x)
        sel, why = I.selection(tree, cov, py)
        return sel, why
    finally:
        I.EARLY_FULL_SHARE, I.IMPORT_STATE_MAX_NAMES = old[0], old[1]
        if old[2] is None:
            os.environ.pop("PROVISO_OFF", None)
        else:
            os.environ["PROVISO_OFF"] = old[2]


def _section(fname, text):
    try:
        if fname.endswith(".toml"):
            import tomllib
            d = tomllib.loads(text)
            for k in CFG_SECTIONS["pyproject.toml"]:
                d = (d or {}).get(k) if isinstance(d, dict) else None
            return json.dumps(d, sort_keys=True, default=str)
        cp = configparser.ConfigParser(interpolation=None)
        cp.read_string(text)
        s = CFG_SECTIONS.get(os.path.basename(fname))
        return json.dumps(dict(cp[s]) if s and cp.has_section(s) else None, sort_keys=True)
    except Exception as e:  # noqa: BLE001
        return "unparsable: " + repr(e)[:100]


def config_diff(I, tree):
    import subprocess
    out = []
    base = I._BASE
    for f in ("pyproject.toml", "setup.cfg", "tox.ini", "pytest.ini", "conftest.py"):
        d = subprocess.run(["git", "-C", tree, "diff", base, "--", f], capture_output=True, text=True).stdout
        if not d:
            continue
        old = subprocess.run(["git", "-C", tree, "show", f"{base}:{f}"], capture_output=True, text=True).stdout
        new = open(os.path.join(tree, f), encoding="utf-8", errors="replace").read() if os.path.exists(os.path.join(tree, f)) else ""
        touched = None if f == "conftest.py" else _section(f, old) != _section(f, new)
        out.append({"file": f, "pytest_section_changed": touched, "diff": d[:3000]})
    return out


# --------------------------------------------------------------------------------------------- the hook
def audit_redo(tree, cov, ctx, caches, rel):
    import b1
    import pipeline as PL
    from dc_engine import impact as I
    if not LINES and MODE["m"] == "audit":
        line_cover(I)
    t0 = time.time()
    U, missing = b1.universe_at(cov, ctx.base, PL.failing(ctx.base), ctx.udef)
    cov, renamed = R.retree(cov, U, ctx.redo)
    if renamed:
        missing = sorted(set(U) - set(I.tests_of(cov)))
    caches.use("check")
    with R.env_of(rel["env"]["check"]):
        ref, _ = b1.affected(tree, cov, U)
    caches.use("v2.6.0")
    rec = {}
    with R.env_of(rel["env"]["v2.6.0"]):
        sel, why, L = T.traced_selection(I, tree, cov, PL.PY)
        raw = None if sel is None else sorted(sel)
        extra = {"full": sel is None, "reason": why.get("reason")}
        rec["default"] = T.score_like(ctx, raw, U, missing, ref, extra)
        try:
            if sel is None:
                kind = fallback_kind(why.get("reason"), L)
                rec["fallback"] = {"reason": why.get("reason"), "kind": kind, "figure": figure(I, L, kind)}
                if kind == "config":
                    rec["fallback"]["config"] = config_diff(I, tree)
                if kind and MODE["m"] == "audit":
                    s2, w2 = counterfactual(I, tree, cov, PL.PY, kind)
                    r2 = None if s2 is None else sorted(s2)
                    rec["fallback"]["without"] = {"full": s2 is None, "reason": w2.get("reason"),
                                                  "entry": T.score_like(ctx, r2, U, missing, ref,
                                                                        {"full": s2 is None, "reason": w2.get("reason")})}
                elif MODE["m"] == "audit":
                    rec["fallback"]["without"] = "no switch for this fallback"
                att = None
            else:
                an = T.analyse(I, tree, cov, {**L, "read_names": set()}, PL.PY)
                rec["recon_equal"] = an.get("recon_equal")
                att = attribute(I, tree, L, raw, an.get("reasons") or {})
                rec["changed_functions"] = len(L.get("funcs") or ())
                rec["keys"] = sorted(L.get("read_names") or ())
                rec["module_level"] = sorted(L.get("module_level") or ())
                rec["new_src"] = sorted(L.get("new_src") or ()) + sorted(L.get("gone_src") or ())
                rec["agent_tests"] = len(L.get("extra") or ())
        except Exception as e:  # noqa: BLE001
            rec["error"] = repr(e)[:400]
            att = None
        del L
    caches.done()
    plain = ctx.plain
    tot = sum(plain.get(t, 0) for t in U) or 1.0
    if att is not None and MODE["m"] == "audit":
        ent, alone = entities(att)
        es = []
        for e, ts in ent.items():
            a = alone.get(e, set())
            d = {"entity": e, "tests": len(ts), "time": round(sum(plain.get(t, 0) for t in ts), 3),
                 "share": round(sum(plain.get(t, 0) for t in ts) / tot, 4), "alone": len(a),
                 "alone_time": round(sum(plain.get(t, 0) for t in a) / tot, 4)}
            if a:
                r3 = sorted(set(raw) - a)
                d["without"] = T.score_like(ctx, r3, U, missing, ref, {"full": False, "reason": None})
                d["alone_failing"] = sorted(t for t in a if t in set(ctx.truth))
            es.append(d)
        es.sort(key=lambda x: -x["time"])
        rec["entities"] = es
    rec.update({"raw": raw, "why_reason": why.get("reason"), "universe": len(U), "failing": sorted(ctx.truth),
                "secs": None})
    ed = set(ctx.edited or ())
    STASH.append({"att": att, "U": U, "plain": {t: plain.get(t) for t in U},
                  "edited": {t for t in U if t.split("::", 1)[0] in ed}})
    rec["secs"] = round(time.time() - t0, 1)
    return {"v2.6.0": rec}, {"equal": True}


def gap(row, sc, rec, st):
    """9f-2: v2.6.0's extra tests over testmon on a function-body-only row, each with one cause."""
    import pipeline as PL
    if rec.get("raw") is None or not rec.get("changed_functions") or rec.get("keys") or rec.get("module_level") \
            or rec.get("new_src") or rec.get("agent_tests"):
        return None
    sf = ((row.get(sc) or {}).get("selections") or {}).get("file")
    tm = V.jl(os.path.join(PL.BASE_WORK, sf)) if sf else None
    tme = (((row.get(sc) or {}).get("tools") or {}).get("testmon"))
    if not isinstance(tme, dict) or any(k in tme for k in ("error", "not_valid", "not_run", "skipped")) \
            or tm is None or "testmon" not in tm:
        return {"testmon_valid": False}
    plain, U, att = st["plain"], st["U"], st["att"] or {}
    tot = sum(v or 0 for v in plain.values()) or 1.0
    have = set(U) if tm["testmon"] is None else set(tm["testmon"]) | set(tm.get("testmon_always_added") or [])
    sel = set(rec["raw"])
    # both entries are scored with the edited test files' tests added (b1.score): compare the scored shares, and leave
    # those tests out of the extra set
    E = sorted(sel - have - set(st.get("edited") or ()))
    vs, ts = rec["default"].get("time_share"), tme.get("time_share")
    if vs is None or ts is None or vs <= ts:
        return {"testmon_valid": True, "more": False, "share_v26": vs, "share_testmon": ts}
    by_file = {}
    for t in U:
        by_file.setdefault(t.split("::", 1)[0], set()).add(t)
    cause = {}
    for t in E:
        a = att.get(t) or {}
        f = t.split("::", 1)[0]
        whole = by_file.get(f, set()) <= sel and 0 < len(by_file.get(f, set()) & have) < len(by_file.get(f, set()))
        if a.get("always") or (a.get("linked") and not a.get("own")):
            c = "fixture_or_session"
        elif whole:
            c = "whole_file"
        elif a.get("own"):
            c = "function_vs_line"
        else:
            c = "other"
        cause[t] = c
    tcause = {}
    for t, c in cause.items():
        tcause[c] = tcause.get(c, 0) + (plain.get(t) or 0) / tot
    return {"testmon_valid": True, "more": True, "share_v26": round(vs, 4), "share_testmon": round(ts, 4),
            "extra_tests": len(E), "cause_share": {k: round(v, 4) for k, v in tcause.items()},
            "row_cause": max(tcause, key=tcause.get) if tcause else None}


def tool_entries(row, sc):
    t = ((row.get(sc) or {}).get("tools") or {})
    out = {}
    for k in ("testmon", "namerts", "NameRTS", "ekstap", "EkstaP"):
        e = t.get(k)
        if isinstance(e, dict):
            out[k.lower()] = {x: e.get(x) for x in ("selected", "time_share", "missed", "missed_visible", "full",
                                                    "error", "not_valid") if x in e}
    return out


def audit_new_rows(row, scens, res, checks, rel, src, meta, bench, proj, b3_universe=None):
    pj = proj or row.get("repo") or "-"
    done_sc = [sc for sc in scens if (res.get(sc) or {}).get("v2.6.0") is not None]
    stash = dict(zip(done_sc, STASH[len(STASH) - len(done_sc):])) if len(STASH) >= len(done_sc) else {}
    for sc in scens:
        rec = (res.get(sc) or {}).get("v2.6.0")
        if rec is None:
            continue
        st = T.stored_v26("heldout" if bench == "heldout" else bench, proj, row["id"], sc) if bench != "heldout" \
            else _stored_heldout(proj, row["id"], sc)
        reproduced = None if st == "missing" else st == rec["raw"]
        side = os.path.join(HOUTW if bench == "heldout" else OUTW, bench, pj, re.sub(r"[^A-Za-z0-9_.-]+", "_", row["id"]) + f"_{sc}.json")
        os.makedirs(os.path.dirname(side), exist_ok=True)
        s = stash.get(sc) or {}
        att = s.get("att") or {}
        # O2 inputs per selected test: distinct changed functions and keys reached, own-body flag
        o2 = {n: [len(set(a["own"]) | set(a["linked"])), len(set(a["keys"]) | set(a["tkeys"])), bool(a["own"])]
              for n, a in att.items()}
        json.dump({"o2": o2, "att": att if MODE["m"] == "audit" else None}, open(side, "w"))
        if MODE["m"] == "heldout":
            out = {"at": now(), "machine": MACHINE, "bench": bench, "project": pj, "id": row["id"], "sc": sc,
                   "reproduced": reproduced, "stored_missing": st == "missing", "full": rec["raw"] is None,
                   "side": os.path.relpath(side, W), "secs": rec["secs"], "use": "section 13 O2 only",
                   "heldout": True}
            fn = "o2-heldout.jsonl"
        else:
            out = {"at": now(), "machine": MACHINE, "bench": bench, "project": pj, "id": row["id"], "sc": sc,
                   "reproduced": reproduced, "stored_missing": st == "missing",
                   **{k: rec.get(k) for k in ("default", "why_reason", "fallback", "recon_equal", "changed_functions",
                                             "keys", "module_level", "new_src", "agent_tests", "universe", "failing",
                                             "error", "secs")},
                   "entities": (rec.get("entities") or [])[:60], "n_entities": len(rec.get("entities") or []),
                   "tools": tool_entries(row, sc), "side": os.path.relpath(side, W)}
            try:
                out["gap"] = gap(row, sc, rec, s) if reproduced else None
            except Exception as e:  # noqa: BLE001
                out["gap"] = {"error": repr(e)[:300]}
            fn = f"rows-{bench}.jsonl"
        od = HOUTR if bench == "heldout" else OUTR
        os.makedirs(od, exist_ok=True)
        with open(os.path.join(od, fn), "a") as fh:
            fh.write(json.dumps(out, default=sorted) + "\n")
        R._log("design_audit", bench, pj, row["id"][:10], sc, "reproduced" if reproduced else
               f"NOT REPRODUCED ({'stored missing' if st == 'missing' else 'differs'})", f"{rec['secs']} s")
    STASH.clear()
    save_lines(bench, proj)
    import collections
    return collections.defaultdict(lambda: None)


def _stored_heldout(proj, rid, sc):
    import pipeline as PL
    p = os.path.join(T.RES, "heldout", "b1", proj, "rerun-v2.6.0", "rows.jsonl")
    for l in open(p):
        r = json.loads(l)
        if r["id"] == rid:
            rel = (r.get(sc) or {}).get("selections_rerun")
            rel = rel.get("file") if isinstance(rel, dict) else rel
            if not rel:
                return "missing"
            f = rel if os.path.isabs(rel) else os.path.join(PL.BASE_WORK, rel)
            if not os.path.exists(f):
                return "missing"
            v = json.load(open(f)).get("v2.6.0", "missing")
            return v if v == "missing" or v is None else sorted(v)
    return "missing"


def done(bench, proj):
    fn = "o2-heldout.jsonl" if bench == "heldout" else f"rows-{bench}.jsonl"
    p = os.path.join(HOUTR if bench == "heldout" else OUTR, fn)
    if not os.path.exists(p):
        return set()
    return {json.loads(l)["id"] for l in open(p) if l.strip()
            and (proj is None or json.loads(l)["project"] == proj or bench != "b1" and bench != "heldout")}


def install():
    R.redo = audit_redo
    R.new_rows = audit_new_rows
    R.append_row = lambda *a, **k: None
    R.done_ids = lambda bench, proj: done(bench, proj if bench in ("b1", "heldout") else None)
    R._summary = lambda *a, **k: ""


def _netns(name):
    """(2026-12-21 06:10Z) A held-out project selects inside the network namespace its rows ran in (all but networkx).
    v26_rerun._heldout_netns enters it by re-executing v26_rerun.py, which drops this script's hooks (05:07-06:03Z:
    boto3, fsspec, packaging, s3transfer and urllib3 ran Track E's plain rerun into the trace's test-output folder and
    wrote no O2 row). This script enters the namespace itself, re-executing design_audit.py; inside it HELDOUT_NETNS is
    set and v26_rerun does not re-execute."""
    import heldout_b1 as H
    if name in H.ONLINE or os.environ.get("HELDOUT_NETNS") in ("1", "2"):
        return
    ns = H.netns(name)
    if ns is H.NETNS2:
        H.netns_hosts()
    os.environ["HELDOUT_NETNS"] = "2" if ns is H.NETNS2 else "1"
    R._log(f"design_audit heldout {name}: selecting inside the network namespace (NETNS{os.environ['HELDOUT_NETNS']})")
    os.execvp(ns[0], ns + [sys.executable, os.path.abspath(__file__)] + sys.argv[1:])


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("b1", "b1b", "b3", "heldout"):
        sys.exit(__doc__)
    install()
    if a[0] == "heldout":
        _netns(a[1])
        MODE["m"] = "heldout"
        return R.rerun_b1(a[1], bench="heldout", ids=T.IDS)
    if a[0] == "b1":
        R.rerun_b1(a[1], ids=T.IDS)
    elif a[0] == "b1b":
        R.rerun_b1b(a[1] if len(a) > 1 else None, ids=T.IDS)
    else:
        R.rerun_b3(a[1] if len(a) > 1 else None, ids=T.IDS)


if __name__ == "__main__":
    main()
