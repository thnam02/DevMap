"""(user, 2026-12-17) Audit follow-up 2: every number that changed between a report and its regeneration.

Read-only. Each markdown file is read as sections (the latest heading above each line) holding tables. A table row is
keyed by its section (the path of headings below the title, each up to its first ":"), the table's header and the row's label cells (those before the first cell that starts with a number, at most
two); each cell of a row present in both files is compared, and every changed cell is listed with the column's name.
Rows only in one file, and changed text lines outside tables that hold a digit (headers with counts, notes), are listed
too.

  python3 research/v2/audit_report_diff.py OLD.md NEW.md [OLD.md NEW.md ...] > OUT.json
"""
import json
import re
import sys

DIGIT = re.compile(r"\d")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


NUMCELL = re.compile(r"^[-+~]?\d")   # a value cell starts with a number; a label may hold digits inside


def parse(path):
    sec, rows, text, header, stack = "(top)", {}, [], None, {}
    lines = open(path, encoding="utf-8").read().splitlines()
    for i, l in enumerate(lines):
        if l.startswith("#"):   # a heading's counts after ":" ("## repo: 37 bugs counted ...") are text, not its key
            h = l.lstrip("#").strip()
            lev = len(l) - len(l.lstrip("#"))
            stack = {k: v for k, v in stack.items() if k < lev}
            stack[lev] = h.split(":", 1)[0].strip()
            sec, header = " / ".join(stack[k] for k in sorted(stack) if k > 1) or "(top)", None   # the path below the title
            if DIGIT.search(h):
                text.append((sec, l.strip()))
            continue
        if l.startswith("|"):
            c = cells(l)
            if i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?$", lines[i + 1].strip()):
                header = c
                continue
            if re.match(r"^\|[\s:|-]+\|?$", l.strip()) or header is None:
                continue
            n = next((k for k, x in enumerate(c) if NUMCELL.match(x)), len(c))   # "v2.3.2 (stored universe)" is a label
            n = max(1, min(n, 2))
            key = (sec, " | ".join(header[:n]), " | ".join(c[:n]))
            k2, j = key, 2
            while k2 in rows:   # the same label twice in one table: number them
                k2, j = key + (f"#{j}",), j + 1
            rows[k2] = (header, c)
            continue
        header = None
        if DIGIT.search(l):
            text.append((sec, l.strip()))
    return rows, text


def compare(old, new):
    ro, to = parse(old)
    rn, tn = parse(new)
    changed, gone, added = [], [], []
    for k, (h, c) in ro.items():
        if k not in rn:
            gone.append({"section": k[0], "row": k[2], "cells": c})
            continue
        h2, c2 = rn[k]
        for j in range(max(len(c), len(c2))):
            a = c[j] if j < len(c) else ""
            b = c2[j] if j < len(c2) else ""
            if a != b:
                col = (h2[j] if j < len(h2) else h[j] if j < len(h) else f"col{j}")
                changed.append({"section": k[0], "row": k[2], "column": col, "before": a, "after": b})
    for k, (h, c) in rn.items():
        if k not in ro:
            added.append({"section": k[0], "row": k[2], "cells": c})
    so, sn = set(to), set(tn)
    return {"old": old, "new": new, "changed_cells": changed, "rows_only_before": gone, "rows_only_after": added,
            "text_only_before": [{"section": s, "line": l} for s, l in to if (s, l) not in sn],
            "text_only_after": [{"section": s, "line": l} for s, l in tn if (s, l) not in so]}


if __name__ == "__main__":
    a = sys.argv[1:]
    out = [compare(a[i], a[i + 1]) for i in range(0, len(a) - 1, 2)]
    json.dump(out, sys.stdout, indent=1)
    for d in out:
        print(d["new"], len(d["changed_cells"]), "cells changed;", len(d["rows_only_before"]), "rows gone;",
              len(d["rows_only_after"]), "rows new;", len(d["text_only_before"]), "/", len(d["text_only_after"]),
              "text lines before/after", file=sys.stderr)
