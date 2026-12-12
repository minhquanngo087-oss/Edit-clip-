"""EDL for video B "Minecraft, But I Can Only Use the LAST Lucky Block's Item" (take 2026-11-25).
Moments were checked frame by frame (mc-intro/tmp_b/journal_results.json): 1 kill (Bob, 315.6), deaths at 623.7 / 823.3 / 907.7.

  python -I edl_gen_b.py   -> edl_b.json   (then: python -I body.py edl_b.json)
Every overlay/sfx is written with output seconds ("@out"), computed here, because the hook replays the last death
(the same source seconds appear twice) and freeze pieces repeat a source second.
"""
import asyncio
import hashlib
import json
import subprocess
from pathlib import Path

import edge_tts

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
M, S = "2026-11-25 03-13-01.mp4", "2026-11-25 03-11-26.mp4"
FPS = 30

def hits(a, b, ts, d=0.17):
    """1x piece a..b with a short zoom punch on every hit (ladder vs skeleton)"""
    out, cur = [], a
    for t in ts:
        out += [(M, cur, t, 1, ""), (M, t, t + d, 1, "zoom:1.12")]; cur = t + d
    return out + [(M, cur, b, 1, "")]


# (file, a, b, speed, fx) in source seconds; fx "freeze" holds frame a for b-a seconds
PIECES = [
    # hook: flash-forward to death 3, then the title
    (M, 900.5, 906.6, 1, ""), (M, 906.6, 907.9, 0.5, ""), (M, 908.3, 909.8, 1, "freeze"),
    (S, 10.5, 16.0, 1, ""), (S, 21.0, 23.5, 1, "freeze"), (M, 2.0, 9.5, 1, ""),
    # first block: Affinity Bow
    (M, 34.8, 64.5, 2, ""), (M, 64.5, 84, 1, ""), (M, 84, 110.5, 2, ""),
    (M, 110.5, 125.5, 1, ""), (M, 125.5, 146.7, 2, ""), (M, 151.5, 158.3, 2, ""), (M, 158.3, 160, 1, ""),
    # cube of lucky blocks, Hermes, bye bow
    (M, 167.7, 176.5, 1, ""), (M, 176.5, 186.0, 2, ""), (M, 186.0, 187, 1, ""), (M, 187, 197.2, 2, ""),
    (M, 197.2, 203.5, 1, ""), (M, 203.5, 220.5, 2, ""),
    # Bob
    (M, 220.5, 224.3, 1, ""), (M, 224.3, 225.8, 1, "freeze+zoom:1.35"), (M, 224.3, 233, 1, ""),
    (M, 233, 259, 2, ""), (M, 259, 268, 1, ""), (M, 268, 309, 2, ""),
    (M, 309, 315.0, 1, ""), (M, 315.0, 317.0, 0.5, ""), (M, 317.0, 322, 1, ""),
    # andesite, emerald pillar
    (M, 322, 365, 2, ""), (M, 365, 386, 1, ""), (M, 386, 387.5, 1, "freeze+zoom:1.3"), (M, 386, 394, 1, ""),
    # sticks, villager, horse armor, Enraged Chestplate
    (M, 394, 476, 2, ""), (M, 476, 481, 1, ""), (M, 481, 494.5, 1, ""), (M, 494.5, 500.5, 1, ""), (M, 500.5, 508.5, 1, ""),
    (M, 508.5, 519.5, 1, ""), (M, 519.5, 523.5, 2, ""), (M, 523.5, 525.5, 1, ""), (M, 525.5, 540.5, 1, ""),
    (M, 540.5, 541.8, 1, ""), (M, 541.8, 543.3, 1, "freeze+zoom:1.3"), (M, 541.8, 543, 1, ""),
    (M, 543, 547, 2, ""), (M, 547, 548, 1, ""), (M, 548, 568.5, 2, ""), (M, 568.5, 571.4, 1, ""),
    # lAAAAder, rule break, Curse of Vanishing, death 1
    (M, 574.6, 579, 1, ""), (M, 580.8, 582.6, 2, ""), (M, 582.6, 590, 1, ""), (M, 590, 599.4, 2, ""),
    (M, 599.4, 603.4, 1, ""), (M, 603.9, 604.4, 1, ""), (M, 604.4, 607.4, 1, "freeze"),
    (M, 606.4, 615, 2, ""), (M, 615, 620.5, 2, ""), (M, 620.5, 622.4, 1, ""), (M, 622.4, 623.9, 0.5, ""), (M, 623.9, 626, 1, ""),
    # Frost Lucky Block dud, creeper, corpse, skeleton, death 2
    (M, 626, 703, 2, ""), (M, 703, 705.2, 1, ""), (M, 705.2, 706.7, 1, "freeze+zoom:1.3"), (M, 705.2, 711, 1, ""),
    (M, 711, 718.5, 2, ""), (M, 718.5, 722, 1, ""), (M, 722, 766.5, 2, ""), (M, 766.5, 772, 1, ""), (M, 772, 785.5, 1, ""),
    *hits(785.5, 798, [795.6, 796.0, 796.5, 797.0]), (M, 798, 816, 1, ""), *hits(816, 822.0, [817.0, 817.75, 818.4, 820.3, 821.3, 821.8]), (M, 822.0, 828.2, 1, "freeze+dream"), (M, 822.0, 823.6, 0.5, ""), (M, 823.6, 824.5, 1, ""),
    # stick, zombies + blood, Dread Hound, death 3, rage quit
    (M, 825.9, 848, 2, ""), (M, 848, 849.5, 1, ""), (M, 849.5, 869.5, 2, ""),
    (M, 869.5, 874.3, 1, ""), (M, 874.3, 875.8, 1, "freeze"), (M, 874.3, 876, 1, ""),
    (M, 876, 884, 1, ""), (M, 884, 888, 1, ""), (M, 888, 900.5, 1, ""),
    (M, 900.5, 906.6, 1, ""), (M, 906.6, 907.9, 0.5, ""), (M, 907.9, 909.0, 1, ""),
    (M, 911.0, 915.0, 1, ""), (M, 916.0, 923.0, 1, "freeze"),
]

