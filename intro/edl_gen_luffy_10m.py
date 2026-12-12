"""EDL generator for 10-minute Luffy vs Kaido -> Marco Phoenix + Busoshoku Haki edit.
Uses smooth keyframe zoom/pan, camera shake, and full-screen cutaway memes (no corner stickers).

  python -I mc-intro/edl_gen_luffy_10m.py
  python -I mc-intro/render_kframe.py edl_luffy_10m.json
"""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
I = "Intro luffy.mp4"
M = "cảnh luffy maco .mp4"
FPS = 30

# Cutaway helpers
C_NUKE = "@cut/cut_boom_nuke.mp4"
C_BOOM = "@cut/cut_boom_text.mp4"
C_BOX = "@cut/cut_cat_shadowboxing.mp4"
C_CRY = "@cut/cut_crying_cat.mp4"
C_HUH = "@cut/cut_huh_cat.mp4"
C_FLASH = "@cut/cut_cat_flashbang.mp4"
C_OIIA = "@cut/cut_oiia_spin.mp4"
C_GORILLA = "@cut/cut_gorilla_shock.mp4"
C_YELL = "@cut/cut_cat_yelling.mp4"
C_SWAG = "@cut/cut_cat_drum_swag.mp4"
C_SB = "@cut/cut_sb_moments.mp4"

