"""(v2.2) Agent behaviour the benchmarks do not exercise: the agent commits its edits (the change is measured from
the commit the map was recorded at, not HEAD), and edits files that are not Python (data the code or tests read:
the full suite runs)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "src"))

from dc_engine import impact as I  # noqa: E402
from dc_engine import record as REC  # noqa: E402


def _double():
    """The selection for an edit of double(). (v2.6, F2) with the order-in-file switch on, test_triple comes after
    test_double in the same file and is selected too."""
    return ["test_double", "test_triple"] if I._fix("F2") else ["test_double"]

CORE = '''import json, os

def limit():
    return json.load(open(os.path.join(os.path.dirname(__file__), "settings.json")))["limit"]

def double(x):
    return 2 * x

def triple(x):
    return 3 * x
'''
TESTS = '''from pkg.core import limit, double, triple
def test_limit():
    assert limit() == 5
def test_double():
    assert double(2) == 4
def test_triple():
    assert triple(2) == 6
'''


class AgentBehaviour(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = tempfile.mkdtemp()
        r = cls.root
        for p, c in {"pkg/__init__.py": "", "pkg/core.py": CORE, "pkg/settings.json": '{"limit": 5}\n',
                     "pkg/templates/page.html": "<p/>\n", "tests/test_core.py": TESTS,
                     "tests/data/expected.yaml": "x: 1\n"}.items():
            os.makedirs(os.path.dirname(os.path.join(r, p)), exist_ok=True)
            open(os.path.join(r, p), "w").write(c)
        cls.git("init", "-q")
        cls.git("add", "-A")
        cls.git("commit", "-qm", "base")
        cls.git("tag", "BASE")
        os.makedirs(os.path.join(r, ".dc-engine"))
        cls.cov = REC.record(r, "pkg", os.path.join(r, ".dc-engine", "covmap.json"), sys.executable, ["tests"], 1, "",
                             ["-p", "no:randomly"], {**os.environ, "PYTHONPATH": r})

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.root, True)

    @classmethod
    def git(cls, *a):
        return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=cls.root, check=True,
                              capture_output=True, text=True).stdout

    def tearDown(self):
        self.git("checkout", "-qf", "BASE")
        self.git("clean", "-qfd", "-e", ".dc-engine")

    def edit(self, path, old, new):
        p = os.path.join(self.root, path)
        text = open(p).read()
        self.assertIn(old, text)
        open(p, "w").write(text.replace(old, new, 1))

    def sel(self):
        sel, why = I.selection(self.root, self.cov, sys.executable)
        return (None if sel is None else sorted(t.rsplit("::", 1)[-1] for t in sel)), why

    def test_map_records_its_commit(self):
        self.assertEqual(self.cov["__base__"]["commit"], self.git("rev-parse", "BASE").strip())

    def test_committed_edit_still_selects(self):
        self.edit("pkg/core.py", "2 * x", "3 * x")
        self.assertEqual(self.sel()[0], _double())
        self.git("commit", "-qam", "agent commit")
        self.assertEqual(self.sel()[0], _double())
        self.edit("pkg/core.py", "def triple(x):\n    return 3 * x", "def triple(x):\n    return 4 * x")  # uncommitted
        self.assertEqual(self.sel()[0], ["test_double", "test_triple"])

    def test_commit_then_revert_selects_nothing(self):
        self.edit("pkg/core.py", "2 * x", "3 * x")
        self.git("commit", "-qam", "c1")
        self.edit("pkg/core.py", "3 * x\n\ndef triple", "2 * x\n\ndef triple")
        self.git("commit", "-qam", "revert")
        self.assertEqual(self.sel()[0], [])

    def test_report_names_committed_edits(self):
        self.edit("pkg/core.py", "2 * x", "3 * x")
        self.git("commit", "-qam", "c1")
        sel, why = I.selection(self.root, self.cov, sys.executable)
        self.assertTrue(any("double" in line for line in I.impact_report(self.root, self.cov, why, sel)))

    def test_map_from_outside_the_history_runs_the_full_suite(self):
        self.git("checkout", "-q", "--orphan", "elsewhere")
        self.edit("pkg/core.py", "2 * x", "5 * x")   # other code: not the same tree under another commit
        self.git("commit", "-qam", "unrelated root")
        sel, why = self.sel()
        self.assertIsNone(sel)
        self.assertIn("not in the current history", why["reason"])

    def test_same_code_under_a_new_commit_is_the_base(self):
        self.git("checkout", "-q", "-b", "amended")
        self.git("commit", "-q", "--amend", "-m", "same code, new commit")
        self.edit("pkg/core.py", "2 * x", "3 * x")
        self.assertEqual(self.sel()[0], _double())
        self.git("checkout", "-qf", "BASE")
        self.git("branch", "-qD", "amended")

    def test_data_files_select_their_readers(self):
        # (v2.3) the recorder notes which test opened which file: a JSON the code reads selects the test that ran it;
        # a template nobody read, tracked in the package, runs the full suite (it may be read in a way not recorded);
        # test data nobody read and a new untracked file select nothing
        cases = (("pkg/settings.json", '{"limit": 6}\n', ["test_limit"]), ("pkg/templates/page.html", "<b/>\n", None),
                 ("tests/data/expected.yaml", "x: 2\n", []), ("pkg/new_table.csv", "a,b\n", []))
        for path, content, want in cases:
            with self.subTest(path):
                open(os.path.join(self.root, path), "w").write(content)
                sel, why = self.sel()
                self.assertEqual(sel, want)
                if want is None:
                    self.assertIn(path, why["reason"])
                self.tearDown()

    def test_committed_data_file_selects_its_readers(self):
        open(os.path.join(self.root, "pkg/settings.json"), "w").write('{"limit": 6}\n')
        self.git("commit", "-qam", "data")
        self.assertEqual(self.sel()[0], ["test_limit"])

    def test_leftovers_and_stubs_are_not_data(self):
        for name in ("pkg/core.py.bak", "pkg/core.pyi", "pkg/__pycache__/core.cpython-313.pyc", "pkg/.notes"):
            os.makedirs(os.path.dirname(os.path.join(self.root, name)), exist_ok=True)
            open(os.path.join(self.root, name), "w").write("x")
        self.assertEqual(self.sel()[0], [])

    def test_data_switch_off_restores_v21(self):
        open(os.path.join(self.root, "pkg/settings.json"), "w").write('{"limit": 6}\n')
        old = os.environ.get("PROVISO_OFF")
        os.environ["PROVISO_OFF"] = "data"
        try:
            self.assertEqual(self.sel()[0], [])
        finally:
            if old is None:
                os.environ.pop("PROVISO_OFF")
            else:
                os.environ["PROVISO_OFF"] = old


if __name__ == "__main__":
    unittest.main()


class BrokenSyntax(AgentBehaviour):
    """(v2.2.1) A changed file that no longer parses runs the full suite (every test importing it fails), also when
    the edit is inside a function body, which never reaches the import-time comparison."""

    def test_syntax_broken_inside_a_function_body(self):
        self.edit("pkg/core.py", "    return 2 * x", "    return 2 * x\n          y = (")
        sel, why = self.sel()
        self.assertIsNone(sel)
        self.assertIn("no longer parses", why["reason"])

    def test_indentation_broken_inside_a_method(self):
        self.edit("pkg/core.py", "def double(x):\n    return 2 * x", "def double(x):\n    y = 1\n        return 2 * x")
        self.assertIsNone(self.sel()[0])

    def test_new_package_file_that_does_not_parse(self):
        open(os.path.join(self.root, "pkg", "extra.py"), "w").write("def f(:\n")
        self.assertIsNone(self.sel()[0])

    def test_broken_test_file_only_runs_itself(self):
        p = os.path.join(self.root, "tests", "test_core.py")
        open(p, "a").write("\ndef test_broken(:\n")
        sel, why = self.sel()
        self.assertIsNotNone(sel)
        self.assertNotIn("no longer parses", why.get("reason") or "")

    def test_broken_conftest_runs_the_full_suite(self):
        open(os.path.join(self.root, "tests", "conftest.py"), "w").write("import pytest\ndef f(:\n")
        self.assertIsNone(self.sel()[0])

    def test_valid_edit_is_unaffected(self):
        self.edit("pkg/core.py", "2 * x", "3 * x")
        self.assertEqual(self.sel()[0], _double())

    def test_switch_off_restores_v22(self):
        self.edit("pkg/core.py", "    return 2 * x", "    return 2 * x\n          y = (")
        old = os.environ.get("PROVISO_OFF")
        os.environ["PROVISO_OFF"] = "syntax"
        try:
            sel, why = self.sel()
            self.assertNotIn("no longer parses", why.get("reason") or "")
        finally:
            if old is None:
                os.environ.pop("PROVISO_OFF")
            else:
                os.environ["PROVISO_OFF"] = old

    # inherited tests run again for this class too; keep them, they are cheap
