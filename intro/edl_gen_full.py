"""Ruby Says bản đầy đủ từ source MỚI 2026-12-06 01-50-24 (hook + mở đầu + thân bài + kết, một lần render).
  python edl_gen_full.py && python -I body.py edl_full.json   -> done/Ruby_Says_Full_v6.mp4 + ../Ruby_Says_Full_v6_markers.md
- Bỏ các khúc game khựng (lag_0150.json, đo bằng chênh lệch khung hình), TRỪ: đi ra phòng khách (35–54.5s) và "what's your name" (125–141s),
  và không cắt vào lúc Ruby đang nói (tr_0150.txt, whisper small.en).
- Masha nói ở khoảng lặng; chỗ không có khoảng lặng thì chèn khung dừng + zoom (không đè giọng Ruby, theo góp ý user).
- Voice mới (voice/body2/nNN_tK.mp3) tạo trên OTA Creator Studio; chưa có file thì để trống chỗ và in cảnh báo."""
import json, os, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V = "2026-12-06 01-50-24.mp4"
OV = HERE / "ov"
IMPACT = r"C:\Windows\Fonts\impact.ttf"
FPS = 30
KEEP = [(35.0, 54.5), (125.0, 141.0)]   # user: giữ nguyên lag ở đoạn ra phòng khách và "what's your name"
LAG = json.load(open(HERE / "lag_0150.json"))
SPEECH = [tuple(map(float, l.split()[:2])) for l in open(HERE / "tr_0150.txt", encoding="utf-8") if l.strip()]
SPEECH_TXT = [(float(l.split()[0]), float(l.split()[1]), l.split(None, 2)[2].strip()) for l in open(HERE / "tr_0150.txt", encoding="utf-8") if l.strip()]


def minus(iv, cuts):
    out = [iv]
    for c0, c1 in cuts:
        nxt = []
        for a, b in out:
            if c1 <= a or c0 >= b: nxt.append((a, b)); continue
            if a < c0: nxt.append((a, c0))
            if c1 < b: nxt.append((c1, b))
        out = nxt
    return out


CUTS = []
for a, b in LAG:   # bỏ phần lag nằm trong KEEP hoặc trùng lời Ruby
    CUTS += minus((a, b), KEEP + [(s - 0.15, e + 0.15) for s, e in SPEECH])
CUTS = [c for c in CUTS if c[1] - c[0] >= 0.2]

# ---------- kịch bản dựng: (nhãn, a, b, fx). fx có "freeze" = giữ 1 khung (a) trong (b-a) giây, không cắt lag.
HOOK = [("h1", 472.0, 474.0, "dread+zoom:1.5@960,520"), ("h1f", 474.0, 476.7, "freeze+zoom:2.4@960,540+dread"), ("h2", 675.9, 677.2, "shake:30"), ("h3", 661.0, 666.0, "shake:35+dread"),
        ("h4", 507.4, 511.2, "dread"), ("h5", 580.9, 583.0, "zoom:2.2@690,430+shake:12"), ("h6", 784.0, 787.5, "shake:18"),
        ("h7", 796.0, 798.0, "shake:38"), ("h8", 802.5, 805.0, "")]
NO_SHADOW = bool(os.environ.get("NO_SHADOW"))   # 1 = hook không có cảnh bóng đen cuối hành lang (user yêu cầu 2026-12-07)
SUF = "_v7" if NO_SHADOW else ""
if NO_SHADOW: HOOK = [x for x in HOOK if x[0] not in ("h1", "h1f")]
OPEN = [("o_home", 0.0, 35.0, ""), ("o_lr", 35.0, 54.5, ""), ("o_draw", 54.5, 60.5, ""), ("o_drawf", 59.5, 66.7, "freeze"),
        ("o_tab", 60.6, 63.2, ""), ("o_tabf", 63.0, 68.6, "freeze"), ("o_note", 64.0, 67.0, "zoom:1.8"), ("o_notef", 67.0, 96.8, "freeze+zoom:1.8"),
        ("o_box", 71.0, 96.0, ""), ("o_tv", 110.0, 128.5, "")]
