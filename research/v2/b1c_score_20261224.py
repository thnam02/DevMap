"""b1c_score_20261224.py (user, 24 Dec 2026; GO for B1c scoring, steps 3 and 4): B1c's declared tests, once.
Implements results/B1C_PREREG.md as amended, nothing else. Committed before it produces a number.

  python b1c_score_20261224.py check    [--freeze results/b1c/freeze_20261224.json]
  python b1c_score_20261224.py run      [--freeze ...] [--md results/b1c/SCORE_20261224.md] [--json results/b1c/score_20261224.json]
  python b1c_score_20261224.py selftest (synthetic data only; reads no B1c row)

Where: the cloud, from the repo's research/v2, in ~/proviso-work/venv-stats (scipy, numpy: PLAN.md 4, 3.1). The rows,
the per-tool supersession files and the round files exist complete only there (the PC's results/b1c has no
tools_pertool.jsonl or tools-tmcg.jsonl), and `check` re-derives the import-time classes from the clones there.

Rows. Only through the freeze (b1c_freeze_20261224.py, results/b1c/freeze_20261224.json): every file the freeze lists as
read by the scoring is read up to the byte length frozen, and its sha256 must equal the frozen one (rows appended
later, e.g. by a later round, are not read); every scored row is taken from its frozen file and line, and the line's
sha256, rank and start must match. Any mismatch: refused. `run` also refuses if the freeze's stop check did not pass,
or if its output exists already (it runs once).

Definitions: B1's (PLAN.md sections 2 and 4), by B1's own code, imported, not re-implemented:
  - stats_ab with its end-to-end ratio switched off (stats_ab() below: no timing claim from B1c).
  - per case and tool, stats_ab.value (B1 branch): a tool's case counts only where its entry is not an error and not
    did_not_run; complete = `missed_visible` empty (visible rule, main) or `missed` empty (original rule, beside); an
    entry without the rule's key does not count; share of test time = the entry's `time_share` (selected tests'
    call-phase time over the universe's, from the plain run of the same pair on the same machine).
  - H1 by stats_ab.a1 (2x2 table, Wilson 95%, cluster bootstrap by project, McNemar exact two-sided = stats_ab.mcnemar:
    scipy binomtest on the discordant pairs; PLAN.md 2), H2 by stats_ab.a2 (medians, means, lower/equal/higher, Wilcoxon
    signed-rank two-sided = stats_ab.wilcoxon, the PLAN A2 test; median difference with its bootstrap interval;
    rank-biserial), Holm by stats_ab.holm.
  - "no failing test selected" (descriptive): every failing test missed, namerts_final.tally's definition.
Cases (B1C_PREREG.md): scenario S. H1: every breaking pair (core and extension, all 12 projects): ValueRTS against
testmon. H2: the core pairs whose change is import-time code (B1's classifier, results/b1/IMPORT_TIME_RULE.md f2fa346,
import_split.classify: classes "import-time only" and "both"), every such pair (PLAN.md 4, 3.2: cost on every changed
pair in S). Holm over H1 and H2 at 0.05 (main family, visible rule). The original rule's H1 is reported beside in its
own family with H2 (PLAN.md 2: the original-rule tests get their own Holm correction). Sensitivity (24 Dec ~03:55Z, item
6): both again without the pairs whose scored testmon recording is short by more than 1% (the freeze's list), reported
two ways (24 Dec ~14:50Z, B1C_PREREG.md 6d43fe4a1, item 1): (a) the rows whose short status cannot be checked (database
gone) counted as not short, only the known short ones left out; (b) those rows left out together with the known short
ones. Each variant is its own Holm family of two, with its pair counts (breaking pairs for H1, import-time pairs for H2). Per case the ValueRTS entry (and the traditional rule's, which selects on ValueRTS's map) comes from the
scored ValueRTS row and the testmon entry from the scored testmon row, as frozen.
Descriptive only (no test): every tool on the pairs it has finished, its number of pairs stated: ValueRTS, testmon, the
traditional rule (the scored ValueRTS row), pytest-impacted default and no-dep-files and ValueRTS order-in-file
(more.jsonl), NameRTS single-process and EkstaP (tools-nrek.jsonl); per tool the last row of the pair in the frozen
prefix of its file; complete (both rules) and no failing test selected on the breaking pairs, share of test time on the
core pairs; per project.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = HERE if os.path.isdir(os.path.join(HERE, "results", "b1c")) else os.getcwd()
sys.path.insert(0, REPO)
ALPHA = 0.05
DESCR = [("proviso", "ValueRTS", "row"), ("testmon", "testmon", "row"), ("traditional", "traditional rule", "row"),
         ("impacted:default", "pytest-impacted (default)", "more"),
         ("impacted:no-dep-files", "pytest-impacted (no-dep-files)", "more"),
         ("order", "ValueRTS order-in-file", "more"), ("namerts", "NameRTS (single-process)", "nrek"),
         ("ekstap", "EkstaP", "nrek")]


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ============================================================================================= frozen input
class Refused(SystemExit):
    pass


def frozen_text(root, relpath, meta):
    """The file's first meta['bytes'] bytes, refused unless their sha256 is the frozen one. -> (text, grown bytes)."""
    path = os.path.join(root, relpath)
    if not os.path.exists(path):
        raise Refused(f"refused: {relpath} is missing")
    size = os.path.getsize(path)
    if size < meta["bytes"]:
        raise Refused(f"refused: {relpath} is shorter ({size}) than frozen ({meta['bytes']})")
    with open(path, "rb") as fh:
        b = fh.read(meta["bytes"])
    if hashlib.sha256(b).hexdigest() != meta["sha256"]:
        raise Refused(f"refused: {relpath}: sha256 of its first {meta['bytes']} bytes differs from the freeze")
    return b.decode("utf-8"), size - meta["bytes"]


