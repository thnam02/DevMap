"""Design audit report, first part (PLAN.md section 9, 9a, 9f; user 2026-12-21: "Part B, 9f-1 and the candidates
first"; ~05:55Z: "from the rows that are in, with the pending projects marked").

Reads only the audit's own rows: results/design_audit/rows-{b1,b1b,b3}.jsonl (PC) and
results/cloud/design_audit/<unit>/rows-*.jsonl (cloud; a unit counts only when its job record results/cloud/jobs/da-<unit>.json
has exit 0; smoke units are skipped). Held-out is never read: no held-out file is opened, and any row whose bench is not
b1, b1b or b3, or that is marked heldout, stops the script (PLAN 9a; held-out O2 rows live in results/ordering_heldout).

A project with any audit unit not finished is pending: none of its rows is used, and it is listed as pending.
Rows: one per (bench, project, id, scenario); the counted rows are the trace's (results/trace10/rows-<bench>.jsonl).
9a: a row whose traced selection does not equal Track E's stored v2.6.0 selection (or has none stored) is listed and
left out. Scoring: missed_visible is the main rule, the original beside it.

Output: results/audit/DESIGN_AUDIT.md, results/audit/design_audit.json, results/audit/DESIGN_AUDIT_9f1_rows.md.
Exploratory, reporting only: nothing about the tool is chosen or changed because of it.
"""
import collections
import glob
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
OUT = os.path.join(RES, "audit")
BENCHES = ("b1", "b1b", "b3")
SCEN = [("b1", "S", "B1 S (development)"), ("b1", "F", "B1 F"), ("b1b", "R", "B1b R"), ("b3", "A", "B3 A (agent patches)")]
FIRST = [("b1", "datasette"), ("b1", "sqlglot"), ("b1", "loguru")] + \
    [(b, p) for p in ("pylint-dev__pylint", "pytest-dev__pytest", "pallets__flask") for b in ("b1b", "b3")]
BAR_SAVE = 0.03


def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def strip_num(s):
    return re.sub(r"\d+(\.\d+)?", "N", s or "")


def load():
    files, pending_units = [], []
    for b in BENCHES:
        p = os.path.join(RES, "design_audit", f"rows-{b}.jsonl")
        if os.path.exists(p):
            files.append(("pc", p))
    for d in sorted(glob.glob(os.path.join(RES, "cloud", "design_audit", "*"))):
        u = os.path.basename(d)
        if u.startswith("smoke"):
            continue
        j = os.path.join(RES, "cloud", "jobs", f"da-{u}.json")
        ok = os.path.exists(j) and json.load(open(j)).get("exit") == 0
        fs = glob.glob(os.path.join(d, "rows-*.jsonl"))
        if ok:
            files += [("cloud:" + u, f) for f in fs]
        else:
            pending_units.append(u)
    for _, f in files:
        assert "heldout" not in f, f
    rows = {}
    for src, f in files:
        for r in jl(f):
            assert r["bench"] in BENCHES and not r.get("heldout"), ("held-out row refused", f, r.get("id"))
            rows[(r["bench"], r["project"], r["id"], r["sc"])] = r
    pend = set()
    for u in pending_units:
        b, rest = u.split("-", 1)
        pend.add((b, re.sub(r"-c\d+$", "", rest)))
    return rows, pend, pending_units, [f for _, f in files]


def counted():
    c = {}
    for b in BENCHES:
        for r in jl(os.path.join(RES, "trace10", f"rows-{b}.jsonl")):
            p = r.get("project") or r.get("repo")
            c[(b, p, r["id"], r["sc"])] = r
    return c


W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")


def side_path(r):
    """The row's side file on this PC: PC rows under W/design_audit, cloud rows pulled to W/design_audit_cloud/<unit>."""
    s = r.get("side") or ""
    m = re.search(r"design_audit/([^/]+)/work/(.+)$", s)
    if m:
        return os.path.join(W, "design_audit_cloud", m.group(1), m.group(2))
    return os.path.join(W, s)


_ENT: dict = {}


