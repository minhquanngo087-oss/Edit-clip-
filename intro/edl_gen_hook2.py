"""Hook 30s v2 theo kịch bản user (4 cảnh): quái vật -> hoảng loạn -> câu hỏi bí ẩn -> open loop. Hiệu ứng: rung, mờ nhịp, hạt nhiễu, zoom nhanh.
  python edl_gen_hook2.py && python -I body.py edl_hook2.json   -> done/Ruby_Hook_30s_v2.mp4 + ../Ruby_Hook_30s_v2_markers.md"""
import json
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V = "2026-12-05 01-36-21.mp4"
OV = HERE / "ov"
IMPACT = r"C:\Windows\Fonts\impact.ttf"
FPS = 30

# (nhãn, a, b, fx, cảnh, thoại theo kịch bản user)
P = [("s1a", 669.6, 674.7, "dread+shake:10", "CẢNH 1: đi trong hành lang tối, đèn chớp", "Á Á Á! KHOAN ĐÃ! CON GÌ ĐANG ĐỨNG Ở ĐÓ VẬY?!"),
     ("s1b", 674.7, 676.6, "pushin:1.2+shake:20", "Quái vật hiện ra, zoom nhanh vào mặt", ""),
     ("s2a", 679.0, 682.6, "shake:35+dread", "CẢNH 2: bỏ chạy trong bóng tối (rung mạnh)", "KHÔNG! KHÔNG! ĐỪNG LẠI GẦN ĐÂY! TUI CHỈ ĐANG CHƠI GAME THÔI MÀ!"),
     ("s2b", 774.5, 776.5, "shake:18", "Quái vật tới sát (tay dài dưới bàn)", ""),
     ("s3a", 685.3, 690.7, "dread", "CẢNH 3: Ruby cười trên TV (mờ nhịp)", "MÀ KHOAN... TẠI SAO RUBY LẠI BIẾT TUI ĐANG Ở ĐÂU?!"),
     ("s3b", 794.0, 798.0, "dread+shake:12", "Quay lại quái vật", "VÀ CON QUÁI VẬT ĐÓ RỐT CUỘC LÀ AI?!"),
     ("s4a1", 935.8, 938.8, "dread", "CẢNH 4: dấu X, căng thẳng", "TRỜI ƠI! NÓ ĐANG ĐUỔI THEO TUI!"),
     ("s4a2", 938.8, 941.3, "shake:38", "Quái vật lao tới, camera rung", ""),
     ("s4b", 941.3, 943.8, "", "Màn hình cắt đen, câu hỏi bỏ ngỏ", "LIỆU TUI CÓ THỂ SỐNG SÓT TRONG TRÒ CHƠI KỲ QUÁI NÀY KHÔNG?!")]
PANIC = {"s1a": 6, "s2a": 9, "s3a": 8, "s4a1": 10, "s4a2": 11}
MASHA = [("s1a", "Lo lang", 1.5, 3.0), ("s1b", "So hai", 0.1, 1.8), ("s2a", "Hot hoang", 0.3, 3.2), ("s2b", "So hai", 0.0, 2.0),
         ("s3a", "Hoai nghi", 0.5, 4.6), ("s3b", "Cang thang", 0.5, 3.3), ("s4a1", "So hai", 0.3, 2.5), ("s4a2", "Hot hoang", 0.5, 2.0),
         ("s4b", "Buon", 0.2, 2.3)]
# (nhãn, giây trong đoạn, file, volume, max dài)
SFX = [("s1a", 0.0, "sfx_riser", .35, 8.0), ("s1a", 0.5, "sfx_heartbeat", .5, 2.7), ("s1a", 3.2, "sfx_heartbeat", .5, 1.9),
       ("s1b", 0.1, "sfx_horror_sting", .8, 2.5), ("s1b", 0.1, "vine_boom", .6, None), ("s1b", 0.2, "sfx_jumpscare_scream", .4, 1.2),
       ("s2a", 0.0, "sfx_fast_swoosh", .5, None), ("s2a", 0.2, "sfx_heartbeat", .6, 2.7), ("s2a", 1.5, "sfx_heartbeat", .6, 2.1),
       ("s2b", 0.0, "sfx_glitch_transition", .6, 2.0), ("s2b", 0.2, "sfx_suspense_sting", .6, None),
       ("s3a", 0.0, "sfx_suspicious", .25, 1.2), ("s3a", 5.0, "sfx_glitch_transition", .5, 0.4),
       ("s3b", 0.0, "sfx_suspense_sting", .7, None), ("s3b", 0.3, "sfx_dramatic_boom", .5, 2.5), ("s3b", 1.0, "sfx_heartbeat", .5, 2.7),
       ("s4a1", 0.0, "sfx_riser_metallic", .4, 3.0), ("s4a1", 0.2, "sfx_heartbeat", .6, 2.7), ("s4a1", 1.7, "sfx_wrong_buzzer", .6, 1.1),
       ("s4a2", 0.7, "sfx_jumpscare_scream", .8, 2.5), ("s4a2", 0.7, "sfx_dramatic_boom", .6, 2.5), ("s4a2", 0.7, "sfx_bass_impact", .6, 2.0),
       ("s3a", 0.4, "record_scratch", .5, 1.2), ("s3b", 0.4, "dun_dun_dunn", .5, 2.5), ("s2a", 0.8, "sfx_crowd_gasp", .4, 1.5),
       ("s4a1", 0.9, "sfx_crowd_gasp", .4, 1.5), ("s4b", 0.2, "sfx_flatline", .35, 2.3), ("s4b", 0.5, "sfx_tick_tock", .3, 2.0)]
