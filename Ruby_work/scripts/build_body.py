# Dung BODY Ruby Says v4 (doan dan + than + ket, ~9 phut)
# chay:  python3 -I scripts/build_body.py [--dry] [--light]
#   --dry   : chi tinh tong thoi luong + vi tri voice (khong render)
#   --light : sau khi render, xuat them ban nhe 540p
# Voice: voice/body_v4/Bxx.wav|mp3 (take da chon); cau reuse lay voice_hook/Lxx.wav; thieu thi dung giong tam macOS 'say' (GIONG TAM)
import subprocess, os, json, time, sys, re, glob

# may acer (2026-12-08): Ruby_work nam trong "Roblox task 1", clip o "raw video", meme o "meme"
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = os.path.join(os.path.dirname(W), "raw video")
SRC = {"A": f"{DL}/2026-12-07 21-00-40.mp4", "C": f"{DL}/2026-12-07 21-20-37.mp4", "D": f"{DL}/2026-12-07 21-58-00.mp4"}
HAS_D = os.path.exists(SRC["D"])
MEME = os.path.join(os.path.dirname(W), "meme")
MI = f"{W}/sfx_mi"
MASHA = f"{W}/assets/masha_crop"
TXT = f"{W}/assets/text"
VDIR = f"{W}/voice/body_v4"
HOOKV = f"{W}/voice_hook"
TMP = f"{W}/out_body/tmp"
OUT = f"{W}/out_body/Ruby_Body_v4_preview.mp4"
OUT_L = f"{W}/out_body/Ruby_Body_v4_preview_nhe.mp4"
OUT_NOMEME = f"{W}/out_body/Ruby_Body_v4_khong_meme.mp4"
FPS = 30
# Quan 2026-12-10: 3 meme goc qua ngan -> ban dai trong kho meme/clip: huh_cat_long (cat tu raw/huh_cat.mp4, giay 3.17-7.17, cung mot canh quay nen chuyen dong lien tuc);
# 2 meme con lai khong co ban dai hon trong kho -> giu nguyen khung cuoi (_hold) cho du 4s, khong loop de khong nhay hinh
MEME_ALIAS = {"huh_cat": "huh_cat_long", "animal_screaming_goat": "animal_screaming_goat_hold", "cat_yelling": "cat_yelling_hold"}
MEME_MIN = 4.0   # Quan 2026-12-10: meme "lau xiu" de nguoi xem xem duoc meme (2.8 -> 3.5 -> 4.0)
VOICE_GAIN = 1.0   # Quan 2026-12-10: giong Masha khong qua lon (truoc 1.5)
DRY ="--dry" in sys.argv
os.makedirs(TMP, exist_ok=True)

def run(cmd, inp=None):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)[:3000]); print(r.stderr[-3000:]); sys.exit(1)
    return r

def dur(f):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout.strip())

LINES = {x["id"]: x for x in json.load(open(f"{VDIR}/lines.json"))}

# Quan 2026-12-10: sua not cac cau bi lui (de len nhau). TEMPO: tang toc them (cau da x1.1 san, tong <= ~1.2); VO_SET: lech trong canh (giay)
TEMPO = {"O69": 1.1, "O45": 1.05}
VO_SET = {"B01": 3.55, "O02": 2.1, "B07": 3.3, "C02": 5.1, "O69": 0.3, "O68": 1.3, "S01": 0.3, "O20": 6.8, "O45": 0.1,
          "O80": 3.03, "S06": 5.12, "O92": 0.88}

def voice_file(lid):
    f, tmp = _voice_file(lid)
    if lid in TEMPO and not tmp:
        o = f"{TMP}/tempo_{lid}_{TEMPO[lid]}.wav"
        if not os.path.exists(o):
            run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", f"atempo={TEMPO[lid]}", "-ar", "48000", "-ac", "1", o])
        return o, False
    return f, tmp

def _voice_file(lid):
    x = LINES[lid]
    if x["src"] != "MOI":
        for ext in ("wav", "mp3"):
            p = f"{HOOKV}/{x['src']}.{ext}"
            if os.path.exists(p): return p, False
    for ext in ("wav", "mp3"):
        p = f"{VDIR}/{lid}.{ext}"
        if os.path.exists(p): return p, False
    p = f"{TMP}/say_{lid}.wav"
    if not os.path.exists(p):   # GIONG TAM: Windows SAPI
        txt = re.sub(r"\[[a-z]+\]\s*", "", x["text"]).replace("'", "''")
        run(["powershell", "-NoProfile", "-Command", "Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; "
             f"$s.Rate=1; $s.SetOutputToWaveFile('{p}'); $s.Speak('{txt}'); $s.Dispose()"])
    return p, True

# Clip D chi co o may hhanhng. Chua chep sang acer thi lay canh tuong ung o A (cung dien bien), doan tron gam ban lay C.
# Moc do bang OCR phu de + contact sheet tren acer 2026-12-08: (giay D) -> (nguon, giay, do dai moi hoac None)
D_MAP = {0.5: ("A", 30.0), 9.0: ("A", 34.0), 20.0: ("A", 44.5), 28.2: ("A", 55.8), 32.0: ("A", 62.5), 37.0: ("A", 67.0),
         44.0: ("A", 70.0), 58.0: ("A", 81.0), 70.0: ("A", 93.0), 79.5: ("A", 102.5), 84.0: ("A", 107.0), 89.0: ("A", 112.0, 10.0),
         100.0: ("A", 122.0), 108.0: ("A", 133.5), 116.0: ("A", 141.5), 126.0: ("A", 154.5), 136.0: ("A", 364.0), 142.0: ("A", 159.5),
         154.0: ("A", 165.0), 192.0: ("A", 213.5), 200.0: ("A", 221.5), 207.0: ("A", 224.0), 212.0: ("A", 229.0), 228.0: ("A", 245.0),
         300.0: ("A", 312.0), 303.6: ("A", 315.6), 303.8: ("A", 315.8), 312.0: ("A", 322.0), 320.0: ("A", 326.0), 342.0: ("A", 348.0),
         376.0: ("A", 387.5), 386.0: ("A", 393.0), 396.0: ("A", 403.0), 407.0: ("A", 409.5), 412.0: ("A", 411.0), 420.0: ("A", 419.0, 8.0, 0.75),
         433.0: ("A", 427.2), 433.2: ("A", 427.4), 436.0: ("A", 430.0), 444.0: ("A", 433.0), 520.0: ("A", 496.0),
         564.0: ("A", 548.0), 570.4: ("A", 558.3), 570.6: ("A", 558.5), 582.0: ("A", 567.5, 7.0), 603.2: ("A", 579.8), 603.4: ("A", 580.0),
         608.4: ("A", 590.8), 608.6: ("A", 591.2), 616.0: ("A", 596.0), 622.0: ("A", 602.0),
         660.0: ("C", 413.0), 670.0: ("C", 423.0), 684.3: ("C", 431.0), 708.0: ("C", 461.0), 728.0: ("C", 479.5)}
def D2X(ss, ln):
    m = D_MAP[ss]
    return m[0], m[1], (m[2] if len(m) > 2 else ln), (m[3] if len(m) > 3 else None)