BODY = [("b1", 128.5, 132.6, ""), ("b1nf", 132.6, 135.0, "freeze+zoom:1.2"), ("b1c", 132.6, 139.6, ""), ("b1f", 139.0, 144.2, "freeze+zoom:1.4"), ("b2", 139.6, 182.2, ""), ("b2f", 182.0, 188.0, "freeze+zoom:1.3@960,700"), ("b2b", 182.2, 185.3, ""),
        ("b3", 185.3, 200.8, ""), ("b4", 225.0, 254.3, ""), ("b5", 254.3, 280.2, ""), ("b5rf", 272.0, 280.2, "rev"), ("b5f", 272.0, 280.0, "freeze+zoom:3@968,520"), ("b5b", 280.2, 291.0, ""), ("b7", 334.0, 342.5, ""),
        ("b8", 342.5, 366.0, ""), ("b9", 372.0, 388.0, ""), ("b9f", 382.5, 387.0, "freeze+zoom:1.4"), ("b9b", 388.0, 392.0, ""),
        ("b10", 392.0, 404.0, ""), ("b11", 437.0, 459.8, ""), ("b12", 459.8, 475.1, ""), ("b12f", 475.0, 478.6, "freeze+zoom:1.6"),
        ("b13", 475.1, 488.4, ""), ("b13f", 488.4, 495.6, "freeze+zoom:1.3"), ("b14", 488.4, 511.0, ""), ("b14f", 510.0, 514.2, "freeze+zoom:1.3"),
        ("b15", 511.0, 524.0, ""), ("b16", 540.0, 553.5, ""), ("b16f", 553.4, 554.2, "freeze+zoom:1.1"), ("b17", 553.5, 581.2, ""), ("b17f", 581.1, 584.9, "freeze+zoom:2.2@690,430"),
        ("b18", 581.2, 590.0, ""), ("b19", 628.0, 655.3, ""), ("b19f0", 655.0, 659.0, "freeze+zoom:2.5@360,330"), ("b19b", 655.3, 676.7, ""), ("b19f", 676.7, 679.5, "freeze+zoom:1.3@840,450"), ("b20", 676.7, 690.2, ""),
        ("b20f", 687.0, 691.6, "freeze+zoom:1.3"), ("b21", 695.1, 700.0, ""), ("b22", 729.0, 734.6, ""), ("b22f", 734.6, 738.0, "freeze+zoom:2.2@940,520"), ("b22b", 734.6, 746.2, ""), ("b23", 746.2, 813.5, ""),
        ("b24", 813.5, 829.4, ""), ("b25b", 872.0, 891.3, ""), ("b25f", 891.3, 897.2, "freeze+zoom:1.2"), ("b25c", 891.3, 900.0, ""), ("b27", 1029.5, 1044.7, ""),
        ("b28", 1044.7, 1133.5, ""), ("b29", 1133.5, 1171.0, ""), ("b30", 1171.0, 1172.4, ""), ("b30f", 1172.2, 1180.7, "freeze")]   # kết: màn đen, không có chữ THE END

def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ROOT / p)]))


# khung dừng dài vừa đúng câu voice nói trên nó (khi đã có file voice)
FZV = {"b1nf": "body2/n32_t3", "b1f": "body/s16_t1", "b2f": "body2/n16_t1", "b9f": "body2/n30_t2", "b12f": "body2/n31_t1", "b19f0": "body2/n19_t1", "b22f": "body2/n22_t3", "b13f": "body/s19_t1", "b14f": "body2/n05_t3",
       "b17f": "body2/n07_t1", "b19f": "body2/n08_t2", "b20f": "body2/n09_t3", "b25f": "body/s27_t1"}
