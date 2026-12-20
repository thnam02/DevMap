# Novelty check for the redesign (20 Dec 2026)

Neither addition in the redesign is a new idea taken alone. Detecting which test depends on state written by an earlier test was done for Java in 2015, and reading the names a function uses from its byte-code is what NameRTS already does for Python. What I did not find in any paper is the use we make of them: extending a test selection through recorded state dependencies, so that a change reaches the later tests that reuse a result instead of recomputing it.

## Old version and new version

| | v2.6.0 | Redesign |
|---|---|---|
| Functions a test runs | Recorded | Same |
| Values created at import | Compared between versions | Same |
| Who reads a changed value | Name index over the code | Names loaded by the functions the test ran |
| State left by an earlier test | Optional rule: every later test of the file | Recorded writes and reads, selection follows them |
| Files | Reads recorded | Reads and writes recorded |
| New ideas | Comparing import-time values | None that is new alone; one new combination |

## Shared state between tests

The detection is prior work. ElectricTest instruments Java byte-code and walks the heap after each test, marks a later test as dependent when it reads a value an earlier test wrote, and treats two tests that touch the same file as dependent ([Bell 2015](https://doi.org/10.1145/2786805.2786823)). Its stated purpose includes safe test selection, but the paper builds parallel schedules only and leaves a selection study to future work; it reports about a 20-fold slowdown on ten large suites. PolDet compares shared heap and file-system state before and after a test to find polluters ([Gyori 2015](https://doi.org/10.1145/2771783.2771793)) (not read in full), and PRADET refines read-after-write candidates by running them ([Gambi 2018](https://doi.org/10.1109/icst.2018.00011)) (not read in full). VMVM takes the opposite route and resets static state between tests ([Bell 2014](https://doi.org/10.1145/2568225.2568248)) (not read in full).

The selection literature knows the problem and answers a different question. Test dependence was shown to break the assumptions of selection and prioritization ([Zhang 2014](https://doi.org/10.1145/2610384.2610404)) (not read in full), and dependent-test-aware algorithms reorder or add tests so that known order-dependent tests do not fail spuriously ([Lam 2020](https://doi.org/10.1145/3395363.3397364)) (not read in full). Those failures come from running a subset in a new order. Our cases are the reverse: the selected subset passes, and a failing test is left out because it never ran the changed code in the recording. A per-test variant of static selection was also reported unsafe under test-order dependencies ([Shi 2019](https://doi.org/10.1145/3360613)) (not read in full).

NameRTS is the closest Python work. It observes that an earlier test can initialise a global so that a later test never calls the initialisation code, and its remedy is to run each test file in its own process; where that was not possible (pylint) it missed two test files for this reason ([Wang 2026](https://doi.org/10.1145/3832218)). Isolation per file does nothing for tests inside one file, which is where 20 of our 35 cases are.

For Python the related tools find order-dependent flaky tests by rerunning in other orders ([Wang 2022](https://doi.org/10.1109/icse-companion55297.2022.9793801)) (not read in full), and order dependence is a leading cause of flakiness there ([Gruber 2021](https://doi.org/10.1109/icst49551.2021.00026)) (not read in full). I found no Python tool that records read and write dependencies between tests at run time, and no selection tool in any language that selects through them.

## Value reads from byte-code

This part overlaps with NameRTS almost completely. NameRTS takes the names each code element uses from compiled byte-code, models global and class-level variables as elements of their own, and selects tests that reach a changed variable through name propagation, pruned by functions observed at run time ([Wang 2026](https://doi.org/10.1145/3832218)). The redesign joins the same names with the functions each test was recorded running. That is a different starting point, recorded execution instead of static propagation, and a small difference in technique. It should not be claimed as a contribution.

## What can be claimed

1. A measurement: how often a dynamic selection tool leaves out a failing test because an earlier test's cached result hid the dependency (35 of 322 agent regressions in the development set, before any rule).
2. A mechanism: recorded state dependencies used to extend a selection, on by default, with fewer extra tests than a blanket order rule. This is an application of ElectricTest's and PolDet's detection to a new use, in a new language, and has to be written that way.
3. Unchanged from v2.6.0: comparing import-time values instead of code. This remains the paper's main idea.

Reading lru_cache counters to detect reuse, and matching files written to files read, are implementation details. I found no paper on either and would give them no weight.

## Risk

A reviewer who knows ElectricTest will ask why the cost is acceptable here when it was 20-fold there. The answer has to be a measured overhead on the development projects, which does not exist yet.

## Citation check (added 20 Dec, 01:10)

I listed the papers that cite ElectricTest (all 88 in OpenAlex), the dependent-test-aware paper (all 55) and PolDet (the 100 most cited and the 100 newest), 172 distinct papers. By title, 28 concern selection, regression testing or Python, and none describes selecting tests through recorded state dependencies. The nearest by title selects integration tests from dependencies between test cases ([Tahvili 2016](https://doi.org/10.1109/icstw.2016.14)) (not read in full); as far as I know its dependencies are functional ones between test cases, not state read and written at run time. Titles only were screened, so a paper that does this without saying so in its title would be missed.

Coverage: The two papers the conclusions rest on (Bell 2015 and Wang 2026) came to me as an automatic summary of their full text, not the text itself, so check an exact number against the paper before you reuse it. The search was a web search only: no scholarly index was searched and I did not walk the citations of ElectricTest or PolDet, where a later paper that selects tests through state dependencies would most likely appear. Preprints from the last few weeks may be missing; I can search arXiv directly if you need them.