# (file, a, b, speed, fx)
# Note: All inventory/Mastery/chat gaps in both Intro luffy.mp4 and cảnh luffy maco .mp4 are excluded.
PIECES = [
    # ==================== HOOK (0:00 - ~0:11) ====================
    (M, 445.0, 448.0, 0.8, "kzoom:1.0->1.22"),
    (M, 267.5, 269.5, 0.85, "kzoom:1.15->1.0"),
    (C_NUKE, 0.0, 1.5, 1.0, ""),

    # ==================== PART 1: Steve vs Kaido (Intro luffy.mp4) ====================
    (I,  0.0,   5.5, 1.0, "kzoom:1.0->1.18"),
    (I,  5.5,  11.5, 1.0, ""),
    (I, 24.0,  28.5, 1.0, "kzoom:1.0->1.22"),
    (I, 49.0,  61.5, 1.0, ""),
    (I, 61.5,  64.0, 1.0, "shake"),
    (I, 64.0,  77.5, 1.0, ""),
    (I, 77.5,  81.5, 0.8, "shake"),                 # Gatling clash vs Kaido
    (C_BOX, 0.0, 2.2, 1.0, ""),                     # Full-screen Cat Shadowboxing cutaway!
    (I, 81.5,  92.5, 1.0, ""),
    (I, 92.5,  94.8, 1.0, "freeze+kzoom:1.0->1.35"),# QuanAQH was slain by Kaido!
    (C_CRY, 0.0, 2.2, 1.0, ""),                     # Full-screen Crying Cat cutaway

    # ==================== PART 2: White Suit Upgrade (Intro luffy.mp4) ====================
    (I, 166.0, 178.0, 1.0, "kzoom:1.0->1.15"),
    (I, 178.0, 187.5, 1.0, ""),
    (I, 199.0, 206.0, 1.0, "kzoom:1.0->1.2"),
    (I, 206.0, 211.0, 0.75, "shake"),               # Kaido club smash
    (I, 211.0, 224.0, 1.0, ""),
    (I, 224.0, 229.0, 1.0, "kzoom:1.0->1.18"),      # Sky rocket + Rifle
    (I, 229.0, 236.5, 0.85, "shake"),               # Massive Gatling dust cloud
    (C_YELL, 0.0, 2.0, 1.0, ""),                    # Full-screen screaming cat cutaway
    (I, 273.0, 280.0, 1.0, ""),                     # Round 3 Gatling
    (I, 290.0, 303.0, 1.0, ""),                     # Kaido vs White Suit
    (I, 303.0, 310.0, 0.8, "shake"),                # Knocked into deep crater!
    (C_BOOM, 0.0, 1.6, 1.0, ""),                    # Full-screen BOOM cutaway
    (I, 310.0, 326.0, 1.0, ""),
    (I, 344.0, 372.0, 1.0, ""),                     # Chasing Kaido into snowy mountains
    (I, 372.0, 386.0, 1.0, "kzoom:1.0->1.15"),      # Snowy biome battle
    (I, 386.0, 394.5, 1.0, "shake"),                # Crater fall
    (I, 395.0, 396.6, 1.0, "freeze+kzoom:1.0->1.38"),# Hilarious Steve close-up face!
    (C_HUH, 0.0, 2.0, 1.0, ""),                     # Full-screen HUH cat cutaway
    (I, 398.5, 405.5, 0.85, "shake"),               # Red screen final smash
    (C_SB, 0.0, 1.9, 1.0, ""),                      # SpongeBob: A few moments later...

    # ==================== PART 3: Final Kaido Battle -> Death (cảnh luffy maco .mp4) ====================
    (M,  0.0,   4.0, 1.0, "kzoom:1.0->1.2"),
    (M, 20.0,  26.5, 1.0, "kzoom:1.0->1.18"),
    (M, 26.5,  31.5, 1.0, "shake"),                 # Intense Gatling punches
    (C_BOX, 0.0, 2.3, 1.0, ""),                     # Cat Shadowboxing throwing hands!
    (M, 31.5,  38.5, 1.0, "shake"),
    (M, 38.5,  42.9, 1.0, "kzoom:1.0->1.22"),       # Launched across the sky
    (M, 43.0,  45.2, 1.0, "freeze+kzoom:1.0->1.35"),# You Died! QuanAQH was pissed to death
    (C_NUKE, 0.0, 2.2, 1.0, ""),                    # Full-screen nuclear boom!
    (C_CRY, 0.0, 2.0, 1.0, ""),                     # Crying cat reaction

    # ==================== PART 4: Becoming MARCO & Fighting LUFFY (cảnh luffy maco .mp4) ====================
    (M,  90.8,  94.5, 1.0, "kzoom:1.0->1.22"),      # Spawning Monkey D. Luffy
    (M,  96.0,  98.6, 1.0, "kzoom:1.0->1.3"),       # Eating Tori Tori no Mi: Phoenix
    (M, 100.8, 102.6, 1.0, "kzoom:1.15->1.0"),      # Blue Phoenix flames ignite
    (M, 107.5, 114.5, 1.0, "shake"),                # Blue Blitz vs Luffy!
    (M, 114.5, 125.0, 1.0, ""),
    (M, 125.0, 138.0, 1.0, "kzoom:1.0->1.15"),
    (M, 138.0, 146.5, 1.0, "kpan:lr"),              # Phoenix wingspan pan over camp!
    (M, 146.5, 151.0, 0.6, "kzoom:1.25->1.0"),      # Aerial slow-mo zoom-out reveal
    (M, 151.0, 154.5, 1.0, ""),
    (M, 154.5, 157.8, 0.65, "shake"),               # Aerial dive shockwave

    # ==================== PART 5: Full Phoenix Skill Showcase — Day (cảnh luffy maco .mp4) ====================
    (M, 174.5, 185.0, 1.0, ""),                     # Flying + Ongle burst
    (M, 185.0, 195.5, 1.0, "shake"),                # Pyreapple + Blue Bird
    (M, 195.5, 206.0, 1.0, "kpan:rl"),              # Aerial glide
    (M, 206.0, 211.0, 0.65, "kzoom:1.0->1.22"),     # Whirlwind green-cyan tornado!
    (C_OIIA, 0.0, 2.4, 1.0, ""),                    # Full-screen OIIA cat spinning cutaway!
    (M, 211.0, 220.5, 1.0, ""),
    (M, 220.5, 222.2, 1.0, "kzoom:1.0->1.2"),       # From Ashes crimson shatter starts...
    (C_NUKE, 0.0, 2.3, 1.0, ""),                    # ...PAUSE gameplay & cut to BOOM explosion!!
    (M, 223.8, 238.0, 0.8, "kzoom:1.25->1.0"),      # Rising out of ashes + Pyreapple burst!
    (M, 238.0, 255.0, 1.0, ""),                     # Combo attacks
    (M, 255.0, 262.0, 1.0, "shake"),                # Blinding Pyreapple blast!
    (C_FLASH, 0.0, 2.5, 1.0, ""),                   # Full-screen Flashbang Cat!
    (M, 266.0, 268.0, 1.0, ""),
    (M, 268.0, 273.5, 0.55, "kzoom:1.0->1.25"),     # Hoo-In giant white spinning vortex!
    (M, 273.5, 283.0, 1.0, ""),

    # ==================== PART 6: Spawning ZORO & Night Battle (cảnh luffy maco .mp4) ====================
    (M, 294.5, 302.0, 1.0, "kzoom:1.0->1.15"),      # Sunset dive
    (M, 302.0, 303.6, 1.0, "freeze+kzoom:1.0->1.32"),# Zoro spawns!
    (C_HUH, 0.0, 2.0, 1.0, ""),                     # Full-screen HUH cat!
    (M, 303.0, 314.0, 1.0, "shake"),                # Whirlwind engulfing Zoro!
    (M, 314.0, 327.0, 1.0, ""),                     # Hoo-In ground blast
    (M, 327.0, 329.5, 1.0, "kzoom:1.0->1.2"),       # Night From Ashes yellow glow -> crimson crack
    (C_BOOM, 0.0, 1.7, 1.0, ""),                    # Cut to BOOM text explosion!
    (M, 330.5, 348.0, 1.0, ""),                     # Night battle vs Luffy & Zoro
    (M, 368.0, 381.0, 0.75, "kzoom:1.0->1.2"),      # Night Hoo-In overhead vortex
    (M, 388.0, 392.0, 1.0, "shake"),                # From Ashes crimson crack #2
    (M, 415.0, 425.0, 1.0, "shake"),                # Ongle + Pyreapple magic burst
    (M, 425.0, 436.0, 1.0, "kpan:lr"),              # Blue Bird flame breath
    (M, 436.0, 442.0, 0.65, "kzoom:1.0->1.25"),     # Neon Whirlwind vortex
    (C_GORILLA, 0.0, 2.2, 1.0, ""),                 # Full-screen Shocked Gorilla cutaway!
    (M, 444.5, 452.0, 0.6, "kzoom:1.25->1.0"),      # Spread-wings Hoo-In slow-mo
    (M, 464.0, 475.0, 1.0, ""),                     # Starry Hoo-In
    (M, 480.0, 489.0, 1.0, "shake"),                # Blinding cyan-gold Pyreapple

    # ==================== PART 7: BUSOSHOKU HAKI & Grand Finale (cảnh luffy maco .mp4) ====================
    (M, 491.0, 498.5, 1.0, "shake"),                # Pyreapple explosion
    (M, 498.5, 500.8, 1.0, ""),
    (M, 500.8, 503.0, 1.0, "freeze+kzoom:1.0->1.35"),# Busoshoku Recovered!
    (C_SWAG, 0.0, 2.5, 1.0, ""),                    # Full-screen Cat Drum Swag celebration!
    (M, 500.8, 511.0, 0.75, "kzoom:1.0->1.18"),     # Neon Whirlwind
    (M, 514.0, 523.5, 1.0, ""),                     # From Ashes wings ring
    (M, 523.5, 525.2, 1.0, "kzoom:1.0->1.2"),       # From Ashes crimson crack...
    (C_NUKE, 0.0, 2.2, 1.0, ""),                    # ...cut to Nuclear BOOM!!
    (M, 526.0, 534.0, 1.0, ""),
    (M, 545.0, 560.5, 1.0, "shake"),                # Ongle dual rings + mega blast
    (M, 565.0, 575.0, 1.0, "kzoom:1.0->1.2"),       # Cave Whirlwind + starry Hoo-In
    (M, 593.0, 600.0, 1.0, "kpan:rl"),              # From Ashes speed rings
    (M, 608.0, 615.0, 1.0, "shake"),                # Blue Blitz massive flames
    (M, 618.0, 622.5, 0.6, "kzoom:1.0->1.2"),       # Ground white ring slow-mo
    (M, 622.5, 626.0, 1.0, "freeze+kzoom:1.0->1.25"),# Final freeze with end card!
]

