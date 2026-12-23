"""b1c.py (user, 2026-12-21; results/B1C_PREREG.md): B1c, the confirmation set. Step 2 only here: the pair walk and
the plain runs. No tool runs from this script.

B1's code, unchanged, is used for everything a pair needs (research/v2/b1.py and pipeline.py: the history rule
`candidates()`, the tree, the plain suite run and its "builds" test, scenarios S and F, the 3 + 3 confirmation re-runs).
The only differences from B1, as the preregistration lists them: the walk starts at each project's B1c start commit
(the newest first-parent commit dated before every commit of B1's pairs) with the history rule for all 12 projects;
the two parts (core, breaking extension); no tool; rows under results/b1c/.

The walk, in rank order (rank = position in the history rule's candidate list from the start commit, 0 = newest):
  core       the first CORE (50) eligible candidates;
  extension  the candidates after the core's last one, up to the first rank at which the project has BREAK (15)
             breaking pairs (core included) or CAP (200) candidates have been examined from the start of the walk
             (core included), whichever comes first; the breaking ones are added.
Eligible = B1's test: the suite runs at P with outcomes for at least half of the test files ("builds"), no timeout.
Breaking = scenario S has a confirmed failure (fails in all 3 re-runs of S, passes in all 3 at P), as B1.
Pairs run in parallel (each in its own tree), so a candidate past the stop point may have run: it is listed as run past
the stop point and is not in the set.

  python b1c.py list PROJECT          the candidate list (LIST candidates) -> results/b1c/PROJECT/candidates.json
  python b1c.py pair PROJECT RANK     the plain runs of one candidate (base, S, F) -> results/b1c/PROJECT/plain.jsonl
  python b1c.py state PROJECT         the walk's state from the rows: core, extension, stop point, next ranks to run
  python b1c.py freeze PROJECT        the frozen pair list: results/b1c/PROJECT/pairs.json and PAIRS.md
Run with the project's interpreter (as b1.py): its package-set hash must equal B1's (B1C_PREREG.md).
  python b1c.py torun PROJECT [RANK..]  ranks to start now, given the ranks in flight
Env: PROVISO_WORK; PROVISO_TEST_TIMEOUT 3600 (user, 2026-12-21: every project); B1C_MACHINE=cloud on the cloud;
B1C_RETRY=1: the second run of a pair whose suite timed out at 3,600 s (run with at most 4 plain runs active); a
second timeout is final ("timeout twice").
(user, 2026-12-21) Rows that timed out under the earlier 1,800 s limit are superseded (kept, listed in
results/b1c/PROJECT/superseded.jsonl) and their pairs run again."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("PROVISO_TEST_TIMEOUT", "3600")   # (user, 2026-12-21) 3,600 s for every project
import b1 as B  # noqa: E402
import pipeline as PL  # noqa: E402

OUT = os.path.join(HERE, "results", "b1c")
CORE, BREAK, CAP = 50, 15, 200
RETRY = os.environ.get("B1C_RETRY") == "1"
LIMIT = 3600
AHEAD = 6
# (user, 2026-12-21 ~13:00Z) one machine per project; the PC keeps B1's limits (sqlalchemy 3,600 s, dask and sympy
# 1,800 s) and B1's timeout handling (final); the cloud 3,600 s with the rerun-once rule
# (user, 2026-12-21 ~17:45Z) sqlalchemy moved to the cloud (amendment in B1C_PREREG.md)
# (user, 2026-12-23 ~02:15Z; B1C_PREREG.md, amendment of 23 December 2026) dask and sympy move to the cloud: their frozen
# pair lists stay; the plain runs of exactly the listed pairs are redone there (redo_todo), with B1's settings for the
# project (the 1,800 s limit, a timeout final as in B1, 12 visible CPUs); the PC's rows are kept, superseded (machine
# changed); whether a pair is breaking comes from the cloud's runs, and every listed pair whose status differs from the
# PC walk is listed (compare_redo) before any tool runs on the project
MACHINE_OF = {}
MOVED = {"dask": "2026-12-23T02:20:46Z", "sympy": "2026-12-23T02:20:46Z"}
PC_LIMIT = {"dask": 1800, "sympy": 1800}


def machine_of(name):
    return MACHINE_OF.get(name, "cloud")


def limit_of(name):
    return PC_LIMIT[name] if machine_of(name) == "pc" or name in MOVED else LIMIT


def retry_rule(name):
    """The cloud's rerun-once rule for a timeout: the cloud projects, not the moved ones (B1's handling: final)."""
    return machine_of(name) == "cloud" and name not in MOVED
LIST = 400   # candidates listed: the core continues past CAP if it needs to (the cap is the extension's)
START = {
    "datasette": "158c88f259f5f811bd767c9ca101c636548260b9", "loguru": "27821402e1e228b096dd8b4d05ce5d116d19e93b",
    "pvlib": "72ced3c8f2d349ab4f32279da9393f266d4af180", "pygments": "0200c3c0e35b1590bb917710fe90ae0000db3f82",
    "pylint": "3b7729105e6566587a67204d9f36789f468c87ed", "seaborn": "54aeb181a1aae54f8bba1c5c79604783956dc198",
    "sqlglot": "735aa250ef75684f2dfd666d398b858206a53bec", "sympy": "4d8872f0cb9b5a32db80a80d98c8c4b9d11e3b37",
    "xarray": "f1a2c08f21a8237c082913fcad2d77469448cf4c", "dask": "062b249d88e77aed4b3d86da35b2db8d1485278e",
    "sqlalchemy": "ffc3b6dd2e6ec55c66cb36e9bf494106a5a6ba5a", "sphinx": "463fae68e573bed20276007bb89b28d36a8d0069"}
# B1's package-set hash per project (B1C_PREREG.md, environment rule)
ENV_HASH = {"datasette": "83a6ccb73a54c1cd", "loguru": "07ac6be4b356a695", "pvlib": "a22c8d188e303cdb",
            "pygments": "7c1d39129f10abf7", "pylint": "bb3742ef662846f2", "seaborn": "e500703d5bb7602e",
            "sqlglot": "7c1d39129f10abf7", "sympy": "3e9a6f03c1f6e29e", "xarray": "34ff57d58e4b01dc",
            "dask": "c5efda39da68c6f2", "sqlalchemy": "83a6ccb73a54c1cd", "sphinx": "07322e6247b0029e"}


def use(name):
    B.use(name)
    PL.CFG["source"] = "history"
    PL.CFG["until"] = START[name]
    os.makedirs(os.path.join(OUT, name), exist_ok=True)


def b1_commits(name):
    out = set()
    for f in (os.path.join(HERE, "results", "b1", name, "rerun-v2.6.0", "rows.jsonl"),):
        for line in open(f):
            r = json.loads(line)
            out |= {r["id"], r["parent"]}
    return out


def cands(name):
    p = os.path.join(OUT, name, "candidates.json")
    return json.load(open(p))["candidates"] if os.path.exists(p) else None


def do_list(name):
    use(name)
    b1c = b1_commits(name)
    got = []
    for p, c, info in B.candidates(LIST + 50):
        if p in b1c or c in b1c:
            continue
        got.append({"rank": len(got), "parent": p, "id": c, **info})
        if len(got) >= LIST:
            break
    d = {"project": name, "start": START[name], "rule": "b1.candidates (history rule), first parent, newest first",
         "excluded_b1_commits": True, "candidates": got}
    json.dump(d, open(os.path.join(OUT, name, "candidates.json"), "w"), indent=1)
    print(name, len(got), "candidates")


# (fix, 2026-12-21) B1's harness installs, for each pylint commit, the astroid version the commit pins for its own
# tests (nrbench.sync_pinned_test_deps), in the project's environment. After one pair the environment's astroid is
# that commit's pin, and B1's hash no longer matches although nothing else changed. The check now compares the
# environment with the synced package set back to B1's version (B1's environment had astroid 4.0.0a0); every other
# distribution must still match B1's hash exactly. The astroid version found is recorded in the row.
SYNCED_AT_B1 = {"pylint": {"astroid": "4.0.0a0"}}


def fingerprint_ok(name):
    fp = B.fingerprint()
    if fp.get("hash") == ENV_HASH[name] or name not in SYNCED_AT_B1:
        return fp, fp.get("hash") == ENV_HASH[name]
    import hashlib
    r = subprocess.run([PL.PY, "-c", "import sys,importlib.metadata as m;print(sys.version.split()[0]);"
                        "print('\\n'.join(sorted(f'{d.metadata[\"Name\"]}=={d.version}' for d in m.distributions()"
                        " if d.metadata['Name'])))"], capture_output=True, text=True)
    lines, found = [], {}
    for line in r.stdout.splitlines():
        n = line.split("==")[0]
        if n in SYNCED_AT_B1[name]:
            found[n] = line.split("==", 1)[1]
            line = f"{n}=={SYNCED_AT_B1[name][n]}"
        lines.append(line)
    h = hashlib.sha256(("\n".join(lines) + "\n").encode()).hexdigest()[:16]
    fp = dict(fp, synced_now=found, hash_with_b1_synced=h)
    return fp, h == ENV_HASH[name]


def plain_scenario(tree, p, c, which, base_fail, base, d):
    if which == "S":
        changed = B.apply_source(tree, p, c)
    else:
        B.apply_full(tree, p, c)
        changed = [f for _, f in B._changed(tree, p, c)]
    t = time.time()
    try:
        outc = PL.run_tests(tree, os.path.join(d, f"{which}_outcomes.json"))
    except subprocess.TimeoutExpired:
        return {"timeout": True, "changed": len(changed)}
    run_s = round(time.time() - t, 1)
    ok = PL.ok_filter(base_fail)
    fails = sorted(n for n in PL.failing(outc) if ok(n))
    known = set(base)
    known_files = B._files(n for n in base if "::" in n)
    new = sorted(n for n in fails if n not in known and not ("::" not in n and n in known_files))
    fails = [n for n in fails if n not in new]
    conf, flaky_s, flaky_p = B.confirm(tree, fails, p, c, which, d)
    return {"changed": len(changed), "run_s": run_s, "outcomes": len(outc), "failing": conf, "flaky": flaky_s,
            "flaky_at_parent": flaky_p, "new_tests_failing": len(new),
            "test_s": round(sum(v[1] or 0 for v in outc.values() if isinstance(v, (list, tuple)) and len(v) > 1), 2)}


# (user, 2026-12-21) B1's settings per project, checked against B1's launchers (b1run.sh, b1run_v25.sh, capped.sh;
# results/b1c/SETTINGS_AUDIT.md): datasette's temporary files on tmpfs (b1run.sh), every other project's under /tmp
# (b1._worker_tmpdir); 65,536 open files (capped.sh). For the plain runs and every tool alike.
TMP_BASE = {"datasette": "/dev/shm/proviso-tmp-datasette"}
NOFILE = 65536


def b1_settings(name, rank):
    """Set B1's settings for this process and all it starts; returns what is in force (stored in the row)."""
    import resource
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    if soft < NOFILE:
        resource.setrlimit(resource.RLIMIT_NOFILE, (min(NOFILE, hard) if hard > 0 else NOFILE, hard))
    if os.environ.get("B1C_CPU"):    # xarray as B1 ran it (B1_BIND_CORE): this run and its processes on one CPU
        os.sched_setaffinity(0, {int(os.environ["B1C_CPU"])})
    elif os.environ.get("B1C_CPUS"):   # the others: 12 CPUs visible to the run, as on B1's PC
        os.sched_setaffinity(0, {int(x) for x in os.environ["B1C_CPUS"].split(",")})
    tmp = os.path.join(TMP_BASE.get(name) or f"/tmp/proviso-tmp-b1c-{name}", f"r{rank}")
    os.makedirs(tmp, exist_ok=True)
    os.environ["TMPDIR"] = tmp       # pipeline.env passes it to every test run
    fs = subprocess.run(["stat", "-f", "-c", "%T", tmp], capture_output=True, text=True).stdout.strip()
    if name in TMP_BASE and fs != "tmpfs":
        sys.exit(f"{name}: {tmp} is on {fs}, not tmpfs as in B1: not run")
    model = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?")
    return tmp, {"tmpdir": tmp, "tmpdir_fs": fs, "nofile": resource.getrlimit(resource.RLIMIT_NOFILE)[0],
                 "cpus_allowed": len(os.sched_getaffinity(0)), "cpu_model": model, "cpus_machine": os.cpu_count()}