# ---------------- EDL ----------------
# moi canh: nguon, giay bat dau, do dai NGUON, toc do, zoom (tu, den) tu tam, rung, sticker, hieu ung, grain,
#           thoai (id), lech voice trong canh, keo dai canh cho du voice, sfx [(lech, file, vol, max)], meme, chu
SH = []
def S(src, ss, ln, spd=1.0, z=(1.0, 1.12), sh=0, st=None, fx="", gr=False, line=None, vo=0.3, ext=True,
      sfx=(), meme=None, txt=None, crop=None, game=0.8, mood=None, note="", foc=None):
    ss0 = ss
    src0 = src
    if src == "D" and not HAS_D and fx != "bars":
        src, ss, ln, _spd = D2X(ss, ln)
        if _spd: spd = _spd
        if fx == "freeze" and ss0 == 603.4: ss, crop = 582.0, (660, 150, 700, 394)   # Ruby cuoi gian tren TV o A
    SH.append(dict(src=src, src0=src0, ss=ss, ss0=ss0, ln=ln, spd=spd, z=z, sh=sh, st=st, fx=fx, gr=gr, line=line, vo=vo, ext=ext,
                   sfx=list(sfx), meme=meme, txt=txt, crop=crop, game=game, mood=mood, note=note, foc=foc))
def ST(src, ss, d=0.3, st=None):   # TV re (nhieu tuyet) ngan
    S(src, ss, d, z=(1.05, 1.05), st=st, fx="static", game=0, sfx=[(0, f"{MI}/tv-static-01_JiDpu1n.mp3", 0.55, d + 0.1)])
def BR(d=0.45):   # chuyen canh vach mau TV
    S("D", 0, d, z=(1.0, 1.0), fx="bars", game=0, sfx=[(0, f"{MI}/tv-static-01_JiDpu1n.mp3", 0.6, d + 0.1), (0.02, f"{MI}/glitch-transition.mp3", 0.45, d)])
WH = f"{MI}/transition-whoosh.mp3"; FW = f"{MI}/fast-whoosh.mp3"; POP = f"{MEME}/sfx/sfx_pop.mp3"; DING = f"{MEME}/sfx/ding.mp3"
BUZ = f"{MEME}/sfx/sfx_wrong_buzzer.mp3"; HB = f"{MI}/horror-heartbeats.mp3"; BASS = f"{MI}/bass-impact.mp3"
RUN = f"{MEME}/sfx/sfx_cartoon_running.mp3"; TICK = f"{MEME}/sfx/sfx_tick_tock.mp3"; BOOM = f"{MI}/dramatic-boomer.mp3"
GHOST = f"{MI}/ghostly-sound.mp3"; STEP = f"{MI}/footsteps.mp3"; SW = f"{MI}/168860__orginaljun__light-switch-01.mp3"

# --- 2. DOAN DAN ---
S("D", 0.5, 7.0, z=(1.0, 1.15), st="Men mo", gr=True, line="B01", vo=3.2, mood="VUI", sfx=[(0, WH, 0.4, 0.8)])
S("D", 9.0, 10.5, z=(1.05, 1.2), st="Cuoi lon", gr=True, line="O01", vo=0.2, ext=False, sfx=[(0.3, GHOST, 0.3, 1.5)])
S("D", 20.0, 8.2, st="Chan nan", line="O02", vo=0.2, ext=False, sfx=[(0, STEP, 0.5, 2.0)])
S("D", 28.2, 3.5, z=(1.0, 1.25), st="Cuoi lon", line="B03", vo=0.2, sfx=[(0, DING, 0.4, 1.0)])
S("D", 32.0, 7.0, z=(1.0, 1.0), st="Chan nan", line="B04", vo=0.4, sfx=[(0, POP, 0.5, 0.4), (2.2, f"{MEME}/sfx/ding.mp3", 0.4, 0.8)])
# la thu (Quan 2026-12-09): chi khoanh "11"; toi cho qua thi dung hinh + zoom dong qua -> nhac disco, meo nhay + den disco, Masha lac, khong thoai
S("D", 37.0, 0.1, spd=0.04, fx="freeze", st="Hoai nghi", line="N01a", vo=0.2, game=0)
SH[-1]["ring"] = (0.9, 99, "ring_11.png")
S("D", 37.0, 0.1, fx="spot", foc=(889, 440, 2.6), st="Ngac nhien", line="N01b", vo=1.0, game=0, sfx=[(0.45, FW, 0.4, 0.6)])
S("D", 37.0, 0.1, fx="disco", foc=(889, 440, 2.6), sh=8, st="Cuoi lon", game=0, meme=("cat_horn_dancing", 0.0, 3.4, "C"),
  sfx=[(0, f"{MI}/disco-sheep-conga.mp3", 0.9, 3.4)])
SH[-1]["fd"] = 3.4
S("D", 37.0, 0.1, spd=0.04, fx="freeze", st="Lo lang", line="N01c", vo=0.2, game=0)
S("D", 44.0, 10.0, spd=1.5, st="Khich le", sfx=[(0, WH, 0.4, 0.8)])
S("D", 58.0, 8.0, spd=1.4, st="Ngac nhien", sfx=[(1.0, f"{MI}/samsung-tv-turn-on-sound.mp3", 0.6, 2.0)])
S("D", 70.0, 3.0, fx="rgb", st="Hoai nghi", sfx=[(0, f"{MI}/glitch-sound-scary-mp3.mp3", 0.4, 1.0)])
S("D", 79.5, 4.5, z=(1.0, 1.2), st="Men mo", line="B06", vo=2.2, mood="VUI", sfx=[(0, DING, 0.4, 1.0)], meme=('cat_clapping', 2.4, 1.2, 'R'))
S("D", 84.0, 5.0, st="Cuoi guong", line="B07", vo=3.2, meme=('dog_judging', 3.4, 1.3, 'R'))
S("D", 89.0, 6.0, st="Khich le", sfx=[(0.5, POP, 0.4, 0.4)])
S("D", 100.0, 8.0, z=(1.0, 1.15), st="Khich le", line="B08", vo=7.0, txt=("COMMENT!", 8.0, 2.0))

