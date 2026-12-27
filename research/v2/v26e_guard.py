"""v26e_guard.py (user, 2026-12-18): Track E's rows planned against rows written, per item.

v26_rerun.py logs an error on a row and goes on (exit 0), so an exit 0 does not mean every row was written. Planned:
the v2.5.1 rows Track E takes for the item (v26_rerun's own row lists: abl251.v251_rows for B1, heldout_rows, b1b_rows,
b3_rows; B1b and B3 items are one repository), less B1 and held-out rows with no scenario to redo (abl251._scs empty:
v26_rerun skips those by design). Written: ids present in both configurations' rows (v26_rerun.done_ids).

  python v26e_guard.py ITEM...      ITEM as v26e.sh gets it: "b1 pvlib", "heldout boto3", "b1b REPO", "b3 REPO"
                                    prints "<item>: written W of P planned" and the missing ids; exit 4 if W < P
  python v26e_guard.py all          every item (B1 and held-out per project, B1b and B3 per repository)
Run with venv-v26's python; imports v26_rerun from the Track E worktree (~/devmap-v26/research/v2)."""
import os
import sys

WE = os.path.expanduser("~/devmap-v26/research/v2")
sys.path.insert(0, WE)
os.chdir(WE)
import abl251 as A  # noqa: E402
import v26_rerun as R  # noqa: E402


def planned_written(bench, name):
    if bench == "b1":
        rows = A.v251_rows(name)
        plan = {k for k, r in rows.items() if A._scs(r)}
        done = R.done_ids("b1", name)
    elif bench == "heldout":
        rows = {k: r for k, (_, r) in R.heldout_rows(name).items()}
        plan = {k for k, r in rows.items() if A._scs(r)}
        done = R.done_ids("heldout", name)
    elif bench == "b1b":
        plan = {k for k, (_, r) in R.b1b_rows().items() if r["repo"] == name}
        done = R.done_ids("b1b", None)
    elif bench == "b3":
        plan = {k for k, (_, r) in R.b3_rows().items() if r["repo"] == name}
        done = R.done_ids("b3", None)
    else:
        raise SystemExit(f"unknown bench {bench}")
    return plan & done, plan


def items():
    for p in A.B1_ORDER:
        yield "b1", p
    for p in sorted(os.listdir(os.path.join(R.RES, "heldout", "b1"))):
        if os.path.isdir(os.path.join(R.RES, "heldout", "b1", p)):
            yield "heldout", p
    for repo in sorted({r["repo"] for _, r in R.b1b_rows().values()}):
        yield "b1b", repo
    for repo in sorted({r["repo"] for _, r in R.b3_rows().values()}):
        yield "b3", repo


def main(a):
    todo = list(items()) if a == ["all"] else [tuple(a[:2])]
    short = 0
    for bench, name in todo:
        w, p = planned_written(bench, name)
        miss = sorted(p - w)
        print(f"{bench} {name}: written {len(w)} of {len(p)} planned" + (f"; missing {len(miss)}: {' '.join(m[:40] for m in miss[:20])}" if miss and (w or a != ["all"]) else ""))
        if a != ["all"] and miss:
            short = 1
    sys.exit(4 if short else 0)


if __name__ == "__main__":
    if not sys.argv[1:]:
        sys.exit(__doc__)
    main(sys.argv[1:])