def load(freeze_path, root=REPO):
    fz = json.load(open(freeze_path))
    texts, grown = {}, {}
    for f, meta in fz["files"].items():
        if meta.get("read_by") == "score":
            texts[f], g = frozen_text(root, f, meta)
            if g:
                grown[f] = g
    lines = {f: t.split("\n") for f, t in texts.items()}

    def row_at(f, ln, rank, start):
        if f not in lines:
            raise Refused(f"refused: scored row in {f}, a file the freeze does not hash")
        if not 1 <= ln <= len(lines[f]):
            raise Refused(f"refused: {f} has no line {ln} in its frozen prefix")
        raw = lines[f][ln - 1]
        r = json.loads(raw)
        if r.get("rank") != rank or r.get("start") != start:
            raise Refused(f"refused: {f}:{ln} is rank {r.get('rank')} start {r.get('start')}, frozen {rank} {start}")
        return raw, r

    cases = []
    for p, P in fz["projects"].items():
        for e in P["pairs"]:
            rows = {}
            for t in ("proviso", "testmon"):
                te = e["tools"][t]
                if not te.get("file"):
                    raise Refused(f"refused: {p} rank {e['rank']}: no scored {t} row in the freeze")
                raw, r = row_at(te["file"], te["line"], te["rank"], te["start"])
                if hashlib.sha256(raw.encode("utf-8")).hexdigest() != te["line_sha256"]:
                    raise Refused(f"refused: {p} rank {e['rank']}: {t} row {te['file']}:{te['line']} differs from the freeze")
                if r.get("id") != e["id"]:
                    raise Refused(f"refused: {p} rank {e['rank']}: {t} row is commit {str(r.get('id'))[:12]}")
                rows[t] = r
            v, m = rows["proviso"], rows["testmon"]
            if e.get("breaking") is None:
                raise Refused(f"refused: {p} rank {e['rank']}: breaking label unsettled in the freeze")
            for t, r in rows.items():
                if bool((r.get("S") or {}).get("failing")) != e["breaking"]:
                    raise Refused(f"refused: {p} rank {e['rank']}: {t} row's S.failing disagrees with the frozen label")
            vt = (v.get("S") or {}).get("tools") or {}
            mt = (m.get("S") or {}).get("tools") or {}
            S = dict(v["S"])
            S["tools"] = {"proviso": vt.get("proviso"), "traditional": vt.get("traditional"), "testmon": mt.get("testmon")}
            row = dict(v)
            row["S"] = S
            ts = e["tools"]["testmon"].get("testmon_short") or {}
            cases.append({"bench": "B1", "project": p, "cluster": p, "id": e["id"], "rank": e["rank"], "sc": "S",
                          "row": row, "stored": None, "redo": False, "kind": "b1c", "breaking": e["breaking"],
                          "part": e["part"], "import_time": e.get("import_time"),
                          "import_time_class": e.get("import_time_class"),
                          "tm_short": ts.get("short_gt_1pct"), "tm_short_checkable": ts.get("checkable"),
                          "record_processes": e["tools"]["proviso"].get("record_processes")})
    return fz, cases, lines, grown


def later_rows(fz, lines, kind):
    """Descriptive rows from the frozen prefix of more.jsonl / tools-nrek.jsonl: {(project, rank): {tool: row}}."""
    out = collections.defaultdict(dict)
    for p in fz["projects"]:
        f = f"results/b1c/{p}/{'more.jsonl' if kind == 'more' else 'tools-nrek.jsonl'}"
        for raw in lines.get(f, []):
            if not raw.strip():
                continue
            try:
                r = json.loads(raw)
            except ValueError:
                continue
            if "rank" not in r or r.get("status") not in (None, "ok") or r.get("error"):
                continue
            if kind == "more":
                key = str(r.get("tool")) + (f":{r['config']}" if r.get("config") else "")
            else:
                key = "nrek"
            old = out[(p, r["rank"])].get(key)
            if old is None or r.get("start", "") >= old.get("start", ""):
                out[(p, r["rank"])][key] = r
    return out


def descr_case(c, tool, more, nrek):
    """A B1-style case whose row carries `tool`'s entry under S.tools (for stats_ab.value), or None."""
    if tool in ("proviso", "testmon", "traditional"):
        return c
    k = (c["project"], c["rank"])
    if tool in ("namerts", "ekstap"):
        r = nrek.get(k, {}).get("nrek")
        e = ((((r or {}).get("S") or {}).get("tools")) or {}).get(tool) if r and r.get("id") == c["id"] else None
    else:
        r = more.get(k, {}).get(tool)
        name = tool.split(":")[0]
        e = (((r or {}).get("S") or {}).get(name)) if r and r.get("id") == c["id"] else None
    if not isinstance(e, dict):
        return None
    return {**c, "row": {"S": {"tools": {tool: e}, "failing": (c["row"].get("S") or {}).get("failing")}}}


def stats_ab():
    """B1's stats_ab, with its end-to-end ratio (end_to_end.ratio) switched off: B1c makes no timing claim
    (B1C_PREREG.md, Machine), H1 and H2 use no end-to-end share, and no timing figure is computed from this set."""
    import stats_ab as SA
    SA.E2E.ratio = lambda *a, **k: None
    return SA


