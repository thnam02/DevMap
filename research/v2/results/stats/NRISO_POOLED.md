# B1 pooled NameRTS figures with isolated rows substituted (partly isolated; seaborn and pygments pending; sympy, dask, xarray, sqlalchemy in one process)

Written 2026-12-19T17:18:11Z by `research/v2/nriso_quick.py pooled` from stored rows only. Isolated rows substituted for: datasette, loguru, pvlib, sphinx, sqlglot (508 scenario rows); every other B1 project's NameRTS rows are the stored one-process rows. Visible rule; original beside. McNemar: exact binomial on the discordant pairs (stats_ab.mcnemar).

## scenario S (breaking pairs, as the main A1)

- Breaking: 116; NameRTS complete 96 (original rule 96); with a miss 20.

- ValueRTS v2.6.0 against NameRTS: n 116, ValueRTS complete 113; ValueRTS only 17, NameRTS only 0; McNemar p = 1.53e-05.
- ValueRTS v2.5.1 against NameRTS: n 116, ValueRTS complete 113; ValueRTS only 17, NameRTS only 0; McNemar p = 1.53e-05.

## scenarios S and F (breaking scenario rows)

- Breaking: 134; NameRTS complete 108 (original rule 108); with a miss 26.

- ValueRTS v2.6.0 against NameRTS: n 134, ValueRTS complete 131; ValueRTS only 23, NameRTS only 0; McNemar p = 2.38e-07.
- ValueRTS v2.5.1 against NameRTS: n 134, ValueRTS complete 131; ValueRTS only 23, NameRTS only 0; McNemar p = 2.38e-07.

Scenario rows (S and F, all) where NameRTS has a miss: 26.

