"""(v2.6, F6) The coverage map loaded in a compact form: json.load builds a new string, integer and list for each
[file, line] entry, which on sqlalchemy's 0.77 GB map peaks at about 3.5 GB (VALUERTS_MEMORY.md). With F6 the map is
read one top-level entry at a time and every repeated string, integer and [file, line] pair is one shared object. The
result must equal json.load's, and the selection must not change."""
from __future__ import annotations

import json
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

SRC = "def area(w, h):\n    return w * h\n\n\ndef label(x):\n    return str(x)\n\n\ndef helper():\n    return 7\n"
MAP = {
    "__base__": {"commit": "", "dirty": False},
    "tests/test_c.py::test_area": {"funcs": [["pkg/calc.py", 1], ["pkg/calc.py", 9]], "classes": [], "time": 0.25,
                                   "ok": True},
    "tests/test_c.py::test_label": {"funcs": [["pkg/calc.py", 5], ["pkg/calc.py", 9]], "time": 1e-3, "ok": True},
    "tests/test_c.py::test_ünï": {"funcs": [["pkg/calc.py", 5]], "fx": ["tmp_path"], "always": False, "time": 0},
    "tests/test_d.py::test_big_line": {"funcs": [["pkg/calc.py", 100000]], "time": None, "ok": False},
    "__collected__": ["tests/test_c.py", "tests/test_d.py"],
    "__fixtures__": {"conftest.py::tmp": {"funcs": [["pkg/calc.py", 100000]]}},
}


class CompactMap(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        os.makedirs(os.path.join(self.root, "pkg"))
        os.makedirs(os.path.join(self.root, I.STATE_DIR))
        open(os.path.join(self.root, "pkg", "__init__.py"), "w").write("")
        open(os.path.join(self.root, "pkg", "calc.py"), "w").write(SRC)
        open(os.path.join(self.root, ".gitignore"), "w").write(I.STATE_DIR + "/\n__pycache__/\n")
        g = lambda *a: subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=self.root,
                                      capture_output=True)
        g("init", "-q"); g("add", "-A"); g("commit", "-qm", "b")
        self.path = os.path.join(self.root, I.STATE_DIR, "covmap.json")
        json.dump(MAP, open(self.path, "w"), indent=1)

    def load(self, fixes):
        with mock.patch.dict(os.environ, {"PROVISO_FIX": fixes}):
            return I._asset(self.root, "covmap.json")

    def test_equal_to_json_load(self):
        self.assertEqual(self.load("F6"), json.load(open(self.path)))
        self.assertEqual(self.load(""), json.load(open(self.path)))
        json.dump(MAP, open(self.path, "w"), separators=(",", ":"), ensure_ascii=False)   # no whitespace, raw UTF-8
        self.assertEqual(self.load("F6"), MAP)

    def test_repeated_entries_are_shared(self):
        m = self.load("F6")
        a, b = m["tests/test_c.py::test_area"]["funcs"][1], m["tests/test_c.py::test_label"]["funcs"][1]
        self.assertIs(a, b)
        self.assertIs(m["tests/test_d.py::test_big_line"]["funcs"][0],
                      m["__fixtures__"]["conftest.py::tmp"]["funcs"][0])
        self.assertIs(a[0], m["tests/test_c.py::test_ünï"]["funcs"][0][0])
        m0 = self.load("")
        self.assertIsNot(m0["tests/test_c.py::test_area"]["funcs"][1], m0["tests/test_c.py::test_label"]["funcs"][1])

    def test_selection_is_unchanged(self):
        p = os.path.join(self.root, "pkg", "calc.py")
        open(p, "w").write(SRC.replace("return str(x)", "return repr(x)"))
        with mock.patch.dict(os.environ, {"PROVISO_FIX": "F6"}):
            on = I.selection(self.root, I._asset(self.root, "covmap.json"), sys.executable)
        off = I.selection(self.root, json.load(open(self.path)), sys.executable)
        self.assertEqual(on[0], off[0])
        self.assertEqual(sorted(on[0]), ["tests/test_c.py::test_label", "tests/test_c.py::test_ünï"])

    def test_broken_map_is_unreadable_as_before(self):
        text = open(self.path).read()
        for bad in (text[: len(text) // 2], text + "x", "{\"a\" 1}", ""):
            open(self.path, "w").write(bad)
            self.assertIsNone(self.load("F6"), bad[:20])
            self.assertIsNone(self.load(""), bad[:20])


if __name__ == "__main__":
    unittest.main()
