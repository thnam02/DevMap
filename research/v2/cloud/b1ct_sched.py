"""cloud/b1ct_sched.py (user, 2026-12-22; results/B1C_PREREG.md, step 4): the tool runs of B1c's frozen cloud projects.

  - A project is in step 4 when its pair list is frozen (results/b1c/PROJECT/pairs.json) and its go file
    (overnight/b1c-tools.go.d/PROJECT, holding that file's sha256) exists: the go file is written per project, only for
    a frozen list. dask and sympy (the PC's) join when the PC freezes their lists.
  - Round "vt": ValueRTS (proviso-v2.6.2) and testmon (B1C_TOOLS=testmon), through b1c_tools.py, one cloud job per pair
    (cloud/cjob.sh, unit cj-b1ct-PROJECT-rRANK-aN, kind "audit"). First the first two pairs of each project, in the
    list's order (the step-3 estimate; those rows are real step-4 rows); the rest only once ~/cloud-queue/b1ct.all
    exists (made after the estimate: ValueRTS + testmon within 5 days and everything within 10, else the user decides).
  - Placement as the plain runs (cloud/b1c_sched.py's zones): sqlalchemy and xarray on a physical core of their own
    (xarray pinned to one CPU), the others on the shared CPUs, at most ~/cloud-queue/b1c.cap runs (slot.sh reads the
    same file), pylint one at a time; the CPU set is
    given once at the start (B1C_CPU / B1C_CPUS) and never changed while the run runs (b1c_sched.enforce leaves b1ct-
    units alone).
  - A pair is done when tools.jsonl holds a row for it with the round's tools and no error. A run that ends with an
    error row runs once more, then is left out and reported (FAULT line).
  - Writes ~/cloud-queue/b1c.state as the plain scheduler did, so cloud/memguard.sh, slot.sh and nr_fill.py treat the
    tool runs as B1c: NameRTS on the old benchmarks gets only the cores and memory step 4 leaves free (user, 2026-12-22).
  - Progress (results/b1c/progress-tools.json, the log): pairs done per tool, faults, hours. No selection, no comparison
    between tools, no score (B1C_PREREG.md: none until every pair has rows for every tool that runs on it).
Log ~/cloud-logs/b1ct_sched.log."""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import time

V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [V, os.path.join(V, "cloud")]
import b1c as C  # noqa: E402
import b1c_sched as S  # noqa: E402

H = "/home/thnam"
GO_DIR = os.path.join(os.environ.get("PROVISO_WORK") or f"{H}/proviso-work/v2", "overnight", "b1c-tools.go.d")
ALL = f"{H}/cloud-queue/b1ct.all"
LOG = f"{H}/cloud-logs/b1ct_sched.log"
KEY = re.compile(r"^b1ct-(\w+)-r(\d+)-a(\d+)$")
ROUND = {"name": "vt", "tools": ["testmon"]}
FIRST = 2


def cap():
    """~/cloud-queue/b1c.cap, as for the plain runs (cloud/slot.sh reads the same file): 24, or 16 after a latch."""
    try:
        return int(open(S.CAPF).read().split()[0])
    except (OSError, ValueError, IndexError):
        return 16


def log(*a):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + " ".join(map(str, a)) + "\n")


