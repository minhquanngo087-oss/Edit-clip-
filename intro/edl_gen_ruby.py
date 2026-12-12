"""Tạo edl_ruby.json (cho body.py) + ov/ru_*.png + ../Ruby_Says_12min_markers.md từ footage 'raw video/2026-12-04 23-24-07.mp4'.
  python -I edl_gen_ruby.py && python -I body.py edl_ruby.json
Chỉ dùng đoạn từ lúc vào nhà lần cuối (giây 403) đến hết; không có meme/nhạc/giọng (user tự chèn theo file markers)."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V = "2026-12-04 23-24-07.mp4"
OV = HERE / "ov"; OV.mkdir(exist_ok=True)
IMPACT, ARIAL = r"C:\Windows\Fonts\impact.ttf", r"C:\Windows\Fonts\arialbd.ttf"
FPS = 30

# (label, a, b, speed, fx, note, dub EN (user tự lồng), meme/SFX gợi ý, music gợi ý)
P = [
 ("h1", 865.5, 869.0, 1, "zoom:1.5", "HOOK: bức vẽ tủ lạnh có thêm người cao ngoằng", "That drawing had two people. Now there are three. Somebody tall just moved in.", "SFX: sting/boom lúc hiện hình", "Nhạc huyền bí, căng"),
 ("h2", 957.0, 960.5, 1, "", "HOOK: sinh vật đi vào hành lang", "", "SFX: tiếng tim đập", ""),
 ("h3", 1054.6, 1058.0, 1, "", "HOOK: sinh vật ở cửa phòng ngủ", "", "SFX: horror sting", ""),
 ("h4", 1156.4, 1160.4, 1, "zoom:1.25", "HOOK: sinh vật dưới gầm bàn", "", "SFX: dun dun", ""),
 ("h5", 1172.0, 1173.5, 1, "freeze+zoom:1.5", "HOOK: dừng hình sinh vật", "", "Meme: mèo/thú sốc (kho OTA)", ""),
 ("s1", 403.0, 409.0, 1, "zoom:1.6", "Chữ mở màn: 9:40pm, vừa về nhà", "It's nine-forty. Mom's at work until eleven. I just have to survive until she's home.", "", "Nhạc nhẹ, hơi tối"),
 ("s2", 409.0, 458.0, 2, "", "Đi qua nhà (tua 2x)", "", "SFX: footsteps vui nhẹ", ""),
 ("s3a", 458.0, 462.0, 1, "", "Tới tủ lạnh", "", "", ""),
 ("s3b", 462.0, 467.0, 1, "zoom:1.6", "Bức vẽ gốc: 2 cô bé (để so với bức vẽ bị đổi)", "Two girls, a house, a cat. Remember this drawing.", "SFX: ding nhấn", ""),
 ("s5", 468.0, 486.0, 1, "", "Đọc giấy của Mẹ: về khoảng 11 giờ", "Pizza on the counter, a present from my uncle, and do not open the door for strangers. Mom, you forgot to mention the haunted part.", "", ""),
 ("s6", 486.0, 503.0, 2, "", "Đi tới phòng ngủ (tua 2x)", "", "", ""),
 ("s7", 503.0, 528.0, 1, "", "Hộp game Ruby Says + đĩa + TV", "A box with no return address. Obviously, I choose the box.", "Meme: mèo nghi ngờ", "Nhạc vui, tò mò"),
 ("s8", 528.0, 546.0, 1, "", "TV bật, Ruby xuất hiện", "Ruby. She is way too happy. I do not trust her.", "SFX: suspicious", ""),
 ("s9", 546.0, 574.0, 1.5, "", "Ruby giải luật", "Only move when she says 'Ruby says.' Easy. I have a system.", "", ""),
 ("s10", 574.0, 604.0, 1, "", "Vòng đầu: nhảy sai ('Oops, I didn't say Ruby says')", "She didn't say it. I jumped anyway. The system lasted nine seconds.", "SFX: wrong buzzer; Meme: mèo cay (kho OTA)", ""),
 ("r1", 604.0, 656.0, 4, "", "Các vòng tập (tua 4x)", "", "", "Nhạc nhanh, vui"),
 ("r2", 656.0, 672.0, 1.5, "", "Lệnh: chạm bức tranh cầu vồng", "Ruby says touch the painting. Fine, I'm touching the painting.", "", ""),
 ("r3", 672.0, 679.0, 1, "zoom:1.3", "Chạm tranh cầu vồng (tương đương tranh hoa hướng dương trong kịch bản)", "She knows which painting. Nobody told her about the painting.", "Meme nhỏ góc trên phải: mèo/thú 'hmm' (kho OTA)", ""),
 ("r4", 679.0, 686.0, 2, "", "Quay lại phòng", "", "", ""),
 ("r5", 686.0, 852.0, 8, "", "Montage các vòng (tua 8x)", "", "", "Nhạc nhanh"),
 ("r6", 852.0, 864.0, 1, "", "Lệnh: nhìn bức vẽ tủ lạnh", "Ruby says look at the drawing. Okay, why does that sound like a threat?", "", "Nhạc tụt"),
 ("r7a", 864.0, 868.0, 1, "", "Bức vẽ hiện ra", "", "", ""),
 ("r7b", 868.0, 870.5, 1, "freeze+zoom:1.4", "TWIST 1: người cao ngoằng trong bức vẽ (dừng hình)", "That drawing had two people. Now there's three. And the new guy is very tall. Stretch. I'm calling him Stretch.", "SFX: record scratch + dun dun; sticker biểu cảm Sốc", "Tắt nhạc 2s"),
 ("r7c", 870.5, 882.0, 1, "", "Bóng người đứng cuối hành lang", "", "SFX: horror sting nhẹ", ""),
 ("r8", 882.0, 935.0, 4, "", "Các vòng (tua 4x)", "", "", "Nhạc vui trở lại"),
 ("r9", 938.0, 968.0, 1, "", "Ruby: 'We have a visitor!', cửa trước mở, sinh vật bước vào", "A visitor. Mom said no strangers. I'm going with... no.", "SFX: door creak, heartbeat; Meme: mèo sốc", "Nhạc căng"),
 ("r10", 968.0, 1008.0, 4, "", "Các vòng (tua 4x)", "", "", ""),
 ("r11", 1008.0, 1022.0, 2, "", "Điện thoại reo, đi về phía nó", "", "", ""),
 ("r12", 1022.0, 1064.0, 1, "", "TWIST 2: Mẹ gọi, mất điện, sinh vật ở cửa phòng ngủ", "Mom? Mom, this house is... Mom? Okay. Light switch. It was right here yesterday.", "Không meme lúc sinh vật hiện; SFX: tụt nhạc, heartbeat", "Tắt nhạc"),
 ("r13", 1064.0, 1070.0, 1, "", "Ruby cười: 'Mom interrupted our fun'", "", "SFX: suspense sting", ""),
 ("r14", 1070.0, 1126.0, 4, "", "Các vòng (tua 4x)", "", "", "Nhạc căng nhẹ"),
 ("ha", 1126.0, 1140.0, 1, "", "Lệnh: trốn dưới bàn bếp", "Hide under the kitchen table. Great. Love that for me.", "", ""),
 ("hb", 1140.0, 1148.0, 1, "", "Trốn dưới bàn, sinh vật xa", "Under the table. Do not breathe. I have a system.", "SFX: heartbeat", "Nhạc căng, thấp"),
 ("hc", 1155.0, 1166.0, 1, "", "Sinh vật tới gần bàn", "", "Không meme", ""),
 ("hd", 1168.5, 1180.0, 1, "", "Sinh vật sát mặt (đỉnh điểm)", "Do not look at him. Do not look at him.", "SFX: jumpscare nhẹ; sticker Sốc", ""),
 ("he", 1182.5, 1200.0, 2, "", "Thoát, về phòng", "", "", ""),
 ("q1", 1200.0, 1216.0, 2, "", "Ruby: 'natural at hide and seek'", "She says I'm a natural at hide and seek. I'm just a natural coward.", "Meme: mèo cười (kho OTA)", "Nhạc nhẹ lại"),
 ("q2", 1216.0, 1226.0, 1, "zoom:1.2", "Bị trừ điểm (dấu X)", "One strike. It's fine. It's totally fine.", "SFX: wah wah", ""),
 ("q3", 1226.0, 1346.0, 8, "", "Montage các vòng (tua 8x)", "", "", ""),
 ("q4", 1346.0, 1356.0, 1, "zoom:1.2", "Dấu X tiếp theo", "Two strikes. Okay, new plan: stop making mistakes.", "SFX: fail horn", ""),
 ("q5", 1356.0, 1424.0, 8, "", "Montage (tua 8x)", "", "", ""),
 ("q6", 1424.0, 1446.0, 1, "", "Phòng tắm (đồ chơi xanh) + tranh", "", "Meme nhỏ sát vật đang nói tới", ""),
 ("q7", 1446.0, 1553.0, 8, "", "Montage (tua 8x)", "", "", ""),
 ("q8", 1553.0, 1567.0, 1, "", "Ruby: 'One more X and you're out'", "One more mistake and I'm out. No pressure.", "", "Nhạc căng"),
 ("q9", 1567.0, 1577.0, 1, "bw", "THUA: 3 dấu X, YOU DIED (đen trắng)", "...And that's the system. Stretch found me. Of course he did.", "SFX: sad trombone; Meme: mèo khóc (kho OTA); sticker Khóc", "Tắt nhạc 2s"),
 ("q10", 1577.0, 1600.0, 2, "", "Chơi lại", "Round two. I'm not losing to a living room game twice.", "", "Nhạc nhẹ lại"),
 ("q11", 1600.0, 1690.0, 8, "", "Montage (tua 8x)", "", "", ""),
 ("q12", 1690.0, 1708.0, 1, "", "Phòng tắm lần 2", "", "", ""),
 ("q13", 1708.0, 1918.0, 6, "", "Montage (tua 6x)", "", "", ""),
 ("c1", 1918.0, 1942.0, 1, "", "Ruby: 'scavenger hunt', mang 4 cây nến", "Four candles. Birthday party or camping trip?", "Chữ 'CANDLE 1/4...4/4' mỗi lần nhặt (chèn thêm khi dựng)", "Nhạc đổi bài, nhịp nhanh hơn"),
 ("c2", 1942.0, 2050.0, 3, "", "Đi nhặt nến (tua 3x)", "", "", ""),
 ("c3", 2050.0, 2062.0, 1, "", "Đặt nến, Ruby cười, TV tắt", "Four candles. Lit themselves. Great.", "SFX: crowd gasp", ""),
 ("f1", 2062.0, 2078.0, 1, "", "CAO TRÀO: tắt đèn, TV chiếu phòng của mình, Mẹ về 'Sweetie? Where are...'", "Mom's home. Mom? I'm right here. Why is the TV showing my room?", "Không meme; SFX: heartbeat, riser", "Nhạc kịch tính"),
 ("f2", 2078.0, 2090.0, 2, "", "TV tối", "", "", ""),
 ("f3", 2092.0, 2100.0, 1, "", "THE END, SCORE 312", "If Mom's home, then who is still in the house?", "SFX: dun dun dunn, cắt đen", "Cắt nhạc"),
]
PANIC = {"s1": 0, "s8": 1, "s10": 2, "r3": 3, "r7a": 5, "r9": 6, "r12": 8, "ha": 9, "q1": 6, "q4": 7, "q8": 9, "q9": 10, "q10": 6, "c1": 5, "f1": 8, "f3": 11}


def font(path, size): return ImageFont.truetype(path, size)


def big_png(name, text, size=110, fill=(255, 221, 0), W=1700, H=None):
    f = font(IMPACT, size)
    H = H or int(size * 1.5)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, (H - size) / 2 - 8), text, font=f, fill=fill, stroke_width=9, stroke_fill=(0, 0, 0))
    im.save(OV / f"{name}.png")


def hud_png(n):
    W, H = 440, 150
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W - 1, H - 1), 18, fill=(0, 0, 0, 170), outline=(255, 255, 255, 200), width=3)
    d.text((18, 10), "MOM HOME: 11:00 PM", font=font(ARIAL, 26), fill=(255, 235, 120))
    lab = "PANIC 11/10" if n > 10 else f"PANIC {n}/10"
    d.text((18, 48), lab, font=font(IMPACT, 40), fill=(255, 80, 80) if n >= 7 else (255, 255, 255))
    d.rounded_rectangle((18, 104, W - 18, 130), 8, fill=(60, 60, 60, 255))
    frac = min(n, 10) / 10
    col = (int(70 + 185 * frac), int(220 - 170 * frac), 60)
    if frac > 0: d.rounded_rectangle((18, 104, 18 + (W - 36) * frac, 130), 8, fill=col)
    im.save(OV / f"hud_ru{n}.png")


for n in range(0, 12): hud_png(n)
big_png("ru_t1", "RUBY SAYS"); big_png("ru_t2", "IT KNOWS"); big_png("ru_t3", "MY HOUSE")
big_png("ru_goal", "GOAL: SURVIVE UNTIL 11 PM", 96)
big_png("ru_who", "WHO DREW THAT?!", 120, (255, 255, 255))
big_png("ru_hide", "HIDE!", 140, (255, 80, 80))
big_png("ru_end1", "11 PM. MOM IS HOME...", 100)
big_png("ru_end2", "BUT WHO ELSE IS?", 120, (255, 80, 80))

# timeline
pieces, mark, t = [], [], 0.0
for lab, a, b, sp, fx, note, dub, meme, music in P:
    nfr = round((b - a) / sp * FPS); d = nfr / FPS
    pieces.append([V, a, b, sp] + ([fx] if fx else []))
    mark.append((lab, t, d, a, b, sp, note, dub, meme, music)); t += d
TOTAL = t
start = {m[0]: m[1] for m in mark}
dur = {m[0]: m[2] for m in mark}

ov = []
def add(name, t0, d, x="(W-w)/2", y="60"): ov.append([name, "@out", round(t0, 3), d, x, y])
add("ru_t1", 0.3, 3.8); add("ru_t2", 4.2, 3.8); add("ru_t3", 8.2, 3.8)
add("ru_goal", start["s2"] - 3.0, 4.5, y="900")
add("ru_who", start["r7b"], dur["r7b"] + 1.0, y="800")
add("ru_hide", start["ha"] + 8.0, 3.0, y="150")
add("ru_end1", start["f1"] + 1.0, 5.0, y="150"); add("ru_end2", start["f3"] + 0.5, 6.5, y="150")
# linh vật Masha (bộ biểu cảm OTA, ../masha/*.png): góc dưới phải, đổi mặt theo nhịp (barem Solo: Vui/Sốc/Cay/Khóc/Gian)
MASHA = [("s1", "Lo lang", 405, 3), ("s5", "Hoai nghi", 472, 3), ("s7", "Men mo", 510, 3), ("s8", "Hoai nghi", 541, 3),
         ("s9", "Khich le", 555, 3), ("s10", "Tuc gian", 592, 3), ("r3", "Kho tin", 676, 3), ("r7b", "Hot hoang", 868, 2.5),
         ("r7c", "So hai", 878, 3), ("r9", "So hai", 958, 3), ("r12", "Hot hoang", 1056, 3), ("ha", "Cang thang", 1132, 3),
         ("hd", "So hai", 1171, 3.5), ("q1", "Cuoi guong", 1204, 3), ("q2", "Chan nan", 1218, 3), ("q4", "Tuc gian", 1348, 3),
         ("q6", "Ngac nhien", 1432, 3), ("q9", "Buon", 1570, 4), ("q10", "Khich le", 1580, 3), ("c1", "Kho tin", 1926, 4),
         ("c3", "Cuoi guong", 2054, 3), ("f1", "Hot hoang", 2072, 3), ("f3", "Ngac nhien", 2093, 5)]
SRC = {m[0]: (m[3], m[5]) for m in mark}      # label -> (a, speed)
for lab, ex, ts, d in MASHA:
    nm = "ru_m_" + ex.replace(" ", "")
    if not (OV / f"{nm}.png").exists():
        im = Image.open(ROOT / "masha" / f"Masha_{ex}.png").convert("RGBA"); im = im.crop(im.getbbox())
        im.resize((round(im.width * 460 / im.height), 460), Image.LANCZOS).save(OV / f"{nm}.png")
    a, sp = SRC[lab]
    ov.append([nm, "@out", round(start[lab] + (ts - a) / sp, 3), d, "W-w-25", "H-h-15"])
# bộ đếm nến (giờ nhặt là ước lượng theo footage, kiểm lại khi xem)
for i, ts in enumerate((1961, 1985, 1998, 2048), 1):
    big_png(f"ru_c{i}", f"CANDLE {i}/4", 100)
    ov.append([f"ru_c{i}", "@out", round(start["c2"] + (ts - 1942) / 3, 3), 3.0, "(W-w)/2", "150"])
big_png("ru_frog", "FIND THE FROG!", 110)
ov.append(["ru_frog", "@out", round(start["q6"] + 0.5, 3), 3.0, "(W-w)/2", "150"])
lv = sorted((start[k], v) for k, v in PANIC.items())
for i, (t0, v) in enumerate(lv):
    t1 = lv[i + 1][0] if i + 1 < len(lv) else TOTAL
    ov.append([f"hud_ru{v}", "@out", round(t0, 3), round(t1 - t0, 3), "W-w-30", "30"])

edl = {"src": "raw video", "out": "done/Ruby_Says_12min.mp4", "intro": None, "fill": False, "tmp": "tmp_ruby",
       "freeze_src": V, "vrate": "30M", "pieces": pieces, "overlays": ov}
json.dump(edl, open(HERE / "edl_ruby.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def tc(s): return f"{int(s // 60)}:{s % 60:04.1f}"
lines = ["# Markers dựng: Ruby Says 12 phút (bản Solo cho OTA)", "",
 f"File: `done/Ruby_Says_12min.mp4` · dài {tc(TOTAL)} · 1080p30 · chỉ có tiếng game, **chưa có voice/meme/nhạc**.",
 "Cột *Giây gốc* là thời điểm trong `raw video/2026-12-04 23-24-07.mp4`. Meme/SFX/nhạc: lấy từ **kho OTA** (không dùng kho `meme/` tự tải để nộp). Lời thoại EN là gợi ý, tự đọc/chỉnh cho đúng cảm xúc.", "",
 "| Mốc video | Giây gốc | Tốc độ | Cảnh | Thoại EN gợi ý (bạn lồng) | Meme / SFX gợi ý | Nhạc |", "|---|---|---|---|---|---|---|"]
for lab, t0, d, a, b, sp, note, dub, meme, music in mark:
    lines.append(f"| {tc(t0)} | {a:.0f}–{b:.0f} | x{sp:g} | {note} | {dub} | {meme} | {music} |")
(ROOT / "Ruby_Says_12min_markers.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"total {TOTAL:.1f}s = {tc(TOTAL)}, {len(pieces)} pieces, {len(ov)} overlays")
