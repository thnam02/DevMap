"""b1c_other_tools_20261225.py (user, 2026-12-25): B1c's descriptive rows for every tool once the later rounds have
finished, the separate dated file the scoring declared ("Later tools' descriptive rows are added in a separate dated
file when their runs finish; H1 and H2 are not recomputed").

Descriptive only: no statistical test, H1 and H2 not recomputed, no scored row changed.

Input
  - the frozen cases: b1c_score_20261224.load() on results/b1c/freeze_20261224.json (every scored ValueRTS and testmon
    row checked line by line against the freeze; the files' frozen prefixes checked by sha256);
  - the later rounds' rows: results/b1c/<project>/more.jsonl (order-in-file, pytest-impacted default and no-dep-files)
    and tools-nrek.jsonl (NameRTS single-process, EkstaP), read whole as they are now; their frozen prefix must still
    be the frozen bytes (append-only), checked; the sha256 of each whole file is written to the json.
Per tool the row is chosen as the scoring did (b1c_score_20261224.later_rows: the pair's last ok row of that tool);
ValueRTS, testmon and the traditional rule use the scored rows. Definitions are the scoring's (stats_ab.value, both
rules; "no failing test selected": every failing test missed; share of test time on core pairs, visible rule).

Per tool and project the pairs without a counted entry are listed by cause: no row in the file (not run), or the row's
error / status as written; declared decisions (NOT_RUN) are named beside.

  b1c_other_tools_20261225.py run   -> results/b1c/score_other_tools_20261225.json, SCORE_OTHER_TOOLS_20261225.md
"""
from __future__ import annotations

import collections
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1c_score_20261224 as S   # noqa: E402

RES = os.path.join(HERE, "results", "b1c")
MD = os.path.join(RES, "SCORE_OTHER_TOOLS_20261225.md")
JS = os.path.join(RES, "score_other_tools_20261225.json")
TOOLS = [("proviso", "ValueRTS"), ("testmon", "testmon"), ("traditional", "traditional rule"),
         ("order", "ValueRTS order-in-file"), ("impacted:default", "pytest-impacted (default)"),
         ("impacted:no-dep-files", "pytest-impacted (no-dep-files)"), ("ekstap", "EkstaP"),
         ("namerts", "NameRTS (single-process)")]
# declared decisions (user), named beside the data-derived causes
NOT_RUN = {}   # (the cost cut of 24 Dec ~18:20Z for sqlalchemy was withdrawn by the user on 24 Dec: the round runs)


def later_lines(fz):
    """Whole current more.jsonl / tools-nrek.jsonl per project; the frozen prefix must be unchanged."""
    lines, meta = {}, {}
    for p in fz["projects"]:
        for name in ("more.jsonl", "tools-nrek.jsonl"):
            f = f"results/b1c/{p}/{name}"
            path = os.path.join(HERE, f)
            if not os.path.exists(path):
                meta[f] = {"exists": False}
                continue
            b = open(path, "rb").read()
            fm = fz["files"].get(f)
            if fm and hashlib.sha256(b[:fm["bytes"]]).hexdigest() != fm["sha256"]:
                raise S.Refused(f"refused: {f}: its frozen prefix changed (rows are only appended)")
            lines[f] = b.decode("utf-8").split("\n")
            meta[f] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                       "frozen_bytes": (fm or {}).get("bytes"), "rows": sum(1 for x in lines[f] if x.strip())}
    return lines, meta


