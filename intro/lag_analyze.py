"""Summarise one lag run: fps + GPU% read from the F3 overlay of the OBS recording, stutter, GC pauses, system load.

  python -I lag_analyze.py <label> [<label> ...]     (reads tmp_b/lag/<label>_video.txt, _perf.csv, _gc.log)
fps/GPU come from OCR of the F3 line "NN fps T: ... GPU: NN%" once per second; stutter = share of recorded frames that
are identical to the previous one while the camera is flying (the game missed OBS's 30 fps tick).
"""
import csv
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from rapidocr_onnxruntime import RapidOCR

T = Path(__file__).resolve().parent / "tmp_b" / "lag"
ocr = RapidOCR()


def read_fps(video, skip=3, limit=110):
    """one frame per second -> [(fps, gpu%)]"""
    out = []
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(skip), "-t", str(limit), "-i", video, "-vf", "fps=1,crop=700:90:0:40",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    n = 700 * 90 * 3
    while len(b := p.stdout.read(n)) == n:
        res, _ = ocr(np.frombuffer(b, np.uint8).reshape(90, 700, 3), use_cls=False)
        txt = " ".join(r[1] for r in res or [])
        f = re.search(r"(\d{1,3})\s*fps", txt); g = re.search(r"(\d{1,3})\s*%", txt); tk = re.search(r"@\s*(\d{1,4})\s*ms", txt)
        if f: out.append((int(f.group(1)), int(g.group(1)) if g else None, int(tk.group(1)) if tk else None))
    return out


def stutter(video, skip=3, limit=110):
    """(duplicate-frame share, longest run of identical frames in seconds)"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(skip), "-t", str(limit), "-i", video, "-vf",
                        "scale=320:-2,mpdecimate=hi=200:lo=80:frac=1,showinfo", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    kept = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r)]
    total = limit * 30
    gaps = np.diff(kept) if len(kept) > 1 else np.array([0.0])
    return 1 - len(kept) / total, float(gaps.max())


def gc(log):
    pauses = [float(x) for x in re.findall(r"Pause .*? ([\d.]+)ms", Path(log).read_text(errors="ignore"))] if Path(log).exists() else []
    return len(pauses), (max(pauses) if pauses else 0), sum(pauses)


def perf(csvp):
    rows = list(csv.DictReader(open(csvp))) if Path(csvp).exists() else []
    rows = [r for r in rows if None not in r and all(v is not None for v in r.values())]      # drop rows broken by an old thousands separator
    num = lambda v: float(v) if v not in ("", None) else 0.0
    col = lambda k: np.array([num(r[k]) for r in rows[3:-2]]) if len(rows) > 6 else np.array([0.0])
    return {k: (col(k).mean(), col(k).max()) for k in ("cpu_pct", "gpu3d_java", "gpu3d_total", "gpu_enc_total", "java_ws_mb", "pages_per_s", "cpu_perf_pct")} | {"free_mb_min": col("free_mb").min()}


for label in sys.argv[1:]:
    vid = (T / f"{label}_video.txt").read_text().strip()
    f = read_fps(vid); fps = np.array([a for a, _, _ in f]); gpu = np.array([g for _, g, _ in f if g is not None]); tick = np.array([t for _, _, t in f if t is not None])
    dup, longest = stutter(vid); n, mx, tot = gc(T / f"{label}_gc.log"); p = perf(T / f"{label}_perf.csv")
    print(f"\n=== {label}  ({len(f)} fps readings)")
    if len(fps): print(f"fps: avg {fps.mean():.0f} | 1% low {np.percentile(fps, 1):.0f} | min {fps.min()} | max {fps.max()} | readings under 30: {(fps < 30).sum()}")
    if len(gpu): print(f"F3 GPU load: avg {gpu.mean():.0f}% | max {gpu.max()}%")
    if len(tick): print(f"integrated server tick: avg {tick.mean():.0f} ms | max {tick.max()} ms | readings over 100 ms: {(tick > 100).sum()} (normal = 50 ms)")
    print(f"recording: {dup:.0%} of frames duplicated | longest freeze {longest * 1000:.0f} ms")
    print(f"GC: {n} pauses, longest {mx:.0f} ms, total {tot / 1000:.1f} s")
    print("system (avg / max): " + " | ".join(f"{k} {v[0]:.0f}/{v[1]:.0f}" for k, v in p.items() if k != "free_mb_min") + f" | lowest free RAM {p['free_mb_min']:.0f} MB")
