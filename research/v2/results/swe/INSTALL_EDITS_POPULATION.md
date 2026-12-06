# How much of the population figure SWE-bench's install-step artifact could explain

Made by `swe_install_edits.py population` (user, 2026-12-06, point 2; read-only: regressions.jsonl, instances.jsonl and the sample's local patches; nothing downloaded).

Paper figure (swe_regressions.py): **6,912 regressing patches of 42,116 scanned, 16.4%**.

The artifact needs (a) a patch carrying SWE-bench's install-step hunk of sphinx's tox.ini (the only one of the published install steps that changes the test log: it adds `-rA`; the setup.py, setup.cfg and pyproject.toml steps change install pins only), which SWE-bench's `patch` fallback reverses, and (b) broken tests that fit a log with no results: every pass-to-pass test of each broken test's file failed.

## Exact count for sphinx (all 1,649 regressing patches)

Patches: 1,649 (fetched 1519, already here (swe_regressions.py's run) 130; 123 MB; sha256 per file in results/swe/sphinx_patches.json). Source: s3://swe-bench-submissions (anonymous HTTPS) at each submission's logs prefix from github.com/swe-bench/experiments evaluation/<split>/<submission>/metadata.yaml, as swe_regressions.py; submissions hosting their logs in a GitHub repository: that repository's logs/<instance>/patch.diff. Parsed and applied to throwaway clones only. Per patch: results/swe/install_edits_sphinx.json.

| step | sphinx patches |
|---|---|
| regressing (genuine broken tests) | 1,649 |
| patch read and checked (sha256) | 1,649 |
| carries SWE-bench's tox.ini install-step hunk | 701 |
| loses -rA in SWE-bench's apply chain | 701 (v2.0.13: 701; v3.0.17/v4.0.4: 701) |
| and its broken tests fit missing results (**artifacts**) | **642** |

Of the artifacts, 28 have no change of their own once the install hunks are out (28 of the 701 tox.ini carriers). Sphinx regressions that fit missing results without carrying the tox.ini hunk: 177 (kept: not this artifact).

## Corrected population figure

- Regressing patches: 6,912 − 642 artifacts = **6,270 of 42,116 scanned = 14.9%** (paper: 16.4%).
- sphinx alone: 1,649 − 642 = 1,007 of 8,940 scanned sphinx patches (11.3%, from 18.4%).
- No other repository is affected by this artifact: no other published install step changes the test log (see above). The denominator is unchanged: an artifact patch was still scanned.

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

Patches carrying SWE-bench's install-step edits are counted for sphinx only (above: 701 carry the tox.ini hunk). Other repositories' patches were not downloaded (user, 2026-12-06): their published install steps (astropy's pyproject.toml, pytest 6.3's setup.cfg) change install pins, not the test log, and astropy is not among the scanned repositories.

## Before the exact count (kept for reference)

- Remove every sphinx regression whose broken tests fit missing results (819): 6,093 of 42,116 = **14.5%** (from 16.4%). Every artifact is among these, so this is a lower bound on the figure without the artifact.
- Sample-based estimate, not a bound: in the sample's 130 sphinx cases, 51 of the 57 whose broken tests fit missing results edit tox.ini (89%); applied to the 819: about 733 artifacts, 6,179 of 42,116 = 14.7%. The sample is not a proportional draw of the population (sample.json's rule), so this is indicative only.
- For reference, removing every regression in any repository whose broken tests fit missing results (1,787, other causes included, e.g. collection errors or crashes): 5,125 of 42,116 = 12.2%.

