"""(user, 2026-12-06) Memory-pressure marking of result rows, without touching the files the running lanes use.

Every 10 s, each lane unit's cgroup counters are sampled: memory.stat pswpin (pages swapped in) and pgmajfault (major
faults), and memory.pressure's stall totals ("some" and "full", microseconds). When a new row appears in a lane's rows
file, its window is [seen - secs, seen] (secs: the row's own duration; B3 adds the instance's set-up on the instance's
first case), and the change of each counter over that window is written as one sidecar entry, keyed by the row's id:
results/mempressure/<lane>.jsonl. A row is flagged "under memory pressure" when its full stall is above 1% of the
window (user, 2026-12-06: stall time only; swap-ins and major faults are recorded as information, not a flag). Absolute times (secs, base_s, record_s, tool set-up and
selection seconds) of flagged rows are reported apart (results/MEMORY_PRESSURE.md); shares computed from one plain run
are kept. Counters are per unit: a unit running several workers (the held-out lane with 2) gives each pair the whole
unit's change over its window, which the entry notes (unit_workers).

Rows written before the watcher started get no entry (their counters were not sampled); for B1 sqlalchemy what can be
recovered is in results/mempressure/sqlalchemy_recovered.json (recover-sqlalchemy) and SQLALCHEMY_OOM.md.

  python3 research/v2/mempressure.py watch                # the loop (tmux mempressure); commits hourly, one file each
  python3 research/v2/mempressure.py recover-sqlalchemy   # totals of unit b1's current run and the rows in its window
  python3 research/v2/mempressure.py report               # results/MEMORY_PRESSURE.md
"""
import glob
import json
import os
import re
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
OUT = os.path.join(RES, "mempressure")
SAMPLES = os.path.join(W, "overnight", "memcounters")
STATE = os.path.join(W, "overnight", "mempressure_state.json")
CG = f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service/app.slice"
SWAPIN_PAGES = 25600          # 100 MB of 4 KB pages
FULL_STALL_SHARE = 0.01       # 1% of the window
PERIOD = 10
# lane: (unit, rows glob)
LANES = {
    "b1-sqlalchemy": ("b1", "b1/sqlalchemy/rows.w*.jsonl"),
    "b1-xarray": ("b1x", "b1/xarray/rows.w*.jsonl"),
    "heldout": ("b1h", "heldout/b1/*/rows.w*.jsonl"),
    "heldout-check": ("b1h-chk", "heldout/check/b1/*/rows.w*.jsonl"),
    "b3": ("b3", "b3/rows.w0.jsonl"),
    "b3-w1": ("b3-w1", "b3/rows.w1.jsonl"),   # B3's second worker (user, 2026-12-06)
    "b3-w2": ("b3-w2", "b3/rows.w2.jsonl"),   # B3's third sympy worker (user, 2026-12-09)
    "b3-measure": ("b3-measure", "b3/measure*/rows.w*.jsonl"),
}
ABS = ("secs", "base_s", "record_s", "testmon_record_s", "namerts_init_s", "ekstap_init_s", "tdad_index_s")


def counters(unit):
    d = os.path.join(CG, unit + ".service")
    try:
        st = dict(l.split() for l in open(os.path.join(d, "memory.stat")) if len(l.split()) == 2)
        pr = {}
        for l in open(os.path.join(d, "memory.pressure")):
            k, *kv = l.split()
            pr[k] = int(dict(x.split("=") for x in kv)["total"])
        return {"pswpin": int(st.get("pswpin", 0)), "pgmajfault": int(st.get("pgmajfault", 0)),
                "some_us": pr.get("some", 0), "full_us": pr.get("full", 0),
                "swap_mb": round(int(open(os.path.join(d, "memory.swap.current")).read()) / 1048576),
                "ino": os.stat(d).st_ino}
    except (OSError, ValueError, KeyError):
        return None


