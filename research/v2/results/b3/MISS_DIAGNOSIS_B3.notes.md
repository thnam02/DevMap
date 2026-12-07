## Summary (2026-12-07)

Five B3 cases, four of them counted, where ValueRTS (v2.5.1, frozen) did not select every broken test. In each one the
broken tests were confirmed: they failed in all 3 reruns after the patch and passed in all 3 at the base. None is
order-dependent at the base: every missed test passes with its file run alone at the base.

- **Every test whose saved record contains a changed function was selected, in all five cases**: pylint-6358 755 of
  755, sphinx-10673 (blackboxai) 433 of 433, (cortexa) 132 of 132, (glm-4.6) 185 of 185, sphinx-9698 13 of 13. The
  missed tests are exactly those whose own records, and their fixtures' records, have none of the changed functions.
  So the misses come from the recording: the map has no link from these tests to the change, and the selection rule
  followed the map.
- **sphinx (4 cases, 465 missed tests): work that sphinx does once and caches across tests.**
  - 395 of the 465 missed tests are marked as shared builds (`@pytest.mark.test_params(shared_result=...)`), and 394
    are `tests/test_build_html.py` parametrisations. The build runs once, in the first test that uses it, so only
    that test's record holds the build's functions. ValueRTS selected that test, often another parametrisation of
    the same function, and not the ones that reuse the cached result. Their records hold 4-6 functions, all assertion
    helpers.
  - The tests that are not marked shared look the same. Example: `tests/test_build.py::test_build_all[text]` (sphinx-9698)
    has 927 functions in its record but not `PyProperty.get_index_text`, while `test_build_all[dirhtml]` has it.
    Likely mechanism, not yet confirmed by a fresh recording: the test root's source tree and its pickled environment
    are shared between the tests of a session, so the documents are read, and the changed directive code runs, only
    in the first build. After the patch that first build fails, nothing is cached, and every later test reads the
    documents again and fails.
  - Failure messages:
    - sphinx-9698: `TypeError: not all arguments converted during string formatting`, from the patch's
      `_('%s property') % (attrname, clsname)`.
    - sphinx-10673: missing xpath nodes in the built HTML (toctree and caption numbers), plus `RecursionError` in
      glm-4.6's toctree resolution.
- **pylint-6358 (not counted: inclusion rule; 2 missed tests): a failure caused by other tests of the same file.**
  - The patch deletes `self.name = name` in `LineSet.__init__`. So `checker.close()` of the similarity checker crashes
    (`AttributeError: 'LineSet' object has no attribute 'name'`) in the tests that lint more than one module, and
    ValueRTS selected those.
  - The two missed tests, `test_functionality[func_i0013.py]` and `[func_i0014.py]`, pass when run alone after the
    patch. They fail only after those crashes, because the shared linter keeps the crashed run's messages (two extra
    `W:  8: Using a conditional statement with a constant value`, or a fatal-error line), and they then appear in the
    next test's output.
  - So this is a failure that depends on test order after the patch. The base-alone rule does not catch it, because
    at the base nothing crashes.
- **Other tools.** Traditional and testmon miss the same tests in every case where ValueRTS misses many (sphinx-9698
  196 and 194, cortexa 244 and 244, glm-4.6 21 and 21). They also record per test, so they see the same missing link.
  In the blackboxai case they miss none. NameRTS misses 0-3 of them, EkstaP none (it selects the whole suite in these
  cases), and TDAD most.

**Why the miss watcher and the morning report said that no tool missed a test.**
- misswatch.sh read only B1 and B1b rows; B3 rows were never read. The morning report took its line from
  misswatch and the held-out lane's `HELDOUT MISS`, so B3 was not checked.
- My overnight relay also looked for "ValueRTS miss", while misswatch logs `V25 MISS`. No B1 or B1b miss was lost
  by that: the only V25 MISS lines are the three known sphinx ones of 2026-12-01.
- Fixed 2026-12-07 02:10Z: misswatch.sh now reports every B3 case where ValueRTS's "every broken test selected" is
  false, one line per case, at once. The relay looks for `V25 MISS`.
- Of the five cases, sphinx-9698 (lingma) was written before the night of 2026-12-06/07, pylint-6358 during it, and
  the three sphinx-10673 cases after the morning report.

The base tree that the order-dependence check builds differs from the rows' base commit only in the tool's own
`.dc-engine/` state files (`import_funcs.json`, `record_times.json`). The source and test files are identical.
