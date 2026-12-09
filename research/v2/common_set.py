"""(user, 2026-12-07; scoring corrected 2026-12-08) Read-only, from existing rows: misses per tool on the common set (the
instances, pairs or cases where every tool ran), for B1b, B1 and B3 -> results/COMMON_SET.md.

  python common_set.py

Scored as the reported tables score (SCORING_VISIBLE.md, the reports):
  B1b, B1  the visible rule: a tool's entry misses when its `missed_visible` is not empty (a file-level failure, a test
           file that fails to import or collect, is caught when the tool's own run of its selection shows the error).
           An entry without `missed_visible` (a row not annotated yet) is scored by `missed`, the original rule, and
           counted in the file. testmon's entries are the stored rows as corrected in place on 2026-12-05 (the dropped
           -m option, the 5 re-recorded pytest instances; superseded.jsonl keeps the old rows).
  B3       the visible rule, as results/b3/report.md (2026-12-09): a file-level failure from the tool's
           `missed_visible` (visible.b3_missed_visible); a session-level one from the row's `b3` summary (a tool whose
           own run crashed on the collection failure shows the error: not a miss).
ValueRTS: the v2.5.1 result wherever there is one: the ValueRTS-only redo on v2.5.1 (valuerts-v2.5.1/rows.jsonl, same
failing tests) where it exists, else the row's own entry when the row was written by v2.5.1; elsewhere the stored row's
version, listed in the file (B1 sympy: v2.3; B1b: the instances without a redo row). The other tools: the stored rows.
Rows are loaded as the reports load them (maps format 23, any tool version; B1b: the inclusion rule, scenario R; B1:
every ok pair, the scenario not timed out; B3: reproduced cases of included instances).
A tool ran on an entry when its result has no `error` and no `did_not_run` (B3: when the row's `b3` summary has it).
"""
import collections
import sys as _sys
import glob
import json
import os
import re

_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visible as V  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
TOOLS = ["proviso", "traditional", "testmon", "namerts", "ekstap", "tdad"]
NAME = {"proviso": "ValueRTS", "traditional": "traditional", "testmon": "testmon", "namerts": "NameRTS",
        "ekstap": "EkstaP", "tdad": "TDAD"}
SETS = [("6 tools", TOOLS), ("5 tools (without NameRTS)", [t for t in TOOLS if t != "namerts"]),
        ("4 tools (without NameRTS and TDAD)", [t for t in TOOLS if t not in ("namerts", "tdad")])]
MAX_BASE_FAILING, MIN_UNIVERSE_S = 0.10, 5.0   # b1b.py's inclusion rule
REPORTED_B1 = "results/SCORING_VISIBLE.md (written 2026-12-05 16:23Z)"


def jl(path):
    out = []
    for line in open(path):
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def latest(paths, keep=lambda r: True):
    out = {}
    for p in sorted(paths):
        if os.path.exists(p):
            for r in jl(p):
                if keep(r):
                    out[r["id"]] = r
    return out


def fmt23(r):
    return str(r.get("format", "")).split("/")[0] == "23"


def short(repo):
    return repo.split("__", 1)[-1]


def ident(i):
    if re.fullmatch(r"[0-9a-f]{40}", i):
        return i[:12]
    inst, _, case = i.partition("::")
    return inst.split("__", 1)[-1] + (f" {case.split('/', 1)[-1][:40]}" if case else "")


def reason(g):
    if g is None:
        return "no result for the tool"
    if g.get("did_not_run"):
        s = str(g["did_not_run"])
        s = s.replace("tool did not run: ", "")
        return s if len(s) < 170 else s[:167] + "..."
    s = str(g.get("error"))
    m = re.match(r"(\w+)\((['\"])(.*)", s, re.S)   # an exception's repr: its message, without the log tail after ": "
    if m:
        s = f"{m.group(1)}: " + m.group(3).split(": ", 1)[0].rstrip("'\")").replace("\\'", "'")
    return s if len(s) < 170 else s[:167] + "..."


def version(r):
    return str((r.get("proviso") or {}).get("version") or str(r.get("format", "")).partition("/")[2] or "?")


# --------------------------------------------------------------------------------------------- entries
# entry: {"id", "repo", "ran": {tool: bool}, "missed": {tool: bool}, "why": {tool: reason}, "as_a": {tool},
#         "vsrc": where ValueRTS's result comes from}

