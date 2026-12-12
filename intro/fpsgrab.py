"""Freeze detector without OBS: grabs the screen 5x/s; a picture identical to the previous one = the game did not present a new frame.

  python -I fpsgrab.py <out.txt> <seconds>
The player keeps flying, so a moving picture means the game is alive. A run of >= 3 identical grabs (>= 0.6 s) counts as a stall.
shortcut: 5 Hz sampling cannot see stalls shorter than ~0.6 s; fine for the 2-3 s stalls we hunt.
"""
import ctypes
import statistics
import sys
import time

import numpy as np
from PIL import ImageGrab

ctypes.windll.user32.SetProcessDPIAware()
out, secs, STEP = sys.argv[1], float(sys.argv[2]), 0.2
t0 = time.perf_counter()
prev, ts, same, lit = None, [], [], []
while (now := time.perf_counter() - t0) < secs:
    a = np.asarray(ImageGrab.grab().convert("L").resize((96, 60)), dtype=np.int16)
    if prev is not None:
        ts.append(now)
        same.append(float(np.abs(a - prev).mean()) < 0.15)
    lit.append(float(a.mean()))
    prev = a
    time.sleep(max(0.0, STEP - (time.perf_counter() - t0 - now)))

runs, start = [], None                       # (start second, length in seconds) of every freeze of >= 3 identical grabs
for i, s in enumerate(same + [False]):
    if s and start is None:
        start = i
    elif not s and start is not None:
        if i - start >= 3:
            runs.append((ts[start], (i - start) * STEP))
        start = None
gaps = [b[0] - a[0] for a, b in zip(runs, runs[1:])]
lines = [
    f"grabs {len(same)} | picture identical to previous: {100 * sum(same) / max(1, len(same)):.0f}% | mean brightness {statistics.mean(lit):.0f} (black screen = capture failed)",
    f"stalls >= 0.6 s: {len(runs)} | total frozen {sum(r[1] for r in runs):.1f} s of {secs:.0f} s | longest {max((r[1] for r in runs), default=0):.1f} s",
    f"median gap between stall starts: {statistics.median(gaps):.1f} s" if gaps else "median gap: n/a",
    "stalls (start s / length s): " + ", ".join(f"{s:.0f}/{d:.1f}" for s, d in runs[:30]),
]
open(out, "w", encoding="utf-8").write("\n".join(lines))
print("\n".join(lines))
