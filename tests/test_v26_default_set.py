"""(v2.6.0) The default set: PROVISO_FIX unset turns on F1, F3, F5 and F6; F2 is opt-in; each fix can still be turned
on alone, and "" or "none" gives v2.5.1's selection. impact.py and importstate.py (which runs as a script in the
project's interpreter) read the switch the same way."""
import os
import unittest
from unittest import mock

from dc_engine import impact as I
from dc_engine import importstate as S

CASES = [
    (None, {"F1", "F3", "F5", "F6"}),
    ("", set()),
    ("none", set()),
    ("NONE", set()),
    ("default", {"F1", "F3", "F5", "F6"}),
    ("default,F2", {"F1", "F2", "F3", "F5", "F6"}),
    ("F2,default", {"F1", "F2", "F3", "F5", "F6"}),
    ("F1", {"F1"}),
    ("f3, f5", {"F3", "F5"}),
    ("default,-F6", {"F1", "F3", "F5"}),
    ("default,none,F2", {"F2"}),
    (" , ", set()),
]


def _env(value):
    env = {k: v for k, v in os.environ.items() if k != "PROVISO_FIX"}
    if value is not None:
        env["PROVISO_FIX"] = value
    return mock.patch.dict(os.environ, env, clear=True)


class DefaultSetTest(unittest.TestCase):
    def test_default_set(self):
        self.assertEqual(I.DEFAULT_FIXES, ("F1", "F3", "F5", "F6"))
        self.assertEqual(S.DEFAULT_FIXES, I.DEFAULT_FIXES)

    def test_switch_values(self):
        for value, want in CASES:
            with self.subTest(value=value), _env(value):
                self.assertEqual(I._fixes_on(), want)
                self.assertEqual(S._fixes_on(), want)
                for f in ("F1", "F2", "F3", "F5", "F6"):
                    self.assertEqual(I._fix(f), f in want)
                    self.assertEqual(S._fix(f), f in want)

    def test_f2_is_opt_in(self):
        with _env(None):
            self.assertFalse(I._fix("F2"))
            self.assertFalse(S._fix("F2"))


if __name__ == "__main__":
    unittest.main()
