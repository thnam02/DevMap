"""v26_unset_check.py (user, 2026-12-18): Track E's "v2.6.0" column runs as a user runs the tool, PROVISO_FIX unset at
the tagged commit (results/v26/release.json: v2.6.0 -> null; v26_rerun.env_of removes the variable). On the first
finished project this compares, row by row and scenario by scenario, Track E's selections (unset) with a throwaway
Track E run whose release names the default set explicitly (PROVISO_FIX=F1,F3,F5,F6; V26E_TEST_OUT, rows marked test,
never counted). Both the "v2.6.0" and the "check" selections are compared.

  python v26_unset_check.py BENCH PROJECT EXPLICIT_WORK   -> results/v26/unset_vs_explicit_<project>.json
EXPLICIT_WORK: the throwaway run's <V26E_TEST_OUT>/work. Any difference: exit 3 (Track E stops; the user decides)."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")


def main(bench, project, explicit_work):
    a_dir = os.path.join(W, "v26rerun", bench, project)
    b_dir = os.path.join(explicit_work, bench, project)
    n, same, diff = 0, 0, []
    for d in sorted(os.listdir(a_dir)):
        for sc in ("S", "F", "R", "A"):
            a = os.path.join(a_dir, d, f"{sc}_selections.json")
            if not os.path.exists(a):
                continue
            b = os.path.join(b_dir, d, f"{sc}_selections.json")
            if not os.path.exists(b):
                diff.append({"id": d, "sc": sc, "why": "no selection in the explicit run"})
                continue
            x, y = json.load(open(a)), json.load(open(b))
            n += 1
            bad = [k for k in ("v2.6.0", "check") if x.get(k) != y.get(k)]
            if bad:
                diff.append({"id": d, "sc": sc, "why": "differs: " + ",".join(bad)})
            else:
                same += 1
    out = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "bench": bench, "project": project,
           "unset": "Track E (release.json v2.6.0: PROVISO_FIX null)", "explicit": "PROVISO_FIX=F1,F3,F5,F6",
           "items": len(os.listdir(a_dir)), "compared": n, "identical": same, "different": diff}
    p = os.path.join(HERE, "results", "v26", f"unset_vs_explicit_{project}.json")
    json.dump(out, open(p, "w"), indent=1)
    print(f"{project}: {n} item-scenarios compared, {same} identical, {len(diff)} different -> {p}")
    sys.exit(3 if diff else 0)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
