# B1b environments: fixes and groups not runnable on Python 3.12 (2026-11-28)

Proviso needs Python 3.12 (sys.monitoring), so every SWE environment is a Python 3.12 one (swe_probe.py). Before B1b
reached them, `research/v2/b1b_preflight.py` collected the suite of one not-yet-run instance per environment (fixed
version on PYTHONPATH, no install). Candidate fixes were tested without touching an environment: pinned packages in a
scratch folder on PYTHONPATH, or a throwaway copy of the environment with the tree installed. Environments were changed
only while B1b was stopped between instances.

## Rule for environment changes (user decision, 2026-11-30; applies from then on, B1 and B1b alike)

An environment may be changed only to make a project install or collect on Python 3.12, only when no job uses it, never
for one tool only, and every change is listed in this file with the instances it affects. A candidate change is tested
first on a throwaway copy of the environment. The fixes listed in the next section predate this rule.

## Fixed (a test dependency was missing or too new)

| Environment | Symptom | Installed | After (collected tests, one instance) | Rows |
|---|---|---|---|---|
| pylint 2.13 | `No module named 'toml'` (older commits of the group import it); 7 of 8 instances skipped | toml 0.10.2 | 1,383-1,682 per instance (7 checked) | the group's 8 rows superseded and re-run (one dependencies hash) |
| pylint 2.10 | `No module named 'appdirs'` in tests/conftest.py | appdirs 1.4.4 | 1,693 | none yet (installed before the group ran) |
| sphinx 3.5 | `cannot import name 'environmentfilter' from 'jinja2'` (removed in Jinja2 3.1) | jinja2 3.0.3 | 1,624 | none yet |
| sphinx 4.0 | same | jinja2 3.0.3 | 1,528 | the group's earlier commits run (5 ok); its later 4.0.x commits fail on Python 3.12 (`from types import Union`, below): 11 skipped |

## Not runnable on Python 3.12 (their own code; no dependency fixes it): B1b skips them

| Environment | Instances in the sample | Verified cause |
|---|---|---|
| sphinx 4.1, and the later commits of 4.0 | 19 (+ 11 in 4.0) | `from types import Union` in sphinx's own code fails on Python 3.12 (unchanged with jinja2 3.0.3, markupsafe 2.0.1, docutils 0.17.1) |
| pytest 6.3 | 8 | its assertion rewriter fails on Python 3.12's AST (`TypeError: required field "lineno" missing from alias`), with the tree installed |
| pytest 7.0, 7.1, 7.4 | 11 + 5 + 6 | the assertion rewriter uses `ast.Str`, deprecated in 3.12; the project's own warnings-as-errors setting makes the conftest import fail |
| pytest 7.2 | 15 | the same (after `py` is added, which it also lacks) |

B1b records these as skipped ("the suite produced no outcomes at the fixed version"); the cause per environment is the
one above. pytest 8.0 collects (3,471 tests, with the tree installed, as B1b runs it).

## Harness fix: seaborn's test folder (2026-11-28)

seaborn 0.12's older commits keep their tests in `seaborn/tests`, B1b's configured target is `tests`: pytest collected
nothing and 4 instances were skipped (2813, 2576, 2389, 2457). b1b.py now uses `<package>/tests` when no configured
target exists at the commit (1,717 and 1,004 tests collect at 2813 and 2389); the 4 rows were superseded and re-run.
No environment change.

## flask: werkzeug pin and one warning filter, decided, tested, not applied (2026-11-28)

About 77% of flask's tests fail at the fixed version in every flask environment (2.0, 2.2, 2.3), as errors raised by
warnings: flask's own pytest configuration turns warnings into errors. The decided fix (pin `werkzeug<2.3` and stop
turning only the `pkgutil.get_loader` deprecation into an error, for every tool alike) was tested first, without
changing any environment (werkzeug 2.2.3 in a scratch folder on PYTHONPATH; the filter through `PYTEST_ADDOPTS`, which
reaches every tool's pytest run), on one instance per environment. It does not remove the failures, so it was not
applied:

| Variant (flask 2.0 / 2.2 / 2.3 instance) | Result (failed + errors, re-run of the instance's suite) | What fails now |
|---|---|---|
| as is (werkzeug 2.3.8) | 375 / 366 / 373 | `pkgutil.get_loader` deprecated (Python 3.12) 320-331; werkzeug `url_parse` deprecated 32-34 |
| werkzeug 2.2.3 | 409 / 409 / 421 (more) | `pkgutil.get_loader` 320-331; werkzeug 2.2.3's own `ast.Str` use, deprecated in 3.12, 72-81 |
| werkzeug 2.2.3 + ignore `pkgutil.get_loader` (the decided fix) | 409 / 409 / 421 | `pkgutil.find_loader` deprecated (flask calls it too) 320-331; `ast.Str` 72-81 |
| werkzeug 2.3.8 + ignore `pkgutil.get_loader` and `find_loader` | 277 / 263 / 264 | werkzeug 2.3's deprecations and removals (`url_parse`, `URL`, `cookie_jar`, `as_tuple`) 250 |
| werkzeug 2.2.3 + ignore `get_loader`, `find_loader`, `ast.Str` | 409 / 409 / 421 | Python 3.12's `ast` deprecation ("Attribute s is deprecated") 392-412 |

Each warning ignored exposes the next deprecation: these flask commits predate Python 3.12 and need a werkzeug older
than 2.3, which itself uses APIs Python 3.12 deprecates. No narrow pin or single-warning filter makes them pass; only
not turning DeprecationWarning into errors at all would, a broader change, left to the decision of the user. The flask
rows stay as they are; the inclusion rule (at most 10% failing at base) excludes them.

## pandas too new (seaborn 0.12, xarray 0.18 to 2022.03): no pin

Their base failures come from APIs removed in pandas 2.x (`mode.use_inf_as_null`, `Grouper(base=...)`,
`Index.get_loc(method=...)`). No pandas release older than 2.1 has a Python 3.12 wheel (`uv pip install --dry-run
--only-binary :all:` finds none for `pandas<2.0` or `pandas>=2.0,<2.1`), and pandas 2.1 and later no longer have these
APIs. So no pandas pin both supports Python 3.12 and removes the failures: left as they are; the inclusion rule decides.

## Collect, with a few test files failing to import (kept as they are)

pylint 2.11 (`py._path`), pylint 2.14 (`git`, `py._path`), pylint 3.0 (`git`, `pytest_benchmark`), sphinx 4.2 and 4.3
(`_testcapi`): 1,583-2,095 tests collect; the files that fail to import are excluded at the fixed version like any
collection error.