def entry(i, repo, tools, v251=None, vsrc=None):
    """v251: ValueRTS v2.5.1's entry from the redo (used in place of the stored one); vsrc: its source label."""
    e = {"id": i, "repo": repo, "ran": {}, "missed": {}, "why": {}, "as_a": set(), "vsrc": vsrc}
    for t in TOOLS:
        g = v251 if (t == "proviso" and v251 is not None) else tools.get(t)
        ok = isinstance(g, dict) and "error" not in g and not g.get("did_not_run") and "missed" in g
        e["ran"][t] = ok
        if ok:
            if "missed_visible" in g:
                e["missed"][t] = bool(g["missed_visible"])
            else:
                e["missed"][t] = bool(g["missed"])
                e["as_a"].add(t)
        else:
            e["why"][t] = reason(g if isinstance(g, dict) else None)
    return e


def redo_entry(row, sc, failing):
    """The redo's ValueRTS entry for the scenario, when the redo row is ok and has the same failing tests."""
    if not row or row.get("status") != "ok" or not isinstance(row.get(sc), dict):
        return None
    if sorted(set(row[sc].get("failing") or [])) != sorted(set(failing)):
        return None
    return (row[sc].get("tools") or {}).get("proviso")


def b1b_entries():
    rs = latest(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl")), fmt23)
    redo = latest([os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")])
    out = []
    for r in rs.values():
        if r.get("status") != "ok" or "tools" not in r.get("R", {}):
            continue
        inc = r.get("inclusion")
        if inc is None:
            sh = (r.get("base_failing") or 0) / max(1, r.get("base_tests") or 1)
            inc = {"included": sh <= MAX_BASE_FAILING and (r.get("universe_s") or 0) >= MIN_UNIVERSE_S}
        if not inc.get("included") or not r["R"].get("failing"):
            continue
        g = redo_entry(redo.get(r["id"]), "R", r["R"]["failing"])
        src = "redo" if g is not None else ("own v2.5.1" if version(r) == "2.5.1" else f"stored v{version(r)}")
        out.append(entry(r["id"], r["repo"], r["R"]["tools"], g, src))
    return out


def b1_entries(sc):
    out = []
    for d in sorted(glob.glob(os.path.join(RES, "b1", "*", ""))):
        p = os.path.basename(d.rstrip("/"))
        rs = latest(glob.glob(d + "rows.w*.jsonl"), fmt23)
        redo = latest([os.path.join(d, "valuerts-v2.5.1", "rows.jsonl")])
        for r in rs.values():
            if r.get("status") != "ok" or sc not in r or r[sc].get("timeout") or not r[sc].get("failing"):
                continue
            g = redo_entry(redo.get(r["id"]), sc, r[sc]["failing"])
            src = "redo" if g is not None else ("own v2.5.1" if version(r) == "2.5.1" else f"stored v{version(r)}")
            out.append(entry(r["id"], p, r[sc]["tools"], g, src))
    return out


def b3_entries():
    rs = latest(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl")), lambda r: r.get("b3_format") == 2)
    out = []
    for r in rs.values():
        if not (r.get("status") == "ok" and r.get("reproduced") and (r.get("inclusion") or {}).get("included")):
            continue
        s = r.get("b3") or {}
        e = {"id": r["id"], "repo": r["repo"], "ran": {}, "missed": {}, "why": {}, "as_a": set(),
             "vsrc": "own v2.5.1" if version(r) == "2.5.1" else f"stored v{version(r)}",
             "session": r.get("collect_failure") == "session"}
        for t in TOOLS:
            if t in s and "all_broken_selected" in s[t]:
                e["ran"][t] = True
                mv = V.b3_missed_visible(r, t)   # (2026-12-09) the visible rule for file-level failures too
                e["missed"][t] = bool(mv) if mv is not None else not s[t]["all_broken_selected"]
            else:
                e["ran"][t] = False
                e["why"][t] = reason(((r.get("A") or {}).get("tools") or {}).get(t))
        out.append(e)
    return out


# --------------------------------------------------------------------------------------------- tables

def common_table(es, unit):
    L = []
    sets = [(lab, ts, [e for e in es if all(e["ran"][t] for t in ts)]) for lab, ts in SETS]
    L.append(f"All {unit} counted: {len(es)}. Common sets: " +
             "; ".join(f"{lab}: **{len(c)}**" for lab, ts, c in sets) + ".")
    L += ["", f"| Tool | " + " | ".join(f"{lab} ({len(c)})" for lab, _, c in sets) +
          f" | Every {unit[:-1] if unit.endswith('s') else unit} the tool ran on |",
          "|---|" + "---|" * (len(sets) + 1)]
    for t in TOOLS:
        cells = []
        for lab, ts, c in sets:
            if t not in ts:
                cells.append("–")
                continue
            m = sum(e["missed"][t] for e in c)
            cells.append(f"{m} ({100 * m / len(c):.1f}%)" if c else "–")
        own = [e for e in es if e["ran"][t]]
        m = sum(e["missed"][t] for e in own)
        cells.append(f"{m} of {len(own)} ({100 * m / max(1, len(own)):.1f}%)")
        L.append(f"| {NAME[t]} | " + " | ".join(cells) + " |")
    return L + [""], sets


def sources(es, unit):
    """Where ValueRTS's result comes from, and the entries scored by the original rule (no missed_visible yet)."""
    L = []
    by = collections.defaultdict(lambda: collections.Counter())
    for e in es:
        by[e["vsrc"]][short(e["repo"])] += 1
    parts = []
    for src in sorted(by, key=lambda s: (not s.startswith("redo"), not s.startswith("own"), s)):
        c = by[src]
        lab = {"redo": "the v2.5.1 redo", "own v2.5.1": "the row's own v2.5.1 entry"}.get(src, f"no v2.5.1 result, the "
                                                                                                f"stored row's {src[7:]}")
        parts.append(f"{lab}: {sum(c.values())} ({', '.join(f'{k} {n}' for k, n in sorted(c.items()))})")
    L.append(f"ValueRTS's result: " + "; ".join(parts) + ".")
    old = [e for e in es if e["vsrc"].startswith("stored")]
    if old and len(old) <= 12:
        L.append("Without a v2.5.1 result: " + ", ".join(f"`{ident(e['id'])}`" for e in old) + ".")
    asa = collections.defaultdict(list)
    for e in es:
        for t in e["as_a"]:
            asa[t].append(e)
    if asa:
        L += ["", "Entries without the visible rule's field yet (rows not annotated), scored by the original rule: "
              + "; ".join(f"{NAME[t]} {len(v)} (" + ", ".join(short(e["repo"]) + " `" + ident(e["id"]) + "`" for e in v)
                          + ")" for t, v in sorted(asa.items(), key=lambda kv: TOOLS.index(kv[0]))) + "."]
    return L + [""]


def not_run(es, unit):
    L = []
    for t in TOOLS:
        miss = [e for e in es if not e["ran"][t]]
        if not miss:
            continue
        L += [f"**{NAME[t]}**: did not run on {len(miss)} of {len(es)} {unit}.", ""]
        by = collections.defaultdict(list)
        for e in miss:
            by[(short(e["repo"]), e["why"][t])].append(e["id"])
        for (repo, why), ids in sorted(by.items(), key=lambda kv: (kv[0][0], -len(kv[1]))):
            L.append(f"- {repo}, {len(ids)}: {why}  \n  " + ", ".join(f"`{ident(i)}`" for i in sorted(ids)))
        L.append("")
    return L or ["Every tool ran on every one.", ""]


def b1_vs_reported(es):
    """The pairs counted here per project, against the reported tables' 107 (S) / 17 (F) breaking pairs."""
    c = collections.Counter(e["repo"] for e in es)
    return ", ".join(f"{p} {n}" for p, n in sorted(c.items()))


def main():
    L = ["# Misses per tool on the common set (B1b, B1, B3)", "",
         "**Scoring used** (the same as the reported tables, SCORING_VISIBLE.md and the reports):", "",
         "- B1b and B1: the **visible rule**. A tool misses an entry when at least one failing test is missed; a "
         "file-level failure (a test file that fails to import or collect) is caught when the tool's own run of its "
         "selection shows the error (ValueRTS, traditional, TDAD: a selected test of that file before the cut to the "
         "universe; NameRTS, EkstaP: the file is selected; testmon: the file was collected in its selection run). Field "
         "`missed_visible` of each tool's entry; an entry without it yet (row not annotated) is scored by the original "
         "rule and listed under its table.",
         "- testmon: the stored rows as corrected on 2026-12-05 (the dropped `-m` option on pylint, the 5 re-recorded "
         "pytest instances; the old rows are in superseded.jsonl).",
         "- ValueRTS: **v2.5.1** wherever there is a v2.5.1 result: the ValueRTS-only redo on v2.5.1 "
         "(`valuerts-v2.5.1/rows.jsonl`, same failing tests as the stored row) where it exists, else the row's own entry "
         "when v2.5.1 wrote the row. Where neither exists the stored row's version is used and named under each table "
         "(B1 sympy: v2.3; B1b: 6 pytest instances without a redo row). The other tools: the stored rows.",
         "- B3: the **visible rule**, as results/b3/report.md: a file-level failure from the tool's `missed_visible` "
         "(the row's stored `b3` summary was made by the original rule), a session-level one from the row's `b3` "
         "summary (a tool whose own run crashed on a session-level collection failure shows the error: not a miss). "
         "Every counted B3 row was written by v2.5.1.",
         "- B1 sphinx TDAD: 7 breaking pairs (S) whose TDAD entry was `OSError(28, 'No space left on device')` (the "
         "disk was full when they ran) were rerun static on 2026-12-07 18:46Z (tdad_disk_rerun.py; index at P, cap 50, "
         "no test run) and their rows updated (S and F); sympy's TDAD stays \"did not complete\". TDAD's index is built "
         "by 4 parallel workers in completion order, so its top 50 can differ between builds: on 2 of the 7 pairs the "
         "three runs differed (5e0b3ef9e17b: 1 or 3 tests missed; 4c89a82c1db1: 0 or 4), with 4 of 7 pairs missing "
         "in both complete runs (results/b1/sphinx/tdad_disk_rerun.json).",
         "",
         "The version scored by the stored/original rule, as first written on 2026-12-07, is kept as "
         "COMMON_SET_stored_scoring.md.", "",
         "Read-only, from the existing rows; no tool or test was run for this file. Script: `research/v2/common_set.py`. "
         "*Common set*: the entries where every tool of the set ran (no error, no `did_not_run`), so all of them are "
         "scored on the same entries. Each cell: entries with at least one failing test missed, with its share of the "
         "set. The last column gives each tool on every entry it ran on, as the reports do.", ""]
    es = b1b_entries()
    L += ["## B1b: counted instances with a failing test", "",
          "As results/b1b/report.md counts them (the stored rows, inclusion rule, scenario R).", ""]
    t, _ = common_table(es, "instances")
    L += t + sources(es, "instances") + ["### Instances a tool did not run on (by repository and reason)", ""] \
        + not_run(es, "instances")
    for sc, lab, rep in (("S", "behaviour change", 107), ("F", "full commit", 17)):
        es = b1_entries(sc)
        L += [f"## B1, scenario {sc} ({lab}): breaking pairs", "",
              "As results/b1/report.md counts them (every project's stored rows; pairs with at least one failing test in "
              f"the scenario). Pairs per project: {b1_vs_reported(es)}.", ""]
        if len(es) != rep:
            c = collections.Counter(e["repo"] for e in es)
            L += [f"{len(es)} pairs here against {rep} in the reported tables ({REPORTED_B1}): sqlalchemy and xarray "
                  "were still running when those were written and had no breaking pair there; here sqlalchemy has "
                  f"{c.get('sqlalchemy', 0)} and xarray {c.get('xarray', 0)}.", ""]
        t, _ = common_table(es, "pairs")
        L += t + sources(es, "pairs") + [f"### Pairs a tool did not run on, scenario {sc}", ""] + not_run(es, "pairs")
    es = b3_entries()
    ses = sum(e["session"] for e in es)
    L += ["## B3: counted cases", "",
          f"As results/b3/report.md counts them (reproduced cases of included instances; every one breaks a test). {ses} "
          "are session-level collection failures, where a tool whose own run crashed on the collection error is scored as "
          "showing it (not a miss).", ""]
    t, _ = common_table(es, "cases")
    L += t + ["### Cases a tool did not run on (by repository and reason)", ""] + not_run(es, "cases")
    out = os.path.join(RES, "COMMON_SET.md")
    open(out + ".tmp", "w").write("\n".join(L) + "\n")
    os.replace(out + ".tmp", out)
    print(out)


if __name__ == "__main__":
    main()
