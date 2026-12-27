# Precise readers: safety

_Exploratory, decided after results were seen (PLAN.md section 10)._

Scenarios traced: 1884; left out (not reproduced): 8 (0.42%).

## Complete cases (counted breaking cases)

| Bench | Scenario | Breaking cases traced | Complete: v2.6.0 default | main | strict | line-level estimate | (original rule: default / main / strict / line) |
|---|---|---|---|---|---|---|---|
| B1 | F | 18 | 18 | 18 | 18 | 18 | 18 / 18 / 18 / 18 |
| B1 | S | 116 | 113 | 113 | 113 | 113 | 113 / 113 / 113 / 113 |
| B1b | R | 175 | 175 | 175 | 175 | 175 | 175 / 175 / 175 / 175 |
| B3 | A | 321 | 297 | 297 | 296 | 295 | 294 / 294 / 293 / 292 |

## Failing tests the variants drop (selected by v2.6.0 default)

**main**: 0


**strict**: 6

- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_domain_cpp.py::test_domain_cpp_build_backslash_ok_true`
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_domain_cpp.py::test_domain_cpp_build_field_role`
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_domain_cpp.py::test_domain_cpp_build_misuse_of_roles`
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_domain_cpp.py::test_domain_cpp_build_semicolon`
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_domain_cpp.py::test_domain_cpp_build_warn_template_param_qualified_name`
- B3 sphinx-doc__sphinx sphinx-doc__ A: `tests/test_domain_cpp.py::test_domain_cpp_build_with_add_function_parentheses_is_True`