for i, (lab, a, b, fx) in enumerate(BODY):
    vp = ROOT / "voice" / f"{FZV.get(lab, '-')}.mp3"
    if vp.exists(): BODY[i] = (lab, a, round(a + max(2.5, dur(vp) + 0.6), 2), fx)
    if lab == "b5f" and (ROOT / "voice/body2/n18_t3.mp3").exists():   # tua lại + 2 câu bàn về bóng Ruby cạnh tủ lạnh
        BODY[i] = (lab, a, round(a + 0.6 + dur("voice/body2/n17_t3.mp3") + 0.3 + dur("voice/body2/n18_t3.mp3") + 0.6, 2), fx)
for i, (lab, a, b, fx) in enumerate(BODY):   # màn đen kết đủ dài cho tiếng hét n29 + câu like/sub
    if lab == "b30f" and (ROOT / "voice/body2/n29_t3.mp3").exists():
        BODY[i] = (lab, a, round(a + max(8.5, dur("voice/body2/n29_t3.mp3") - (1172.4 - 1169.6) + 0.6 + dur("voice/body/s31_t2.mp3") + 1.2), 2), fx)
NOLAG = {"b19b", "b23", "b25b", "b25f", "b25c", "b26", "b27", "b28", "b29", "b30"}   # user: từ phút 11 + đoạn nến + đoạn trốn KHÔNG cắt lag (cắt vụn làm tiếng nhảy loạn)

pieces, parts, t = [], [], 0.0     # parts: (nhãn, a, b, out0)
for lab, a, b, fx in HOOK + OPEN + BODY:
    if "freeze" in fx or "rev" in fx or lab.startswith("h") or lab in NOLAG:
        ivs = [(a, b)]
    else:
        ivs = [iv for iv in minus((a, b), CUTS) if iv[1] - iv[0] >= 0.25]
    for x0, x1 in ivs:
        sp = 4 if "rev" in fx else 1
        d = round((x1 - x0) / sp * FPS) / FPS
        pieces.append([V, round(x0, 3), round(x1, 3), sp] + ([fx] if fx else []))
        parts.append((lab, x0, x1, t)); t += d
TOTAL = t
START = {}
for lab, a, b, o in parts: START.setdefault(lab, o)
END = {lab: o + round((b - a) / (4 if lab.endswith("rf") else 1) * FPS) / FPS for lab, a, b, o in parts}


def O(lab, s=None):
    """giây gốc s trong cảnh lab -> giây trên video ra (không có s = đầu cảnh)"""
    ps = [p for p in parts if p[0] == lab]
    if s is None: return ps[0][3]
    for _, a, b, o in ps:
        if s < a: return o
        if s <= b: return o + s - a
    return END[lab]


SEC = {"hook": (0, START["o_home"]), "open": (START["o_home"], START["b1"]), "body": (START["b1"], TOTAL)}

# ---------- chữ, sticker, sfx
def label(name, text, size, fill=(255, 221, 0), W=1800):
    f = ImageFont.truetype(IMPACT, size); H = int(size * 1.5)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, (H - size) / 2 - 6), text, font=f, fill=fill, stroke_width=8, stroke_fill=(0, 0, 0))
    im.crop((int((W - w) / 2) - 14, 0, int((W + w) / 2) + 14, H)).save(OV / f"{name}.png")


label("f_who2", "WHO IS THAT?!", 120, (255, 80, 80)); label("f_who3", "WAIT... WHO'S THAT?!", 110, (255, 80, 80)); label("f_what", "WHAT IS THAT THING?!", 110, (255, 80, 80)); label("f_how", "HOW DOES SHE KNOW?!", 96)
label("f_frog", "A FROG... IN MY BATHROOM?", 90); label("f_x", "STRIKE!", 130, (255, 80, 80)); label("f_5", "5 IN A ROW!", 120, (120, 255, 120))
Image.open(OV / "op_arrow.png").resize((140, 60)).rotate(-90, expand=True).save(OV / "op_arrow_dn2.png")
for ex in ("Lo lang", "So hai", "Hot hoang", "Hoai nghi", "Cang thang", "Buon", "Men mo", "Tuc gian", "Kho tin", "Chan nan", "Cuoi guong",
           "Khich le", "Ngac nhien", "Cuoi lon", "Met nhoc", "Chong mat"):
    nm = "ru_m_" + ex.replace(" ", "")
    if not (OV / f"{nm}.png").exists():
        im = Image.open(ROOT / "masha" / f"Masha_{ex}.png").convert("RGBA"); im = im.crop(im.getbbox())
        im.resize((round(im.width * 460 / im.height), 460), Image.LANCZOS).save(OV / f"{nm}.png")

