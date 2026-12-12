"""EDL generator for 'cảnh luffy maco .mp4': Luffy vs Kaido -> Marco Phoenix + Busoshoku Haki showcase.

  python -I mc-intro/edl_gen_luffy_marco.py   -> mc-intro/edl_luffy_marco.json
  python -I mc-intro/body.py edl_luffy_marco.json -> done/Luffy_vs_Kaido_Marco_Phoenix.mp4
"""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
F = "cảnh luffy maco .mp4"
FPS = 30

# (file, a, b, speed, fx)
# Note: HUD & UI gaps (0:05-0:08, 0:17-0:19, 0:55-1:29, 2:40-2:52, 4:45-4:51, 8:55) are cut out cleanly.
PIECES = [
    # ---- HOOK: flash-forward to Marco Hoo-In vortex, then snap to Kaido ----
    (F, 445.0, 448.2, 0.85, ""),
    (F, 267.0, 269.0, 0.85, "zoom:1.15"),

    # ---- ACT 1: Luffy vs Kaido (the beatdown) ----
    (F,  22.0,  25.0, 1.0, ""),
    (F,  25.0,  26.2, 1.0, "zoom:1.18"),
    (F,  26.2,  29.0, 1.0, ""),
    (F,  29.0,  30.2, 1.0, "zoom:1.18"),
    (F,  30.2,  38.5, 1.0, ""),
    (F,  38.5,  42.9, 1.0, ""),
    (F,  43.0,  44.8, 1.0, "freeze+zoom:1.25"),

    # ---- ACT 2: Spawning Luffy & Eating Tori Tori no Mi: Phoenix ----
    (F,  90.8,  94.0, 1.0, ""),
    (F,  96.2,  98.6, 1.0, "zoom:1.2"),
    (F, 100.8, 102.6, 1.0, ""),
    (F, 107.5, 111.0, 1.0, ""),
    (F, 111.0, 112.5, 1.0, "zoom:1.15"),
    (F, 112.5, 121.8, 1.0, ""),
    (F, 129.8, 136.8, 1.0, ""),
    (F, 138.0, 147.0, 1.0, ""),
    (F, 147.0, 150.5, 0.65, ""),
    (F, 152.0, 154.5, 1.0, ""),
    (F, 154.5, 157.5, 0.6, ""),

    # ---- ACT 3: Marco Phoenix Full Skill Showcase (Day) ----
    (F, 181.2, 184.8, 1.0, ""),
    (F, 188.5, 193.5, 1.0, ""),
    (F, 206.0, 208.5, 1.0, ""),
    (F, 208.5, 212.5, 0.55, ""),
    (F, 220.5, 223.5, 1.0, ""),
    (F, 224.0, 227.5, 0.7, ""),
    (F, 243.5, 249.0, 1.0, ""),
    (F, 260.0, 263.5, 1.0, ""),
    (F, 266.5, 268.0, 1.0, ""),
    (F, 268.0, 272.5, 0.55, "zoom:1.12"),

    # ---- ACT 4: Spawning Zoro & Sunset/Night Chaos ----
    (F, 300.5, 302.0, 1.0, ""),
    (F, 302.0, 303.2, 1.0, "freeze+zoom:1.25"),
    (F, 302.5, 309.5, 1.0, ""),
    (F, 313.5, 319.5, 1.0, ""),
    (F, 326.5, 333.0, 1.0, ""),
    (F, 375.5, 380.5, 0.65, ""),
    (F, 417.5, 423.0, 1.0, ""),
    (F, 424.0, 430.5, 1.0, ""),
    (F, 436.5, 442.0, 0.6, ""),
    (F, 445.0, 451.0, 0.6, "zoom:1.15"),
    (F, 468.0, 473.5, 1.0, ""),

    # ---- ACT 5: Busoshoku Haki Unlocked & Grand Finale ----
    (F, 491.5, 495.5, 1.0, ""),
    (F, 498.5, 500.8, 1.0, ""),
    (F, 500.8, 502.8, 1.0, "freeze+zoom:1.3"),
    (F, 500.8, 504.0, 1.0, ""),
    (F, 506.0, 510.5, 0.6, ""),
    (F, 520.5, 528.5, 1.0, ""),
    (F, 551.0, 559.5, 1.0, ""),
    (F, 569.0, 573.0, 1.0, ""),
    (F, 594.0, 598.0, 1.0, ""),
    (F, 608.5, 613.0, 1.0, ""),
    (F, 618.5, 622.5, 0.6, ""),
    (F, 622.5, 625.5, 1.0, "freeze"),
]

