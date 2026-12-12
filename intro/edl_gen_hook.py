"""Hook 30 giây (không tua): câu hỏi -> quái vật -> jumpscare -> câu hỏi bỏ ngỏ.
  python edl_gen_hook.py && python -I body.py edl_hook.json   -> done/Ruby_Hook_30s.mp4 + ../Ruby_Hook_30s_markers.md"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V = "2026-12-05 01-36-21.mp4"
OV = HERE / "ov"
IMPACT = r"C:\Windows\Fonts\impact.ttf"
FPS = 30

# (nhãn, a, b, fx, cảnh, thoại EN gợi ý (bạn lồng))
P = [("q", 470.0, 473.0, "zoom:1.5", "CÂU HỎI 1: bức vẽ có người cao ngoằng", "Two girls and a cat. So who is the tall one?"),
     ("sh", 484.0, 487.0, "", "Bóng đen + TV nhiễu", ""),
     ("tb", 773.5, 777.5, "", "Trốn dưới bàn, quái vật đi ngang (tay dài)", "Do not breathe. He's right there."),
     ("dr", 673.0, 677.0, "", "Quái vật đứng ở cửa", ""),
     ("tb2", 794.5, 797.5, "", "Quái vật quay lại", "He knows I'm here."),
     ("js", 936.5, 941.0, "", "Dấu X thứ 3 -> JUMPSCARE (mặt sọ người)", "Strike three..."),
     ("dd", 941.5, 945.5, "bw", "YOU DIED (đen trắng)", ""),
     ("end", 120.0, 124.5, "", "Ruby cười trên TV, câu hỏi bỏ ngỏ", "Mom's home at eleven. Can I make it?")]
PANIC = {"q": 4, "tb": 8, "js": 10, "end": 11}
MASHA = [("q", "Hot hoang", 0.6, 2.4), ("dr", "So hai", 0.5, 3.0), ("js", "Hot hoang", 0.2, 2.5), ("dd", "Buon", 0.3, 3.5), ("end", "Lo lang", 0.3, 4.0)]
# (nhãn, giây trong đoạn, file, volume, max dài)
SFX = [("q", 0.0, "sfx_riser", .35, 8.0), ("q", 0.2, "sfx_suspense_sting", .8, None), ("sh", 0.0, "sfx_glitch_transition", .6, 2.0),
       ("tb", 0.1, "sfx_heartbeat", .5, 2.7), ("tb", 2.8, "sfx_heartbeat", .5, 1.2), ("dr", 0.2, "sfx_horror_sting", .7, 2.5),
       ("tb2", 0.0, "sfx_suspense_sting", .6, None), ("tb2", 0.1, "vine_boom", .5, None),
       ("js", 1.8, "sfx_wrong_buzzer", .6, 1.1), ("js", 3.0, "sfx_jumpscare_scream", .7, 2.5), ("js", 3.0, "sfx_dramatic_boom", .5, 2.5),
       ("dd", 0.3, "sfx_flatline", .4, 3.0), ("end", 0.0, "record_scratch", .7, None), ("end", 0.6, "sfx_tick_tock", .4, 3.9)]


def label(name, text, size, fill=(255, 221, 0), W=1700):
    f = ImageFont.truetype(IMPACT, size); H = int(size * 1.5)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, (H - size) / 2 - 6), text, font=f, fill=fill, stroke_width=9, stroke_fill=(0, 0, 0))
    im.crop((int((W - w) / 2) - 14, 0, int((W + w) / 2) + 14, H)).save(OV / f"{name}.png")


label("hk_q2", "CAN I SURVIVE UNTIL 11 PM?", 100, (255, 80, 80))
label("hk_q1", "WHO IS THE THIRD ONE?!", 100, (255, 255, 255))
for ex in {m[1] for m in MASHA}:
    nm = "ru_m_" + ex.replace(" ", "")
    if not (OV / f"{nm}.png").exists():
        im = Image.open(ROOT / "masha" / f"Masha_{ex}.png").convert("RGBA"); im = im.crop(im.getbbox())
        im.resize((round(im.width * 460 / im.height), 460), Image.LANCZOS).save(OV / f"{nm}.png")

pieces, st, dur, t = [], {}, {}, 0.0
for lab, a, b, fx, *_ in P:
    pieces.append([V, a, b, 1] + ([fx] if fx else []))
    st[lab] = t; dur[lab] = round((b - a) * FPS) / FPS; t += dur[lab]
TOTAL = t
ov, sfx = [], []
def add(name, t0, d, x="(W-w)/2", y="60"): ov.append([name, "@out", round(t0, 3), d, x, y])
add("hk_q1", st["q"] + 0.3, 2.6, y="800")
add("hk_q2", st["end"] + 0.4, dur["end"] - 0.4, y="150")
for lab, lvl in PANIC.items(): pass
lv = sorted((st[k], v) for k, v in PANIC.items())
for i, (t0, v) in enumerate(lv):
    t1 = lv[i + 1][0] if i + 1 < len(lv) else TOTAL
    add(f"hud_ru{v}", t0, t1 - t0, "W-w-30", "30")
for lab, ex, off, d in MASHA: add("ru_m_" + ex.replace(" ", ""), st[lab] + off, d, "W-w-25", "H-h-15")
for lab, off, f, vol, mx in SFX:
    p = f"meme/sfx/{f}.mp3"; assert (ROOT / p).exists(), p
    sfx.append([p, "@out", round(st[lab] + off, 3), vol] + ([mx] if mx else []))
edl = {"src": "raw video", "out": "done/Ruby_Hook_30s.mp4", "intro": None, "fill": True, "tmp": "tmp_hook", "freeze_src": V,
       "vrate": "30M", "patch": "1570:1018:250:46", "badges": False, "pieces": pieces, "overlays": ov, "sfx": sfx}
json.dump(edl, open(HERE / "edl_hook.json", "w", encoding="utf-8"), indent=1)


def tc(s): return f"{int(s // 60)}:{s % 60:04.1f}"
lines = ["# Hook 30 giây: Ruby Says", "", f"File `done/Ruby_Hook_30s.mp4`, dài {tc(TOTAL)}, không tua, có SFX (từ `meme/sfx/`, chưa phải kho OTA), chưa có voice.", "",
         "| Mốc | Giây gốc | Cảnh | Thoại EN gợi ý (bạn lồng) |", "|---|---|---|---|"]
for lab, a, b, fx, note, dub in P: lines.append(f"| {tc(st[lab])} | {a:g}–{b:g} | {note} | {dub} |")
(ROOT / "Ruby_Hook_30s_markers.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"total {TOTAL:.1f}s", {k: round(v, 1) for k, v in st.items()})
