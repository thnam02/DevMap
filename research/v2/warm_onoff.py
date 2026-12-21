"""warm_onoff.py (user, 2026-12-21): the rows whose warm-base replay differed from the stored v2.6.0 selection, replayed
three times with the switch off (PROVISO_WARM_BASE=0: v2.6.0's behaviour) and three times with it on, from the same
stored inputs (map, base run, change), alternating off/on. Each run: warm_replay.py, a new process, the tree's snapshot
caches emptied first. Reports every selection beside the stored one.
  python warm_onoff.py run OUTDIR      # OUTDIR/<machine>/<bench>-<n>-<switch>/results/replay-<bench>.jsonl
  python warm_onoff.py report OUTDIR...  # -> results/warm_base/ONOFF.md, onoff.json"""
import glob
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = [("b3", "sphinx-doc__sphinx", "sphinx-doc__sphinx-11503::test/20241103_OpenHands-CodeAct-2.1-sonnet-20241022"),
        ("b1b", "pylint-dev__pylint", "pylint-dev__pylint-4492")]
MACHINE = "cloud" if os.environ.get("PROVISO_MACHINE") == "cloud" else "pc"


def run(out):
    for bench, repo, rid in ROWS:
        for n in (1, 2, 3):
            for sw in ("off", "on"):
                d = os.path.join(os.path.abspath(out), MACHINE, f"{bench}-{n}-{sw}")
                if glob.glob(d + "/results/*.jsonl"):
                    continue
                env = {**os.environ, "PROVISO_WARM_BASE": "0" if sw == "off" else "1", "WB_OUT": d, "WB_IDS": rid,
                       "WB_RAW": "1", "WB_TREE": "wbonoff", "V26E_TEST_OUT": os.path.join(d, "te")}
                rc = subprocess.run([sys.executable, "-u", os.path.join(HERE, "warm_replay.py"), bench, repo], env=env,
                                    cwd=HERE).returncode
                print(bench, rid[:40], n, sw, "exit", rc, flush=True)


def tag(sel):
    return "full suite" if sel is None else sel if isinstance(sel, str) else \
        f"{len(sel)} ({hashlib.sha256(chr(10).join(sorted(sel)).encode()).hexdigest()[:8]})"


def report(outs):
    L = ["# The two differing warm-base rows: switch off and on, three times each (user, 2026-12-21)", "",
         "Number of tests selected and a hash of the set; the same hash means the same tests.", "",
         "| Row | Machine | Run | Switch | Selected | Stored v2.6.0 | Equal | Reason if full |", "|---|---|---|---|---|---|---|---|"]
    res = []
    for bench, repo, rid in ROWS:
        for f in sorted(x for o in outs for x in glob.glob(f"{o}/*/{bench}-*/results/replay-{bench}.jsonl")):
            for line in open(f):
                r = json.loads(line)
                n = f.split(os.sep)[-3].split("-")[1]
                L.append(f"| {rid} | {r['machine']} | {n} | {r['switch']} | {tag(r['raw'])} | {tag(r['stored'])} | "
                         f"{'yes' if r['identical'] else 'no'} | {r['reason'] or ''} |")
                res.append({**r, "run": int(n)})
    d = os.path.join(HERE, "results", "warm_base")
    open(os.path.join(d, "ONOFF.md"), "w").write("\n".join(L) + "\n")
    json.dump(res, open(os.path.join(d, "onoff.json"), "w"), indent=1)
    print("\n".join(L))


if __name__ == "__main__":
    run(sys.argv[2]) if sys.argv[1] == "run" else report(sys.argv[2:])
