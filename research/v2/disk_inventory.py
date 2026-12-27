"""disk_inventory.py (user, 2026-12-27): read-only inventory of disk use in WSL -> results/DISK_INVENTORY_1227.md.
Folders that do not overlap: each project folder under PROVISO_WORK is split into its own subfolders, everything else is
taken whole. Sizes: du (allocated blocks, GiB). The group of each of the 30 largest is set by hand below, after looking
at what it holds (files counted per kind here). Deletes, moves and changes nothing."""
import collections
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "DISK_INVENTORY_1227.md")
H = os.path.expanduser("~")
W = os.path.join(H, "proviso-work", "v2")
WHOLE = {"nrbench-venvs", "record_speed_maps", "warm_base"}      # one kind of thing each: not split
G = {1: "result files not in the repository", 2: "environments", 3: "worker trees and clones",
     4: "caches that can be re-downloaded", 5: "temporary or failed-run leftovers"}
PAIR = "per-pair work files the stored rows were computed from"
GROUP = {
    "nrbench-venvs": (2, "the projects' test environments"),
    "swe/trajs": (4, "public agent trajectories, downloaded once (b4a_pop.py); the B4a study reads them"),
    "sqlalchemy/trees": (3, "worker clones; most of the size is TDAD's index inside them"),
    "sqlglot/trees": (3, "worker clones, with TDAD's index"),
    "pylint/trees": (3, "worker clones, with TDAD's index"),
    "tdadcap/trees": (3, "clones of the TDAD cap check, with TDAD's index"),
    "sqlalchemy/b1-killed-20261202": (5, "maps of a run killed on 2 December"),
    "sqlalchemy/b1-stopped-2workers": (5, "pairs of the 2-worker run stopped for memory (SQLALCHEMY_OOM.md)"),
    "record_speed_maps": (1, "maps of the recording-speed checks (record_pertest_check.py, nochange_impact.py)"),
    "heldout/check": (1, "the held-out pre-check's work files; also holds about 0.3 GiB of clones"),
}


def group(p):
    if p in GROUP:
        return GROUP[p]
    k = p.split("/")[-1]
    if k == "nr-logs":
        return 1, "NameRTS's own run logs (standing rule: compress, never delete)"
    if k in ("b1", "b1b", "b3"):
        return 1, PAIR
    return None, "NOT CLASSIFIED"


def kind(parts, f):
    if ".git" in parts:
        return "git objects"
    if ".tdad" in parts:
        return "TDAD index"
    for n in parts + [f]:
        for a, b in (("covmap", "ValueRTS maps"), ("testmondata", "testmon databases"), ("nr-cache", "NameRTS caches"),
                     ("ek-cache", "EkstaP caches")):
            if n.startswith(a):
                return b
        if "outcomes" in n:
            return "test outcomes"
    e = os.path.splitext(f)[1]
    return {".gz": "compressed logs", ".log": "uncompressed logs", ".traj": "trajectories"}.get(e, "other")


def content(p):
    c, n = collections.Counter(), 0
    for d, _, fs in os.walk(p):
        parts = os.path.relpath(d, p).split("/")
        for f in fs:
            try:
                s = os.lstat(os.path.join(d, f))
            except OSError:
                continue
            n += 1
            c[kind(parts, f)] += s.st_blocks * 512
    return n, ", ".join(f"{k} {v / 2**30:.1f}" for k, v in c.most_common(4) if v >= 0.05 * 2**30)


def main():
    t0 = time.time()
    df = {m: list(map(int, subprocess.run(["df", "-B1", "--output=size,used,avail", m], capture_output=True, text=True)
                      .stdout.split("\n")[1].split())) for m in ("/", "/mnt/c")}
    S = {}
    for l in subprocess.run(["du", "-xk", "-d", "4", H], capture_output=True, text=True).stdout.splitlines():
        k, p = l.split("\t")
        S[p] = int(k) / 2**20
    kids = collections.defaultdict(list)
    for p in S:
        kids[os.path.dirname(p)].append(p)
    parts = [p for p in kids[H] if p != os.path.dirname(W)] + [p for p in kids[os.path.dirname(W)] if p != W]
    for p in kids[W]:
        parts += [p] if os.path.basename(p) in WHOLE or not kids[p] else kids[p]
    parts.sort(key=lambda p: -S[p])
    tracked = subprocess.run(["git", "ls-files"], cwd=HERE, capture_output=True, text=True).stdout.splitlines()
    big = [f for f in tracked if os.path.basename(f).startswith(("covmap", "testmondata"))]
    gb = lambda b: f"{b / 2**30:.1f}"  # noqa: E731
    L = ["# Disk use in WSL, 27 December 2026", "",
         f"Written {time.strftime('%Y-%m-%d %H:%MZ', time.gmtime())} by `research/v2/disk_inventory.py` (user's request, "
         "read-only: nothing deleted, moved or changed), with no evaluation job running. Sizes in GiB (2^30 bytes), as "
         "allocated on disk.", "", "## Free space", "", "| Disk | Size | Used | Free |", "|---|---|---|---|",
         f"| WSL's disk (/) | {gb(df['/'][0])} | {gb(df['/'][1])} | {gb(df['/'][2])} |",
         f"| C: | {gb(df['/mnt/c'][0])} | {gb(df['/mnt/c'][1])} | {gb(df['/mnt/c'][2])} |", "",
         "C: is the real limit: WSL's disk is a file on C: that can only grow into C:'s free space. Deleting files in WSL "
         "makes room inside that file; it does not give space back to C: unless the file is compacted.", "",
         "## The 30 largest folders", "",
         "Under `~/proviso-work/v2`, chosen so that none contains another: a project's folder is split into its "
         "subfolders. Group: " + "; ".join(f"({k}) {v}" for k, v in G.items()) + ".", "",
         "| # | Folder | GiB | Group | What it is | Files | Largest contents, GiB |", "|---|---|---|---|---|---|---|"]
    tot = collections.Counter()
    bad = 0
    for i, p in enumerate(parts[:30], 1):
        q = os.path.relpath(p, W)
        g, why = group(q)
        bad += g is None
        tot[g] += S[p]
        n, c = content(p)
        L.append(f"| {i} | `{q}` | {S[p]:.1f} | {g} | {why} | {n:,} | {c} |")
    top = sum(tot.values())
    L += ["", f"These 30 hold {top:.1f} of the {S[H]:.1f} GiB in the home folder; the largest one left out is "
          f"{S[parts[30]]:.1f} GiB.", "", "| Group | Folders' total among the 30, GiB |", "|---|---|"]
    L += [f"| ({k}) {v} | {tot[k]:.1f} |" for k, v in G.items()]
    L += ["", "## Notes", "",
          f"- Group 1 is not in the repository: git tracks {len(big)} coverage maps or testmon databases under research/v2. "
          "These files exist only on this disk as far as this inventory checked; the maps are what the v2.6.x "
          "replays read.",
          "- A folder has one group, by what most of it is. A few hold some of another kind (named in the table); caches "
          "of superseded re-runs inside the per-pair folders were not separated.",
          "- The download caches are small: " + ", ".join(
              f"`{os.path.relpath(p, H)}` {S[p]:.2f}" for p in sorted(kids[H + '/.cache'], key=lambda p: -S[p])[:4])
          + " GiB."]
    open(OUT, "w").write("\n".join(L) + "\n")
    print("wrote", OUT, f"{time.time() - t0:.0f} s; not classified {bad}; tracked maps/databases {len(big)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
