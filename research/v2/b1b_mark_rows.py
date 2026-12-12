"""Mark the B1b rows already written (2026-11-28 decisions); run only while B1b is stopped (rows files are rewritten).
  python research/v2/b1b_mark_rows.py [--dry-run]
- inclusion: b1b.inclusion(row) on every row (at most 10% failing at base, universe at least 5 s; every tool alike);
- did_not_run: on R.tools.namerts / R.tools.ekstap when that tool's own initial pytest run (its log in nr-logs, matched by
  worker tree and the instance's time window) was interrupted at collection: kept, never counted;
- seaborn instances skipped because the test target `tests` did not exist at their commit are moved to
  superseded.jsonl (re-run with b1b.py's test-folder fallback)."""
import collections
import glob
import json
import os
import re
import sys
import nrlog   # (2026-12-12, user) stored logs may be gzip-compressed

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1b as B  # noqa: E402
import pipeline as PL  # noqa: E402

W = PL.BASE_WORK


def logs(repo):
    out = []
    for f in nrlog.glob(f"{W}/b1b-{repo}/nr-logs/NameBDP_trees/*.log"):
        start = float(re.search(r"_(\d+\.\d+)\.log$", f).group(1))
        txt = nrlog.open(f, errors="replace").read()
        m = re.search(r"trees/b1-(nr|ek)-w(\d+)", txt)
        if not m or not re.search(r"\n=+ [^=\n]* in [\d.]+s", txt):
            continue
        err = re.search(r"\nERROR (\S+) - ([^\n]{0,80})", txt)
        out.append({"start": start, "tool": "namerts" if m.group(1) == "nr" else "ekstap", "w": int(m.group(2)),
                    "interrupted": bool(re.search(r"Interrupted: \d+ errors? during collection", txt)),
                    "err": f"{err.group(1)}: {err.group(2)}" if err else ""})
    return out


def ends():
    """{instance: time of day (s) its row was written} from the worker logs."""
    out = {}
    for f in glob.glob(f"{W}/swe/b1b.w*.log"):
        for l in open(f, errors="replace"):
            m = re.match(r"(\d\d):(\d\d):(\d\d) (\S+__\S+-\d+) (ok|skip|error) ", l)
            if m:
                out[m.group(4)] = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
    return out


def main():
    dry = "--dry-run" in sys.argv
    lg = {}
    end = ends()
    stats = collections.Counter()
    moved = []
    for path in sorted(glob.glob(os.path.join(B.OUT, "rows.w*.jsonl"))):
        w = int(re.search(r"rows\.w(\d+)", path).group(1))
        keep = []
        for l in open(path):
            if not l.strip():
                continue
            r = json.loads(l)
            if r["repo"] == "mwaskom__seaborn" and r.get("status") == "skip" and "no outcomes" in (r.get("why") or ""):
                moved.append({"superseded": "superseded 2026-11-28: B1b's test target `tests` did not exist at this "
                                            "commit (tests in seaborn/tests); re-run with the test-folder fallback", **r})
                stats["seaborn skip superseded"] += 1
                continue
            r["inclusion"] = B.inclusion(r)
            stats["included" if r["inclusion"]["included"] else "excluded"] += 1
            tools = (r.get("R") or {}).get("tools") or {}
            if r.get("status") == "ok" and r["id"] in end:
                if r["repo"] not in lg:
                    lg[r["repo"]] = logs(r["repo"])
                e, secs = end[r["id"]], r.get("secs") or 0
                off = lambda x: ((x["start"] % 86400) - (e - secs) + 43200) % 86400 - 43200
                for tool in ("namerts", "ekstap"):
                    if tool not in tools or "error" in tools[tool]:
                        continue
                    c = [x for x in lg[r["repo"]] if x["tool"] == tool and x["w"] == w and -60 <= off(x) <= secs + 60]
                    if not c:
                        stats[f"{tool} log not matched"] += 1
                        continue
                    x = min(c, key=lambda x: abs(off(x)))
                    if x["interrupted"]:
                        tools[tool]["did_not_run"] = ("tool did not run: its pytest run was interrupted at collection"
                                                      + (f" ({x['err']})" if x["err"] else ""))
                        stats[f"{tool} did not run ({r['repo'].split('__')[1]})"] += 1
                    else:
                        tools[tool].pop("did_not_run", None)
                        stats[f"{tool} ran"] += 1
            keep.append(json.dumps(r) + "\n")
        if not dry:
            open(path, "w").writelines(keep)
    if moved and not dry:
        open(os.path.join(B.OUT, "superseded.jsonl"), "a").writelines(json.dumps(r) + "\n" for r in moved)
    for k, v in sorted(stats.items()):
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