maps, t = [], 0.0
for f, a, b, sp, fx in PIECES:
    d = round((b - a) / sp * FPS) / FPS
    maps.append((f, a, b, sp, fx, t))
    t += d
TOTAL = t


def at(file, s, occ="last", freeze=False):
    hit = [m for m in maps if m[0] == file and m[1] <= s <= m[2] and ("freeze" in m[4]) == freeze]
    if hit:
        _, a, b, sp, _, o = hit[0] if occ == "first" else hit[-1]
        return o if freeze else o + (s - a) / sp
    later = [m for m in maps if m[0] == file and m[1] > s and "freeze" not in m[4]]
    if later:
        return min(later, key=lambda m: m[1])[5]
    raise ValueError(f"{file} @ {s}s not mapped")


def piece_start(file, a, occ="last"):
    return [m for m in maps if m[0] == file and m[1] == a][0 if occ == "first" else -1][5]


OV, SFX = [], []
CAP = ("(W-w)/2", "H-h-220")
TOP = ("(W-w)/2", "40")
CENTER = ("(W-w)/2", "(H-h)/2-50")
HUD = ("96", "130")


def cap(name, t0, dur=2.5, pos=CAP):
    OV.append([name, "@out", round(t0, 3), dur, *pos])


def card(name, t0, dur, pos=CENTER):
    OV.append([name, "@out", round(t0, 3), dur, *pos])


