"""heldout2_select.py (user, 2026-12-19): the selection probe for a possible second held-out set, by the rule in
results/HELDOUT2_RULE.md (committed 3ed055d5 before any candidate was looked at). Preparation only: no tool runs on
any candidate (no ValueRTS, testmon, NameRTS, EkstaP or TDAD, no map), plain test suites only.

The original rule's code (heldout_select.py, heldout_precheck.py) with the rule's three changes and nothing else:
  size       C3's time threshold -> at least 600 s offline, and at least 5,000 tests (C3's 20 test files and C7's
             3,600 s stay);
  exclusion  C5's list plus B1-H (the original six), B3's repositories, projects with a ValueRTS run, record, row or
             map (a directory named for them under research/v2/results/ or ~/proviso-work/v2/), repositories named in
             src/ by URL or instance id;
  selection  the original ranking order; the first TWO that pass every criterion, Step 4's pre-check included.
A candidate's result recorded by the original walk (<work>/heldout/<name>/result.json; same fixed date and ranking) is
reused for the criteria the rule does not change; a recorded offline suite under 600 s fails the size criterion with
no new run; the exclusion is checked afresh.

  python heldout2_select.py walk     -> <work>/heldout2/<name>/result.json (resumable), results/heldout2/walk.json
  python heldout2_select.py write    -> results/heldout2/SELECTION.md
Side slice only (the caller's unit: CPU 5, nice 19, idle IO, 2 GB); one candidate per turn, giving way to every other
side job. (user, 2026-12-19, second message) The probe yields only to jobs that are actually running (not to the ablation's
pending flag), stops its step when a Track F block opens and probes that candidate again after it; a candidate the
2 GB side slice cannot install, collect or time is recorded as "needs the main slice to probe" and the walk moves on;
a side-slice suite time within 30% of 600 s (420-780 s) is "to be re-timed on the main slice", not a rejection; at
most rank 150; a rejected candidate's clone and environments are removed at once; the walk stops if C: falls under
15 GB."""
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heldout_select as H  # noqa: E402

OLD_HW = H.HW
OLD_OUTD = H.OUTD
H.HW = os.path.join(H.W, "heldout2")
H.OUTD = os.path.join(HERE, "results", "heldout2")
import heldout_precheck as P  # noqa: E402  (reads H.HW at call time)

WANT = 2
MIN_SECS2, MIN_TESTS = 600.0, 5000
H.MIN_SECS = 0.0   # the original C3 time check is replaced by size() below
REUSE_KEEP = ("C0", "C1", "C2", "C4", "C6", "C7", "C8")   # criteria the rule does not change
RULE = "results/HELDOUT2_RULE.md (3ed055d5)"
# (user, 2026-12-19, second message) conditions of the walk:
MAX_RANK = 150                       # walk at most to rank 150 of the top PyPI list
RETIME_BAND = (420.0, 780.0)         # within 30% of 600 s either way: "to be re-timed on the main slice"
C_MIN = 15 * 1024 ** 3               # stop when C: has less free
NOT_JOBS = ("heldout2-probe", "dbus", "wsl-keepalive")   # services that are not jobs


def trackf_open():
    """A Track F block open or settling (as regen_lane.sh's trackf_open)."""
    if subprocess.run(["pgrep", "-f", "lanes/trackf_block.sh"], capture_output=True).returncode == 0:
        return True
    return bool(subprocess.run(["systemctl", "--user", "list-units", "--state=active", "--no-legend", "trackf-*"],
                               capture_output=True, text=True).stdout.strip())


def c_free():
    st = os.statvfs("/mnt/c")
    return st.f_bavail * st.f_frsize


def _busy2():
    """The probe yields only to jobs that are actually running (user, 2026-12-19): a Track F block, and any other
    active job unit (Track E, the testmon reruns, NameRTS isolation, regeneration, Part 2, side jobs). The ablation's
    pending flag (overnight/abl251.pending) is not a running job and is not waited for."""
    if trackf_open():
        return "a Track F block"
    out = subprocess.run(["systemctl", "--user", "list-units", "--state=active", "--no-legend", "--plain", "--type=service"],
                         capture_output=True, text=True).stdout
    for ln in out.splitlines():
        u = ln.split()[0] if ln.split() else ""
        if u and not u.startswith(NOT_JOBS):
            return f"running job {u}"
    return None


H._busy = _busy2


