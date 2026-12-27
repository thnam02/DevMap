# Warm base round 2: the two remaining steps (user, 21 December 2026)

| step | function the selection calls | arguments | cache file | key |
|---|---|---|---|---|
| import-only pass | importstate.import_funcs_of (impact._selection) | tree, the package files of the map (impact._snapshot_files), interpreter, base revision | import_funcs.json | git tree hashes of the package directories at the base commit, Python version, file list; the fixes that are on |
| per-base analysis 1 | impact._computed_lookup_patterns (impact._import_state_effect) | tree, the same package files | lookup_patterns.json | base commit, file list |
| per-base analysis 2 | impact._name_index (impact._selection) | tree, all files of the map | names_index3.json | base commit, file list |

All three are cached per base commit in v2.6.0 and v2.6.1. Every argument is known at the end of a recording, so recording makes the
same calls (impact.warm_base) and writes the same files. No analysis code and no selection rule changes. The two analyses
parse the sources in the process that runs the tool; their key does not hold that process's Python version.

Branch perf/warm-base after proviso-v2.6.1: 4 commits, src as of 4b9ae7b6 (the later two touch tests only); diff: round2.diff.
Unit tests: 393 passed, 3 skipped (whole suite); test_warm_base.py: 8 passed.
