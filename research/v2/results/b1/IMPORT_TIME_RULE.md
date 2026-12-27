# Import-time rule: which changes touch import-time code

Written 2026-12-09, at the user's request, before any pair was classified. The split it defines is computed by
`research/v2/import_split.py`, and its results are in `IMPORT_TIME_SPLIT.md` and `import_time_split.json`. The analysis
is read-only: it reads existing B1, B1b and B3 rows, the repositories' objects and the stored maps and miss records. It
runs no tool and no test, and it does not change src/. If this rule changes after the first results, the change goes in
a new commit with its reason.

## 1. Which files are compared

Only **non-test source files of the package** are compared: `.py` files under the package directory that
`dc_engine.impact._is_test_path` does not call a test path. That is the same filter b1.py uses to choose its pairs and
B1b uses to cut test files from a fix. A rename counts as a deletion plus an addition (`--no-renames`). Other files
(tests, docs, configuration, scripts outside the package) are not compared.

| Benchmark | The change | Old side | New side | Package directory |
|---|---|---|---|---|
| B1 (scenarios S and F) | the commit pair P..C | P | C | the project's `pkg` (pipeline.py) |
| B1b (scenario R) | the reversed reference fix: `b1b.source_part(patch)`, undone | base commit + the fix | base commit | `swe_eval.LAYOUT` |
| B3 (scenario A), if the rows allow | the agent patch as B3 applies it: the reference test files dropped (`swe_eval.without_files`), SWE-bench's install-step edits removed (`swe_install_edits.strip`), applied forward | base commit | base commit + the patch | `swe_eval.LAYOUT` |

Scenarios S and F of a B1 pair differ only in test files, so a pair has one class for both. They differ in their
failing tests and in the tools' results, which is why both are reported.

The old and new sides of each file are read from the repository's objects (`git show`, with no lazy fetch). Where a side
needs a patch applied, the patch is applied with `git apply` in a temporary folder that is not a repository. Nothing is
written to any clone.

## 2. Syntax trees, not line numbers

Both sides of each file are parsed with Python 3.12's `ast` and compared as trees (`ast.dump` without position
attributes). So:
- **Formatting-only edits are ignored**: whitespace, line breaks, parentheses, quotes, and comments (comments are not in
  the tree).
- **Docstring-only edits are ignored**: the docstring of a module, class or function is removed before the comparison
  (the first statement of the body, when it is a string literal).

These are the edits ValueRTS ignores as well. A pair whose compared files differ only in this way is classed
**docstring/formatting only**.

## 3. What runs at import

The **import-time part** of a module consists of:
- every module-level statement: assignments, imports, calls, `if` / `try` / `with` / `for` blocks and their headers,
  `def` and `class` statements;
- every statement of a class body outside its methods (class attributes, nested classes, imports);
- for every `def` outside a function body: its decorators, its name, its arguments with their annotations and default
  values, and its return annotation (the signature line);
- for every `class`: its decorators, name, bases and keywords.

A function's **body** is not part of it, wherever the `def` is: at module level, in a class, or inside a module-level
`if` or `try`. A lambda or comprehension that is part of an import-time statement belongs to that statement, because the
statement itself runs at import.

A file **touches import-time code** when its import-time part differs between the two sides, with every function body
replaced by a placeholder. This includes:
- an added file (all its module-level names are new);
- a deleted file (all its names are removed);
- an added or removed `def` or `class` (a new or removed signature line).

A file has a **function-body change** when a `def` present on both sides has a different body, docstring removed. A
`def` is matched by its qualified name and its position among the defs of the same name in its scope (`@property` /
`@x.setter` pairs). The body of a def that exists on one side only counts as an added or removed name, not as a body
change.

## 4. Class of a change

Every compared file of the change is checked, and the change gets one class:

| Class | When | Group |
|---|---|---|
| import-time only | some file touches import-time code; no function body changes | **yes** |
| both | some file touches import-time code and some function body changes | **yes** |
| function body only | function bodies change; nothing import-time changes | no |
| docstring/formatting only | the compared files differ only in docstrings, comments or formatting | no |
| no package source file | the change has no non-test `.py` file in the package | no |
| undecided | a compared file does not parse on one side | in neither group (listed) |

A change with both kinds **counts as touching import-time code**.

