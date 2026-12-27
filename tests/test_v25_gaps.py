"""(v2.5) Two gaps found in B1b (results/b1b/MISS_DIAGNOSIS.md on the evaluation branch):
- xarray-4758: a test file fails as a whole because a test module it imports imports a name the change removed;
- xarray-4911: a test compares a docstring that the package builds at import from a changed module-level value."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))

from dc_engine import impact as I  # noqa: E402
from dc_engine import importstate as S  # noqa: E402


def _git(cwd, *a):
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=cwd, check=True, capture_output=True)


def _write(root, path, text):
    os.makedirs(os.path.dirname(os.path.join(root, path)), exist_ok=True)
    open(os.path.join(root, path), "w").write(text)


class ImportedTestModules(unittest.TestCase):
    MOD = ("class Second:\n    pass\n\n\nclass Micro:\n    pass\n\n\ndef rng():\n    return [Second]\n\n\n"
           "def other():\n    return 1\n")

    def repo(self, importer: str, helper_path: str = "tests/test_offsets.py"):
        root = tempfile.mkdtemp(prefix="gap-a-")
        self.addCleanup(shutil.rmtree, root, True)
        _write(root, "pkg/__init__.py", "")
        _write(root, "pkg/mod.py", self.MOD)
        _write(root, "tests/__init__.py", "")
        _write(root, helper_path, "from pkg.mod import Micro, Second\n\nCALENDARS = ['a']\n\n\n"
                                  "def test_offsets():\n    assert Second\n")
        _write(root, "tests/test_missing.py", importer + "\n\ndef test_fill():\n    assert CALENDARS\n")
        _write(root, "tests/test_unrelated.py", "def test_plain():\n    assert True\n")
        _git(root, "init", "-q")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", "base")
        cov = {"tests/test_missing.py::test_fill": {"funcs": [["pkg/mod.py", 13]]},
               "tests/test_unrelated.py::test_plain": {"funcs": [["pkg/mod.py", 13]]}}
        if helper_path.startswith("tests/test_"):
            cov[helper_path + "::test_offsets"] = {"funcs": [["pkg/mod.py", 13]]}
        # the change removes the class Micro, which only the helper module imports
        _write(root, "pkg/mod.py", self.MOD.replace("class Micro:\n    pass\n\n\n", ""))
        return root, cov

    def check(self, importer, helper_path="tests/test_offsets.py"):
        root, cov = self.repo(importer, helper_path)
        sel, _ = I.selection(root, cov, sys.executable)
        sel = set(cov) if sel is None else set(sel)
        self.assertIn("tests/test_missing.py::test_fill", sel)
        self.assertNotIn("tests/test_unrelated.py::test_plain", sel)
        os.environ["PROVISO_OFF"] = "testimports"
        try:
            off, _ = I.selection(root, cov, sys.executable)
        finally:
            del os.environ["PROVISO_OFF"]
        self.assertNotIn("tests/test_missing.py::test_fill", set(cov) if off is None else set(off))

    def test_absolute_import_of_another_test_module(self):
        self.check("from tests.test_offsets import CALENDARS")

    def test_relative_import_of_another_test_module(self):
        self.check("from .test_offsets import CALENDARS")

    def test_import_of_a_test_helper(self):
        self.check("from tests.helpers import CALENDARS", helper_path="tests/helpers.py")

    def test_name_the_helper_defines_itself_is_not_a_read_of_the_package(self):
        # datasette: tests/fixtures.py has its own `def cli`; a change to the package's `cli` value selected every
        # test file that imports fixtures.py
        root, cov = self.repo("from tests.helpers import CALENDARS", helper_path="tests/helpers.py")
        _write(root, "pkg/mod.py", self.MOD + "\nRATE = 1\n")
        _write(root, "tests/helpers.py", "CALENDARS = ['a']\n\n\ndef RATE():\n    return 0\n\n\nx = RATE()\n")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", "rate")
        _write(root, "pkg/mod.py", self.MOD + "\nRATE = 2\n")
        sel, _ = I.selection(root, cov, sys.executable)
        self.assertNotIn("tests/test_missing.py::test_fill", set(cov) if sel is None else set(sel))
        os.environ["PROVISO_OFF"] = "helpernames"
        try:
            off, _ = I.selection(root, cov, sys.executable)
        finally:
            del os.environ["PROVISO_OFF"]
        self.assertIn("tests/test_missing.py::test_fill", set(cov) if off is None else set(off))

    def test_name_the_helper_imports_and_also_uses_still_counts(self):
        root, cov = self.repo("from tests.helpers import CALENDARS", helper_path="tests/helpers.py")
        _write(root, "pkg/mod.py", self.MOD + "\nRATE = 1\n")
        _write(root, "tests/helpers.py", "from pkg.mod import RATE\n\nCALENDARS = ['a'] * RATE\n")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", "rate")
        _write(root, "pkg/mod.py", self.MOD + "\nRATE = 2\n")
        sel, _ = I.selection(root, cov, sys.executable)
        self.assertIn("tests/test_missing.py::test_fill", set(cov) if sel is None else set(sel))

    def test_conftest_above_the_test_file(self):
        root, cov = self.repo("CALENDARS = ['a']")
        _write(root, "tests/conftest.py", "from pkg.mod import Micro\n")
        _git(root, "add", "tests/conftest.py")
        _git(root, "commit", "-qm", "conftest", "--", "tests/conftest.py")
        sel, _ = I.selection(root, cov, sys.executable)
        sel = set(cov) if sel is None else set(sel)
        self.assertIn("tests/test_missing.py::test_fill", sel)
        self.assertIn("tests/test_unrelated.py::test_plain", sel)


CORE = '''TEMPLATE = "Sum over {dim}. Old wording."


def make(name):
    def method(self):
        return name
    method.__doc__ = TEMPLATE.format(dim=name)
    return method


class Array:
    """Static class docstring."""
    total = make("x")

    def plain(self):
        """Static docstring."""
        return 1


class Built:
    pass


Built.__doc__ = "Built from: " + TEMPLATE

import dataclasses


@dataclasses.dataclass
class Param:
    name: str
    convert: object = lambda x: x


def hook(x):
    return x


def described():
    pass


described.__doc__ = f"Uses {hook!r} and {TEMPLATE}"
'''


class ComputedDocstrings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = tempfile.mkdtemp(prefix="gap-b-")
        _write(cls.root, "pkg/__init__.py", "")
        _write(cls.root, "pkg/core.py", CORE)
        _git(cls.root, "init", "-q")
        _git(cls.root, "add", "-A")
        _git(cls.root, "commit", "-qm", "base")
        cls.files = ["pkg/__init__.py", "pkg/core.py"]
        cls.base = S.base_snapshot(cls.root, cls.files, sys.executable, os.path.join(cls.root, "base.json"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root, True)

    def changed(self, old, new, off=False):
        self.assertIn(old, CORE)
        p = os.path.join(self.root, "pkg", "core.py")
        open(p, "w").write(CORE.replace(old, new))
        self.addCleanup(lambda: open(p, "w").write(CORE))
        if off:
            os.environ["PROVISO_OFF"] = "dyndoc"
        try:
            cur = S.snapshot(self.root, self.files, sys.executable)
        finally:
            os.environ.pop("PROVISO_OFF", None)
        return set(S.diff(self.base, cur)["changed"])

    def test_docstring_built_from_a_changed_value_is_reported(self):
        got = self.changed("Old wording.", "New wording.")
        self.assertIn("pkg.core:TEMPLATE", got)
        self.assertIn("pkg.core:Array.total.__doc__", got)   # the docstring, under a key of its own
        self.assertNotIn("pkg.core:Array.total", got)        # the method itself did not change
        self.assertIn("pkg.core:Built.__doc__", got)

    def test_docstrings_written_in_the_source_are_not_compared(self):
        got = self.changed('"""Static docstring."""', '"""Static docstring, reworded."""')
        self.assertNotIn("pkg.core:Array.plain", got)
        got = self.changed('"""Static class docstring."""', '"""Static class docstring, reworded."""')
        self.assertEqual({k for k in got if k.endswith("__doc__")}, set())

    def test_no_change_reports_nothing(self):
        self.assertEqual(self.changed("return 1", "return 1  # same"), set())

    def test_dataclass_signature_docstring_is_not_a_computed_docstring(self):
        # pvlib: `ParameterMap(..., conversion: callable = <function <lambda> at 0x...>)` differed on every import
        self.assertNotIn("pkg.core:Param.__doc__", self.base["state"])

    def test_address_inside_a_computed_docstring_is_not_a_change(self):
        self.assertIn("pkg.core:described.__doc__", self.base["state"])
        for pad in (0, 5003, 30011):
            cur = S.snapshot(self.root, self.files, sys.executable, heap_pad=pad)
            self.assertEqual(S.diff(self.base, cur)["changed"], [], pad)


class DocReaders(unittest.TestCase):
    """Selection for xarray-4911's shape: a test reads a computed docstring and runs none of the class's code."""

    def repo(self):
        root = tempfile.mkdtemp(prefix="gap-b2-")
        self.addCleanup(shutil.rmtree, root, True)
        _write(root, "pkg/__init__.py", "")
        _write(root, "pkg/core.py", CORE + "\n\nclass Settings:\n    TIMEOUT = 5\n\n\ndef other():\n    return 1\n")
        _write(root, "tests/test_docs.py", "from pkg.core import Array\n\n\ndef test_docs():\n"
                                           "    assert Array.total.__doc__ == 'Sum over x. Old wording.'\n")
        _write(root, "tests/test_const.py", "from pkg.core import Settings\n\n\ndef test_timeout():\n"
                                            "    assert Settings.TIMEOUT == 5\n")
        _write(root, "tests/test_use.py", "from pkg.core import Array\n\n\ndef test_use():\n"
                                          "    assert Array().total() == 'x'\n")
        _git(root, "init", "-q")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", "base")
        n = len((CORE + "\n\nclass Settings:\n    TIMEOUT = 5\n\n\n").splitlines()) + 1
        cov = {"tests/test_docs.py::test_docs": {"funcs": [["pkg/core.py", n]], "classes": []},
               "tests/test_const.py::test_timeout": {"funcs": [["pkg/core.py", n]], "classes": []},
               "tests/test_use.py::test_use": {"funcs": [["pkg/core.py", 5]], "classes": ["pkg/core.py:Array"]}}
        return root, cov

    def sel(self, root, cov, off=""):
        if off:
            os.environ["PROVISO_OFF"] = off
        try:
            sel, why = I.selection(root, cov, sys.executable)
        finally:
            os.environ.pop("PROVISO_OFF", None)
        self.assertIsNotNone(sel, why)
        return set(sel)

    def test_changed_computed_docstring_selects_the_test_that_reads_docstrings(self):
        root, cov = self.repo()
        p = os.path.join(root, "pkg", "core.py")
        src = open(p).read()
        open(p, "w").write(src.replace("Old wording.", "New wording."))
        got = self.sel(root, cov)
        self.assertIn("tests/test_docs.py::test_docs", got)
        self.assertNotIn("tests/test_const.py::test_timeout", got)
        self.assertNotIn("tests/test_use.py::test_use", got)   # runs the method, never reads its docstring
        root, cov = self.repo()   # the base snapshot is cached per repository: a fresh one for the switched-off run
        p = os.path.join(root, "pkg", "core.py")
        src = open(p).read()
        open(p, "w").write(src.replace("Old wording.", "New wording."))
        self.assertNotIn("tests/test_docs.py::test_docs", self.sel(root, cov, "dyndoc"))

    def test_class_attribute_read_by_test_code_alone(self):
        root, cov = self.repo()
        p = os.path.join(root, "pkg", "core.py")
        src = open(p).read()
        open(p, "w").write(src.replace("TIMEOUT = 5", "TIMEOUT = 6"))
        got = self.sel(root, cov)
        self.assertIn("tests/test_const.py::test_timeout", got)
        self.assertNotIn("tests/test_docs.py::test_docs", got)
        self.assertNotIn("tests/test_const.py::test_timeout", self.sel(root, cov, "clsnames"))


if __name__ == "__main__":
    unittest.main()
