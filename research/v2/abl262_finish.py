"""abl262_finish.py (user, 2026-12-25): ABLATION_V262.md (and its summary) are written only when every lane has its
"finished" mark and the B1b merge check has passed; then once, overwriting any earlier report, with a header giving the
time and the lanes covered. abl262.py write and abl262_summary_1225.py write refuse unless called from here
(ABL262_FINAL=1).

Lanes and their finished marks (<PROVISO_WORK>/abl262parts/finished/<lane>, written here with the evidence):
  B1 <project>, 12   no ablation process for the project, and every v2.5.1 row has a record (a timed-out one counts)
  B3                 no B3 process, and abl262_lanes.sh's last line for the lane is "lane b3 exit 0"
  B1b main           no single-lane process, its last line "lane b1b exit 0", and abl262parts/merged
  B1b part <repo>    abl262parts/done-<repo> for every claimed repository
  B1b rebuilt-22     lanes/abl262_rebuilt.sh's "abl262_rebuilt: end" after "committed results/b1b/..."
B1b merge check: no instance with two records in results/b1b/ablation-v2.6.2.jsonl; every record of the part files and
of the admitted rebuilt file is in it; and every one of the 295 instances is exactly one of: a record there (a timed-out
one included), not reproducible (ABLATION_V262_PLAN.md section 3: 92 not run, rebuilt ones not admitted), or
not run (section 4: the 7 pytest instances); the three together 295.

  abl262_finish.py check          prints each lane's state and the merge check; exit 0 when all pass
  abl262_finish.py watch          every 2 min; when all pass: marks, the report, the summary, commits, push; then ends
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WORK = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
LOG = os.environ.get("V262_LOG", os.path.expanduser("~/proviso-logs/v262.log"))
PARTS = os.path.join(WORK, "abl262parts")
FIN = os.path.join(PARTS, "finished")
RES = os.path.join(HERE, "results")
PY = os.path.expanduser("~/proviso-work/venv-v26/bin/python")
SPY = os.path.expanduser("~/proviso-work/venv-stats/bin/python")
MAIN = os.path.join(RES, "b1b", "ablation-v2.6.2.jsonl")


def log(msg):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + f" abl262_finish: {msg}\n")


def running(pattern):
    return subprocess.run(["pgrep", "-f", pattern], capture_output=True).returncode == 0


def last_line(regex):
    r = subprocess.run(["grep", "-E", regex, LOG], capture_output=True, text=True)
    lines = r.stdout.strip().splitlines()
    return lines[-1] if lines else ""


def lines_of(p):
    import abl262_part as P
    return P.lines_of(p)


def not_reproducible():
    """{id: reason} of ABLATION_V262_PLAN.md section 3: the 92 not run, and rebuilt ones not admitted."""
    out = {}
    for l in open(os.path.join(WORK, "cfareplay", "b1b.jsonl")):
        if l.strip():
            r = json.loads(l)
            fr = r.get("fixed_commit_rebuilt")
            if fr and not fr.get("equal"):
                out[r["id"]] = ("not reproducible: the map's fixed commit is in no worker tree and the rebuild gives a "
                                "different commit id")
    import abl262_rebuilt as RB
    for i, ok, why, _ in RB.admit(dry=True) if os.path.exists(RB.run_file("pydata__xarray")) else []:
        if not ok:
            out[i] = f"not reproducible: default selection on the rebuilt tree differs from the stored default row ({why})"
    return out


NOT_RUN_REASON = "not run: the original pytest install for the instance's commit is no longer in uv's cache"
NOT_RUN = ["pytest-dev__pytest-11125", "pytest-dev__pytest-11143", "pytest-dev__pytest-11148", "pytest-dev__pytest-11160",
           "pytest-dev__pytest-11178", "pytest-dev__pytest-11217", "pytest-dev__pytest-8428"]   # plan section 4


def not_run():
    """{id: reason} of ABLATION_V262_PLAN.md section 4 (2026-12-25)."""
    return {i: NOT_RUN_REASON for i in NOT_RUN}


def lanes():
    """[(lane, finished, evidence)]"""
    import abl251 as A1
    import abl262 as A
    import abl262_part as P
    out = []
    for p in A.B1_ORDER:
        n = len(A1.v251_rows(p))
        d = len(A.done_ids("b1", p))
        busy = running(f"abl262.py b1 {p}$") or running(f"abl262_check.py run {p}$")
        out.append((f"B1 {p}", d >= n and not busy, f"{d} of {n} items with a record" + ("; running" if busy else "")))
    l3 = last_line(r"abl262_lanes: lane b3 exit")
    import abl262_b3split as B3S
    split3 = os.path.exists(B3S.QUEUE)
    m3 = os.path.exists(B3S.MERGED)
    out.append(("B3", (not running("abl262.py b3$")) and " exit 0 " in l3 and (m3 or not split3),
                (l3[:80] or "no exit line") + (("; parts merged" if m3 else "; not merged") if split3 else "")))
    for k in B3S.lanes():
        d3 = os.path.exists(os.path.join(B3S.Q, f"done-{k}"))
        f3 = os.path.exists(os.path.join(B3S.Q, f"failed-{k}"))
        out.append((f"B3 part lane {k}", d3 and not running(f"abl262_b3split.py run {k}$"),
                    "done" if d3 else ("failed again (records kept)" if f3 else "running")))
    l1 = last_line(r"abl262_lanes: lane b1b exit")
    merged = os.path.exists(os.path.join(PARTS, "merged"))
    out.append(("B1b main", (not running("abl262.py b1b$")) and " exit 0 " in l1 and merged,
                (l1[:80] or "no exit line") + ("; parts merged" if merged else "; not merged")))
    for r in P.claimed():
        done = os.path.exists(os.path.join(PARTS, f"done-{r}"))
        out.append((f"B1b part {r}", done, "done mark" if done else
                    ("failed mark" if os.path.exists(os.path.join(PARTS, f"failed-{r}")) else "running")))
    import abl262_b3rebuilt as B3R
    m3, c3 = os.path.exists(B3R.MERGED), os.path.exists(B3R.CLOSED)
    out.append(("B3 rebuilt-5", m3 or c3, "merged" if m3 else ("closed by the time bound" if c3 else "running")))
    le = last_line(r"abl262_rebuilt: (end|committed|merge of the rebuilt)")
    out.append(("B1b rebuilt-22", "abl262_rebuilt: end" in le and "committed" in last_line(r"abl262_rebuilt: (committed|merge)"),
                le[:90] or "running"))
    return out


B3_NOT_RUN = "not run: base commit in no B3 worker tree"


def b3_states():
    """{B3 case: reason} for the 5 of plan section 5 without a record in the B3 file: not reproducible / not run."""
    import abl262 as A
    import abl262_b3rebuilt as B3R
    have = set(A.records("b3", None))
    out = {}
    for c, (st, why) in B3R.states().items():
        if c in have:
            continue
        out[c] = why if st == "not reproducible" else B3_NOT_RUN
    return out


def b3_check():
    import abl262 as A
    import v26_rerun as R
    rows = R.b3_rows()
    have = set(A.records("b3", None))
    st = b3_states()
    left = sorted(set(rows) - have - set(st))
    inc = sum(1 for k in have | set(st) if (rows[k][1].get("inclusion") or {}).get("included"))
    ok = not left and len(have | set(st)) == len(rows) == 374 and inc == 322
    return ok, [f"B3: {len(have)} recorded + {sum(1 for v in st.values() if v.startswith('not reproducible'))} not "
                f"reproducible + {sum(1 for v in st.values() if v == B3_NOT_RUN)} not run = {len(have | set(st))} of "
                f"{len(rows)} items ({inc} of 322 counted cases)" + (f"; {len(left)} in no state, e.g. {left[:2]}" if left else "")]


def merge_check():
    """(passed, lines)"""
    import v26_rerun as R
    rows = R.b1b_rows()
    recs = lines_of(MAIN)
    ids = [i for i, _, _ in recs]
    msg, ok = [], True
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        ok = False; msg.append(f"instances with two records: {dup[:5]}")
    have = set(ids)
    for p in [os.path.join(PARTS, f) for f in os.listdir(PARTS) if f.startswith("b1b-") and f.endswith(".jsonl")]:
        miss = sorted({i for i, _, _ in lines_of(p)} - have)
        if miss:
            ok = False; msg.append(f"{os.path.basename(p)}: {len(miss)} records not merged")
    nr, nn = not_reproducible(), not_run()
    for a, b, what in ((have, set(nr), "recorded and not reproducible"), (have, set(nn), "recorded and not run"),
                       (set(nr), set(nn), "not reproducible and not run")):
        if a & b:
            ok = False; msg.append(f"{what}: {sorted(a & b)[:5]}")
    left = sorted(set(rows) - have - set(nr) - set(nn))
    if left:
        ok = False; msg.append(f"{len(left)} instances in none of the three states, e.g. {left[:3]}")
    tot = len(have | set(nr) | set(nn))
    if tot != len(rows) or len(rows) != 295:
        ok = False
    msg.append(f"{len(have)} recorded + {len(nr)} not reproducible + {len(nn)} not run = {tot} of {len(rows)}")
    return ok, msg


def coverage_lines():
    """The report's coverage section: covered out of planned per set, timed-out items, not-reproducible instances."""
    import abl251 as A1
    import abl262 as A
    import v26_rerun as R
    L = ["## Coverage: instances the ablation covers out of those planned (ABLATION_V262_PLAN.md)", "",
         "| Set | Planned | Covered | Timed out | Not reproducible | Not run |", "|---|---|---|---|---|---|"]
    timed = []

    def row(name, planned, recs, nr=0, nn=0):
        ok = [r for r in recs.values() if "error" not in r]
        to = [r for r in recs.values() if r.get("timed_out")]
        timed.extend((name, r) for r in to)
        L.append(f"| {name} | {planned} | {len(ok)} | {len(to)} | {nr} | {nn} |")
    for p in A.B1_ORDER:
        row(f"B1 {p}", len(A1.v251_rows(p)), A.records("b1", p))
    nr = not_reproducible()
    b1b = A.records("b1b", None)
    rows = R.b1b_rows()
    for repo in sorted({r["repo"] for _, r in rows.values()}):
        ids = {k for k, (_, r) in rows.items() if r["repo"] == repo}
        row(f"B1b {repo}", len(ids), {k: v for k, v in b1b.items() if k in ids}, sum(1 for k in nr if k in ids),
            sum(1 for k in not_run() if k in ids))
    row("B1b all", len(rows), b1b, len(nr), len(not_run()))
    b3rows = R.b3_rows()
    st3 = b3_states()
    b3 = A.records("b3", None)
    for repo in sorted({r["repo"] for _, r in b3rows.values()}):
        ids = {k for k, (_, r) in b3rows.items() if r["repo"] == repo}
        row(f"B3 {repo}", len(ids), {k: v for k, v in b3.items() if k in ids},
            sum(1 for k, v in st3.items() if k in ids and v.startswith("not reproducible")),
            sum(1 for k, v in st3.items() if k in ids and v == B3_NOT_RUN))
    row("B3 all", len(b3rows), b3, sum(1 for v in st3.values() if v.startswith("not reproducible")),
        sum(1 for v in st3.values() if v == B3_NOT_RUN))
    L += ["", "Timed out (2 h item limit; not in any table):", ""]
    L += [f"- {n}: `{r['id']}` (started {r.get('item_started')}, stopped {r.get('stopped')}; caches: "
          f"{', '.join((r.get('progress_caches') or [])[-4:]) or 'none'})" for n, r in timed] or ["- none"]
    L += ["", "B1b not reproducible (ABLATION_V262_PLAN.md section 3; not run or not admitted, in no table):", ""]
    by = {}
    for i, why in sorted(nr.items()):
        by.setdefault(why, []).append(i)
    for why, ii in by.items():
        L.append(f"- {why}: {len(ii)}: " + ", ".join(f"`{i}`" for i in ii))
    import abl262_b3rebuilt as B3R
    L += ["", "The 5 rebuilt B3 pytest cases (ABLATION_V262_PLAN.md section 5), each one's outcome:", ""]
    for k, (st, why) in B3R.states().items():
        if k in b3 and "error" not in b3[k]:
            out = "admitted (rebuilt commit id equals the base commit; default selection equals the stored default row)"
        elif k in st3:
            out = st3[k]
        else:
            out = f"{st} ({why})"
        L.append(f"- `{k}`: {out}")
    L += ["", "B1b not run (ABLATION_V262_PLAN.md section 4; in no table):", "",
          f"- {NOT_RUN_REASON}: {len(NOT_RUN)}: " + ", ".join(f"`{i}`" for i in NOT_RUN), ""]
    import abl262_part as P
    import abl262_b3split as B3S
    b1bp = sum(len(P.lines_of(P.part_file(r))) for r in P.claimed())
    b3p = {k: len(B3S.lines_of(B3S.part_file(k))) for k in B3S.lanes()}
    L += ["", "How the lanes ran (ABLATION_V262_PLAN.md sections 1-6):", "",
          "- B1: one lane per project (12).",
          f"- B1b: one lane, split by repository (section 1): part lane(s) for {', '.join(P.claimed()) or 'none'} "
          f"({b1bp} records), after a test on pallets__flask whose records were identical to the single lane's; "
          "merged in the serial order, no instance in two sources. The 22 exact rebuilds (section 3) ran in their own "
          "lane and were merged after admission.",
          "- B3: one lane until 2026-12-26 06:05Z; then its remaining sympy cases split by whole instance (section 6, "
          "user's go 2026-12-26), after a test on one finished case identical to the stored record with the clock "
          "fields at, selection_s and e2e_pct ignored: the single lane (restarted once, at a case boundary) and "
          f"{len(b3p)} part lanes ({', '.join(f'lane {k}: {n}' for k, n in b3p.items())} records), merged in the "
          "serial order, no case in two sources, every part record in the merged file. The 5 rebuilt pytest cases "
          "(section 5) ran in their own lane.",
          "- Every lane: nice 19, idle I/O, one CPU, the 2 h item limit."]
    return L


