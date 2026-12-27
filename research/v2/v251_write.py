"""v251_write.py: results/v25/V251_EVAL.md from v251_eval.py's records (see its docstring). Read-only.

Scoring, the same for the three versions: the plain-run universe of the pair (tests with an outcome in P's plain run,
minus tests failing or in files failing to collect at P); a selection is cut to it with whole-file entries expanded,
and universe tests the map it ran on lacks count as selected (v2.5.x: the map both commits selected on; v2.3.2: the
stored map); tests of edited test files are added (scenario F). v2.3.2's selection is rescore_v232's v232w record."""
from __future__ import annotations

import collections
import glob
import json
import os
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402
import rescore_v232 as RS  # noqa: E402
from v251_eval import NEW, OLD, OUT, PROJECTS, RES  # noqa: E402

LABEL = {NEW: "v2.5.1 (6de5486)", OLD: "v2.5 (91cdb64)", "v232w": "v2.3.2"}

# Names checked by hand (2026-12-01) where the trace above records none: the trace lists a test file's helper links only
# when the file's own names match no changed value, so a test file that names the class itself and gets the attribute
# name from a helper shows no link. Sources: the v2.5/v2.5.1 records, both maps, DATASETTE_V25.md Q2/Q4, the pair's commit.
HAND = {
    "after1": [
        "- **e1a4e03635 S (92 tests):** the testimports and clsnames rules. `tests/conftest.py` imports `Event` from "
        "`datasette.events` and subclasses it (`class OneEvent(Event)`); the changed values are the `Event` subclasses' "
        "`__init__` and `__dataclass_fields__`. `Event` is imported, not bound by conftest, so v2.5.1 keeps it; its record "
        "links `tests/conftest.py`: `Event` for 33 test files (DATASETTE_V25.md Q4).",
        "- **d334539a1e (223 tests):** 220 through `tests/conftest.py`: `from datasette.plugins import pm` and `pm.register(...)`, "
        "a real use of the package; 3 from a map difference (DATASETTE_V25.md Q4).",
        "- **df4c0fde0f and e429bd2efa (1 test each, `tests/test_html.py::test_sql_time_limit`):** a recording difference, no "
        "helper name. In the stored map (v2.3.2's) the test's recording failed (`ok` false, 55 functions); in the v2.5 redo "
        "map it records 246 and 224 functions, including the changed one (`datasette/utils/asgi.py:113`, "
        "`datasette/views/database.py:707`).",
        "- **a8e13cc489 (1 test):** unrecorded in the v2.5 redo map, so always selected (DATASETTE_V25.md Q2).",
    ],
    "after3": [
        "- **pygments, all 10 items:** the changed values are lexer classes' `tokens` (e.g. `MatlabLexer.tokens`, "
        "`CLexer.tokens`). The dropped tests run or name the lexer class, and the attribute name `tokens` came only from "
        "`tests/conftest.py`, where it is conftest's own parameter and local variable (`_prettyprint_tokens(cls, tokens)`, "
        "`tokens = list(lexer.get_tokens(...))`). None of the dropped test files names `tokens` itself (checked at the "
        "pair's commit for `test_markup.py`). v2.5.1 no longer counts it. Where the trace did record a link, it is the same: "
        "`tests/conftest.py`: tokens.",
    ],
}
PART1 = {"pydata__xarray-4758": "xarray/tests/test_missing.py",
         "pydata__xarray-4911": "xarray/tests/test_duck_array_ops.py::test_docs"}
_MT: dict = {}


def _map_info(path):
    """(tests in the map, tests always selected in it: their own record or a linked fixture record says always)."""
    if path not in _MT:
        cache = os.path.join(PL.BASE_WORK, "diag-v251", "maptests", path.replace("/", "_") + ".v2.json")
        try:
            t, a = json.load(open(cache))
            _MT[path] = (set(t), set(a))
        except (OSError, ValueError):
            m = PL.jload(path) or {}
            fa = {k for k, x in (m.get("__fixtures__") or {}).items() if x.get("always")}
            tests = {k for k in m if not k.startswith("__")}
            al = {k for k in tests if m[k].get("always") or set(m[k].get("fx", ())) & fa}
            _MT[path] = (tests, al)
            os.makedirs(os.path.dirname(cache), exist_ok=True)
            json.dump([sorted(tests), sorted(al)], open(cache, "w"))
    return _MT[path]


