"""Items frozen during their run by the old side guard (2026-11-29; overnight/frozen_items_past.jsonl and
frozen_items.jsonl): user decision 2026-11-30, timing is unusable on all of them; an item with only a short freeze
(under 300 s) is rerun only if its record shows a timeout, a fallback reason or an error.

  python research/v2/frozen_timing.py list    # each item, its record, and what the record shows
  python research/v2/frozen_timing.py mark    # timing_unusable written into each frozen run's record; results/FROZEN_TIMING.md

The frozen run's record is the current one for a short freeze, and the copy kept in superseded/ for an item already
rerun after a freeze of 300 s or more (its rerun is not a frozen run). The mark is a field "timing_unusable" added to the
record; nothing else in it changes."""
from __future__ import annotations

import glob
import json
import os
import re
import sys
import time

W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
O = os.path.join(W, "overnight")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "FROZEN_TIMING.md")
LONG_S = 300


def record_of(lane, item):
    repo = item.rsplit("-", 1)[0] if "__" in item else None
    c = {"b1b v25": [f"{W}/swe/rescore/v25/{item}.json"],
         "b1b v232k": [f"{W}/swe/rescore/v232k/{item}.json"],
         "pvlib v25": glob.glob(f"{W}/pvlib/rescore/v25/{item}*.json"),
         "audit b1b": [f"{W}/swe/audit/{item}.json"],
         "audit seaborn": glob.glob(f"{W}/seaborn/audit/{item}*.json"),
         "mps sqlglot": glob.glob(f"{W}/sqlglot/v25/mpshare/{item}*.json"),
         "rerun-ekstap": [f"{W}/b1b-{repo}/ekfix/{item}.json"] if repo else [],
         "rerun-namerts": [f"{W}/b1b-{repo}/nrfix/{item}.json"] if repo else []}.get(lane, [])
    return next((p for p in c if os.path.exists(p)), None)


def shows(x, path=""):
    """What a record shows: timeouts, fallback reasons, errors (path=value)."""
    out = []
    if isinstance(x, dict):
        for k, v in x.items():
            p = f"{path}.{k}"
            if k in ("error", "init_error") and v:
                out.append(f"error {p}={str(v)[:100]}")
            elif k == "timeout" and v:
                out.append(f"timeout {p}")
            elif k == "reason" and v:
                out.append(f"fallback reason {p}={str(v)[:100]}")
            elif k not in ("superseded", "timing_unusable"):
                out += shows(v, p)
    elif isinstance(x, list):
        for i, v in enumerate(x[:200]):
            out += shows(v, f"{path}[{i}]")
    elif isinstance(x, str) and re.search(r"TimeoutExpired|timed out", x):
        out.append(f"timeout {path}: {x[:100]}")
    return out


def items():
    """[(lane, item, longest freeze s, total frozen s, frozen run's record path or None, note)]."""
    sup = [json.loads(l) for l in open(os.path.join(O, "superseded.jsonl")) if l.strip()]
    frozen_copy = {s["record"]: s["kept_as"] for s in sup if s["reason"].startswith("frozen during run")}
    out, seen = [], set()
    for it in (json.loads(l) for l in open(os.path.join(O, "frozen_items_past.jsonl")) if l.strip()):
        cur = record_of(it["lane"], it["item"])
        lng = float(it["longest_freeze_s"])
        if lng >= LONG_S:
            path = frozen_copy.get(cur) if cur else None
            note = "rerun after the freeze; frozen run's record kept in superseded/" if path else \
                   "rerun after the freeze; no superseded copy of the frozen run's record"
        else:
            path, note = cur, "short freeze; current record is the frozen run"
        out.append((it["lane"], it["item"], lng, float(it["frozen_s"]), path, note))
        seen.add(cur)
    for rec, kept in frozen_copy.items():   # frozen during run, rerun, but not in the past list (e.g. EkstaP 4493)
        if rec not in seen:
            out.append(("(from superseded.jsonl)", os.path.basename(rec)[:-5], None, None, kept,
                        "rerun after the freeze; frozen run's record kept in superseded/"))
    for f in (json.loads(l) for l in open(os.path.join(O, "frozen_items.jsonl")) if l.strip()):
        out.append((f["unit"], f.get("item") or "(no item recorded)", None, None, None,
                    f"unit frozen at {f['frozen_at']} with no item in its gate state: {f.get('note', '')[:120]}"))
    return out


def main(mode):
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    rows = items()
    L = ["# Items frozen during their run (2026-11-29): timing unusable", "",
         f"Written {now[:16]}Z by `research/v2/frozen_timing.py mark`. User decision 2026-11-30: timing is unusable on "
         "every item frozen during its run by the old side guard (it counted page cache, not memory pressure). The "
         "frozen run's record gets a `timing_unusable` field (the current record for a short freeze; the copy kept in "
         "`superseded/` for an item already rerun after a freeze of 300 s or more, whose rerun is not a frozen run). "
         "A short freeze is rerun only if its record shows a timeout, a fallback reason or an error.", "",
         f"{len(rows)} lines: " + ", ".join(f"{sum(1 for r in rows if r[2] is not None and r[2] >= LONG_S)} rerun after "
                                           "a freeze of 300 s or more" for _ in [0]) +
         f", {sum(1 for r in rows if r[2] is not None and r[2] < LONG_S)} short freezes, "
         f"{sum(1 for r in rows if r[2] is None)} without a freeze length (frozen-run copies found only in "
         "superseded.jsonl, or units frozen with no item recorded).", "",
         "| Lane | Item | Longest freeze (s) | Frozen run's record | What the record shows | Action |", "|---|---|---|---|---|---|"]
    rerun = []
    for lane, item, lng, tot, path, note in rows:
        sh = []
        if path and os.path.exists(path):
            rec = json.load(open(path))
            sh = shows(rec)
            if mode == "mark" and "timing_unusable" not in rec:
                rec["timing_unusable"] = {"reason": f"frozen during run by the side guard on 2026-11-29 (longest freeze "
                                                    f"{round(lng) if lng is not None else '?'} s): timing fields are "
                                                    f"not usable", "marked_at": now}
                tmp = path + ".tmp"
                json.dump(rec, open(tmp, "w"))
                os.replace(tmp, path)
        short = lng is not None and lng < LONG_S
        act = ("rerun (record shows " + sh[0].split(" ", 1)[0] + ")") if short and sh else \
              ("not rerun (record clean)" if short else note)
        if short and sh:
            rerun.append((lane, item, path))
        kinds = sorted({s.split(" ")[0] + (" reason" if s.startswith("fallback") else "") for s in sh})
        first = next((s for s in sh), "")
        L.append(f"| {lane} | {item} | {'' if lng is None else round(lng)} | "
                 f"{'' if not path else path.replace(W + '/', '')} | {', '.join(kinds) or 'clean'}"
                 f"{(': ' + first.split('=', 1)[-1][:80]) if first else ''} | {act} |")
        if mode == "list":
            print(lane, item, lng, path, sh[:2], act)
    L += ["", f"Short freezes to rerun: {len(rerun)}" + (": " + ", ".join(f"{l} {i}" for l, i, _ in rerun) if rerun else ""), ""]
    if mode == "mark":
        open(OUT, "w").write("\n".join(L) + "\n")
        print(OUT, "rerun:", [i for _, i, _ in rerun])
    return rerun


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("list", "mark"):
        sys.exit(__doc__)
    main(sys.argv[1])