# A Track F block waits for 5 quiet minutes with no other unit; a probe step in flight would hold it. So while a
# candidate is being probed, a watcher stops the step's process group when a block opens (or C: falls under 15 GB):
# the candidate's partial result is thrown away and it is probed again from the start after the block.
class Aborted(Exception):
    pass


_CUR = {"proc": None, "abort": None}
_orig_sh = H.sh


def _sh(cmd, cwd=None, timeout=None, env=None, check=False):
    import signal
    if _CUR["abort"]:
        raise Aborted(_CUR["abort"])
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         start_new_session=True)
    _CUR["proc"] = p
    try:
        out, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL)
        p.communicate()
        raise
    finally:
        _CUR["proc"] = None
    if _CUR["abort"]:
        raise Aborted(_CUR["abort"])
    if check and p.returncode:
        raise RuntimeError(f"{' '.join(cmd[:4])}... exit {p.returncode}: {out[-800:]}")
    return p.returncode, out


H.sh = _sh


def _watch(stop):
    import signal
    while not stop.is_set():
        why = "a Track F block opened" if trackf_open() else ("C: under 15 GB" if c_free() < C_MIN else None)
        if why and not _CUR["abort"]:
            _CUR["abort"] = why
            p = _CUR["proc"]
            if p is not None:
                try:
                    os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            print(now(), "step stopped:", why, flush=True)
        stop.wait(20)


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ------------------------------------------------------------------------------------------------- exclusion
def exclusions2():
    """{owner/repo: {...}} as H.exclusions(), plus the rule's additions; and {normalized name: why} for directory names."""
    ex = H.exclusions()

    def add(key, role, where):
        e = ex.setdefault(key, {"roles": [], "where": []})
        if role not in e["roles"]:
            e["roles"].append(role)
        if where not in e["where"] and len(e["where"]) < 4:
            e["where"].append(where)
    sel = H.jload(os.path.join(OLD_OUTD, "selection.json")) or {}
    for p in sel.get("projects", []):
        m = H.GH.search(p.get("repository") or "")
        if m:
            add(H._repo_key(*m.groups()), "B1-H (the original held-out set)", "research/v2/results/heldout/selection.json")
    for d in sorted(glob.glob(os.path.join(HERE, "results", "b3-*"))):
        o, r = os.path.basename(d)[3:].split("__", 1)
        add(H._repo_key(o, r), "B3", os.path.relpath(d, H.ROOT))
    for path in sorted(glob.glob(os.path.join(H.ROOT, "src", "**", "*"), recursive=True)):
        if not os.path.isfile(path) or "__pycache__" in path or path.endswith((".pyc", ".png", ".pdf", ".gz", ".zip")):
            continue
        rel = os.path.relpath(path, H.ROOT)
        try:
            text = open(path, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for o, r in set(H.GH.findall(text)):
            add(H._repo_key(o, r), "repository URL in src/", rel)
        for o, r in set(H.SWE.findall(text)):
            if re.fullmatch(r"[a-z0-9_.-]+", o, re.I) and not o.isdigit():
                add(H._repo_key(o, r), "instance id in src/", rel)
    names = {}
    for base in (os.path.join(HERE, "results"), H.W):
        for d in sorted(glob.glob(os.path.join(base, "*", ""))):
            n = os.path.basename(d.rstrip("/"))
            if n in ("heldout2",):
                continue
            for part in re.split(r"__|-(?=[a-z])", n) if "__" in n else [n]:
                names.setdefault(H.norm(part), f"a directory {os.path.relpath(d.rstrip('/'), H.ROOT if base != H.W else os.path.dirname(H.W))}")
    for d in sorted(glob.glob(os.path.join(HERE, "results", "b1", "*", ""))) + \
            sorted(glob.glob(os.path.join(HERE, "results", "heldout", "b1", "*", ""))):
        names.setdefault(H.norm(os.path.basename(d.rstrip("/"))), f"a directory {os.path.relpath(d.rstrip('/'), H.ROOT)}")
    return ex, names


def excluded(name, repo, ex, names):
    if repo in ex:
        return f"excluded: {', '.join(ex[repo]['roles'])} ({ex[repo]['where'][0]})"
    for key in {H.norm(name), H.norm((repo or "/").split("/")[1])}:
        if key in names:
            return f"excluded: a ValueRTS run, record, row or map for it ({names[key]})"
    return None


# ------------------------------------------------------------------------------------------------- one candidate
def _xdist(d):
    cfg = ""
    for f in ("pyproject.toml", "pytest.ini", "setup.cfg", "tox.ini"):
        p = os.path.join(d, f)
        if os.path.isfile(p):
            cfg += open(p, errors="replace").read()
    return bool(re.search(r"addopts[^\n]*(\s-n\s*\S+|--numprocesses)", cfg))


def size(rec):
    """The rule's size criterion on a record with the offline run at the newest commit: (status, reason).
    status "fail", "retime" (within 30% of 600 s either way: the side-slice time is only a screen, user 2026-12-19) or
    None (passes)."""
    off = ((rec.get("runs") or {}).get("newest_offline") or {})
    secs = off.get("secs", rec.get("suite_secs"))
    tests = off.get("tests", rec.get("tests"))
    if secs is None:
        return None, None
    if tests is None or tests < MIN_TESTS:
        return "fail", f"{tests} tests (< {MIN_TESTS})"
    if secs < RETIME_BAND[0]:
        return "fail", f"the plain suite takes {secs} s offline on the side slice (< {RETIME_BAND[0]:g} s, outside 30% of 600 s)"
    if secs <= RETIME_BAND[1]:
        return "retime", f"the plain suite takes {secs} s offline on the side slice: within 30% of 600 s, to be re-timed on the main slice"
    return None, None


MEM_RE = re.compile(r"Killed|MemoryError|exit -9\b|signal 9|Cannot allocate memory|out of memory", re.I)


def _mem(rec):
    """Where the 2 GB side slice stopped the candidate (a process killed for memory), or None."""
    for k, r in (rec.get("runs") or {}).items():
        if r.get("rc") in (-9, 137):
            return f"killed in {k}"
    if rec.get("failed") and MEM_RE.search(rec.get("reason") or ""):
        return f"{rec['failed']}: {rec['reason'][:160]}"
    return None


def reuse(name):
    """The original walk's record for name, or None."""
    r = H.jload(os.path.join(OLD_HW, name, "result.json"))
    return r if r and "pass" in r else None


def check2(name, ex, names, rank=None):
    path = os.path.join(H.HW, name, "result.json")
    got = H.jload(path)
    if got and ("pass" in got or got.get("main_slice")):
        return got
    old = reuse(name)
    rec = None
    if old is not None:
        f = old.get("failed")
        base = {"package": name, "checked": now(), "reused": f"original walk ({old.get('checked')})",
                "repository": old.get("repository"), "release": old.get("release")}
        reason3 = old.get("reason") or ""
        if f in REUSE_KEEP or (f == "C3" and "test files" in reason3):
            rec = {**base, "pass": False, "failed": f, "reason": reason3}
        elif f == "C3":   # the original time threshold (<= 30 s): under 420 s too
            rec = {**base, "pass": False, "failed": "size", "reason": f"{reason3} (< {RETIME_BAND[0]:g} s)",
                   "suite_secs": old.get("suite_secs"), "tests": old.get("tests")}
        elif f == "C5":
            rec = {**base, "pass": False, "failed": "C5", "reason": reason3}
        elif old.get("pass"):
            st, why = size(old)
            repo = (old.get("repository") or "").replace("https://github.com/", "")
            e = excluded(name, repo, ex, names)
            rec = {**base, "suite_secs": old.get("suite_secs"), "tests": old.get("tests")}
            if st == "retime":
                rec["retime"] = why
            rec.update({"pass": False, "failed": "size", "reason": why} if st == "fail" else
                       {"pass": False, "failed": "C5", "reason": e} if e else
                       {"pass": None, "reason": "passed the original walk: Step 4's pre-check to do"})
    if rec is None or rec.get("pass") is None:
        while True:
            with H._turn(name):
                _CUR["abort"] = None
                try:
                    rec2 = _fresh(name, ex, names, rec)
                    break
                except Aborted as e:
                    why = str(e)
                    try:
                        os.remove(os.path.join(H.HW, name, "precheck.json"))
                    except OSError:
                        pass
                    print(now(), "ABORTED", name, why, "- probed again from the start", flush=True)
                    if "C:" in why:
                        raise
            time.sleep(60)
        rec = rec2
    rec["rank"] = rank
    H.jdump(rec, path)
    print(now(), "RESULT", name, rec.get("pass"), rec.get("failed"), rec.get("retime") or "",
          rec.get("main_slice") or rec.get("reason") or rec.get("judgement"), flush=True)
    return rec


def _fresh(name, ex, names, rec):
    if rec is None:
        try:
            rec = H.check_meta(name)
        except Aborted:
            raise
        except Exception as e:  # noqa: BLE001
            return {"package": name, "judgement": f"the check itself failed: {e!r}"[:400]}
        if rec.get("pass") is False:
            return rec
        repo = (rec.get("repository") or "").replace("https://github.com/", "")
        e = excluded(name, repo, ex, names)
        if e:
            return {**rec, "pass": False, "failed": "C5", "reason": e}
        try:
            rec = H.check_run(name, rec)
        except Aborted:
            raise
        except H.Judgement as e:
            return {**rec, "judgement": str(e)}
        except Exception as e:  # noqa: BLE001
            return {**rec, "judgement": f"the check itself failed: {e!r}"[:400]}
        m = _mem(rec)
        if m:
            return {**rec, "pass": None, "main_slice": f"needs the main slice to probe: {m} (side slice 2 GB)"}
        if rec.get("failed") == "C3":
            rec.pop("failed")
            rec["pass"] = True
        if rec.get("pass"):
            st, why = size(rec)
            if st == "fail":
                return {**rec, "pass": False, "failed": "size", "reason": why}
            if st == "retime":
                rec["retime"] = why
        if not rec.get("pass"):
            return rec
    # Step 4's pre-check on the 50 parents
    pairs = rec.get("commits")
    if not pairs:   # a reused pass: the original walk's commits
        o = reuse(name) or {}
        pairs = o.get("commits")
        rec.setdefault("pins", o.get("pins", []))
        if not os.path.isdir(os.path.join(H.HW, name, "repo", ".git")) and os.path.isdir(os.path.join(OLD_HW, name, "repo")):
            os.makedirs(os.path.join(H.HW, name), exist_ok=True)
            H.sh(["git", "clone", "-q", "--no-checkout", os.path.join(OLD_HW, name, "repo"), os.path.join(H.HW, name, "repo")],
                 timeout=3600, check=True)
    proj = {"pairs": pairs, "pins": rec.get("pins", [])}
    try:
        pc = P.project(name, proj)
    except Aborted:
        raise
    except Exception as e:  # noqa: BLE001
        if MEM_RE.search(repr(e)):
            return {**rec, "pass": None, "main_slice": f"needs the main slice to probe: pre-check {e!r}"[:300]}
        return {**rec, "pass": False, "failed": "Step 4", "reason": f"pre-check: {e!r}"[:300]}
    if _CUR["abort"]:
        raise Aborted(_CUR["abort"])
    killed = [r for r in pc["pairs"].values() if (r.get("collect") or {}).get("rc") in (-9, 137)]
    if killed:
        return {**rec, "pass": None, "main_slice": f"needs the main slice to probe: pytest killed collecting at "
                                                   f"{len(killed)} parent(s) (side slice 2 GB)"}
    usable = sum(1 for r in pc["pairs"].values() if r.get("usable"))
    rec["usable_pairs"] = usable
    if usable < P.MIN_USABLE:
        return {**rec, "pass": False, "failed": "Step 4", "reason": f"{usable} usable pairs of 50 (< {P.MIN_USABLE})"}
    if rec.get("retime"):
        return {**rec, "pass": None, "provisional": "passes every other criterion; " + rec["retime"]}
    return {**rec, "pass": True}


def _clone(name, repo):
    """As heldout_select._clone, single branch (blobs fetched on demand; full first-parent history is needed for the
    50 qualifying commits before the fixed date, so no depth limit)."""
    d = os.path.join(H.HW, name, "repo")
    if not os.path.isdir(os.path.join(d, ".git")):
        os.makedirs(os.path.dirname(d), exist_ok=True)
        H.sh(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", "--single-branch",
              f"https://github.com/{repo}.git", d], timeout=3600, check=True)
    rc, head = H.sh(["git", "-C", d, "symbolic-ref", "--short", "refs/remotes/origin/HEAD"])
    branch = head.strip() if rc == 0 else None
    if not branch:
        rc, out = H.sh(["git", "-C", d, "branch", "-r"])
        branch = (out.split() or ["origin/main"])[0]
    rc, c = H.sh(["git", "-C", d, "rev-list", "-1", f"--before={H.FIXED}", "--first-parent", branch], check=True)
    return d, branch, c.strip()