maps, t = [], 0.0
for f, a, b, sp, fx in PIECES:
    d = round((b - a) / sp * FPS) / FPS                    # same rounding as body.py
    maps.append((f, a, b, sp, fx, t)); t += d
TOTAL = t


def at(f, s, occ="last", freeze=False):
    """source second -> output second; occ "first" = the hook replay; freeze=True = the held frame of a freeze piece"""
    hit = [m for m in maps if m[0] == f and m[1] <= s <= m[2] and ("freeze" in m[4]) == freeze]
    if hit:
        g, a, b, sp, fx, o = hit[0] if occ == "first" else hit[-1]
        return o if freeze else o + (s - a) / sp
    later = [m for m in maps if m[0] == f and m[1] > s and "freeze" not in m[4]]
    if later:                                                # inside a cut: snap to the next kept piece
        return min(later, key=lambda m: m[1])[5]
    raise ValueError(f"{f} @ {s}")


def piece_start(f, a, occ="last"):
    return [m for m in maps if m[0] == f and m[1] == a][0 if occ == "first" else -1][5]


def clip_info(name):
    p = ROOT / "meme/clip" / f"{name}.webm"
    w, h = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                                             "-of", "csv=p=0", str(p)]).decode().strip().split(","))
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))
    return w, h, d


OV, SFX = [], []
CAP = ("(W-w)/2", "H-h-230")           # captions: lower middle (top-left = mob panel, top-centre = block tooltip)
CENTER = ("(W-w)/2", "(H-h)/2-60")
STAMP = ("10", "360")                  # rating stamps: left, under the HUD
HUD, LUCK = ("-10", "170"), ("-10", "236")


def cap(name, t, dur=2.5, pos=CAP):
    OV.append([name, "@out", round(t, 3), dur, *pos])


def card(name, t, dur, pos=CENTER):
    OV.append([name, "@out", round(t, 3), dur, *pos])