def failed_rows(fz, lines):
    """{(project, rank): {toolkey: cause}} from rows that later_rows skips (not ok / error)."""
    out = collections.defaultdict(dict)
    for p in fz["projects"]:
        for name, kind in (("more.jsonl", "more"), ("tools-nrek.jsonl", "nrek")):
            for raw in lines.get(f"results/b1c/{p}/{name}", []):
                if not raw.strip():
                    continue
                try:
                    r = json.loads(raw)
                except ValueError:
                    continue
                if "rank" not in r or (r.get("status") in (None, "ok") and not r.get("error")):
                    continue
                cause = str(r.get("error") or f"status {r.get('status')}")[:120]
                keys = ([str(r.get("tool")) + (f":{r['config']}" if r.get("config") else "")] if kind == "more"
                        else ["namerts", "ekstap"])
                for k in keys:
                    out[(p, r["rank"])].setdefault(k, cause)
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "run":
        sys.exit(__doc__)
    if os.path.exists(MD) or os.path.exists(JS):
        raise S.Refused(f"refused: {MD} or {JS} exists")
    fz, cases, _flines, _grown = S.load(os.path.join(RES, "freeze_20261224.json"), HERE)
    lines, meta = later_lines(fz)
    more, nrek = S.later_rows(fz, lines, "more"), S.later_rows(fz, lines, "nrek")
    bad = failed_rows(fz, lines)
    SA = S.stats_ab()
    import numpy as np
    projects = sorted(fz["projects"])
    D = {}
    for tool, name in TOOLS:
        d = {"name": name, "per_project": {}, "not_counted": {}}
        dt = "nrek" if tool in ("namerts", "ekstap") else tool
        for p in projects + ["all"]:
            cs = [c for c in cases if p == "all" or c["project"] == p]
            cnt = collections.Counter()
            shares = []
            missing = collections.Counter()
            for c in cs:
                dc = S.descr_case(c, tool, more, nrek)
                v = SA.value(dc, tool, "visible") if dc is not None else None
                if v is None:
                    if p != "all":
                        k = (c["project"], c["rank"])
                        src = nrek if dt == "nrek" else more
                        r = (src.get(k) or {}).get("nrek" if dt == "nrek" else tool)
                        if (bad.get(k) or {}).get(tool):
                            missing[bad[k][tool]] += 1
                        elif r is None:
                            missing["no row (not run)"] += 1
                        elif r.get("id") != c["id"]:
                            missing["row is another commit"] += 1
                        else:
                            missing["row has no entry for the tool"] += 1
                    continue
                cnt["pairs_finished"] += 1
                if c["breaking"]:
                    fail = set(dc["row"]["S"].get("failing") or [])
                    e = dc["row"]["S"]["tools"][tool]
                    for rule in ("visible", "original"):
                        vr = SA.value(dc, tool, rule)
                        if not vr or vr["ok"] is None:
                            continue
                        mv = set(e.get("missed_visible" if rule == "visible" else "missed") or []) & fail
                        cnt[f"breaking_{rule}"] += 1
                        cnt[f"complete_{rule}"] += bool(vr["ok"])
                        cnt[f"no_failing_selected_{rule}"] += bool(fail) and fail <= mv
                if c["part"] == "core" and v.get("share") is not None:
                    shares.append(v["share"])
            row = dict(cnt)
            row["pairs"] = len(cs)
            row["core_n"] = len(shares)
            if shares:
                row["share_median"] = round(float(np.median(shares)), 4)
                row["share_mean"] = round(float(np.mean(shares)), 4)
            d["per_project"][p] = row
            if missing:
                d["not_counted"][p] = dict(missing)
        D[tool] = d
    res = {"written": S.now(), "script_sha256": hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest(),
           "score_script_sha256": hashlib.sha256(open(S.__file__, "rb").read()).hexdigest(),
           "freeze": "results/b1c/freeze_20261224.json", "later_round_files": meta, "tools": D,
           "declared_not_run": {f"{t}/{p}": why for (t, p), why in NOT_RUN.items()}}
    json.dump(res, open(JS + ".new", "w"), indent=1, sort_keys=True)
    os.replace(JS + ".new", JS)
    write(res, projects)


def pct(x):
    return "-" if x is None else f"{100 * x:.1f}%"