# ============================================================================================= the analysis
def h1_counts(SA, cs, rule="visible"):
    """Per project: n, both, ValueRTS only, testmon only, neither (stats_ab.value, as a1 counts; no test)."""
    per = collections.defaultdict(collections.Counter)
    for c in cs:
        v, o = SA.value(c, "proviso", rule), SA.value(c, "testmon", rule)
        if v and o and v["ok"] is not None and o["ok"] is not None:
            d = per[c["project"]]
            d["n"] += 1
            d["both" if v["ok"] and o["ok"] else "valuerts_only" if v["ok"] else "testmon_only" if o["ok"] else "neither"] += 1
    return {p: dict(v) for p, v in sorted(per.items())}


def family(SA, tests):
    ps = {k: v["p"] for k, v in tests.items() if v.get("n") and v.get("p") is not None}
    adj = SA.holm(ps)
    for k, v in tests.items():
        v["p_holm"] = adj.get(k)
        v["testable"] = k in adj
        v["reject_at_0.05"] = None if k not in adj else adj[k] < ALPHA
    return {"size": len(ps), "alpha": ALPHA}


def analyse(SA, cases, fz, more, nrek):
    brk = [c for c in cases if c["breaking"]]
    h2set = [c for c in cases if c["part"] == "core" and c["import_time"]]
    keep = lambda cs: [c for c in cs if not c["tm_short"]]  # noqa: E731   (a): unknown counted as not short
    keep_b = lambda cs: [c for c in cs if not c["tm_short"] and c["tm_short_checkable"]]  # noqa: E731   (b)
    res = {"written": now(), "freeze_written": fz["written"], "counts": {
        "pairs": len(cases), "breaking": len(brk), "core": sum(1 for c in cases if c["part"] == "core"),
        "h2_pairs": len(h2set), "testmon_short_gt_1pct": sum(1 for c in cases if c["tm_short"]),
        "testmon_short_not_checkable": sum(1 for c in cases if not c["tm_short_checkable"]),
        "import_time_core_classes": dict(collections.Counter(c["import_time_class"] for c in cases if c["part"] == "core"))}}
    M = {"H1": SA.a1(brk, "testmon", "visible", label="H1: breaking pairs, S, visible rule"),
         "H2": SA.a2(h2set, "testmon", "share", label="H2: core import-time pairs, S, share of test time")}
    res["main_family"] = family(SA, M)
    O = {"H1 (original rule)": SA.a1(brk, "testmon", "original", label="H1: original rule"),
         "H2": dict(M["H2"])}
    res["original_family"] = family(SA, O)
    S = {"H1 without testmon short": SA.a1(keep(brk), "testmon", "visible", label="sensitivity (a) H1"),
         "H2 without testmon short": SA.a2(keep(h2set), "testmon", "share", label="sensitivity (a) H2")}
    res["sensitivity_family"] = family(SA, S)
    SB = {"H1 without testmon short or unknown": SA.a1(keep_b(brk), "testmon", "visible", label="sensitivity (b) H1"),
          "H2 without testmon short or unknown": SA.a2(keep_b(h2set), "testmon", "share", label="sensitivity (b) H2")}
    res["sensitivity_b_family"] = family(SA, SB)
    res["main"], res["original"], res["sensitivity"], res["sensitivity_b"] = M, O, S, SB
    res["h1_per_project"] = {"visible": h1_counts(SA, brk), "original": h1_counts(SA, brk, "original"),
                             "visible_without_short": h1_counts(SA, keep(brk)),
                             "visible_without_short_or_unknown": h1_counts(SA, keep_b(brk))}
    cnt = lambda f: {"pairs": len(f(cases)), "breaking": len(f(brk)), "h2": len(f(h2set)),  # noqa: E731
                     "left_out_pairs": len(cases) - len(f(cases)), "left_out_breaking": len(brk) - len(f(brk)),
                     "left_out_h2": len(h2set) - len(f(h2set))}
    res["sensitivity_counts"] = {"a": cnt(keep), "b": cnt(keep_b)}
    res["sensitivity_left_out"] = {"breaking": sum(1 for c in brk if c["tm_short"]),
                                   "h2": sum(1 for c in h2set if c["tm_short"])}
    # ------------------------------------------------------------------------------ descriptive (no tests)
    D = {}
    for tool, name, _ in DESCR:
        d = {"name": name}
        for setname, cs in (("breaking", brk), ("core", [c for c in cases if c["part"] == "core"])):
            per = collections.defaultdict(lambda: collections.Counter())
            shares = collections.defaultdict(list)
            for c in cs:
                dc = descr_case(c, tool, more, nrek)
                if dc is None:
                    continue
                for rule in ("visible", "original"):
                    v = SA.value(dc, tool, rule)
                    if not v:
                        continue
                    if setname == "breaking" and v["ok"] is not None:
                        e = dc["row"]["S"]["tools"][tool]
                        fail = set(dc["row"]["S"].get("failing") or [])
                        mv = set(e.get("missed_visible" if rule == "visible" else "missed") or []) & fail
                        for proj in (c["project"], "all"):
                            per[proj][f"n_{rule}"] += 1
                            per[proj][f"complete_{rule}"] += bool(v["ok"])
                            per[proj][f"no_failing_selected_{rule}"] += bool(fail) and fail <= mv
                    if rule == "visible" and setname == "core" and v.get("share") is not None:
                        shares[c["project"]].append(v["share"])
                        shares["all"].append(v["share"])
            if setname == "breaking":
                d["breaking"] = {k: dict(v) for k, v in per.items()}
            else:
                import numpy as np
                d["core_share"] = {k: {"n": len(v), "median": round(float(np.median(v)), 4),
                                       "mean": round(float(np.mean(v)), 4)} for k, v in shares.items() if v}
        d["pairs_finished"] = sum(1 for c in cases if descr_case(c, tool, more, nrek) is not None and
                                  SA.value(descr_case(c, tool, more, nrek), tool) is not None)
        if tool == "order":   # order-in-file selects on the step-4 map of its time: rows made before a ValueRTS rerun
            d["rows_before_scored_valuerts_row"] = sum(
                1 for c in cases if (more.get((c["project"], c["rank"])) or {}).get("order")
                and more[(c["project"], c["rank"])]["order"].get("start", "") < c["row"].get("start", ""))
        D[tool] = d
    res["descriptive"] = D
    return res