def meme(name, t, dur=3.0, vol=0.9, x="W-w+40"):
    w, h, d = clip_info(name)
    width = round(w * 360 / h)                             # all memes ~360 px tall, whatever their frame
    OV.append([f"meme/clip/{name}.webm", "@out", round(t, 3), round(min(dur, d), 2), x, "(H-h)/2-20", width, vol])


def sticker(name, t, dur=2.5):
    OV.append([name, "@out", round(t, 3), dur, "W-w-20", "(H-h)/2-40"])


def sfx(name, t, vol=0.8, maxd=None):
    """maxd: cut a long sound (with a short fade) so it does not run into the next scene"""
    SFX.append([f"meme/sfx/{name}.mp3", "@out", round(t, 3), vol] + ([maxd] if maxd else []))


SB = {"tl_year": "sb_one_year_later", "tl_hours": "sb_two_hours_later", "tl_minutes": "sb_few_moments_later",
      "tl_eternity": "sb_one_eternity_later"}   # original SpongeBob time cards (user: video is only sent to OTA for review)


def tl(name, t):
    clip = SB[name]
    OV.append([f"meme/clip/{clip}.webm", "@out", round(t, 3), round(clip_info(clip)[2], 2), "0", "0", 1920, 1.0])


# ---------------- hook (first occurrence of 900.5-909.8) ----------------
h = lambda s: at(M, s, "first")
cap("cap_salvation", h(901.3), 2.0); sfx("sfx_sparkle", h(901.3), 0.8, 2.0)
meme("cat_wet_staring", h(904.6), 2.0)
sfx("sfx_heartbeat", h(905.8), 0.9)
f3 = at(M, 908.3, "first", freeze=True)
card("b_death3", f3, 1.5); cap("cap_hook", f3, 1.5); sfx("record_scratch", f3 + 1.2, 0.9)
OV += [["hud_k1_d2", "@out", 0, round(h(907.7), 3), *HUD], ["hud_luck2", "@out", 0, round(h(907.7), 3), *LUCK],
       ["hud_k1_d3", "@out", round(h(907.7), 3), round(f3 + 1.5 - h(907.7), 3), *HUD],
       ["hud_luck0", "@out", round(h(907.7), 3), round(f3 + 1.5 - h(907.7), 3), *LUCK]]

# ---------------- title, 0 luck, rules ----------------
t1 = piece_start(S, 10.5)
card("b_title", t1 + 0.2, 5.1); cap("cap_rewind", t1 + 0.1, 1.6); sfx("sfx_transition_whoosh", t1, 0.8)
t2 = piece_start(S, 21.0)
cap("cap_luck0", t2, 2.5, ("(W-w)/2", "40")); sfx("vine_boom", t2, 0.9); OV.append(["hud_luck0", "@out", round(t2, 3), 2.5, *LUCK])
t3 = piece_start(M, 2.0, "last")
card("b_rules", t3 + 0.2, 7.2)

