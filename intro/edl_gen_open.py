"""Đoạn mở đầu làm lại: bức vẽ tủ lạnh (khoe) -> lá thư của Mẹ (mũi tên + khoanh 11h + Masha hào hứng).
  python edl_gen_open.py && python -I body.py edl_open.json   -> done/Ruby_Open_v3.mp4"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V = "2026-12-05 01-36-21.mp4"
OV = HERE / "ov"
IMPACT = r"C:\Windows\Fonts\impact.ttf"
FPS = 30
ZK = 1.8   # zoom vào lá thư: crop tâm (960,540), gốc (427,240), nhân 1.8

# (nhãn, a, b, fx)
P = [("walk", 10.0, 46.0, ""), ("draw", 46.0, 56.0, ""), ("tab", 59.0, 61.8, ""),
     ("note", 61.8, 66.5, f"zoom:{ZK}"), ("notef", 66.0, 73.0, f"freeze+zoom:{ZK}")]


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


arrow("op_arrow"); ring("op_ring", 104, 66); ring("op_ring2", 230, 70)
a = Image.open(OV / "op_arrow.png").resize((200, 90)).rotate(-90, expand=True); a.save(OV / "op_arrow_dn.png")   # mũi tên chỉ xuống
label("op_l_draw", "I DREW THIS! MOM LOVED IT!", 80)
label("op_l_pizza", "LUCKY! PIZZA!", 56); label("op_l_love", "I LOVE MOM!", 70, (255, 130, 190))
label("op_l_out", "MOM'S OUT UNTIL 11", 52); label("op_l_game", "UNCLE SENT A GAME!", 52, (255, 255, 255))
for ex in ("Cuoi lon", "Khich le", "Met nhoc", "Chong mat", "Cuoi guong"):
    nm = "ru_m_" + ex.replace(" ", "")
    if not (OV / f"{nm}.png").exists():
        im = Image.open(ROOT / "masha" / f"Masha_{ex}.png").convert("RGBA"); im = im.crop(im.getbbox())
        im.resize((round(im.width * 460 / im.height), 460), Image.LANCZOS).save(OV / f"{nm}.png")

pieces, st, t = [], {}, 0.0
for lab, a, b, fx in P:
    pieces.append([V, a, b, 1] + ([fx] if fx else [])); st[lab] = t; t += round((b - a) * FPS) / FPS
TOTAL = t
ov = []
def add(name, t0, d, x="(W-w)/2", y="60"): ov.append([name, "@out", round(t0, 3), d, x, y])
add("hud_ru0", 0.0, TOTAL, "W-w-30", "30")
V3 = 33.0   # thoại khoe bức vẽ (12.6s) bắt đầu ở 0:33
add("ru_m_Cuoilon", V3 + 5.7, 4.2, "W-w-25", "H-h-15")   # "hehe... it's low-key fire" -> cười
n = st["note"]
V1, V2 = 0.4, 18.3   # thoại 1 từ đầu clip (vừa bước vào nhà); thoại 2 lúc bước ra khỏi phòng (giây gốc ~28.3)
add("ru_m_Metnhoc", V1 + 0.1, 5.1, "W-w-25", "H-h-15")
add("ru_m_Cuoilon", V1 + 5.3, 2.6, "W-w-25", "H-h-15")   # "still gonna play... hehe" -> vui nhộn                  # mệt nhọc suốt câu "come back from school"
add("ru_m_Chongmat", V2 + 0.2, 4.8, "W-w-25", "H-h-15")                 # "I need food, right now" -> choáng váng
add("ru_m_Cuoiguong", V2 + 5.4, 3.3, "W-w-25", "H-h-15")                # "Mom, Mom" -> cười gượng
add("op_arrow", n + 0.8, 2.3, "270", "210"); add("op_l_out", n + 0.8, 2.3, "30", "135"); add("op_ring", n + 1.4, 1.7, "1010", "207")
add("op_arrow_dn", n + 3.1, 2.0, "1133", "10"); add("op_l_pizza", n + 3.1, 2.0, "700", "40")
add("op_arrow", n + 5.3, 2.8, "270", "335"); add("op_l_game", n + 5.3, 2.8, "30", "430")
add("ru_m_Khichle", n + 5.5, 3.2, "W-w-25", "H-h-15")
add("op_ring2", n + 8.2, 2.8, "610", "540"); add("op_arrow", n + 8.2, 2.8, "270", "527"); add("op_l_love", n + 8.2, 2.8, "30", "625")
S = "meme/sfx/"
sfx = [[S + "ding.mp3", "@out", round(V3 + 2.9, 3), 0.5, 1.5],
       [S + "whoosh.mp3", "@out", round(n + 0.8, 3), 0.5], [S + "sfx_pop.mp3", "@out", round(n + 1.4, 3), 0.7],
       [S + "sfx_pop.mp3", "@out", round(n + 3.1, 3), 0.7], [S + "whoosh.mp3", "@out", round(n + 5.3, 3), 0.5],
       [S + "sfx_kids_yay.mp3", "@out", round(n + 5.5, 3), 0.7, 3.0], [S + "sfx_crowd_aww.mp3", "@out", round(n + 8.2, 3), 0.8, 2.8]]
for s in sfx: assert (ROOT / s[0]).exists(), s[0]
edl = {"src": "raw video", "out": "done/Ruby_Open_v4.mp4", "intro": None, "fill": True, "tmp": "tmp_open", "freeze_src": V,
       "vrate": "30M", "patch": "1570:1018:250:46", "badges": False, "pieces": pieces, "overlays": ov, "sfx": sfx,
       "voice": [["voice/Come back from school.mp3", V1, 1.0], ["voice/Hungry v2.mp3", V2, 1.0], ["voice/Show drawing.mp3", V3, 1.0]]}
json.dump(edl, open(HERE / "edl_open.json", "w", encoding="utf-8"), indent=1)
print(f"total {TOTAL:.1f}s", {k: round(v, 1) for k, v in st.items()})