ov, sfx, voice, mute, notes = [], [], [], [], []
M = ("W-w-25", "H-h-15")
def add(name, t0, d, x="(W-w)/2", y="60"): ov.append([name, "@out", round(t0, 3), round(d, 3), x, y])
def snd(f, t0, vol, mx=None):
    p = f"meme/sfx/{f}.mp3"; assert (ROOT / p).exists(), p
    sfx.append([p, "@out", round(t0, 3), vol] + ([mx] if mx else []))
def meme(f, t0, d, vol=0.4):
    p = f"meme/clip/{f}.webm"; assert (ROOT / p).exists(), p
    ov.append([p, "@out", round(t0, 3), d, "40", "H-h-30", 380, vol])


def say(path, t0, face=None, est=None, mute_game=False):
    """voice Masha ở giây ra t0 + sticker; file chưa có -> ghi chú (est = độ dài ước tính)"""
    if (ROOT / path).exists():
        d = dur(path); voice.append([path, round(t0, 3), 1.0])
    else:
        d = est or 4.0; notes.append(f"THIẾU voice {path} @ {t0:.1f}s (~{d:.1f}s)")
    if face: add("ru_m_" + face.replace(" ", ""), t0, max(2.5, d + 0.3), *M)
    if mute_game: mute.append([round(t0, 2), round(t0 + d, 2)])
    return d


# ===== HOOK (giữ voice s12–s15, meme 3 cái, chữ lớn tiếng Anh)
h = START
if "h1" in h:
    say("voice/hook/s12_t1.mp3", h["h1"] + 0.8, "Lo lang"); add("hk2_what", h["h1"] + 2.6, 2.1, y="800")
    snd("sfx_riser", h["h1"], .35, 4.7); snd("sfx_heartbeat", h["h1"] + 0.5, .5, 2.7)
add("tl_red", h["h2"] + 0.1, 0.5, "0", "0"); snd("sfx_horror_sting", h["h2"], .8, 2.5); snd("vine_boom", h["h2"], .6); meme("cat_screaming", h["h2"], 1.3)
say("voice/hook/s13_t2.mp3", h["h3"] + 0.2, "Hot hoang", mute_game=True); add("hk2_run", h["h3"] + 0.3, 2.0, y="150"); meme("dog_scared", h["h3"] + 0.4, 2.6)
snd("sfx_fast_swoosh", h["h3"], .5); snd("sfx_heartbeat", h["h3"] + 0.2, .6, 2.7); snd("sfx_crowd_gasp", h["h3"] + 0.8, .4, 1.5)
say("voice/hook/s14_t1.mp3", h["h4"] + 0.2, "Hoai nghi", mute_game=True); add("hk2_ruby", h["h4"] + 0.2, 3.6, y="150"); add("hk2_who", h["h5"] + 0.1, 2.0, y="150")
snd("record_scratch", h["h4"] + 0.2, .5, 1.2); snd("sfx_glitch_transition", h["h5"], .5, 0.6); snd("dun_dun_dunn", h["h5"], .5, 2.5)
say("voice/hook/s15_t1.mp3", h["h6"] + 0.3, "So hai", mute_game=True); snd("sfx_riser_metallic", h["h6"], .4, 3.0); snd("sfx_heartbeat", h["h6"] + 0.2, .6, 2.7)
add("tl_red", h["h7"] + 0.6, 0.6, "0", "0"); snd("sfx_jumpscare_scream", h["h7"] + 0.6, .7, 2.0); snd("sfx_bass_impact", h["h7"] + 0.6, .6, 2.0)
add("hk2_surv", h["h8"], END["h8"] - h["h8"], y="480"); meme("dog_sad_black", h["h8"] + 0.2, 2.2); snd("sfx_flatline", h["h8"], .35, 2.3)
for lab, v in (("h1", 6), ("h1f", 6), ("h2", 9), ("h3", 9), ("h4", 8), ("h5", 8), ("h6", 10), ("h7", 11), ("h8", 11)):
    if lab in h: add(f"hud_ru{v}", h[lab], END[lab] - h[lab], "W-w-30", "30")