def sfx(name, t0, vol=0.8, maxd=None):
    SFX.append([f"meme/sfx/{name}.mp3", "@out", round(t0, 3), vol] + ([maxd] if maxd else []))


# ---------------- HOOK ----------------
cap("op_hook", 0.2, 2.8, TOP)
sfx("sfx_riser", 0.0, 0.75, 5.5)
sfx("sfx_transition_whoosh", piece_start(C_NUKE, 0.0, "first") + 1.2, 0.85)

# ---------------- PART 1: Steve vs Kaido ----------------
p1_s = piece_start(I, 0.0)
p1_e = piece_start(I, 166.0)
card("op10_title", p1_s + 0.2, 4.0, TOP)
OV.append(["hud_op_steve", "@out", round(p1_s + 4.3, 3), round(p1_e - (p1_s + 4.3), 3), *HUD])
cap("op10_round1", at(I, 5.6), 2.5)
cap("op10_bazooka", at(I, 55.0), 2.4)
sfx("sfx_punch", at(I, 61.5), 0.9)
cap("op_gatling", at(I, 77.5), 2.5)
sfx("sfx_punch", at(I, 78.0), 0.9)

f_die1 = at(I, 92.5, freeze=True)
sfx("vine_boom", f_die1, 0.95)
card("op10_slain", f_die1, 2.2, CAP)
sfx("emotional_damage", piece_start(C_CRY, 0.0, "first"), 0.85, 2.0)

# ---------------- PART 2: White Suit Upgrade ----------------
p2_s = piece_start(I, 166.0)
p2_e = piece_start(M, 0.0)
OV.append(["hud_op_lucci", "@out", round(p2_s, 3), round(p2_e - p2_s, 3), *HUD])
cap("op10_upgrade", p2_s + 0.2, 2.5)
sfx("ding", p2_s + 0.2, 0.8)

cap("op10_axe", at(I, 206.0), 2.2)
sfx("sfx_bass_impact", at(I, 206.5), 0.85)
cap("op10_rocket", at(I, 224.0), 2.2)
sfx("sfx_fast_swoosh", at(I, 224.5), 0.8)
cap("op_gatling", at(I, 229.5), 2.4)

cap("op10_crater", at(I, 304.0), 2.5)
sfx("sfx_dramatic_boom", at(I, 304.0), 0.8, 2.5)

f_face = at(I, 395.0, freeze=True)
sfx("record_scratch", f_face, 0.9)
card("op10_closeup", f_face, 1.5, CAP)

# ---------------- PART 3: Final Kaido Battle -> Death ----------------
p3_s = piece_start(M, 0.0)
p3_e = piece_start(M, 90.8)
OV.append(["hud_op_kaido", "@out", round(p3_s, 3), round(p3_e - p3_s, 3), *HUD])
cap("op10_round3", p3_s + 0.2, 2.5)
cap("op_gatling", at(M, 27.0), 2.5)
sfx("sfx_falling_whistle", at(M, 39.0), 0.75, 3.5)

f_die2 = at(M, 43.0, freeze=True)
sfx("vine_boom", f_die2, 0.95)
card("op_kaido_rip", f_die2, 2.1, CAP)

# ---------------- PART 4: Becoming Marco & Fighting Luffy ----------------
p4_s = piece_start(M, 90.8)
p6_end_marco = piece_start(M, 498.5)
OV.append(["hud_op_marco", "@out", round(p4_s, 3), round(p6_end_marco - p4_s, 3), *HUD])
cap("op10_enough", p4_s + 0.1, 2.4)
sfx("sfx_transition_whoosh", p4_s - 0.1, 0.8)
cap("op_luffy", at(M, 92.8), 1.7)

t_eat = at(M, 96.0)
cap("op_phoenix", t_eat, 2.5)
sfx("sfx_sparkle", t_eat, 0.8, 2.5)
sfx("anime_wow", t_eat + 0.9, 0.85)

sfx("sfx_fast_swoosh", at(M, 108.0), 0.8)
sfx("sfx_bass_impact", at(M, 115.0), 0.85)
cap("op_flight", at(M, 142.0), 3.0, TOP)
sfx("sfx_wow_crowd", at(M, 146.5), 0.75, 3.0)
sfx("sfx_dramatic_boom", at(M, 154.5), 0.85, 3.0)

