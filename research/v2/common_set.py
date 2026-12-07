"""(user, 2026-12-07) Read-only, from existing rows: misses per tool on the common set (the instances, pairs or cases
where every tool ran), for B1b, B1 and B3 -> results/COMMON_SET.md.

  python common_set.py

Each benchmark is counted as its own report counts it:
  B1b  results/b1b/rows.w*.jsonl (the stored rows, as b1b.py report): status ok, the inclusion rule (stored `inclusion`,
       else b1b.inclusion's rule: at most 10% failing at base, universe at least 5 s), at least one failing test (R).
  B1   results/b1/<project>/rows.w*.jsonl (maps format 23, any tool version, as b1.py report): status ok, the scenario
       present and not timed out, at least one failing test in that scenario; S and F separately.
  B3   results/b3/rows.w*.jsonl (as b3.py report): status ok, reproduced, instance included; scored by the row's `b3`
       summary (a tool whose own run crashed on a session-level collection failure "shows the error": not a miss).
A tool ran on an entry when its result has no `error` and no `did_not_run` (B3: when the row's `b3` summary has it).
A miss: at least one failing test not selected. ValueRTS v2.5.1: the stored rows of B1b and of most B1 projects were
written by earlier Proviso versions; the ValueRTS-only redo on v2.5.1 (valuerts-v2.5.1/rows.jsonl, on P's plain-run
universe) is given beside them on the same entries, where it has one.
"""
import collections
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
TOOLS = ["proviso", "traditional", "testmon", "namerts", "ekstap", "tdad"]
NAME = {"proviso": "ValueRTS", "traditional": "traditional", "testmon": "testmon", "namerts": "NameRTS",
        "ekstap": "EkstaP", "tdad": "TDAD"}
SETS = [("6 tools", TOOLS), ("5 tools (without NameRTS)", [t for t in TOOLS if t != "namerts"]),
        ("4 tools (without NameRTS and TDAD)", [t for t in TOOLS if t not in ("namerts", "tdad")])]
MAX_BASE_FAILING, MIN_UNIVERSE_S = 0.10, 5.0   # b1b.py's inclusion rule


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
        for r in jl(p):
            if keep(r):
                out[r["id"]] = r
    return out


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


# --------------------------------------------------------------------------------------------- entries
# entry: {"id", "repo", "ran": {tool: bool}, "missed": {tool: bool}, "why": {tool: reason}, "v251": bool|None}