# --- TH1 luot tap ---
BR()
S("D", 108.0, 8.0, st="Cuoi lon", line="B09", vo=4.2, mood="NGO", sfx=[(1.2, DING, 0.35, 0.8), (5.0, DING, 0.35, 0.8)], meme=('cat_mr_fresh', 5.5, 1.3, 'R'))
# Quan 2026-12-10: Masha cuoi chay nuoc mat; "she didn't say it" vao dung luc chu Oops hien (D116 + ~3.5s); meme sau khi noi xong (+8.86)
S("D", 116.0, 10.0, st="Cuoi lon", sh=4, line="B10", vo=3.6, meme=("huh_cat", 4.5, 4.0, "R"), sfx=[(3.5, BUZ, 0.6, 1.0)])   # huh.mp3 bo: huh_cat_long co san tieng "huh" cua con meo
S("D", 126.0, 5.0, st="Cuoi guong", sfx=[(0, WH, 0.3, 0.8)])
# --- TH2 dong ho + bay ---
# Quan 2026-12-10: dong ho hien o +3.1s (A 160.8) nhung thoai vao +4.2 -> vao +3.1
S("D", 136.0, 6.0, z=(1.0, 1.25), st="Hot hoang", line="B11", vo=3.1, mood="VUI", sfx=[(3.1, TICK, 0.5, 2.5)], meme=('animal_startled_hamster', 4.0, 1.1, 'R'))
S("D", 142.0, 6.0, st="Lo lang", sfx=[(2.0, BUZ, 0.4, 0.8)])
S("D", 154.0, 14.0, st="Khich le", line="B13", vo=1.5, mood="NGO", sfx=[(0.3, POP, 0.4, 0.4), (12, DING, 0.3, 0.8)], meme=('maxwell_cat', 3.5, 1.4, 'R'))
# --- TH3 tranh cau vong ---
S("D", 192.0, 8.0, st="Cuoi lon", line="B14", vo=4.6, sfx=[(4.6, RUN, 0.5, 2.5)])
S("D", 200.0, 7.0, spd=1.5, z=(1.0, 1.05), st="Cuoi lon", sfx=[(0, FW, 0.4, 0.8)])
S("D", 207.0, 5.0, z=(1.0, 1.25), st="Khich le", line="B15", vo=1.0, sfx=[(0.9, DING, 0.5, 1.0)], meme=('cat_drum_swag', 1.2, 1.4, 'R'))
S("D", 212.0, 16.0, spd=1.25, st="Cuoi guong", line="B16", vo=8.0, txt=("LIKE!", 8.2, 2.5), sfx=[(8.2, POP, 0.6, 0.4)])
S("D", 228.0, 6.0, spd=1.5, st="Men mo", sfx=[(0, WH, 0.3, 0.8), (12, DING, 0.3, 0.8)])
# --- TWIST 1 Ruby xam ---
BR()
S("D", 300.0, 3.5, st="Lo lang", sfx=[(0.5, SW, 0.8, 0.3)], mood="SO")
ST("D", 303.6)
S("D", 303.8, 8.0, z=(1.05, 1.4), sh=6, st="So hai", fx="rgb", gr=True, line="B19", vo=7.2, sfx=[(0.1, BASS, 0.7, 1.5), (1.0, GHOST, 0.4, 2.0)], meme=('animal_shocked_gorilla', 7.4, 1.1, 'R'))
S("D", 312.0, 4.0, st="Met nhoc", line="B20", vo=0.4, meme=('dog_listening_confused', 0.8, 1.3, 'R'))
S("D", 320.0, 19.0, st="Khich le", line="B21", vo=3.0, txt=("COMMENT!", 3.2, 2.5), mood="NGO")
S("D", 342.0, 6.0, spd=1.6, st="Hoai nghi", sfx=[(0, WH, 0.3, 0.8)])
# --- TH4 tranh tu lanh ---
BR()
S("D", 376.0, 6.0, z=(1.0, 1.2), st="Hoai nghi", line="B22", vo=3.6, mood="SO")
S("D", 386.0, 6.6, st="Lo lang", gr=True, line="B23", vo=2.0, sfx=[(0, STEP, 0.5, 3.0), (5, HB, 0.5, 3.0)])
S("A", 399.6, 0.1, fx="spot", foc=(1020, 495, 2.6), st="So hai", gr=True, game=0, line="O36", vo=0.9, sfx=[(0, f"{MI}/sudden-suspense-sound-effect.mp3", 0.7, 1.3)])
ST("D", 396.0)
# bong den Ruby canh tu lanh A 3:46 (cho kho thay) -> dung hinh, SFX, zoom vao
S("A", 224.0, 2.0, st="Hoai nghi", gr=True)
S("A", 226.0, 0.1, fx="spot", foc=(205, 655, 3.0), st="So hai", gr=True, line="B24", vo=0.9, sfx=[(0, BOOM, 0.7, 1.3)], game=0)
ST("A", 226.0)
S("D", 407.0, 5.0, z=(1.0, 1.4), st="Ngac nhien", gr=True, line="B25", vo=1.4, sfx=[(0.6, f"{MI}/sudden-suspense-sound-effect.mp3", 0.6, 1.3)], meme=('animal_screaming_goat', 1.4, 1.1, 'R'))
S("D", 412.0, 8.0, st="Kho tin", line="B26", vo=4.2)
S("D", 420.0, 13.2, spd=1.2, st="Lo lang", gr=True, sfx=[(0, STEP, 0.4, 2.5)])
ST("D", 433.0)
S("D", 433.2, 2.0, z=(1.05, 1.35), sh=10, st="Hot hoang", fx="rgb", gr=True, line="B27", vo=0.2, meme=("cat_screaming", 0.1, 1.1, "R"), sfx=[(0, f"{MI}/sudden-shocking-suspense.mp3", 0.7, 1.7)])
S("D", 436.0, 8.0, st="Lo lang", line="B28", vo=2.0, sfx=[(0, f"{MI}/12-tv-switch-off.mp3", 0.6, 1.0)])
S("D", 444.0, 8.0, st="Cuoi lon", line="B31", vo=1.0, txt=("SUBSCRIBE!", 1.2, 3.0), mood="VUI", sfx=[(1.2, POP, 0.6, 0.4)])
S("D", 520.0, 12.0, spd=1.8, st="Khich le", mood="NGO", sfx=[(0, WH, 0.3, 0.8)])
# --- TWIST 2 mat dien, me goi, quai ---
BR()
S("D", 564.0, 6.5, st="Ngac nhien", line="B32", vo=0.6, mood="SO")
ST("D", 570.4)
S("D", 570.6, 6.0, z=(1.0, 1.15), st="Cang thang", gr=True, line="B33", vo=0.8, sfx=[(0, SW, 0.9, 0.3), (0.05, f"{MI}/generator-power-down.mp3", 0.7, 1.6)])
S("D", 582.0, 12.0, z=(1.0, 1.2), st="Lo lang", gr=True, line="B34", vo=2.0, sfx=[(0, HB, 0.6, 4.0)])
ST("D", 603.2)
S("D", 603.4, 4.8, z=(1.0, 1.25), st="Hoai nghi", gr=True, sfx=[(0, GHOST, 0.4, 2.0)])
S("D", 603.4, 0.1, spd=0.04, fx="freeze", crop=(480, 140, 960, 540), st="So hai", gr=True, line="B35", vo=0.2, game=0, meme=('cat_banana_screaming', 0.8, 1.3, 'R'))
ST("D", 608.4)
S("D", 608.6, 1.3, spd=0.85, z=(1.05, 1.4), sh=12, st="Chong mat", fx="flash", gr=True, line="B36", vo=0.2, sfx=[(0, f"{MEME}/sfx/sfx_horror_sting.mp3", 0.6, 1.5)])
ST("C", 348.0, 0.25)
S("C", 348.35, 1.45, spd=0.63, z=(1.0, 1.35), sh=14, st="Hot hoang", fx="flash", gr=True, ext=False, sfx=[(0, BOOM, 0.8, 1.3), (0.05, BASS, 0.7, 1.5)], game=0)
S("D", 616.0, 6.0, st="So hai", line="B37", vo=0.3, meme=("dog_scared", 0.2, 1.3, "R"))
S("D", 622.0, 8.5, spd=1.8, st="Met nhoc", mood="NGO", sfx=[(0, WH, 0.3, 0.8)])
# --- TH5 tron gam ban (meme meo om tao) ---
BR()
S("D", 660.0, 6.5, st="Hot hoang", line="B39", vo=2.4, mood="CANG", meme=("cat_apple_running", 2.4, 2.0, "R"), sfx=[(2.4, RUN, 0.5, 2.0)])
S("D", 670.0, 9.0, z=(1.0, 1.1), st="Lo lang", gr=True, line="B40", vo=1.0, sfx=[(0, HB, 0.6, 4.0)])
S("D", 684.3, 6.0, spd=0.8, z=(1.0, 1.2), sh=4, st="So hai", gr=True, line="B41", vo=1.2, sfx=[(0, STEP, 0.6, 3.0)])
S("C", 443.0, 3.0, spd=0.8, z=(1.0, 1.3), st="So hai", gr=True, sfx=[(0.2, f"{MI}/dramatic-impact-2.mp3", 0.6, 1.2)])
S("D", 708.0, 8.0, st="Cuoi guong", line="B42", vo=1.0, meme=("cat_apple_running", 3.0, 1.6, "R"), mood="VUI", sfx=[(3.0, RUN, 0.4, 1.6)])
S("D", 728.0, 10.0, st="Kho tin", line="B43", vo=8.2, meme=('huh_cat', 8.6, 4.0, 'R'))   # huh.mp3 bo: meme co san tieng "huh"
# --- TH6 strike (clip C) ---
BR()
S("C", 541.0, 5.5, st="Cuoi lon", line="B44", vo=1.8, mood="CANG")
S("C", 546.5, 3.0, z=(1.0, 1.25), sh=6, st="Kho tin", line="B45", vo=0.9, txt=("STRIKE 1", 0.4, 2.5), sfx=[(0.2, BUZ, 0.7, 1.0), (0.25, f"{MI}/cinematic-thud.mp3", 0.5, 1.2)])
S("C", 560.45, 2.25, z=(1.05, 1.3), sh=6, st="Kho tin", meme=("shocked_cat", 0.7, 1.0, "C"), sfx=[(0.8, f"{MEME}/sfx/sfx_what.mp3", 0.6, 1.0)])
S("C", 564.0, 7.0, st="Lo lang", line="B46", vo=3.4, meme=('cat_shadowboxing', 3.6, 1.4, 'R'))
S("C", 571.0, 7.0, spd=1.8, st="Khich le", sfx=[(0, WH, 0.3, 0.8)])
S("C", 618.0, 6.5, st="Cuoi lon", line="B47", vo=2.0, sfx=[(4.0, RUN, 0.5, 2.0)], meme=('cat_banana_running', 4.0, 1.6, 'R'))
ST("C", 625.3, 0.2)
S("C", 625.5, 3.0, z=(1.0, 1.3), sh=8, st="Hot hoang", gr=True, line="B48", vo=0.5, meme=("crying_cat", 1.8, 1.2, "R"), txt=("STRIKE 2", 0.2, 2.5), sfx=[(0.1, BUZ, 0.7, 1.0), (0.15, f"{MEME}/sfx/vine_boom.mp3", 0.6, 1.2)])
S("C", 629.0, 6.0, st="Lo lang", sfx=[(0, HB, 0.4, 3.0)])
S("C", 640.0, 14.0, spd=1.2, st="Hoai nghi", line="B50", vo=3.0, txt=("COMMENT!", 3.2, 2.5), meme=('animal_confused_monkey', 3.4, 1.4, 'R'))
S("C", 663.0, 5.0, st="Cuoi lon", line="B51", vo=1.0, meme=("happy_happy_cat", 1.0, 1.6, "R"), mood="HA", sfx=[(0.8, f"{MEME}/sfx/correct.mp3", 0.6, 1.2), (1.2, f"{MEME}/sfx/sfx_crowd_cheer.mp3", 0.4, 2.0)])
S("C", 668.0, 8.0, spd=1.6, st="Men mo", sfx=[(0, WH, 0.3, 0.8)])
# --- TH7 4 cay nen ---
BR()
S("C", 692.0, 14.0, st="So hai", line="B52", vo=10.5, mood="CANG", sfx=[(0, DING, 0.3, 0.8)])
S("C", 706.0, 7.0, spd=1.4, st="Cuoi lon", line="B53a", vo=0.3, ext=False, sfx=[(0, RUN, 0.4, 2.0)])
S("C", 724.0, 8.0, spd=1.8, st="Cuoi lon")
S("C", 744.0, 12.0, spd=1.8, st="Khich le", sfx=[(0, FW, 0.3, 0.8)])
S("C", 764.0, 4.0, z=(1.0, 1.2), st="Cuoi lon", line="B54", vo=0.4, mood="VUI", sfx=[(0, f"{MEME}/sfx/sfx_sparkle.mp3", 0.5, 1.2)], meme=('cat_dancing_jp', 0.4, 1.6, 'R'))
# --- TWIST 3 bi nhot trong TV ---
BR()
S("C", 768.0, 4.5, z=(1.0, 1.35), st="Hoai nghi", gr=True, line="B55", vo=0.5, mood="SO", sfx=[(0, BASS, 0.5, 1.5)])
ST("C", 772.8, 0.4)
S("C", 773.2, 4.0, z=(1.0, 1.15), st="Hot hoang", gr=True, line="B56", vo=0.4, sfx=[(0, f"{MI}/faint-pc-power-down-sound.mp3", 0.6, 1.5)], meme=('sad_hamster', 0.6, 1.3, 'R'))
S("C", 777.2, 5.0, z=(1.0, 1.2), st="Lo lang", gr=True, line="B57", vo=0.6, sfx=[(0.3, GHOST, 0.5, 2.0)])
S("C", 782.5, 7.5, z=(1.0, 1.25), sh=4, st="So hai", gr=True, line="B58", vo=4.3, sfx=[(4.2, BOOM, 0.7, 1.3)], meme=('cat_yelling', 4.4, 1.2, 'R'))
S("C", 790.0, 10.0, spd=1.2, z=(1.0, 1.15), st="Lo lang", gr=True, line="B59", vo=1.0, sfx=[(0, HB, 0.5, 4.0)])
ST("C", 804.7, 0.3)
S("C", 805.4, 0.1, spd=0.04, fx="freeze", st="Buon", gr=True, line="B60", vo=0.3, game=0, sfx=[(0, f"{MEME}/sfx/sfx_suspense_sting.mp3", 0.5, 1.5)], meme=('dog_sad_black', 0.6, 1.6, 'R'))
# --- 4. KET ---
BR()
S("C", 808.0, 3.0, st="Kho tin", line="B61", vo=0.3, meme=("side_eye_cat", 1.2, 1.4, "R"), sfx=[(0, f"{MEME}/sfx/dun_dun_dunn.mp3", 0.5, 2.0)])
S("C", 805.6, 0.1, spd=0.04, fx="freeze", z=(1.0, 1.15), st="Khich le", gr=True, line="B62", vo=0.2, game=0, txt=("PART 2?", 0.3, 4.0), meme=('oiia_cat', 1.0, 1.8, 'R'))
S("C", 805.6, 0.1, spd=0.04, fx="freeze", z=(1.15, 1.3), st="Cuoi guong", gr=True, line="B63", vo=0.2, game=0, txt=("SUBSCRIBE!", 0.3, 3.0))
# man hinh ket (end screen ~8s): khong thoai, chu PART 2? + SUBSCRIBE, meme, nhac dang len
# Quan 2026-12-10: cau O31 (6.6s) bi cat 0.4s o cuoi + meme cat_vibing (mo, khong tieng, bat dau sau khi het video) khong bao gio hien
# -> doi sang cat_wet_staring (ro net, co tieng); man ket giu du dai: thoai xong (7.0s) roi meme 4s
S("C", 805.6, 0.1, spd=0.04, fx="freeze", z=(1.3, 1.45), st="Cuoi guong", gr=True, game=0, txt=("PART 2?", 0.2, 10.8),
  meme=("cat_wet_staring", 3.0, 4.0, "R"), line="O31", vo=0.3, ext=False, sfx=[(0, f"{MEME}/sfx/sfx_suspense_sting.mp3", 0.5, 2.0), (7.0, POP, 0.5, 0.4)])
