"""Build edl_body.json from what we know about the footage:
   attempts + deaths (checked by eye), menus/loading (OCR events.json), loud moments (moment-finder candidates.json),
   lucky-block openings (OCR loot popups). Interesting parts play at 1x, the rest is sped up x4 / x8.

  python -I edl_gen.py   -> edl_body.json (then: python -I body.py)
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
JOBS = Path.home() / ".claude/gtavi-claudecode/jobs"
F1, F2, F3 = "2026-11-24 11-42-22.mp4", "2026-11-24 11-46-55.mp4", "2026-11-24 12-06-36.mp4"
# (file, start, end, death_at, section card, death number, extra death caption)
ATTEMPTS = [
    (F1, 2.2, 148.0, 142.0, None, 1, None),        # intro already ends on "ATTEMPT #1"
    (F2, 2.2, 166.0, 158.0, "att2", 2, "pig"),     # shot by a Stray while chasing a pig
    (F2, 209.5, 724.0, 718.0, "att3", 3, None),    # Enderman
    (F3, 16.0, 572.0, 565.0, "att4", 4, "frost"),  # Frost Lucky Block again -> Ice Soldier
]
# lucky block openings seen in the OCR loot popups: (file, t, sticker, caption)
LOOT = [
    (F1, 136, "st_happy", "sunflowers"),
    (F2, 89, "st_happy", None),
    (F2, 232, "st_sly", "armor"),          # Old Lucky Leggings / Helmet (Rare)
    (F2, 600, "st_sly", None),             # lucky blade with bleeding
    (F3, 48, "st_shock", None),            # Rotating Lucky Block
    (F3, 173, "st_happy", None),           # a flag (Common)
    (F3, 269, "st_sly", "thor"),           # Thor's Hammer (Rare)
    (F3, 497, "st_happy", "morbin"),       # Morbin' Sheep
    (F3, 546, "st_shock", None),           # Frost Lucky Block again (caption comes with the death below)
]
MENU = re.compile(r"Advancements|Open to LAN|Customization|Video Settings|Controls|Singleplayer|Game ?Mode|Loading terrain|"
                  r"Saving world|Select World|Joining world|render dist|Face Culling|Music|Impact|Fullscreen|VSync|"
                  r"Framerate|Search options|Shader Packs", re.I)

ev = json.load(open(HERE / "events.json", encoding="utf-8"))
menus = {f: [t for t, _, x in es if MENU.search(x)] for f, es in ev.items()}
peaks = {}
for d in JOBS.iterdir():
    c = json.load(open(d / "candidates.json"))
    peaks.setdefault(Path(c["source"]).name, []).extend(k["peak"] for k in c["candidates"] if k["score"] >= 1.3)

pieces, overlays = [], []
for f, s, e, death, card, n, cap in ATTEMPTS:
    sec = [0] * int(e - s + 1)                                  # per second: 2 = menu (drop), 1 = keep 1x, 0 = speed up

    def mark(a, b, v):
        for i in range(max(0, int(a - s)), min(len(sec), int(b - s) + 1)):
            sec[i] = max(sec[i], v)
    mark(s, s + 8, 1); mark(death - 15, e, 1)
    for p in peaks.get(f, []): mark(p - 15, p + 20, 1)
    for g, t, *_ in LOOT:
        if g == f: mark(t - 5, t + 6, 1)
    for t in menus.get(f, []):
        if s <= t <= e and not (death <= t <= e): mark(t - 1, t + 1.5, 2)
    # runs -> pieces (menus dropped, short gaps absorbed into 1x)
    runs, i = [], 0
    while i < len(sec):
        j = i
        while j < len(sec) and sec[j] == sec[i]: j += 1
        runs.append([sec[i], s + i, min(e, s + j)]); i = j
    for r in runs:
        if r[0] == 0 and r[2] - r[1] < 4: r[0] = 1
    for v, a, b in runs:
        if v == 2 or b - a < 0.5: continue
        sp = 1 if v == 1 else (2 if b - a <= 30 else 4)
        if pieces and pieces[-1][0] == f and pieces[-1][3] == sp and abs(pieces[-1][2] - a) < 1e-6:
            pieces[-1][2] = b                                     # merge with the previous piece
        else:
            pieces.append([f, a, b, sp])
    if card: overlays.append([card, f, s, 2.6, "(W-w)/2", "40"])
    overlays += [["xmark", f, death + 0.2, 1.6, "(W-w)/2", "(H-h)/2"], [f"skull{n}", f, death + 0.3, 4.5, "W-w-30", "230"],
                 ["st_cry", f, death + 0.6, 2.6, "W-w-60", "H-h-160"]]
    if cap == "pig": overlays.append(["pig", f, death + 0.3, 3.0, "(W-w)/2", "40"])
    if cap == "frost": overlays.append(["frost", f, 545.5, 2.6, "(W-w)/2", "40"])
for f, t, st, cap in LOOT:
    overlays.append([st, f, t + 0.5, 2.4, "W-w-60", "H-h-160"])
    if cap: overlays.append([cap, f, t + 0.3, 2.6, "(W-w)/2", "40"])
pieces.append(["@freeze", 571, 578, 1])
overlays += [["end4", "@freeze", 571.3, 3.0, "(W-w)/2", "40"], ["att5", "@freeze", 574.4, 3.5, "(W-w)/2", "(H-h)/2"]]

json.dump({"freeze_src": F3, "pieces": pieces, "overlays": overlays}, open(HERE / "edl_body.json", "w", encoding="utf-8"), indent=1)
total = sum((b - a) / sp for _, a, b, sp in pieces)
print(f"{len(pieces)} pieces, body {total / 60:.1f} min (+ intro)")
for p in pieces: print(f"  {p[0][-12:-4]} {p[1]:7.1f}-{p[2]:7.1f} x{p[3]}")