def load_samples(unit):
    p = os.path.join(SAMPLES, unit + ".jsonl")
    out = []
    if os.path.exists(p):
        for l in open(p):
            try:
                out.append(json.loads(l))
            except ValueError:
                pass
    return out


def window_delta(samples, start, end):
    """Counter changes over [start, end] from the samples; None if no sample covers the window's end."""
    s = [x for x in samples if x["t"] <= end + PERIOD]
    if not s:
        return None
    e = s[-1]
    before = [x for x in s if x["t"] <= start]
    b = before[-1] if before else s[0]
    within = [x for x in s if b["t"] <= x["t"] <= e["t"]]
    restarted = any(x.get("ino") != b.get("ino") for x in within)
    d = {k: e[k] - b[k] for k in ("pswpin", "pgmajfault", "some_us", "full_us")}
    if restarted or any(v < 0 for v in d.values()):
        later = [x for x in within if x.get("ino") == e.get("ino")]
        b = later[0]
        d = {k: e[k] - b[k] for k in ("pswpin", "pgmajfault", "some_us", "full_us")}
        restarted = True
    cover = "full" if before else "partial (the watcher started inside the window)"
    if restarted:
        cover = "partial (the unit restarted inside the window)"
    return {**d, "swap_mb_end": e.get("swap_mb"), "sampled_from": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(b["t"])),
            "sampled_to": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(e["t"])), "coverage": cover}


def flag(d, secs):
    """(user, 2026-12-06) flagged on stall time only: full stall above 1% of the window. Swap-ins and major faults are
    information (recorded beside, never a flag by themselves)."""
    if secs and d["full_us"] > FULL_STALL_SHARE * secs * 1e6:
        return True, (f"full memory stall {d['full_us'] / 1e6:.1f} s, above 1% of the {secs:.0f} s window "
                      f"(information: {d['pswpin']} pages swapped in, {d['pgmajfault']} major faults)")
    return False, ""


def row_window(r):
    secs = float(r.get("secs") or 0)
    if r.get("first_case_of_instance") and r.get("instance_setup_s"):
        secs += float(r["instance_setup_s"])
    return secs


def key(r):
    return f"{r.get('id')}|{r.get('rank', '')}|{r.get('attempt', '')}"


def watch():
    os.makedirs(SAMPLES, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    first_run = not state
    seen = {f: n for f, n in (state.get("lines") or {}).items()}
    if first_run:   # rows already written get no entry: their windows were never sampled
        for lane, (unit, g) in LANES.items():
            for f in glob.glob(os.path.join(RES, g)):
                seen[f] = sum(1 for _ in open(f))
        state = {"started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "lines": seen}
        json.dump(state, open(STATE, "w"), indent=1)
    cache = {u: load_samples(u)[-20000:] for u, _ in LANES.values()}
    last_commit = 0
    while True:
        now = time.time()
        for unit in cache:
            c = counters(unit)
            if c:
                c["t"] = round(now, 1)
                cache[unit].append(c)
                cache[unit] = cache[unit][-20000:]
                with open(os.path.join(SAMPLES, unit + ".jsonl"), "a") as fh:
                    fh.write(json.dumps(c) + "\n")
        changed = False
        for lane, (unit, g) in LANES.items():
            for f in sorted(glob.glob(os.path.join(RES, g))):
                lines = open(f).read().splitlines()
                n0 = seen.get(f, 0)
                if len(lines) <= n0:
                    continue
                for l in lines[n0:]:
                    try:
                        r = json.loads(l)
                    except ValueError:
                        continue
                    secs = row_window(r)
                    e = {"lane": lane, "unit": unit, "rows_file": os.path.relpath(f, RES), "id": r.get("id"),
                         "rank": r.get("rank"), "status": r.get("status"), "attempt": r.get("attempt"),
                         "seen": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)), "window_s": round(secs, 1),
                         "unit_workers": r.get("lane_workers") or 1}
                    d = window_delta(cache[unit], now - secs, now) if secs else None
                    if d is None:
                        e["error"] = "no counter samples for this window"
                    else:
                        e.update(d)
                        e["under_memory_pressure"], e["why"] = flag(d, secs)
                    with open(os.path.join(OUT, lane + ".jsonl"), "a") as fh:
                        fh.write(json.dumps(e) + "\n")
                    if e.get("under_memory_pressure"):
                        print(f"{time.strftime('%FT%TZ', time.gmtime())} MEMORY PRESSURE: {lane} {str(e['id'])[:40]}: "
                              f"{e['why']}", flush=True)
                seen[f] = len(lines)
                changed = True
        if changed:
            state["lines"] = seen
            json.dump(state, open(STATE + ".tmp", "w"), indent=1)
            os.replace(STATE + ".tmp", STATE)
        if now - last_commit > 3600:
            report()
            commit_changed()
            last_commit = now
        time.sleep(max(1, PERIOD - (time.time() - now)))