def inflight():
    out = {}
    r = subprocess.run(["pgrep", "-af", "cloud/cjob.sh b1ct-"], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        f = line.split()
        if len(f) < 4 or not f[2].endswith("cloud/cjob.sh"):
            continue
        m = KEY.match(f[3])
        if m:
            out[f[3]] = (m.group(1), int(m.group(2)), "a")
    return out


def frozen():
    """{project: ranks in the frozen list's order} for the cloud projects with a frozen list and a valid go file."""
    out = {}
    for p in C.START:
        f = os.path.join(C.OUT, p, "pairs.json")
        go = os.path.join(GO_DIR, p)
        if C.machine_of(p) != "cloud" or not os.path.exists(f) or not os.path.exists(go):
            continue
        if open(go).read().split()[0] != hashlib.sha256(open(f, "rb").read()).hexdigest():
            log(f"FAULT {p}: pairs.json differs from its go file: no tool runs")
            continue
        out[p] = [x["rank"] for x in json.load(open(f))["pairs"]]
    return out


def tool_rows(p):
    f = os.path.join(C.OUT, p, "tools.jsonl")
    if not os.path.exists(f):
        return []
    return [json.loads(x) for x in open(f) if x.strip()]


# (2026-12-22, harness fix warm_check.py 61b3d7b6, deployed 12:46Z) before it, the per-pair check read the CPU quota as raw
# text: "no cpu.max file" and "max 100000" (both: no quota) looked different, so selections deleted their warmed base
# and took a fresh one. A row that started before the fix and whose only differences were cpu_max is superseded (kept,
# listed in results/b1c/PROJECT/tools_superseded.jsonl, which scoring skips) and its pair runs again (B1C_PREREG.md:
# a harness fix applies to all tools, is listed, and the affected rows are rerun for all).
FIX_T = "2026-12-22T12:46:00Z"


def supersede(p):
    f = os.path.join(C.OUT, p, "tools_superseded.jsonl")
    have = {(x["rank"], x["start"]) for x in map(json.loads, open(f))} if os.path.exists(f) else set()
    for r in tool_rows(p):
        w = r.get("warm_base") if isinstance(r.get("warm_base"), dict) else {}
        mm = w.get("mismatches") or []
        end_only_q = r.get("cpu_set_changed") and {k for k in r.get("cpu_set", {})
                                                    if r["cpu_set"].get(k) != (r.get("cpu_set_end") or {}).get(k)} == {"cpu_max"}
        only_q = (mm and all(m.get("differs") == ["cpu_max"] for m in mm)) or (not mm and end_only_q)
        if r.get("start", "") < FIX_T and only_q and (r["rank"], r["start"]) not in have:
            with open(f, "a") as fh:
                fh.write(json.dumps({"rank": r["rank"], "start": r["start"], "superseded_at": time.strftime(
                    "%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "why": "per-pair check read the CPU quota as raw text (no cpu.max "
                    "file vs max 100000, both no quota); fixed in warm_check.py 61b3d7b6; the pair runs again"}) + "\n")
            have.add((r["rank"], r["start"]))
            log(f"{p} rank {r['rank']}: row of {r['start']} superseded (CPU quota read as raw text); runs again")
    return have


def status(p, ranks):
    """(done ranks, {rank: error rows}) for this round; superseded rows do not count."""
    done, err = set(), {}
    sup = supersede(p)
    for r in tool_rows(p):
        if (r.get("rank"), r.get("start")) in sup:
            continue
        if r.get("rank") not in ranks or r.get("tools_on") != ROUND["tools"] and "tools_on" in r:
            continue
        if r.get("status") == "error" or r.get("error"):
            err[r["rank"]] = err.get(r["rank"], 0) + 1
        else:
            done.add(r["rank"])
    return done, err


def launch(p, r, n, fl):
    key = f"b1ct-{p}-r{r}-a{n}"
    env = ["B1C_MACHINE=cloud", f"PROVISO_TEST_TIMEOUT={C.LIMIT}", "B1C_TOOLS=" + ",".join(ROUND["tools"])]
    pins, short, res = S.zones({**fl, key: (p, r, "a")})
    if p == "xarray":
        env.append(f"B1C_CPU={S.long_cpus(p, pins[key])[0]}")
    else:
        env.append("B1C_CPUS=" + ",".join(map(str, S.long_cpus(p, pins[key]) if p in S.LONG else short)))
    # no cloud/envpass.py: b1c_tools.py passes MALLOC_ARENA_MAX on itself (envpass imports pipeline before the tag's src)
    cmd = ["bash", f"{V}/cloud/cjob.sh", key, str(S.RES.get(p, 2)), "1", "audit", "/usr/bin/env", *env, S.PY[p], "-u",
           f"{V}/b1c_tools.py", "pair", p, str(r)]
    subprocess.Popen(cmd, stdout=open(f"{H}/cloud-logs/b1ct-cjob.log", "a"), stderr=subprocess.STDOUT,
                     start_new_session=True)
    log(f"start {key}")
    return key


def progress(fz):
    out, hours = {}, 0.0
    for p, ranks in fz.items():
        f = os.path.join(C.OUT, p, "tools_superseded.jsonl")
        sup = {(x["rank"], x["start"]) for x in map(json.loads, open(f))} if os.path.exists(f) else set()
        rows = [r for r in tool_rows(p) if r.get("rank") in ranks]
        sups = sum(1 for r in rows if (r["rank"], r.get("start")) in sup)
        rows = [r for r in rows if (r["rank"], r.get("start")) not in sup]
        ok = [r for r in rows if r.get("status") != "error" and not r.get("error")]
        h = sum(r.get("secs") or 0 for r in rows) / 3600
        hours += h
        out[p] = {"pairs": len(ranks), "done_valuerts_testmon": len({r["rank"] for r in ok}),
                  "error_rows": len(rows) - len(ok), "superseded_rows": sups, "hours": round(h, 2)}
    json.dump({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "round": ROUND, "projects": out,
               "hours": round(hours, 2), "note": "pairs done per tool, faults and hours only; no comparison"},
              open(os.path.join(C.OUT, "progress-tools.json"), "w"), indent=1)
    return out


def main():
    seen = set(inflight())
    given_up = set()
    tries = {}     # (project, rank): launches by this process; two launches without a good row = FAULT (a run that
    # fails before writing any row, e.g. at import, would otherwise be launched again and again)
    log("start (adopting", len(seen), "runs in flight); round", ROUND["name"], ROUND["tools"])
    while True:
        fz = frozen()
        fl = inflight()
        for k in seen - set(fl):
            log(f"end {k}")
        seen = set(fl)
        everything = os.path.exists(ALL)
        want = {}
        running = {}
        for p, r, _ in fl.values():
            running.setdefault(p, []).append(r)
        all_done = True
        for p, ranks in fz.items():
            done, err = status(p, ranks)
            for r, e in err.items():
                if e >= 2 and r not in done and (p, r) not in given_up:
                    given_up.add((p, r))
                    log(f"FAULT {p} rank {r}: two error rows; left out (listed)")
            for r in ranks:
                if r not in done and tries.get((p, r), 0) >= 2 and (p, r) not in given_up and r not in running.get(p, []):
                    given_up.add((p, r))
                    log(f"FAULT {p} rank {r}: two runs without a good row; left out (listed)")
            todo = [r for r in (ranks if everything else ranks[:FIRST]) if r not in done and (p, r) not in given_up]
            if [r for r in ranks if r not in done and (p, r) not in given_up]:
                all_done = False
            ks = [r for r in todo if r not in running.get(p, [])]
            if p in S.ONE_AT_A_TIME and running.get(p):
                ks = []
            if ks:
                want[p] = ks
        progress(fz)
        if everything and all_done and not fl and fz:
            log("REPORT round", ROUND["name"], "complete on", sorted(fz))
            S.state("0 waiting (step 4 round done)", 0)
            if set(fz) >= {p for p in C.START if C.machine_of(p) == "cloud"}:
                break
        room = cap() - len(fl)
        while room > 0 and want:
            pins, short, res = S.zones(fl)
            nshort = len(fl) - len(pins)
            cand = [p for p in want if (len(pins) < S.LONG_MAX if S.is_long(p) else nshort < len(short))]
            if not cand:
                break
            p = max(cand, key=lambda q: S.SUITE[q] * len(want[q]) / (1 + len(running.get(q, []))))
            r = want[p].pop(0)
            if not want[p] or p in S.ONE_AT_A_TIME:
                del want[p]
            n = sum(1 for x in tool_rows(p) if x.get("rank") == r) + 1
            k = launch(p, r, n, fl)
            tries[(p, r)] = tries.get((p, r), 0) + 1
            fl[k] = (p, r, "a")
            running.setdefault(p, []).append(r)
            room -= 1
        pins, short, res = S.zones(fl)
        S.enforce(fl, pins, short, res)
        nshort = len(fl) - len(pins)
        # waiting = pairs held by places (cores) or memory, not by step 4's own cap: at the cap, NameRTS may use the
        # logical CPUs and memory step 4 leaves free (user, 2026-12-22: "NameRTS on the old benchmarks gets only what
        # step 4 leaves free"); memguard stops it the moment step 4 waits or the two pass 32 logical CPUs
        held = sum(len(v) for v in want.values()) if room > 0 else 0
        S.state(f"{held} waiting (step 4; {sum(len(v) for v in want.values())} pairs queued)", 2 * len(pins) + nshort)
        seen = set(fl)
        time.sleep(30)


if __name__ == "__main__":
    main()
