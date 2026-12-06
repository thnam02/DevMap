# How much of the population figure SWE-bench's install-step artifact could explain

Made by `swe_install_edits.py population` (user, 2026-12-06, point 2; read-only: regressions.jsonl, instances.jsonl and the sample's local patches; nothing downloaded).

Paper figure (swe_regressions.py): **6,912 regressing patches of 42,116 scanned, 16.4%**.

The artifact needs (a) a patch carrying SWE-bench's install-step hunk of sphinx's tox.ini (the only one of the published install steps that changes the test log: it adds `-rA`; the setup.py, setup.cfg and pyproject.toml steps change install pins only), which SWE-bench's `patch` fallback reverses, and (b) broken tests that fit a log with no results: every pass-to-pass test of each broken test's file failed.

## Counts

| repository | regressing | broken tests fit missing results (per file) | every pass-to-pass test failed |
|---|---|---|---|
| sympy__sympy | 2,639 | 555 | 555 |
| sphinx-doc__sphinx | 1,649 | 819 | 812 |
| pydata__xarray | 773 | 94 | 92 |
| pytest-dev__pytest | 755 | 183 | 183 |
| psf__requests | 534 | 41 | 41 |
| pylint-dev__pylint | 419 | 78 | 77 |
| mwaskom__seaborn | 86 | 9 | 9 |
| pallets__flask | 57 | 8 | 8 |
| **all** | 6,912 | 1,787 | 1,777 |

Patches editing setup.py, tox.ini, setup.cfg or pyproject.toml: **not countable here for the population** — only the sample's 449 patches are on this machine (60 of them edit one of the four files; 58 of the 130 sphinx cases edit tox.ini). Counting it needs the 6,912 patch files (see below).

## The figure with the possible artifacts removed (lower bounds)

- Remove every sphinx regression whose broken tests fit missing results (819): 6,093 of 42,116 = **14.5%** (from 16.4%). Every artifact is among these, so this is a lower bound on the figure without the artifact.
- Sample-based estimate, not a bound: in the sample's 130 sphinx cases, 51 of the 57 whose broken tests fit missing results edit tox.ini (89%); applied to the 819: about 733 artifacts, 6,179 of 42,116 = 14.7%. The sample is not a proportional draw of the population (sample.json's rule), so this is indicative only.
- For reference, removing every regression in any repository whose broken tests fit missing results (1,787, other causes included, e.g. collection errors or crashes): 5,125 of 42,116 = 12.2%.

## Making the count exact

Needs each regressing patch's text: the 6,912 patch.diff files of SWE-bench's experiments logs (the public bucket swe_regressions.py read them from; about 10 KB each on the sample's mean, ~69 MB; sphinx's 1,649 alone ~16 MB). Not downloaded: waiting for the user's permission.
