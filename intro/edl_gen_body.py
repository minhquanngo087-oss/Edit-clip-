"""Thân bài + kết (v7): như ruby2 nhưng bỏ hook/mở đầu (đã có Ruby_Hook_30s_v2 và Ruby_Open_v6), bắt đầu từ giây gốc 87.5 (ngay sau hộp quà).
  python edl_gen_body.py && python -I body.py edl_body.json
Bản gốc ruby2: clip mới 'raw video/2026-12-05 01-36-21.mp4' -> edl_body.json (cho body.py) + ../Ruby_Body_v7_markers.md
  python edl_gen_ruby2.py && python -I body.py edl_body.json
KHÔNG tua (mọi đoạn speed 1, không badge), chỉ cắt cứng; SFX lấy từ meme/sfx/ (kho của user, KHÔNG phải kho OTA).
Dùng ov/ru_*.png, hud_ru*.png tạo bởi edl_gen_ruby.py (chạy lại file đó nếu thiếu)."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V = "2026-12-05 01-36-21.mp4"
OV = HERE / "ov"; OV.mkdir(exist_ok=True)
IMPACT = r"C:\Windows\Fonts\impact.ttf"
FPS = 30
SFX_DIR = "meme/sfx/"

# (label, a, b, fx, cảnh, thoại EN gợi ý (user lồng))
P = [
 ("h1", 470.0, 474.0, "zoom:1.5", "HOOK: bức vẽ tủ lạnh có người cao ngoằng", "Two girls and a cat. That's what the drawing said. Now somebody tall moved in."),
 ("h2", 484.0, 488.0, "", "HOOK: bóng đen / TV nhiễu", ""),
 ("h3", 673.0, 676.5, "", "HOOK: sinh vật ở cửa", ""),
 ("h4", 939.5, 941.0, "", "HOOK: jumpscare", ""),
 ("h5", 940.3, 941.8, "freeze+zoom:1.5", "HOOK: dừng hình mặt sinh vật", ""),
 ("s1", 10.0, 25.0, "", "Về nhà, hành lang tối, ba lô", "It's nine-forty. Mom's at work until eleven. All I have to do is survive until she's home."),
 ("s2", 44.0, 70.0, "", "Bức vẽ tủ lạnh (2 cô bé) + giấy nhắn của Mẹ", "Two girls, a house, a cat. Remember this drawing. Mom's note: pizza, a present, and don't open the door."),
 ("s3", 78.0, 140.0, "", "Hộp quà, đĩa, TV bật, Ruby giải luật", "A box with no return address. Obviously, I open the box. Ruby is way too happy. I do not trust her."),
 ("s4", 148.0, 200.0, "", "Vòng đầu: nhảy theo lệnh, 'Oops, I didn't say Ruby says'", "She didn't say it. I jumped anyway. My system lasted nine seconds."),
 ("s5", 238.0, 270.0, "", "Lệnh: chạm bức tranh cầu vồng", "Ruby says touch the painting. Fine. Touching the painting."),
 ("s7", 462.0, 482.0, "", "TWIST 1: bức vẽ thêm người cao ngoằng", "Hold on. Two people. Now three. And the new guy is very tall. I'm calling him Stretch."),
 ("s8", 484.0, 494.0, "", "Bóng người đứng cuối hành lang / TV nhiễu", ""),
 ("s9", 536.0, 560.0, "", "Ruby: 'We have a visitor!'", "A visitor. Mom said no strangers. I'm going with no."),
 ("s10", 600.0, 640.0, "", "Vòng chơi căng dần", ""),
 ("s11", 638.0, 695.0, "", "TWIST 2: Mẹ gọi, mất điện, sinh vật ở cửa", "Mom? Mom, I can't hear you. Okay. Lights. They were right here."),
 ("s12", 736.0, 830.0, "", "Trốn dưới bàn bếp, sinh vật đi quanh", "Under the table. Do not breathe. Do not look at him."),
 ("s13a", 880.0, 940.5, "", "Các dấu X, nhảy sai, jumpscare", "Strike one. Strike two. Strike... oh no."),
 ("s13b", 940.5, 946.0, "bw", "THUA: YOU DIED (đen trắng)", "And that's the system. Stretch found me. Of course he did."),
 ("s14", 1000.0, 1036.0, "", "Chơi lại, vòng nhanh", "Round two. I'm not losing to a living room game twice."),
 ("s16", 1215.0, 1250.0, "", "'5 in a row! One X taken away'", "Five in a row. One X gone. Maybe I can do this."),
 ("s17", 1290.0, 1320.0, "", "Vòng cuối trước scavenger hunt", ""),
 ("s18", 1320.0, 1400.0, "", "Scavenger hunt: đi nhặt 4 cây nến", "Four candles. Birthday party or camping trip?"),
 ("s19", 1400.0, 1424.0, "", "Nến xong, tắt đèn, Mẹ về", "Mom's home. Mom? I'm right here."),
 ("s20", 1432.0, 1446.3, "", "KẾT: cliffhanger + kêu comment/like/subscribe, không chào tạm biệt (barem OTA)", "If Mom's home, then who else is in the house? ... (8.6s) Tell me in the comments who is in the house. Like and subscribe, because it gets worse. (không chào tạm biệt)"),
]
DROP = ("h1","h2","h3","h4","h5","s1","s2")
P = [p for p in P if p[0] not in DROP]
P = [(l, 87.5 if l == "s3" else a, b, fx, n, d) for l, a, b, fx, n, d in P]
PANIC = {"s3": 1, "s4": 2, "s5": 3, "s7": 5, "s9": 6, "s11": 8, "s12": 9, "s13b": 10, "s14": 6, "s16": 7, "s18": 5, "s19": 8, "s20": 11}
# sticker Masha: (nhãn đoạn, biểu cảm, giây gốc, dài)
MASHA = [("s1", "Lo lang", 12, 3), ("s2", "Hoai nghi", 60, 3), ("s3", "Men mo", 90, 3), ("s3", "Hoai nghi", 118, 3),
         ("s4", "Tuc gian", 164, 3), ("s5", "Kho tin", 258, 3), ("s7", "Hot hoang", 468, 3), ("s8", "So hai", 485, 3),
         ("s9", "So hai", 538, 3), ("s11", "Hot hoang", 674, 3), ("s12", "Cang thang", 745, 3), ("s13a", "Cang thang", 925, 3),
         ("s13b", "Buon", 941, 4), ("s14", "Chan nan", 1005, 3), ("s16", "Cuoi guong", 1235, 3), ("s17", "Khich le", 1292, 3),
         ("s18", "Kho tin", 1324, 3), ("s19", "Ngac nhien", 1404, 3), ("s20", "Hot hoang", 1437, 3)]
MASHA = [m for m in MASHA if m[0] not in DROP]
# SFX: (nhãn đoạn, offset giây trong đoạn, file, volume, max dài?)
SFX = [("h1", 0.3, "sfx_suspense_sting", 0.8, None), ("h2", 0.0, "sfx_glitch_transition", 0.6, 2.0),
       ("h3", 0.2, "sfx_horror_sting", 0.7, 2.5), ("h4", 0.0, "sfx_jumpscare_scream", 0.5, 1.6),
       ("h5", 0.0, "sfx_dramatic_boom", 0.6, 2.5), ("s1", 0.0, "sfx_transition_whoosh", 0.5, None),
       ("s2", 4.0, "ding", 0.6, 1.5), ("s3", 4.0, "sfx_suspicious", 0.5, 3.0),
       ("s4", 15.5, "sfx_wrong_buzzer", 0.7, 1.1), ("s7", 4.9, "record_scratch", 0.7, None),
       ("s7", 5.5, "dun_dun_dunn", 0.6, 3.0), ("s8", 0.5, "sfx_glitch_transition", 0.5, 2.0),
       ("s9", 0.0, "sfx_suspense_sting", 0.7, None), ("s11", 35.0, "sfx_horror_sting", 0.7, 2.5),
       ("s12", 2.0, "sfx_heartbeat", 0.35, 2.7), ("s12", 5.0, "sfx_heartbeat", 0.35, 2.7), ("s12", 8.0, "sfx_heartbeat", 0.35, 2.7),
       ("s13a", 57.5, "sfx_wrong_buzzer", 0.7, 1.1), ("s13a", 59.5, "sfx_jumpscare_scream", 0.6, 2.0),
       ("s13b", 3.5, "sad_trombone", 0.7, 2.0), ("s16", 19.5, "sfx_victory", 0.6, 1.3),
       ("s18", 42.0, "ding", 0.5, 1.0), ("s18", 52.0, "ding", 0.5, 1.0), ("s18", 62.0, "ding", 0.5, 1.0), ("s18", 79.0, "ding", 0.5, 1.0),
       ("s19", 1.0, "sfx_heartbeat", 0.4, 2.7), ("s20", 0.0, "sfx_riser", 0.5, 8.0), ("s20", 8.0, "dun_dun_dunn", 0.7, 2.5), ("s20", 6.6, "sfx_pop", 0.7, None)]


SFX = [x for x in SFX if x[0] not in DROP]


def font(size): return ImageFont.truetype(IMPACT, size)


def big_png(name, text, size=110, fill=(255, 221, 0), W=1700):
    H = int(size * 1.5)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(text, font=font(size))
    d.text(((W - w) / 2, (H - size) / 2 - 8), text, font=font(size), fill=fill, stroke_width=9, stroke_fill=(0, 0, 0))
    im.save(OV / f"{name}.png")


big_png("ru_t1", "RUBY SAYS"); big_png("ru_t2", "IT KNOWS"); big_png("ru_t3", "MY HOUSE")
big_png("ru_goal", "GOAL: SURVIVE UNTIL 11 PM", 96)
big_png("ru_who", "WHO DREW THAT?!", 120, (255, 255, 255)); big_png("ru_hide", "HIDE!", 140, (255, 80, 80))
big_png("ru_sub", "LIKE, COMMENT & SUBSCRIBE!", 96, (255, 80, 80))
big_png("ru_end1", "11 PM. MOM IS HOME...", 100); big_png("ru_end2", "BUT WHO ELSE IS?", 120, (255, 80, 80))
for i in range(1, 5): big_png(f"ru_c{i}", f"CANDLE {i}/4", 100)
for f in {s[2] for s in SFX}:
    assert (ROOT / SFX_DIR / f"{f}.mp3").exists(), f

pieces, mark, t = [], [], 0.0
for lab, a, b, fx, note, dub in P:
    d = round((b - a) * FPS) / FPS
    pieces.append([V, a, b, 1] + ([fx] if fx else []))
    mark.append((lab, t, d, a, b, note, dub)); t += d
TOTAL = t
start = {m[0]: m[1] for m in mark}; dur = {m[0]: m[2] for m in mark}; src = {m[0]: m[3] for m in mark}

ov = []
def add(name, t0, d, x="(W-w)/2", y="60"): ov.append([name, "@out", round(t0, 3), d, x, y])
add("ru_who", start["s7"] + 5.0, 3.5, y="800")
add("ru_hide", start["s12"] + 2.0, 3.0, y="150")
add("ru_end1", start["s19"] + 1.0, 5.0, y="150"); add("ru_end2", start["s20"] + 3.0, 5.0, y="150")
add("ru_sub", start["s20"] + 6.6, 7.6, y="150")
add("ru_m_Khichle", start["s20"] + 7.0, 3.0, "W-w-25", "H-h-15")
for i, ts in enumerate((1362, 1372, 1382, 1399), 1):   # ước lượng theo lúc đặt nến lên thảm
    add(f"ru_c{i}", start["s18"] + ts - 1320, 3.0, y="150")
for lab, ex, ts, d in MASHA:
    nm = "ru_m_" + ex.replace(" ", "")
    if not (OV / f"{nm}.png").exists():
        im = Image.open(ROOT / "masha" / f"Masha_{ex}.png").convert("RGBA"); im = im.crop(im.getbbox())
        im.resize((round(im.width * 460 / im.height), 460), Image.LANCZOS).save(OV / f"{nm}.png")
    assert src[lab] <= ts <= src[lab] + dur[lab], (lab, ts)
    add(nm, start[lab] + ts - src[lab], d, "W-w-25", "H-h-15")
lv = sorted((start[k], v) for k, v in PANIC.items())
for i, (t0, v) in enumerate(lv):
    t1 = lv[i + 1][0] if i + 1 < len(lv) else TOTAL
    ov.append([f"hud_ru{v}", "@out", round(t0, 3), round(t1 - t0, 3), "W-w-30", "30"])

sfx = []
for lab, off, f, vol, mx in SFX:
    sfx.append([SFX_DIR + f + ".mp3", "@out", round(start[lab] + off, 3), vol] + ([mx] if mx else []))


# --- voice Masha (voice/body, tạo trên dashboard): (đoạn, take, nhãn cảnh, giây trong cảnh)
VOICE_PICK = [(16, 1, "s3", 4.0), (17, 1, "s4", 16.0), (18, 2, "s5", 4.0), (19, 1, "s7", 6.6), (20, 1, "s7", 13.8),
              (21, 3, "s9", 4.0), (22, 1, "s11", 36.5), (23, 1, "s12", 3.0), (24, 2, "s13a", 50.0), (25, 1, "s13b", 0.2),
              (26, 3, "s14", 0.5), (27, 1, "s16", 20.5), (28, 2, "s18", 3.0), (29, 2, "s19", 2.0), (30, 3, "s20", 0.6), (31, 2, "s20", 6.4)]
voice = []
for n, k, lab, off in VOICE_PICK:
    p = f"voice/body/s{n}_t{k}.mp3"; assert (ROOT / p).exists(), p
    voice.append([p, round(start[lab] + off, 3), 1.0])
edl = {"src": "raw video", "out": "done/Ruby_Body_v7.mp4", "intro": None, "fill": True, "tmp": "tmp_ruby_body",
       "freeze_src": V, "vrate": "30M", "patch": "1570:1018:250:46", "badges": False, "pieces": pieces, "overlays": ov, "sfx": sfx, "voice": voice}
json.dump(edl, open(HERE / "edl_body.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def tc(s): return f"{int(s // 60)}:{s % 60:04.1f}"
sfx_by = {}
for lab, off, f, vol, mx in SFX: sfx_by.setdefault(lab, []).append(f"{f} @+{off:g}s")
lines = ["# Markers thân bài + kết v7 (không tua, có SFX)", "",
 f"File: `done/Ruby_Body_v7.mp4` · dài {tc(TOTAL)} · 1080p30 · chỉ cắt cứng (không tua) · có SFX · **chưa có voice**.",
 "Cột *Giây gốc* = thời điểm trong `raw video/2026-12-05 01-36-21.mp4`.",
 "**Lưu ý:** SFX lấy từ `meme/sfx/` (kho tự tải của bạn), **không phải kho OTA**. Trước khi nộp OTA nên thay bằng SFX từ kho OTA (cùng vị trí). Giờ đặt SFX/đếm nến là ước lượng, nghe xem rồi chỉnh.", "",
 "| Mốc video | Giây gốc | Cảnh | Thoại EN gợi ý (bạn lồng) | SFX đã chèn |", "|---|---|---|---|---|"]
for lab, t0, d, a, b, note, dub in mark:
    lines.append(f"| {tc(t0)} | {a:.0f}–{b:.0f} | {note} | {dub} | {', '.join(sfx_by.get(lab, []))} |")
(ROOT / "Ruby_Body_v7_markers.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"total {TOTAL:.1f}s = {tc(TOTAL)}, {len(pieces)} pieces, {len(ov)} overlays, {len(sfx)} sfx")