SH[-1]["fd"] = 11.4
ST("C", 805.6, 0.5)

# --- lien mach (Quan 2026-12-08): canh noi khong tua qua 1.25x (giu nguyen thoi luong), bo vach TV o chuong thuong, chi giu o 3 twist + ket ---
for _s in SH:
    if _s["fx"] == "" and _s["spd"] > 1.3 and _s["line"] is None:
        _D = _s["ln"] / _s["spd"]; _s["spd"] = 1.25; _s["ln"] = round(_D * 1.25, 3)
_keep_bars = 0
_SH2 = []
for _k, _s in enumerate(SH):
    if _s["fx"] == "bars":
        _nxt = SH[_k + 1] if _k + 1 < len(SH) else None
        # giu vach TV truoc Twist 1 (Ruby xam), Twist 2 (mat dien), Twist 3 (TV) va ket
        if _nxt and (_nxt["ss0"] in (300.0, 564.0, 768.0, 808.0)): _SH2.append(_s)
        continue
    _SH2.append(_s)
SH[:] = _SH2
# --- thoai them cho khuc dau (Quan 2026-12-08: thoai day, tuong tac lien tuc) ---
# Quan 2026-12-10: bo 2 cau lap luat o canh D126 (B08 + O48 da noi luat roi); "Practice is over / for real" cung bo
SKIP_LINES = {"C08", "O48", "O69", "O68"}   # O68: "Woo! I'm on fire!" ngay sau canh bong den B24 (doi vi tri) nghe lech tong; O69: trung B14, lam B15 lui 2.9s (2026-12-10)
for _id, _ss, _vo, _txt in json.load(open(f"{VDIR}/new_dau.json")):
    if _id in SKIP_LINES: continue
    _i = next(k for k, x in enumerate(SH) if x.get("src0", x["src"]) == "D" and abs(x["ss0"] - _ss) < 0.01 and x["fx"] in ("", "rgb"))
    if SH[_i]["line"] is None: SH[_i].update(line=_id, vo=_vo, ext=False)
    else: SH[_i].setdefault("extra", []).append((_id, _vo))