maps, t = [], 0.0
for f, a, b, sp, fx in PIECES:
    d = round((b - a) / sp * FPS) / FPS
    maps.append((f, a, b, sp, fx, t))
    t += d
TOTAL = t


def at(s, occ="last", freeze=False):
    hit = [m for m in maps if m[1] <= s <= m[2] and ("freeze" in m[4]) == freeze]
    if hit:
        _, a, b, sp, _, o = hit[0] if occ == "first" else hit[-1]
        return o if freeze else o + (s - a) / sp
    later = [m for m in maps if m[1] > s and "freeze" not in m[4]]
    if later:
        return min(later, key=lambda m: m[1])[5]
    raise ValueError(f"s={s} not mapped")


def piece_start(a, occ="last"):
    return [m for m in maps if m[1] == a][0 if occ == "first" else -1][5]


def clip_info(name):
    p = ROOT / "meme/clip" / f"{name}.webm"
    w, h = map(int, subprocess.check_output(
        ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(p)]
    ).decode().strip().split(","))
    d = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]
    ))
    return w, h, d


OV, SFX = [], []
CAP = ("(W-w)/2", "H-h-220")
TOP = ("(W-w)/2", "40")
CENTER = ("(W-w)/2", "(H-h)/2-50")
HUD = ("96", "130")  # inside the 1728px active frame (after 96px left blur bar)


def cap(name, t0, dur=2.4, pos=CAP):
    OV.append([name, "@out", round(t0, 3), dur, *pos])


def card(name, t0, dur, pos=CENTER):
    OV.append([name, "@out", round(t0, 3), dur, *pos])


def meme(name, t0, dur=3.0, vol=0.85, x="W-w-96"):
    w, h, d = clip_info(name)
    width = round(w * 350 / h)
    OV.append([f"meme/clip/{name}.webm", "@out", round(t0, 3), round(min(dur, d), 2), x, "(H-h)/2-20", width, vol])


def sticker(name, t0, dur=2.4, x="W-w-110"):
    OV.append([name, "@out", round(t0, 3), dur, x, "(H-h)/2-40"])


def sfx(name, t0, vol=0.8, maxd=None):
    SFX.append([f"meme/sfx/{name}.mp3", "@out", round(t0, 3), vol] + ([maxd] if maxd else []))


# ---------------- HOOK ----------------
cap("op_hook", 0.2, 2.5, TOP)
sfx("sfx_riser", 0.0, 0.7, 5.5)
sfx("sfx_transition_whoosh", piece_start(22.0) - 0.3, 0.85)

# ---------------- ACT 1: Kaido beatdown ----------------
t_act1 = piece_start(22.0)
card("op_title", t_act1 + 0.2, 3.8, TOP)
OV.append(["hud_op_kaido", "@out", round(t_act1 + 4.1, 3), round(at(44.8, freeze=True) + 1.8 - (t_act1 + 4.1), 3), *HUD])

cap("op_gatling", at(25.0), 2.5)
sfx("sfx_punch", at(25.0), 0.9)
sfx("bonk", at(29.0), 0.9)
sfx("sfx_falling_whistle", at(39.0), 0.7, 3.5)

f_die = at(43.0, freeze=True)
sfx("vine_boom", f_die, 0.95)
sfx("emotional_damage", f_die + 0.2, 0.85, 1.6)
card("op_kaido_rip", f_die, 1.8, CAP)
meme("crying_cat", f_die, 1.8, 0.7)

# ---------------- ACT 2: Luffy spawn + Marco Phoenix ----------------
t_act2 = piece_start(90.8)
OV.append(["hud_op_marco", "@out", round(t_act2, 3), round(piece_start(498.5) - t_act2, 3), *HUD])
sfx("sfx_transition_whoosh", t_act2 - 0.1, 0.8)
cap("op_luffy", t_act2 + 0.1, 2.2)
sfx("ding", t_act2 + 0.2, 0.8)

t_eat = at(96.2)
cap("op_phoenix", t_eat, 2.4)
sfx("sfx_sparkle", t_eat, 0.8, 2.5)
sfx("anime_wow", t_eat + 0.8, 0.85)

