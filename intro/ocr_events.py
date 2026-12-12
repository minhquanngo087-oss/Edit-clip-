"""OCR the HUD text that tells the story (local only): look-at tooltip, target mob panel, Lucky Block loot popup.

  python -I ocr_events.py [-o out.json] <clip.mp4> ... -> events.json  {clip: [[t, region, text], ...]}
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from rapidocr_onnxruntime import RapidOCR

W, H = 1920, 1080
# (name, x0, y0, x1, y1) in the 1920x1080 recording
REG = [("look", 760, 0, 1160, 90), ("mob", 96, 0, 700, 80), ("loot", 600, 330, 1320, 560),
       ("chat", 0, 850, 1100, 960), ("toast", 1500, 0, 1920, 90), ("center", 560, 230, 1360, 420)]   # deaths/advancements, quest toasts, "You Died!"
args = sys.argv[1:]
OUT = Path(__file__).with_name("events.json")
if args[:1] == ["-o"]:
    OUT, args = Path(args[1]), args[2:]
ocr = RapidOCR()
out = {}
for clip in args:
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", clip, "-vf", "fps=1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    ev, t = [], 0
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        img = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        for name, x0, y0, x1, y1 in REG:
            res, _ = ocr(img[y0:y1, x0:x1], use_cls=False)
            txt = " | ".join(r[1] for r in res or [] if float(r[2]) > 0.6)
            if txt: ev.append([t, name, txt])
        t += 1
    out[Path(clip).name] = ev
    print(Path(clip).name, len(ev), "events", flush=True)
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