# --- cau dan truyen (Quan 2026-12-08: noi thanh mot story) ---
for _id, _src, _ss, _vo, _txt in json.load(open(f"{VDIR}/new_story.json")):
    if _id in SKIP_LINES: continue
    _i = next(k for k, x in enumerate(SH) if x.get("src0", x["src"]) == _src and abs(x["ss0"] - _ss) < 0.01 and x["fx"] in ("", "rgb"))
    if SH[_i]["line"] is None: SH[_i].update(line=_id, vo=_vo, ext=False)
    else: SH[_i].setdefault("extra", []).append((_id, _vo))
# Quan 2026-12-10 (theo ban CapCut 1210): 4 canh chen bong den be gai (B24) khong de canh tu lanh nua,
# chuyen sang NGAY SAU luc Masha cham tranh cau vong (canh B15 "Got it!")
_CUT = {("D", 396.0, "static"), ("A", 224.0, ""), ("A", 226.0, "spot"), ("A", 226.0, "static")}
_MOVE = [x for x in SH if (x["src0"], x["ss0"], x["fx"]) in _CUT]
assert len(_MOVE) == 4, len(_MOVE)
SH[:] = [x for x in SH if (x["src0"], x["ss0"], x["fx"]) not in _CUT]
_k = next(k for k, x in enumerate(SH) if x["line"] == "B15")
SH[_k + 1:_k + 1] = _MOVE
# O36 "who is standing at the end of the hallway" -> doc dung luc dung hinh zoom bong be gai
for _s in SH:
    if any(e[0] == "O36" for e in _s.get("extra", [])): _s["extra"] = [e for e in _s["extra"] if e[0] != "O36"]
    if _s["line"] == "O36" and _s["fx"] != "spot": _s.update(line=None)
# Quan 2026-12-09: bo zoom tu to dan o moi canh; chi giu zoom dung hinh (spot/disco); canh rung giu khung 1.05 co dinh
for _s in SH:
    if _s["fx"] not in ("spot", "disco"): _s["z"] = (1.05, 1.05) if _s["sh"] else (1.0, 1.0)
# Quan 2026-12-10 (lan 3): bo meme de + meme chay (cat_apple_running o B42), bo 1s "Ruby says..." thua truoc "Look behind you",
# B23 lap 1.4s voi cuoi B22 (cat khong sach) -> bat dau B23 sau diem ket thuc B22, Masha tram ngam (Hoai nghi) thay Khich le, meme trong B15 khong tran sang bong den
for _s in SH:
    if _s["line"] == "B25": _s["meme"] = None
    if _s["line"] == "B42": _s["meme"] = None; _s["sfx"] = [x for x in _s["sfx"] if x[1] != RUN]
    if (_s["src0"], _s["ss0"]) == ("D", 520.0): _s["st"] = "Hoai nghi"
    if _s["line"] == "B15": _s["cap_scene"] = True
_b22 = next(x for x in SH if x["line"] == "B22"); _b23 = next(x for x in SH if x["line"] == "B23")
_b22_end = _b22["ss"] + max(_b22["ln"], VO_SET.get("B22", _b22["vo"]) + dur(voice_file("B22")[0]) + 0.3)   # B22 bi keo dai de du voice
_ov = _b22_end - _b23["ss"]
if _ov > 0.05:
    _b23["ss"] += _ov; _b23["ln"] -= _ov
_k = next(k for k, x in enumerate(SH) if x["line"] == "B31")
_a = SH[_k]; _cut0, _cut1 = 5.76, 6.76   # giay 4:30-4:31 cua ban v5 = lech 5.76 trong canh
_b = dict(_a, line=None, vo=0.3, ext=False, sfx=[], meme=None, txt=None, mood=None, ss=_a["ss"] + _cut1, ln=_a["ln"] - _cut1, ss0=_a["ss0"] + _cut1, extra=[])
_a["ln"] = _cut0
SH.insert(_k + 1, _b)
# --------- tinh thoi luong ---------
def plan():
    t, vo, warn = 0.0, [], []
    for i, s in enumerate(SH):
        D = s["ln"] / s["spd"]
        if s["fx"] in ("freeze", "spot", "disco"): D = s.get("fd", 2.0)
        if s["line"]:
            f, tmp = voice_file(s["line"]); vd = dur(f)
            s["vo"] = VO_SET.get(s["line"], s["vo"])
            need = s["vo"] + vd + 0.3
            if s["ext"] and need > D:
                if s["fx"] in ("freeze", "spot", "disco"): D = need
                else: s["ln"] = need * s["spd"]; D = need
            vo.append(dict(id=s["line"], f=f, tmp=tmp, at=t + s["vo"], at0=t + s["vo"], d=vd, sc=i))
            s["tmp"] = tmp
        for _id, _vo in s.get("extra", []):
            _vo = VO_SET.get(_id, _vo)
            f, tmp = voice_file(_id); vo.append(dict(id=_id, f=f, tmp=tmp, at=t + _vo, at0=t + _vo, d=dur(f), sc=i))
        s["D"] = D; s["t"] = t; t += D
    vo.sort(key=lambda x: x["at"])
    for a, b in zip(vo, vo[1:]):
        if b["at"] < a["at"] + a["d"] + 0.05:
            warn.append(f"{b['id']} de len {a['id']} {a['at'] + a['d'] - b['at']:.2f}s -> lui")
            b["at"] = a["at"] + a["d"] + 0.1
    # Quan 2026-12-09: meme hien sau khi Masha noi xong
    for s in SH:
        if not s["meme"]: continue
        mt = s["t"] + s["meme"][1]
        for v in vo:
            if v["at"] - 0.05 <= mt < v["at"] + v["d"]: mt = v["at"] + v["d"] + 0.1
        s["mt"] = mt
    # Quan 2026-12-10: meme hien qua ngan -> keo dai ~2.8s (khong dai hon clip goc, khong de len meme ke tiep)
    ms = sorted((s for s in SH if s["meme"]), key=lambda s: s["mt"])
    for a, nxt in zip(ms, ms[1:] + [None]):
        n, off, d, pos = a["meme"]
        n = MEME_ALIAS.get(n, n)
        if a["fx"] == "disco": continue   # meme disco gan voi canh dung hinh, giu nguyen
        cd = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{MEME}/clip/{n}.webm"]).stdout.strip() or 0)
        want = max(d, min(MEME_MIN, cd))
        if nxt: want = max(d, min(want, nxt["mt"] - a["mt"] - 0.1))
        if a.get("cap_scene"): want = max(0.5, min(want, a["t"] + a["D"] - a["mt"] - 0.05))   # khong tran sang canh sau
        a["meme"] = (n, off, round(want, 2), pos)
    return t, vo, warn