# ---------------- body ----------------
b = lambda s: at(M, s)
bf = lambda s: at(M, s, freeze=True)
meme("happy_happy_cat", b(70.4), 3.5); card("b_rate7", b(71.0), 2.5, STAMP); sfx("ding", b(70.3))
cap("cap_bow", b(73.0)); sfx("bruh", b(73.2))
meme("oiia_cat", b(118.0), 4.0); cap("cap_stare", b(120.2))
sfx("vine_boom", b(172.0)); cap("cap_cube", b(172.1), 1.8)
cap("cap_hermes", b(174.1), 2.0); sfx("sfx_romanceeeeeeeeeee", b(174.1), 0.9)
cap("cap_petals", b(176.0), 2.0); sfx("sad_trombone", b(176.2)); card("b_rate1", b(176.3), 2.0, STAMP)
cap("cap_byebow", b(186.0)); meme("animal_crying_seal", b(186.1), 3.0, 0); sfx("sfx_ahh_see_you_again", b(186.1), 0.9, 5.8)
meme("side_eye_cat", b(197.6), 4.0, 0)
fb = bf(224.3); sfx("vine_boom", fb, 1.0); cap("cap_bob", fb, 1.5)
meme("cat_banana_running", b(224.6), 3.5); sfx("sfx_cartoon_running", b(224.7), 0.7)
cap("cap_fire", b(234.0), 3.0); sticker("m_this_is_fine", b(240.0), 3.0)
meme("cat_screaming", b(262.0), 3.0)
cap("cap_solong", piece_start(M, 268) - 3.0, 3.0); tl("tl_hours", piece_start(M, 268))
sfx("sfx_heartbeat", b(313.5), 0.9)
card("b_kill", b(316.9), 2.0, ("(W-w)/2", "300")); sfx("sfx_crowd_cheer", b(316.9), 0.8, 3.0); card("b_rate10", b(317.1), 2.5, STAMP)
cap("cap_bobkill", b(317.2))
cap("cap_noloot", b(319.8), 2.0); meme("animal_confused_monkey", b(320.0), 2.0); sfx("sfx_crickets", b(320.0), 0.7)
sticker("m_dog_judging", b(340.0), 3.0)
cap("cap_andesite", b(368.2)); card("b_rate2", b(368.4), 2.0, STAMP); sfx("bruh", b(368.4))
cap("cap_bigbrain", b(374.5), 2.0); sticker("m_smug_cat", b(374.7), 2.5)
sfx("sfx_ka_ching", b(385.6)); fe = bf(386); cap("cap_emerald", fe, 1.5); sfx("record_scratch", fe + 1.0)
tl("tl_minutes", piece_start(M, 394)); meme("animal_penguin_running", b(420.0), 4.0, 0.7); cap("cap_where", b(450.0), 3.0)
cap("cap_sticks", b(477.6), 2.0); card("b_rate1", b(477.8), 2.0, STAMP); sfx("sfx_wah_wah", b(477.8))
cap("cap_shop", b(496.0)); meme("dog_judging", b(496.3), 3.0)
cap("cap_horse", b(510.3)); meme("dog_listening_confused", b(510.5), 3.0)
sfx("sfx_victory", b(513.6), 0.6)
fc = bf(541.8); sfx("vine_boom", fc, 1.0); sfx("sfx_dramatic_boom", fc + 0.1, 0.7); cap("cap_enraged", fc, 1.5); card("b_rate9", fc + 0.2, 2.2, STAMP)
cap("cap_ladder", b(575.6)); meme("animal_screaming_goat", b(575.6), 2.0)
sticker("m_stare_cat", b(586.0), 2.5)
cap("cap_rulebreak", b(601.6)); sticker("m_side_eye_cat", b(601.8), 2.5); sfx("sfx_suspicious", b(601.8))
fv = bf(604.4); cap("cap_vanish", fv, 3.0); sfx("sfx_suspense_sting", fv)
card("b_death1", b(623.9), 2.5); cap("cap_husk", b(624.0), 2.2); meme("crying_cat", b(624.0), 4.0)
cap("cap_karma", b(625.3), 2.5)
tl("tl_eternity", piece_start(M, 626)); meme("cat_drum_swag", b(650.0), 4.0, 0)
ff = bf(705.2); cap("cap_frost", ff, 1.5)
cap("cap_dud", b(706.8), 2.0); sfx("windows_error", b(706.8)); meme("huh_cat", b(707.0), 2.37); sfx("sfx_crickets", b(709.0), 0.6)
sfx("sfx_suspicious", b(719.4), 0.7); sfx("sfx_laugh_track", b(721.6), 0.8, 4.0); cap("cap_noob", b(721.8))
cap("cap_kitty", b(751.0), 3.0); sfx("sfx_crowd_aww", b(751.2), 0.8)
cap("cap_press_f", b(767.2), 2.0); sfx("sad_violin", b(767.2), 0.6)
cap("cap_onlyladder", b(770.3), 2.2); card("b_rate1", b(770.5), 2.0, STAMP)
sfx("sfx_suspense_sting", b(786.0), 0.7); meme("cat_apple_running", b(790.0), 3.0); [sfx("bonk", b(t), 0.9) for t in (795.6, 796.0, 796.5, 797.0, 817.0, 817.75, 818.4, 820.3, 821.3, 821.8)]
meme("skeleton_shield", b(817.4), 3.5, 0.6, x="W-w-10")
cap("cap_hermes_idle", b(819.6))
# imagination cutaway (user liked the idea 2026-11-25): Hermes sneezes, the skeleton "dies", +1 kill... then reality. The real counter never changes.
g0 = bf(822.0)
cap("cap_dream", g0, 3.2, ("(W-w)/2", "40")); sfx("sfx_cute_sneeze", g0 + 1.1, 0.9, 1.6)
card("b_kill", g0 + 1.8, 1.4, ("(W-w)/2", "300")); sfx("ding", g0 + 1.8)
OV.append(["hud_k2_d1", "@out", round(g0 + 1.8, 3), 1.4, *HUD])
sfx("record_scratch", g0 + 3.3, 0.9); cap("cap_nochange", g0 + 3.4, 2.3)
card("b_death2", b(823.6), 2.5); cap("cap_skeleton", b(823.6), 2.2); meme("dog_crying", b(823.7), 3.5)
card("b_rate1", b(848.7), 2.0, STAMP); sfx("sad_trombone", b(848.7))
cap("cap_stick", b(873.4), 1.5); sfx("bonk", b(873.5))
fz = bf(874.3); sfx("vine_boom", fz); cap("cap_blood", fz, 1.5); meme("cat_banana_screaming", b(875.0), 3.0)
meme("dog_scared", b(884.6), 3.0); sfx("sfx_what", b(884.6), 0.8)
cap("cap_leave", b(893.0), 3.0); sfx("sfx_noooo", b(893.2), 0.8, 3.0)
cap("cap_salvation", b(901.3), 2.0); sfx("sfx_sparkle", b(901.3), 0.8, 2.0)
sfx("sfx_heartbeat", b(905.8), 0.9)
card("b_death3", b(907.9), 2.5); cap("cap_hound", b(908.0), 2.2); meme("sad_hamster", b(908.0), 4.0)
cap("cap_ragequit", b(911.2), 2.5)
fend = bf(916.0)
card("b_next", fend, 3.4); cap("cap_hermes_end", fend + 3.5, 3.5)   # Hermes running gag closes the video