# ============================================================================================= report
def _p(x):
    return "–" if x is None else ("<0.0001" if x < 1e-4 else f"{x:.4f}")


def _pct(x):
    return "–" if x is None else f"{100 * x:.1f}%"


def write(res, md, js):
    json.dump(res, open(js + ".new", "w"), indent=1, default=str)
    os.replace(js + ".new", js)
    c = res["counts"]
    L = ["# B1c: the declared tests (scored once, 24 December 2026)", "",
         "**Scoring rule: the visible rule is the main scoring (`missed_visible` empty: complete); the original rule "
         "(`missed` empty) is shown beside it.**", "",
         f"Written {res['written']} by `research/v2/b1c_score_20261224.py run` (numbers: `{os.path.basename(js)}`), "
         f"once (script sha256 {res.get('script_sha256', '?')[:12]}), from the rows frozen in "
         f"`results/b1c/FREEZE_20261224.md` ({res['freeze_written']}; sha256 of every "
         "file and of every scored row checked). results/B1C_PREREG.md as amended; definitions and statistics by B1's "
         "own code (stats_ab.value, a1, a2, mcnemar, wilcoxon, holm; PLAN.md sections 2 and 4). Scenario S. Rows from "
         "the cloud machine (c2d-standard-32); no timing claim is made from this set.", "",
         f"Pairs {c['pairs']} (core {c['core']}); breaking in S {c['breaking']} (H1's cases); core pairs whose change is "
         f"import-time code {c['h2_pairs']} (H2's cases; classes {c['import_time_core_classes']}); pairs whose testmon "
         f"recording is short by more than 1%: {c['testmon_short_gt_1pct']} (not checkable: "
         f"{c['testmon_short_not_checkable']}).", ""]
    M, O, S = res["main"], res["original"], res["sensitivity"]

    def h1line(k, v):
        if not v.get("n"):
            return f"| {k} | 0 | – | – | – | – | – | – |"
        return (f"| {k} | {v['n']} | {v['valuerts_complete']} ({_pct(v['valuerts_complete'] / v['n'])}) | "
                f"{v['other_complete']} ({_pct(v['other_complete'] / v['n'])}) | {v['both_complete']} / "
                f"{v['valuerts_only']} / {v['other_only']} / {v['neither']} | {_p(v['p'])} | {_p(v.get('p_holm'))} | "
                f"{100 * v['diff']:+.1f} pp [{100 * v['diff_ci'][0]:+.1f}, {100 * v['diff_ci'][1]:+.1f}] ¹ |")

    def h2line(k, v):
        if not v.get("n"):
            return f"| {k} | 0 | – | – | – | – | – | – |"
        w = v.get("wilcoxon") or {}
        return (f"| {k} | {v['n']} | {_pct(v['valuerts_median'])} / {_pct(v['valuerts_mean'])} | "
                f"{_pct(v['other_median'])} / {_pct(v['other_mean'])} | {v['lower']} / {v['equal']} / {v['higher']} | "
                f"{_p(v['p'])} ({w.get('method', '–')}) | {_p(v.get('p_holm'))} | {100 * v['median_diff']:+.1f} pp "
                f"[{100 * v['median_diff_ci'][0]:+.1f}, {100 * v['median_diff_ci'][1]:+.1f}] ¹; r {w.get('rank_biserial', '–')} |")
    h1h = ["| Test | n | ValueRTS complete | testmon complete | both / only ValueRTS / only testmon / neither | McNemar p "
           "(exact, two-sided) | Holm p | difference (95% cluster bootstrap) |", "|---|---|---|---|---|---|---|---|"]
    h2h = ["| Test | n | ValueRTS median / mean | testmon median / mean | ValueRTS lower / equal / higher | Wilcoxon p "
           "(two-sided) | Holm p | median difference (95% bootstrap); rank-biserial |", "|---|---|---|---|---|---|---|---|"]
    L += ["## Main family (visible rule; Holm over H1 and H2, alpha 0.05)", "",
          f"Family size {res['main_family']['size']}.", "", "### H1 (primary): complete breaking cases, ValueRTS against testmon", ""]
    L += h1h + [h1line("H1", M["H1"])]
    L += ["", "### H2 (secondary): share of test time on the core import-time pairs", ""] + h2h + [h2line("H2", M["H2"])]
    L += ["", "¹ cluster bootstrap by project (12 clusters): with this few clusters percentile intervals tend to be too "
          "narrow (PLAN.md 3.6).", "", "## Original rule, beside (its own Holm family: H1 under the original rule, H2)", ""]
    L += h1h + [h1line("H1 (original rule)", O["H1 (original rule)"])]
    sa, sb = res["sensitivity_counts"]["a"], res["sensitivity_counts"]["b"]
    SB = res["sensitivity_b"]
    L += ["", "## Sensitivity (declared, 24 Dec): without the pairs whose testmon recording is short by more than 1%", "",
          f"Reported two ways (B1C_PREREG.md 6d43fe4a1, item 1); each is its own Holm family of two. Pairs whose short "
          f"status cannot be checked (database gone): {c['testmon_short_not_checkable']}.", "",
          f"### (a) unknown counted as not short: the {c['testmon_short_gt_1pct']} known short pairs left out", "",
          f"Pairs {sa['pairs']} (left out {sa['left_out_pairs']}); H1 breaking pairs {sa['breaking']} (left out "
          f"{sa['left_out_breaking']}); H2 import-time pairs {sa['h2']} (left out {sa['left_out_h2']}).", ""]
    L += h1h + [h1line("H1 without testmon short", S["H1 without testmon short"])]
    L += [""] + h2h + [h2line("H2 without testmon short", S["H2 without testmon short"])]
    L += ["", "### (b) unknown left out together with the known short ones", "",
          f"Pairs {sb['pairs']} (left out {sb['left_out_pairs']}); H1 breaking pairs {sb['breaking']} (left out "
          f"{sb['left_out_breaking']}); H2 import-time pairs {sb['h2']} (left out {sb['left_out_h2']}).", ""]
    L += h1h + [h1line("H1 without testmon short or unknown", SB["H1 without testmon short or unknown"])]
    L += [""] + h2h + [h2line("H2 without testmon short or unknown", SB["H2 without testmon short or unknown"])]
    L += ["", "## Per project (counts, no tests)", "", "H1 cases: n, both complete / only ValueRTS / only testmon / neither "
          "(visible rule; original rule beside). H2: n, medians, ValueRTS lower / equal / higher.", "",
          "| project | H1 visible | H1 original | H2 n | H2 ValueRTS median | H2 testmon median | H2 lower / equal / higher |",
          "|---|---|---|---|---|---|---|"]
    pp = M["H2"].get("per_project") or {}
    for p in sorted(set(res["h1_per_project"]["visible"]) | set(pp)):
        f = lambda d: "–" if not d else f"{d.get('n', 0)}: {d.get('both', 0)} / {d.get('valuerts_only', 0)} / {d.get('testmon_only', 0)} / {d.get('neither', 0)}"  # noqa: E731
        q = pp.get(p) or {}
        L.append(f"| {p} | {f(res['h1_per_project']['visible'].get(p))} | {f(res['h1_per_project']['original'].get(p))} | "
                 f"{q.get('n', 0)} | {_pct(q.get('valuerts_median'))} | {_pct(q.get('other_median'))} | "
                 f"{q.get('lower', '–')} / {q.get('equal', '–')} / {q.get('higher', '–')} |")
    L += ["", "## Descriptive only (no tests): every tool on the pairs it has finished", "",
          "Breaking pairs (core and extension): complete and no failing test selected, visible rule (original rule). Core "
          "pairs: share of test time. n = the pairs where the tool's entry counts.", "",
          "| tool | pairs finished | breaking: n | complete | no failing test selected | core: n | share median / mean |",
          "|---|---|---|---|---|---|---|"]
    for tool, d in res["descriptive"].items():
        b = (d.get("breaking") or {}).get("all") or {}
        s = (d.get("core_share") or {}).get("all") or {}
        L.append(f"| {d['name']} | {d['pairs_finished']} | {b.get('n_visible', 0)} | {b.get('complete_visible', 0)} "
                 f"({b.get('complete_original', 0)}) | {b.get('no_failing_selected_visible', 0)} "
                 f"({b.get('no_failing_selected_original', 0)}) | {s.get('n', 0)} | {_pct(s.get('median'))} / {_pct(s.get('mean'))} |")
    od = (res["descriptive"].get("order") or {}).get("rows_before_scored_valuerts_row")
    if od is not None:
        L += ["", f"ValueRTS order-in-file selects on the ValueRTS map of its run's time: {od} of its rows were made "
              "before the pair's scored ValueRTS row (on the map that row replaced)."]
    L += ["", "### Per project (descriptive)", "", "| tool | project | breaking n | complete (original) | no failing selected "
          "(original) | core n | share median / mean |", "|---|---|---|---|---|---|---|"]
    for tool, d in res["descriptive"].items():
        for p in sorted(set(d.get("breaking") or {}) | set(d.get("core_share") or {}) - {"all"}):
            if p == "all":
                continue
            b = (d.get("breaking") or {}).get(p) or {}
            s = (d.get("core_share") or {}).get(p) or {}
            L.append(f"| {d['name']} | {p} | {b.get('n_visible', 0)} | {b.get('complete_visible', 0)} "
                     f"({b.get('complete_original', 0)}) | {b.get('no_failing_selected_visible', 0)} "
                     f"({b.get('no_failing_selected_original', 0)}) | {s.get('n', 0)} | {_pct(s.get('median'))} / "
                     f"{_pct(s.get('mean'))} |")
    open(md + ".new", "w").write("\n".join(L) + "\n")
    os.replace(md + ".new", md)
    print(md)
    print(js)


