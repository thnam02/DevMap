"""pytest plugin (2026-12-03, testmon_file_level.py): pytest-testmon's environment check is given the system packages
stored in the copied database (TM_SYSTEM_PACKAGES), as when the row was scored with the instance installed in its
shared environment; the environment itself is not changed. Without it, testmon sees another instance's installed
version, treats the environment as new and deselects nothing, which is not the state the row was scored in."""
import os

import testmon.pytest_testmon as _tp
import testmon.testmon_core as _tc

_v = os.environ.get("TM_SYSTEM_PACKAGES")
if _v is not None:   # both modules imported the name; testmon_core's is the one a local run uses
    _tp.get_system_packages = lambda ignore=None: _v
    _tc.get_system_packages = lambda ignore=None: _v
    # the stored string is already what testmon kept; drop_patch_version is not idempotent on dev versions
    # ("0.17.dev69+g..." -> "0.17+g..."), so it is passed through unchanged
    _tc.drop_patch_version = lambda s: s