meme("happy_happy_cat", at(109.0), 3.2, 0.8)
sfx("sfx_fast_swoosh", at(111.0), 0.8)
sfx("sfx_bass_impact", at(118.5), 0.85)
meme("cat_banana_running", at(130.5), 3.2, 0.75)

cap("op_flight", at(143.0), 3.0, TOP)
sfx("sfx_wow_crowd", at(145.0), 0.8, 2.8)
meme("maxwell_cat", at(146.5), 3.5, 0.65)
sfx("sfx_dramatic_boom", at(154.5), 0.85, 3.0)

# ---------------- ACT 3: Phoenix Skill Showcase ----------------
sfx("sfx_explosion", at(182.0), 0.75)
sfx("sfx_fast_swoosh", at(189.0), 0.75)

cap("op_whirlwind", at(207.5), 3.0, TOP)
meme("oiia_cat", at(208.5), 4.5, 0.85)
sfx("sfx_riser_metallic", at(207.0), 0.7, 2.5)

cap("op_ashes", at(221.0), 2.5)
sfx("sfx_glass_break", at(221.0), 0.8)

cap("op_flashbang", at(260.5), 2.5, TOP)
meme("cat_flashbang", at(260.5), 3.2, 0.85)

cap("op_hooin", at(268.0), 3.5, TOP)
sfx("sfx_sparkle", at(268.0), 0.75, 4.0)
sticker("m_shocked_cat", at(269.0), 3.0)

# ---------------- ACT 4: Spawning Zoro & Night Chaos ----------------
f_zoro = at(302.0, freeze=True)
sfx("vine_boom", f_zoro, 0.95)
cap("op_zoro", f_zoro, 2.2, CAP)
meme("huh_cat", at(303.0), 2.3, 0.85)

sfx("sfx_bass_impact", at(314.0), 0.8)
sfx("sfx_glass_break", at(330.0), 0.75)
sticker("m_side_eye_cat", at(376.0), 3.0)
sfx("sfx_explosion", at(418.0), 0.75)
meme("animal_shocked_gorilla", at(437.0), 3.5, 0.75)
sfx("anime_wow", at(446.0), 0.85)
sfx("sfx_sparkle", at(468.5), 0.7, 3.0)

# ---------------- ACT 5: Busoshoku Haki & Finale ----------------
sfx("sfx_explosion", at(492.0), 0.75)

t_haki_start = piece_start(498.5)
OV.append(["hud_op_haki", "@out", round(t_haki_start, 3), round(TOTAL - t_haki_start, 3), *HUD])

f_haki = at(500.8, freeze=True)
sfx("vine_boom", f_haki, 0.95)
sfx("sfx_victory", f_haki + 0.1, 0.85)
card("op_haki", f_haki, 2.2, CAP)
meme("cat_drum_swag", at(501.5), 3.5, 0.8)

sfx("sfx_glass_break", at(524.0), 0.75)
sfx("sfx_bass_impact", at(553.0), 0.85)
sfx("sfx_fast_swoosh", at(594.5), 0.8)
sfx("sfx_dramatic_boom", at(609.0), 0.8, 3.0)

f_end = at(622.5, freeze=True)
card("op_next", f_end, 2.9, CENTER)
sfx("sfx_dramatic_boom", f_end, 0.85, 2.8)

edl = {
    "src": "raw video",
    "out": "done/Luffy_vs_Kaido_Marco_Phoenix.mp4",
    "intro": None,
    "fill": True,
    "badges": False,
    "tmp": "tmp_luffy_marco",
    "freeze_src": F,
    "pieces": [[f, a, b, sp] + ([fx] if fx else []) for f, a, b, sp, fx in PIECES],
    "overlays": OV,
    "sfx": SFX,
}

out_json = HERE / "edl_luffy_marco.json"
out_json.write_text(json.dumps(edl, ensure_ascii=False, indent=1), encoding="utf-8")

# Self-checks
for o in OV:
    p = ROOT / o[0] if Path(o[0]).suffix else HERE / "ov" / f"{o[0]}.png"
    assert p.exists(), f"Missing overlay: {p}"
    assert o[2] + o[3] <= TOTAL + 0.05, f"Overlay past end: {o} > {TOTAL:.2f}"
for s_ in SFX:
    assert (ROOT / s_[0]).exists(), f"Missing SFX: {s_[0]}"

print(f"OK: {len(PIECES)} pieces, {len(OV)} overlays, {len(SFX)} sfx, total {TOTAL:.1f}s ({TOTAL/60:.2f} min)")