# ============================================================================================= modes
def check(freeze_path):
    """Input validation only: no outcome, no comparison, no share, no test."""
    fz, cases, lines, grown = load(freeze_path)
    import import_split as IS
    import b1 as B
    import pipeline as PL
    probs, fields = [], collections.Counter()
    for c in cases:
        for t in ("proviso", "testmon", "traditional"):
            e = (c["row"]["S"]["tools"] or {}).get(t)
            if not isinstance(e, dict):
                probs.append(f"{c['project']} r{c['rank']}: {t}: no entry")
                continue
            if "error" in e or e.get("did_not_run"):
                probs.append(f"{c['project']} r{c['rank']}: {t}: entry is an error / did not run (not counted)")
                continue
            for k in ("missed_visible", "missed", "time_share"):
                fields[(t, k, k in e)] += 1
                if k not in e:
                    probs.append(f"{c['project']} r{c['rank']}: {t}: no `{k}`")
    # the import-time classes, derived again from the clones (B1's classifier) and compared with the freeze
    differ = []
    for c in cases:
        if c["part"] != "core":
            continue
        cfg = {**PL.REPOS.get(c["project"], {}), **B.PROJECTS.get(c["project"], {})}
        src, pkg = os.path.join(PL.BASE_WORK, c["project"], "src"), cfg["pkg"]
        par = c["row"].get("parent")
        try:
            names = IS.git(src, "diff", "--name-only", "--no-renames", par, c["id"])
            if names.returncode:
                raise IS.Missing("diff")
            fl = {f: (IS.show(src, par, f), IS.show(src, c["id"], f)) for f in names.stdout.decode().split()
                  if IS.in_pkg(f, pkg)}
            cl = IS.classify(fl, pkg)["class"]
        except IS.Missing:
            cl = "undecided"
        if cl != c["import_time_class"]:
            differ.append(f"{c['project']} r{c['rank']}: freeze {c['import_time_class']}, now {cl}")
    per = collections.defaultdict(collections.Counter)
    for c in cases:
        d = per[c["project"]]
        d["pairs"] += 1
        d["core"] += c["part"] == "core"
        d["breaking"] += bool(c["breaking"])
        d["h2"] += bool(c["part"] == "core" and c["import_time"])
        d["tm_short"] += bool(c["tm_short"])
        d["tm_short_unknown"] += not c["tm_short_checkable"]
    more, nrek = later_rows(fz, lines, "more"), later_rows(fz, lines, "nrek")
    descr_rows = {}
    for tool, name, _ in DESCR:
        dcs = [descr_case(c, tool, more, nrek) for c in cases]
        ents = [((d or {}).get("row", {}).get("S", {}).get("tools") or {}).get(tool) for d in dcs]
        descr_rows[name] = {"pairs_with_an_entry": sum(1 for e in ents if isinstance(e, dict)),
                            "of_which_error_or_did_not_run": sum(1 for e in ents if isinstance(e, dict) and
                                                                 ("error" in e or e.get("did_not_run")))}
    out = {"freeze": freeze_path, "freeze_written": fz["written"], "stop_check_passes": fz["stop_check"]["passes"],
           "descriptive_rows (existence only)": descr_rows,
           "files_verified": sum(1 for m in fz["files"].values() if m.get("read_by") == "score"),
           "files_grown_since_freeze": grown, "pairs": len(cases), "per_project": {p: dict(v) for p, v in per.items()},
           "entry_problems": probs, "fields_present": {f"{t}.{k}": n for (t, k, ok), n in fields.items() if ok},
           "fields_absent": {f"{t}.{k}": n for (t, k, ok), n in fields.items() if not ok},
           "import_time_class_differs": differ}
    print(json.dumps(out, indent=1))
    return out


