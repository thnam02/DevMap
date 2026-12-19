# NameRTS on B1 sqlglot: isolated against its stored one-process rows

Written 2026-12-19T17:18:09Z by `research/v2/nriso_quick.py project sqlglot` from results/namerts_isolation_full.json (isolated, pool 51) and the stored v2.5.1 rows (one process). Stored rows only. Visible rule; original rule beside.

- Pairs 52, isolated 52; scenario rows compared 104 (breaking 15); not compared 0.
- Changed selection (file set, one process -> isolated): 77 scenario rows.
- Changed miss verdict: visible 1, original 1.
- Incomplete breaking rows (visible): 2 one process -> 1 isolated.
- Share of test time, mean / median: before 64.7% / 97.7%; after 66.1% / 99.4%.

- r1: sqlglot is not in NameRTS's published dataset: no ground truth.

## Changed miss verdicts

| Pair | Scenario | Rule | One process | Isolated | Missed tests (one process -> isolated) |
|---|---|---|---|---|---|
| f5dd70bff7eb | S | visible | miss | complete | 1 -> 0: `tests/test_build.py::TestBuild::test_build` |
| f5dd70bff7eb | S | original | miss | complete | 1 -> 0: `tests/test_build.py::TestBuild::test_build` |

## Incomplete breaking rows (visible)

One process: f5dd70bff7eb S (1), cb5d8da1bac8 S (1)

Isolated: cb5d8da1bac8 S (1)

## Changed selections (file level)

