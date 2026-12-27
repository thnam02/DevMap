"""b3_mapcommit_check.py (user, 2026-12-18): read-only. B3 rows whose stored base commit (base_commit_tree) is not the
commit their instance's covmap.json was recorded at (the instance map was re-recorded later by another case of the
same instance). Per instance: git diff --stat between the stored base commit and the map's commit, and whether they
differ only in tool cache files (.dc-engine/). Rows of instances that pass may be selected again at the map's own
commit (user's option a); any other instance is excluded and listed for the user.
  b3_mapcommit_check.py  -> results/audit/b3_mapcommit.json and .md
"""
import glob
import json
import os
import re
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.environ.get("RESCORE_RESULTS") or os.path.join(HERE, "results")
W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
CACHE = ".dc-engine/"


def rows():
    out = {}
    for f in sorted(glob.glob(os.path.join(RES, "b3", "rows.w*.jsonl"))):
        for l in open(f):
            if l.strip():
                r = json.loads(l)
                out[r["id"]] = r
    return out


def map_commit(p):
    with open(p) as fh:
        head = fh.read(4_000_000)
    m = re.search(r'"__base__":\s*\{[^}]*"commit":\s*"([0-9a-f]+)"', head)
    return m.group(1) if m else json.load(open(p))["__base__"]["commit"]


def git(d, *a):
    return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True)


def gitdir(repo, *commits):
    for t in ["v26", "shs", "w0", "w1", "w2"] + sorted(os.path.basename(x) for x in glob.glob(f"{W}/b3-{repo}/trees/*")):
        d = f"{W}/b3-{repo}/trees/{t}"
        if os.path.isdir(d) and all(git(d, "cat-file", "-e", c + "^{commit}").returncode == 0 for c in commits):
            return d
    return None


def main():
    R = rows()
    inst = {}
    for rid, r in R.items():
        if r.get("status") != "ok":
            continue
        p = f"{W}/b3-{r['repo']}/b3/{r['instance']}/covmap.json"
        if not os.path.exists(p):
            continue
        mc = map_commit(p)
        bc = str(r.get("base_commit_tree") or "")
        if bc.startswith(mc[:len(bc)]) or mc.startswith(bc):
            continue
        counted = bool(r.get("reproduced")) and (r.get("inclusion") or {}).get("included", True)
        e = inst.setdefault((r["repo"], r["instance"], bc, mc), {"rows": [], "counted": 0})
        e["rows"].append(rid)
        e["counted"] += counted
    out = []
    for (repo, i, bc, mc), e in sorted(inst.items()):
        d = gitdir(repo, bc, mc)
        rec = {"repo": repo, "instance": i, "row_base": bc, "map_base": mc, "rows": sorted(e["rows"]),
               "counted": e["counted"], "git_dir": d}
        if not d:
            rec.update(verdict="excluded", why="a commit is in no tree's object store")
        else:
            names = [l for l in git(d, "diff", "--name-only", bc, mc).stdout.splitlines() if l]
            stat = git(d, "diff", "--stat", bc, mc).stdout.strip().splitlines()
            par = [git(d, "rev-parse", c + "^@").stdout.split() for c in (bc, mc)]
            other = [n for n in names if not n.startswith(CACHE)]
            rec.update(files=names, stat=stat[-1] if stat else "no difference", same_parents=par[0] == par[1],
                       parents=par[0], other_files=other,
                       verdict="passes" if not other and par[0] == par[1] else "excluded",
                       why="differ only in tool cache files (.dc-engine/), same parents" if not other and par[0] == par[1]
                       else ("differ in files outside .dc-engine/: " + ", ".join(other[:10]) if other else "other parents"))
        out.append(rec)
    json.dump(out, open(os.path.join(RES, "audit", "b3_mapcommit.json"), "w"), indent=1)
    L = ["# B3 rows whose instance map was recorded at another commit", "",
         "Written by `research/v2/b3_mapcommit_check.py` (read-only): per instance, the stored rows' base commit "
         "against the commit of the instance's covmap.json now on disk (`git diff --stat`).", "",
         "| Repository | Instance | Rows (counted) | Row base | Map base | Diff | Files | Verdict |", "|---|---|---|---|---|---|---|---|"]
    for x in out:
        L.append(f"| {x['repo']} | {x['instance']} | {len(x['rows'])} ({x['counted']}) | {x['row_base'][:10]} | "
                 f"{x['map_base'][:10]} | {x.get('stat', '-')} | {', '.join(x.get('files', []))[:200]} | "
                 f"{x['verdict']}: {x['why']} |")
    L += ["", f"Instances {len(out)}, rows {sum(len(x['rows']) for x in out)} "
              f"(counted {sum(x['counted'] for x in out)}); passing {sum(x['verdict'] == 'passes' for x in out)}, "
              f"excluded {sum(x['verdict'] != 'passes' for x in out)}."]
    open(os.path.join(RES, "audit", "b3_mapcommit.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
