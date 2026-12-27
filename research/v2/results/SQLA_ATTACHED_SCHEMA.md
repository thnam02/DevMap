# sqlalchemy: tests that use the attached SQLite test schema (2026-12-24)

This is the list the B1C_PREREG.md rule of 23 Dec asks for ("defined from the test source by the schema they use, not
by observed failure; listed once, with the script that lists them").
Script: `sqla_schema_tests.py` (448881cd). List: `results/b1c/sqlalchemy_attached_schema.json` (79c2ad34).
Source read at 5961e52c (the parent of B1c rank 31). File:line references below are at that commit.
Stored data and source only. No test was run.

## Mechanism, from the source
- `lib/sqlalchemy/dialects/sqlite/provision.py:103-124`: every connection of every SQLite engine runs
  `ATTACH DATABASE "<driver>_test_schema.db" AS test_schema`. With no follower ident (no xdist) the path is
  `pysqlite_test_schema.db`, relative to the cwd (lines 107-110). Lines 126-137 remove the file on `engine_disposed`.
  Only `test_schema` is attached. `test_schema_2` is not attached on SQLite.
- `lib/sqlalchemy/testing/config.py:337-338`: `config.test_schema = "test_schema"`, `config.test_schema_2 = "test_schema_2"`.
- `test/requirements.py:678-682`: `schemas` is `exclusions.open()`, so schema tests run on SQLite.
  `lib/sqlalchemy/testing/requirements.py:613-617` ("must ... have one named 'test_schema'"). `:778-779`:
  `schema_reflection` returns `self.schemas`.
- Collection: `lib/sqlalchemy/testing/plugin/plugin_base.py:527-542` (`want_class`: TestBase subclasses whose name does
  not start with "_"; `want_method`: names starting with `test_`). `plugin/pytestplugin.py:341-364`: module-level
  functions are not collected.
- `test/dialect/test_suite.py` is `from sqlalchemy.testing.suite import *`, and `lib/sqlalchemy/testing/suite/__init__.py`
  star-imports the suite modules. So suite classes are collected as `test/dialect/test_suite.py::<Class>_sqlite+pysqlite_...`.

## Definition
A collected test is in the set when the source that runs for it references the test schema. A reference is one of:
- **(A)** an attribute or name `test_schema` / `test_schema_2` (for example `config.test_schema`, `testing.config.test_schema`);
- **(S)** a string constant, not a docstring, that contains the word `test_schema` or `test_schema_2` (for example
  `schema="test_schema"` in AttachedDBTest.define_tables, `test/dialect/sqlite/test_dialect.py:532-546`);
- **(R)** the requirement `schemas` or `schema_reflection`, as a decorator, an entry of `testing.combinations`, or a
  `__requires__` entry (for example SchemaTranslateTest `__requires__ = ("schemas",)`, `test/engine/test_execute.py:1155`).

"The source that runs for it" means:
- the test function, with its decorators and body;
- the fixtures named in its arguments, and the methods or functions it calls (`self.X`, `cls.X`, module-level names),
  followed transitively;
- its class's set-up: class decorators, class-level assignments (`__requires__` and others), set-up hooks
  (`define_tables`, `insert_data`, `setup_classes`, `setup_test`, ...) and autouse fixtures.

The class's bases are included, resolved by name. For example, `ComputedReflectionFixtureTest.define_tables`
(`lib/sqlalchemy/testing/fixtures/sql.py:280-287`) creates a table in `config.test_schema`, so every test of
ComputedReflectionTest is in the set.

Excluded are classes whose `__only_on__` (the most-derived one) names no sqlite backend, and tests decorated
`only_on(...)` with no sqlite backend. Those never run on the SQLite runs.

Granularity is `file::Class::test_name`. A pattern covers every parameter variant of a test and matches the class with
or without the generated suffix. The matcher is `in_set(test_id, patterns)` in the script.

## Counts
- At 5961e52c: **168 patterns** (141 match by A+R, 14 by A only, 11 by S only, 2 by R only).
- Parents of the 52 PC B1 sqlalchemy pairs (rows.w0.jsonl): 168 at every one. The union is the same 168.
  The set does not change across these commits.
- Stored PC map 049ed1db162a (base_outcomes.json, 27,648 ids): **980 ids matched**. All 980 passed in that recording.
  By file: test_suite.py 833, test_insert_exec.py 64 (one test, IMVSentinelTest::test_sequence_schema_translate,
  heavily parametrized), test_resultset.py 39, test_reflection.py 14, sqlite/test_dialect.py 10, test_execute.py 10,
  ext/test_automap.py 6, orm/test_session.py 3, mssql/test_compiler.py 1.
- 26 patterns match no id in that map. These are suite classes not collected on SQLite: HasSequenceTest, SequenceTest,
  IdentityReflectionTest, (Future)WeCanSetDefaultSchemaWEventsTest.

## Check against the observed tests (not part of the definition)
- The 12 (AttachedDBTest: 8; SchemaTranslateTest test_schema_translate_map_keys_change_*: 4): **12 of 12 included**.
- The other observed tests, counted as ids in map 049ed1db162a:
  - AttachedDBTest 10/10
  - SchemaTranslateTest 9/9
  - ComponentReflectionTestExtra test_check_constraint_*[True-...] 14/14
  - (Future)TableDDLTest test_create_table_schema 2/2
  - SchemaTest (engine/test_reflection.py) 7/7
  - SessionSchemaTranslateTest 3/3
  - (Future)TableDDLTest test_drop_table_if_exists and _via_drop **0/4**
  - Total: 45 of 49 ids.
- Why the 4 are missed: their own source has no schema reference (`lib/sqlalchemy/testing/suite/test_ddl.py:166-195`).
  They use `_simple_fixture()` with schema None. A plausible path, **not established**: SQLite resolves an
  unqualified `DROP TABLE [IF EXISTS] test_table` through main, temp and then the attached databases. If
  `test_create_table_schema` (same class, earlier in the file, lines 69-75) left `test_schema.test_table` behind after
  its own failure in the shared file, the unqualified drop reaches the attached file. `has_table` itself queries only
  main and temp (`dialects/sqlite/base.py:3131-3140`). By the rule these 4 are not in the set and fall under the
  existing kind-B/C rules.

## Over-inclusion
- Parameter variants are not resolved. For example, ComponentReflectionTestExtra test_check_constraint_*[False-...]
  is included with the [True-...] variants.
- One compile-only test is included: `test/dialect/mssql/test_compiler.py::CompileTest::test_select_with_nolock_schema`
  (S at lines 103, 107). It compiles SQL and does not touch the attached file.
- Tests that use `test_schema_2` are included, although SQLite attaches only `test_schema`.
- Requirements other than `schemas` are not evaluated. Some listed tests may skip on SQLite.

## Not established
- That every listed test actually writes to the attached file.
- The path that makes the 4 drop_table_if_exists ids fail.
- Bases are resolved by simple name. A name defined in several modules takes all of them.
- Classes generated at runtime outside `_parametrize_cls` naming are not modelled.