# ---------------- PART 5: Full Marco Skill Showcase — Day ----------------
cap("op10_ongle", at(M, 181.5), 2.2)
sfx("sfx_explosion", at(M, 182.0), 0.75)
cap("op10_pyreapple", at(M, 186.0), 2.2)
cap("op10_bluebird", at(M, 191.0), 2.2)
sfx("sfx_fast_swoosh", at(M, 191.0), 0.75)

cap("op_whirlwind", at(M, 206.5), 2.8, TOP)
sfx("sfx_riser_metallic", at(M, 206.0), 0.7, 2.5)

cap("op_ashes", at(M, 220.6), 1.6)
sfx("sfx_glass_break", at(M, 220.8), 0.8)

cap("op_flashbang", at(M, 258.5), 2.5, TOP)
cap("op_hooin", at(M, 268.0), 3.5, TOP)
sfx("sfx_sparkle", at(M, 268.0), 0.75, 4.0)

# ---------------- PART 6: Spawning Zoro & Night Battle ----------------
f_zoro = at(M, 302.0, freeze=True)
sfx("vine_boom", f_zoro, 0.95)
card("op_zoro", f_zoro, 1.5, CAP)

sfx("sfx_bass_impact", at(M, 314.0), 0.8)
cap("op_ashes", at(M, 327.2), 2.0)
sfx("sfx_glass_break", at(M, 327.5), 0.75)
sfx("sfx_sparkle", at(M, 376.0), 0.7, 3.0)
sfx("sfx_glass_break", at(M, 389.0), 0.75)

cap("op10_pyreapple", at(M, 417.5), 2.2)
sfx("sfx_explosion", at(M, 418.0), 0.75)
cap("op10_bluebird", at(M, 426.0), 2.4)
cap("op_whirlwind", at(M, 437.0), 2.8, TOP)
sfx("anime_wow", at(M, 445.5), 0.85)

# ---------------- PART 7: Busoshoku Haki & Grand Finale ----------------
sfx("sfx_explosion", at(M, 492.0), 0.75)
OV.append(["hud_op_haki", "@out", round(p6_end_marco, 3), round(TOTAL - p6_end_marco, 3), *HUD])

f_haki = at(M, 500.8, freeze=True)
sfx("vine_boom", f_haki, 0.95)
sfx("sfx_victory", f_haki + 0.1, 0.85)
card("op_haki", f_haki, 2.1, CAP)

cap("op_ashes", at(M, 523.6), 1.5)
sfx("sfx_glass_break", at(M, 523.7), 0.8)
sfx("sfx_bass_impact", at(M, 553.0), 0.85)
sfx("sfx_fast_swoosh", at(M, 594.5), 0.8)
sfx("sfx_dramatic_boom", at(M, 609.0), 0.8, 3.0)

f_end = at(M, 622.5, freeze=True)
card("op_next", f_end, 3.3, CENTER)
sfx("sfx_dramatic_boom", f_end, 0.85, 3.0)

edl = {
    "src": "raw video",
    "out": "done/Luffy_vs_Kaido_Marco_10min.mp4",
    "intro": None,
    "fill": True,
    "badges": False,
    "tmp": "tmp_luffy_10m",
    "freeze_src": M,
    "pieces": [[f, a, b, sp] + ([fx] if fx else []) for f, a, b, sp, fx in PIECES],
    "overlays": OV,
    "sfx": SFX,
}

out_json = HERE / "edl_luffy_10m.json"
out_json.write_text(json.dumps(edl, ensure_ascii=False, indent=1), encoding="utf-8")

# Self-checks
for o in OV:
    p = ROOT / o[0] if Path(o[0]).suffix else HERE / "ov" / f"{o[0]}.png"
    assert p.exists(), f"Missing overlay: {p}"
    assert o[2] + o[3] <= TOTAL + 0.05, f"Overlay past end: {o} > {TOTAL:.2f}"
for s_ in SFX:
    assert (ROOT / s_[0]).exists(), f"Missing SFX: {s_[0]}"
for f, a, b, sp, fx in PIECES:
    if f.startswith("@cut/"):
        assert (HERE / "cutaways" / f.split("/", 1)[1]).exists(), f"Missing cutaway: {f}"

print(f"OK: {len(PIECES)} pieces, {len(OV)} overlays, {len(SFX)} sfx, total {TOTAL:.1f}s ({TOTAL/60:.2f} min)")
