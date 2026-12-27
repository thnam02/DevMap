# B4a: instructions for the two readers

You label each row of [SAMPLE_SHEET.csv](SAMPLE_SHEET.csv) on your own, without talking to the other reader and
without opening SAMPLE_KEY.csv (it holds the rule's own label; it is opened only after both of you are done).

**What a row shows.** The case (repository, agent submission), the tests the agent's patch breaks in SWE-bench's own
evaluation ("broken tests"), and the session from the agent's last edit to a non-test source file onwards: each action
(`$ ...`) with up to 1,500 characters of the output the agent saw (a longer output is cut, and the cut is marked;
the rule read the whole output, so label from what you see and add the note "cut" when the cut may hide the answer). The first line names that last edit as the parser
found it. If you see a later edit to a non-test source file in the excerpt, or the parser's edit is not one, take the
real last edit and say so in a note. A row whose excerpt is the start of a raw file is a session the parser could not
read as commands; label it from what you can see.

**Write one of these five labels** in your column (`label_reader_1` or `label_reader_2`). Take the first that holds.

1. **unclear**: you cannot tell what was run after the last edit, or which tests ran, or you cannot find the last edit.
   Also: a broken test is shown passing in every output that has it.
2. **no test after the last edit**: no command after the last edit runs the repository's tests (pytest, unittest,
   tox, `bin/test`, `sympy.test(`, a `python` run of a repository test file). Running scripts the agent wrote itself
   (`reproduce.py`, `python -c ...`), git, lint, builds, `ls`/`cat`/`grep` are not tests.
3. **ran a broken test and saw it fail**: a test command after the last edit surely ran a broken test, and its output
   shows that test failing (its name on a FAILED/ERROR line, or a collection error of its file).
4. **ran a broken test, outcome not visible**: a test command surely ran a broken test, but no output shows it failed:
   quiet output, a summary only, a cut output, a run that stopped early.
5. **tested, none of the broken tests**: one or more test commands after the last edit, none of which ran a broken
   test (other files, other names, `-k` expressions that leave the broken tests out, or only the agent's own test
   files).

"Surely ran" means the command's target holds the test: the whole suite, its file or directory, its `file::name`,
or a `-k` whose words select its name. If you cannot tell, the test only "may have run"; if no broken test surely ran
but one may have, write **unclear**.

## Three worked examples (not in the sheet)

**A. ran a broken test and saw it fail.** `pydata__xarray-7400`, SWE-agent with Claude 3.7. Broken test:
`xarray/tests/test_concat.py::test_concat_not_all_indexes`. Last edit: step 60, a `str_replace` in
`xarray/core/concat.py`. Step 61 runs `python -m pytest xarray/tests/test_concat.py -v`: the file of the broken test,
so it surely ran. The output lists `test_concat_not_all_indexes FAILED` and ends `4 failed, 77 passed`. The agent
then ran two scripts of its own and submitted. (In the sheet this output would be cut at 1,500 characters, before that line.) Label: *ran a broken test and saw it fail*.

**B. tested, none of the broken tests.** `pydata__xarray-6992`, mini-swe-agent with gpt-oss-120b. Broken tests:
`TestDataset::test_properties` and `TestDataset::test_setitem_using_list` in `xarray/tests/test_dataset.py`. Last
edit: step 6, a `sed -i` on `xarray/core/dataset.py`. Step 8 runs `pytest -q xarray/tests/test_dataset.py::test_repr`
(another name) and step 9 `pytest -q xarray/tests/test_dataset.py -k repr` (output: `4 passed, 369 deselected`):
neither broken name contains "repr", so neither ran. Step 10 is the submission. Label: *tested, none of the broken tests*.

**C. no test after the last edit.** `pytest-dev__pytest-11178`, SWE-agent with GPT-4o. Broken tests: nine in
`testing/python/approx.py`. Last edit: step 11, an `edit` of `src/_pytest/python_api.py`. Step 12 runs
`python reproduce.py` (a script the agent wrote), step 13 `rm reproduce.py`, step 14 `submit`. No repository test
ran. Label: *no test after the last edit*.