def check():
    ls = lanes()
    for n, ok, ev in ls:
        print(f"{'finished' if ok else 'not yet  '} {n}: {ev}")
    mok, msg = merge_check()
    print(f"B1b merge check {'passed' if mok else 'not passed'}: " + "; ".join(msg))
    bok, bmsg = b3_check()
    import abl262_b3split as B3S
    sok, smsg = B3S.merge_check()
    bok, bmsg = bok and sok, bmsg + [smsg]
    print(f"B3 check {'passed' if bok else 'not passed'}: " + "; ".join(bmsg))
    return all(ok for _, ok, _ in ls) and mok and bok, ls, msg + bmsg


def finish():
    ls0 = lanes()
    if all(ok for n, ok, _ in ls0 if n != "B3 rebuilt-5") and not dict((n, ok) for n, ok, _ in ls0)["B3 rebuilt-5"]:
        import abl262_b3rebuilt as B3R
        if all(st != "pending" for st, _ in B3R.states().values()) and os.path.exists(B3R.ADM):
            # every case has its outcome: the admitted ones are merged now (not left to the time bound's race)
            if B3R.merge() == 0:
                c = subprocess.run("flock /tmp/abl262-git.lock sh -c 'git -c user.name=thnam02 -c user.email="
                                   "tranhainam187@gmail.com commit -q -m \"results/b3/ablation-v2.6.2.jsonl: the "
                                   "admitted rebuilt B3 pytest cases merged (abl262_b3rebuilt.py, ABLATION_V262_PLAN.md "
                                   "section 5)\" -- results/b3/ablation-v2.6.2.jsonl'", shell=True, cwd=HERE,
                                   capture_output=True, text=True)
                log(f"B3 rebuilt-5 merged by the finisher ({'committed' if c.returncode == 0 else 'commit FAILED'})")
        elif B3R.close():   # plan section 5's time bound: every other lane has ended
            log("B3 rebuilt-5 closed by the time bound: its cases not merged are listed as not run")
    ok, ls, msg = check()
    if not ok:
        return False
    os.makedirs(FIN, exist_ok=True)
    for n, _, ev in ls:
        open(os.path.join(FIN, n.replace(" ", "_")), "w").write(ev + "\n")
    head = os.path.join(PARTS, "report_header.txt")
    with open(head, "w") as fh:
        fh.write(f"Final write {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())}, after every lane's finished mark and "
                 f"the B1b merge check ({'; '.join(msg)}). Lanes covered: " + ", ".join(n for n, _, _ in ls) + ".\n")
        fh.write("selection_s and e2e_pct in the ablation records were taken with parallel lanes; not a timing. No "
                 "table here uses them as a time (ABLATION_V262_PLAN.md section 6).\n")
    env = dict(os.environ, ABL262_FINAL="1", ABL262_HEADER=head, PROVISO_WORK=WORK)
    r1 = subprocess.run(["nice", "-n", "19", PY, "abl262.py", "write"], cwd=HERE, env=env, capture_output=True, text=True)
    r2 = subprocess.run(["nice", "-n", "19", SPY, "abl262_summary_1225.py", "write"], cwd=HERE, env=env,
                        capture_output=True, text=True)
    log(f"report written (abl262.py write exit {r1.returncode}, summary exit {r2.returncode})")
    for r in (r1, r2):
        if r.returncode:
            log("write failed: " + (r.stderr or r.stdout)[-400:].replace("\n", " | "))
            return True
    for path, why in (("results/ABLATION_V262.md", "RQ2 ablation on proviso-v2.6.2, final write after every lane "
                       "finished and the B1b merge check passed (abl262_finish.py)"),
                      ("results/stats/ablation_v262_summary.json", "abl262_summary_1225.py write, final (abl262_finish.py)"),
                      ("results/ABLATION_V262_SUMMARY.md", "abl262_summary_1225.py write, final (abl262_finish.py)")):
        c = subprocess.run(f"flock /tmp/abl262-git.lock sh -c 'git add -- {path} && git -c user.name=thnam02 "
                           f"-c user.email=tranhainam187@gmail.com commit -q -m \"{path}: {why}\" -- {path}'",
                           shell=True, cwd=HERE, capture_output=True, text=True)
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True).stdout
        log(f"{'committed' if c.returncode == 0 else 'commit FAILED'} {path} {h.strip()}")
    p = subprocess.run("flock /tmp/abl262-git.lock timeout 150 git push -q origin eval-pc", shell=True, cwd=HERE,
                       capture_output=True, text=True)
    log("pushed" if p.returncode == 0 else "push failed: commits kept local")
    return True


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("check", "watch"):
        sys.exit(__doc__)
    if a[0] == "check":
        sys.exit(0 if check()[0] else 1)
    log("watch start: the report waits for every lane's finished mark and the B1b merge check")
    while True:
        try:
            if finish():
                break
        except Exception as x:  # noqa: BLE001  (logged; the watch goes on)
            log(f"check error {x!r}")
        time.sleep(120)
    log("end")


if __name__ == "__main__":
    main()