# (tên png, nhãn, giây trong đoạn, dài, y)
TEXT = [("hk2_what", "s1a", 3.0, 2.1, "800"), ("hk2_run", "s2a", 0.3, 2.0, "150"), ("hk2_ruby", "s3a", 0.2, 5.0, "150"),
        ("hk2_who", "s3b", 0.2, 3.6, "150"), ("hk2_surv", "s4b", 0.0, 2.5, "480")]


def label(name, text, size, fill=(255, 255, 255), W=1800):
    f = ImageFont.truetype(IMPACT, size); H = int(size * 1.5)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, (H - size) / 2 - 6), text, font=f, fill=fill, stroke_width=9, stroke_fill=(0, 0, 0))
    im.crop((int((W - w) / 2) - 14, 0, int((W + w) / 2) + 14, H)).save(OV / f"{name}.png")


label("hk2_what", "WHAT IS THAT?!", 100); label("hk2_run", "RUN!", 150, (255, 70, 70))
label("hk2_ruby", "WHY DOES RUBY KNOW WHERE I AM?!", 84, (255, 221, 0)); label("hk2_who", "WHO IS THAT THING?!", 100, (255, 70, 70))
label("hk2_surv", "CAN I SURVIVE THIS GAME?", 110, (255, 70, 70))
Image.new("RGBA", (1920, 1080), (200, 0, 0, 110)).save(OV / "tl_red.png")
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
lv = sorted((st[k], v) for k, v in PANIC.items())
add("hud_ru4", 0.0, lv[0][0] + 0.001, "W-w-30", "30") if lv[0][0] > 0 else None
for i, (t0, v) in enumerate(lv):
    add(f"hud_ru{v}", t0, (lv[i + 1][0] if i + 1 < len(lv) else TOTAL) - t0, "W-w-30", "30")
for nm, lab, off, d, y in TEXT: add(nm, st[lab] + off, d, y=y)
add("tl_red", st["s1b"] + 0.1, 0.5, "0", "0"); add("tl_red", st["s4a2"] + 0.7, 0.6, "0", "0")
for lab, ex, off, d in MASHA: add("ru_m_" + ex.replace(" ", ""), st[lab] + off, d, "W-w-25", "H-h-15")
MEME = [("s1b", 0.1, "cat_screaming", 1.9), ("s2a", 0.4, "dog_scared", 2.6), ("s4b", 0.3, "dog_sad_black", 2.2)]
for lab, off, f, d in MEME:
    pth = f"meme/clip/{f}.webm"; assert (ROOT / pth).exists(), pth
    ov.append([pth, "@out", round(st[lab] + off, 3), d, "40", "H-h-30", 380, 0.4])
VOICE = [["voice/hook/s12_t1.mp3", 0.8, 1.0], ["voice/hook/s13_t2.mp3", 7.2, 1.0], ["voice/hook/s14_t1.mp3", 12.8, 1.0], ["voice/hook/s15_t1.mp3", 22.1, 1.0]]
for lab, off, f, vol, mx in SFX:
    p = f"meme/sfx/{f}.mp3"; assert (ROOT / p).exists(), p
    sfx.append([p, "@out", round(st[lab] + off, 3), vol] + ([mx] if mx else []))
edl = {"src": "raw video", "out": "done/Ruby_Hook_30s_v2.mp4", "intro": None, "fill": True, "tmp": "tmp_hook2", "freeze_src": V,
       "vrate": "30M", "patch": "1570:1018:250:46", "badges": False, "pieces": pieces, "overlays": ov, "sfx": sfx, "voice": VOICE, "mute": [[12.6, 18.0], [22.8, 24.8]]}
json.dump(edl, open(HERE / "edl_hook2.json", "w", encoding="utf-8"), indent=1)


def tc(s): return f"{int(s // 60)}:{s % 60:04.1f}"
lines = ["# Hook 30 giây v2 (theo kịch bản của bạn)", "",
         f"File `done/Ruby_Hook_30s_v2.mp4`, dài {tc(TOTAL)}, không tua. Hiệu ứng: rung, mờ nhịp, hạt nhiễu, zoom nhanh, chớp đỏ. SFX từ `meme/sfx/` (chưa phải kho OTA). Có voice Masha (voice/hook/), meme phù hợp từng cảnh.", "",
         "| Mốc | Giây gốc | Cảnh | Thoại (kịch bản của bạn) |", "|---|---|---|---|"]
for lab, a, b, fx, note, dub in P: lines.append(f"| {tc(st[lab])} | {a:g}–{b:g} | {note} | {dub} |")
(ROOT / "Ruby_Hook_30s_v2_markers.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"total {TOTAL:.1f}s", {k: round(v, 1) for k, v in st.items()})
