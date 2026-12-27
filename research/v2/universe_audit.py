"""Read-only audit (2026-11-28): the universe from P's plain run against the universe from ValueRTS's map, on every
finished B1 pair and B1b instance; and the failing tests each scenario dropped as "new tests".

  universe (rows):  PL.universe_of(map, failing at P) = tests in the map, minus tests failing at P (and tests of test
                    files that fail to collect at P)
  universe (plain): tests with an outcome in P's plain run (base_outcomes.json), with the same filter
Dropped "new tests": a test failing in the scenario's run (S_outcomes / F_outcomes; B1b: R_outcomes) that passed the
filter but is not in the row's universe (and is not a file-level entry of a file with tests there) is left out of the
ground truth unconfirmed (b1.scenario / b1b.run_instance). If it had an outcome at P, it existed at P: a ground-truth
error. Rows keep only counts per tool (no selection sets), so which tools would have selected it cannot be read back
for testmon, NameRTS, EkstaP and TDAD; ValueRTS and traditional select from the map, which lacks it.

  python research/v2/universe_audit.py     # writes results/UNIVERSE_AUDIT.md"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402

B1_PROJECTS = ("sqlglot", "pygments", "datasette", "loguru", "pvlib", "pylint", "seaborn", "sympy")


def _param_base(n):
    return re.sub(r"\[.*\]$", "", n)


def reasons(only, other, cov, base, side):
    """{test: reason} for tests found on one side only."""
    other_base = {_param_base(n) for n in other}
    other_files = {n.split("::", 1)[0] for n in other}
    out = {}
    for n in sorted(only):
        v = cov.get(n) if isinstance(cov.get(n), dict) else {}
        if side == "map" and v.get("unrecorded"):
            out[n] = "marked unrecorded in the map (its file timed out or crashed under the recorder)"
        elif "[" in n and _param_base(n) in other_base:
            out[n] = "parametrised id differs between the two runs"
        elif n.split("::", 1)[0] not in other_files:
            out[n] = ("its test file has no test in the map (collection differs under the recorder)" if side == "plain"
                      else "its test file has no outcome in the plain run (collected only under the recorder)")
        elif "::" not in n:
            out[n] = "file-level entry"
        else:
            out[n] = "collected in one run only (same file present in both)"
    return out


def audit_one(d, scen_files):
    cov = PL.jload(os.path.join(d, "covmap.json"))
    base = PL.jload(os.path.join(d, "base_outcomes.json"))
    if not cov or not base:
        return {"error": "no map or no base outcomes"}
    bf = PL.failing(base)
    ok = PL.ok_filter(bf)
    u_map = PL.universe_of(cov, bf)
    u_plain = {n for n in base if ok(n)}
    only_plain, only_map = u_plain - u_map, u_map - u_plain
    res = {"plain": len(u_plain), "map": len(u_map), "only_plain": reasons(only_plain, u_map, cov, base, "plain"),
           "only_map": reasons(only_map, u_plain, cov, base, "map"), "dropped": {}}
    files = b1._files(u_map)
    for sc, fn in scen_files:
        outc = PL.jload(os.path.join(d, fn))
        if outc is None:
            continue
        fails = sorted(n for n in PL.failing(outc) if ok(n))
        new = [n for n in fails if n not in u_map and not ("::" not in n and n in files)]
        res["dropped"][sc] = [{"test": n, "outcome_at_P": n in base,
                               "passed_at_P": bool(base.get(n, [False])[0]) if n in base else None} for n in new]
    return res


def main():
    L = ["# Universe audit: P's plain run against ValueRTS's map", "",
         __doc__.split("\n\n")[0].replace("Read-only audit (2026-11-28): ", "Read-only audit (2026-11-28) of "), "",
         "- **universe (rows)**: tests in the map minus tests failing at P (and tests of files that fail to collect "
         "at P), `PL.universe_of`.",
         "- **universe (plain)**: tests with an outcome in P's plain run (`base_outcomes.json`), same filter.",
         "- **dropped**: failing tests of a scenario left out of the ground truth as \"new tests\" (not in the "
         "row's universe); **existed at P** = it had an outcome in P's plain run: a ground-truth error.",
         "- Rows store per tool only counts, the missed tests and the skipped counts, not the selected tests: "
         "which of testmon, NameRTS, EkstaP and TDAD would have selected a dropped test cannot be read back; "
         "ValueRTS and traditional select from the map, which lacks it; run_all runs it.", "",
         "| Set | Project | Pair | Universe (plain) | Universe (rows) | Identical | Only in plain | Only in map | "
         "Dropped failing tests (S/F/R) | Of which existed at P |", "|---|---|---|---|---|---|---|---|---|---|"]
    detail, gt, n_pairs, n_ident, errs = [], [], 0, 0, []
    items = []
    for name in B1_PROJECTS:
        b1.use(name)
        for r in sorted((r for r in b1.rows(name).values() if r.get("status") == "ok"), key=lambda r: r["rank"]):
            items.append(("B1", name, r["id"][:10], os.path.join(PL.WORK, "b1", r["id"][:12]),
                          [("S", "S_outcomes.json"), ("F", "F_outcomes.json")]))
    import b1b as B
    for r in sorted((r for r in B.rows().values() if r.get("status") == "ok"), key=lambda r: r["id"]):
        items.append(("B1b", r["repo"], r["id"].rsplit("-", 1)[1],
                      os.path.join(PL.BASE_WORK, f"b1b-{r['repo']}", "b1b", r["id"]), [("R", "R_outcomes.json")]))
    for kind, proj, pid, d, scen in items:
        a = audit_one(d, scen)
        if "error" in a:
            errs.append((kind, proj, pid, a["error"]))
            continue
        n_pairs += 1
        ident = not a["only_plain"] and not a["only_map"]
        n_ident += ident
        drop = {sc: v for sc, v in a["dropped"].items()}
        existed = [(sc, x) for sc, v in drop.items() for x in v if x["outcome_at_P"]]
        L.append(f"| {kind} | {proj} | {pid} | {a['plain']} | {a['map']} | {'yes' if ident else 'no'} | "
                 f"{len(a['only_plain'])} | {len(a['only_map'])} | "
                 f"{'/'.join(str(len(drop.get(s, []))) for s in [x for x, _ in scen])} | {len(existed)} |")
        if not ident:
            detail.append((kind, proj, pid, a))
        for sc, x in existed:
            gt.append((kind, proj, pid, sc, x))
    L += ["", f"## Summary", "",
          f"- Pairs/instances audited: {n_pairs} ({len(errs)} without map or outcomes"
          + (": " + ", ".join(f"{k} {p} {i}" for k, p, i, _ in errs[:10]) if errs else "") + ").",
          f"- Universes identical: {n_ident} of {n_pairs}.",
          f"- Ground-truth errors (a dropped failing test that had an outcome at P): {len(gt)}.", ""]
    L += [f"## Pairs where the universes differ ({len(detail)})", ""]
    for kind, proj, pid, a in detail:
        L.append(f"### {kind} {proj} {pid}: {len(a['only_plain'])} only in the plain run, {len(a['only_map'])} only "
                 f"in the map")
        for side in ("only_plain", "only_map"):
            for n, why in list(a[side].items())[:40]:
                L.append(f"- {side.replace('_', ' ')}: `{n}`: {why}")
            if len(a[side]) > 40:
                L.append(f"- ... {len(a[side]) - 40} more {side.replace('_', ' ')}")
        L.append("")
    L += [f"## Ground-truth errors ({len(gt)})", ""]
    if gt:
        L += ["| Set | Project | Pair | Scenario | Test | Passed at P | Tools that would have selected it |",
              "|---|---|---|---|---|---|---|"]
        for kind, proj, pid, sc, x in gt:
            L.append(f"| {kind} | {proj} | {pid} | {sc} | `{x['test']}` | {x['passed_at_P']} | run_all; ValueRTS and "
                     "traditional: no (not in the map); testmon, NameRTS, EkstaP, TDAD: not stored |")
    else:
        L.append("None.")
    out = os.path.join(HERE, "results", "UNIVERSE_AUDIT.md")
    open(out, "w").write("\n".join(L) + "\n")
    print("\n".join(L[-12:]))
    print(f"SUMMARY pairs {n_pairs} identical {n_ident} differ {len(detail)} gt_errors {len(gt)} errors {len(errs)}")


if __name__ == "__main__":
    main()
