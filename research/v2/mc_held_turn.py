"""mc_held_turn.py (user, 2026-12-15): run miss_causes.py while the caller already holds the side lock for the job.

heldout_select._turn waits for higher-priority side jobs and then takes the side lock, once per pair. A one-off job
whose caller already holds the lock (lanes/mc_gap.sh, in the gap between two parts of the v2.5.1 ablation) would wait
on its own caller there, and between two pairs the ablation's next part would take the lock. Here _turn keeps only the
memory guard's pause (sidegate, as every side lane) and checks that the side lock is still held; the script refuses to
start unless it is. Nothing else in miss_causes.py changes.

    python mc_held_turn.py run b1b          (same arguments as miss_causes.py)
"""
import fcntl
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import heldout_select as HS  # noqa: E402


def lock_held():
    """True when another open file holds the side lock (a non-blocking try fails)."""
    with open(HS.LOCK, "a") as fh:
        try:
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        fcntl.flock(fh, fcntl.LOCK_UN)
        return False


class _HeldTurn:
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        import sidegate   # the memory guard's pause, as in heldout_select._turn
        sidegate.gate(f"heldout {self.name}")
        if not lock_held():
            raise SystemExit(f"mc_held_turn: the side lock is no longer held before {self.name}: stopped")

    def __exit__(self, *a):
        return False


if __name__ == "__main__":
    if not lock_held():
        sys.exit("mc_held_turn: the side lock is not held: refusing to run outside a held turn")
    HS._turn = _HeldTurn
    sys.argv = [os.path.join(HERE, "miss_causes.py")] + sys.argv[1:]
    runpy.run_path(sys.argv[0], run_name="__main__")