# HUD: kill/death counter + luck meter, from the rules card to the end (source seconds of M, body occurrence)
KD = [(2.0, 0, 0), (316.9, 1, 0), (623.7, 1, 1), (823.3, 1, 2), (907.7, 1, 3)]
LK = [(2.0, 0), (70.3, 3), (174.0, 4), (176.0, 2), (224.1, 1), (316.9, 4), (368.0, 2), (386.0, 3), (388.0, 1),
      (541.5, 5), (575.4, 2), (623.7, 0), (625.0, 1), (707.0, 0), (721.5, 2), (769.0, 1), (823.3, 0), (901.2, 2), (907.7, 0)]
for seq, mk, pos in ((KD, lambda e: f"hud_k{e[1]}_d{e[2]}", HUD), (LK, lambda e: f"hud_luck{e[1]}", LUCK)):
    for i, e in enumerate(seq):
        t0 = t3 if i == 0 else b(e[0])
        t1_ = b(seq[i + 1][0]) if i + 1 < len(seq) else TOTAL
        OV.append([mk(e), "@out", round(t0, 3), round(t1_ - t0, 3), *pos])

# ---------------- AI voice-over (user asked for it 2026-11-25) ----------------
# (output second it should start, line). Facts follow the frame-checked moments (tmp_b/journal_results.json).
# A line is pushed later if it would talk over a meme clip's own audio or a voiced sound effect (see `protect`).
VO_VOICE, VO_RATE = "en-US-AndrewNeural", "+8%"
VOICE = [
    (h(900.6), "Two blue Lucky Blocks. Finally. This is my comeback."),
    (h(906.3), "Oh no."),
    (f3 + 0.05, "Yep. Third death. How did we get here?"),
    (t1 + 0.4, "Minecraft, but I can only use the last Lucky Block's item."),
    (t2 + 0.2, "Starting stats: zero luck. Great."),
    (t3 + 0.3, "The rules. I only keep what the newest Lucky Block gives me. Ten kills from Lucky Block mobs wins. Three deaths, and I lose."),
    (b(48), "No sword. No armor. Just me and a forest."),
    (b(60), "Then I spotted something pink."),
    (b(66), "A Pink Lucky Block, hiding in a tiny hut."),
    (b(74.5), "A bow! A real weapon! With zero arrows."),
    (b(78.5), "And by the rules, this bow is my whole life now."),
    (b(88), "So I went looking for the next Lucky Block."),
    (b(100), "The forest is huge. And very, very empty."),
    (b(112), "And found one. Floating. Spinning. In the water."),
    (b(122.6), "I completed a quest just by staring at it. Never even opened it."),
    (b(132), "Okay. A Lucky Block I can actually break, please."),
    (b(158.5), "There. Under the roof."),
    (b(169), "Please be good. Please be good."),
    (b(172.1), "Twenty-six Lucky Blocks?!"),
    (b(197.6), "Wait. Can I keep the bow too? No. Rules are rules. Maybe?"),
    (b(206), "Fine. Goodbye, bow. I have petals now. And a cat named Hermes."),
    (b(221), "A Lucky Block on a burning platform. Totally safe."),
    (fb + 0.1, "His name is Bob."),
    (b(225.5), "Full diamond armor. I have four flowers. So I ran."),
    (b(229.5), "But Bob didn't chase me. He just stood in the fire."),
    (b(236), "The fire is doing all the work. I'm just supervising."),
    (b(248), "Bob is losing health. Slowly. Very slowly."),
    (b(259.3), "And then I walked into the fire myself."),
    (b(265.0), "Oh my god, this is taking so long."),
    (b(272), "Two hours later. Bob is still on fire."),
    (b(290), "I punch him with flowers. The fire does the rest."),
    (b(310.5), "Wait. Bob has point two health left."),
    (b(315.1), "One more hit."),
    (b(315.9), "Kill number one! With flowers!"),
    (b(323), "And Bob dropped nothing. Not even dignity."),
    (b(334), "One kill down. Nine to go. How hard can it be?"),
    (b(352), "Spoiler: very hard."),
    (b(365.6), "A pink shrine. With lava. And a Lucky Block."),
    (b(369.2), "Sixty-four andesite. That's my weapon now."),
    (b(373.2), "At least andesite fixes lava."),
    (b(382), "Another shrine. Please be good."),
    (b(386.2), "Emeralds! A whole pillar of emeralds!"),
    (b(389), "And I don't have a pickaxe."),
    (b(392), "So I just left it there."),
    (b(399), "Finding the next Lucky Block took forever."),
    (b(410), "Nine more kills. Just nine. Why is this so hard?"),
    (b(436), "Seriously. Where are all the Lucky Blocks?"),
    (b(452), "I think the Lucky Blocks are hiding from me."),
    (b(466), "Finally. Pink."),
    (b(478.2), "Forty-four sticks. Bye, andesite."),
    (b(483), "Forty-four sticks is forty-four weapons. Technically."),
    (b(490), "Next Lucky Block. Come on."),
    (b(494.6), "A shopkeeper popped out."),
    (b(500), "He doesn't sell anything. He just stares."),
    (b(509.2), "Golden horse armor!"),
    (b(512.8), "I don't have a horse. Bye, sticks."),
    (b(517), "There's a Lucky Block on top of a pink tree."),
    (b(528), "Climbing a wool tree, holding horse armor. Totally normal."),
    (b(537), "Please be something good."),
    (b(542.0), "Enraged Chestplate! Plus one hundred percent damage!"),
    (b(552), "Finally. Something good. Hold that thought."),
    (b(574.7), "Next block."),
    (b(577.8), "A ladder. One ladder. That screams."),
    (b(584.5), "So by the rules, the chestplate has to go."),
    (b(588), "I'm fighting with a ladder now."),
    (b(600), "Okay, I'm wearing it. Just for a second. Nobody saw that."),
    (fv + 0.1, "Curse of Vanishing. Remember that."),
    (b(616), "A desert temple. And a Lucky Block right at the door."),
    (b(621.2), "Here goes nothing."),
    (b(629), "Death number one. A husk, one second after opening the block."),
    (b(638), "And the chestplate? Gone. Curse of Vanishing. Karma."),
    (b(650), "Two lives left. One kill. Zero weapons."),
    (b(664), "I respawned on top of a giant tree. With nothing."),
    (b(684), "Then I saw something blue."),
    (b(703.1), "Oh no. A Frost Lucky Block."),
    (ff + 0.1, "These killed me twice last time."),
    (b(709.3), "It gave me nothing. Absolutely nothing."),
    (b(714), "Not sure if that's better or worse."),
    (b(719.6), "A creeper is sneaking up on me."),
    (b(735), "It exploded in the water. Didn't even scratch me."),
    (b(745), "Now I just need my stuff back."),
    (b(757), "Hermes. Still waiting for me. Good kitty."),
    (b(767.4), "My own corpse. Rest in peace, me."),
    (b(770.6), "And I took only the ladder."),
    (b(776), "Night is coming. I have one ladder. This is fine."),
    (b(782), "Two lives. One kill. Nine to go."),
    (b(786.4), "A skeleton. And it already sees me."),
    (b(792.6), "Fine. Ladder versus skeleton."),
    (b(798.3), "One damage. It took one damage."),
    (b(805), "The skeleton is winning. Obviously."),
    (b(811), "Hermes, you traitorous loaf of cat!"),
    (g0 + 0.15, "One sneeze, one death, and I am a legend."), (g0 + 3.5, "It didn't happen. We are still losing."),
    (b(832), "Death number two. One life left."),
    (b(841), "Respawned on a tree. Again."),
    (b(849), "A stick. My new best weapon."),
    (b(856), "One life. Nine kills left. And a stick. My stick is tired."),
    (b(870.2), "Zombies. Two of them."),
    (fz + 0.1, "Is this blood?"),
    (b(878), "Half health. Bleeding. Swim!"),
    (b(882), "Swim, swim, swim."),
    (b(890), "Every mob in this world wants me dead."),
    (b(897), "Wait. What's that?"),
    (b(901.3), "Blue Lucky Blocks! I'm saved!"),
    (b(904.3), "Oh. Hi, doggy."),
    (b(913.2), "Three deaths. Challenge failed."),
    (fend + 0.4, "Next time: one death only?"),
    (fend + 3.6, "And Hermes? Still waiting."),
]
VO_DIR = HERE / "tmp_b" / "vo"; VO_DIR.mkdir(parents=True, exist_ok=True)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))


