"""(v2.6, F1) The base snapshot is taken from an export of the base commit. v2.5.1 exported only the package
directories, so a package that reads a configuration file at the repository's top level when it is imported (pylint
reads its pylintrc) saw no such file in the base and found it in the working tree: every value read from it compared as
changed, and the selection fell back to the full suite. With F1 the export takes the repository's top-level files too."""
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

INIT = '''import os
_rc = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "pkgrc")
LIMIT = open(_rc).read().strip() if os.path.exists(_rc) else None
'''


def _git(cwd, *a):
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *a], cwd=cwd, check=True, capture_output=True)


class BaseExportTakesTopLevelConfig(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)
        os.makedirs(os.path.join(self.root, "pkg"))
        open(os.path.join(self.root, "pkg", "__init__.py"), "w").write(INIT)
        open(os.path.join(self.root, "pkgrc"), "w").write("10\n")
        _git(self.root, "init", "-q")
        _git(self.root, "add", "-A")
        _git(self.root, "commit", "-qm", "base")
        self.files = ["pkg/__init__.py"]

    def changed(self, fixes):
        with mock.patch.dict(os.environ, {"PROVISO_FIX": fixes}):
            base = S.base_snapshot(self.root, self.files, sys.executable, os.path.join(self.root, f"base{fixes}.json"))
            self.assertIsNotNone(base)
            d = S.diff(base, S.snapshot(self.root, self.files, sys.executable), set())
        return {k for k in d["changed"] if k.endswith(":LIMIT")}

    def test_without_f1_the_config_value_compares_as_changed(self):
        # v2.5.1's behaviour, kept with the switch off
        self.assertTrue(self.changed(""))

    def test_with_f1_the_unchanged_config_is_not_a_change(self):
        self.assertEqual(self.changed("F1"), set())


if __name__ == "__main__":
    unittest.main()
