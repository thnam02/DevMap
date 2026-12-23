"""causes_regen_1224.py (user, 2026-12-24): regenerate results/stats/CAUSES_ALL_TOOLS.md and AFFECTED_VS_FAILING.md
(with their JSON) after the stats_causes.py changes of 24 Dec, through papercheck1224_item2.py's write pipeline
(NameRTS final rows; PART8_PLAIN=1), unchanged:
  b9b8d09bf  on B3 a tool that selected nothing misses every failing test (a session-level case was read as complete);
  86b0fb254  cause class "failing test is not a Python test file, which the tool does not treat as a test" (NameRTS and
             EkstaP; PLAN.md 15);
  547d15b66  a B3 case with a session-level collection failure gets "file that fails to import or collect" (PLAN.md 15a).
First the current files are kept under dated names (*_20261224a.*; refuses to overwrite one). Stored data only.

  python causes_regen_1224.py"""
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "stats")
KEEP = [("CAUSES_ALL_TOOLS.md", "CAUSES_ALL_TOOLS_20261224a.md"),
        ("AFFECTED_VS_FAILING.md", "AFFECTED_VS_FAILING_20261224a.md"),
        ("explore_part8_causes.namerts_final.json", "explore_part8_causes.namerts_final_20261224a.json"),
        ("explore_part8_affected.namerts_final.json", "explore_part8_affected.namerts_final_20261224a.json"),
        ("papercheck1224_item2.json", "papercheck1224_item2_20261224a.json")]


def main():
    for a, b in KEEP:
        if os.path.exists(os.path.join(OUT, b)):
            sys.exit(f"{b} exists: not overwritten")
    for a, b in KEEP:
        shutil.copy2(os.path.join(OUT, a), os.path.join(OUT, b))
    sc = subprocess.run(["git", "-C", HERE, "log", "-1", "--format=%h", "--", "stats_causes.py"], capture_output=True,
                        text=True).stdout.strip()
    sys.argv = ["papercheck1224_item2.py", "write"]
    sys.path.insert(0, HERE)
    import papercheck1224_item2 as PI
    PI.main()
    for md, kept in KEEP[:2]:
        p = os.path.join(OUT, md)
        s = open(p).read().split("\n")
        note = (f"**Regenerated again {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} by "
                f"`research/v2/causes_regen_1224.py` (user, 24 Dec) with stats_causes.py {sc}**: on B3 a tool that "
                "selected nothing now misses every failing test (11 NameRTS cases with a session-level collection "
                "failure were read as complete); the cause class \"failing test is not a Python test file, which the "
                "tool does not treat as a test\" (NameRTS and EkstaP, PLAN.md 15) and the B3 session-level rule "
                f"(PLAN.md 15a) are new. The version before this one: `{kept}`.")
        s[2:2] = [note, ""]
        open(p, "w").write("\n".join(s))


if __name__ == "__main__":
    main()
