"""(2026-12-05, user) Self-test of NameRTS's own isolation mode on the held-out lane, before boto3 and the later
held-out projects start with it: one networkx pair (its first ok row by rank), NameRTS's set-up and selection
  plain  : one process, as every stored run (NAMERTS_WORKERS=1): must reproduce the stored row
  iso:N  : `pytest -n N --dist=isolation` (NAMERTS_WORKERS=N)
each in a unit of its own with the held-out lane's CPUs and memory limit (heldout_lane.sh), its anonymous memory
sampled every second (page cache left out). Then `decide` picks the pool n for the lane: NameRTS's default for projects
it never configured (NameBDP n=60) if that fits, else the largest n whose estimated peak stays within 3 GB with a
2x margin per worker (other projects' workers can be heavier than networkx's).

  python nr_iso_selftest.py run plain|iso:N     (held-out b1-venv Python; PROVISO_WORK as the lane)
  python nr_iso_selftest.py decide              (-> results/heldout/NAMERTS_ISOLATION_SELFTEST.md, pool file; exit 1 = fail)
  python nr_iso_selftest.py mark PROJECT        (rows of PROJECT without namerts_mode get "one process")
"""
import glob
import json
import os
import sys
import threading
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heldout_b1 as H  # noqa: E402

RES = H.RES
OUT = os.path.join(RES, "heldout", "namerts_isolation_selftest.json")
MD = os.path.join(RES, "heldout", "NAMERTS_ISOLATION_SELFTEST.md")
POOL_FILE = os.path.expanduser("~/proviso-work/v2/overnight/heldout-namerts-pool")
PROJECT = "networkx"
BUDGET_MB = 3072
DEFAULT_N = 60   # NameBDP's default (src/namebdp.py), used by NameRTS for any project it never configured


def _cg():
    return "/sys/fs/cgroup" + open("/proc/self/cgroup").read().strip().split("::", 1)[1]