H._clone = _clone


def tidy(name, rec):
    """A rejected candidate, or one that needs the main slice: its clone and environments are removed at once (our own
    probe folders); result.json stays."""
    if rec.get("pass") is False or rec.get("main_slice"):
        for sub in ("repo", "venv", "env-precheck", "tmp"):
            shutil.rmtree(os.path.join(H.HW, name, sub), ignore_errors=True)
        for x in glob.glob(os.path.join(H.HW, name, "*.xml")):
            os.remove(x)


def walk():
    import threading
    os.makedirs(H.OUTD, exist_ok=True)
    ex, names = exclusions2()
    H.jdump({"repositories": ex, "names": names}, os.path.join(H.OUTD, "exclusions.json"))
    top = H.jload(os.path.join(OLD_OUTD, "top-pypi-packages.json"))
    order = [(None, n) for n in H.PLAN] + [(i, n) for i, n in enumerate(top["rows"], 1) if i <= MAX_RANK]
    state = {"rule": RULE, "started": now(), "examined": [], "taken": [], "provisional": [], "main_slice": [],
             "stopped": None, "max_rank": MAX_RANK}
    stop = threading.Event()
    threading.Thread(target=_watch, args=(stop,), daemon=True).start()
    seen = set()
    try:
        for rank, n in order:
            if len(state["taken"]) >= WANT:
                break
            if H.norm(n) in seen:
                continue
            seen.add(H.norm(n))
            if c_free() < C_MIN:
                state["stopped"] = {"rank": rank, "package": n, "why": f"C: has {c_free() / 1e9:.1f} GB free (< 15 GB)"}
                break
            try:
                rec = check2(n, ex, names, rank)
            except Aborted as e:
                state["stopped"] = {"rank": rank, "package": n, "why": str(e)}
                break
            state["examined"].append({k: rec.get(k) for k in ("rank", "package", "repository", "pass", "failed", "reason",
                                                              "judgement", "main_slice", "provisional", "retime",
                                                              "suite_secs", "tests", "usable_pairs", "reused")})
            if rec.get("pass"):
                state["taken"].append(n)
            elif rec.get("provisional"):
                state["provisional"].append(n)
            elif rec.get("main_slice"):
                state["main_slice"].append(n)
                tidy(n, rec)
            elif "judgement" in rec:
                state["stopped"] = {"rank": rank, "package": n, "why": rec["judgement"]}
                H.jdump(state, os.path.join(H.OUTD, "walk.json"))
                break
            else:
                tidy(n, rec)
            H.jdump(state, os.path.join(H.OUTD, "walk.json"))
        else:
            if len(state["taken"]) < WANT and not state["stopped"]:
                state["stopped"] = {"rank": MAX_RANK, "package": None,
                                    "why": f"rank {MAX_RANK} reached with {len(state['taken'])} passing"}
    finally:
        stop.set()
    state["ended"] = now()
    H.jdump(state, os.path.join(H.OUTD, "walk.json"))
    write(state)
    return state