def run(freeze_path, md, js):
    if os.path.exists(js) or os.path.exists(md):
        raise Refused(f"refused: {js} or {md} exists: the scoring runs once")
    fz, cases, lines, grown = load(freeze_path)
    if not fz["stop_check"]["passes"]:
        raise Refused("refused: the freeze's stop check did not pass")
    SA = stats_ab()
    res = analyse(SA, cases, fz, later_rows(fz, lines, "more"), later_rows(fz, lines, "nrek"))
    res["files_grown_since_freeze"] = grown
    res["script_sha256"] = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
    res["stats_ab_sha256"] = hashlib.sha256(open(SA.__file__, "rb").read()).hexdigest()
    res["versions"] = {"python": sys.version.split()[0], "scipy": SA.scipy.__version__, "numpy": SA.np.__version__}
    write(res, md, js)


# ============================================================================================= self-test
def selftest():
    """Synthetic data only. 1) stats_ab's tests against values worked out by hand; 2) the whole path (freeze file ->
    load -> analyse -> write) on a synthetic results tree with known counts."""
    import math
    SA = stats_ab()
    ok = []

    def eq(name, got, want, tol=1e-9):
        good = (got is None and want is None) or (got is not None and want is not None and abs(got - want) <= tol)
        ok.append((name, good, got, want))
    # McNemar exact (PLAN 2: p = min(1, 2 P(X <= min(b, c))), X ~ Bin(b + c, 1/2))
    eq("mcnemar b=10 c=2", SA.mcnemar(10, 2), 2 * (1 + 12 + 66) / 4096)
    eq("mcnemar b=2 c=10", SA.mcnemar(2, 10), 2 * (1 + 12 + 66) / 4096)
    eq("mcnemar b=5 c=5", SA.mcnemar(5, 5), 1.0)
    eq("mcnemar b=0 c=6", SA.mcnemar(0, 6), 2 / 64)
    eq("mcnemar b=0 c=0 (not testable)", SA.mcnemar(0, 0), None)
    eq("mcnemar b=7 c=1", SA.mcnemar(7, 1), 2 * 9 / 256)
    # Holm
    h = SA.holm({"a": 0.01, "b": 0.04})
    eq("holm 0.01,0.04 -> a", h["a"], 0.02)
    eq("holm 0.01,0.04 -> b", h["b"], 0.04)
    h = SA.holm({"a": 0.03, "b": 0.04})
    eq("holm 0.03,0.04 -> a", h["a"], 0.06)
    eq("holm 0.03,0.04 -> b (monotone)", h["b"], 0.06)
    h = SA.holm({"a": 0.6, "b": 0.7})
    eq("holm capped at 1", h["a"], 1.0)
    # Wilcoxon signed-rank, exact, no ties: all 10 positive -> p = 2 / 2^10
    eq("wilcoxon exact 1..10", SA.wilcoxon(list(range(1, 11)))["p"], 2 / 1024)
    # d = (-1, 2, 3, 4, 5): W- = 1; P(W <= 1) = 2/32 -> two-sided 0.125
    eq("wilcoxon exact W-=1 n=5", SA.wilcoxon([-1, 2, 3, 4, 5])["p"], 0.125)
    eq("wilcoxon zeros dropped", SA.wilcoxon([0, 0, -1, 2, 3, 4, 5])["p"], 0.125)
    eq("wilcoxon all zero -> None", SA.wilcoxon([0, 0]), None)
    # ties -> normal approximation, tie-corrected variance, no continuity correction (by hand)
    d = [1, 1, 2, 2, 2, -3, 4, 4, 5, -5, 6, 7]
    w = SA.wilcoxon(d)
    a = sorted(abs(x) for x in d)
    rk = {}
    i = 0
    while i < len(a):
        j = i
        while j < len(a) and a[j] == a[i]:
            j += 1
        for q in range(i, j):
            rk.setdefault(a[i], (i + 1 + j) / 2)
        i = j
    wp = sum(rk[abs(x)] for x in d if x > 0)
    wm = sum(rk[abs(x)] for x in d if x < 0)
    n = len(d)
    t = collections.Counter(a)
    var = n * (n + 1) * (2 * n + 1) / 24 - sum(c ** 3 - c for c in t.values()) / 48
    z = (min(wp, wm) - n * (n + 1) / 4) / math.sqrt(var)
    eq("wilcoxon approx (ties) by hand", w["p"], math.erfc(abs(z) / math.sqrt(2)), 1e-9)
    eq("wilcoxon method approx", 1.0 if w["method"] == "approx" else 0.0, 1.0)
    eq("rank-biserial", w["rank_biserial"], round((wp - wm) / (wp + wm), 4))
    # Wilson (z = 1.959964): k=8 n=10 -> [0.4902, 0.9433]
    wl = SA.wilson(8, 10)
    eq("wilson 8/10 low", wl[0], 0.4902, 1e-4)
    eq("wilson 8/10 high", wl[1], 0.9433, 1e-4)
    # ---------------------------------------------------------------------------- the whole path on synthetic rows
    root = tempfile.mkdtemp(prefix="b1cscore-selftest-")
    try:
        fz = synthetic_tree(root)
        fzp = os.path.join(root, "freeze.json")
        json.dump(fz, open(fzp, "w"))
        fzd, cases, lines, _ = load(fzp, root)
        res = analyse(SA, cases, fzd, later_rows(fzd, lines, "more"), later_rows(fzd, lines, "nrek"))
        write(res, os.path.join(root, "S.md"), os.path.join(root, "s.json"))
        txt = open(os.path.join(root, "S.md")).read()
        eq("report written with the rule line at the top", 1.0 if txt.split("\n")[2].startswith("**Scoring rule: the visible rule is the main") else 0.0, 1.0)
        m = res["main"]["H1"]
        eq("synthetic H1 n", m["n"], 14)
        eq("synthetic H1 both", m["both_complete"], 4)
        eq("synthetic H1 only ValueRTS", m["valuerts_only"], 7)
        eq("synthetic H1 only testmon", m["other_only"], 1)
        eq("synthetic H1 neither", m["neither"], 2)
        eq("synthetic H1 p", m["p"], 2 * 9 / 256)
        o = res["original"]["H1 (original rule)"]
        eq("synthetic H1 original only ValueRTS", o["valuerts_only"], 6)
        h2 = res["main"]["H2"]
        eq("synthetic H2 n", h2["n"], 6)
        eq("synthetic H2 lower", h2["lower"], 5)
        eq("synthetic H2 higher", h2["higher"], 1)
        eq("synthetic H2 p (exact; W- = 1 of n 6)", h2["p"], 2 * 2 / 64)
        lo, hi = sorted([m["p"], h2["p"]])
        eq("synthetic Holm H1", m["p_holm"], max(min(1, 2 * lo), hi) if m["p"] == hi else min(1, 2 * lo))
        eq("synthetic Holm H2", h2["p_holm"], max(min(1, 2 * lo), hi) if h2["p"] == hi else min(1, 2 * lo))
        eq("synthetic Holm H1 value (0.0703 vs 0.0625 -> 0.125)", m["p_holm"], 0.125)
        s = res["sensitivity"]["H1 without testmon short"]
        eq("synthetic sensitivity (a) H1 n (2 short pairs out)", s["n"], 12)
        sb = res["sensitivity_b"]["H1 without testmon short or unknown"]
        eq("synthetic sensitivity (b) H1 n (2 short + 1 unknown out)", sb["n"], 11)
        eq("synthetic sensitivity (b) H1 only ValueRTS", sb["valuerts_only"], 6)
        eq("synthetic sensitivity (a) H2 n (unknown kept)", res["sensitivity"]["H2 without testmon short"]["n"], 6)
        eq("synthetic sensitivity (b) H2 n (unknown out)", res["sensitivity_b"]["H2 without testmon short or unknown"]["n"], 5)
        eq("synthetic sensitivity counts (b) left out breaking", res["sensitivity_counts"]["b"]["left_out_breaking"], 3)
        eq("synthetic sensitivity (b) Holm family of two", res["sensitivity_b_family"]["size"], 2)
        eq("report has both sensitivity variants", 1.0 if "### (a) unknown counted as not short" in txt and
           "### (b) unknown left out together" in txt else 0.0, 1.0)
        dd = res["descriptive"]["order"]
        eq("synthetic order pairs finished", dd["pairs_finished"], 6)
        tamper = os.path.join(root, "results/b1c/alpha/tools.jsonl")
        with open(tamper, "r+b") as fh:
            fh.seek(10)
            fh.write(b"X")
        try:
            load(fzp, root)
            eq("tampered file refused", 0.0, 1.0)
        except Refused:
            eq("tampered file refused", 1.0, 1.0)
    finally:
        import shutil
        shutil.rmtree(root, ignore_errors=True)
    bad = [x for x in ok if not x[1]]
    for name, good, got, want in ok:
        print(("ok  " if good else "FAIL"), name, "got", got, "want", want)
    print(f"{len(ok) - len(bad)} of {len(ok)} passed")
    return not bad


