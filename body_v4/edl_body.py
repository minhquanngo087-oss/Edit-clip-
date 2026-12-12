# Noi dung BODY Ruby Says v4 (kich ban v4, thoai B01-B63). Clip D khong co tren acer -> dung A (cung dien bien) + C.
# Moc A/C do bang OCR phu de game 1 khung/s + contact sheet (2026-12-08).
# SEG: (ten, nguon, giay_bat_dau, do_dai_nguon, toc_do, zoom_tu, zoom_den, rung, sticker_Masha, hieu_ung, giu_tieng_game, crop)
#   hieu_ung: "" | freeze | static | rgb | flash | grain | slowblur ; giu_tieng_game: False | True | so (volume)
#   freeze: dung hinh o giay_bat_dau trong do_dai_nguon giay (toc_do=1) - dung khi Masha noi ma phu de Ruby dang hien (crop bo phu de)

TV_RUBY = (720, 260, 680, 383)    # vung TV khi dung tren tham, khong dinh phu de


def S(name, src, ss, ln, spd=1.0, z0=1.0, z1=1.08, shake=0, st=None, fx="", keep=True, crop=None):
    return (name, src, ss, ln, spd, z0, z1, shake, st, fx, keep, crop)


def F(name, src, ss, ln, st=None, crop=None, z0=1.0, z1=1.18, shake=0):
    return S(name, src, ss, ln, 1.0, z0, z1, shake, st, "freeze", False, crop)


CHAPTERS = [
    ("c1_dan", [
        S("hall", "A", 30.0, 6.0, z1=1.15, st="Men mo", fx="grain"),
        S("hall2", "A", 44.5, 3.5, z1=1.05, fx="grain"),
        S("kitchen", "A", 53.0, 2.5),
        S("drawing", "A", 55.5, 5.0, z1=1.3, st="Ngac nhien"),
        S("note", "A", 65.0, 4.5, z1=1.15, st="Buon"),
        S("tv_on", "A", 89.0, 4.0),
        S("hi", "A", 103.8, 3.2),
        F("hi_f", "A", 104.6, 2.9, "Cuoi lon", TV_RUBY),
        S("lovely", "A", 107.0, 6.0),
        F("lovely_f", "A", 112.6, 4.2, "Hoai nghi", TV_RUBY),
        S("rules", "A", 122.5, 5.0),
        F("rules_f", "A", 130.6, 5.6, "Men mo", TV_RUBY),
    ]),
    ("c2_lenh", [
        S("th1", "A", 134.0, 10.0, st="Cuoi lon"),
        S("oops", "A", 144.6, 2.4),
        F("oops_f", "A", 147.2, 4.6, "Hot hoang", TV_RUBY, shake=4),
        S("forreal", "A", 156.0, 3.0),
        S("th2", "A", 160.0, 12.5, st="Men mo"),
        S("rainbow", "A", 214.0, 4.0),
        S("run", "A", 218.0, 7.0, st="Cuoi lon"),
        S("touch", "A", 225.0, 3.0, st="Cuoi lon"),
        S("wow", "A", 236.0, 5.5, st="Cuoi guong"),
    ]),
    ("c3_xam", [
        S("static_x", "A", 314.0, 0.3, fx="static", keep=False),
        S("gray", "A", 315.5, 6.0, 0.8, 1.05, 1.35, 3, None, "grain", False),
        F("gray_f", "A", 319.0, 4.8, "Lo lang", (720, 260, 680, 383), 1.1, 1.3),
        S("color", "A", 322.0, 4.0, st="Met nhoc"),
        S("cmds", "A", 337.0, 9.0, st="Men mo"),
        S("timer", "A", 346.5, 3.6, z1=1.35, st="Hot hoang"),
    ]),
    ("c4_tranh", [
        S("fridge_cmd", "A", 388.0, 5.0),
        S("walk", "A", 393.5, 6.5, st="Hoai nghi", fx="grain"),
        S("figure", "A", 399.6, 1.6, 0.4, 1.0, 1.6, 4, "So hai", "slowblur", 0.6, (480, 240, 800, 450)),
        S("kitchen2", "A", 406.0, 3.5, fx="grain"),
        F("drawing2_f", "A", 410.6, 4.8, "Kho tin", (560, 255, 800, 450), 1.0, 1.3),
        S("friend", "A", 411.0, 5.5),
        S("walk2", "A", 417.0, 4.0, st="Hot hoang"),
        S("static_s", "A", 427.0, 0.3, fx="static", keep=False),
        S("scream", "A", 427.4, 2.0, 1.0, 1.1, 1.4, 10, "So hai", "rgb"),
        F("scream_f", "A", 428.3, 1.8, "So hai", (820, 290, 700, 394), 1.2, 1.4, 8),
        S("tvblack", "A", 430.0, 4.0, st="Hoai nghi"),
        S("back", "A", 433.0, 6.0, st="Cuoi lon"),
    ]),
    ("c5_matdien", [
        S("phone", "A", 548.5, 6.5, st="Cuoi lon"),
        S("call", "A", 555.0, 9.0, fx="grain"),
        S("dark1", "A", 564.0, 4.0, st="Lo lang", fx="grain"),
        S("dark2", "A", 568.0, 4.5, st="So hai", fx="grain"),
        S("grin", "A", 580.0, 4.5, z1=1.2, fx="grain"),
        F("grin_f", "A", 582.0, 5.0, "Hot hoang", (700, 160, 620, 349), 1.1, 1.35),
        S("behind", "A", 591.0, 2.0, 0.85, 1.05, 1.4, 12, "Chong mat", "flash"),
        S("jumpscare", "C", 348.35, 1.45, 0.8, 1.0, 1.35, 14, None, "flash", 1.0),
        S("static_j", "C", 350.0, 0.3, fx="static", keep=False),
    ]),
]

