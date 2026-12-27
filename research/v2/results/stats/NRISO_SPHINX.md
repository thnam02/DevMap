# NameRTS on B1 sphinx: isolated against its stored one-process rows

Written 2026-12-19T15:53:53Z by `research/v2/nriso_quick.py project sphinx` from results/namerts_isolation_full.json (isolated, pool 30) and the stored v2.5.1 rows (one process). Stored rows only. Visible rule; original rule beside.

- Pairs 50, isolated 50; scenario rows compared 100 (breaking 16); not compared 0.
- Changed selection (file set, one process -> isolated): 50 scenario rows.
- Changed miss verdict: visible 0, original 0.
- Incomplete breaking rows (visible): 3 one process -> 3 isolated.
- Share of test time, mean / median: before 68.6% / 61.9%; after 70.0% / 64.4%.

- r1 (NameRTS's own ground truth, scenario F, 50 shared commits): one process 25/50 (50.0%), isolated 47/50 (94.0%). Unsafe one process: 342b30e1de39, c76c2ad63c17, f578eedb106f, 99e5ccb22f60, 10a7a6c56919, b5870e6904d4, fd32eb54dc6c, fdf5411c1c32, 08c7ee36cf56, 8923f086769e, f224e043bc42, dcfaa98e8072, 7121e990e418, 90192fc7635d, 54e80f70ae29, 8c86bad0ef0f, 8dd7a23feceb, 2b5c693c86cf, f3e8999a5336, 4c89a82c1db1, c58caeffd71a, 1156555fcc63, 9203f2ff3e2e, 6083b5a550d0, bb6b79b67160; isolated: 342b30e1de39, c76c2ad63c17, f578eedb106f.

## Changed miss verdicts

| Pair | Scenario | Rule | One process | Isolated | Missed tests (one process -> isolated) |
|---|---|---|---|---|---|

## Incomplete breaking rows (visible)

One process: dcfaa98e8072 S (1), 1156555fcc63 S (1), fdf5411c1c32 S (1)

Isolated: dcfaa98e8072 S (1), 1156555fcc63 S (1), fdf5411c1c32 S (1)

## Changed selections (file level)

| Pair | Scenario | Tests one process -> isolated | Files | Only one process | Only isolated |
|---|---|---|---|---|---|
| 342b30e1de39 | S | 727 -> 753 | 16 -> 21 | 0 | 5 |
| 342b30e1de39 | F | 733 -> 759 | 17 -> 22 | 0 | 5 |
| 8dd7a23feceb | S | 366 -> 388 | 10 -> 14 | 0 | 4 |
| 8dd7a23feceb | F | 373 -> 395 | 12 -> 16 | 0 | 4 |
| f578eedb106f | S | 837 -> 859 | 31 -> 35 | 0 | 4 |
| f578eedb106f | F | 837 -> 859 | 31 -> 35 | 0 | 4 |
| 2b5c693c86cf | S | 653 -> 714 | 19 -> 24 | 0 | 5 |
| 2b5c693c86cf | F | 653 -> 714 | 19 -> 24 | 0 | 5 |
| f3e8999a5336 | S | 696 -> 718 | 30 -> 34 | 0 | 4 |
| f3e8999a5336 | F | 696 -> 718 | 30 -> 34 | 0 | 4 |
| 99e5ccb22f60 | S | 696 -> 718 | 30 -> 34 | 0 | 4 |
| 99e5ccb22f60 | F | 696 -> 718 | 30 -> 34 | 0 | 4 |
| 8923f086769e | S | 777 -> 799 | 31 -> 35 | 0 | 4 |
| 8923f086769e | F | 777 -> 799 | 31 -> 35 | 0 | 4 |
| 10a7a6c56919 | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 10a7a6c56919 | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| f224e043bc42 | S | 778 -> 800 | 31 -> 35 | 0 | 4 |
| f224e043bc42 | F | 778 -> 800 | 31 -> 35 | 0 | 4 |
| 4c89a82c1db1 | S | 778 -> 800 | 31 -> 35 | 0 | 4 |
| 4c89a82c1db1 | F | 778 -> 800 | 31 -> 35 | 0 | 4 |
| c58caeffd71a | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| c58caeffd71a | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| dcfaa98e8072 | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| dcfaa98e8072 | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 1156555fcc63 | S | 1866 -> 1881 | 96 -> 98 | 0 | 2 |
| 1156555fcc63 | F | 1866 -> 1881 | 96 -> 98 | 0 | 2 |
| b5870e6904d4 | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| b5870e6904d4 | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 7121e990e418 | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 7121e990e418 | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 9203f2ff3e2e | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 9203f2ff3e2e | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| fd32eb54dc6c | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| fd32eb54dc6c | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 90192fc7635d | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 90192fc7635d | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 6083b5a550d0 | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 6083b5a550d0 | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| fdf5411c1c32 | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| fdf5411c1c32 | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 54e80f70ae29 | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 54e80f70ae29 | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| bb6b79b67160 | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| bb6b79b67160 | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 08c7ee36cf56 | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 08c7ee36cf56 | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 8c86bad0ef0f | S | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 8c86bad0ef0f | F | 697 -> 719 | 30 -> 34 | 0 | 4 |
| 245dea0911d5 | S | 695 -> 798 | 29 -> 34 | 0 | 5 |
| 245dea0911d5 | F | 695 -> 798 | 29 -> 34 | 0 | 5 |