async def _tts(text, mp3):
    part = mp3.with_suffix(".part")                         # write under another name: an interrupted run must not leave a half file
    for attempt in range(4):                                # edge-tts sometimes returns NoAudioReceived; retry
        try:
            await edge_tts.Communicate(text, VO_VOICE, rate=VO_RATE).save(str(part)); part.replace(mp3); return
        except Exception:
            if attempt == 3: raise
            await asyncio.sleep(2)


# never talk over a meme clip that has its own sound, or over a sound effect that is itself a voice/song
def has_audio(p):
    return bool(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                         "-of", "csv=p=0", str(p)]).strip())


VOICED = ("romance", "see_you", "laugh", "noooo", "aww", "sfx_what")
protect = sorted([(o[2], o[2] + o[3]) for o in OV if o[0].startswith("meme/clip/") and len(o) > 7 and o[7] > 0 and has_audio(ROOT / o[0])] +
                 [(s_[2], s_[2] + min([dur(ROOT / s_[0]), *s_[4:]])) for s_ in SFX if any(k in s_[0] for k in VOICED)])
# lines that must land on their moment (they may overlap a meme's sound); every other line is dropped when it would arrive > 2 s late
MUST = {"One sneeze, one death, and I am a legend.", "It didn't happen. We are still losing.", "Yep. Third death. How did we get here?", "Minecraft, but I can only use the last Lucky Block's item.", "His name is Bob.",
        "Kill number one! With flowers!", "Enraged Chestplate! Plus one hundred percent damage!", "Death number one. A husk, one second after opening the block.",
        "Death number two. One life left.", "Three deaths. Challenge failed.", "Next time: one death only?", "And Hermes? Still waiting.",
        "Oh no. A Frost Lucky Block.", "Is this blood?", "Twenty-six Lucky Blocks?!", "Emeralds! A whole pillar of emeralds!",
        "The rules. I only keep what the newest Lucky Block gives me. Ten kills from Lucky Block mobs wins. Three deaths, and I lose."}
