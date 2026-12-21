"""warm_pairs2.py (user, 2026-12-21, warm base round 2, evidence b and d): one pair per project (18; warm_timing.pick:
a pair Track F timed whose change reads the base snapshot), on the PC, beside B1c (seconds here are of a loaded machine;
the paper's come from the quiet block). Each step in a fresh process:
  1 recording at the parent with the branch, all warming on; every step's seconds;
  2 v2.6.1, from an empty .dc-engine: its first selection on the pair's change writes the caches this change needs;
    the ones it does not need are written by v2.6.1's own functions with the arguments its selection passes ("direct");
  3 every cache file of 1 is compared with v2.6.1's, byte for byte. A file that differs is taken twice more by v2.6.1:
    if v2.6.1 also differs from itself there, the entries that vary are named;
  4 the branch's first selection from the state 1 left: base samples, import-only passes, analyses computed (all must be
    0), and its selection against v2.6.1's.
Rows: results/warm_base2/pairs.jsonl.   python warm_pairs2.py run [PROJECT ...] | report | step KIND JOB"""
import hashlib
import json
import os
import shutil
import statistics
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import trackf as T  # noqa: E402
import warm_timing as WT  # noqa: E402

BRANCH = os.environ.get("WARM_SRC") or os.path.expanduser("~/wp-warm/src")
V261 = os.environ.get("V261_SRC") or os.path.expanduser("~/wp-v261/src")
OUT = os.environ.get("WP_OUT") or os.path.join(HERE, "results", "warm_base2")
WORKD = os.path.join(T.W, "warm_pairs2")
CACHES = ("importstate_base.json", "import_funcs.json", "lookup_patterns.json", "names_index3.json")


# (2026-12-21 ~19:15Z) both versions run from folders whose paths are equally long: a value whose order follows memory
# addresses (sqlglot's _CANONICALIZE_TYPES = tuple({classes})) comes out differently when the tool's path has another
# length, whatever the version (sqlglot's first row, pairs_superseded.jsonl: branch 28 characters, v2.6.1 27)
assert len(BRANCH) == len(V261) or sys.argv[1:2] in (["report"], ["items"]), (BRANCH, V261)


def commit(src):
    """The commit a src folder is of: git, or the COMMIT file beside a copy without git (cloud)."""
    c = os.path.join(os.path.dirname(src), "COMMIT")
    return open(c).read().strip() if os.path.exists(c) else T.git(os.path.dirname(src), "rev-parse", "HEAD")


def pairs():
    """{project: (bench, id, parent)}: warm_timing.pick's pairs; WP_ITEMS: the list written on the PC (`items`)."""
    if os.environ.get("WP_ITEMS"):
        return json.load(open(os.environ["WP_ITEMS"]))
    pk = {k: v[0] for k, v in WT.pick().items()}
    return {p: (b, i, r["parent"]) for b, p, i, sc, r, st in T.items() if pk.get((b, p)) == i}


def step(kind, job):
    j = json.load(open(job))
    b1m, PL, py = T.setup(j["bench"], j["project"])
    for m in [m for m in sys.modules if m.split(".")[0] == "dc_engine"]:
        del sys.modules[m]
    sys.path.insert(0, j["src"])
    import b1
    from dc_engine import impact as I, importstate as IS, record as REC
    assert os.path.realpath(I.__file__).startswith(os.path.realpath(j["src"]))
    PL.I, PL.IS, PL.REC, b1.I, PL.PY = I, IS, REC, I, py
    tree, out, n = j["tree"], {}, {"base_samples": 0, "import_passes": 0, "analyses": 0}
    if kind == "record":
        b1m.use_targets(tree)
        import recwatch as RW
        RW.begin = lambda o, attempt: f"warmpairs-{os.getpid()}"
        secs = {}

        def timed(mod, name, key):
            f = getattr(mod, name)

            def w(*a, **k):
                t = time.monotonic()
                try:
                    return f(*a, **k)
                finally:
                    secs[key] = round(secs.get(key, 0) + time.monotonic() - t, 3)
            setattr(mod, name, w)
        for a in ((IS, "base_snapshot", "base_snapshot"), (IS, "import_funcs_of", "import_only_pass"),
                  (I, "_computed_lookup_patterns", "lookup_patterns"), (I, "_name_index", "name_index"), (I, "warm_base", "all")):
            timed(*a)
        t = time.monotonic()
        cov = b1m.covmap_at(tree, j["map"], j["parent"], T.RECORD_PROCS)
        out = {"record_s": round(time.monotonic() - t, 2), "warm": secs, "map_tests": sum(1 for k in cov if not k.startswith("__"))}
    else:
        cov = PL.jload(j["map"])
        where = [None]
        o_b, o_s, o_f = IS.base_snapshot, IS.snapshot, IS.import_funcs_of

        def inside(f, w):
            def g(*a, **k):
                old, where[0] = where[0], w
                try:
                    return f(*a, **k)
                finally:
                    where[0] = old
            return g

        def snap(*a, **k):
            if where[0]:
                n[where[0]] += 1
            return o_s(*a, **k)
        IS.base_snapshot, IS.import_funcs_of, IS.snapshot = inside(o_b, "base_samples"), inside(o_f, "import_passes"), snap
        for name in ("_name_index_uncached", "_computed_lookup_patterns_uncached"):
            def cnt(f):
                def g(*a, **k):
                    n["analyses"] += 1
                    return f(*a, **k)
                return g
            setattr(I, name, cnt(getattr(I, name)))
        st = os.path.join(tree, I.STATE_DIR)
        if kind == "select":
            t = time.monotonic()
            sel, why = I.selection(tree, cov, py)
            out = {"selection_s": round(time.monotonic() - t, 3), "sel": None if sel is None else sorted(sel), "reason": why.get("reason"), **n}
        else:      # direct: v2.6.1's own calls, exactly as in _import_state_effect and _selection, for the files not there
            base, _ = I.map_base(tree, cov)
            files = I._snapshot_files(cov)
            os.makedirs(st, exist_ok=True)
            with I._measured_from(base):
                for f in j["want"]:
                    if f == "importstate_base.json":
                        IS.base_snapshot(tree, files, py, os.path.join(st, f), rev=I._BASE)
                    elif f == "import_funcs.json":
                        IS.import_funcs_of(tree, files, py, os.path.join(st, f), rev=I._BASE)
                    elif f == "lookup_patterns.json":
                        I._computed_lookup_patterns(tree, files)
                    else:
                        I._name_index(tree, sorted(I.map_files(cov)))
    json.dump(out, open(j["result"], "w"))


