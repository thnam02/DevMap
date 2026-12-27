This is an estimate that borrows testmon's line data; it is not a ValueRTS result (PLAN.md 10b). Exploratory, decided after results were seen (PLAN.md section 10).

# Line-level estimate

## 2. Safety (first)

| Bench | Scenario | Breaking cases traced | Complete: v2.6.0 default | main | strict | line-level estimate | (original rule: default / main / strict / line) |
|---|---|---|---|---|---|---|---|
| B1 | F | 18 | 18 | 18 | 18 | 18 | 18 / 18 / 18 / 18 |
| B1 | S | 116 | 113 | 113 | 113 | 113 | 113 / 113 / 113 / 113 |
| B1b | R | 175 | 175 | 175 | 175 | 175 | 175 / 175 / 175 / 175 |
| B3 | A | 321 | 297 | 297 | 296 | 295 | 294 / 294 / 293 / 292 |

Failing tests the estimate drops: 17 (listed in LINE_LEVEL_SAFETY.md).

## 1. Test-time share before and after

| Bench | Scenario | Variant | n | ValueRTS mean / median | testmon mean / median | lower / equal / higher | p |
|---|---|---|---|---|---|---|---|
| B1 | F | default | 608 | 38.0% / 20.0% | 42.2% / 26.4% | 235 / 81 / 292 | 0.5745110640130187 |
| B1 | F | main | 608 | 38.0% / 20.0% | 42.2% / 26.4% | 235 / 81 / 292 | 0.5698431210846726 |
| B1 | F | strict | 608 | 37.5% / 19.8% | 42.2% / 26.4% | 237 / 82 / 289 | 0.41200367753838674 |
| B1 | F | line | 608 | 37.8% / 19.7% | 42.2% / 26.4% | 243 / 84 / 281 | 0.25628001522032606 |
| B1 | S | default | 608 | 34.5% / 15.1% | 39.5% / 20.1% | 239 / 86 / 283 | 0.32150748106997507 |
| B1 | S | main | 608 | 34.5% / 15.1% | 39.5% / 20.1% | 239 / 86 / 283 | 0.3172785337406251 |
| B1 | S | strict | 608 | 34.0% / 14.9% | 39.5% / 20.1% | 241 / 87 / 280 | 0.21133661122683778 |
| B1 | S | line | 608 | 34.3% / 14.7% | 39.5% / 20.1% | 248 / 90 / 270 | 0.10735255721819208 |
| B1b | R | default | 183 | 43.5% / 27.6% | 46.1% / 37.1% | 94 / 27 / 62 | 0.006822506266772664 |
| B1b | R | main | 183 | 43.4% / 27.6% | 46.1% / 37.1% | 95 / 27 / 61 | 0.005067646465995071 |
| B1b | R | strict | 183 | 41.5% / 26.7% | 46.1% / 37.1% | 99 / 27 / 57 | 0.00047176038656654814 |
| B1b | R | line | 183 | 43.3% / 27.6% | 46.1% / 37.1% | 96 / 27 / 60 | 0.0033121701841475272 |
| B3 | A | default | 288 | 40.0% / 23.5% | 37.2% / 23.9% | 117 / 24 / 147 | 0.1314693260205051 |
| B3 | A | main | 288 | 39.7% / 22.5% | 37.2% / 23.9% | 118 / 24 / 146 | 0.181286822328648 |
| B3 | A | strict | 288 | 39.3% / 22.0% | 37.2% / 23.9% | 120 / 24 / 144 | 0.2741295774964736 |
| B3 | A | line | 288 | 39.5% / 20.3% | 37.2% / 23.9% | 123 / 25 / 140 | 0.607055258690072 |

By kind of change:

| Bench | Kind of change | n | default mean / median | main | strict | line-level |
|---|---|---|---|---|---|---|
| B1 F | both | 257 | 50.2% / 44.7% | 50.2% / 44.7% | 49.1% / 36.5% | 50.0% / 44.7% |
| B1 F | docstring/formatting only | 11 | 21.1% / 2.1% | 21.1% / 2.1% | 21.1% / 2.1% | 21.1% / 2.1% |
| B1 F | function body only | 197 | 31.6% / 15.6% | 31.6% / 15.6% | 31.6% / 15.6% | 31.2% / 14.8% |
| B1 F | import-time only | 115 | 26.0% / 5.6% | 26.0% / 5.6% | 25.9% / 5.6% | 26.0% / 5.6% |
| B1 F | no package source file | 28 | 26.5% / 5.7% | 26.5% / 5.7% | 26.5% / 5.7% | 26.5% / 5.7% |
| B1 S | both | 257 | 48.1% / 33.7% | 48.0% / 33.7% | 46.9% / 31.3% | 47.8% / 33.4% |
| B1 S | docstring/formatting only | 11 | 2.4% / 0.0% | 2.4% / 0.0% | 2.4% / 0.0% | 2.4% / 0.0% |
| B1 S | function body only | 197 | 29.6% / 13.3% | 29.6% / 13.3% | 29.6% / 13.3% | 29.2% / 12.5% |
| B1 S | import-time only | 115 | 22.1% / 2.7% | 22.1% / 2.7% | 22.0% / 2.7% | 22.1% / 2.7% |
| B1 S | no package source file | 28 | 7.6% / 0.0% | 7.6% / 0.0% | 7.6% / 0.0% | 7.6% / 0.0% |
| B1b R | both | 74 | 61.4% / 72.0% | 61.2% / 72.0% | 57.0% / 55.7% | 61.4% / 72.0% |
| B1b R | function body only | 95 | 30.4% / 15.0% | 30.4% / 15.0% | 30.4% / 15.0% | 30.1% / 15.0% |
| B1b R | import-time only | 15 | 41.6% / 30.4% | 41.6% / 30.4% | 39.7% / 30.4% | 41.6% / 30.4% |
| B3 A | not classified | 321 | 45.6% / 28.9% | 45.4% / 27.6% | 45.0% / 27.4% | 45.2% / 28.9% |

## 3. Rows where testmon had no valid selection (left unchanged)

testmon entry not valid: error: 37; valid: 1839

## 4. Reruns a real line recording would need

Pairs with an edited function body: 991; tests whose record holds an edited function (per pair, the larger of its scenarios): 643451; summed base-run test time 14.47 h; tests without a stored duration (counted, time missing): 2.