def grain_chain():
    return ["noise=alls=20:allf=t+u", "vignette=PI/3.4", "eq=brightness='-0.02+0.02*sin(t*37)':eval=frame"]

SEG_CODE_VER = 3
def seg_render(i, s):
    # Quan 2026-12-09: sticker + chu + vong khoanh dung ngay trong tung canh (co cache) -> sua 1 canh chi dung lai canh do
    import hashlib
    raw_v, out_a = seg_raw(i, s)
    key = repr((raw_v, s["st"], s["sh"], s["txt"], s.get("ring"), round(s["t"] * 0 + s["D"], 3), FPS, 2))
    out_v = f"{TMP}/dec_{hashlib.md5(key.encode()).hexdigest()[:12]}.mp4"
    if os.path.exists(out_v): return out_v, out_a
    if not (s["st"] or s["txt"] or s.get("ring")):
        return raw_v, out_a
    D = s["D"]; inputs = ["-i", raw_v]; fc = []; last = "[0:v]"; idx = 1
    if s["st"]:
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D:.2f}", "-i", f"{MASHA}/Masha_{s['st']}.png"]
        x = "-60+10*sin(t*61)" if s["sh"] else "-60+8*sin(t*3)"
        y = (f"H-h+80+10*cos(t*57)" if s["sh"] else "H-h+80+14*sin(t*6)") + "+160*max(0,1-t/0.18)"
        fc.append(f"[{idx}:v]scale=-1:700,format=rgba[st{idx}]")
        fc.append(f"{last}[st{idx}]overlay=x='{x}':y='{y}'[v{idx}]"); last = f"[v{idx}]"; idx += 1
    if s["txt"]:
        tx, off, td = s["txt"]
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D:.2f}", "-i", textpng(tx)]
        fc.append(f"{last}[{idx}:v]overlay=x='W-w-70':y='60+40*max(0,1-(t-{off:.3f})/0.15)':enable='between(t,{off:.3f},{off + td:.3f})'[v{idx}]"); last = f"[v{idx}]"; idx += 1
    if s.get("ring"):
        ro, rd, *rp = s["ring"]
        inputs += ["-loop", "1", "-framerate", str(FPS), "-t", f"{D:.2f}", "-i", f"{TXT}/{rp[0] if rp else 'ring_note.png'}"]
        fc.append(f"{last}[{idx}:v]overlay=0:0:enable='between(t,{ro:.3f},{min(D, ro + rd):.3f})'[v{idx}]"); last = f"[v{idx}]"; idx += 1
    fc.append(f"{last}format=yuv420p[vout]")
    open(f"{TMP}/fc_dec.txt", "w").write(";\n".join(fc))
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-/filter_complex", f"{TMP}/fc_dec.txt", "-map", "[vout]", "-t", f"{D:.3f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), out_v])
    return out_v, out_a

def seg_raw(i, s):
    import hashlib
    key = {k: v for k, v in s.items() if k not in ("ss0", "src0", "t", "sfx", "meme", "txt", "line", "vo", "ext", "mood", "st", "note", "tmp", "extra", "ring")}
    h = hashlib.md5((repr(sorted(key.items())) + str(SEG_CODE_VER)).encode()).hexdigest()[:12]
    out_v, out_a = f"{TMP}/seg_{h}.mp4", f"{TMP}/seg_{h}.wav"
    if os.path.exists(out_v) and os.path.exists(out_a): return out_v, out_a
    D = s["D"]; z0, z1 = s["z"]; sh = s["sh"]; fx = s["fx"]
    if fx == "bars":  # vach mau TV nhu hook mau
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"smptehdbars=s=1920x1080:r={FPS}:d={D:.3f}",
             "-vf", "noise=alls=45:allf=t+u,rgbashift=rh=-18:bh=18:gv=6,drawbox=x=0:y='mod(t*3000,1080)':w=1920:h=90:color=white@0.35:t=fill,format=yuv420p",
             "-t", f"{D:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS), out_v])
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{D:.3f}", "-c:a", "pcm_s16le", out_a])
        return out_v, out_a
    pre = []
    if s["crop"]:
        cx, cy, cw, ch = s["crop"]; pre.append(f"crop={cw}:{ch}:{cx}:{cy}")
    else: pre.append("crop=1904:1071:8:9")   # cat vien xanh cua so Roblox (8px tren + mep)
    pre.append("scale=1920:1080")
    if fx in ("freeze", "spot", "disco"):
        chain = pre + ["loop=loop=-1:size=1:start=0", f"fps={FPS}"]
    else:
        chain = pre + [f"setpts=(PTS-STARTPTS)/{s['spd']}", f"fps={FPS}"]
    if fx == "slowblur": chain.append("tmix=frames=3")
    zon = f"({z0}+({z1}-{z0})*min(on/{FPS}/{D:.3f},1))"
    sx = f"+{sh}*sin(on/{FPS}*53)*sin(on/{FPS}*7+1)" if sh else ""
    sy = f"+{sh}*cos(on/{FPS}*47)*sin(on/{FPS}*5+2)" if sh else ""
    if fx in ("spot", "disco"):
        # dung hinh 0.5s (SFX) roi zoom 0.4s vao vat (fx_, fy_), giu; disco: giu san o muc zoom
        fx_, fy_, Z = s["foc"]
        p = "1" if fx == "disco" else f"min(max((on/{FPS}-0.5)/0.4,0),1)"
        p = f"({p})*({p})*(3-2*({p}))"
        cxe, cye = f"(960+({fx_}-960)*{p})", f"(540+({fy_}-540)*{p})"
        chain.append(f"zoompan=z='1+({Z}-1)*{p}':x='max(0,min(iw-iw/zoom,{cxe}-iw/zoom/2))':y='max(0,min(ih-ih/zoom,{cye}-ih/zoom/2))':d=1:s=1920x1080:fps={FPS}")
        if fx == "disco": chain.append("eq=brightness=-0.22:saturation=1.3")
    elif not (z0 == z1 == 1.0 and not sh):
        chain.append(f"zoompan=z='{zon}':x='iw/2-iw/zoom/2{sx}':y='ih/2-ih/zoom/2{sy}':d=1:s=1920x1080:fps={FPS}")
    if fx == "static":
        chain += ["eq=saturation=0.25:brightness=0.04", "noise=alls=95:allf=t+u",
                  "geq=lum='lum(X,Y)*(0.68+0.32*mod(Y\\,4)/3)':cb='cb(X,Y)':cr='cr(X,Y)'",
                  "rgbashift=rh=-14:bh=14", "drawbox=x=0:y='mod(t*2600,1080)':w=1920:h=70:color=white@0.28:t=fill"]
    if fx == "rgb": chain.append("rgbashift=rh=-8:bh=8")
    if fx == "flash": chain.append("eq=brightness='0.6*max(0,1-t/0.12)':eval=frame")
    if s["gr"]: chain += grain_chain()
    chain.append("format=yuv420p")
    still = fx in ("freeze", "spot", "disco")
    if fx == "disco":   # den disco quet mau chong len (screen)
        fc = (f"[0:v]{','.join(chain)}[g];[1:v]loop=loop=-1:size=1,fps={FPS},format=rgba,hue=H='2*PI*t*0.8',rotate='0.18*sin(t*5)':c=none"
              f"[l];[g][l]overlay=0:0,format=yuv420p[o]")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['ss']:.3f}", "-t", "0.5", "-i", SRC[s["src"]], "-i", f"{TXT}/disco_beams.png",
             "-filter_complex", fc.replace(",format=yuv420p[g]", "[g]"), "-map", "[o]", "-an", "-t", f"{D:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS), out_v])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['ss']:.3f}", "-t", f"{(s['ln'] if not still else 0.2) + 0.3:.3f}", "-i", SRC[s["src"]],
             "-vf", ",".join(chain), "-an", "-t", f"{D:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS), out_v])
    # tieng game
    if s["game"] > 0 and fx not in ("freeze", "static", "spot", "disco"):
        spd, at = s["spd"], []
        r = spd
        while r > 2.0: at.append("atempo=2.0"); r /= 2.0
        while r < 0.5: at.append("atempo=0.5"); r /= 0.5
        at.append(f"atempo={r:.4f}")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['ss']:.3f}", "-t", f"{s['ln'] + 0.3:.3f}", "-i", SRC[s["src"]], "-vn",
             "-af", ",".join(at + [f"volume={s['game']}", "afade=t=in:d=0.03", f"apad", f"atrim=0:{D:.3f}", f"afade=t=out:st={max(D - 0.05, 0):.3f}:d=0.05"]),
             "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", out_a])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{D:.3f}", "-c:a", "pcm_s16le", out_a])
    return out_v, out_a