VO, free, moved, dropped, KEPT = [], 0.0, [], [], []
for want, text in sorted(VOICE):
    mp3 = VO_DIR / (hashlib.sha1(f"{VO_VOICE}|{VO_RATE}|{text}".encode()).hexdigest()[:16] + ".mp3")
    try:
        d = dur(mp3) if mp3.exists() else None
    except subprocess.CalledProcessError:                   # corrupt cache file (interrupted earlier run)
        d = None
    if d is None:
        mp3.unlink(missing_ok=True); asyncio.run(_tts(text, mp3)); d = dur(mp3)
    s_ = max(want, free + 0.12)
    if text not in MUST:
        while any(s_ < b2 and s_ + d > a2 for a2, b2 in protect):
            s_ = max(b2 for a2, b2 in protect if s_ < b2 and s_ + d > a2) + 0.1
        if s_ - want > 2.0:
            dropped.append(f"  {int(want // 60)}:{want % 60:04.1f}  {text}"); continue
    VO.append([mp3.relative_to(ROOT).as_posix(), round(s_, 3), 1.0]); KEPT.append(text)
    if s_ - want > 1.5: moved.append(f"  +{s_ - want:.1f}s  {int(s_ // 60)}:{s_ % 60:04.1f}  {text}")
    free = s_ + d

