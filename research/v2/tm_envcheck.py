"""(2026-12-05, user) Read-only: did testmon's "packages installed ... changed, all tests re-executed" occur in the stored
rows' own selection runs? testmon keeps every test when the environment it finds differs from the one its database
recorded (system_packages, python version). For every stored row (B1, B1b, held-out; result and v2.5.1 redo rows) where
testmon selected every universe test: its pair's database environment against that of rows of the same project whose
selection ran with the same row environment (b1.fingerprint hash) and did not select everything. Equal: the selection
ran in the environment its database recorded (no package change). Different: the database was recorded under another
environment than the one the row ran in -> testmon re-executed everything.

B1b rows have one environment per instance, so the comparison above cannot tell for them. For B1b, each pair's
database records the version of the package under test (system_packages), whose "+g<hash>" names the commit that was
installed when the database was recorded. That is compared with the pair's F (the map's base commit). A different
commit means testmon found other packages at selection than at recording (its "packages changed" check) and
re-executed everything.

  python tm_envcheck.py OUT.json"""
import glob
import json
import os
import re
import sqlite3
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.environ.get("PROVISO_WORK", os.path.expanduser("~/proviso-work/v2"))
RES = os.path.join(HERE, "results")


def db_env(path):
    if not os.path.exists(path):
        return None
    try:
        c = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        rows = c.execute("select environment_name, system_packages, python_version from environment").fetchall()
        c.close()
        return [list(r) for r in rows]
    except sqlite3.Error as e:
        return [["error", repr(e)]]


def groups():
    """(group, project, rows file, pair dir of a row)"""
    for f in sorted(glob.glob(os.path.join(RES, "b1", "*", "rows.w*.jsonl"))):
        p = f.split("/")[-2]
        yield "b1", p, f, lambda r, p=p: os.path.join(W, p, "b1", r["id"][:12])
    for f in sorted(glob.glob(os.path.join(RES, "b1", "*", "valuerts-v2.5.1", "rows.jsonl"))):
        p = f.split("/")[-3]
        yield "b1-redo", p, f, lambda r, p=p: os.path.join(W, p, "b1", r["id"][:12])
    for f in sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))) + \
            [os.path.join(RES, "b1b", "valuerts-v2.5.1", "rows.jsonl")]:
        g = "b1b-redo" if "valuerts" in f else "b1b"
        yield g, None, f, lambda r: os.path.join(W, f"b1b-{r['repo']}", "b1b", r["id"])
    for sub in ("b1", "check/b1"):
        for f in sorted(glob.glob(os.path.join(RES, "heldout", sub, "*", "rows.w*.jsonl"))):
            p = f.split("/")[-2]
            yield "heldout" + ("-check" if "check" in sub else ""), p, f, \
                lambda r, p=p, sub=sub: os.path.join(W, "heldout", p, *(["check"] if "check" in sub else []), "b1", r["id"][:12])


B1B_PKG = {"pylint-dev__pylint": "pylint", "pytest-dev__pytest": "pytest", "pydata__xarray": "xarray",
           "mwaskom__seaborn": "seaborn", "pallets__flask": "Flask", "sphinx-doc__sphinx": "Sphinx"}


