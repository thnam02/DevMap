"""(perf/warm-base) The first selection's one-time work on the base commit is done at the end of recording: the base
snapshot, and (round 2) the import-only pass and the per-base analyses.

a) after a recording the cache file exists and its key ("head") is the key the first selection computes, and that
   selection reads it: it takes no base snapshot of its own;
b) with the switch off (PROVISO_WARM_BASE=0) recording and selection behave as v2.6.0's (the tag's code, run beside):
   no snapshot cache is written, the same files are left, the map is the same (times aside) and so is the selection;
c) a snapshot that fails at recording time does not fail the recording, and the selection takes it as before."""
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
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))

from dc_engine import impact as I  # noqa: E402
from dc_engine import importstate as S  # noqa: E402
from dc_engine import record as REC  # noqa: E402

FILES = {
    "pkg/__init__.py": "",
    "pkg/a.py": "def f(x):\n    return x + 1\n",
    "pkg/limits.py": "LIMIT = 3\n\n\ndef limit():\n    return LIMIT\n",
    "tests/test_a.py": "from pkg.a import f\n\n\ndef test_f():\n    assert f(1) == 2\n",
    "tests/test_limits.py": "from pkg.limits import limit\n\n\ndef test_limit():\n    assert limit() == 3\n",
}
CACHE = os.path.join(I.STATE_DIR, "importstate_base.json")
CACHES = [os.path.join(I.STATE_DIR, f) for f in ("import_funcs.json", "importstate_base.json", "lookup_patterns.json",
                                                "names_index3.json")]
TAG = "proviso-v2.6.0"


def git(root, *args):
    return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "-C", root, *args], capture_output=True,
                          text=True, check=True).stdout


def make_repo():
    root = tempfile.mkdtemp(prefix="dc-warm-")
    for p, s in FILES.items():
        os.makedirs(os.path.join(root, os.path.dirname(p)), exist_ok=True)
        open(os.path.join(root, p), "w").write(s)
    open(os.path.join(root, ".gitignore"), "w").write(".map*.json\n.dc-engine/\n")
    git(root, "init", "-q")
    git(root, "add", "-A")
    git(root, "commit", "-qm", "base")
    return root


def change(root):
    # a module-level edit: the selection compares import-time state, so it needs the base snapshot
    open(os.path.join(root, "pkg/limits.py"), "w").write("LIMIT = 4\n\n\ndef limit():\n    return LIMIT\n")


class Spy:
    """Records the selection's base_snapshot call (its cache key) and every snapshot taken outside the working tree
    (the base samples run in exported copies; the working tree's own snapshot runs in root)."""

    def __init__(self, root):
        self.root, self.keys, self.base_samples = os.path.realpath(root), [], 0
        self._base, self._snap = S.base_snapshot, S.snapshot

    def base_snapshot(self, root, files, python, cache_path, rev="HEAD"):
        tops = sorted({f.split("/", 1)[0] for f in files})
        self.keys.append(S.cache_key(root, tops, python, files, rev) + S._snapshot_fixes())
        return self._base(root, files, python, cache_path, rev)

    def snapshot(self, root, *a, **k):
        if os.path.realpath(root) != self.root:
            self.base_samples += 1
        return self._snap(root, *a, **k)

    def __enter__(self):
        self._p = [mock.patch.object(S, "base_snapshot", self.base_snapshot), mock.patch.object(S, "snapshot", self.snapshot)]
        for p in self._p:
            p.start()
        return self

    def __exit__(self, *a):
        for p in self._p:
            p.stop()


def strip_times(x):
    """Times differ between any two recordings, and so does the commit id of two fixture repositories."""
    if isinstance(x, dict):
        return {k: strip_times(v) for k, v in x.items() if k not in ("time", "seconds", "commit")}
    if isinstance(x, list):
        return [strip_times(v) for v in x]
    return x


