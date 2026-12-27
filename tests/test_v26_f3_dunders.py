"""(v2.6, F3) Module-level dunder names (__version__, __all__, __doc__, ...) are import-time state like any other
name: v2.5.1 skipped them all, so a change to one (a version string a test reads, an __all__ that decides what a star
import brings) was not seen. With F3 they are compared, except the ones that only say where and how the module was
loaded (__file__, __cached__, __loader__, __spec__, __builtins__, __path__), and except a dunder whose value comes
from a module file git does not track (an install-generated _version.py; user decision 2026-12-16, option (a))."""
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

from dc_engine import importstate as S  # noqa: E402

INIT = '''"""The package."""
__version__ = "1.0"
__all__ = ["f"]


def f():
    return 1
'''


def _git(cwd, *a):
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=cwd, check=True, capture_output=True)


class DunderNamesCompared(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        os.makedirs(os.path.join(self.root, "pkg"))
        self.init = os.path.join(self.root, "pkg", "__init__.py")
        open(self.init, "w").write(INIT)
        _git(self.root, "init", "-q")
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-qm", "base")
        self.files = ["pkg/__init__.py"]

    def changed(self, fixes):
        with mock.patch.dict(os.environ, {"PROVISO_FIX": fixes}):
            base = S.base_snapshot(self.root, self.files, sys.executable, os.path.join(self.root, f"base{fixes}.json"))
            self.assertIsNotNone(base)
            return set(S.diff(base, S.snapshot(self.root, self.files, sys.executable), set())["changed"])

    def test_unchanged_code_reports_no_dunder_with_f3(self):
        # __file__, __cached__, __spec__ ... differ between the base export and the working tree: never compared
        self.assertEqual(self.changed("F3"), set())

    def test_changed_version_is_seen_with_f3_only(self):
        open(self.init, "w").write(INIT.replace('"1.0"', '"1.1"'))
        self.assertNotIn("pkg:__version__", self.changed(""))   # v2.5.1's behaviour, kept with the switch off
        self.assertIn("pkg:__version__", self.changed("F3"))

    def test_changed_all_is_seen_with_f3(self):
        open(self.init, "w").write(INIT.replace('__all__ = ["f"]', '__all__ = []'))
        self.assertIn("pkg:__all__", self.changed("F3"))



GEN_INIT = '''try:
    from ._version import version as __version__
except ImportError:
    __version__ = "0+unknown"
'''


class DunderFromUntrackedFile(unittest.TestCase):
    """setuptools-scm writes pkg/_version.py at install time; git does not track it, the base export lacks it."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        os.makedirs(os.path.join(self.root, "pkg"))
        open(os.path.join(self.root, "pkg", "__init__.py"), "w").write(GEN_INIT)
        open(os.path.join(self.root, ".gitignore"), "w").write("pkg/_version.py\n")
        _git(self.root, "init", "-q")
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-qm", "base")
        self.files = ["pkg/__init__.py"]

    def diff(self, n):
        with mock.patch.dict(os.environ, {"PROVISO_FIX": "F3"}):
            base = S.base_snapshot(self.root, self.files, sys.executable, os.path.join(self.root, f"b{n}.json"))
            return S.diff(base, S.snapshot(self.root, self.files, sys.executable), set())

    def test_version_from_untracked_file_is_not_compared(self):
        open(os.path.join(self.root, "pkg", "_version.py"), "w").write('version = "1.2.3"\n')
        d = self.diff(1)
        self.assertNotIn("pkg:__version__", d["changed"])
        self.assertEqual(d.get("dunder_untracked"), {"pkg:__version__": "pkg/_version.py"})

    def test_version_from_tracked_file_is_compared(self):
        open(os.path.join(self.root, "pkg", "_version.py"), "w").write('version = "1.2.3"\n')
        open(os.path.join(self.root, ".gitignore"), "w").write("")
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-qm", "track it")
        self.files.append("pkg/_version.py")
        open(os.path.join(self.root, "pkg", "_version.py"), "w").write('version = "1.2.4"\n')
        d = self.diff(2)
        self.assertIn("pkg:__version__", d["changed"])
        self.assertFalse(d.get("dunder_untracked"))


if __name__ == "__main__":
    unittest.main()