| Pair | Scenario | Tests one process -> isolated | Files | Only one process | Only isolated |
|---|---|---|---|---|---|
| 7f1cf60c8848 | S | 662 -> 1208 | 12 -> 35 | 0 | 23 |
| 7f1cf60c8848 | F | 680 -> 1208 | 13 -> 35 | 0 | 22 |
| f2b81bfb2d2c | S | 1076 -> 1005 | 28 -> 27 | 1 | 0 |
| f2b81bfb2d2c | F | 1076 -> 1005 | 28 -> 27 | 1 | 0 |
| 022bb41fc5f9 | S | 110 -> 52 | 2 -> 1 | 1 | 0 |
| 022bb41fc5f9 | F | 110 -> 52 | 2 -> 1 | 1 | 0 |
| b7e515399a58 | S | 268 -> 1207 | 5 -> 35 | 0 | 30 |
| b7e515399a58 | F | 367 -> 1207 | 6 -> 35 | 0 | 29 |
| 6aeb6a0ab705 | S | 849 -> 1205 | 19 -> 35 | 0 | 16 |
| 6aeb6a0ab705 | F | 849 -> 1205 | 19 -> 35 | 0 | 16 |
| 3096a591d65b | S | 0 -> 49 | 0 -> 1 | 0 | 1 |
| f8606fe8f97a | S | 1186 -> 1203 | 34 -> 36 | 0 | 2 |
| f8606fe8f97a | F | 1186 -> 1203 | 34 -> 36 | 0 | 2 |
| f5dd70bff7eb | S | 845 -> 1201 | 19 -> 35 | 0 | 16 |
| f5dd70bff7eb | F | 846 -> 1201 | 20 -> 35 | 0 | 15 |
| e1e0d2e52f45 | S | 1185 -> 1202 | 34 -> 36 | 0 | 2 |
| e1e0d2e52f45 | F | 1185 -> 1202 | 34 -> 36 | 0 | 2 |
| 818483464bf5 | S | 1183 -> 1200 | 34 -> 36 | 0 | 2 |
| 818483464bf5 | F | 1183 -> 1200 | 34 -> 36 | 0 | 2 |
| af9915fa4cc1 | S | 1211 -> 1228 | 35 -> 37 | 0 | 2 |
| af9915fa4cc1 | F | 1211 -> 1228 | 35 -> 37 | 0 | 2 |
| 6de29fdce762 | S | 1182 -> 1199 | 34 -> 36 | 0 | 2 |
| 6de29fdce762 | F | 1182 -> 1199 | 34 -> 36 | 0 | 2 |
| d5d436bc3203 | S | 1235 -> 1247 | 40 -> 41 | 0 | 1 |
| d5d436bc3203 | F | 1235 -> 1247 | 40 -> 41 | 0 | 1 |
| e3ed74860fd5 | S | 1185 -> 1197 | 35 -> 36 | 0 | 1 |
| e3ed74860fd5 | F | 1185 -> 1197 | 35 -> 36 | 0 | 1 |
| ee7567c86d9a | S | 1042 -> 970 | 25 -> 24 | 1 | 0 |
| ee7567c86d9a | F | 1042 -> 970 | 25 -> 24 | 1 | 0 |
| 50d7ce4a9808 | S | 0 -> 47 | 0 -> 1 | 0 | 1 |
| 50d7ce4a9808 | F | 20 -> 67 | 1 -> 2 | 0 | 1 |
| 51587ffdecfc | S | 294 -> 306 | 8 -> 9 | 0 | 1 |
| 51587ffdecfc | F | 294 -> 306 | 8 -> 9 | 0 | 1 |
| c7957e8c867e | S | 210 -> 1196 | 4 -> 35 | 0 | 31 |
| c7957e8c867e | F | 331 -> 1196 | 6 -> 35 | 0 | 29 |
| 74d8bec7ddbd | S | 1180 -> 1197 | 34 -> 36 | 0 | 2 |
| 74d8bec7ddbd | F | 1180 -> 1197 | 34 -> 36 | 0 | 2 |
| a980f017130a | S | 1179 -> 1196 | 34 -> 36 | 0 | 2 |
| a980f017130a | F | 1179 -> 1196 | 34 -> 36 | 0 | 2 |
| 47b94d424a05 | S | 1194 -> 1196 | 35 -> 36 | 1 | 2 |
| 47b94d424a05 | F | 1194 -> 1196 | 35 -> 36 | 1 | 2 |
| f337c70ee426 | S | 1227 -> 1239 | 40 -> 41 | 0 | 1 |
| f337c70ee426 | F | 1227 -> 1239 | 40 -> 41 | 0 | 1 |
| a7fcf9e07f53 | S | 1174 -> 1191 | 34 -> 36 | 0 | 2 |
| a7fcf9e07f53 | F | 1174 -> 1191 | 34 -> 36 | 0 | 2 |
| 5e6887adc805 | S | 1173 -> 1190 | 34 -> 36 | 0 | 2 |
| 5e6887adc805 | F | 1173 -> 1190 | 34 -> 36 | 0 | 2 |
| fc4964bbe8a8 | S | 1170 -> 1187 | 34 -> 36 | 0 | 2 |
| fc4964bbe8a8 | F | 1170 -> 1187 | 34 -> 36 | 0 | 2 |
| a6698b765b00 | S | 1170 -> 1187 | 34 -> 36 | 0 | 2 |
| a6698b765b00 | F | 1170 -> 1187 | 34 -> 36 | 0 | 2 |
| 0ceaf1319e65 | S | 105 -> 34 | 2 -> 1 | 1 | 0 |
| 0ceaf1319e65 | F | 105 -> 34 | 2 -> 1 | 1 | 0 |
| bffcdefc16b0 | S | 1222 -> 1234 | 40 -> 41 | 0 | 1 |
| bffcdefc16b0 | F | 1222 -> 1234 | 40 -> 41 | 0 | 1 |
| b65592b45831 | S | 1222 -> 1234 | 40 -> 41 | 0 | 1 |
| b65592b45831 | F | 1222 -> 1234 | 40 -> 41 | 0 | 1 |
| 1d2a99b9cc0a | S | 1170 -> 1187 | 34 -> 36 | 0 | 2 |
| 1d2a99b9cc0a | F | 1170 -> 1187 | 34 -> 36 | 0 | 2 |
| 5fe5606b905f | S | 1222 -> 1234 | 40 -> 41 | 0 | 1 |
| 5fe5606b905f | F | 1222 -> 1234 | 40 -> 41 | 0 | 1 |
| 13463de608e9 | S | 105 -> 34 | 2 -> 1 | 1 | 0 |
| 13463de608e9 | F | 105 -> 34 | 2 -> 1 | 1 | 0 |
| 5cc5ef046e82 | S | 1222 -> 1234 | 40 -> 41 | 0 | 1 |
| 5cc5ef046e82 | F | 1222 -> 1234 | 40 -> 41 | 0 | 1 |
| db3931c8bac7 | S | 1222 -> 1234 | 40 -> 41 | 0 | 1 |
| db3931c8bac7 | F | 1222 -> 1234 | 40 -> 41 | 0 | 1 |
| fdc0339b219d | S | 1221 -> 1233 | 40 -> 41 | 0 | 1 |
| fdc0339b219d | F | 1221 -> 1233 | 40 -> 41 | 0 | 1 |
| 49d6ed436647 | S | 1220 -> 1232 | 40 -> 41 | 0 | 1 |
| 49d6ed436647 | F | 1220 -> 1232 | 40 -> 41 | 0 | 1 |
| 15a77f1d89c3 | S | 1234 -> 1231 | 41 -> 41 | 1 | 1 |
| 15a77f1d89c3 | F | 1234 -> 1231 | 41 -> 41 | 1 | 1 |
| 5d997d94d804 | S | 1164 -> 1181 | 34 -> 36 | 0 | 2 |
| 5d997d94d804 | F | 1166 -> 1183 | 35 -> 37 | 0 | 2 |
| cb5d8da1bac8 | S | 0 -> 47 | 0 -> 1 | 0 | 1 |
| cb5d8da1bac8 | F | 101 -> 148 | 1 -> 2 | 0 | 1 |
