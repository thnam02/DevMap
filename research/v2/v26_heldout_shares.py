"""v26_heldout_shares.py (user, 2026-12-19, reporting only): held-out, Track E's three columns (v2.5.1 stored, v2.6.0
default, v2.6.0 default + order-in-file), mean and median share of test time per project and overall, on all pairs and
with release-merge pairs left out. Rows and pairing as v26_report.py (every scenario row S and F of a pair with both
Track E rows); release-merge pairs as stats_ab.release_merge (PLAN 4, 3.4: `merge` true and the commit subject names a
release branch or tag; copied here because stats_ab needs its own environment). Nothing is chosen from these figures.
(user, 2026-12-19) Beside the three ValueRTS columns: testmon, NameRTS, EkstaP and the traditional rule, from the same
v2.5.1 rows (their entries are not redone by Track E), on the same scenario rows; a row whose entry for a tool did not
run counts for the others only (the n per tool is given).

  python v26_heldout_shares.py   (venv-v26, cwd ~/devmap-v26/research/v2) -> results/v26/HELDOUT_SHARES.md"""
import glob
import os
import re
import statistics
import subprocess
import sys
import time

sys.path.insert(0, os.getcwd())
import v26_report as R  # noqa: E402

W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
RELEASE_RE = re.compile(r"release", re.I)
_CLONES = {}
OTHERS = ["testmon", "namerts", "ekstap", "traditional"]
OTHER_NAME = {"testmon": "testmon", "namerts": "NameRTS", "ekstap": "EkstaP", "traditional": "traditional rule"}


def release_merge(project, commit, row):
    if not row.get("merge"):
        return False
    if project not in _CLONES:
        cand = [os.path.join(W, project, "src")] + sorted(glob.glob(os.path.join(W, project, "trees", "*")))
        _CLONES[project] = next((c for c in cand if os.path.exists(os.path.join(c, ".git"))), None)
    d = _CLONES[project]
    if not d:
        return None
    s = subprocess.run(["git", "-C", d, "log", "-1", "--format=%s", commit], capture_output=True, text=True).stdout.strip()
    return bool(RELEASE_RE.search(s)) if s else None


def main():
    src = R.sources()["heldout"]
    acc = {}   # (project or "all", subset) -> {col: [shares]}
    counts = {}
    for p, old in sorted(src.items()):
        new = {n: R.reruns("heldout", p, d) for n, d in R.COLS if d}
        ids = sorted(i for i in old if all(i in new[n] for n in new) and R._counted("heldout", old[i]))
        for i in ids:
            rm = release_merge(p, old[i].get("commit") or i, old[i])
            counts.setdefault(p, [0, 0, 0])
            counts[p][0] += 1
            counts[p][1] += rm is True
            counts[p][2] += rm is None
            for name, d in R.COLS:
                r = old[i] if d is None else new[name][i]
                for sc in R._scs("heldout", old[i]):
                    ts = r[sc]["tools"]["proviso"].get("time_share", 0)
                    for key in ((p, "all"), ("all", "all")) + (((p, "norm"), ("all", "norm")) if rm is not True else ()):
                        acc.setdefault(key, {}).setdefault(name, []).append(ts)
            for sc in R._scs("heldout", old[i]):
                for t in OTHERS:
                    e = (old[i][sc].get("tools") or {}).get(t)
                    if not isinstance(e, dict) or "error" in e or e.get("did_not_run") or e.get("time_share") is None:
                        continue
                    for key in ((p, "all"), ("all", "all")) + (((p, "norm"), ("all", "norm")) if rm is not True else ()):
                        acc.setdefault(key, {}).setdefault(t, []).append(e["time_share"])
    f = lambda v: "–" if not v else f"{100 * statistics.mean(v):.1f} / {100 * statistics.median(v):.1f}"
    L = ["# Held-out: share of test time in Track E's three columns (reporting only)", "",
         f"Written {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} by `research/v2/v26_heldout_shares.py` (user, "
         "2026-12-19). Mean / median share of test time, %, over every scenario row (S and F) of the pairs with both "
         "Track E rows, as V26_RESULTS.md. Release-merge pairs: `merge` true and the commit subject names a release "
         "branch or tag (stats_ab.py, PLAN 4, 3.4). Nothing about the tool is chosen because of these figures.", ""]
    for sub, title in (("all", "All pairs"), ("norm", "Release-merge pairs left out")):
        L += [f"## {title}", "", "| Project | Pairs | Scenario rows | " + " | ".join(f"ValueRTS {n}" for n, _ in R.COLS)
              + " | " + " | ".join(OTHER_NAME[t] for t in OTHERS) + " |",
              "|---|---|---|" + "---|" * (len(R.COLS) + len(OTHERS))]
        for p in sorted(counts) + ["all"]:
            c = [sum(x[k] for x in counts.values()) for k in range(3)] if p == "all" else counts[p]
            pairs = c[0] - (c[1] if sub == "norm" else 0)
            v = acc.get((p, sub), {})
            L.append(f"| {'**all**' if p == 'all' else p} | {pairs} | {len(v.get('v2.5.1', []))} | "
                     + " | ".join(f(v.get(n)) for n, _ in R.COLS) + " | "
                     + " | ".join(f(v.get(t)) + ("" if len(v.get(t) or []) == len(v.get("v2.5.1") or []) else
                                                 f" (n {len(v.get(t) or [])})") for t in OTHERS) + " |")
        L.append("")
    unk = sum(x[2] for x in counts.values())
    L.append(f"Release-merge pairs: {sum(x[1] for x in counts.values())} of {sum(x[0] for x in counts.values())}"
             + (f"; subject unreadable on {unk} merge pairs (kept)" if unk else "") + ".")
    out = os.path.join(R.RES, "v26", "HELDOUT_SHARES.md")
    open(out + ".new", "w").write("\n".join(L) + "\n")
    os.replace(out + ".new", out)
    print("\n".join(L))


if __name__ == "__main__":
    main()