# ===== MỞ ĐẦU (voice cũ, mốc khớp cảnh mới)
add("hud_ru0", SEC["open"][0], SEC["open"][1] - SEC["open"][0], "W-w-30", "30")
v1 = O("o_home") + 0.4; say("voice/Come back from school.mp3", v1); add("ru_m_Metnhoc", v1 + 0.1, 3.6, *M); add("ru_m_Cuoilon", v1 + 3.8, 3.6, *M)
say("voice/open/bag_t1.mp3", O("o_home", 24.0), "Met nhoc")
v2 = O("o_lr", 36.5); say("voice/Hungry v2.mp3", v2); add("ru_m_Chongmat", v2 + 0.2, 4.8, *M); add("ru_m_Cuoiguong", v2 + 5.4, 5.0, *M)
v3 = O("o_draw", 55.0); say("voice/Show drawing.mp3", v3); add("ru_m_Cuoilon", v3 + 5.7, 6.0, *M); snd("ding", v3 + 0.3, 0.5, 1.5)
VA = O("o_note") - 7.84; say("voice/Note seen.mp3", VA, "Hoai nghi")
VB = O("o_note") + 0.3; say("voice/Note read.mp3", VB)
# lá thư mới (thẳng, đo trên khung 67s, zoom 1.8 quanh tâm): out = (x-426.7)*1.8, (y-240)*1.8
add("op_arrow", VB + 0.0, 7.5, "242", "171"); add("op_l_out", VB + 0.0, 7.5, "30", "96"); snd("whoosh", VB, 0.5, 1.0)
add("op_ring2", VB + 5.1, 2.6, "905", "170"); snd("sfx_pop", VB + 5.1, 0.6)
add("op_arrow_dn2", VB + 8.0, 4.0, "1200", "40"); add("op_l_pizza", VB + 8.0, 4.0, "790", "30"); snd("sfx_pop", VB + 8.0, 0.6)
add("op_arrow", VB + 15.7, 4.0, "275", "288"); add("op_l_game", VB + 15.7, 4.0, "30", "383"); snd("whoosh", VB + 15.7, 0.5, 1.0)
add("ru_m_Khichle", VB + 19.5, 3.6, *M); snd("sfx_kids_yay", VB + 19.7, 0.6, 1.2)
add("op_arrow", VB + 23.4, 5.8, "256", "405"); add("op_l_rem", VB + 23.4, 5.8, "30", "500"); snd("whoosh", VB + 23.4, 0.5, 1.0)
add("op_ring2", VB + 29.5, 3.0, "560", "532"); add("op_l_love", VB + 29.5, 3.0, "30", "620"); snd("sfx_crowd_aww", VB + 29.5, 0.7, 2.8)
assert VB + 32.5 <= END["o_notef"] + 0.05, (VB + 32.5, END["o_notef"])
meme("cat_dancing_jp", O("o_box", 72.5), 3.6, 0.5)
VG = O("o_box", 76.4); say("voice/Gift.mp3", VG); add("ru_m_Khichle", VG, 6.5, *M); add("ru_m_Cuoilon", VG + 8.0, 2.8, *M); snd("anime_wow", VG + 0.1, 0.5, 2.0)

