# Clean-patch finish check: selection rule (fixed before any run)

Written 2026-12-10, before any case is drawn or run (user, 2026-12-10, Part B). **Nothing in this file has run.** The
run itself waits for the user's approval, and so does the patch download it needs. Counts behind the rule:
`research/v2/clean_candidates.py` → `results/b3/clean_candidates.json` (read-only; B3 rows of 2026-12-10T04:4xZ).

## 1. Candidates

- **Source.** The pinned SWE-bench reports of `swe_trend.py` (experiments commit `40f164d5`, the 42,116 patches of
  REGRESSION_TREND.md).
- **Candidate.** One (split, submission, instance) report where:
  - the patch applied (`patch_successfully_applied`);
  - test results are present;
  - no PASS_TO_PASS test is in `failure`.

  Whether it is resolved does not matter. It is recorded, but candidates are not stratified by it.
- **Patch.** The submission's `patch.diff`, fetched the way `b3_patches.py` fetches B3's patches (a download: only
  after approval). B3's forward-only rule is then applied, as for B3: edits to the reference test files are dropped,
  and SWE-bench's install-step hunks are removed. A patch with nothing left after that is skipped (counted).
- **Instance pool, per repository.** B3's included instances, which have an ok row and are included by B1b's rule:
  - Where the B3 instance folder still holds every base recording (`covmap.json`, `testmondata`, `nr-cache`,
    `ek-cache`, `base_outcomes.json`), the recordings are reused (§5):
    - sphinx 55;
    - xarray 26;
    - pylint 6;
    - seaborn 6;
    - sympy 11.
  - pytest's 6 included instances have no NameRTS cache, so they are set up afresh, as in B3.
  - pylint 3.0 stays not runnable (`b1b._PYLINT30`). flask and requests have no counted B3 case, so they get no
    stratum.

## 2. Strata: proportional to B3's counted cases

B3's counted cases at the rule's date:

| Repository | Counted cases |
|---|---|
| sphinx | 82 |
| xarray | 74 |
| pylint | 18 |
| sympy | 18 |
| seaborn | 15 |
| pytest | 8 |
| **Total** | **215** |

These numbers are fixed here and do not move as B3 goes on. Clean cases per repository, N × share, rounded by
largest remainder (ties by repository name):

| N, sympy | sphinx | xarray | pylint | seaborn | pytest | sympy |
|---|---|---|---|---|---|---|
| **150, sympy in** | 57 | 52 | 13 | 10 | 6 | 12 |
| **150, sympy out** (share over the 197 non-sympy cases) | 63 | 56 | 14 | 11 | 6 | 0 |
| 80, sympy in | 30 | 27 | 7 | 6 | 3 | 7 |
| 80, sympy out | 33 | 30 | 8 | 6 | 3 | 0 |

The user picks one row before the run. The draw order (§3) is the same for every row, so a smaller N takes a prefix
of each repository's order.

## 3. Draw order

- **Seed:** `clean-2026-12-10`.
- **Order within a repository.** Candidates on the pool's instances, sorted by sha256 of
  `clean-2026-12-10|<split>/<submission>/<instance>` (hex, ascending). This order is fixed by the stored reports alone.
- **Walking the order.** A candidate is drawn unless:
  - its instance already has **3 clean cases** (at most 3 per instance);
  - its patch, after §1's rule, is byte-identical to a patch already drawn for the same instance (skipped, counted);
  - nothing of it is left after §1's rule (skipped, counted).
- **Stopping.** The repository's draw stops once its stratum has its clean cases (§4). Every drawn candidate is
  recorded with its outcome.
- **Pool exhausted.** If a repository's pool runs out first, the draw goes on over that repository's other instances,
  in the same hash order. Their set-up is fresh, as in B3, and they are reported as such.

## 4. Outcomes: what is clean

Each drawn candidate runs with B3's protocol (§5):

- **clean:** the plain full-suite run after the patch shows no new failure against the base, after B3's confirmation
  (3 reruns after the patch, 3 at the base; flaky tests removed). Only clean cases count toward the stratum.
- **regression:** a confirmed new failure. Reported apart, with its broken tests and how many of them SWE-bench's
  lists hold. Left out of the clean set, not replaced by choice; the draw simply goes on. The share of regressions
  among drawn candidates is itself a result (B2).
- **not applicable:** the patch does not apply here, is not runnable, the row has status harness or error, or the case
  was killed for memory. Counted; the draw goes on.
- **Order of running.** Cases run grouped by instance, for one set-up per instance. A batch is the next drawn
  candidates up to 1.5× the stratum's remaining need. The clean set is **the first n clean cases in draw order**.
  Clean cases after them that also ran are kept and marked "beyond the stratum".

## 5. Protocol

- **Same as B3.** The tools (v2.5.1, frozen), the scoring code, the suite limits (sympy 3600 s without slow-marked
  tests, others 1800 s), the inclusion rule, the memory rules and the lane rules (pauses in the dask and quiet-machine
  windows).
- **Base recordings reused** from B3's instance folder: copied, never written in place.
- **False alarm:** a tool's own run of its selection shows a failure that the plain run at the same patch does not.
  Measuring it needs each tool's selection run on its own, which B3 does not do. That is a harness change (B5 of the
  estimate), decided with the run's approval, before any case.
- **Where results go.** Rows go to their own folder (`results/b3clean/`, files `clean.w<N>.jsonl`). B3's rows, folders
  and report are not touched.