def _map_tests(path):
    return _map_info(path)[0]


def _set(raw, U, missing):
    if raw is None:
        return set(U), True
    return set(PL.within(set(raw), U)) | missing, False


def _items_b1(name):
    b1.use(name)
    for r in sorted((r for r in b1.rows(name, any_version=True).values() if r.get("status") == "ok"),
                    key=lambda r: r.get("rank", 0)):
        c12 = r["id"][:12]
        recs = {t: PL.jload(os.path.join(PL.WORK, "rescore", t, f"{c12}.json")) for t in (NEW, OLD, "v232w")}
        if not recs[NEW] or not recs[OLD]:
            continue
        d = os.path.join(PL.WORK, "b1", c12)
        base = PL.jload(os.path.join(d, "base_outcomes.json"))
        stored_map = os.path.join(d, "covmap.json")
        U, _ = b1.universe_at(PL.jload(stored_map), base, PL.failing(base), "plain")
        U = set(U)
        used = os.path.join(PL.BASE_WORK, recs[NEW]["map_path"])
        for sc in ("S", "F"):
            if sc not in recs[NEW] or sc not in recs[OLD]:
                continue
            yield ("b1", name, r, sc, recs, U, base, used, stored_map, (r[sc].get("failing") or []))


def _items_b1b():
    import swe_probe as P
    B = RS._b1b()
    for i, r in sorted(B.rows().items()):
        if r.get("status") != "ok" or "tools" not in (r.get("R") or {}):
            continue
        recs = {t: PL.jload(os.path.join(P.WORK, "rescore", t, f"{i}.json")) for t in (NEW, OLD, "v232w")}
        if not recs[NEW] or not recs[OLD]:
            continue
        d = os.path.join(PL.BASE_WORK, f"b1b-{r['repo']}", "b1b", i)
        base = PL.jload(os.path.join(d, "base_outcomes.json"))
        mp = os.path.join(d, "covmap.json")
        cov = PL.jload(mp)
        U, _ = b1.universe_at(cov, base, PL.failing(base), "plain")
        yield ("b1b", r["repo"], r, "R", recs, set(U), base, mp, mp, (r["R"].get("failing") or []))


def _eval(it):
    kind, proj, r, sc, recs, U, base, used, stored_map, failing = it
    plain = {k: tt for k, (ok_, tt) in base.items()}
    truth = sorted(set(failing) & U)
    A, Bn, V = recs[OLD].get(sc) or {}, recs[NEW].get(sc) or {}, (recs["v232w"] or {}).get(sc)
    x = {"kind": kind, "proj": proj, "id": r["id"], "sc": sc, "n": len(U), "map": recs[NEW].get("map", "stored")}
    if "error" in A or "error" in Bn or recs[NEW].get("error") or recs[OLD].get("error"):
        x["error"] = (A.get("error") or Bn.get("error") or recs[NEW].get("error") or recs[OLD].get("error"))[:200]
        return x
    ed = Bn.get("edited_test_files") or []
    miss_used = U - _map_tests(used)
    sets = {}
    sets[NEW], fullN = _set(Bn.get("raw"), U, miss_used)
    sets[OLD], fullO = _set(A.get("raw"), U, miss_used)
    if V and "error" not in V:
        raw232 = None if V.get("sel") is None else set(V.get("ids") or []) | set(V.get("whole") or [])
        sets["v232w"], full2 = _set(raw232, U, U - _map_tests(stored_map))
    sc_ = b1.score(sets, {}, U, plain, set(truth), {}, ed)
    rawN, rawO = Bn.get("raw"), A.get("raw")
    if rawN == rawO:
        rel = "equal"
    elif rawO is None:
        rel = "subset"   # v2.5 ran the full suite
    elif rawN is None:
        rel = "NOT subset (v2.5.1 runs the full suite)"
    else:
        rel = "subset" if set(rawN) <= set(rawO) else "NOT subset"
    edset = {n for n in U if n.split("::", 1)[0] in set(ed)}
    eff = {t: sets[t] | edset for t in sets}
    x.update(rel=rel, raw_new=None if rawN is None else len(rawN), raw_old=None if rawO is None else len(rawO),
             only_new=sorted(set(rawN or []) - set(rawO or []))[:10] if rawN is not None and rawO is not None else [],
             dropped=sorted(set(rawO or []) - set(rawN or []))[:2000] if rawN is not None and rawO is not None else [],
             lost_old=sorted(set(truth) & eff[OLD] - eff[NEW]),
             lost_232=sorted(set(truth) & eff["v232w"] - eff[NEW]) if "v232w" in eff else None,
             missed_new=sorted(set(truth) - eff[NEW]),
             full={t: (len(eff[t]) == len(U)) for t in eff},
             pct={t: round(100 * sc_[t]["selected"] / max(1, len(U)), 2) for t in sc_},
             time={t: round(100 * sc_[t]["time_share"], 2) for t in sc_},
             links_new=Bn.get("links") or {}, links_old=A.get("links") or {}, keys=Bn.get("keys") or [],
             reason_new=Bn.get("reason"), reason_old=A.get("reason"),
             extra_232=sorted(eff[NEW] - eff["v232w"]) if "v232w" in eff else None)
    if x["extra_232"]:
        tests_used, always_used = _map_info(used)
        x["extra_kinds"] = dict(collections.Counter(
            "not in the map it selected on" if t not in tests_used else
            ("always selected in that map" if t in always_used else "other") for t in x["extra_232"]))
    return x