class WarmBase(unittest.TestCase):
    def setUp(self):
        self.root = make_repo()
        self.addCleanup(shutil.rmtree, self.root, True)
        self.env = mock.patch.dict(os.environ, {"PROVISO_WARM_BASE": "1"})
        self.env.start()
        self.addCleanup(self.env.stop)

    def record(self):
        return REC.record(self.root, "pkg", os.path.join(self.root, ".map.json"), sys.executable, workers=1)

    def test_cache_written_with_the_first_selections_key_and_read_by_it(self):
        m = self.record()
        cache = os.path.join(self.root, CACHE)
        self.assertTrue(os.path.exists(cache))
        head = json.load(open(cache))["head"]
        change(self.root)
        with Spy(self.root) as spy:
            sel, why = I.selection(self.root, m, sys.executable)
        self.assertEqual(spy.keys, [head])          # the first selection's key is the cached one
        self.assertEqual(spy.base_samples, 0)       # and it took no base snapshot of its own
        self.assertIn("tests/test_limits.py::test_limit", sel or [])

    def test_failed_snapshot_at_record_time_leaves_recording_and_selection_as_before(self):
        for fail in (mock.patch.object(S, "base_snapshot", side_effect=RuntimeError("boom")),
                     mock.patch.object(S, "snapshot", return_value=None)):
            shutil.rmtree(os.path.join(self.root, I.STATE_DIR), ignore_errors=True)
            git(self.root, "checkout", "-q", "--", ".")
            with fail:
                m = self.record()
            self.assertIn("tests/test_limits.py::test_limit", m)          # the recording succeeded
            self.assertFalse(os.path.exists(os.path.join(self.root, CACHE)))
            change(self.root)
            with Spy(self.root) as spy:
                sel, _ = I.selection(self.root, m, sys.executable)
            self.assertGreater(spy.base_samples, 0)                        # selection took the snapshot itself
            self.assertIn("tests/test_limits.py::test_limit", sel or [])
            self.assertTrue(os.path.exists(os.path.join(self.root, CACHE)))

    def test_dirty_tree_is_not_warmed(self):
        open(os.path.join(self.root, "pkg/a.py"), "a").write("\n# edit\n")
        self.record()
        self.assertFalse(os.path.exists(os.path.join(self.root, CACHE)))


SCRIPT = r'''
import json, os, sys
sys.path.insert(0, sys.argv[1])
from dc_engine import impact as I, record as REC
root = sys.argv[2]
m = REC.record(root, "pkg", os.path.join(root, ".map.json"), sys.executable, workers=1)
left = sorted(os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) if "/.git" not in d + "/"
              for f in fs if not os.path.join(d, f).startswith(os.path.join(root, ".git") + os.sep))
open(os.path.join(root, "pkg/limits.py"), "w").write("LIMIT = 4\n\n\ndef limit():\n    return LIMIT\n")
sel, why = I.selection(root, m, sys.executable)
print(json.dumps({"map": m, "left": left, "sel": sel, "why": why}))
'''


def change_all(root):
    """A change whose selection needs every step: an edited function (import-only pass), a changed module value (base
    snapshot, name index) and a class that gains an attribute (computed-lookup patterns)."""
    open(os.path.join(root, "pkg/a.py"), "w").write("def f(x):\n    return 1 + x\n")
    open(os.path.join(root, "pkg/limits.py"), "w").write(
        "LIMIT = 4\n\n\ndef limit():\n    return LIMIT\n\n\nclass Box:\n    size = 1\n    big_size = 2\n")