# ===== THÂN BÀI + KẾT
B = "voice/body/"; N = "voice/body2/"
say(N + "n32_t3.mp3", O("b1nf") + 0.15, "Cuoi lon", 2.5); snd("sfx_kids_yay", O("b1nf") + 0.2, 0.3, 1.2)   # trả lời "What's your name?"
say(B + "s16_t1.mp3", O("b1f") + 0.2, "Hoai nghi"); snd("sfx_suspicious", O("b1f"), 0.5, 3.0)
say(N + "n16_t1.mp3", O("b2f") + 0.2, "Ngac nhien"); snd("sfx_wrong_buzzer", O("b2", 177.3), 0.6, 1.1)
say(N + "n01_t2.mp3", O("b5", 260.6), "Kho tin", 4.6); add("f_how", O("b5", 260.8), 3.2, y="150"); snd("sfx_suspense_sting", O("b5", 260.6), 0.6)
snd("sfx_fast_forward_vhs", O("b5rf"), 0.5, END["b5rf"] - O("b5rf")); add("tl_red", O("b5rf"), 0.3, "0", "0")   # tua lại
snd("huh", O("b5f"), 0.6); snd("sfx_suspense_sting", O("b5f") + 0.3, 0.6)
d17 = say(N + "n17_t3.mp3", O("b5f") + 0.6, "Ngac nhien", 4.5); add("f_who3", O("b5f") + 0.6, 3.0, y="800")
say(N + "n18_t3.mp3", O("b5f") + 0.9 + d17, "Lo lang", 5.0)
say(N + "n02_t3.mp3", O("b8", 346.6), "Kho tin", 4.6); add("f_frog", O("b8", 361.0), 3.0, y="150"); snd("sfx_boing", O("b8", 362.0), 0.5)
say(N + "n30_t2.mp3", O("b9f") + 0.2, "Hot hoang", 4.5); snd("sfx_horror_sting", O("b9f"), 0.6, 2.5)
say(N + "n31_t1.mp3", O("b12f") + 0.2, "Ngac nhien", 3.2); snd("sfx_suspense_sting", O("b12f"), 0.7); snd("sfx_heartbeat", O("b12f") + 0.3, 0.4, 2.7)
say(B + "s19_t1.mp3", O("b13f") + 0.2, "Hot hoang"); add("ru_who", O("b13f") + 0.5, 3.5, y="800"); snd("record_scratch", O("b13f"), 0.6); snd("dun_dun_dunn", O("b13f") + 0.6, 0.6, 3.0)
say(B + "s20_t1.mp3", O("b14", 497.3), "Lo lang")
say(N + "n05_t3.mp3", O("b14f") + 0.2, "Hot hoang", 3.8); snd("sfx_glitch_transition", O("b14f"), 0.6, 1.5)
say(N + "n06_t2.mp3", O("b16", 549.25), "Cuoi guong", 3.0)
say(B + "s21_t3.mp3", O("b17", 564.0), "So hai"); snd("sfx_suspense_sting", O("b17", 553.6), 0.6)
say(N + "n07_t1.mp3", O("b17f") + 0.15, "Hot hoang", 3.4); add("f_who2", O("b17f") + 0.2, 3.4, y="800"); snd("sfx_horror_sting", O("b17f"), 0.8, 2.5)
add("tl_red", O("b19f0"), 0.4, "0", "0"); snd("sfx_horror_sting", O("b19f0"), 0.7, 2.5)
say(N + "n19_t1.mp3", O("b19f0") + 0.2, "So hai", 3.0); add("f_what", O("b19f0") + 0.3, 2.6, y="800")
d20 = say(N + "n20_t1.mp3", O("b19b", 661.5), "Buon", 4.5)
say(N + "n21_t2.mp3", O("b19b", 661.5) + d20 + 0.4, "Buon", 4.0)
add("tl_red", O("b19f"), 0.5, "0", "0"); snd("sfx_jumpscare_scream", O("b19f"), 0.6, 1.6); snd("sfx_bass_impact", O("b19f"), 0.6, 2.0)
say(N + "n08_t2.mp3", O("b19f") + 0.3, "So hai", 2.3)
say(N + "n09_t3.mp3", O("b20f") + 0.2, "Hot hoang", 4.2); snd("dun_dun_dunn", O("b20f"), 0.5, 2.5)
add("ru_hide", O("b23", 746.4), 2.5, y="150"); snd("sfx_heartbeat", O("b23", 747.0), 0.4, 2.7)
say(N + "n10_t1.mp3", O("b23", 748.0), "Hot hoang", 3.6)
add("tl_red", O("b22f"), 0.4, "0", "0"); snd("sfx_bass_impact", O("b22f"), 0.6, 2.0); snd("sfx_horror_sting", O("b22f"), 0.5, 2.0)
say(N + "n22_t3.mp3", O("b22f") + 0.2, "Hot hoang", 3.5)
say(B + "s23_t2.mp3", O("b23", 762.8), "Cang thang"); snd("sfx_heartbeat", O("b23", 768.0), 0.35, 2.7)
say(N + "n23_t3.mp3", O("b23", 768.5), "So hai", 4.0)
say(N + "n11_t2.mp3", O("b23", 779.5), "So hai", 3.8); snd("sfx_heartbeat", O("b23", 785.0), 0.35, 2.7)
say(N + "n24_t1.mp3", O("b23", 784.6), "Buon", 3.5)
say(N + "n25_t2.mp3", O("b23", 790.0), "Cang thang", 3.5)
say(N + "n26_t1.mp3", O("b23", 794.6), "Hot hoang", 3.5); snd("sfx_bass_impact", O("b23", 796.6), 0.5, 1.5)
say(N + "n28_t2.mp3", O("b23", 798.6), "Cang thang", 3.0)
say(N + "n27_t2.mp3", O("b23", 804.3), "Met nhoc", 6.0)
say(N + "n12_t3.mp3", O("b24", 823.6), "Met nhoc", 3.6)
add("f_5", O("b25b", 890.6), 2.5, y="150"); snd("sfx_victory", O("b25b", 890.6), 0.5, 1.3)
say(B + "s27_t1.mp3", O("b25f") + 0.15, "Cuoi lon")
say(B + "s28_t2.mp3", O("b28", 1044.8), "Kho tin")
for i, s in enumerate((1065.0, 1095.0, 1126.0, 1131.0), 1):
    add(f"ru_c{i}", O("b28", s), 2.5, y="150"); snd("ding", O("b28", s), 0.45, 1.0)
