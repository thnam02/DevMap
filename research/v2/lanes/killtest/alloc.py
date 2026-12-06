"""alloc.py MB NAME DIR [PEAK_MB]: hold MB of touched memory; with PEAK_MB, wait for DIR/peak, then add PEAK_MB in 50 MB
steps, hold 10 s and exit (a peak that ends). Without it, hold until DIR/release exists."""
import os
import sys
import time

mb, name, d = int(sys.argv[1]), sys.argv[2], sys.argv[3]
blocks = []


def grab(n):
    for _ in range(n // 10):
        b = bytearray(10 * 1024 * 1024)
        for i in range(0, len(b), 4096):
            b[i] = 1
        blocks.append(b)


grab(mb)
open(f"{d}/{name}.ready", "w").write(str(time.time()))
if len(sys.argv) > 4:
    while not os.path.exists(f"{d}/peak"):
        time.sleep(0.2)
    for _ in range(int(sys.argv[4]) // 50):
        grab(50)
        time.sleep(0.3)
    open(f"{d}/{name}.peaked", "w").write(str(time.time()))
    time.sleep(10)
    sys.exit(0)
while not os.path.exists(f"{d}/release"):
    time.sleep(0.5)