def _med(xs):
    xs = [v for v in xs if v is not None]
    return round(statistics.median(xs), 1) if xs else None


def _mean(xs):
    xs = [v for v in xs if v is not None]
    return round(statistics.mean(xs), 1) if xs else None


def _names_for(x, files, which="links_old"):
    """Helper files and names that linked these test files (from the record that selected them)."""
    out = collections.Counter()
    for f in files:
        for g, names in (x.get(which) or {}).get(f, []):
            out[(g, ", ".join(names[:4]))] += 1
    return out


def write():
    t0 = time.time()
    ds = []
    for p in PROJECTS:
        ds += [_eval(it) for it in _items_b1(p)]
    ds += [_eval(it) for it in _items_b1b()]
    json.dump(ds, open(os.path.join(PL.BASE_WORK, "diag-v251", "items.json"), "w"))
    ok = [d for d in ds if "error" not in d]
    L = ["# v2.5.1 (6de5486) against v2.5 (91cdb64) and v2.3.2: selection only", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/v251_eval.py write` "
         "(`v251_write.py`). v2.5.1 makes one change in `src/dc_engine/impact.py`: the names an imported test-side file "
         "binds itself (a `def`, a class, an assignment, a parameter) no longer count as reads of the package "
         "(`PROVISO_OFF=helpernames` restores 2.5). Both commits selected on the same map, each from its own checkout and "
         "its own tree and cache: a B1 pair's v2.5 redo map where the ValueRTS-only redo has a row for it, else its "
         "stored map; a B1b instance's stored map. v2.3.2: its offline selection on the stored map (rescore_v232, "
         "whole-file entries kept). Scoring, the same for all three: the plain-run universe; whole-file entries "
         "expanded; universe tests the map lacks count as selected; tests of edited test files added (F).", ""]
    errs = [d for d in ds if "error" in d]
    L += [f"Items scored: {len(ok)} ({sum(d['kind'] == 'b1' for d in ok)} B1 pair-scenarios, "
          f"{sum(d['kind'] == 'b1b' for d in ok)} B1b instances); errors: {len(errs)}.", ""]
    for d in errs:
        L.append(f"- error: {d['kind']} {d['proj']} {d['id'][:12]} {d['sc']}: {d['error']}")
    if errs:
        L.append("")
    verdict = {}
    # ---------------------------------------------------------------------------------------- 1. datasette
    dd = [d for d in ok if d["proj"] == "datasette"]
    L += ["## 1. datasette, all pairs", "",
          "| Scenario | Version | Median % tests | Mean % tests | Median % time | Mean % time | Full suite |", "|---|---|---|---|---|---|---|"]
    for sc in ("S", "F"):
        x = [d for d in dd if d["sc"] == sc]
        for t in ("v232w", OLD, NEW):
            L.append(f"| {sc} | {LABEL[t]} | {_med([d['pct'].get(t) for d in x])} | {_mean([d['pct'].get(t) for d in x])} | "
                     f"{_med([d['time'].get(t) for d in x])} | {_mean([d['time'].get(t) for d in x])} | "
                     f"{sum(bool(d['full'].get(t)) for d in x)} of {len(x)} |")
    L.append("")
    more = [d for d in dd if d.get("extra_232")]
    L += [f"Pair-scenarios where v2.5.1 still selects tests v2.3.2 does not: {len(more)} of {len(dd)}.", "",
          "| Pair | Sc | v2.3.2 % tests | v2.5 | v2.5.1 | Tests beyond v2.3.2 | Name behind them (test-side file: names, test files linked) | Changed values |",
          "|---|---|---|---|---|---|---|---|"]
    for d in sorted(more, key=lambda d: (d["id"], d["sc"])):
        files = sorted({n.split("::", 1)[0] for n in d["extra_232"]})
        nm = _names_for(d, files, "links_new")
        kinds = {k: v for k, v in (d.get("extra_kinds") or {}).items() if k != "other"}
        why = "; ".join([f"`{g}`: {n} ({k} test files)" for (g, n), k in nm.most_common(3)]
                        + [f"{k}: {v}" for k, v in kinds.items()]) or \
            "no test-side helper link: the test files' own names, or recorded code"
        L.append(f"| {d['id'][:10]} | {d['sc']} | {d['pct'].get('v232w')} | {d['pct'][OLD]} | {d['pct'][NEW]} | {len(d['extra_232'])} | "
                 f"{why} | {', '.join('`' + k + '`' for k in d['keys'][:4])}{' ...' if len(d['keys']) > 4 else ''} |")
    L.append("")
    L += ["The name behind each, checked by hand:", ""] + HAND["after1"] + [""]
    # ---------------------------------------------------------------------------------------- 2. xarray
    L += ["## 2. The two xarray cases (B1b)", "",
          "Universe here: the map universe, as in gaps_eval (its 14 tests of test_missing.py).", "",
          "| Instance | Target | v2.5 | v2.5.1 | Check |", "|---|---|---|---|---|"]
    import swe_probe as P
    B = RS._b1b()
    rows = B.rows()
    ok2 = True
    for i, want in PART1.items():
        r = rows.get(i)
        recs = {t: PL.jload(os.path.join(P.WORK, "rescore", t, f"{i}.json")) or {} for t in (OLD, NEW)}
        if not r or not recs[NEW].get("R"):
            L.append(f"| {i} | `{want}` | | | not run |")
            ok2 = False
            continue
        Um, _ = RS._universe(os.path.join(PL.BASE_WORK, f"b1b-{r['repo']}", "b1b", i))
        target = [want] if "::" in want else sorted(n for n in Um if n.split("::", 1)[0] == want)
        cells = []
        for t in (OLD, NEW):
            raw = recs[t]["R"].get("raw")
            s = set(Um) if raw is None else set(PL.within(set(raw), set(Um)))
            cells.append(len(set(target) & s))
        good = cells[1] == len(target)
        ok2 &= good
        L.append(f"| {i} | `{want}` ({len(target)} tests) | {cells[0]} of {len(target)} | {cells[1]} of {len(target)} | "
                 f"{'ok' if good else 'FAILED'} |")
    L.append("")
    verdict["2"] = ok2
    # ---------------------------------------------------------------------------------------- 3. subset, losses
    notsub = [d for d in ok if d["rel"].startswith("NOT")]
    lost_old = [d for d in ok if d["lost_old"]]
    lost_232 = [d for d in ok if d.get("lost_232")]
    n232 = sum(1 for d in ok if d.get("lost_232") is not None)
    L += ["## 3. Every item: v2.5.1 against v2.5", "",
          f"**Items where v2.5.1's selection is not equal to or a subset of v2.5's: {len(notsub)}.**",
          f"**Failing tests lost against v2.5: {sum(len(d['lost_old']) for d in lost_old)}.**",
          f"**Failing tests lost against v2.3.2 ({n232} items with a v2.3.2 selection): "
          f"{sum(len(d['lost_232']) for d in lost_232)}.**", ""]
    for d in notsub:
        L.append(f"- NOT A SUBSET {d['kind']} {d['proj']} {d['id'][:12]} {d['sc']}: {d['rel']}; only in v2.5.1: "
                 + ", ".join(f"`{t}`" for t in d["only_new"][:5]))
    for d, which in [(d, "v2.5") for d in lost_old] + [(d, "v2.3.2") for d in lost_232]:
        tests = d["lost_old"] if which == "v2.5" else d["lost_232"]
        nm = _names_for(d, sorted({t.split("::", 1)[0] for t in tests}))
        L.append(f"- BLOCKER (lost against {which}) {d['kind']} {d['proj']} {d['id'][:12]} {d['sc']}: "
                 + ", ".join(f"`{t}`" for t in tests[:5]) + "; helper file and name: "
                 + ("; ".join(f"`{g}`: {n}" for (g, n), _ in nm.most_common(3)) or "none recorded"))
    if notsub or lost_old or lost_232:
        L.append("")
    verdict["3"] = not notsub and not lost_old and not lost_232
    L += ["| Set | Project | Items | Equal | Subset (smaller) | Not a subset | Errors | Selection on | Median tests dropped (raw) | Max |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    by = collections.defaultdict(list)
    for d in ds:
        by[(d["kind"], d["proj"] if d["kind"] == "b1" else "all repositories")].append(d)
    identical, setinfo = {}, {}
    for (k, p), xs in sorted(by.items()):
        o = [d for d in xs if "error" not in d]
        eq = sum(d["rel"] == "equal" for d in o)
        sub = sum(d["rel"] == "subset" for d in o)
        drops = [len(d["dropped"]) for d in o if d["rel"] == "subset"] or [0]
        maps = collections.Counter(d["map"] for d in o)
        identical[(k, p)] = eq == len(xs)
        setinfo[f"{k} {p}"] = {"identical": eq == len(xs), "items": len(xs), "equal": eq, "subset": sub,
                               "maps": dict(maps), "on_stored_map": sorted({d["id"] for d in o if d["map"] == "stored"})}
        L.append(f"| {k} | {p} | {len(xs)} | {eq} | {sub} | {sum(d['rel'].startswith('NOT') for d in o)} | {len(xs) - len(o)} | "
                 f"{', '.join(f'{m} {n}' for m, n in sorted(maps.items()))} | {statistics.median(drops)} | {max(drops)} |")
    L.append("")
    sub_items = [d for d in ok if d["rel"] == "subset"]
    if sub_items:
        L += ["Items where v2.5.1 selects fewer (the helper names behind the dropped tests, from v2.5's record):", ""]
        for d in sorted(sub_items, key=lambda d: (d["kind"], d["proj"], d["id"], d["sc"])):
            nm = _names_for(d, sorted({t.split("::", 1)[0] for t in d["dropped"]}))
            L.append(f"- {d['kind']} {d['proj']} {d['id'][:12]} {d['sc']}: {d['raw_old']} -> {d['raw_new']} raw "
                     f"({d['pct'][OLD]}% -> {d['pct'][NEW]}% of tests); "
                     + ("; ".join(f"`{g}`: {n} ({c} test files)" for (g, n), c in nm.most_common(3)) or "no helper link recorded"))
        L.append("")
        L += ["Checked by hand:", ""] + HAND["after3"] + [""]
    # ---------------------------------------------------------------------------------------- 4. medians
    L += ["## 4. The paper's medians, per project, on the same universe", "",
          "% tests / % time, median over the project's items; full suite: items that select every test.", "",
          "| Set | Project | Sc | Items | v2.3.2 | v2.5 (91cdb64) | v2.5.1 (6de5486) | Full suite v2.3.2 / v2.5 / v2.5.1 |",
          "|---|---|---|---|---|---|---|---|"]
    by4 = collections.defaultdict(list)
    for d in ok:
        by4[(d["kind"], d["proj"], d["sc"])].append(d)
    for (k, p, sc), xs in sorted(by4.items(), key=lambda kv: (kv[0][0], PROJECTS.index(kv[0][1]) if kv[0][1] in PROJECTS else 99, kv[0][1], kv[0][2])):
        cell = lambda t: f"{_med([d['pct'].get(t) for d in xs])} / {_med([d['time'].get(t) for d in xs])}"
        L.append(f"| {k} | {p} | {sc} | {len(xs)} | {cell('v232w')} | {cell(OLD)} | {cell(NEW)} | "
                 f"{sum(bool(d['full'].get('v232w')) for d in xs)} / {sum(bool(d['full'][OLD]) for d in xs)} / "
                 f"{sum(bool(d['full'][NEW]) for d in xs)} |")
    L.append("")
    nov232 = sum(1 for d in ok if "v232w" not in d["pct"])
    if nov232:
        L += [f"({nov232} items have no v2.3.2 offline selection yet; their v2.3.2 cell leaves them out.)", ""]
    # ---------------------------------------------------------------------------------------- 5. no change
    L += ["## 5. No-change check at 6de5486", "",
          "One pair per B1 project, at its parent: a comment appended to one package module the snapshot imports; the "
          "import-time values the tool reports must be 0 (gaps_eval.py nochange).", "",
          "| Project | Pair | Edited module | Values reported |", "|---|---|---|---|"]
    vals = 0
    nc_all = True
    for p in PROJECTS:
        b1.use(p)
        res = PL.jload(os.path.join(PL.WORK, "gaps", f"nochange-{NEW}.json"))
        if not res or res.get("error"):
            nc_all = False
            L.append(f"| {p} | | | {'not run' if not res else 'error: ' + res['error']} |")
            continue
        a = res.get("a", {})
        vals += a.get("values") or 0
        L.append(f"| {p} | {res['pair'][:10]} | `{a.get('edited')}` | {a.get('values')}"
                 + (f" ({', '.join('`' + k + '`' for k in a.get('keys', [])[:4])})" if a.get("values") else "") + " |")
    L += ["", f"Values reported: {vals}" + (" (must be 0)" if vals else "") + ".", ""]
    verdict["5"] = nc_all and vals == 0
    verdict["1"] = bool(dd) and not any(d.get("lost_old") or d.get("lost_232") for d in dd)
    verdict["4"] = True   # judged by reading the table; recorded below
    # ---------------------------------------------------------------------------------------- summary
    L += ["## Identical at 2.5.1", "",
          "Sets whose every item has the same raw selection at v2.5.1 as at v2.5:", "",
          ", ".join(f"{k} {p}" for (k, p), v in sorted(identical.items()) if v) or "none", "",
          "Sets with a difference: " + (", ".join(f"{k} {p}" for (k, p), v in sorted(identical.items()) if not v) or "none") + ".", ""]
    head = L[:4]
    summ = ["## Verdict", "",
            f"- 1 (datasette): {'no failing test lost' if verdict['1'] else 'see section 1'}; table in section 1.",
            f"- 2 (xarray-4758, xarray-4911): {'ok' if verdict['2'] else 'NOT ok'}.",
            f"- 3 (equal or subset; failing tests lost against v2.5 and v2.3.2): {'clean' if verdict['3'] else 'NOT clean'}.",
            "- 4 (per-project medians): the table in section 4.",
            f"- 5 (no-change values): {'0' if verdict['5'] else 'NOT clean'}.", ""]
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(head + summ + L[4:]) + "\n")
    # sidecar for vo_report.py: which sets are identical at 2.5.1, on which maps (items on a stored map are rechecked
    # on their v2.5 redo map once it exists)
    json.dump({"written": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "new": "6de5486", "old": "91cdb64",
               "sets": setinfo}, open(os.path.join(os.path.dirname(OUT), "identical-2.5.1.json"), "w"), indent=1)
    print("\n".join(summ))
    print(f"written {OUT} in {round(time.time() - t0)} s; items {len(ds)}")