def synthetic_tree(root):
    """Two projects of invented rows with known outcomes; a freeze document for them (the freeze script's shape)."""
    def entry(missed_vis, missed, share):
        return {"missed_visible": missed_vis, "missed": missed, "time_share": share, "selected": 1}
    # H1 design over 14 breaking pairs: (ValueRTS complete, testmon complete) both 4, VR only 7, testmon only 1, neither 2
    design = [(1, 1)] * 4 + [(1, 0)] * 7 + [(0, 1)] + [(0, 0)] * 2
    pairs = []
    for i, (v, t) in enumerate(design):
        pairs.append({"breaking": True, "v": v, "t": t, "core": i < 8, "it": False, "share": (0.1, 0.2)})
    # one VR-only pair is complete under the visible rule only (original rule: VR missed a test)
    pairs[4]["orig_v_missed"] = True
    # H2: 6 core non-breaking import-time pairs, VR lower in 5, higher in 1 (the smallest |d|)
    for j, (a, b) in enumerate([(0.1, 0.5), (0.2, 0.65), (0.1, 0.6), (0.3, 0.9), (0.2, 0.9), (0.31, 0.3)]):
        pairs.append({"breaking": False, "v": 1, "t": 1, "core": True, "it": True, "share": (a, b)})
    # two breaking pairs (one each of VR only / neither) flagged testmon short
    pairs[5]["short"] = True
    pairs[12]["short"] = True
    # one breaking pair (both complete) and one H2 pair whose short status is unknown (database gone)
    pairs[0]["unknown"] = True
    pairs[15]["unknown"] = True
    fz = {"written": "synthetic", "files": {}, "projects": {}, "stop_check": {"passes": True}}
    for pi, proj in enumerate(("alpha", "beta")):
        d = os.path.join(root, "results", "b1c", proj)
        os.makedirs(d)
        mine = [(k, x) for k, x in enumerate(pairs) if k % 2 == pi]
        tl, ml, P = [], [], {"pairs": []}
        for k, x in mine:
            cid = f"{proj}{k:038d}"
            fail = ["t::fail"] if x["breaking"] else []
            vmis = [] if x["v"] else fail
            vorig = fail if x.get("orig_v_missed") else vmis
            tmis = [] if x["t"] else fail
            vr = {"rank": k, "id": cid, "parent": "p" + cid[1:], "start": f"2026-12-23T00:{k:02d}:00Z", "status": "ok",
                  "machine": "cloud", "round": "vt", "tools_on": ["testmon"], "mem": {"record_processes": 11},
                  "S": {"failing": fail, "tools": {"proviso": entry(vmis, vorig, x["share"][0]),
                                                   "traditional": entry([], [], 0.9),
                                                   "testmon": entry(tmis, tmis, x["share"][1])}}}
            tl.append(json.dumps(vr))
            if k < 6:
                ml.append(json.dumps({"rank": k, "id": cid, "tool": "order", "start": "2026-12-24T00:00:00Z",
                                      "S": {"order": entry([], [], 0.3)}}))
            ln = len(tl)
            te = {"file": f"results/b1c/{proj}/tools.jsonl", "line": ln, "rank": k, "start": vr["start"],
                  "line_sha256": hashlib.sha256(tl[-1].encode()).hexdigest()}
            P["pairs"].append({"rank": k, "id": cid, "part": "core" if x["core"] else "extension",
                               "breaking": x["breaking"], "import_time": x["it"],
                               "import_time_class": "both" if x["it"] else "function body only",
                               "tools": {"proviso": {**te, "record_processes": 11},
                                         "testmon": {**te, "testmon_short": {"checkable": not x.get("unknown"),
                                                                             "short_gt_1pct": bool(x.get("short"))}}}})
        for name, ls in (("tools.jsonl", tl), ("more.jsonl", ml)):
            body = ("\n".join(ls) + "\n").encode()
            open(os.path.join(d, name), "wb").write(body)
            fz["files"][f"results/b1c/{proj}/{name}"] = {"sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body),
                                                         "read_by": "score"}
        fz["projects"][proj] = P
    return fz


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=("check", "run", "selftest"))
    ap.add_argument("--freeze", default=os.path.join(REPO, "results", "b1c", "freeze_20261224.json"))
    ap.add_argument("--md", default=os.path.join(REPO, "results", "b1c", "SCORE_20261224.md"))
    ap.add_argument("--json", default=os.path.join(REPO, "results", "b1c", "score_20261224.json"))
    a = ap.parse_args()
    if a.mode == "selftest":
        sys.exit(0 if selftest() else 1)
    if a.mode == "check":
        out = check(a.freeze)
        sys.exit(0 if out["stop_check_passes"] and not out["import_time_class_differs"] else 2)
    run(a.freeze, a.md, a.json)


if __name__ == "__main__":
    main()
