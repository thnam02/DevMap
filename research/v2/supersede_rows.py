"""supersede_rows.py (user, 2026-12-03): move the rows of the given ids out of row files into a superseded.jsonl
(each with "superseded": REASON), so the run that redoes them writes fresh rows; the other rows keep their order.

  supersede_rows.py SUPERSEDED_JSONL REASON ID[,ID...] ROWFILE [ROWFILE ...]
  -> prints how many rows moved from each file; also writes the moved rows to <PROVISO_WORK>/superseded.last.jsonl (for
     a re-score that keeps a field of the old row, e.g. valuerts_only.py's VO_PRIOR_ROWS)."""
from __future__ import annotations

import json
import os
import sys
import time


def main(sup, reason, ids, files):
    ids = set(ids.split(","))
    moved = []
    for f in files:
        keep, out = [], []
        for line in open(f):
            if not line.strip():
                continue
            r = json.loads(line)
            (out if r.get("id") in ids else keep).append(line if line.endswith("\n") else line + "\n")
        if out:
            tmp = f + ".tmp"
            open(tmp, "w").writelines(keep)
            os.replace(tmp, f)
            moved += [json.loads(x) for x in out]
        print(f, "moved", len(out))
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(sup, "a") as fh:
        for r in moved:
            fh.write(json.dumps({"superseded": f"superseded {at}: {reason}", **r}) + "\n")
    last = os.path.join(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"), "superseded.last.jsonl")
    with open(last, "w") as fh:
        for r in moved:
            fh.write(json.dumps(r) + "\n")
    missing = ids - {r["id"] for r in moved}
    if missing:
        print("not found:", sorted(missing))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:])