def write(state=None):
    state = state or H.jload(os.path.join(H.OUTD, "walk.json"))
    L = ["# Second held-out set: candidates examined", "",
         f"> Rule: {RULE}. Preparation only: no tool ran on any candidate. Added after the first held-out results were "
         "seen; reported separately from the original six, whatever it shows. Generated " + now() + " by "
         "research/v2/heldout2_select.py.", "",
         f"Taken: {', '.join(state['taken']) or 'none yet'}. Provisional (to be re-timed on the main slice): "
         f"{', '.join(state.get('provisional') or []) or 'none'}. Needs the main slice to probe: "
         f"{', '.join(state.get('main_slice') or []) or 'none'}." + (f" Stopped at {state['stopped']['package']}: "
                                                                  f"{state['stopped']['why']}." if state.get("stopped") else ""),
         "", "| # | Rank | Candidate | Repository | Result | Suite s (offline) | Tests | Usable pairs | Recorded by |",
         "|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(state["examined"], 1):
        res = "**pass**" if r.get("pass") else (f"{r['main_slice']}" if r.get("main_slice") else
                                              f"provisional pass: {r['provisional']}" if r.get("provisional") else
                                              f"judgement: {r['judgement']}" if r.get("judgement") else
                                              f"fail {r.get('failed')}: {r.get('reason')}")
        L.append(f"| {i} | {r.get('rank') or 'plan'} | {r['package']} | {r.get('repository') or '-'} | {res} | "
                 f"{r.get('suite_secs') or '-'} | {r.get('tests') or '-'} | {r.get('usable_pairs') or '-'} | "
                 f"{'original walk' if r.get('reused') else 'this probe'} |")
    open(os.path.join(H.OUTD, "SELECTION.md"), "w").write("\n".join(L) + "\n")


def main():
    a = sys.argv[1:]
    if a[:1] == ["walk"]:
        walk()
    elif a[:1] == ["write"]:
        write()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