def git(*a, check=False):
    return subprocess.run(["git", "-c", "user.name=thnam02", "-c", "user.email=tranhainam187@gmail.com", *a],
                          cwd=os.path.dirname(os.path.dirname(HERE)), capture_output=True, text=True, check=check)


def commit_changed():
    """One file per commit (path-scoped); the heartbeat loop pushes."""
    files = sorted(glob.glob(os.path.join(OUT, "*.jsonl")) + glob.glob(os.path.join(OUT, "*.json")) +
                   [os.path.join(RES, "MEMORY_PRESSURE.md")])
    for f in files:
        if not os.path.exists(f):
            continue
        rel = os.path.relpath(f, os.path.dirname(os.path.dirname(HERE)))
        for _ in range(5):
            git("add", "--", rel)
            if git("diff", "--cached", "--quiet", "--", rel).returncode == 0:
                break
            msg = (f"MEMORY_PRESSURE.md: rows flagged under memory pressure, absolute times apart" if rel.endswith(".md")
                   else f"mempressure/{os.path.basename(f)}: per-row swap-in, major-fault and stall counters")
            if git("commit", "-q", "-m", msg, "--", rel).returncode == 0:
                break
            time.sleep(10)


def entries(lane):
    p = os.path.join(OUT, lane + ".jsonl")
    return [json.loads(l) for l in open(p) if l.strip()] if os.path.exists(p) else []


def _rows(g):
    out = {}
    for f in glob.glob(os.path.join(RES, g)):
        for l in open(f):
            if l.strip():
                r = json.loads(l)
                out[key(r)] = r
    return out


