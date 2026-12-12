# Mục lục script dựng clip (intro/)

Repo: https://github.com/minhquanngo087-oss/Edit-clip-
Dọn ngày 2026-12-12. Mọi file đã xoá vẫn nằm trong tag **`archive-before-cleanup`**.

Khôi phục một file:

```powershell
git checkout archive-before-cleanup -- intro/edl_gen_hook.py
```

## Đang dùng (giữ lại)

| File | Việc làm |
|---|---|
| `body.py` | Bộ dựng chính: đọc EDL json, cắt/tua/zoom, chèn meme/voice/SFX, render. Chạy: `python -I body.py <edl>.json` |
| `build.py` | Dựng intro Minecraft "21 Days" (cần `pip install edge-tts`, cần take `2026-11-24 ...` của Minecraft) |
| `cards.mjs` | Vẽ thẻ chữ/overlay (Node, cần `node_modules`) |
| `check_voice.py` | Kiểm tra voice bằng Whisper (model `small` tự tải lần đầu) |
| `ocr_events.py` | OCR footage ra `events.json` (menu, loading, popup loot) |
| `edl_gen.py` | Mẫu Minecraft: tạo `edl_body.json` từ `events.json` (đoạn hay giữ 1x, đoạn chán tua x4/x8) |
| `edl_gen_b.py` | Mẫu Minecraft "Last Lucky Block Item" (voice edge-tts + EDL) |
| `edl_gen_body.py` | Tạo `edl_body.json` cho phần thân Ruby Says |
| `edl_gen_ruby.py` | Tạo overlay `ov/ru_*.png`, `hud_ru*.png` (các bản khác cần chúng) + EDL 12 phút |
| `edl_gen_full.py` | Bản Ruby Says đầy đủ (hook + mở + thân + kết), sinh `edl_full_v7.json` |

## Đã chuyển vào GitHub (xoá khỏi máy)

### Hook / mở đầu Ruby Says (bản cũ, đã thay bằng `edl_gen_full.py` và `Ruby_work/scripts/build_hook.py`)

| File đã xoá | Việc làm | Đầu ra đã xoá kèm |
|---|---|---|
| `edl_gen_hook.py` | Hook 30 giây v1: câu hỏi → quái vật → jumpscare | `edl_hook.json` |
| `edl_gen_hook2.py` | Hook 30 giây v2: rung, mờ nhịp, hạt nhiễu, zoom nhanh | `edl_hook2.json` |
| `edl_gen_open.py` | Mở đầu v3: tranh tủ lạnh → lá thư của Mẹ | `edl_open.json` |
| `edl_gen_open2.py` | Mở đầu v5: hiệu ứng rơi đúng nhịp từng câu (mốc từ Whisper) | `edl_open2.json` |
| `edl_gen_open3.py` | Mở đầu v6 | `edl_open3.json` |
| `edl_gen_open4.py` | Mở đầu v7 (nguồn mới recovered) | `edl_open4.json` |
| `edl_gen_ruby2.py` | Ruby Says 12 phút bản 2: clip `2026-12-05 01-36-21`, không tua | `edl_ruby2.json` |

### Dự án khác (Luffy vs Kaido)

| File đã xoá | Việc làm | Đầu ra đã xoá kèm |
|---|---|---|
| `edl_gen_luffy_10m.py` | Bản 10 phút Luffy vs Kaido → Marco Phoenix, zoom/pan keyframe | `edl_luffy_10m.json` |
| `edl_gen_luffy_marco.py` | Bản ngắn Luffy vs Kaido → Marco | `edl_luffy_marco.json` |
| `render_kframe.py` | Render keyframe zoom/pan cho bản 10 phút (đi kèm `edl_gen_luffy_10m.py`) | |

### Bộ đo lag Minecraft + OBS (tháng 11/2026)

Chạy theo thứ tự: `prep_world.py` → `setcfg.py` → `lagrun.ps1` (dùng `lagtest.ps1`, `gpumem.ps1`, `stacks.ps1`, `fpsgrab.py`) → `lag_analyze.py`. `yt_lagsearch.py` gom cách sửa lag từ phụ đề YouTube.

| File đã xoá | Việc làm |
|---|---|
| `prep_world.py` | Tạo bản sao world test giống hệt nhau mỗi lần chạy |
| `setcfg.py` | Đổi JVM args, bộ nhớ, `options.txt`, bật/tắt mod của instance Prism |
| `lagtest.ps1` | Hàm hỗ trợ: chụp màn hình, focus cửa sổ, bấm phím, di chuột, đo hiệu năng |
| `lagrun.ps1` | Một lượt đo hoàn chỉnh: world mới → mở game → bay thẳng + OBS quay → lưu số liệu |
| `gpumem.ps1` | Ghi bộ nhớ GPU mỗi giây (dedicated/shared) |
| `stacks.ps1` | `jstack` mỗi giây để xem luồng Render/Server |
| `fpsgrab.py` | Phát hiện đứng hình không cần OBS (chụp màn hình 5 lần/giây) |
| `lag_analyze.py` | Tổng hợp một lượt đo: fps, GPU%, giật, GC pause |
| `yt_lagsearch.py` | Tìm video YouTube nói về lag Minecraft, tách phụ đề, đếm cách sửa hay được nhắc |

## Còn nằm trong `intro/` nhưng chưa dọn

`edl_b.json`, `edl_b_render2.json`, `edl_full.json`, `edl_full_music.json`, `edl_full_running.json`, `parts_full.json`, `events.json`, `events_b.json`, `lag_0150.json`, `lap_khoang_lang*.json`, `tr_0150.txt`, các file `render_*.log/.err`. Đây là đầu ra hoặc dữ liệu cũ, xoá được khi không cần nữa.
