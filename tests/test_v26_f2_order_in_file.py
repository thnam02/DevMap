"""(v2.6, F2) Order in file. A test can reuse a result that an earlier test of its file computed (sympy caches
results and clears the cache once per test file), so its recording does not show the function that made the result
and a change to that function did not select it. The recorder runs each test file in an interpreter of its own and the
map keeps that run's order: with F2, after the first test of a file whose record holds a changed function, the later
tests of that file are selected too. Earlier tests of the file and other files are not."""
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

MOD = '''_CACHE = {}


def compute(x):
    return x * 2


def cached(x):
    if x not in _CACHE:
        _CACHE[x] = compute(x)
    return _CACHE[x]
'''


def _git(cwd, *a):
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=cwd, check=True, capture_output=True)


def _write(root, path, text):
    os.makedirs(os.path.dirname(os.path.join(root, path)), exist_ok=True)
    open(os.path.join(root, path), "w").write(text)


class OrderInFile(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="f2-")
        self.addCleanup(shutil.rmtree, self.root, True)
        _write(self.root, "pkg/__init__.py", "")
        _write(self.root, "pkg/mod.py", MOD)
        test = "from pkg.mod import cached\n\n\n" + "".join(f"def test_{i}():\n    assert cached(1) == 2\n\n\n"
                                                          for i in range(4))
        _write(self.root, "tests/test_a.py", test)
        _write(self.root, "tests/test_b.py", "from pkg.mod import cached\n\n\ndef test_x():\n    assert cached(1)\n")
        _git(self.root, "init", "-q")
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-qm", "base")
        compute, cached = ["pkg/mod.py", 4], ["pkg/mod.py", 8]
        # recording order within tests/test_a.py: test_0 ran neither (say it was skipped by a marker), test_1 computed
        # the value, test_2 and test_3 took it from the cache; tests/test_b.py ran in its own interpreter
        self.cov = {"tests/test_a.py::test_0": {"funcs": []},
                    "tests/test_a.py::test_1": {"funcs": [cached, compute]},
                    "tests/test_a.py::test_2": {"funcs": [cached]},
                    "tests/test_a.py::test_3": {"funcs": [cached]},
                    "tests/test_b.py::test_x": {"funcs": [cached]}}
        _write(self.root, "pkg/mod.py", MOD.replace("x * 2", "x * 3"))

    def selected(self, fixes):
        with mock.patch.dict(os.environ, {"PROVISO_FIX": fixes}):
            sel, _ = I.selection(self.root, self.cov, sys.executable)
        return set(self.cov) if sel is None else set(sel)

    def test_without_f2_only_the_recorded_caller(self):
        self.assertEqual(self.selected(""), {"tests/test_a.py::test_1"})   # v2.5.1

    def test_with_f2_the_later_tests_of_the_file(self):
        self.assertEqual(self.selected("F2"),
                         {"tests/test_a.py::test_1", "tests/test_a.py::test_2", "tests/test_a.py::test_3"})


if __name__ == "__main__":
    unittest.main()