def child(kind, doc, d, src, **more):
    job = os.path.join(d, "job.json")
    res = os.path.join(d, "result.json")
    json.dump({**doc, "src": src, "result": res, **more}, open(job, "w"))
    if os.path.exists(res):
        os.remove(res)
    _, _, py = T.setup(doc["bench"], doc["project"])
    e = {k: v for k, v in os.environ.items() if k not in ("PROVISO_FIX", "PROVISO_WARM_BASE", "PROVISO_OFF", "PROVISO_MODE")}
    r = subprocess.run(T.netns_prefix(doc["bench"], doc["project"]) + [py, os.path.abspath(__file__), "step", kind, job],
                       cwd=HERE, env=e, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{kind}: exit {r.returncode}: {r.stderr[-1200:]}")
    return json.load(open(res))


def rd(d):
    return {f: open(os.path.join(d, f), "rb").read() for f in CACHES if os.path.exists(os.path.join(d, f))}


def varying(blobs):
    """Paths at which the JSON of several takes of one file differ (up to 12), and how many."""
    docs, bad = [json.loads(b) for b in blobs], []

    def walk(xs, p):
        if all(x == xs[0] for x in xs):
            return
        if all(isinstance(x, dict) for x in xs):
            for k in sorted(set().union(*xs)):
                walk([x.get(k, "<absent>") for x in xs], p + "/" + str(k))
        else:
            bad.append(p[:160])
    walk(docs, "")
    return bad


def project(bench, name, rid, row):
    b1m, PL, py = T.setup(bench, name)
    tree = PL.make_tree("warm-pairs", row["parent"])
    b1m.use_targets(tree)
    if PL.CFG.get("sync"):
        PL.CFG["sync"](tree, py)
    b1m.to_parent(tree, row["parent"])
    st, d = os.path.join(tree, ".dc-engine"), os.path.join(WORKD, bench, name)
    shutil.rmtree(st, ignore_errors=True)
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    doc = {"bench": bench, "project": name, "tree": tree, "parent": row["parent"], "map": os.path.join(d, "covmap.json")}
    rec = {"at": T.now(), "bench": bench, "project": name, "id": rid, "branch": commit(BRANCH), "machine": os.environ.get("PROVISO_MACHINE", "pc"),
           "against": commit(V261), "load": os.getloadavg()[0]}
    rec["record"] = child("record", doc, d, BRANCH)
    warm, kept = rd(st), os.path.join(d, "kept")
    shutil.copytree(st, kept)
    b1m.apply_source(tree, row["parent"], rid)
    shutil.rmtree(st)
    old = child("select", doc, d, V261)
    by_sel = rd(st)
    miss = [f for f in CACHES if f not in by_sel]
    if miss:
        child("direct", doc, d, V261, want=miss)
    ref = rd(st)
    rec["files"] = {}
    for f in CACHES:
        x = {"written_by_v261": "its first selection" if f in by_sel else "its function called directly", "bytes": len(warm.get(f, b"")),
             "sha256": hashlib.sha256(warm.get(f, b"")).hexdigest()[:16], "present": f in warm, "identical": f in warm and warm[f] == ref[f]}
        if f in warm and not x["identical"]:
            takes = [ref[f]]
            for _ in range(2):
                os.remove(os.path.join(st, f))
                child("direct", doc, d, V261, want=[f])
                takes.append(rd(st)[f])
            own, with_ = varying(takes), varying([warm[f], *takes])
            x.update({"v261_differs_from_itself": len(set(takes)) > 1, "identical_to_one_of_3": warm[f] in takes,
                      "varying_in_v261": len(own), "varying_with_warmed": len(with_),
                      "only_with_warmed": [p for p in with_ if p not in own][:12], "examples": own[:6]})
        rec["files"][f] = x
    shutil.rmtree(st)
    shutil.copytree(kept, st)
    new = child("select", doc, d, BRANCH)
    rec["first_selection"] = {k: new[k] for k in ("selection_s", "base_samples", "import_passes", "analyses", "reason")}
    rec["v261_first_selection_cold"] = {k: old[k] for k in ("selection_s", "base_samples", "import_passes", "analyses", "reason")}
    rec["selected"], rec["selection_equal"] = None if new["sel"] is None else len(new["sel"]), new["sel"] == old["sel"]
    b1m.to_parent(tree, row["parent"])
    with open(os.path.join(OUT, "pairs.jsonl"), "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    T.log(bench, name, "record", rec["record"]["record_s"], "warm", rec["record"]["warm"], "identical",
          {f: x["identical"] for f, x in rec["files"].items()}, "first", rec["first_selection"], "equal", rec["selection_equal"])
    shutil.rmtree(d, ignore_errors=True)
    PL.reset(tree)
    os.environ.pop("TMPDIR", None)


def run(names):
    os.makedirs(OUT, exist_ok=True)
    pk, p = pairs(), os.path.join(OUT, "pairs.jsonl")
    done = {r["project"] for r in map(json.loads, open(p))} if os.path.exists(p) else set()     # (test-only commits differ)
    for n in names or WT.B1 + WT.HO:
        if n in done:
            continue
        b, i, parent = pk[n]
        try:
            project(b, n, i, {"parent": parent})
        except Exception as e:  # noqa: BLE001
            T.log("FAIL", n, repr(e)[:1500])
    report()


def report():
    import glob
    rows = {r["project"]: r for f in [*glob.glob(os.path.join(HERE, "results", "cloud", "warm_pairs2", "*", "pairs.jsonl")),
                                      os.path.join(OUT, "pairs.jsonl")] if os.path.exists(f) for r in map(json.loads, open(f))}
    order = [p for p in WT.B1 + WT.HO if p in rows]
    same = sum(all(x["identical"] for x in rows[p]["files"].values()) for p in order)
    none = sum(not any(rows[p]["first_selection"][k] for k in ("base_samples", "import_passes", "analyses")) for p in order)
    L = ["# Warm base round 2: one pair per project (warm_pairs2.py)", "",
         f"{len(order)} of 18 projects. All four cache files byte-identical to v2.6.1's: {same}. First selection after recording does none of the "
         f"three steps: {none}. Selection equal to v2.6.1's: {sum(rows[p]['selection_equal'] for p in order)}.", "",
         "| project | pair | " + " | ".join(CACHES) + " | base samples | import-only passes | analyses | selection equal |", "|---" * 10 + "|"]
    for p in order:
        r = rows[p]
        c = ["identical" if x["identical"] else "missing" if not x["present"] else
             f"differs ({x['varying_with_warmed']} entries; v2.6.1 differs from itself in {x['varying_in_v261']}; only with the warmed one {len(x['only_with_warmed'])})"
             for x in r["files"].values()]
        f = r["first_selection"]
        L.append(f"| {p} | {r['id'][:10]} | " + " | ".join(c) + f" | {f['base_samples']} | {f['import_passes']} | {f['analyses']} | {'yes' if r['selection_equal'] else 'NO'} |")
    L += ["", "## Seconds added to recording, per step (PC loaded with B1c runs; cloud where marked, never in a timing table; the paper's figures come from the quiet block)", "",
          "| project | recording with warming | base snapshot | import-only pass | per-base analyses | all three | first selection |", "|---" * 7 + "|"]
    for p in order:
        r, w = rows[p], rows[p]["record"]["warm"]
        L.append(f"| {p}{' (cloud)' if r.get('machine') == 'cloud' else ''} | {r['record']['record_s']:.1f} | {w.get('base_snapshot', 0):.2f} | {w.get('import_only_pass', 0):.2f} | "
                 f"{w.get('lookup_patterns', 0) + w.get('name_index', 0):.2f} | {w.get('all', 0):.2f} | {r['first_selection']['selection_s']:.2f} |")
    if order:
        L.append(f"\nMedian of all three: {statistics.median(rows[p]['record']['warm'].get('all', 0) for p in order):.1f} s.")
    open(os.path.join(OUT, "PAIRS.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv[1:]
    step(a[1], a[2]) if a[:1] == ["step"] else run(a[1:]) if a[:1] == ["run"] else report() if a[:1] == ["report"] else print(json.dumps(pairs(), indent=1)) if a[:1] == ["items"] else sys.exit(__doc__)