class Sampler(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.peak, self.stop = 0, False
        self.path = os.path.join(_cg(), "memory.stat")

    def run(self):
        while not self.stop:
            try:
                for line in open(self.path):
                    if line.startswith("anon "):
                        self.peak = max(self.peak, int(line.split()[1]) // 1048576)
                        break
            except OSError:
                pass
            time.sleep(1)


def oom_kills():
    try:
        for line in open(os.path.join(_cg(), "memory.events")):
            if line.startswith("oom_kill "):
                return int(line.split()[1])
    except OSError:
        return None


def load():
    return json.load(open(OUT)) if os.path.exists(OUT) else {"project": PROJECT, "runs": {}}


def save(res):
    tmp = OUT + ".tmp"
    json.dump(res, open(tmp, "w"), indent=1, default=str)
    os.replace(tmp, OUT)


def run(mode):
    import b1
    import namerts_setting_rerun as NS
    import pipeline as PL
    H.register()
    b1.use(PROJECT)
    res = load()
    rows = sorted((r for _, r in NS._rows(PROJECT)
                   if all((r.get(sc) or {}).get("tools", {}).get("namerts") and
                          not r[sc]["tools"]["namerts"].get("did_not_run") for sc in ("S", "F"))),
                  key=lambda r: r.get("rank") if r.get("rank") is not None else 10 ** 9)
    row = next((r for r in rows if r["id"] == res.get("pair")), None) or rows[0]
    res["pair"], res["rank"] = row["id"], row.get("rank")
    setting = {"NAMERTS_WORKERS": "1" if mode == "plain" else mode.split(":", 1)[1]}
    c, p = row["id"], row["parent"]
    d = os.path.join(PL.WORK, "b1", c[:12])
    rec = {"setting": setting, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    s = Sampler()
    s.start()
    k0 = oom_kills()
    try:
        tree = PL.make_tree("nriso-selftest", p)
        b1.use_targets(tree)
        o = NS.one(tree, p, c, d, row, os.path.join(d, f"nr-cache-selftest-{mode.replace(':', '')}"), setting)
        rec.update({"init_s": o["init_s"], "did_not_run": o.get("did_not_run")})
        for sc in ("S", "F"):
            if sc in o:
                e = o[sc]["entry"]
                rec[sc] = {k: e.get(k) for k in ("selected", "files", "time_share", "missed", "missed_visible")}
                rec[sc]["selected_files"] = o[sc]["selected_files"]
                st = row[sc]["tools"]["namerts"]
                rec[sc]["stored"] = {k: st.get(k) for k in ("selected", "files", "time_share", "missed")}
    except Exception:  # noqa: BLE001
        rec["error"] = traceback.format_exc()[-1500:]
    s.stop = True
    s.join(3)
    k1 = oom_kills()
    rec["anon_peak_mb"] = s.peak
    rec["oom_kills"] = None if k0 is None or k1 is None else k1 - k0
    res["runs"][mode] = rec
    save(res)
    print(mode, json.dumps({k: rec.get(k) for k in ("init_s", "anon_peak_mb", "oom_kills", "did_not_run")}),
          (rec.get("error") or "")[-300:], flush=True)


def decide():
    res = load()
    R = res["runs"]
    plain = R.get("plain") or {}
    isos = sorted(((int(k.split(":")[1]), v) for k, v in R.items() if k.startswith("iso:")), key=lambda x: x[0])
    fails = []
    if plain.get("error") or not plain:
        fails.append("the one-process run failed")
    for sc in ("S", "F"):
        x = plain.get(sc) or {}
        if x and any(x.get(k) != (x.get("stored") or {}).get(k) for k in ("selected", "files", "missed")):
            fails.append(f"the one-process run does not reproduce the stored row in {sc}")
    for n, v in isos:
        if v.get("error"):
            fails.append(f"iso:{n} failed")
        if v.get("did_not_run"):
            fails.append(f"iso:{n}: NameRTS's run was interrupted")
        if v.get("oom_kills"):
            fails.append(f"iso:{n}: {v['oom_kills']} process(es) killed for memory")
        if not (v.get("S") or v.get("F")):
            fails.append(f"iso:{n}: no selection")
    if len(isos) < 2:   # (2026-12-06) a run whose unit was killed for memory saves no result: that is a failure
        fails.append(f"{2 - len(isos)} of the 2 isolated runs left no result (unit killed for memory before "
                     "it could save one; see the unit's journal)")
    n_pick, per, base = None, None, None
    if len(isos) >= 2 and not fails:
        (n1, v1), (n2, v2) = isos[0], isos[-1]
        per = max(1.0, (v2["anon_peak_mb"] - v1["anon_peak_mb"]) / (n2 - n1))
        base = v1["anon_peak_mb"] - n1 * per
        fit = int((BUDGET_MB - base) // (2 * per))
        n_pick = DEFAULT_N if fit >= DEFAULT_N else max(2, fit)
        if fit < 2:
            fails.append(f"no pool of 2 or more fits: base {base:.0f} MB, {per:.0f} MB per worker")
    L = ["# NameRTS's isolation mode on the held-out lane: self-test", "",
         f"Generated by `nr_iso_selftest.py decide` ({time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())}); data: "
         "`results/heldout/namerts_isolation_selftest.json`.", "",
         f"- Pair: {PROJECT} {res.get('pair', '?')[:12]} (rank {res.get('rank')}), NameRTS's set-up and selection only, "
         "each mode in a unit of its own with the held-out lane's limits (CPUs 6,7,8,10,11, MemoryMax 3.5 GB).",
         "- One process: `xargs -a tests_to_run.txt pytest` (as every stored run). Isolation: "
         "`xargs -a tests_to_run.txt pytest -n N --dist=isolation` (NameRTS's own mode; each test file in a fresh "
         "process).",
         "- Memory: the unit's anonymous memory, sampled every second (page cache left out).", "",
         "| Mode | Set-up s | Anon peak MB | Killed for memory | S: selected / files / missed | F: selected / files / missed | Stored (S; F) |",
         "|---|---|---|---|---|---|---|"]
    for k in ["plain"] + [f"iso:{n}" for n, _ in isos]:
        v = R.get(k) or {}
        cell = lambda sc: ("—" if not v.get(sc) else
                           f"{v[sc]['selected']} / {v[sc]['files']} / {len(v[sc].get('missed') or [])}")
        st = lambda sc: ("—" if not v.get(sc) else
                         f"{v[sc]['stored']['selected']} / {v[sc]['stored']['files']} / {len(v[sc]['stored'].get('missed') or [])}")
        L.append(f"| {'one process' if k == 'plain' else k} | {v.get('init_s')} | {v.get('anon_peak_mb')} | "
                 f"{v.get('oom_kills')} | {cell('S')} | {cell('F')} | {st('S')}; {st('F')} |")
    if isos and plain.get("S"):
        for n, v in isos:
            for sc in ("S", "F"):
                a, b = set((plain.get(sc) or {}).get("selected_files") or []), set((v.get(sc) or {}).get("selected_files") or [])
                L.append(f"- iso:{n} against one process, {sc}: {len(b - a)} test files only in isolation, "
                         f"{len(a - b)} only in one process.")
    L.append("")
    if fails:
        L.append("**Result: FAILED** — " + "; ".join(fails) + ". The lane stops before boto3 and waits for the user.")
    else:
        L.append(f"**Result: passed.** Pool for boto3 and the later held-out projects: **n = {n_pick}** "
                 f"(estimated {per:.0f} MB per pre-started worker and {base:.0f} MB besides; NameRTS's own default for "
                 f"projects it never configured is {DEFAULT_N}; "
                 + ("it fits" if n_pick == DEFAULT_N else
                    f"{DEFAULT_N} does not fit in {BUDGET_MB} MB with a 2x margin per worker, so the largest that does")
                 + "). Each row states it (`namerts_mode`).")
    open(MD, "w").write("\n".join(L) + "\n")
    res["decision"] = {"fails": fails, "pool": n_pick, "per_worker_mb": per, "base_mb": base}
    save(res)
    if not fails:
        open(POOL_FILE, "w").write(f"{n_pick}\n")
    print(MD, res["decision"])
    sys.exit(1 if fails else 0)


def mark(project):
    """Rows written before namerts_mode existed: NameRTS ran in one process (every run script's NAMERTS_WORKERS=1)."""
    mode = {"mode": "one process", "pool": 1, "command": "xargs -a tests_to_run.txt pytest",
            "why": "as every stored NameRTS run (NAMERTS_WORKERS=1); to be redone in isolation with the full rerun",
            "marked": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for f in sorted(glob.glob(os.path.join(RES, "heldout", "b1", project, "rows.w*.jsonl"))):
        lines, n = [], 0
        for line in open(f):
            if not line.strip():
                continue
            r = json.loads(line)
            if "namerts_mode" not in r:
                r["namerts_mode"] = mode
                n += 1
            lines.append(json.dumps(r) + "\n")
        tmp = f + ".tmp"
        open(tmp, "w").writelines(lines)
        os.replace(tmp, f)
        print(f, "marked", n, "of", len(lines))


if __name__ == "__main__":
    a = sys.argv[1:]
    {"run": lambda: run(a[1]), "decide": decide, "mark": lambda: mark(a[1])}[a[0]]()