say(N + "n14_t2.mp3", O("b28", 1126.6), "Lo lang", 4.0)   # sau cây nến thứ 3
say(N + "n15_t1.mp3", O("b29", 1141.0), "So hai", 3.6)
add("ru_end1", O("b29", 1150.0), 4.5, y="150")
say(B + "s29_t2.mp3", O("b29", 1154.0), "Ngac nhien")
d29 = say(N + "n29_t3.mp3", O("b29", 1169.6), "Hot hoang", 3.0); snd("sfx_dramatic_boom", O("b29", 1169.8), 0.35, 2.0)
say(B + "s30_t1.mp3", O("b29", 1159.5), "Hot hoang"); add("ru_end2", O("b29", 1159.5), 5.0, y="150"); snd("dun_dun_dunn", O("b29", 1164.2), 0.35, 2.5)
# thoại lấp khoảng lặng lúc chơi (vui -> bất an -> sợ), xem lap_khoang_lang.json; take chọn ở lap_khoang_lang_pick.json
QPICK = json.load(open(HERE / "lap_khoang_lang_pick.json")) if (HERE / "lap_khoang_lang_pick.json").exists() else {}
for qid, lab, s0, face, en, vn in json.load(open(HERE / "lap_khoang_lang.json", encoding="utf-8")):
    say(N + f"{qid}_{QPICK.get(qid, 't1')}.mp3", O(lab, s0), face, 2.5)
