"""alone.py (user, 2026-12-01): read-only. A test run alone with plain pytest (no recorder, no xdist), in a tree of its
own at a given commit, with the same environment as the plain run (pipeline.env without the recorder).

  alone.py PROJECT COMMIT TEST_OR_FILE [...]   -> prints one JSON line per target: exit code, outcome, message"""
from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b1  # noqa: E402
import pipeline as PL  # noqa: E402


def run_alone(tree, target, timeout=1800):
    e = PL.env(tree, [])
    r = subprocess.run([PL.PY, "-m", "pytest", "-p", "no:cacheprovider", "-p", "no:randomly", "-p", "no:xdist", "-q",
                        "--tb=short", "-rfE", target], cwd=tree, env=e, capture_output=True, text=True, timeout=timeout)
    text = r.stdout + r.stderr
    lines = [l for l in text.splitlines() if l.strip()]
    msg = [l for l in lines if l.startswith(("E ", "FAILED", "ERROR")) or "Error" in l][:10]
    summary = next((l for l in reversed(lines) if " passed" in l or " failed" in l or " error" in l or "no tests ran" in l), "")
    return {"target": target, "rc": r.returncode, "summary": summary.strip("= "), "message": "\n".join(msg)[:2000]}


def main():
    name, commit, *targets = sys.argv[1:]
    b1.use(name)
    tree = PL.make_tree("alone", commit)
    b1.use_targets(tree)
    b1.to_parent(tree, commit)
    for t in targets:
        print(json.dumps({"project": name, "commit": commit[:12], **run_alone(tree, t)}), flush=True)


if __name__ == "__main__":
    main()