def b1b_versions():
    out = defaultdict(lambda: {"rows": 0, "verdicts": defaultdict(int), "mismatch": []})
    for f in sorted(glob.glob(os.path.join(RES, "b1b", "rows.w*.jsonl"))):
        for l in open(f):
            r = json.loads(l)
            if r.get("status") != "ok" or "tools" not in (r.get("R") or {}):
                continue
            repo = r["repo"]
            d = os.path.join(W, f"b1b-{repo}", "b1b", r["id"])
            db = os.path.join(d, "testmondata")
            o = out[repo]
            o["rows"] += 1
            t = r["R"]["tools"]
            alls = (t.get("testmon") or {}).get("selected") == (t.get("run_all") or {}).get("selected")
            if not os.path.exists(db):
                o["verdicts"]["no database"] += 1
                continue
            c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            sp = c.execute("select system_packages from environment").fetchone()[0]
            c.close()
            m = re.search(r"(?:^|, )%s ([^,]+)" % re.escape(B1B_PKG[repo]), sp)
            v = m.group(1) if m else None
            cm = os.path.join(d, "covmap.json")
            F = json.load(open(cm))["__base__"]["commit"] if os.path.exists(cm) else ""
            h = re.search(r"\+g([0-9a-f]+)", v or "")
            if r.get("install") == "skipped":
                verdict = "instance not installed (old build): environment not changed by the instance"
            elif h:
                verdict = "database recorded with F installed" if F.startswith(h.group(1)) else \
                    "database recorded with another commit installed"
            else:
                verdict = "no commit hash in the recorded version"
            o["verdicts"][f"{verdict}; all selected: {alls}"] += 1
            if verdict.startswith("database recorded with another"):
                o["mismatch"].append({"id": r["id"], "db_version": v, "F": F[:12], "all_selected": alls})
    return {k: {"rows": v["rows"], "verdicts": dict(v["verdicts"]), "mismatch": v["mismatch"]} for k, v in sorted(out.items())}


def main(out):
    res = defaultdict(lambda: {"rows": 0, "testmon_ran": 0, "all_selected": []})
    for g, p, f, pdir in groups():
        rows = [json.loads(l) for l in open(f) if l.strip()]
        rows = [r for r in rows if r.get("status") == "ok"]
        by_proj = defaultdict(list)
        for r in rows:
            by_proj[p or r.get("repo")].append(r)
        for proj, rr in by_proj.items():
            key = f"{g}:{proj}"
            ref = defaultdict(set)   # row env hash -> db environments of rows whose testmon did not select everything
            alls = []
            for r in rr:
                full = []
                ran = False
                for sc in ("S", "F", "R"):
                    s = r.get(sc)
                    if not (isinstance(s, dict) and "tools" in s and "selected" in (s["tools"].get("testmon") or {})):
                        continue
                    ran = True
                    if s["tools"]["testmon"]["selected"] == (s["tools"].get("run_all") or {}).get("selected"):
                        full.append(sc)
                res[key]["rows"] += 1
                if not ran:
                    continue
                res[key]["testmon_ran"] += 1
                d = pdir(r)
                e = db_env(os.path.join(d, "testmondata"))
                h = (r.get("env") or {}).get("hash")
                if full:
                    alls.append((r, full, e, h, d))
                elif e:
                    ref[h].add(json.dumps(e))
            for r, full, e, h, d in alls:
                refs = ref.get(h) or set()
                if e is None:
                    v = "no stored database (cannot tell)"
                elif not refs:
                    v = "no other row with the same row environment selected less (cannot tell this way)"
                elif json.dumps(e) in refs:
                    v = "same database environment as rows whose selection worked: no package change"
                else:
                    v = "database environment differs from the row's: testmon re-executed everything"
                res[key]["all_selected"].append({"id": r["id"][:12] if "__" not in r["id"] else r["id"], "scenarios": full,
                                                 "row_env_hash": h, "db_env": e, "verdict": v,
                                                 "db_mtime": os.path.getmtime(os.path.join(d, "testmondata"))
                                                 if os.path.exists(os.path.join(d, "testmondata")) else None})
    res = {k: v for k, v in sorted(res.items())}
    vers = b1b_versions()
    json.dump({"by_rows": res, "b1b_versions": vers}, open(out, "w"), indent=1)
    for k, v in vers.items():
        print("b1b version", k, v["rows"], v["verdicts"], [m["id"] for m in v["mismatch"]])
    for k, v in res.items():
        verdicts = defaultdict(int)
        for a in v["all_selected"]:
            verdicts[a["verdict"][:40]] += 1
        print(k, v["rows"], v["testmon_ran"], len(v["all_selected"]), dict(verdicts))


if __name__ == "__main__":
    main(sys.argv[1])