def textpng(text):
    p = f"{TXT}/{re.sub(r'[^A-Za-z0-9]+', '_', text).strip('_').lower()}.png"
    if not os.path.exists(p):
        from PIL import Image, ImageDraw, ImageFont
        f = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", 120); l, t, r, b = f.getbbox(text)
        im = Image.new("RGBA", (r - l + 40, b - t + 40)); ImageDraw.Draw(im).text((20 - l, 20 - t), text, font=f, fill=(255, 230, 0, 255), stroke_width=8, stroke_fill=(0, 0, 0, 255)); im.save(p)
    return p

def to_wav(f):
    if f.endswith(".wav"): return f
    import hashlib
    o = f"{TMP}/w_{hashlib.md5(f.encode()).hexdigest()[:10]}.wav"
    if not os.path.exists(o):
        run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vn", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", o])
    return o

def duck(vo, g):
    # acer: ffmpeg 9 khong nhan bieu thuc ~100 between() -> gop khoang trung nhau, chia nhieu filter volume noi tiep
    iv = []
    for a, b in sorted((v["at"] - 0.1, v["at"] + v["d"] + 0.1) for v in vo):
        if iv and a <= iv[-1][1]: iv[-1][1] = max(iv[-1][1], b)
        else: iv.append([a, b])
    out = []
    for k in range(0, len(iv), 15):
        e = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in iv[k:k + 15])
        out.append(f"volume='if({e},{g:.4f},1)':eval=frame")
    return ",".join(out) or "anull"

def mix_track(items, out, total):   # items: (file, at, vol, maxlen)
    # chia nho de tranh qua nhieu input 1 lan
    parts = []
    for k in range(0, len(items), 40):
        chunk = items[k:k + 40]; inputs, fc = [], []
        for j, (f, at, vol, mx) in enumerate(chunk):
            inputs += ["-i", to_wav(f)]   # acer: doi moi input ve wav truoc, ffmpeg 9 treo khi tron mp3/webm lan lon
            tr = f"atrim=0:{mx},afade=t=out:st={max(mx - 0.12, 0):.2f}:d=0.12," if mx else ""
            fc.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,{tr}adelay={int(at * 1000)}:all=1,volume={vol:.2f}[a{j}]")
        fc.append("".join(f"[a{j}]" for j in range(len(chunk))) + f"amix=inputs={len(chunk)}:normalize=0,apad=whole_dur={total:.3f},atrim=0:{total:.3f}[o]")
        p = f"{out}.{k}.wav"
        open(f"{TMP}/fc_mix.txt", "w").write(";\n".join(fc))
        run(["ffmpeg", "-v", "error", "-y", *inputs, "-/filter_complex", f"{TMP}/fc_mix.txt", "-map", "[o]", "-c:a", "pcm_s16le", p])
        parts.append(p)
    if len(parts) == 1: os.replace(parts[0], out); return
    inputs = sum((["-i", p] for p in parts), [])
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", "".join(f"[{j}:a]" for j in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0[o]",
         "-map", "[o]", "-c:a", "pcm_s16le", out])

MOOD_FILES = {  # Quan bo file Epidemic vao Ruby_work/music/body_<mood>*.mp3 la tu dung; chua co thi dung NHAC TAM
    "SO": "body_so", "CANG": "body_cang", "VUI": "body_vui", "NGO": "body_ngo", "HA": "body_ha"}
TEMP_MUSIC = {"SO": (f"{MEME}/music_test/TEST_preview_The_Unknown.mp3", 0), "CANG": (f"{MEME}/music_test/TEST_preview_The_Unknown.mp3", 88),
              "VUI": (f"{MEME}/music_test/TEST_preview_The_Unknown.mp3", 20), "NGO": (f"{MEME}/music_test/TEST_preview_The_Unknown.mp3", 60),
              "HA": (f"{MEME}/music_test/TEST_preview_The_Unknown.mp3", 100)}

