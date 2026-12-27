# B3 rows whose instance map was recorded at another commit

Written by `research/v2/b3_mapcommit_check.py` (read-only): per instance, the stored rows' base commit against the commit of the instance's covmap.json now on disk (`git diff --stat`).

| Repository | Instance | Rows (counted) | Row base | Map base | Diff | Files | Verdict |
|---|---|---|---|---|---|---|---|
| pydata__xarray | pydata__xarray-6744 | 1 (1) | c6b7fc4548 | 416eccfb5f |  2 files changed, 2 insertions(+) | .dc-engine/import_funcs.json, .dc-engine/record_times.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sphinx-doc__sphinx | sphinx-doc__sphinx-11445 | 1 (0) | aee8cdd3fd | 716af20936 |  2 files changed, 1 insertion(+), 1 deletion(-) | .dc-engine/importstate_base.json, .dc-engine/record_times.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sphinx-doc__sphinx | sphinx-doc__sphinx-9602 | 4 (4) | bc06b5bf11 | 1d9ce4db30 |  4 files changed, 4 deletions(-) | .dc-engine/file_names2.json, .dc-engine/importstate_base.json, .dc-engine/names_index3.json, .dc-engine/record_times.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sympy__sympy | sympy__sympy-21379 | 4 (3) | bd213c39a5 | 0bdb8ab94d |  4 files changed, 2 insertions(+), 2 deletions(-) | .dc-engine/file_names2.json, .dc-engine/import_funcs.json, .dc-engine/importstate_base.json, .dc-engine/names_index3.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sympy__sympy | sympy__sympy-21596 | 1 (1) | d4aa9bc288 | d1fd526da8 |  3 files changed, 3 insertions(+) | .dc-engine/import_funcs.json, .dc-engine/importstate_base.json, .dc-engine/record_times.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sympy__sympy | sympy__sympy-22402 | 1 (1) | 1343aec2b0 | 99715f7609 |  5 files changed, 5 deletions(-) | .dc-engine/file_names2.json, .dc-engine/import_funcs.json, .dc-engine/importstate_base.json, .dc-engine/lookup_patterns.json, .dc-engine/names_index3.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sympy__sympy | sympy__sympy-22456 | 3 (2) | d082687cf1 | d43a5ed613 |  3 files changed, 3 deletions(-) | .dc-engine/import_funcs.json, .dc-engine/importstate_base.json, .dc-engine/record_times.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sympy__sympy | sympy__sympy-22714 | 4 (4) | c9d21e55a0 | 27ec2a833a |  3 files changed, 3 insertions(+) | .dc-engine/import_funcs.json, .dc-engine/importstate_base.json, .dc-engine/record_times.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sympy__sympy | sympy__sympy-23534 | 3 (1) | 80e6812df7 | 52f08bcd37 |  4 files changed, 4 deletions(-) | .dc-engine/file_names2.json, .dc-engine/lookup_patterns.json, .dc-engine/names_index3.json, .dc-engine/record_times.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sympy__sympy | sympy__sympy-24213 | 3 (3) | fee54ea913 | 5041dd977e |  3 files changed, 3 deletions(-) | .dc-engine/file_names2.json, .dc-engine/lookup_patterns.json, .dc-engine/names_index3.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sympy__sympy | sympy__sympy-24562 | 1 (0) | b83a5013ee | 9cd0a085ce |  1 file changed, 1 insertion(+) | .dc-engine/record_times.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sympy__sympy | sympy__sympy-24562 | 3 (2) | e0f7741db9 | 9cd0a085ce |  3 files changed, 1 insertion(+), 3 deletions(-) | .dc-engine/import_funcs.json, .dc-engine/importstate_base.json, .dc-engine/record_times.json | passes: differ only in tool cache files (.dc-engine/), same parents |
| sympy__sympy | sympy__sympy-24661 | 2 (1) | c0c648f7bc | 5faf290b71 |  6 files changed, 3 insertions(+), 3 deletions(-) | .dc-engine/file_names2.json, .dc-engine/import_funcs.json, .dc-engine/importstate_base.json, .dc-engine/lookup_patterns.json, .dc-engine/names_index3.json, .dc-engine/record_times.json | passes: differ only in tool cache files (.dc-engine/), same parents |

Instances 13, rows 31 (counted 23); passing 13, excluded 0.
