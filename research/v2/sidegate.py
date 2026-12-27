"""Side-lane item gate. Each side lane calls gate(item) before it starts an item (from its wait_load()).

While <PROVISO_WORK>/overnight/side.pause exists (the memory guard creates it when memory is over its limit) the lane
waits here, between items, so the item it is running finishes and the next one does not start; it is not frozen in the
middle of an item. The lane's state ("running" an item, or "waiting" at the gate) is kept in overnight/inflight/<unit>.json,
so that a last-resort freeze (above the guard's hard limit) can name the items that were in flight: the guard marks them
"frozen during run" in overnight/frozen_items.jsonl and they are rerun afterwards.
"""
from __future__ import annotations

import json
import os
import time

D = os.path.join(os.environ.get("PROVISO_WORK") or os.path.expanduser("~/proviso-work/v2"), "overnight")
PAUSE = os.path.join(D, "side.pause")


def _unit() -> str:
    try:
        for line in open("/proc/self/cgroup"):
            last = line.strip().rsplit("/", 1)[-1]
            if last.endswith(".service"):
                return last[:-len(".service")]
    except OSError:
        pass
    return f"pid{os.getpid()}"


def _state(unit: str, item: str, state: str) -> None:
    d = os.path.join(D, "inflight")
    os.makedirs(d, exist_ok=True)
    tmp = os.path.join(d, f".{unit}.tmp")
    with open(tmp, "w") as fh:
        json.dump({"unit": unit, "item": item, "state": state, "pid": os.getpid(),
                   "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, fh)
    os.replace(tmp, os.path.join(d, f"{unit}.json"))


# (2026-12-03, user) while B1 sqlalchemy records: at most one side lane, on one CPU, none holding more than 2 GB. The
# lanes wait here while overnight/side.hold exists; the one lane allowed runs with SIDE_HOLD_EXEMPT=1 (its units capped
# at 1 CPU and 2 GB).
HOLD = os.path.join(D, "side.hold")


def _held() -> bool:
    return os.path.exists(PAUSE) or (os.path.exists(HOLD) and not os.environ.get("SIDE_HOLD_EXEMPT"))


def gate(item: str = "") -> None:
    """Wait while the guard pauses side lanes (or side.hold holds them), then record ITEM as running."""
    unit = _unit()
    if _held():
        _state(unit, item, "waiting")
        while _held():
            time.sleep(30)
    _state(unit, item, "running")
