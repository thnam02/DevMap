"""cloud_moved.py (user, 2026-12-20): which projects' remaining work has moved to the cloud machine. A project moves
only after its equivalence check passed and the PC's unit in progress for it finished (lanes/cloud_handover.sh writes
$PROVISO_WORK/overnight/cloud_moved/<name>: a B1 or held-out project name, or an SWE repository such as sympy__sympy).
On the PC a moved project's next unit exits at once, without a row; on the cloud (PROVISO_MACHINE=cloud) nothing is
skipped. Each run on the cloud carries machine="cloud"."""
import os

W = os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2")
D = os.path.join(W, "overnight", "cloud_moved")


def machine():
    return os.environ.get("PROVISO_MACHINE") or "pc"


def moved(*names):
    """The first of `names` that has moved to the cloud (None on the cloud itself, or when none has)."""
    if machine() == "cloud":
        return None
    return next((n for n in names if n and os.path.exists(os.path.join(D, n))), None)