def row_entities(r):
    """Every entity the row changed (from the side file's per-test attribution, as design_audit.entities builds it), or
    None when the side file is missing."""
    p = side_path(r)
    if p not in _ENT:
        try:
            att = json.load(open(p)).get("att") or {}
            _ENT[p] = {("f:" + x) for a in att.values() for x in a["own"] + a["linked"]} | \
                {("k:" + x) for a in att.values() for x in a["keys"] + a["tkeys"]}
        except (OSError, ValueError):
            _ENT[p] = None
    return _ENT[p]


def mv(e):
    return set((e or {}).get("missed_visible") or [])


def mo(e):
    return set((e or {}).get("missed") or [])


def share(e):
    return (e or {}).get("time_share")


def main():
    rows, pend, pending_units, files = load()
    cnt = counted()
    used = {k: r for k, r in rows.items() if (k[0], k[1]) not in pend and k in cnt}
    ok = {k: r for k, r in used.items() if r.get("reproduced") is True and not r.get("error")}
    notrep = sorted((k for k, r in used.items() if r.get("reproduced") is False), key=str)
    nostored = sorted((k for k, r in used.items() if r.get("reproduced") is None), key=str)
    extra = sorted(k for k in rows if k not in cnt)
    projects = sorted({(k[0], k[1]) for k in cnt})
    cov = []
    for b, p in projects:
        n = sum(1 for k in cnt if k[:2] == (b, p))
        a = sum(1 for k in rows if k[:2] == (b, p))
        cov.append({"bench": b, "project": p, "counted": n, "audited": a,
                    "reproduced": sum(1 for k in ok if k[:2] == (b, p)),
                    "status": "pending (audit unit running)" if (b, p) in pend else
                    ("no row audited" if a == 0 else ("complete" if sum(1 for k in rows if k[:2] == (b, p) and k in cnt) == n
                     else f"{n - sum(1 for k in rows if k[:2] == (b, p) and k in cnt)} rows not audited"))
                    + (f"; {sum(1 for k in rows if k[:2] == (b, p) and k not in cnt)} audited row(s) outside the counted set, not used"
                       if any(k[:2] == (b, p) and k not in cnt for k in rows) else "")})
    N = {(b, sc): sum(1 for k in ok if k[0] == b and k[3] == sc) for b, sc, _ in SCEN}

    # ---------------------------------------------------------------- Part B: full-suite selections
    partb = []
    for k, r in sorted(ok.items(), key=lambda x: str(x[0])):
        fb = r.get("fallback")
        if not fb:
            continue
        wo = fb.get("without")
        d = {"bench": k[0], "project": k[1], "id": k[2], "sc": k[3], "reason": fb.get("reason"),
             "reason_kind": fb.get("kind") or "no switch", "reason_text": strip_num(fb.get("reason")),
             "figure": fb.get("figure"), "v260": r["default"], "testmon": (r.get("tools") or {}).get("testmon"),
             "namerts": (r.get("tools") or {}).get("namerts"), "failing": len(r.get("failing") or [])}
        if fb.get("config"):
            d["config"] = [{"file": c.get("file"), "pytest_section_changed": c.get("pytest_section_changed")}
                           for c in fb["config"]]
        if isinstance(wo, dict):
            d["without"] = {"full": wo.get("full"), "reason": wo.get("reason"), "entry": wo.get("entry")}
        else:
            d["without"] = wo
        sh = (fb.get("figure") or {}).get("share") if fb.get("kind") == "shortcut" else None
        if sh is not None and 0.90 <= sh <= 0.99 and isinstance(wo, dict):
            d["explicit_share"] = share(wo.get("entry"))
        partb.append(d)

    # ---------------------------------------------------------------- 9f-1: hub keys
    def order_key(k):
        bp = (k[0], k[1])
        return (FIRST.index(bp) if bp in FIRST else len(FIRST), k[0], k[1], k[2], k[3])
    hub = []
    over1 = 0
    for k in sorted(ok, key=order_key):
        r = ok[k]
        if r.get("fallback") or (share(r["default"]) or 0) < 0.50:
            continue
        es = r.get("entities") or []
        if any((e.get("share") or 0) > 1 for e in es):
            over1 += 1
        top = []
        for e in es[:5]:
            t = {"entity": e["entity"], "tests": e["tests"], "time_s": e["time"], "alone": e["alone"]}
            if e.get("alone") and isinstance(e.get("without"), dict):
                t["alone_saving"] = round(share(r["default"]) - share(e["without"]), 4)
                t["alone_missed_visible"] = sorted(mv(e["without"]) - mv(r["default"]))
            else:
                t["alone_saving"] = 0.0
            top.append(t)
        hub.append({"bench": k[0], "project": k[1], "id": k[2], "sc": k[3], "time_share": share(r["default"]),
                    "n_entities": r.get("n_entities"), "top5": top})

    # ---------------------------------------------------------------- 9f-3: counterfactuals and the bar
    def evaluate(name, kind, effect):
        """effect(k, r) -> None (does not apply) | (saving, lost_visible set, lost_original set, complete_lost bool) |
        'unknown'"""
        per = {}
        unknown = 0
        applies = 0
        for b, sc, _ in SCEN:
            tot, lv, lo, cl = 0.0, 0, 0, 0
            for k, r in ok.items():
                if k[0] != b or k[3] != sc:
                    continue
                x = effect(k, r)
                if x is None:
                    continue
                if x == "unknown":
                    unknown += 1
                    continue
                applies += 1
                s, a, o, c = x
                tot += s
                lv += len(a)
                lo += len(o)
                cl += int(c)
            n = N[(b, sc)]
            per[f"{b}:{sc}"] = {"rows": n, "mean_saving": round(tot / n, 4) if n else None, "lost_visible": lv,
                                "lost_original": lo, "complete_lost": cl}
        lost = sum(v["lost_visible"] for v in per.values())
        best = max((per[x]["mean_saving"] or 0) for x in ("b1:S", "b3:A"))
        return {"candidate": name, "kind": kind, "rows_applied": applies, "rows_not_checked": unknown, "per": per,
                "passes": lost == 0 and best >= BAR_SAVE,
                "why": ("loses %d failing test(s) (visible rule)" % lost if lost else "") +
                       ("" if best >= BAR_SAVE else ("; " if lost else "") + "saves %.1f points at most on B1 S / B3 A (bar 3)" % (100 * best))}

    def case_effect(r, base, new):
        failing = r.get("failing") or []
        lost_v = mv(new) - mv(base)
        lost_o = mo(new) - mo(base)
        complete_lost = bool(failing) and not mv(base) and bool(mv(new))
        return (share(base) - share(new), lost_v, lost_o, complete_lost)

    cands = []
    for kind in ("shortcut", "names_cap", "config", "data", "syntax"):
        def eff(k, r, kind=kind):
            fb = r.get("fallback") or {}
            if fb.get("kind") != kind:
                return None
            wo = fb.get("without")
            if not isinstance(wo, dict) or not isinstance(wo.get("entry"), dict):
                return "unknown"
            return case_effect(r, r["default"], wo["entry"])
        fired = sum(1 for r in ok.values() if (r.get("fallback") or {}).get("kind") == kind)
        c = evaluate(f"fallback off: {kind}", "fallback", eff)
        c["fired"] = fired
        cands.append(c)
    ents = []
    for h in hub:
        for t in h["top5"]:
            if t["entity"] not in ents:
                ents.append(t["entity"])
    for ent in ents:
        def eff(k, r, ent=ent):
            if r.get("fallback"):
                return None
            es = {e["entity"]: e for e in (r.get("entities") or [])}
            e = es.get(ent)
            if e is None:
                if (r.get("n_entities") or 0) <= len(es):
                    return None
                re_ = row_entities(r)
                return "unknown" if re_ is None or ent in re_ else None
            if not e.get("alone"):
                return (0.0, set(), set(), False)
            if not isinstance(e.get("without"), dict):
                return "unknown"
            return case_effect(r, r["default"], e["without"])
        cands.append(evaluate(f"drop {ent}", "hub", eff))

    passing = [c for c in cands if c["passes"]]
    js = {"label": "Exploratory design audit (PLAN.md section 9, 9a, 9f); first part: Part B, 9f-1, 9f-3",
          "heldout": "no held-out row is read, computed or shown (PLAN 9a)", "files": [os.path.relpath(f, HERE) for f in files],
          "pending_projects": sorted("%s %s" % p for p in pend), "pending_units": pending_units,
          "coverage": cov, "rows_used": N, "trace_check": {"equal": len(ok), "not_equal": [list(k) for k in notrep],
                                                          "no_stored_selection": [list(k) for k in nostored]},
          "rows_not_counted": [list(k) for k in extra], "part_b": partb, "f1_hub": hub, "f1_rows_entity_share_over_1": over1,
          "candidates": cands, "passing": [c["candidate"] for c in passing]}
    js["rows_used"] = {f"{b}:{sc}": n for (b, sc), n in N.items()}
    os.makedirs(OUT, exist_ok=True)
    json.dump(js, open(os.path.join(OUT, "design_audit.json"), "w"), indent=1, default=sorted)
    write_md(js, cov, N, partb, hub, cands, passing, notrep, pend, over1, nostored, extra)


