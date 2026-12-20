# Shared-state prototype: demo

A toy package (`demo/`) with four kinds of shared state (a module-level dict
cache, an `lru_cache`, a file, a class-level registry) and 11 tests.

Run from this folder, with the repository's `src` on the path:

    PYTHONPATH=../../../../src/dc_engine:. COVMAP_PKG=demo \
      STATEDEPS_OUT=rec.json STATEDEPS_SCOPE=touched \
      python -m pytest -p statedeps -p no:randomly -q tests

`rec.json` then holds, per test, the functions run (`f`), the cells written
(`w`) and the cells read (`r`). `statedeps.closure(data, changed)` returns the
tests selected for a set of changed functions and what the order-in-file rule
would add.

The prototype is not part of the released tool. It adds one file,
`src/dc_engine/statedeps.py`, and changes no existing file.