## 5. Kinds of import-time change

The kinds split the "yes" group. A change can have several kinds, so it is counted once in each kind it has. Statements
are matched within their scope (the module, or a class by qualified name):
- defs and classes by name and position among the same names;
- imports as a multiset;
- other statements by the names they bind.

Statements inside a module- or class-level `if`, `try`, `with`, `for` or `while` block count as statements of that
scope, and the block's own header (its condition, exception types and so on) counts as a statement of that scope.

| Kind | What differs |
|---|---|
| module-level table or constant | a module-level statement other than import, def or class: an assignment, augmented or annotated assignment, call, or block header. The statement binds the same names on both sides (or none). |
| class attribute | the same, inside a class body |
| decorator or default | the decorators of a def or class, or a def's default values (def or class on both sides) |
| signature | a def's argument names, kinds or annotations, or its return annotation (defaults excluded; def on both sides) |
| import | a module- or class-level import statement |
| removed or added name | a def, class or assigned name that one side binds at module or class level and the other does not (a rename counts as a removal plus an addition), and every name of an added or deleted file |
| other | any other import-time difference, such as a class's bases or keywords |

## 6. Which change breaks a missed test

This section covers testmon, NameRTS and EkstaP, in B1 (S and F) and B1b. A missed failing test is one in the tool's
`missed_visible` (the visible rule; where a row has no `missed_visible` yet, `missed`, and the report says so). Each one
is put in one of three causes, decided in this order:

1. **Removed or renamed name.** The kept failure message names a name that this change removes or renames: `cannot
   import name 'X'`, `has no attribute 'X'`, `name 'X' is not defined`, or `unexpected keyword argument 'X'` when the
   change removes argument X.
2. **Change class.**
   - import-time only: **import-time change**. If every import-time difference is of kind "removed or added name" and
     some name is removed, it is a **removed or renamed name** instead.
   - function body only: **function-body change**.
3. **Both kinds.** Decided from the test's record and the failure message:
   - the record is the test's entry in the map stored at P (B1b: at the fixed commit), with its fixtures;
   - the failure message is the one kept in the miss records (`<PROVISO_WORK>/*/misscause/*.json`, MISS_CAUSES.md; no
     test is rerun).

   The test's record and its message decide it as follows:

   | The test's record and message | Cause |
   |---|---|
   | The test ran none of the functions whose body changed (matched by file and def or first decorator line at P), or the message is a collection or import error of the test file | import-time change (or removed or renamed name, by rule 1 or by the kinds as in rule 2) |
   | The test ran a changed function, and the message's traceback has a frame in one of the changed functions, with no import-time name in it | function-body change |
   | Neither, or no record or message kept | **undecided** (marked) |

4. A missed test in a change of class "docstring/formatting only", "no package source file" or "undecided" is **not
   explained by the compared source files** (listed).

## 7. Scoring and the common set

- Misses are scored by the **visible rule** (SCORING_VISIBLE.md).
- ValueRTS is scored at **v2.5.1** wherever a v2.5.1 result exists, as COMMON_SET.md does:
  - the v2.5.1 redo, when its failing tests are the same;
  - else the row's own entry, when the row was written by v2.5.1;
  - elsewhere the stored row's version, named in the report.
- Every other tool uses its stored rows.

Rows are counted as each benchmark's report counts them:

| Benchmark | Rows counted |
|---|---|
| B1 | every ok pair whose scenario did not time out |
| B1b | instances kept by the inclusion rule, with scenario R |
| B3 | reproduced cases of included instances, from each row's `b3` summary |

**Tables** are computed on the common set: the entries where every one of the six tools ran (no `error`, no
`did_not_run`). The report says how many entries that is, out of how many. The **share of test time** is the row's
`time_share`, the selected tests' time over the full suite's time (B3: `pct_time`). Its median is taken over the entries
in each group.

## 8. Checks

1. **A reader's sheet.** 20 changes drawn at random with seed 20261212 from all classified B1 pairs and B1b instances,
   each with a diff excerpt of the compared files and its class (`IMPORT_TIME_SAMPLE.csv`).
2. **ValueRTS's snapshot.** The changes whose ValueRTS entry (as scored above) reports a changed import-time value
   (`import_state_changed` > 0), counted against the changes this rule calls import-time.