def do_pair(name, rank):
    use(name)
    cs = cands(name)
    x = cs[rank]
    p, c = x["parent"], x["id"]
    if os.environ.get("B1C_MACHINE", "pc") != machine_of(name):
        sys.exit(f"{name} runs on the {machine_of(name)} (B1C_PREREG.md, amendment of 2026-12-21), not here")
    tmp, settings = b1_settings(name, rank)
    fp, ok_env = fingerprint_ok(name)
    row = {"id": c, "parent": p, "rank": rank, "merge": x.get("merge"), "machine": os.environ.get("B1C_MACHINE", "pc"), "env": fp,
           "suite_limit_s": int(os.environ["PROVISO_TEST_TIMEOUT"]), "timeout_retry": RETRY,
           "cpu": int(os.environ["B1C_CPU"]) if os.environ.get("B1C_CPU") else None, "settings": settings,
           "start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    if not ok_env:
        row.update({"status": "error", "error": f"environment hash {fp.get('hash')} is not B1's {ENV_HASH[name]}"})
        return write(name, row)
    d = os.path.join(PL.WORK, "b1c", c[:12])
    os.makedirs(d, exist_ok=True)
    tree_name = f"b1c-r{rank}"
    t0 = time.time()
    try:
        tree = PL.make_tree(tree_name, p)
        B.use_targets(tree)
        if PL.CFG.get("sync"):
            PL.CFG["sync"](tree, PL.PY)
        t = time.time()
        try:
            base = PL.run_tests(tree, os.path.join(d, "base_outcomes.json"))
        except subprocess.TimeoutExpired:
            row.update({"status": "skip", "why": "timeout twice (at the parent)" if RETRY else
                        "the suite timed out at the parent"})
            base = None
        if base is not None:
            base_s = round(time.time() - t, 1)
            retried = PL.LAST_RETRY[0]
            if retried:
                base_s = round(base_s - retried["first"]["secs"], 1)
                row["plain_run_retried"] = retried
            test_files = {n for n in base if "::" not in n} | B._files(n for n in base if "::" in n)
            broken = {n for n in base if "::" not in n and not base[n][0]}
            if not base and PL.LAST_NO_OUTCOMES[0]:
                row.update({"status": "skip", "why": f"does not build here: the plain run at the parent gave no outcomes,"
                            f" twice (exit {PL.LAST_NO_OUTCOMES[0]['rc']})", "plain_run_tail": PL.LAST_NO_OUTCOMES[0]["tail"]})
            elif not base or len(broken) * 2 > len(test_files):
                row.update({"status": "skip", "why": f"does not build here: {len(broken)} of {len(test_files)} test files "
                            f"fail to collect at the parent", "outcomes": len(base)})
            else:
                base_fail = PL.failing(base)
                row.update({"status": "ok", "base_s": base_s, "base_tests": len(base), "base_failing": len(base_fail),
                            "test_files": len(test_files), "collect_errors": len(broken),
                            "base_test_s": round(sum(v[1] or 0 for v in base.values()), 2)})
                try:
                    row["S"] = plain_scenario(tree, p, c, "S", base_fail, base, d)
                    B.to_parent(tree, p)
                    row["F"] = plain_scenario(tree, p, c, "F", base_fail, base, d)
                finally:
                    B.to_parent(tree, p)
                row["breaking_S"] = bool(row["S"].get("failing"))
                if RETRY:
                    for sc in ("S", "F"):
                        if row[sc].get("timeout"):
                            row[sc]["timeout_twice"] = True
    except Exception as e:  # noqa: BLE001
        row.update({"status": "error", "error": repr(e)[:500]})
    row["secs"] = round(time.time() - t0, 1)
    row["outcomes_dir"] = os.path.relpath(d, os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"))
    # each pair has its own tree and temporary folder: both removed after the pair (the outcomes stay in d)
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.rmtree(os.path.join(PL.WORK, "trees", tree_name), ignore_errors=True)
    # (user, 2026-12-21) outputs compressed once the row is written (below), so the disk does not fill
    row["outputs_compressed"] = True
    return write(name, row)


def write(name, row):
    with open(os.path.join(OUT, name, "plain.jsonl"), "a") as fh:
        fh.write(json.dumps(row) + "\n")
    if row.get("outputs_compressed") and row.get("outcomes_dir"):
        d = os.path.join(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"), row["outcomes_dir"])
        subprocess.run(f"gzip -f -q {d}/*.json {d}/*.txt 2>/dev/null", shell=True)
    print(json.dumps({k: row.get(k) for k in ("id", "rank", "status", "why", "error", "breaking_S", "secs")}))
    return row


def timed_out(r):
    return (r.get("status") == "skip" and str(r.get("why", "")).startswith("the suite timed out")) or \
        (r.get("status") == "ok" and any((r.get(sc) or {}).get("timeout") for sc in ("S", "F")))


def all_rows(name):
    p = os.path.join(OUT, name, "plain.jsonl")
    out = []
    if os.path.exists(p):
        for line in open(p):
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def superseded(name):
    p = os.path.join(OUT, name, "superseded.jsonl")
    return {(x["rank"], x["start"]) for x in (json.loads(l) for l in open(p))} if os.path.exists(p) else set()


def supersede(name, r, why):
    with open(os.path.join(OUT, name, "superseded.jsonl"), "a") as fh:
        fh.write(json.dumps({"rank": r["rank"], "id": r["id"], "start": r["start"], "machine": r.get("machine"),
                             "superseded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "why": why}) + "\n")


def mark_superseded(name):
    """(user, 2026-12-21) rows written on the other machine than the project's (amendment: one machine per project),
    and cloud rows that timed out under a limit below 3,600 s, are superseded: kept, listed here."""
    sup = superseded(name)
    n = 0
    for r in all_rows(name):
        if (r["rank"], r["start"]) in sup:
            continue
        if r.get("machine") != machine_of(name) and name in MOVED:
            supersede(name, r, f"written on the {r.get('machine')}; {name} moved to the {machine_of(name)} (B1C_PREREG.md, "
                               f"amendment of 23 December 2026: the PC short of disk, the cloud as fast); the frozen list "
                               f"stays and its pairs' plain runs are redone there")
        elif r.get("machine") != machine_of(name):
            supersede(name, r, f"written on the {r.get('machine')}; the project runs on the {machine_of(name)} "
                               f"(B1C_PREREG.md, amendment of 2026-12-21: load); the pair runs again there")
        elif retry_rule(name) and timed_out(r) and (r.get("suite_limit_s") or 0) < LIMIT:
            supersede(name, r, f"timed out under the {r.get('suite_limit_s')} s limit; the limit is {LIMIT} s from "
                               f"2026-12-21 (user): the pair runs again")
        else:
            continue
        n += 1
    return n


def rows(name):
    """Counted rows per rank: ok and skip rows, not superseded, and not a first timeout at 3,600 s (that pair runs
    once more: pending_retry); the last such row of a rank wins (an error row is retried, never counted)."""
    sup = superseded(name)
    out = {}
    for r in all_rows(name):
        if r.get("status") not in ("ok", "skip") or (r["rank"], r.get("start")) in sup:
            continue
        if r.get("machine") != machine_of(name):
            continue
        if retry_rule(name) and timed_out(r) and ((r.get("suite_limit_s") or 0) < LIMIT
                                                  or not r.get("timeout_retry")):
            continue
        out[r["rank"]] = r
    return out


def pending_retry(name):
    """Ranks whose run timed out at 3,600 s once and that have no counted row: their second run is due."""
    if not retry_rule(name):
        return []
    counted, sup = rows(name), superseded(name)
    return sorted({r["rank"] for r in all_rows(name) if timed_out(r) and (r.get("suite_limit_s") or 0) >= LIMIT
                   and r.get("machine") == "cloud" and (r["rank"], r["start"]) not in sup
                   and not r.get("timeout_retry") and r["rank"] not in counted})


def state(name):
    """The walk in rank order over the rows so far: (core ranks, extension ranks, done flag, stop reason,
    examined, breaking count, first rank without a row)."""
    cs = cands(name) or []
    rs = rows(name)
    core, ext, examined, brk = [], [], 0, 0
    stop = None
    for k in range(len(cs)):
        r = rs.get(k)
        if r is None:
            return {"core": core, "extension": ext, "done": False, "next": k, "examined": examined, "breaking": brk,
                    "stop": None, "candidates": len(cs)}
        examined += 1
        elig = r["status"] == "ok"
        if len(core) < CORE:
            if elig:
                core.append(k)
                brk += bool(r.get("breaking_S"))
        else:
            if elig and r.get("breaking_S"):
                ext.append(k)
                brk += 1
        if len(core) >= CORE and brk >= BREAK:
            stop = f"{BREAK} breaking pairs reached at rank {k}"
            break
        if len(core) >= CORE and examined >= CAP:
            stop = f"{CAP} candidates examined (rank {k})"
            break
    if stop is None and len(core) >= CORE:
        stop = f"the history rule yields {len(cs)} candidates"
    elif stop is None:
        stop = f"the history rule yields {len(cs)} candidates: core of {len(core)} (fewer than {CORE})"
    return {"core": core, "extension": ext, "done": True, "next": None, "examined": examined, "breaking": brk,
            "stop": stop, "candidates": len(cs)}


def to_run(name, running):
    """Ranks to start now, given the ranks in flight: enough to finish the walk if every result were favourable
    (speculation is bounded by that need, so ranks past the stop point run only when results were not yet known)."""
    s = state(name)
    if s["done"]:
        return []
    cs = cands(name) or []
    rs = rows(name)
    have = set(rs) | set(running)
    core_left = max(0, CORE - len(s["core"]))
    brk_left = max(0, BREAK - s["breaking"])
    # assume every candidate already run or in flight from the walk's front on is eligible (and, past the core,
    # breaking): start only what would still be needed then
    # (user, 2026-12-21) several candidates of a project at once also near the end of the core or of the extension: up to
    # AHEAD past the need; an overshoot past BREAK is fine, the frozen list still takes the walk in rank order (state)
    need = max(1, core_left + (min(brk_left, AHEAD) if core_left else max(brk_left, AHEAD)))
    hi = len(cs) if len(s["core"]) < CORE else min(len(cs), CAP)
    out = []
    for k in range(s["next"], hi):
        if need <= 0:
            break
        if k not in have:
            out.append(k)
        need -= 1
    return out


def listed(name):
    """The frozen list's ranks, in its order."""
    return [x["rank"] for x in json.load(open(os.path.join(OUT, name, "pairs.json")))["pairs"]]


def redo_todo(name, running):
    """(amendment of 23 December 2026) a moved project: the listed ranks with no counted row on its machine yet."""
    if name not in MOVED:
        return []
    rs = rows(name)
    return [k for k in listed(name) if k not in rs and k not in running]


def _status(r):
    if r is None:
        return None
    return {"status": r["status"], "why": r.get("why"), "breaking_S": bool(r.get("breaking_S")) if r["status"] == "ok" else None,
            "base_tests": r.get("base_tests"), "base_failing": r.get("base_failing"),
            "S_failing": len((r.get("S") or {}).get("failing") or []) if r["status"] == "ok" else None,
            "machine": r.get("machine"), "start": r.get("start"), "suite_limit_s": r.get("suite_limit_s")}


def compare_redo(name):
    """(amendment of 23 December 2026) per listed pair, the PC walk's row (counted when the list was frozen) and the
    redone cloud row; a pair differs when eligibility or breaking-in-S differs. -> results/b1c/NAME/plain_redo.json and
    PLAIN_REDO.md. No tool result is read."""
    move = MOVED[name]
    sup_before = {(x["rank"], x["start"]) for x in (json.loads(l) for l in open(os.path.join(OUT, name, "superseded.jsonl")))
                  if x.get("superseded_at", "") < move}
    pc = {}
    for r in all_rows(name):
        if r.get("machine") == "pc" and r.get("status") in ("ok", "skip") and (r["rank"], r["start"]) not in sup_before \
                and r["start"] < move:
            pc[r["rank"]] = r
    cl = rows(name)
    doc = json.load(open(os.path.join(OUT, name, "pairs.json")))
    out, diff = [], []
    for x in doc["pairs"]:
        k = x["rank"]
        a, b = _status(pc.get(k)), _status(cl.get(k))
        d = b is not None and (a is None or a["status"] != b["status"] or a["breaking_S"] != b["breaking_S"])
        e = {"rank": k, "id": x.get("id"), "part": x.get("part"), "pc": a, "cloud": b, "differs": d}
        out.append(e)
        if d:
            diff.append(e)
    res = {"project": name, "moved_at": move, "listed": len(out), "cloud_done": sum(1 for e in out if e["cloud"]),
           "complete": all(e["cloud"] for e in out), "differs": len(diff),
           "pc_breaking": sum(1 for e in out if e["pc"] and e["pc"]["breaking_S"]),
           "cloud_breaking": sum(1 for e in out if e["cloud"] and e["cloud"]["breaking_S"]),
           "pairs": out, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "note": "plain runs only (amendment of 23 December 2026); no tool result read"}
    json.dump(res, open(os.path.join(OUT, name, "plain_redo.json"), "w"), indent=1)
    L = [f"# {name}: plain runs redone on the cloud for the frozen list (amendment of 23 December 2026)", "",
         f"Listed pairs {res['listed']}; redone on the cloud {res['cloud_done']}"
         f"{' (complete)' if res['complete'] else ' (not complete)'}. Breaking in S: PC walk {res['pc_breaking']}, cloud "
         f"{res['cloud_breaking']} (over the redone pairs). Pairs whose status differs: {res['differs']}.", ""]
    if diff:
        L += ["| rank | commit | part | PC walk | cloud |", "|---|---|---|---|---|"]
        f_ = lambda s: "—" if s is None else (f"{s['status']}" + (f", breaking {s['breaking_S']} ({s['S_failing']} failing in S), "
                                                                  f"base {s['base_tests']} tests / {s['base_failing']} failing"
                                                                  if s["status"] == "ok" else f": {s.get('why')}"))  # noqa: E731
        L += [f"| {e['rank']} | {(e['id'] or '')[:10]} | {e['part']} | {f_(e['pc'])} | {f_(e['cloud'])} |" for e in diff]
    else:
        L += ["No listed pair differs." if res["complete"] else "No difference among the pairs redone so far."]
    open(os.path.join(OUT, name, "PLAIN_REDO.md"), "w").write("\n".join(L) + "\n")
    return res


def freeze(name):
    s = state(name)
    if not s["done"]:
        sys.exit(f"{name}: the walk is not complete (next rank {s['next']})")
    cs = cands(name)
    rs = rows(name)
    last = max(s["core"] + s["extension"] + [-1])
    stop_rank = s["examined"] - 1
    pick = lambda ks, part: [{"part": part, "rank": k, "parent": cs[k]["parent"], "id": cs[k]["id"],
                              "breaking_S": bool(rs[k].get("breaking_S")), "merge": cs[k].get("merge")} for k in ks]
    inelig = [{"rank": k, "id": cs[k]["id"], "why": rs[k].get("why")} for k in sorted(rs) if k <= stop_rank and
              rs[k]["status"] != "ok"]
    past = [{"rank": k, "id": cs[k]["id"], "status": rs[k]["status"]} for k in sorted(rs) if k > stop_rank]
    non_break_ext = [k for k in sorted(rs) if s["core"] and k > s["core"][-1] and k <= stop_rank and
                     rs[k]["status"] == "ok" and not rs[k].get("breaking_S")]
    d = {"project": name, "start": START[name], "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
         "stop": s["stop"], "examined": s["examined"], "breaking": s["breaking"],
         "pairs": pick(s["core"], "core") + pick(s["extension"], "extension"),
         "ineligible": inelig, "extension_not_breaking": len(non_break_ext), "run_past_stop_point": past}
    json.dump(d, open(os.path.join(OUT, name, "pairs.json"), "w"), indent=1)
    L = [f"# B1c pair list: {name} (frozen)", "", f"Walk from {START[name]}; history rule; stop: {s['stop']}; "
         f"candidates examined {s['examined']}; core {len(s['core'])} pairs; extension {len(s['extension'])} breaking "
         f"pairs; breaking pairs in all {s['breaking']}; ineligible (replaced) {len(inelig)}.", "",
         "| part | rank | parent | commit | breaking in S |", "|---|---|---|---|---|"]
    for x in d["pairs"]:
        L.append(f"| {x['part']} | {x['rank']} | {x['parent']} | {x['id']} | {'yes' if x['breaking_S'] else 'no'} |")
    L += ["", "## Ineligible candidates (replaced by the next one)", "", "| rank | commit | why |", "|---|---|---|"]
    for x in inelig:
        L.append(f"| {x['rank']} | {x['id']} | {x['why']} |")
    if past:
        L += ["", f"Run past the stop point and not in the set: {len(past)} candidates (ranks "
              f"{', '.join(str(x['rank']) for x in past)})."]
    open(os.path.join(OUT, name, "PAIRS.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:3]))


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "list":
        do_list(a[1])
    elif a[0] == "pair":
        do_pair(a[1], int(a[2]))
    elif a[0] == "state":
        print(json.dumps(state(a[1])))
    elif a[0] == "torun":
        print(" ".join(str(k) for k in to_run(a[1], [int(x) for x in a[2:]])))
    elif a[0] == "freeze":
        freeze(a[1])
    elif a[0] == "compare":
        r = compare_redo(a[1])
        print(json.dumps({k: r[k] for k in ("project", "listed", "cloud_done", "complete", "differs", "pc_breaking", "cloud_breaking")}))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