e = O("b30f")
e = max(e, O("b29", 1169.6) + d29 + 0.3)
add("tl_black", O("b30f"), END["b30f"] - O("b30f"), "0", "0")   # màn đen sạch, không UI/THE END
add("ru_m_Hothoang", O("b30f") + 0.01, O("b29", 1169.6) + d29 + 0.3 - O("b30f"), *M)   # Masha hét vẫn hiện trên màn đen
say(B + "s31_t2.mp3", e + 0.3, "Khich le"); add("ru_sub", e + 0.2, END["b30f"] - e - 0.2, y="150"); snd("sfx_pop", e + 0.2, 0.3)
assert e + 0.3 + dur(B + "s31_t2.mp3") + 0.5 <= END["b30f"], "màn đen kết quá ngắn"
mute.append([round(O("b30"), 2), round(END["b30f"], 2)])     # kết: tắt hẳn tiếng game để nghe rõ like/comment/subscribe
PANIC = [("b1", 1), ("b4", 2), ("b5", 3), ("b8", 4), ("b12", 5), ("b14", 6), ("b17", 6), ("b17f", 7), ("b19", 8), ("b20", 9), ("b22", 8),
         ("b23", 10), ("b24", 7), ("b27", 6), ("b28", 5), ("b29", 8), ("b30", 11)]
for i, (lab, v) in enumerate(PANIC):
    t1 = START[PANIC[i + 1][0]] if i + 1 < len(PANIC) else TOTAL
    add(f"hud_ru{v}", START[lab], t1 - START[lab], "W-w-30", "30")

# ---------- kiểm tra: voice Masha không đè lời Ruby (trừ chỗ đã mute)
ruby_out = []
for s, e2, txt in SPEECH_TXT:
    for lab, a, b, o in parts:
        if lab.startswith(("b", "o")) and "f" not in lab[1:] and a <= s < b:
            ruby_out.append((o + s - a, o + min(e2, b) - a, txt)); break
for p, t0, _ in voice:
    t1 = t0 + dur(p)
    for s, e2, txt in ruby_out:
        if s < t1 - 0.2 and e2 > t0 + 0.2 and not any(m0 <= s and e2 <= m1 for m0, m1 in mute):
            notes.append(f"ĐÈ: {Path(p).name} {t0:.1f}-{t1:.1f} với Ruby '{txt[:40]}' {s:.1f}-{e2:.1f}")
voice.sort(key=lambda v: v[1])
for (p1, t1, _), (p2, t2, _) in zip(voice, voice[1:]):
    if t1 + dur(p1) > t2 + 0.05: notes.append(f"MASHA CHỒNG: {Path(p1).name} hết {t1 + dur(p1):.1f} > {Path(p2).name} {t2:.1f}")
edl = {"src": "raw video", "out": f"done/Ruby_Says_Full{SUF or '_v6'}.mp4", "intro": None, "fill": False, "tmp": "tmp_full6", "freeze_src": V,
       "vrate": "30M", "patch": "1668:1036:252:44", "badges": False, "pieces": pieces, "overlays": ov, "sfx": sfx, "voice": voice, "mute": mute}
json.dump(edl, open(HERE / f"edl_full{SUF}.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump(parts, open(HERE / f"parts_full{SUF}.json", "w"))


def tc(s): return f"{int(s // 60)}:{s % 60:04.1f}"
lines = ["# Markers Ruby Says Full v6 (source mới 2026-12-06 01-50-24)", "", f"Dài {tc(TOTAL)}. Hook {tc(SEC['open'][0])}, mở đầu tới {tc(SEC['body'][0])}.", "",
         "| Mốc | Cảnh | Giây gốc |", "|---|---|---|"]
for lab, a, b, fx in HOOK + OPEN + BODY:
    lines.append(f"| {tc(START[lab])} | {lab} {fx} | {a:g}–{b:g} |")
(ROOT / f"Ruby_Says_Full{SUF or '_v6'}_markers.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"total {tc(TOTAL)} ({TOTAL:.1f}s), pieces {len(pieces)}, hook {SEC['open'][0]:.1f}s, open {SEC['body'][0] - SEC['open'][0]:.1f}s, body {TOTAL - SEC['body'][0]:.1f}s")
print("\n".join(notes))
