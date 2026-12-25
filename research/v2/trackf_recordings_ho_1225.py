"""trackf_recordings_ho_1225.py (user, 2026-12-25): a held-out section in TRACKF_RECORDINGS.md, from stored rows only.

For the six held-out projects: ValueRTS's and testmon's recording side by side, from Track F's quiet-block recordings
of 20 Dec (results/trackf/recordings.jsonl, bench "heldout"), the last kept recording per project and tool, as for
the B1 cells. Each cell with its block and date. boto3 was recorded in two blocks: the block used is the last kept,
and the earlier block's figures are given beside. No warm-base step was timed for held-out (block E20261224T092109Z
covers the 12 B1 projects only), so there is no final-tool (v2.6.2) cell for held-out. No timing is run.

The B1 part is regenerated unchanged by trackf_recordings_1225.py (619ab1d8c); this script checks that it is
byte-equal to the current file before appending. The previous file is kept as
results/TRACKF_RECORDINGS.pre-heldout-20261225.md.

  trackf_recordings_ho_1225.py write [--out PATH]
"""
from __future__ import annotations

import json
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
RES = os.path.join(HERE, "results")
OUT = os.path.join(RES, "TRACKF_RECORDINGS.md")
KEEP = os.path.join(RES, "TRACKF_RECORDINGS.pre-heldout-20261225.md")


def f1(v):
    return "-" if v is None else f"{v:,.1f}"


def main():
    a = sys.argv[1:]
    if not a or a[0] != "write":
        sys.exit(__doc__)
    out = a[a.index("--out") + 1] if "--out" in a else OUT
    import trackf_recordings_1225 as T
    cur = open(OUT).read()
    tmp = out + ".b1"
    T.OUT, T.KEEP = tmp, tmp + ".unused"        # regenerate the B1 part to a side file; no keep copy from it
    sys.argv = [sys.argv[0], "write"]
    T.main()
    b1 = open(tmp).read()
    os.remove(tmp)
    if b1 != cur and not cur.startswith(b1):
        sys.exit("trackf_recordings_ho_1225: the regenerated B1 part differs from the current file; nothing written")
    rows = {}
    for l in open(os.path.join(RES, "trackf", "recordings.jsonl")):
        if l.strip():
            r = json.loads(l)
            if r.get("bench") == "heldout" and r["version"] in ("v2.5.1", "testmon"):
                rows.setdefault((r["project"], r["version"]), []).append(r)
    projs = sorted({p for p, _ in rows})

    def cell(rs):
        ok = [r for r in rs if r.get("rc") == 0 and (r.get("result") or {}).get("record_s") is not None]
        return (ok[-1] if ok else None), ok[:-1]

    L = ["", "## Held-out projects (Track F, quiet blocks of 20 Dec)", "",
         "Added by `research/v2/trackf_recordings_ho_1225.py write` (user, 25 Dec), stored rows only: Track F's "
         "recordings of the held-out projects (results/trackf/recordings.jsonl, bench `heldout`), the last kept "
         "recording per project and tool, as for the B1 cells above; ValueRTS with v2.5.1's record.py (4 processes), "
         "testmon one process. Seconds, wall clock inside the recording process, PC. No warm-base step was timed for "
         "held-out (block E20261224T092109Z covers the B1 projects only), so there is no final-tool (v2.6.2) cell here. "
         "Nothing was run for this section.", "",
         "| Project | ValueRTS recording s (v2.5.1 record.py) | testmon recording s | block, date |",
         "|---|---|---|---|"]
    notes = []
    for p in projs:
        v, vold = cell(rows.get((p, "v2.5.1"), []))
        t, told = cell(rows.get((p, "testmon"), []))
        def withold(x, old):
            c = f1(x["result"]["record_s"]) if x else "failed"
            return c + "".join(f" (earlier block {o['block']}: {f1(o['result']['record_s'])})" for o in old)
        vs, ts = withold(v, vold), withold(t, told)
        blk = {(x or {}).get("block") for x in (v, t)} - {None}
        dt = {str((x or {}).get("at"))[:10] for x in (v, t) if x}
        bcell = ", ".join(sorted(blk)) + ", " + ", ".join(sorted(dt))
        L.append(f"| {p} | {vs} | {ts} | {bcell} |")
        if vold or told:
            notes.append(f"- **{p}** was recorded in two blocks; the cells use the last kept block (as for every cell), "
                         "the earlier block's figure beside it in brackets.")
    if notes:
        L += [""] + notes
    text = b1.rstrip("\n") + "\n" + "\n".join(L) + "\n"
    if out == OUT and not os.path.exists(KEEP):
        shutil.copyfile(OUT, KEEP)
    open(out + ".new", "w").write(text)
    os.replace(out + ".new", out)
    print(out)


if __name__ == "__main__":
    main()
