This is an estimate that borrows testmon's line data; it is not a ValueRTS result (PLAN.md 10b). Exploratory, decided after results were seen (PLAN.md section 10).

# Line-level estimate: safety

_Exploratory, decided after results were seen (PLAN.md section 10)._

Scenarios traced: 1884; left out (not reproduced): 8 (0.42%).

## Complete cases

| Bench | Scenario | Breaking cases traced | Complete: v2.6.0 default | main | strict | line-level estimate | (original rule: default / main / strict / line) |
|---|---|---|---|---|---|---|---|
| B1 | F | 18 | 18 | 18 | 18 | 18 | 18 / 18 / 18 / 18 |
| B1 | S | 116 | 113 | 113 | 113 | 113 | 113 / 113 / 113 / 113 |
| B1b | R | 175 | 175 | 175 | 175 | 175 | 175 / 175 / 175 / 175 |
| B3 | A | 321 | 297 | 297 | 296 | 295 | 294 / 294 / 293 / 292 |

## Failing tests the estimate drops: 17

- B3 pylint-dev__pylint pylint-dev__ A: `tests/lint/unittest_lint.py::test_multiprocessing[2]` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_build_latex.py::test_writer` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_build_manpage.py::test_all` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_build_texinfo.py::test_texinfo` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_environment_toctree.py::test_glob` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_build_manpage.py::test_all` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_build_texinfo.py::test_texinfo` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_environment.py::test_images` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_ext_coverage.py::test_build` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_build_manpage.py::test_all` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_build_texinfo.py::test_texinfo` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_environment.py::test_images` (testmon missed it too)
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_ext_coverage.py::test_build` (testmon missed it too)
- B3 sympy__sympy sympy__sympy A: `sympy/geometry/tests/test_curve.py::test_length` (testmon missed it too)
- B3 sympy__sympy sympy__sympy A: `sympy/integrals/tests/test_risch.py::test_integrate_hyperexponential` (testmon missed it too)
- B3 sympy__sympy sympy__sympy A: `sympy/physics/vector/tests/test_functions.py::test_get_motion_methods` (testmon missed it too)
- B3 sympy__sympy sympy__sympy A: `sympy/series/tests/test_fourier.py::test_FourierSeries` (testmon missed it too)

