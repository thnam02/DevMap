"""Incremental recording (v2.4): after a change, the map brought up to date from the old one must describe the new
commit as a fresh recording does, while re-recording only the test files that can have changed."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

from dc_engine import impact as I  # noqa: E402
from dc_engine import incremental as INC  # noqa: E402
from dc_engine import record as REC  # noqa: E402

BASE = {
    "pkg/__init__.py": "",
    "pkg/a.py": "def f(x):\n    return x + 1\n\n\ndef g(x):\n    return x * 2\n",
    "pkg/b.py": "import functools\n\n\n@functools.lru_cache\ndef h(x):\n    return x - 1\n",
    "tests/test_a.py": "from pkg.a import f\n\n\ndef test_f():\n    assert f(1) == 2\n",
    "tests/test_b.py": "from pkg.b import h\n\n\ndef test_h():\n    assert h(1) == 0\n",
    "tests/test_gone.py": "from pkg.a import g\n\n\ndef test_g():\n    assert g(2) == 4\n",
    "tests/test_skipped.py": "import pytest\n\n\n@pytest.mark.skip(reason='never')\ndef test_s():\n    pass\n",
    "tests/test_many.py": "from pkg.a import f, g\n\n\ndef test_m1():\n    assert g(1) == 2\n\n\ndef test_m2():\n    assert f(1) == 2\n\n\ndef test_m3():\n    assert f(2) == 3\n\n\ndef test_m4():\n    assert f(3) == 4\n",
    "pkg/limits.py": "LIMIT = 3\n\n\ndef limit():\n    return LIMIT\n",
    "tests/test_limits.py": "from pkg.limits import limit\n\n\ndef test_limit():\n    assert limit() == 3\n",
    # set-up done once per process, charged to the first test that needs it; file order is not alphabetical order
    "pkg/lazy.py": "_T = None\n\n\ndef _build():\n    return {'x': 1}\n\n\ndef get():\n    global _T\n    if _T is None:\n"
                   "        _T = _build()\n    return _T['x']\n\n\ndef other():\n    return 2\n\n\ndef only_z():\n    return 0\n",
    "tests/test_lazy.py": "from pkg.lazy import get, only_z, other\n\n\ndef test_z_first():\n    assert get() + other() + only_z() == 3\n\n\n"
                          "def test_a_second():\n    assert get() + other() == 3\n\n\ndef test_p1():\n    pass\n\n\n"
                          "def test_p2():\n    pass\n\n\ndef test_p3():\n    pass\n",
}


def git(root, *args):
    return subprocess.run(["git", "-C", root, *args], capture_output=True, text=True, check=True).stdout


def write(root, files):
    for p, s in files.items():
        full = os.path.join(root, p)
        if s is None:
            os.remove(full)
            continue
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w").write(s)


class LineMapTest(unittest.TestCase):
    def test_lines_move_with_an_insertion_and_edited_lines_do_not(self):
        m = INC.line_map("a\nb\nc\nd\n", "x\ny\na\nb\nC\nd\n")
        self.assertEqual(m[1], 3)
        self.assertEqual(m[2], 4)
        self.assertNotIn(3, m)
        self.assertEqual(m[4], 6)

    def test_move_reports_an_unmovable_key(self):
        maps = {"p.py": {1: 3}}
        self.assertEqual(INC._move([["p.py", 1], ["q.py", 7]], maps, {"p.py"}), ([["p.py", 3], ["q.py", 7]], True))
        self.assertEqual(INC._move([["p.py", 2]], maps, {"p.py"})[1], False)

# (v2.6, F2) every test of test_lazy.py, which F2 selects when the file's first test holds the changed function
LAZY_ALL = ["tests/test_lazy.py::test_a_second", "tests/test_lazy.py::test_p1", "tests/test_lazy.py::test_p2",
            "tests/test_lazy.py::test_p3", "tests/test_lazy.py::test_z_first"]


class UpdateTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="proviso-incr-")
        write(self.root, BASE)
        git(self.root, "init", "-q")
        git(self.root, "-c", "user.email=t@t", "-c", "user.name=t", "add", "-A")
        git(self.root, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "base")
        self.map0 = REC.record(self.root, "pkg", os.path.join(self.root, ".map0.json"), sys.executable, workers=2)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def commit(self, files):
        write(self.root, files)
        git(self.root, "-c", "user.email=t@t", "-c", "user.name=t", "add", "-A")
        git(self.root, "-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm", "change")

    def test_matches_a_fresh_recording_and_keeps_unaffected_files(self):
        # an edit above f moves it down 4 lines; g changes; a test file is deleted, another added
        self.commit({"pkg/a.py": "# helper\ndef k():\n    return 0\n\n\n" + BASE["pkg/a.py"].replace("x * 2", "x * 3"),
                     "tests/test_gone.py": None,
                     "tests/test_new.py": "from pkg.a import k\n\n\ndef test_k():\n    assert k() == 0\n"})
        selected, _ = I.selection(self.root, self.map0, sys.executable)
        self.assertIsNotNone(selected)
        new = INC.update(self.map0, self.root, "pkg", os.path.join(self.root, ".map1.json"), selected, sys.executable,
                         workers=2)
        fresh = REC.record(self.root, "pkg", os.path.join(self.root, ".fresh.json"), sys.executable, workers=2)
        d = INC.compare(new, fresh)
        self.assertEqual((d["only_in_a"], d["only_in_b"], d["differ"], d["global_missing_in_a"]), (0, 0, 0, 0), d)
        inc = new["__incremental__"]
        self.assertIsNone(inc["full"])
        self.assertIn("tests/test_new.py::test_k", new)
        self.assertNotIn("tests/test_gone.py::test_g", new)
        # test_a and test_b ran nothing that changed: kept, with f's key moved from line 1 to line 6
        # (v2.6, F2) with the order-in-file switch on, the tests that come after it in the same file are selected too:
        # test_many.py's tests after test_m1 are selected, so that file is re-recorded as well
        self.assertEqual(inc["rerecorded_files"], 2 if I._fix("F2") else 1, inc)
        self.assertIn(["pkg/a.py", 6], new["tests/test_a.py::test_f"]["funcs"])
        self.assertEqual(new["__base__"]["commit"], git(self.root, "rev-parse", "HEAD").strip())

    def test_an_edited_first_line_re_records_its_tests(self):
        # h's decorator line (its recorded first line) is edited: test_b cannot keep its record
        self.commit({"pkg/b.py": BASE["pkg/b.py"].replace("@functools.lru_cache", "@functools.lru_cache(maxsize=8)")})
        selected, _ = I.selection(self.root, self.map0, sys.executable)
        new = INC.update(self.map0, self.root, "pkg", os.path.join(self.root, ".map1.json"), selected or [],
                         sys.executable, workers=2)
        fresh = REC.record(self.root, "pkg", os.path.join(self.root, ".fresh.json"), sys.executable, workers=2)
        self.assertEqual(INC.compare(new, fresh)["differ"], 0)
        self.assertIn("tests/test_b.py::test_h", new)
        self.assertEqual(new["__incremental__"]["rerecorded_files"], 1, new["__incremental__"])
        self.assertEqual(new["__incremental__"]["kept_tests"], 12)

    def test_skipped_only_files_are_not_re_recorded_each_time(self):
        self.assertIn("tests/test_skipped.py", self.map0["__collected__"])
        self.commit({"pkg/a.py": BASE["pkg/a.py"].replace("x * 2", "x * 3")})
        selected, _ = I.selection(self.root, self.map0, sys.executable)
        new = INC.update(self.map0, self.root, "pkg", os.path.join(self.root, ".map1.json"), selected or [],
                         sys.executable, workers=2)
        self.assertNotIn("new test file", new["__incremental__"]["reasons"], new["__incremental__"])

    def test_the_snapshot_of_the_new_commit_becomes_the_next_base(self):
        from dc_engine import importstate
        # an import-time value changes: selection takes a snapshot of the new commit, the update adopts it
        self.commit({"pkg/limits.py": BASE["pkg/limits.py"].replace("LIMIT = 3", "LIMIT = 4")})
        selected, why = I.selection(self.root, self.map0, sys.executable)
        self.assertIn("tests/test_limits.py::test_limit", selected or [], why)
        new = INC.update(self.map0, self.root, "pkg", os.path.join(self.root, ".map1.json"), selected, sys.executable,
                         workers=2)
        self.assertTrue(new["__incremental__"]["snapshot_adopted"], new["__incremental__"])
        cached = json.load(open(os.path.join(self.root, ".dc-engine", "importstate_base.json")))
        files = I._snapshot_files(new)
        tops = sorted({f.split("/", 1)[0] for f in files})
        self.assertEqual(cached["head"], importstate.cache_key(self.root, tops, sys.executable, files))
        self.assertTrue(cached["snapshot"]["adopted"])
        # the next change is compared with the adopted base: the value changed again, so its reader is selected
        self.commit({"pkg/limits.py": BASE["pkg/limits.py"].replace("LIMIT = 3", "LIMIT = 5")})
        selected2, why2 = I.selection(self.root, new, sys.executable)
        self.assertIn("tests/test_limits.py::test_limit", selected2 or [], why2)

    def test_only_the_selected_test_of_a_file_is_re_recorded(self):
        # g changes: test_m1 is the only test of test_many.py that runs it, so it alone is re-recorded there
        self.commit({"pkg/a.py": BASE["pkg/a.py"].replace("x * 2", "x + x")})
        selected, _ = I.selection(self.root, self.map0, sys.executable)
        self.assertIn("tests/test_many.py::test_m1", selected)
        f2 = I._fix("F2")
        # (v2.6, F2) with the order-in-file switch on, the tests that come after it in the same file are selected too
        # (test_m2-test_m4): the whole file is selected and re-recorded, so no test is re-recorded alone
        (self.assertIn if f2 else self.assertNotIn)("tests/test_many.py::test_m2", selected)
        new = INC.update(self.map0, self.root, "pkg", os.path.join(self.root, ".map1.json"), selected, sys.executable,
                         workers=2)
        inc = new["__incremental__"]
        if not f2:
            self.assertGreaterEqual(inc["rerecorded_tests_alone"], 1, inc)
            for n in ("test_m2", "test_m3", "test_m4"):
                self.assertEqual(new[f"tests/test_many.py::{n}"], self.map0[f"tests/test_many.py::{n}"])
        fresh = REC.record(self.root, "pkg", os.path.join(self.root, ".fresh.json"), sys.executable, workers=2)
        d = INC.compare(new, fresh)
        self.assertEqual((d["only_in_a"], d["only_in_b"], d["differ"]), (0, 0, 0), d)

    def test_single_tests_are_re_recorded_in_file_order(self):
        # other() changes: test_z_first and test_a_second (2 of 5) are re-recorded alone. Run alphabetically,
        # test_a_second would build the cache and test_z_first's record would lose _build.
        self.assertIn(["pkg/lazy.py", 4], self.map0["tests/test_lazy.py::test_z_first"]["funcs"])
        self.commit({"pkg/lazy.py": BASE["pkg/lazy.py"].replace("return 2", "return 1 + 1")})
        selected, _ = I.selection(self.root, self.map0, sys.executable)
        f2 = I._fix("F2")
        # (v2.6, F2) with the order-in-file switch on, the tests that come after it in the same file are selected too
        # (all of test_lazy.py after test_z_first): the whole file is re-recorded, none alone
        self.assertEqual(sorted(n for n in selected if "test_lazy" in n), LAZY_ALL if f2 else
                         ["tests/test_lazy.py::test_a_second", "tests/test_lazy.py::test_z_first"])
        new = INC.update(self.map0, self.root, "pkg", os.path.join(self.root, ".map1.json"), selected, sys.executable,
                         workers=2)
        if not f2:
            self.assertGreaterEqual(new["__incremental__"]["rerecorded_tests_alone"], 2, new["__incremental__"])
        fresh = REC.record(self.root, "pkg", os.path.join(self.root, ".fresh.json"), sys.executable, workers=2)
        d = INC.compare(new, fresh)
        self.assertEqual(d["missing_in_a"], 0, d)

    def test_file_order_holds_over_consecutive_updates(self):
        # only_z() changes: test_z_first alone is re-recorded, and the update puts it after the file's kept tests in
        # the map. other() changes next: both lazy tests are re-recorded and must still run in file order.
        self.commit({"pkg/lazy.py": BASE["pkg/lazy.py"].replace("    return 0", "    return 1 - 1")})
        sel1, _ = I.selection(self.root, self.map0, sys.executable)
        f2 = I._fix("F2")
        # (v2.6, F2) with the order-in-file switch on, the tests that come after it in the same file are selected too
        # (test_z_first is the file's first test, so all of test_lazy.py): the whole file is re-recorded, none alone
        self.assertEqual(sorted(n for n in sel1 if "test_lazy" in n), LAZY_ALL if f2 else
                         ["tests/test_lazy.py::test_z_first"])
        map1 = INC.update(self.map0, self.root, "pkg", os.path.join(self.root, ".map1.json"), sel1, sys.executable,
                          workers=2)
        self.commit({"pkg/lazy.py": BASE["pkg/lazy.py"].replace("    return 0", "    return 1 - 1")
                     .replace("return 2", "return 1 + 1")})
        sel2, _ = I.selection(self.root, map1, sys.executable)
        self.assertEqual(sorted(n for n in sel2 if "test_lazy" in n), LAZY_ALL if f2 else
                         ["tests/test_lazy.py::test_a_second", "tests/test_lazy.py::test_z_first"])
        map2 = INC.update(map1, self.root, "pkg", os.path.join(self.root, ".map2.json"), sel2, sys.executable,
                          workers=2)
        if not f2:
            self.assertGreaterEqual(map2["__incremental__"]["rerecorded_tests_alone"], 2, map2["__incremental__"])
        self.assertIn(["pkg/lazy.py", 4], map2["tests/test_lazy.py::test_z_first"]["funcs"])
        fresh = REC.record(self.root, "pkg", os.path.join(self.root, ".fresh.json"), sys.executable, workers=2)
        self.assertEqual(INC.compare(map2, fresh)["missing_in_a"], 0)

    def test_whole_suite_selection_records_everything(self):
        self.commit({"pkg/a.py": BASE["pkg/a.py"] + "\n"})
        new = INC.update(self.map0, self.root, "pkg", os.path.join(self.root, ".map1.json"), None, sys.executable,
                         workers=2)
        self.assertEqual(new["__incremental__"]["full"], "selection ran the whole suite")


if __name__ == "__main__":
    unittest.main()