edl = {"src": "C:/Users/acer/Videos/OTA", "out": "done/Minecraft_Last_Lucky_Block_Item.mp4", "badges": False, "intro": None, "fill": False, "tmp": "tmp_b/cache",
       "freeze_src": M, "pieces": [[f, a, b_, sp] + ([fx] if fx else []) for f, a, b_, sp, fx in PIECES],
       "overlays": OV, "sfx": SFX, "voice": VO, "voice_script": [[v[1], t_] for v, t_ in zip(VO, KEPT)]}
json.dump(edl, open(HERE / "edl_b.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# self-checks: every asset exists, nothing ends past the video, pieces of the body run forward in time
for o in OV:
    p = ROOT / o[0] if Path(o[0]).suffix else HERE / "ov" / f"{o[0]}.png"
    assert p.exists(), p
    assert o[2] + o[3] <= TOTAL + 0.05, o
for s_ in SFX:
    assert (ROOT / s_[0]).exists(), s_[0]
body = [p for p in PIECES[6:] if p[0] == M and "freeze" not in p[4]]
assert all(x[2] <= y[1] + 1e-6 for x, y in zip(body, body[1:])), "body pieces overlap or go backwards"
ends = [(v[1], v[1] + dur(ROOT / v[0])) for v in VO]
assert all(e1 <= s2 for (_, e1), (s2, _) in zip(ends, ends[1:])), "voice lines overlap"
assert ends[-1][1] <= TOTAL, f"voice runs past the end ({ends[-1][1]:.1f} > {TOTAL:.1f})"
over = [(round(a, 1), round(e, 1)) for a, e in ends if any(a < b2 and e > a2 for a2, b2 in protect)]
talk = sum(e - a for a, e in ends)
print(f"{len(PIECES)} pieces, {len(OV)} overlays, {len(SFX)} sfx, total {TOTAL / 60:.2f} min")
print(f"voice: {len(VO)} lines, {talk:.0f}s of speech ({talk / TOTAL:.0%} of the video); moved > 1.5 s to avoid memes:")
print("\n".join(moved) or "  none")
print(f"dropped {len(dropped)} lines that would arrive late:"); print(*dropped, sep=chr(10))
print(f"{len(over)} lines overlap a meme/voiced sound (all key lines):", over)