class WarmAll(unittest.TestCase):
    """(round 2) every cache the first selection writes for the base commit is there after recording, as it writes it."""

    def setUp(self):
        self.root = make_repo()
        self.addCleanup(shutil.rmtree, self.root, True)
        open(os.path.join(self.root, "pkg/limits.py"), "a").write("\n\nclass Box:\n    size = 1\n")
        git(self.root, "commit", "-qam", "box")
        self.state = os.path.join(self.root, I.STATE_DIR)

    def record(self, switch):
        shutil.rmtree(self.state, ignore_errors=True)
        git(self.root, "checkout", "-q", "--", ".")
        with mock.patch.dict(os.environ, {"PROVISO_WARM_BASE": switch}):
            return REC.record(self.root, "pkg", os.path.join(self.root, ".map.json"), sys.executable, workers=1)

    def files(self):
        return {c: open(os.path.join(self.root, c), "rb").read() for c in CACHES if os.path.exists(os.path.join(self.root, c))}

    def test_caches_are_the_ones_the_first_selection_writes_and_it_does_no_step(self):
        m = self.record("0")
        self.assertEqual(self.files(), {})
        change_all(self.root)
        sel0, why0 = I.selection(self.root, m, sys.executable)
        cold = self.files()
        self.assertEqual(sorted(cold), CACHES)           # this change needs all of them
        m = self.record("1")
        self.assertEqual(self.files(), cold)             # byte for byte: same keys, same content
        change_all(self.root)
        with Spy(self.root) as spy, mock.patch.object(I, "_name_index_uncached", side_effect=AssertionError), \
                mock.patch.object(I, "_computed_lookup_patterns_uncached", side_effect=AssertionError):
            sel1, why1 = I.selection(self.root, m, sys.executable)
        self.assertEqual(spy.base_samples, 0)            # no base sample and no import-only pass over the base
        self.assertEqual((sel1, why1), (sel0, why0))
        self.assertEqual(self.files(), cold)

    def test_one_failing_step_leaves_the_others_and_the_recording(self):
        steps = {"importstate_base.json": (S, "base_snapshot"), "import_funcs.json": (S, "import_funcs_of"),
                 "lookup_patterns.json": (I, "_computed_lookup_patterns_uncached"),
                 "names_index3.json": (I, "_name_index_uncached")}
        ref = None
        for name, (mod, fn) in steps.items():
            with mock.patch.object(mod, fn, side_effect=RuntimeError("boom")):
                m = self.record("1")
            self.assertIn("tests/test_limits.py::test_limit", m)
            self.assertEqual(sorted(self.files()), [c for c in CACHES if os.path.basename(c) != name])
            change_all(self.root)
            got = I.selection(self.root, m, sys.executable)      # does the missing step itself
            self.assertEqual(sorted(self.files()), CACHES)
            ref = ref or got
            self.assertEqual(got, ref)

    def test_partial_recording_of_an_update_is_not_warmed(self):
        shutil.rmtree(self.state, ignore_errors=True)
        REC.record(self.root, "pkg", os.path.join(self.root, ".map.json"), sys.executable, workers=1, warm_base=False)
        self.assertEqual(self.files(), {})


class SwitchOffIsV260(unittest.TestCase):
    """With PROVISO_WARM_BASE=0 the branch's code records and selects as the tag's code does."""

    def run_with(self, src, env):
        root = make_repo()
        self.addCleanup(shutil.rmtree, root, True)
        out = subprocess.run([sys.executable, "-c", SCRIPT, src, root], capture_output=True, text=True,
                             env={**os.environ, **env}, check=True).stdout
        return json.loads(out.strip().splitlines()[-1])

    def test_switch_off_matches_the_tag(self):
        if subprocess.run(["git", "-C", ROOT, "rev-parse", "-q", "--verify", TAG], capture_output=True).returncode:
            self.skipTest(f"{TAG} not in this repository")
        tag_src = tempfile.mkdtemp(prefix="dc-tag-")
        self.addCleanup(shutil.rmtree, tag_src, True)
        arch = subprocess.run(["git", "-C", ROOT, "archive", TAG, "src"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", tag_src], input=arch, check=True)
        old = self.run_with(os.path.join(tag_src, "src"), {})
        new = self.run_with(os.path.join(ROOT, "src"), {"PROVISO_WARM_BASE": "0"})
        self.assertEqual(new["left"], old["left"])
        self.assertFalse(set(CACHES) & set(new["left"]))   # nothing cached at recording time, as with v2.6.0
        self.assertEqual(strip_times(new["map"]), strip_times(old["map"]))
        self.assertEqual(new["sel"], old["sel"])
        self.assertEqual(strip_times(new["why"]), strip_times(old["why"]))

    def test_switch_on_differs_only_by_the_cache_files(self):
        on = self.run_with(os.path.join(ROOT, "src"), {"PROVISO_WARM_BASE": "1"})
        off = self.run_with(os.path.join(ROOT, "src"), {"PROVISO_WARM_BASE": "0"})
        self.assertEqual(sorted(set(on["left"]) - set(off["left"])), CACHES)
        self.assertEqual(strip_times(on["map"]), strip_times(off["map"]))
        self.assertEqual(on["sel"], off["sel"])


if __name__ == "__main__":
    unittest.main()
