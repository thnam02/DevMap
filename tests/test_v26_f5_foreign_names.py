"""(v2.6, F5) Test-side name matching (v2.5's testimports) compares names only: a test-side file that takes a name
from a library (`from decimal import Decimal as RATE`) counted as reading the package's value of the same name
(datasette's `cli` collision is the case of this kind seen in the results; v2.5.1's helpernames covered a helper's
own definitions). With F5 a name is resolved to the module it is imported from before matching: a name surely
taken from outside the package does not match; when unsure (the package itself, a star import, a name also reached
another way) the match is today's."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))

from dc_engine import impact as I  # noqa: E402

MOD = "def other():\n    return 1\n\n\nRATE = 1\n"


def _git(cwd, *a):
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=cwd, check=True, capture_output=True)


def _write(root, path, text):
    os.makedirs(os.path.dirname(os.path.join(root, path)), exist_ok=True)
    open(os.path.join(root, path), "w").write(text)


class ForeignNamesDoNotMatch(unittest.TestCase):
    def repo(self, helper: str, test_head: str = "from tests.helpers import CALENDARS"):
        root = tempfile.mkdtemp(prefix="f5-")
        self.addCleanup(shutil.rmtree, root, True)
        _write(root, "pkg/__init__.py", "")
        _write(root, "pkg/mod.py", MOD)
        _write(root, "tests/__init__.py", "")
        _write(root, "tests/helpers.py", helper)
        _write(root, "tests/test_missing.py", test_head + "\n\n\ndef test_fill():\n    assert CALENDARS\n")
        _write(root, "tests/test_unrelated.py", "def test_plain():\n    assert True\n")
        _git(root, "init", "-q")
        _git(root, "add", "-A")
        _git(root, "commit", "-qm", "base")
        cov = {"tests/test_missing.py::test_fill": {"funcs": [["pkg/mod.py", 1]]},
               "tests/test_unrelated.py::test_plain": {"funcs": [["pkg/mod.py", 1]]}}
        _write(root, "pkg/mod.py", MOD.replace("RATE = 1", "RATE = 2"))   # an import-time value changes
        return root, cov

    def selected(self, root, cov, fixes):
        with mock.patch.dict(os.environ, {"PROVISO_FIX": fixes}):
            sel, _ = I.selection(root, cov, sys.executable)
        return set(cov) if sel is None else set(sel)

    def test_helper_name_from_a_library_matches_only_without_f5(self):
        root, cov = self.repo("from decimal import Decimal as RATE\n\nCALENDARS = ['a']\nx = RATE('1')\n")
        self.assertIn("tests/test_missing.py::test_fill", self.selected(root, cov, ""))   # v2.5.1
        self.assertNotIn("tests/test_missing.py::test_fill", self.selected(root, cov, "F5"))

    def test_test_file_name_from_a_library_matches_only_without_f5(self):
        root, cov = self.repo("CALENDARS = ['a']\n",
                              "from decimal import Decimal as RATE\nfrom tests.helpers import CALENDARS\nx = RATE('1')")
        self.assertIn("tests/test_missing.py::test_fill", self.selected(root, cov, ""))
        self.assertNotIn("tests/test_missing.py::test_fill", self.selected(root, cov, "F5"))

    def test_name_from_the_package_still_matches_with_f5(self):
        root, cov = self.repo("from pkg.mod import RATE\n\nCALENDARS = ['a'] * RATE\n")
        self.assertIn("tests/test_missing.py::test_fill", self.selected(root, cov, "F5"))

    def test_star_import_is_unsure_and_still_matches_with_f5(self):
        root, cov = self.repo("from decimal import Decimal as RATE\nfrom os.path import *\n\nCALENDARS = ['a']\n"
                              "x = RATE('1')\n")
        self.assertIn("tests/test_missing.py::test_fill", self.selected(root, cov, "F5"))


if __name__ == "__main__":
    unittest.main()
