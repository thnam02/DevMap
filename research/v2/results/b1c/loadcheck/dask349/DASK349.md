# dask: the 349 passing tests missing from ValueRTS's map in the four 31-worker cloud rows (r0 r1 r4 r5)

Read-only diagnosis, 23 December 2026 (user's questions a-e). No rule is made from it; the user decides. Lists in this
folder: absent_31w.txt (349), flaky_marker_276.txt, test_io_file_73.txt, cloud11w_missing.json (ranks 2 3 6 7).
Artefacts of the four rows: cloud proviso-work/v2/kept/dask-31w-20261223.

The same 349 ids in all four rows (intersection = union = 349). Two groups:

**276: missing on every machine and worker count** (B1 v2.5.1 on the PC, B1c v2.6.2 on the PC with 11 workers, the
cloud with 11 and with 31). All `dask/dataframe/tests/test_groupby.py::test_dataframe_aggregations_multilevel[...]`
(300 ids, 24 skipped in the body in the plain run); the function is marked `@pytest.mark.flaky(reruns=5)`
(test_groupby.py:1087). Mechanism, from the code only (no experiment): pytest-rerunfailures 16.7 runs the protocol with
log=False and calls pytest_runtest_logreport only after all phases; ValueRTS's recorder (covplugin.py at
proviso-v2.6.2) fills `_times` in pytest_runtest_logreport (line 708-711) and writes a map entry only at teardown when
`item.nodeid in _times` (line 683), so a flaky-marked test gets no entry and is not marked unrecorded either.

**73: missing only in the cloud's 31-worker recordings**: the whole file `dask/dataframe/io/tests/test_io.py` (73 passing
of 77 collected). Present in every 11-worker map checked (PC B1, PC B1c, cloud ranks 2 3 6 7). The file's name is in the
map's `__collected__`; it has no part: record.py's path for a file whose child wrote nothing with the per-file timeout
off (`return _unrecorded(...) if FILE_TIMEOUT else {}`). Why the child died is not established: forkrec sends the
children's output to /dev/null, record.py drops the exit code, no OOM line was found.

| Maps compared (missing = passing in the pair's plain run, no map entry) | Both | PC only | Cloud 31w only |
|---|---|---|---|
| PC B1 v2.5.1: 8639b6e7edbb, 233d8d6e57ef, 52c361ec8625 | 276 | 26 (24 skipped-in-body + 2 hdf; B1 has no skips file) | 73 |
| PC B1c v2.6.2, 11 workers, same commits as cloud r0 r1 r4 r5 | 276 | 0 | 73 |
| Cloud 11 workers, ranks 2 3 6 7 (maps; rows not yet written) | 276 | 0 | 73 |

**What ValueRTS does with a test that has no map entry** (impact.py:2211-2212 at proviso-v2.6.2):
`run = [n for n in collected if n in selset or n not in covmap or n.split("::", 1)[0] in agent_files]`: it is always
run. Unrecorded entries carry `"always": True` (impact.py:370). The harness adds the universe tests the map lacks to
ValueRTS's selection (b1.py add_missing, 544-548). So these tests cost ValueRTS test time; they cannot cause a miss.

**Failed in the recording, pass in the plain run.** 31 workers: `dask/dataframe/dask_expr/tests/test_distributed.py::
test_merge_p2p_shuffle_reused_dataframe_with_different_parameters` in all four, `..._with_same_parameters` also in r0
(distributed p2p shuffle; the map keeps no error text). Both pass in all four 11-worker maps. 11 workers: r6
(a23bf0df3b59) `dask/tests/test_order.py::test_string_ordering_dependents` failed in the recording; it passes in the
PC map of the same pair.