def pct(x):
    return "—" if x is None else "%.1f" % (100 * x)


def tool_cell(e):
    if not isinstance(e, dict):
        return "—"
    if any(k in e for k in ("error", "not_valid")):
        return "invalid"
    return "%s / %s / %d (%d)" % (e.get("selected"), pct(e.get("time_share")), len(e.get("missed_visible") or []),
                                  len(e.get("missed") or []))


def write_md(js, cov, N, partb, hub, cands, passing, notrep, pend, over1, nostored, extra):
    L = []
    a = L.append
    a("# Design audit of ValueRTS v2.6.0: Part B, 9f-1 and the candidate rules (9f-3)")
    a("")
    a("Exploratory, reporting only (PLAN.md section 9, amendments 9a and 9f): nothing about the tool is chosen or changed "
      "because of it; src/ at proviso-v2.6.0 is unchanged. Generated by `research/v2/design_audit_report.py`.")
    a("")
    a("**Held-out: no held-out row is read, computed or shown here** (PLAN 9a); the held-out trace rows used by section "
      "13's ordering are kept apart in `results/ordering_heldout/`, marked heldout, and this script stops on any row "
      "marked heldout or from another benchmark.")
    a("")
    a("**Scoring: missed_visible is the main rule** (failing tests missed under the visible rule); the original rule is "
      "given beside it in brackets.")
    a("")
    if pend:
        a("**Status: partial.** Pending projects (their audit units still run; none of their rows is used): "
          + ", ".join(sorted("%s %s" % p for p in pend)) + ". Every number below may move when they finish.")
    else:
        a("**Status: complete** for Part B, 9f-1 and 9f-3: every counted row of B1, B1b and B3 was audited.")
    a("")
    a("## Rows")
    a("")
    a("| Bench | Project | Counted rows | Audited | Equal to Track E (9a) | Status |")
    a("|---|---|---|---|---|---|")
    for c in cov:
        a(f"| {c['bench']} | {c['project']} | {c['counted']} | {c['audited']} | {c['reproduced']} | {c['status']} |")
    a("")
    a("Rows used per benchmark: " + ", ".join(f"{lbl} {N[(b, sc)]}" for b, sc, lbl in SCEN) + ".")
    a("")
    a(f"**Trace check (9a): {js['trace_check']['equal']} rows equal** to Track E's stored v2.6.0 selection "
      f"(counted rows of the projects not pending). Not equal, listed and left out: {len(notrep)}. "
      f"No stored v2.6.0 selection to compare (Track E keeps none), left out: {len(nostored)}.")
    for k in notrep:
        a(f"- differs: {k[0]} {k[1]} `{k[2]}` {k[3]}")
    if nostored:
        a("- no stored selection: " + ", ".join(sorted({f"{k[0]} {k[1]}" for k in nostored})) + f" ({len(nostored)} rows)")
    for k in extra:
        a(f"- audited but not a counted row (not used): {k[0]} {k[1]} `{k[2]}` {k[3]}")
    a("")
    a("## Part B. Full-suite selections")
    a("")
    kinds = collections.Counter((d["bench"], d["reason_kind"]) for d in partb)
    a("| Bench | Reason | Rows | Rows with failing tests | Without the fallback: median share % | Rows still full without it |")
    a("|---|---|---|---|---|---|")
    for (b, kd), n in sorted(kinds.items()):
        ds = [d for d in partb if d["bench"] == b and d["reason_kind"] == kd]
        sh = [share(d["without"]["entry"]) for d in ds if isinstance(d["without"], dict) and d["without"].get("entry")]
        still = sum(1 for d in ds if isinstance(d["without"], dict) and d["without"].get("full"))
        a(f"| {b} | {kd} | {n} | {sum(1 for d in ds if d['failing'])} | "
          f"{pct(statistics.median(sh)) if sh else '—'} | {still if isinstance(ds[0]['without'], dict) else 'no switch'} |")
    a("")
    nos = collections.Counter(d["reason_text"] for d in partb if d["reason_kind"] == "no switch")
    if nos:
        a("Fallbacks with no switch (no counterfactual): " + "; ".join(f"\"{t}\" {n}" for t, n in nos.most_common()) + ".")
        a("")
    cf = [d for d in partb if d.get("config")]
    if cf:
        rel = sum(1 for d in cf if any(c["pytest_section_changed"] for c in d["config"]))
        a(f"pytest configuration changed: {len(cf)} rows; the diff touches a pytest section in {rel}, "
          f"not in {len(cf) - rel} (diffs in design_audit.json, `part_b[].config` and the rows' `fallback.config`).")
        a("")
    ex = [d for d in partb if "explicit_share" in d]
    if ex:
        a(f"90% shortcut with share in [0.90, 0.99]: {len(ex)} rows; the explicit selection (shortcut not taken) would "
          f"take a median of {pct(statistics.median(d['explicit_share'] for d in ex))}% of the test time "
          f"(min {pct(min(d['explicit_share'] for d in ex))}, max {pct(max(d['explicit_share'] for d in ex))}).")
        a("")
    a("Per row (tests / share of test time % / missed visible (original)):")
    a("")
    a("| Bench | Project | Row | Sc | Reason | Figure | Failing | Without the fallback | testmon | NameRTS |")
    a("|---|---|---|---|---|---|---|---|---|---|")
    for d in partb:
        fig = d.get("figure") or {}
        f = ("share %s" % pct(fig.get("share"))) if "share" in fig else (
            "%s names (cap %s)" % (fig.get("names"), fig.get("cap")) if "names" in fig else "—")
        wo = d["without"]
        w = tool_cell(wo.get("entry")) + (" (still full: %s)" % wo.get("reason") if wo.get("full") else "") \
            if isinstance(wo, dict) else "no switch"
        a(f"| {d['bench']} | {d['project']} | {d['id'][:40]} | {d['sc']} | {d['reason']} | {f} | {d['failing']} | {w} | "
          f"{tool_cell(d['testmon'])} | {tool_cell(d['namerts'])} |")
    a("")
    a("## 9f-1. Hub keys")
    a("")
    a(f"{len(hub)} rows select 50% or more of the test time (full-suite rows excluded). Per project: rows, and the "
      "entities (changed keys `k:`, changed functions `f:`) most often among a row's top 5 by selected test time. "
      "\"Alone\" = tests no other key, function or rule selects; the saving is the row's scored test-time share minus "
      "the share without those tests (Track E's scoring). Every row's top 5: `DESIGN_AUDIT_9f1_rows.md`.")
    if over1:
        a(f"(The audit's per-entity share of the universe time is not used: on {over1} rows it exceeds 1, because tests "
          "outside the run's universe are counted in it; seconds and the scored saving are used instead.)")
    a("")
    a("| Bench | Project | Hub rows | Most frequent top-5 entities (rows; median tests; rows where it selects tests alone) |")
    a("|---|---|---|---|")
    byp = collections.OrderedDict()
    for h in hub:
        byp.setdefault((h["bench"], h["project"]), []).append(h)
    for (b, p), hs in byp.items():
        ec = collections.Counter(t["entity"] for h in hs for t in h["top5"])
        cells = []
        for e, n in ec.most_common(3):
            ts = [t for h in hs for t in h["top5"] if t["entity"] == e]
            cells.append(f"`{e}` ({n}; {int(statistics.median(t['tests'] for t in ts))}; {sum(1 for t in ts if t['alone'])})")
        a(f"| {b} | {p} | {len(hs)} | {'; '.join(cells)} |")
    a("")
    a("## 9f-3. Candidate rules against the bar")
    a("")
    a("Bar (fixed in PLAN 9f before any number): a candidate passes only if it loses no failing test on B1 (S and F), "
      "B1b and B3 (visible rule), and saves at least 3 points of mean test-time share on B1 S or on B3 A. Mean over "
      "all rows used of the benchmark; rows where the candidate does not apply save 0. Candidates: each fallback with "
      "a switch, turned off where it fired; each entity in some hub row's top 5, its alone tests dropped on every "
      "audited row where it is changed.")
    a("")
    if passing:
        a(f"**{len(passing)} candidate(s) pass the bar**" + (" (provisional while projects are pending)" if pend else "") + ": "
          + ", ".join(f"`{c['candidate']}`" for c in passing) + ".")
    else:
        a("**No candidate passes the bar.**" + (" (Provisional while projects are pending.)" if pend else ""))
    a("")
    a("| Candidate | Rows applied | B1 S saved pts / lost (orig) | B1 F | B1b R | B3 A | Complete cases lost | Passes | Why not |")
    a("|---|---|---|---|---|---|---|---|---|")
    show = [c for c in cands if c["kind"] == "fallback"] + \
        sorted([c for c in cands if c["kind"] == "hub"],
               key=lambda c: -max(c["per"]["b1:S"]["mean_saving"] or 0, c["per"]["b3:A"]["mean_saving"] or 0))[:25]
    for c in show:
        cells = []
        for x in ("b1:S", "b1:F", "b1b:R", "b3:A"):
            v = c["per"][x]
            cells.append(f"{pct(v['mean_saving'])} / {v['lost_visible']} ({v['lost_original']})")
        a(f"| `{c['candidate']}` | {c['rows_applied']}" + (f" (+{c['rows_not_checked']} not checked)" if c["rows_not_checked"] else "")
          + f" | {' | '.join(cells)} | {sum(v['complete_lost'] for v in c['per'].values())} | "
          f"{'yes' if c['passes'] else 'no'} | {c['why']} |")
    nh = sum(1 for c in cands if c["kind"] == "hub")
    a("")
    a(f"Shown: the {sum(1 for c in cands if c['kind'] == 'fallback')} fallback candidates and the 25 hub candidates with "
      f"the largest saving on B1 S or B3 A, of {nh}; all in design_audit.json (`candidates`). \"Not checked\": rows whose "
      "stored entity list (first 60 by time) leaves the entity out although the row's side file shows it changed there "
      "(its saving there is not scored).")
    a("")
    a("Not in this part: Part A (waits for the user's go on its hours), Part C, Part D, Part E and 9f-2 (next).")
    open(os.path.join(OUT, "DESIGN_AUDIT.md"), "w").write("\n".join(L) + "\n")

    R = ["# 9f-1 hub rows: top 5 entities per row", "",
         "Companion to DESIGN_AUDIT.md (exploratory; held-out not read). Tests / seconds / alone tests / saving if the "
         "alone tests are dropped (points of test-time share, Track E scoring) / failing tests those alone tests catch "
         "(visible rule).", ""]
    for h in hub:
        R.append(f"## {h['bench']} {h['project']} `{h['id'][:60]}` {h['sc']}: {pct(h['time_share'])}% of test time, "
                 f"{h['n_entities']} entities")
        R.append("")
        R.append("| Entity | Tests | Seconds | Alone | Saving pts | Lost if dropped |")
        R.append("|---|---|---|---|---|---|")
        for t in h["top5"]:
            R.append(f"| `{t['entity']}` | {t['tests']} | {t['time_s']} | {t['alone']} | {pct(t['alone_saving'])} | "
                     f"{len(t.get('alone_missed_visible') or [])} |")
        R.append("")
    open(os.path.join(OUT, "DESIGN_AUDIT_9f1_rows.md"), "w").write("\n".join(R) + "\n")


if __name__ == "__main__":
    sys.exit(main())