def write(res, projects):
    L = ["# B1c: every tool, descriptive (25 December 2026)", "",
         "**Scoring rule: the visible rule is the main scoring (`missed_visible` empty: complete); the original rule "
         "(`missed` empty) is shown beside it in brackets.**", "",
         f"Written {res['written']} by `research/v2/b1c_other_tools_20261225.py run` (numbers: "
         "`score_other_tools_20261225.json`). The separate dated file declared in SCORE_20261224.md: descriptive only, "
         "**no statistical test; H1 and H2 are not recomputed** (they stand as scored once in SCORE_20261224.md); no "
         "scored row changed. ValueRTS, testmon and the traditional rule: the scored rows of FREEZE_20261224.md "
         "(checked against the freeze line by line). The other tools: the later rounds' rows as they are now "
         "(more.jsonl, tools-nrek.jsonl; their frozen prefix checked unchanged), per pair the last ok row of the tool, "
         "as the scoring chose them. Definitions are the scoring's. Rows from the cloud machine: no timing claim.", "",
         "Breaking pairs: complete and no failing test selected (every failing test missed). Core pairs: share of test "
         "time, median / mean.", "",
         "| tool | pairs finished (of 657) | breaking n | complete | no failing test selected | core n | share median / mean |",
         "|---|---|---|---|---|---|---|"]
    for tool, d in res["tools"].items():
        a = d["per_project"]["all"]
        L.append(f"| {d['name']} | {a.get('pairs_finished', 0)} | {a.get('breaking_visible', 0)} | "
                 f"{a.get('complete_visible', 0)} ({a.get('complete_original', 0)}) | "
                 f"{a.get('no_failing_selected_visible', 0)} ({a.get('no_failing_selected_original', 0)}) | "
                 f"{a.get('core_n', 0)} | {pct(a.get('share_median'))} / {pct(a.get('share_mean'))} |")
    L += ["", "## Where each tool did not run, and why", "",
          "Per project: pairs without a counted entry, by cause (from the rows: no row = not run; otherwise the row's "
          "error or status as written). Declared decisions are named.", ""]
    for tool, d in res["tools"].items():
        nc = d["not_counted"]
        L.append(f"**{d['name']}**: " + ("every pair of every project counted." if not nc else ""))
        for p in projects:
            if p in nc:
                why = "; ".join(f"{k}: {v}" for k, v in sorted(nc[p].items(), key=lambda x: -x[1]))
                dec = res["declared_not_run"].get(f"{tool}/{p}")
                pp = d["per_project"][p]
                L.append(f"- {p}: {pp.get('pairs_finished', 0)} of {pp['pairs']} counted; {why}" +
                         (f". Declared: {dec}" if dec else ""))
        L.append("")
    L += ["## Per project", "",
          "| tool | project | pairs finished | breaking n | complete | no failing test selected | core n | share median / mean |",
          "|---|---|---|---|---|---|---|---|"]
    for tool, d in res["tools"].items():
        for p in projects:
            a = d["per_project"][p]
            L.append(f"| {d['name']} | {p} | {a.get('pairs_finished', 0)} of {a['pairs']} | {a.get('breaking_visible', 0)} | "
                     f"{a.get('complete_visible', 0)} ({a.get('complete_original', 0)}) | "
                     f"{a.get('no_failing_selected_visible', 0)} ({a.get('no_failing_selected_original', 0)}) | "
                     f"{a.get('core_n', 0)} | {pct(a.get('share_median'))} / {pct(a.get('share_mean'))} |")
    L += ["", "## Later-round files read", "", "| file | rows | bytes (frozen prefix) | sha256 |", "|---|---|---|---|"]
    for f, m in sorted(res["later_round_files"].items()):
        if m.get("exists") is False:
            L.append(f"| {f} | absent | | |")
        else:
            L.append(f"| {f} | {m['rows']} | {m['bytes']} ({m['frozen_bytes']}) | {m['sha256'][:16]} |")
    open(MD + ".new", "w").write("\n".join(L) + "\n")
    os.replace(MD + ".new", MD)
    print(MD)
    print(JS)


if __name__ == "__main__":
    main()
