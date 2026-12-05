# Packaging's memory on one B1 pair (side lane, 2026-12-05)

Why: packaging has 64,206 tests (USABLE_PAIRS.md: 64,026-64,653 collected), with no precedent here for its map size
(CONCURRENT_ASSESSMENT.md), so its memory was measured before its held-out turn. Measured by
`~/proviso-logs/bin/heldout_checks.sh` and `heldout_checks2.sh`: one B1 pair at a time in check mode
(`research/v2/heldout_b1.py`, work under `heldout/check`, rows in `results/heldout/check/b1/packaging`), Proviso
v2.5.1 (6de5486), on the side lane beside B1 sqlalchemy and xarray: 1 CPU, MemoryMax 2 GB, no swap, lowest priority,
1 worker, 1 recording process. The unit's memory was sampled every 10 s (memory.peak is the kernel's exact maximum).
Untimed: the seconds below are on 1 CPU beside two main-slice runs.

| Pair (rank) | Tools that ran | Map | Recording peak (1 process) | Pair peak (b1.py) | Worker max RSS | Unit peak (incl. page cache) | Unit anon max (sampled) | Pair seconds |
|---|---|---|---|---|---|---|---|---|
| 38b09627c236 (0) | run_all, proviso, traditional, namerts (TDAD: its imports missing, fixed in 81e0c64; testmon: see below) | 70.4 MB | 731 MB | 916 MB | 622 MB | 1035 MB | n/a | 255.7 |
| 8fb1b46edad1 (1) | run_all, proviso, traditional, namerts, tdad (testmon: see below) | 70.4 MB | 742 MB | 1,208 MB | 791 MB | 1387 MB | 1205 MB | 255.8 |

So packaging is small, not large: its map (70 MB) is pvlib/sphinx-sized, not dask- or sympy-sized; the whole pair
peaked at about 1.2-1.4 GB with one recording process. On the main slice with 4 recording processes per map (B1's
setting), the recording phase holds more processes at once; even at four times the 1-process recording peak (about
3 GB, an upper guess, not measured) it stays far below every main-slice project measured so far (5.4-16.6 GB).

## testmon does not run on packaging as packaging configures pytest

On both pairs testmon 2.2.0 stopped at start-up (INTERNALERROR, `AttributeError: 'Config' object has no attribute
'rootdir'`; `heldout/check/packaging/testmon.log`): packaging's own pytest options (pyproject.toml addopts) include
`-p no:legacypath`, which removes the py.path attributes testmon 2.2.0 reads. b1.py then leaves testmon and
file_coverage out of the row with that reason. Not changed: whether testmon's runs on packaging may re-enable the
plugin is the user's decision; until then the held-out run would report testmon on packaging as not applicable.
Its memory is therefore not in the figures above (on networkx its database took 209-213 s and stayed within the pair peak).

## Other observations (reported, not acted on)

- Both pairs had no failing test in S or F, so nothing could be missed.
- Rank 1: ValueRTS v2.5.1 selected 0 of 64,206 tests, its traditional mode all 64,206 (the change is module-level
  code; the traditional mode runs every test that imports the module).
