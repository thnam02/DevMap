# lanes/base_trees.py REPO... (PC, 2026-12-20 night watch): results/cloud/nriso/base_trees.json, stored B3 base_commit_tree -> sha256 of its file list without .dc-engine/ (namerts_isolation.py compares a rebuilt base tree with it)
import json, os, glob, hashlib, subprocess, sys
W = os.path.expanduser("~/proviso-work/v2"); V = os.path.expanduser("~/proviso-dev/research/v2")
out = f"{V}/results/cloud/nriso/base_trees.json"
d = json.load(open(out)) if os.path.exists(out) else {}
def listing(t, c):
    r = subprocess.run(["git", "-C", t, "ls-tree", "-r", c], capture_output=True, text=True)
    if r.returncode: return None
    return hashlib.sha256("".join(l + "\n" for l in r.stdout.splitlines() if not l.split("\t", 1)[1].startswith(".dc-engine/")).encode()).hexdigest()
commits = set()
for f in glob.glob(f"{V}/results/b3/**/*.jsonl", recursive=True):
    for l in open(f):
        try: r = json.loads(l)
        except ValueError: continue
        c = r.get("base_commit_tree")
        if c and r.get("repo", r.get("project")) in sys.argv[1:]: commits.add((r.get("repo", r.get("project")), c))
print(len(commits), "stored base commits")
for repo, c in sorted(commits):
    if c in d: continue
    for t in glob.glob(f"{W}/b3-{repo}/trees/*/") + glob.glob(f"{W}/b1b-{repo}/trees/*/"):
        h = listing(t, c)
        if h: d[c] = h; break
    else: print("not found on the PC:", repo, c)
json.dump(d, open(out + ".new", "w"), indent=1, sort_keys=True); os.replace(out + ".new", out)
print(len(d), "listings")