CHEER_END = 149.0   # giay body (= 2:57 video ra); bai dai 149.09 s nen khong phai lap
CHEER_MUSIC = f"{MEME}/music_test/TEST_preview_The_Secret_Treehouse.mp3"
def music_track(total, out):
    marks = [(s["t"], s["mood"]) for s in SH if s["mood"]]
    # Quan 2026-12-10: tu dau body toi ~phut 3 (video ra) dung nhac vui tuoi (Epidemic Sound "The Secret Treehouse", Happy/Quirky, 2:29;
    # day la ban PREVIEW de nghe thu, muon nop phai tai ban chinh thuc); sau do giu nhac the loai cu
    _m_end = next((m for t0, m in reversed(marks) if t0 <= CHEER_END), "VUI")
    marks = [(0.0, "HAPPY"), (CHEER_END, _m_end)] + [x for x in marks if x[0] > CHEER_END]
    used_temp, items = [], []
    for k, (t0, m) in enumerate(marks):
        t1 = marks[k + 1][0] if k + 1 < len(marks) else total
        if m == "HAPPY": f, off, cand = CHEER_MUSIC, 0, True
        else:
            cand = sorted(glob.glob(f"{W}/music/{MOOD_FILES[m]}*"))
            f, off = (cand[0], 0) if cand else TEMP_MUSIC[m]
        if not cand: used_temp.append(m)
        fd = dur(f); L = t1 - t0
        # lap lai bai neu doan dai hon bai
        pos, cur = off % fd, t0
        while cur < t1 - 0.05:
            seg = min(fd - pos, t1 - cur)
            items.append((f, pos, cur, seg)); cur += seg; pos = 0
    # Quan 2026-12-10: canh disco co nhac rieng (disco-sheep-conga) -> tat nhac nen o do, fade 0.3s hai dau
    _duck_disco = ""
    for _s in SH:
        if _s["fx"] == "disco":
            a, b = _s["t"], _s["t"] + _s["D"]
            _duck_disco += f",volume='if(lt(t,{a:.3f}),clip(({a:.3f}-t)/0.3,0,1),if(lt(t,{b:.3f}),0,clip((t-{b:.3f})/0.3,0,1)))':eval=frame"
    inputs, fc = [], []
    for j, (f, pos, at, seg) in enumerate(items):
        inputs += ["-ss", f"{pos:.3f}", "-t", f"{seg:.3f}", "-i", f]
        fc.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-20:TP=-3,aresample=48000,afade=t=in:d=0.6,afade=t=out:st={max(seg - 0.6, 0):.3f}:d=0.6,adelay={int(at * 1000)}:all=1[m{j}]")
    fc.append("".join(f"[m{j}]" for j in range(len(items))) + f"amix=inputs={len(items)}:normalize=0,apad=whole_dur={total:.3f},atrim=0:{total:.3f}{_duck_disco}[o]")
    open(f"{TMP}/fc_mus.txt", "w").write(";\n".join(fc))
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-/filter_complex", f"{TMP}/fc_mus.txt", "-map", "[o]", "-c:a", "pcm_s16le", out])
    return sorted(set(used_temp))

def prep_voice():
    # take Studio da chon (~/Downloads/body_v4_Bxx.mp3) -> voice/body_v4/raw -> cat lang 2 dau + atempo 1.1 + loudnorm -> Bxx.wav
    os.makedirs(f"{VDIR}/raw", exist_ok=True)
    for f in glob.glob(f"{DL}/body_v4_*.mp3"):
        os.replace(f, f"{VDIR}/raw/{os.path.basename(f)}")
    for f in sorted(glob.glob(f"{VDIR}/raw/body_v4_*.mp3")):
        lid = os.path.basename(f)[8:-4]; out = f"{VDIR}/{lid}.wav"
        if os.path.exists(out): continue
        run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af",
             "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
             "atempo=1.1,loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-ac", "1", out])

def main():
    t0 = time.time()
    prep_voice()
    total, vo, warn = plan()
    print(f"tong {total:.1f}s = {int(total // 60)}:{total % 60:04.1f} · {len(SH)} canh · {len(vo)} cau voice · giong tam {sum(v['tmp'] for v in vo)}")
    for w in warn: print("WARN", w)
    if DRY: return
    if "--segs" in sys.argv:   # chi dung truoc cac canh da co voice that (chay song song luc dang tai voice)
        todo = [i for i, s in enumerate(SH) if not s.get("tmp")]
        for n, i in enumerate(todo):
            seg_render(i, SH[i])
            if n % 10 == 0: print(f"segs {n}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
        print("segs xong", len(todo)); return
    # 1) canh (co cache)
    vs, as_ = [], []
    for i, s in enumerate(SH):
        v, a = seg_render(i, s); vs.append(v); as_.append(a)
        if i % 10 == 0: print(f"canh {i}/{len(SH)} {time.time() - t0:.0f}s", flush=True)
    open(f"{TMP}/lv.txt", "w").write("".join(f"file '{v}'\n" for v in vs))
    open(f"{TMP}/la.txt", "w").write("".join(f"file '{a}'\n" for a in as_))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/lv.txt", "-c", "copy", f"{TMP}/base.mp4"])
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/la.txt", "-c", "copy", f"{TMP}/game.wav"])
    total = dur(f"{TMP}/base.mp4")
    # 2) tieng: voice, sfx, nhac, game (tach rieng, khong chung lenh voi hinh)
    mix_track([(v["f"], v["at"], VOICE_GAIN, 0) for v in vo], f"{TMP}/voice.wav", total)
    sfx = []
    for i, s in enumerate(SH):
        if i and s["fx"] not in ("static", "bars") and SH[i - 1]["fx"] not in ("static", "bars"):
            sfx.append((f"{MI}/transition-whoosh.mp3", s["t"], 0.22, 0.6))   # whoosh moi cu cat
        for (off, f, vol, mx) in s["sfx"]:
            sfx.append((f, s["t"] + off, vol * 0.8, mx))
        if s["meme"]:
            if s["fx"] != "disco": sfx.append((f"{MEME}/sfx/sfx_pop.mp3", s["mt"], 0.5, 0.4))
            _mf = f"{MEME}/clip/{s['meme'][0]}.webm"
            if subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_name", "-of", "csv=p=0", _mf], capture_output=True, text=True).stdout.strip():
                sfx.append((_mf, s["mt"], 0.9 if s["fx"] != "disco" else 0.3, s["meme"][2]))   # tieng goc cua meme
        if s["txt"]:
            sfx.append((f"{MEME}/sfx/sfx_pop.mp3", s["t"] + s["txt"][1], 0.45, 0.4))
    mix_track(sfx, f"{TMP}/sfx.wav", total)
    temp = music_track(total, f"{TMP}/music.wav")
    vstr = "+".join(f"between(t,{v['at'] - 0.1:.2f},{v['at'] + v['d'] + 0.1:.2f})" for v in vo)
    open(f"{TMP}/fc_a.txt", "w").write(";\n".join([
        f"[0:a]volume=0.75,{duck(vo, 0.25 / 0.75)}[game]",
        f"[3:a]volume=0.68,{duck(vo, 0.42 / 0.68)}[mus]",
        f"[2:a]{duck(vo, 0.6)}[sfx]",
        f"[1:a][sfx][game][mus]amix=inputs=4:normalize=0,alimiter=limit=0.89:level=false,atrim=0:{total:.3f}[aout]"]))
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/game.wav", "-i", f"{TMP}/voice.wav", "-i", f"{TMP}/sfx.wav", "-i", f"{TMP}/music.wav",
         "-/filter_complex", f"{TMP}/fc_a.txt", "-map", "[aout]", "-c:a", "aac", "-b:a", "192k", f"{TMP}/audio.m4a"])
    # 3) khong con buoc chong sticker toan phim (da nam trong tung canh). Ghep hinh + tieng thanh body chua meme;
    #    meme duoc chong CUOI CUNG sau khi ghep hook (join_full.py)
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/base.mp4", "-i", f"{TMP}/audio.m4a", "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", OUT_NOMEME])
    info = dict(total=round(total, 2), render_s=round(time.time() - t0, 1), giong_tam=[v["id"] for v in vo if v["tmp"]],
                nhac_tam=temp, warn=warn, voice=[(v["id"], round(v["at"], 2)) for v in vo],
                memes=[(s["meme"][0], round(s["mt"], 3), s["meme"][2], s["meme"][3], s["fx"] == "disco") for s in SH if s["meme"]])
    json.dump(info, open(f"{TMP}/info.json", "w"), indent=1)
    print(json.dumps({k: info[k] for k in ("total", "render_s", "giong_tam", "nhac_tam", "warn")}, ensure_ascii=False))

if __name__ == "__main__":
    main()