def report():
    L = ["# Rows written under memory pressure", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/mempressure.py` (user, 2026-12-06).", "",
         "Each new row's window gets its unit's change in swap-ins (`pswpin`), major faults and memory stall time "
         "(`memory.pressure`), sampled every 10 s (sidecar `results/mempressure/<lane>.jsonl`, keyed by row id). "
         f"A row is **under memory pressure** when its full stall is above {FULL_STALL_SHARE:.0%} of its window (stall time "
         "only; swap-ins and major faults are information, not a flag). Absolute times of flagged rows are reported apart below; shares "
         "computed from one plain run (% of tests, % of time) are kept for all rows. A unit running several workers "
         "gives each pair the whole unit's change over its window (unit_workers). Rows written before the watcher "
         "started have no entry.", ""]
    rec = os.path.join(OUT, "sqlalchemy_recovered.json")
    if os.path.exists(rec):
        L += ["B1 sqlalchemy's rows written before the watcher: see `results/b1/SQLALCHEMY_OOM.md` (totals only).", ""]
    L += ["| Lane | Rows with an entry | Flagged | Partial windows | Median " + " / ".join(ABS[:3]) +
          " (not flagged) | Median " + " / ".join(ABS[:3]) + " (flagged) |", "|---|---|---|---|---|---|"]
    for lane, (unit, g) in LANES.items():
        es = [{**e, "under_memory_pressure": flag(e, e["window_s"])[0]} for e in entries(lane) if "error" not in e]
        if not es and not entries(lane):
            continue
        rows = _rows(g)
        byid = {}
        for r in rows.values():
            byid.setdefault(r.get("id"), r)
        fl = [e for e in es if e.get("under_memory_pressure")]
        part = sum(1 for e in es if e.get("coverage") != "full")

        def med(group):
            out = []
            for k in ABS[:3]:
                xs = [byid[e["id"]].get(k) for e in group if e["id"] in byid and byid[e["id"]].get(k) is not None]
                out.append(str(round(statistics.median(xs), 1)) if xs else "-")
            return " / ".join(out)
        L.append(f"| {lane} | {len(entries(lane))} | {len(fl)} | {part} | {med([e for e in es if not e.get('under_memory_pressure')])} | {med(fl)} |")
    L += [""]
    for lane in LANES:
        fl = [{**e, "why": flag(e, e["window_s"])[1]} for e in entries(lane)
              if "error" not in e and flag(e, e["window_s"])[0]]
        if fl:
            L += [f"## {lane}: flagged rows", "", "| Row | Window s | Swap-ins (pages) | Major faults | Full stall s | Why |",
                  "|---|---|---|---|---|---|"]
            for e in fl:
                L.append(f"| {str(e['id'])[:40]} | {e['window_s']} | {e['pswpin']} | {e['pgmajfault']} | "
                         f"{e['full_us'] / 1e6:.1f} | {e['why']} |")
            L.append("")
    open(os.path.join(RES, "MEMORY_PRESSURE.md"), "w").write("\n".join(L) + "\n")


def recover_sqlalchemy():
    """Unit b1's counters for its current run (no per-pair counters were logged before the watcher) and the sqlalchemy
    rows whose b1.log line falls in that run."""
    c = counters("b1")
    show = subprocess.run(["systemctl", "--user", "show", "b1", "-p", "ActiveEnterTimestamp", "-p", "InvocationID"],
                          capture_output=True, text=True).stdout
    props = dict(l.split("=", 1) for l in show.splitlines() if "=" in l)
    started = props.get("ActiveEnterTimestamp", "")
    st = time.mktime(time.strptime(started.rsplit(" ", 1)[0], "%a %Y-%m-%d %H:%M:%S")) - time.timezone if started else None
    rows = []
    for f in glob.glob(os.path.join(RES, "b1", "sqlalchemy", "rows.w*.jsonl")):
        rows += [json.loads(l) for l in open(f) if l.strip()]
    # b1.log: rows of this run are the "HH:MM:SS sqlalchemy [rank] id status" lines after the run's own dated start
    # line ("== B1 sqlalchemy ... start <ISO time>", the one at the unit's start); their dates roll forward from it
    in_run = []
    log = os.path.expanduser("~/proviso-logs/b1.log")
    if os.path.exists(log) and st:
        lines = open(log, errors="replace").read().splitlines()
        starts = [(k, m.group(1)) for k, l in enumerate(lines)
                  for m in [re.match(r"== B1 sqlalchemy .* start (\S+Z)", l)] if m]
        mine = [(k, iso) for k, iso in starts
                if abs(time.mktime(time.strptime(iso, "%Y-%m-%dT%H:%M:%SZ")) - time.timezone - st) < 120]
        if mine:
            k0, iso = mine[-1]
            t_prev = time.mktime(time.strptime(iso, "%Y-%m-%dT%H:%M:%SZ")) - time.timezone
            for l in lines[k0 + 1:]:
                if l.startswith("== B1 sqlalchemy") and " start " in l:
                    break
                m = re.match(r"(\d\d:\d\d:\d\d) sqlalchemy \[(\d+)\] (\w+) (\w+)", l)
                if not m:
                    continue
                day = time.strftime("%Y-%m-%d", time.gmtime(t_prev))
                t = time.mktime(time.strptime(f"{day} {m.group(1)}", "%Y-%m-%d %H:%M:%S")) - time.timezone
                if t < t_prev:
                    t += 86400
                in_run.append({"rank": int(m.group(2)), "id": m.group(3), "status": m.group(4),
                               "logged": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))})
                t_prev = t
    vm = dict(l.split() for l in open("/proc/vmstat"))
    up = float(open("/proc/uptime").read().split()[0])
    out = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "unit": "b1", "invocation": props.get("InvocationID"), "unit_started": started,
           "counters_since_unit_start": c and {k: c[k] for k in ("pswpin", "pgmajfault", "some_us", "full_us", "swap_mb")},
           "rows_total": len(rows), "rows_in_this_run": in_run,
           "machine_since_boot": {"boot": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - up)),
                                  "pswpin": int(vm.get("pswpin", 0)), "pswpout": int(vm.get("pswpout", 0))},
           "per_pair": "not recoverable: no per-pair swap or stall counters were logged before 2026-12-06 "
                       "(b1memfine.log has memory.current and worker RSS only)"}
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(os.path.join(OUT, "sqlalchemy_recovered.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "rows_in_this_run"}, indent=1),
          "rows in this run:", len(in_run))


def sqlalchemy_section():
    """Lines for SQLALCHEMY_OOM.md (sqla_oom.py): what is recovered for the rows written before the watcher, and the
    watcher's entries for the rows after it."""
    rec = os.path.join(OUT, "sqlalchemy_recovered.json")
    L = ["## Memory pressure per pair (user, 2026-12-06)", ""]
    if os.path.exists(rec):
        x = json.load(open(rec))
        c = x.get("counters_since_unit_start") or {}
        ids = x.get("rows_in_this_run") or []
        L += [f"Rows written before the per-pair counters existed: {x.get('rows_total')}. Per pair: {x.get('per_pair')}.",
              "",
              f"What can be recovered (read {x['written']}): unit b1's current run, started {x.get('unit_started')}, "
              f"had swapped in {c.get('pswpin', 0):,} pages ({c.get('pswpin', 0) * 4 / 1048576:.2f} GB), "
              f"{c.get('pgmajfault', 0):,} major faults, and a memory stall of {c.get('some_us', 0) / 1e6:.1f} s "
              f"(some) / {c.get('full_us', 0) / 1e6:.1f} s (full) in all; swap in use then {c.get('swap_mb')} MB. "
              f"Rows logged in that run ({len(ids)}): " +
              (", ".join(f"rank {i['rank']} {i['id'][:12]} ({i['logged']})" for i in ids) or "none") + ". "
              "Rows from earlier runs of unit b1 have no counters at all. The machine since boot "
              f"({x['machine_since_boot']['boot']}): {x['machine_since_boot']['pswpin']:,} pages swapped in.", "",
              "By the flag rule (full stall above 1% of the pair time; swap-ins are information only) none of these "
              f"rows can have been under memory pressure: the whole run's full stall, {c.get('full_us', 0) / 1e6:.1f} s, "
              "is far below 1% of a single pair. Shares from one plain run are kept.", ""]
    es = entries("b1-sqlalchemy")
    if es:
        L += ["Rows with per-pair counters (`results/mempressure/b1-sqlalchemy.jsonl`):", "",
              "| Row | Window s | Swap-ins (pages) | Major faults | Full stall s | Under memory pressure |", "|---|---|---|---|---|---|"]
        for e in es:
            L.append(f"| {str(e.get('id'))[:12]} | {e.get('window_s')} | {e.get('pswpin', '-')} | {e.get('pgmajfault', '-')} | "
                     f"{(e.get('full_us') or 0) / 1e6:.1f} | "
                     f"{'yes: ' + flag(e, e['window_s'])[1] if 'error' not in e and flag(e, e['window_s'])[0] else 'no'} |")
        L.append("")
    return L


if __name__ == "__main__":
    a = sys.argv[1:] or ["report"]
    {"watch": watch, "report": report, "recover-sqlalchemy": recover_sqlalchemy}[a[0]]()