SCARY = {"figure", "scream", "scream_f", "jumpscare", "gray", "gray_f", "dark1", "dark2", "grin_f", "behind"}

# (canh, giay_trong_canh, id_voice, volume) - voice lui tu dong neu de len cau truoc
LINES = [
    ("hall", 0.3, "B01", 1.0), ("drawing", 0.4, "B03", 1.0), ("note", 0.6, "B04", 1.0),
    ("hi_f", 0.0, "B06", 1.0), ("lovely_f", 0.1, "B07", 1.0), ("rules_f", 0.1, "B08", 1.0),
    ("th1", 3.5, "B09", 1.0), ("oops_f", 0.1, "B10", 1.0), ("th2", 7.0, "B13", 1.0),
    ("run", 0.1, "B14", 1.0), ("touch", 0.3, "B15", 1.0), ("wow", 1.5, "B16", 1.0),
    ("gray_f", 0.1, "B19", 0.8), ("color", 0.4, "B20", 1.0), ("cmds", 1.0, "B21", 1.0), ("timer", 1.0, "B11", 1.0),
    ("walk", 0.2, "B22", 0.8), ("walk", 3.6, "B23", 0.8), ("figure", 0.6, "B24", 1.0), ("drawing2_f", 0.1, "B25", 1.0),
    ("walk2", 0.0, "B26", 1.0), ("scream", 0.3, "B27", 1.0), ("tvblack", 0.2, "B28", 0.8), ("back", 1.0, "B31", 1.0),
    ("phone", 0.5, "B32", 1.0), ("dark1", 0.2, "B33", 1.0), ("dark2", 0.2, "B34", 0.85), ("grin_f", 0.1, "B35", 1.0),
    ("behind", 0.6, "B36", 1.0),
]

# (canh, giay, file trong meme/sfx, volume, cat_toi_da)
SFX = [
    ("hall", 0.0, "sfx_suspense_sting.mp3", 0.5, 2.0), ("drawing", 0.1, "sfx_sparkle.mp3", 0.6, 1.0),
    ("note", 0.0, "sfx_swoosh.mp3", 0.5, 0.8), ("tv_on", 0.2, "sfx_glitch_transition.mp3", 0.5, 0.8),
    ("hi_f", 0.0, "sfx_pop.mp3", 0.6, 0.4), ("lovely_f", 0.0, "huh.mp3", 0.6, 1.0), ("rules_f", 0.0, "sfx_pop.mp3", 0.6, 0.4),
    ("th1", 0.1, "sfx_boing.mp3", 0.5, 0.6), ("oops_f", 0.0, "record_scratch.mp3", 0.7, 1.0), ("forreal", 0.0, "sfx_kids_yay.mp3", 0.4, 1.5),
    ("th2", 6.8, "sfx_suspicious.mp3", 0.5, 1.5), ("run", 0.0, "sfx_cartoon_running.mp3", 0.5, 2.5),
    ("touch", 0.2, "correct.mp3", 0.6, 1.0), ("wow", 1.4, "sfx_rizz.mp3", 0.5, 1.0),
    ("static_x", 0.0, "sfx_glitch_transition.mp3", 0.6, 0.4), ("gray", 0.0, "sfx_horror_sting.mp3", 0.6, 2.0),
    ("color", 0.0, "sfx_pop.mp3", 0.5, 0.4), ("timer", 0.0, "sfx_tick_tock.mp3", 0.7, 3.0),
    ("walk", 0.0, "sfx_heartbeat.mp3", 0.5, 4.0), ("figure", 0.0, "sfx_dramatic_boom.mp3", 0.7, 2.0),
    ("drawing2_f", 0.0, "dun_dun_dunn.mp3", 0.6, 2.5), ("walk2", 0.0, "sfx_noooo.mp3", 0.4, 1.2),
    ("static_s", 0.0, "sfx_glitch_transition.mp3", 0.7, 0.4), ("scream", 0.0, "sfx_jumpscare_scream.mp3", 0.35, 1.2),
    ("tvblack", 0.2, "sfx_crickets.mp3", 0.5, 2.5), ("back", 0.8, "ding.mp3", 0.4, 1.0),
    ("call", 0.0, "sfx_message_ping.mp3", 0.5, 0.8), ("dark1", 0.0, "sfx_bass_impact.mp3", 0.7, 1.5),
    ("dark2", 0.0, "sfx_heartbeat.mp3", 0.6, 4.0), ("grin", 0.0, "sfx_suspense_sting.mp3", 0.6, 2.0),
    ("behind", 0.0, "sfx_riser.mp3", 0.5, 1.6), ("jumpscare", 0.0, "sfx_bass_impact.mp3", 0.9, 1.5),
    ("static_j", 0.0, "sfx_glitch_transition.mp3", 0.6, 0.4),
]

TEXTS = []   # (canh, giay, dai, chu, mau)
MEMES = []   # (canh, giay, dai, file_webm, cao, "R"|"C")