def b1b_entries():
    rs = latest(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl")), lambda r: str(r.get("format", "")).startswith("23/"))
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
        out.append(entry(r["id"], r["repo"], r["R"]["tools"], v251(redo.get(r["id"]), "R")))
    return out


def v251(row, sc):
    """ValueRTS v2.5.1's miss on the redo row, None where there is none (or the scenario has no failing test there)."""
    if not row or row.get("status") != "ok" or not (row.get(sc) or {}).get("failing"):
        return None
    g = (row[sc].get("tools") or {}).get("proviso") or {}
    if "error" in g or g.get("did_not_run") or "missed" not in g:
        return None
    return bool(g["missed"])


def entry(i, repo, tools, v):
    e = {"id": i, "repo": repo, "ran": {}, "missed": {}, "why": {}, "v251": v}
    for t in TOOLS:
        g = tools.get(t)
        ok = isinstance(g, dict) and "error" not in g and not g.get("did_not_run") and "missed" in g
        e["ran"][t] = ok
        if ok:
            e["missed"][t] = bool(g["missed"])
        else:
            e["why"][t] = reason(g if isinstance(g, dict) else None)
    return e


def b1_entries(sc):
    out = []
    for d in sorted(glob.glob(os.path.join(RES, "b1", "*", ""))):
        p = os.path.basename(d.rstrip("/"))
        rs = latest(glob.glob(d + "rows.w*.jsonl"), lambda r: str(r.get("format", "")).startswith("23/"))
        rp = os.path.join(d, "valuerts-v2.5.1", "rows.jsonl")
        redo = latest([rp]) if os.path.exists(rp) else {}
        for r in rs.values():
            if r.get("status") != "ok" or sc not in r or r[sc].get("timeout") or not r[sc].get("failing"):
                continue
            own = str(r.get("format", "")).endswith("/2.5.1")
            v = v251(redo.get(r["id"]), sc) if r["id"] in redo else (v251(r, sc) if own else None)
            out.append(entry(r["id"], p, r[sc]["tools"], v))
    return out


def b3_entries():
    rs = latest(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl")), lambda r: r.get("b3_format") == 2)
    out = []
    for r in rs.values():
        if not (r.get("status") == "ok" and r.get("reproduced") and (r.get("inclusion") or {}).get("included")):
            continue
        s = r.get("b3") or {}
        e = {"id": r["id"], "repo": r["repo"], "ran": {}, "missed": {}, "why": {}, "v251": None,
             "session": r.get("collect_failure") == "session"}
        for t in TOOLS:
            if t in s and "all_broken_selected" in s[t]:
                e["ran"][t] = True
                e["missed"][t] = not s[t]["all_broken_selected"]
            else:
                e["ran"][t] = False
                e["why"][t] = reason(((r.get("A") or {}).get("tools") or {}).get(t))
        out.append(e)
    return out


# --------------------------------------------------------------------------------------------- tables

def common_table(es, unit, v251_note=True):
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
    if v251_note and any(e["v251"] is not None for e in es):
        cells = []
        for lab, ts, c in sets:
            vv = [e["v251"] for e in c if e["v251"] is not None]
            cells.append(f"{sum(vv)} of {len(vv)}" + (f" ({len(c) - len(vv)} without a v2.5.1 result)" if len(vv) < len(c) else ""))
        vv = [e["v251"] for e in es if e["v251"] is not None]
        cells.append(f"{sum(vv)} of {len(vv)}")
        L.append("| ValueRTS v2.5.1 (redo) | " + " | ".join(cells) + " |")
    return L + [""], sets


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


def main():
    L = ["# Misses per tool on the common set (B1b, B1, B3)", "",
         "Read-only, from the existing rows; no tool or test was run. Script: `research/v2/common_set.py`. *Common set*: "
         "the entries where every tool of the set ran (no error, no `did_not_run`), so all of them are scored on the same "
         "entries. Each cell: entries with at least one failing test not selected (a missed failure), with its share of "
         "the set. The last column gives each tool on every entry it ran on, as the reports do. ValueRTS v2.5.1 (redo): "
         "the frozen tool's ValueRTS-only redo on P's plain-run universe, on the same entries where it has a result; the "
         "ValueRTS row above it is the stored rows' own version (B1b: v2.3.2 rows and v2.5 rows; B1: per project).", ""]
    es = b1b_entries()
    L += ["## B1b: counted instances with a failing test", "",
          "As results/b1b/report.md counts them (the stored rows, inclusion rule, scenario R).", ""]
    t, _ = common_table(es, "instances")
    L += t + ["### Instances a tool did not run on (by repository and reason)", ""] + not_run(es, "instances")
    for sc, lab in (("S", "behaviour change"), ("F", "full commit")):
        es = b1_entries(sc)
        L += [f"## B1, scenario {sc} ({lab}): breaking pairs", "",
              "As results/b1/report.md counts them (every project's stored rows; pairs with at least one failing test in the "
              "scenario).", ""]
        t, _ = common_table(es, "pairs")
        L += t + [f"### Pairs a tool did not run on, scenario {sc}", ""] + not_run(es, "pairs")
    es = b3_entries()
    ses = sum(e["session"] for e in es)
    L += ["## B3: counted cases", "",
          f"As results/b3/report.md counts them (reproduced cases of included instances; every one breaks a test). {ses} "
          "are session-level collection failures, where a tool whose own run crashed on the collection error is scored as "
          "showing it (not a miss).", ""]
    t, _ = common_table(es, "cases", v251_note=False)
    L += t + ["### Cases a tool did not run on (by repository and reason)", ""] + not_run(es, "cases")
    out = os.path.join(RES, "COMMON_SET.md")
    open(out + ".tmp", "w").write("\n".join(L) + "\n")
    os.replace(out + ".tmp", out)
    print(out)


if __name__ == "__main__":
    main()
