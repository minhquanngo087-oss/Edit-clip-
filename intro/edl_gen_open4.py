"""Đoạn mở đầu v7 (nguồn mới recovered, giữ nguyên kịch bản/voice của v6): vào nhà -> khoe tranh -> thấy lá thư -> mở thư, hiệu ứng rơi đúng nhịp từng câu thoại.
  python edl_gen_open2.py && python -I body.py edl_open4.json   -> done/Ruby_Open_v6.mp4
Mốc thời gian thoại lấy từ whisper (small.en), xem VOICE_B bên dưới."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V = "2026-12-05 19-19-00_recovered.mp4"   # nguồn mới (khôi phục từ OBS 19-19-00), 16:9 không có viền đen
OV = HERE / "ov"
IMPACT = r"C:\Windows\Fonts\impact.ttf"
FPS = 30
ZK = 1.615   # zoom vào lá thư: crop tâm (960,540), gốc (427,240), nhân 1.8
FREEZE = 28.5   # lá thư đứng hình suốt thoại đọc thư (29.3s) + khoanh I LOVE MOM

# (nhãn, a, b, fx)
P = [("walk", 8.0, 41.5, ""), ("draw", 41.5, 47.0, ""), ("drawf", 45.5, 52.1, "freeze"),
     ("tab", 47.5, 50.7, ""), ("tabf", 50.2, 54.9, "freeze"),
     ("note", 50.8, 55.5, f"zoom:{ZK}"), ("notef", 55.0, 55.0 + FREEZE, f"freeze+zoom:{ZK}"),
     ("gift", 57.5, 78.5, "")]   # đi liên tục tới hộp quà, nhấc lên (~67) rồi nói


def arrow(name, w=330, h=90):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(6, h * .3), (w * .62, h * .3), (w * .62, 4), (w - 6, h / 2), (w * .62, h - 4), (w * .62, h * .7), (6, h * .7)]
    d.polygon(pts, fill=(235, 30, 40, 255), outline=(255, 255, 255, 255), width=5)
    im.save(OV / f"{name}.png")


def ring(name, w=150, h=96):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6, 6, w - 7, h - 7), outline=(255, 255, 255, 255), width=14)
    d.ellipse((6, 6, w - 7, h - 7), outline=(235, 30, 40, 255), width=8)
    im.save(OV / f"{name}.png")


def label(name, text, size, fill=(255, 221, 0), W=1700):
    f = ImageFont.truetype(IMPACT, size); H = int(size * 1.5)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, (H - size) / 2 - 6), text, font=f, fill=fill, stroke_width=8, stroke_fill=(0, 0, 0))
    im.crop((int((W - w) / 2) - 14, 0, int((W + w) / 2) + 14, H)).save(OV / f"{name}.png")


arrow("op_arrow"); ring("op_ring", 104, 66); ring("op_ring2", 260, 80)
Image.open(OV / "op_arrow.png").resize((200, 90)).rotate(-90, expand=True).save(OV / "op_arrow_dn.png")   # mũi tên chỉ xuống
label("op_l_pizza", "LUCKY! PIZZA!", 56); label("op_l_love", "I LOVE MOM!", 70, (255, 130, 190))
label("op_l_out", "MOM'S OUT UNTIL 11", 52); label("op_l_game", "UNCLE SENT A GAME!", 52, (255, 255, 255))
label("op_l_rem", "NO STRANGERS!", 52, (255, 90, 90))
for ex in ("Cuoi lon", "Khich le", "Met nhoc", "Chong mat", "Cuoi guong"):
    nm = "ru_m_" + ex.replace(" ", "")
    if not (OV / f"{nm}.png").exists():
        im = Image.open(ROOT / "masha" / f"Masha_{ex}.png").convert("RGBA"); im = im.crop(im.getbbox())
        im.resize((round(im.width * 460 / im.height), 460), Image.LANCZOS).save(OV / f"{nm}.png")

pieces, st, t = [], {}, 0.0
for lab, a, b, fx in P:
    pieces.append([V, a, b, 1] + ([fx] if fx else [])); st[lab] = t; t += round((b - a) * FPS) / FPS
TOTAL = t
ov, sfx = [], []
def add(name, t0, d, x="(W-w)/2", y="60"): ov.append([name, "@out", round(t0, 3), d, x, y])
S = "meme/sfx/"
def snd(f, t0, vol, mx=None): sfx.append([S + f + ".mp3", "@out", round(t0, 3), vol] + ([mx] if mx else []))
add("hud_ru0", 0.0, TOTAL, "W-w-30", "30")
M = "W-w-25", "H-h-15"

# --- thoại + Masha: vào nhà
V1, V2, V3 = 0.4, 18.3, 33.0
add("ru_m_Metnhoc", V1 + 0.1, 5.1, *M); add("ru_m_Cuoilon", V1 + 5.3, 2.6, *M)   # "so tired" -> mệt, "still gonna play hehe" -> cười
add("ru_m_Metnhoc", 9.9, 3.1, *M)   # "first, take off my bag" -> mệt
add("ru_m_Chongmat", V2 + 0.2, 4.8, *M); add("ru_m_Cuoiguong", V2 + 5.4, 3.3, *M)   # "I'm so hungry" -> choáng, "Mom? Mom" -> cười gượng
add("ru_m_Cuoilon", V3 + 5.7, 4.2, *M); snd("ding", V3 + 2.9, 0.5, 1.5)             # khoe tranh
VA = st["tab"] - 0.0                       # thoại "thấy lá thư" (7.84s) kết thúc đúng lúc mở thư
VA = st["note"] - 7.84
n = st["note"]
VB = n + 0.3                               # thoại đọc thư (29.28s)
# mỗi mốc = giây trong file thoại B (whisper): She's out running errands 2.3 | until like 11 5.1-6.6 | pizza 8.8 | uncle 15.8 | Wow 19.7 | no one is allowed 23.4
add("op_arrow", VB + 2.3, 5.3, "270", "210"); add("op_l_out", VB + 2.3, 5.3, "30", "135"); snd("whoosh", VB + 2.3, 0.5, 1.0)
add("op_ring", VB + 5.8, 2.0, "1010", "207"); snd("sfx_pop", VB + 5.8, 0.7)
add("op_arrow_dn", VB + 8.5, 3.4, "1133", "10"); add("op_l_pizza", VB + 8.5, 3.4, "700", "40"); snd("sfx_pop", VB + 8.5, 0.7)
add("op_arrow", VB + 14.5, 4.6, "270", "335"); add("op_l_game", VB + 14.5, 4.6, "30", "430"); snd("whoosh", VB + 14.5, 0.5, 1.0)
add("ru_m_Khichle", VB + 19.5, 3.6, *M); snd("sfx_kids_yay", VB + 19.7, 0.7, 1.2)
add("op_arrow", VB + 23.4, 5.8, "270", "435"); add("op_l_rem", VB + 23.4, 5.8, "30", "540"); snd("whoosh", VB + 23.4, 0.5, 1.0)
add("op_ring2", VB + 29.8, 3.0, "610", "540"); add("op_l_love", VB + 29.8, 3.0, "30", "545"); snd("sfx_crowd_aww", VB + 29.8, 0.8, 2.8)

# --- đi tới hộp quà + nhấc lên (giây gốc: pizza 70.5, phòng khách 72, thấy hộp 75.5, nhấc 76.4)
g0 = st["gift"]
NEW = {67.9: 57.5, 70.5: 59.0, 72.0: 62.0, 72.5: 63.5, 72.6: 62.2, 73.0: 62.5, 75.5: 65.5, 75.6: 65.6, 76.4: 67.0}
def G(src): return g0 + NEW[src] - 57.5
VG = G(76.4)                               # thoại "Oh, so this is a game called Ruby Says..." (10.8s)
ov.append(["meme/clip/cat_dancing_jp.webm", "@out", round(G(72.5), 3), 4.1, "40", "H-h-30", 440, 0.6])   # mèo nhảy khi đi tới món quà
add("ru_m_Khichle", VG, 6.5, *M); add("ru_m_Cuoilon", VG + 9.5, 2.3, *M)
snd("anime_wow", VG + 0.1, 0.5, 2.0)   # chỉ giữ effect WOW từ lá thư tới hộp quà (user yêu cầu)
# lá thư nguồn mới: tâm lệch (+40,+32) px so với nguồn cũ -> dời các dấu chỉ vào thư
DX, DY = 40, 32
for o in ov:
    if o[0] in ("op_arrow", "op_arrow_dn", "op_ring", "op_ring2", "op_l_out", "op_l_game", "op_l_rem", "op_l_love", "op_l_pizza"):
        if o[0] in ("op_arrow", "op_arrow_dn", "op_ring", "op_ring2", "op_l_pizza"): o[4] = str(int(o[4]) + DX)
        o[5] = str(int(o[5]) + DY)
# chỉnh tinh: thư nghiêng nên khoanh/mũi tên lệch vài px (đo trên khung hình thật)
for o in ov:
    if o[0] == "op_ring": o[4] = str(int(o[4]) + 18)
    elif o[0] == "op_arrow_dn": o[4] = str(int(o[4]) + 12)
    elif o[0] == "op_ring2": o[4] = str(int(o[4]) - 19); o[5] = str(int(o[5]) + 10)
    elif o[0] == "op_arrow" and o[5] == str(335 + DY): o[5] = str(int(o[5]) - 15)
assert VB + 32.8 <= TOTAL + 0.01, (VB + 32.8, TOTAL)
for s in sfx: assert (ROOT / s[0]).exists(), s[0]
voice = [["voice/Come back from school.mp3", V1, 1.0], ["voice/open/bag_t1.mp3", 9.8, 1.0], ["voice/Hungry v2.mp3", V2, 1.0], ["voice/Show drawing.mp3", V3, 1.0],
         ["voice/Note seen.mp3", round(VA, 3), 1.0], ["voice/Note read.mp3", round(VB, 3), 1.0], ["voice/Gift.mp3", round(VG, 3), 1.0]]
edl = {"src": "raw video", "out": "done/Ruby_Open_v7.mp4", "intro": None, "fill": False, "tmp": "tmp_open4", "freeze_src": V,
       "vrate": "30M", "patch": "1668:1036:252:44", "badges": False, "pieces": pieces, "overlays": ov, "sfx": sfx, "voice": voice}
json.dump(edl, open(HERE / "edl_open4.json", "w", encoding="utf-8"), indent=1)
print(f"total {TOTAL:.1f}s", {k: round(v, 1) for k, v in st.items()}, "VA", round(VA, 2), "VB", round(VB, 2))
