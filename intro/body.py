"""Dựng phần thân theo phong cách clip mẫu OTA (cắt, tua, slow-mo, zoom, freeze, sticker/meme, sound effect) rồi ghép sau intro.

  python -I body.py               -> edl_body.json -> ../Lucky_Block_Hardcore_OTA.mp4  (intro + body + ending)
  python -I body.py my_edl.json   -> whatever "out" in that EDL says

EDL (json; every path is relative to Minecraft/ unless noted):
  "src": "raw video"   "out": "Lucky_Block_Hardcore_OTA.mp4"   "intro": "Intro_21_Days.mp4" or null
  "fill": true (old takes have 96px side bars)   "tmp": "tmp_body" (cache folder under mc-intro/)   "freeze_src": take for "@freeze"
  "pieces":   [[file, a, b, speed, fx?], ...]   speed 4 = x4, 0.5 = slow-mo; fx "zoom" | "zoom:1.4" | "freeze" | "freeze+zoom:1.5"
  "overlays": [[name, file, t, dur, x, y, width?, volume?], ...]   name "st_cry" = ov/st_cry.png,
              "meme/img/cat.png" = that file (.png/.jpg still, .gif loops, .webm VP9 alpha + its audio); hud*/sp<digit>* = no pop-in
  "sfx":      [[path, file, t, vol], ...]
  t = source second of `file` (mapped onto the output timeline here), or file "@out" -> t is an output second.
"""
import ctypes
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DST = HERE.parent                 # Minecraft/: finished videos, takes, memes
edl = json.load(open(HERE / (sys.argv[1] if len(sys.argv) > 1 else "edl_body.json"), encoding="utf-8"))
SRC = DST / edl.get("src", "raw video")
TMP = HERE / edl.get("tmp", "tmp_body"); TMP.mkdir(parents=True, exist_ok=True)
OUT = DST / edl.get("out", "Lucky_Block_Hardcore_OTA.mp4")
INTRO = edl.get("intro", "Intro_21_Days.mp4")
FPS = 30
# old recordings have 96px black side bars (16:10 screen in a 16:9 canvas): fill them with a blurred copy
FILL = ("crop=1728:1080:96:0,split[f][b];[b]scale=1920:1200,boxblur=24:2,crop=1920:1080[bg];"
        "[bg][f]overlay=96:0") if edl.get("fill", True) else "scale=1920:1080,setsar=1"
if edl.get("patch"):   # blur a "x:y:w:h" patch of the 1080p canvas (hides Roblox's "ALT · FREE MOUSE" hint)
    px, py, pw, ph = edl["patch"].split(":")
    FILL += f",split[pa][pb];[pb]crop={pw}:{ph}:{px}:{py},boxblur=10:2[pc];[pa][pc]overlay={px}:{py}"
if sys.platform == "win32":
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # the laptop once fell asleep mid-render


def ff(args, **kw):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, **kw)


def atempo(s):
    """atempo only takes 0.5..2 per stage -> chain stages for x4 / x8 / x0.25"""
    st = []
    while s > 2:
        st.append("atempo=2"); s /= 2
    while s < 0.5:
        st.append("atempo=0.5"); s *= 2
    return ",".join(st + [f"atempo={s:g}"])


def has_audio(p):
    return bool(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                         "-of", "csv=p=0", str(p)]).strip())

# 1. pieces -> uniform segments
listing, alisting, mapping, seglist, t_out = [], [], [], [], 0.0
for f, a, b, sp, *fx in edl["pieces"]:
    fx = fx[0] if fx else ""
    nfr = round((b - a) / sp * FPS); d = nfr / FPS
    tag = (f"_{fx.replace(':', '')}" if fx else "") + ("" if edl.get("fill", True) else "_nofill")
    seg = TMP / f"p_{Path(f).stem.replace(' ', '_')}_{a:.2f}_{b:.2f}_x{sp:g}{tag}.mp4"   # cache key = the cut itself, not its index
    if not seg.exists():
        z = re.search(r"zoom:?([\d.]*)(?:@(\d+),(\d+))?", fx)   # zoom:2@660,380 = zoom 2x around that 1080p point
        zk = float(z[1] or 1.3) if z else 1
        zoom = (f"crop=iw/{zk}:ih/{zk}" + (f":{min(max(0, int(z[2]) - 960 / zk), 1920 - 1920 / zk):.0f}:{min(max(0, int(z[3]) - 540 / zk), 1080 - 1080 / zk):.0f}" if z and z[2] else "")
                + ",scale=1920:1080,") if z else ""   # crop centres by default
        if "bw" in fx: zoom += "hue=s=0,eq=contrast=1.1,"   # defeat look (black & white)
        m = re.search(r"pushin:?([\d.]*)", fx)   # fast zoom-in over N seconds (default 1.2)
        if m: d_ = float(m[1] or 1.2); zoom += f"scale=w='trunc(1920*(1+0.9*min(t/{d_},1))/2)*2':h='trunc(1080*(1+0.9*min(t/{d_},1))/2)*2':eval=frame,crop=1920:1080,"
        m = re.search(r"shake:?(\d*)", fx)       # handheld jitter, amplitude in px (default 20, max ~40)
        if m: A = int(m[1] or 20); zoom += f"scale=2074:1166,crop=1920:1080:x='77+{A}*sin(t*47)+{A*.6:g}*sin(t*89+1)':y='43+{A*.7:g}*sin(t*53+2)+{A*.5:g}*sin(t*97)',"
        if "dread" in fx: zoom += "gblur=sigma=5:enable='lt(mod(t,1.4),0.4)',gblur=sigma=1.2,eq=saturation=0.6:contrast=1.15:brightness=-0.04,vignette=PI/3.2,noise=alls=10:allf=t,"   # blurry pulses + grain + dark edges
        if "dream" in fx: zoom += "gblur=sigma=4,eq=brightness=0.14:saturation=1.8:contrast=1.05,colorbalance=rs=0.22:gs=-0.05:bs=0.14,vignette=PI/4,"   # daydream look for imagined cutaways
        if f == "@freeze" or "freeze" in fx:                 # hold one frame (the ending's Game Over, or a meme beat), silent
            vf = f"{FILL},{zoom}loop=loop=-1:size=1,fps={FPS},format=yuv420p"
            ff(["-ss", f"{a:g}", "-i", str(SRC / (edl["freeze_src"] if f == "@freeze" else f)), "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "1:a", "-frames:v", str(nfr), "-t", f"{d:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(seg)])
        else:
            af = ("volume=0," if "rev" in fx else "") + (f"{atempo(sp)},volume=0.4," if sp > 1 else f"{atempo(sp)}," if sp < 1 else "") + \
                 f"afade=t=in:d=0.02,afade=t=out:st={max(0, d - 0.03):.3f}:d=0.03,apad,atrim=0:{d:.3f}"
            vf = f"{FILL},{zoom}setpts=(PTS-STARTPTS)/{sp},fps={FPS}," + ("reverse," if "rev" in fx else "") + "format=yuv420p"   # rev = tua ngược, tiếng tắt
            ff(["-ss", f"{a:.3f}", "-t", f"{b - a + 0.1:.3f}", "-i", str(SRC / f), "-filter_complex", f"[0:v]{vf}[v];[0:a]{af}[a]",
                "-map", "[v]", "-map", "[a]", "-frames:v", str(nfr), "-ar", "48000", "-ac", "2",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(seg)])
    # tiếng mỗi khúc -> WAV đúng nfr*1600 mẫu: ghép AAC bằng concat -c copy làm mỗi khúc dư ~20 ms đệm, 112 khúc trễ dần tới 2 s
    wav = seg.with_suffix(".wav")
    if not wav.exists():
        ff(["-i", str(seg), "-vn", "-af", f"aresample=48000,apad,atrim=end_sample={nfr * 1600}", "-ac", "2", "-c:a", "pcm_s16le", str(wav)])
    listing.append(f"file '{seg.as_posix()}'"); alisting.append(f"file '{wav.as_posix()}'")
    mapping.append((f, a, b, sp, t_out, t_out + d)); seglist.append((seg.name, round(t_out, 3))); t_out += d
(TMP / "list.txt").write_text("\n".join(listing)); (TMP / "alist.txt").write_text("\n".join(alisting))
ff(["-f", "concat", "-safe", "0", "-i", str(TMP / "list.txt"), "-an", "-c", "copy", str(TMP / "body_v.mp4")])
ff(["-f", "concat", "-safe", "0", "-i", str(TMP / "alist.txt"), "-c", "copy", str(TMP / "body_a.wav")])
body = TMP / "body.mkv"
ff(["-i", str(TMP / "body_v.mp4"), "-i", str(TMP / "body_a.wav"), "-map", "0:v", "-map", "1:a", "-c", "copy", str(body)])
da = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(TMP / "body_a.wav")]))
assert abs(da - t_out) < 0.01, (da, t_out)   # tiếng dài đúng bằng hình
json.dump(mapping, open(TMP / "mapping.json", "w"), indent=0)
print(f"body {t_out:.1f}s, {len(mapping)} pieces")


def to_out(f, s):
    """source second of file f -> output second (a cut moment snaps to the next kept piece of that file)"""
    if f == "@out":
        return s
    for g, a, b, sp, o0, o1 in mapping:
        if g == f and s <= b:
            return o0 + max(0.0, s - a) / sp
    raise ValueError(f"{f} @ {s}s is not in the edit")

# 2. overlays (section cards, speed badges, stickers, memes) + sfx + voice
#    Tiếng trộn riêng 1 lần (nhanh). Hình chia đoạn 30 s, mỗi đoạn cache theo nội dung -> sửa chỗ nào chỉ render lại đoạn đó.
items = [(name, to_out(f, t), dur, x, y, *opt) for name, f, t, dur, x, y, *opt in edl["overlays"]]
for g, a, b, sp, o0, o1 in mapping:                          # badge on every sped-up piece
    if edl.get("badges", True) and sp > 1 and o1 - o0 >= 1.0 and (HERE / "ov" / f"sp{int(sp)}.png").exists():
        items.append((f"sp{int(sp)}", o0, o1 - o0, "40", "(H-h)/2"))
items.sort(key=lambda it: it[1])

# 2a. audio: game (body_a.wav, sample-exact) + meme audio + sfx + voice
ainputs, achain, mix = ["-i", str(TMP / "body_a.wav")], [], ["[0:a]"]
def ain(p):
    ainputs.extend(["-i", p]); return ainputs.count("-i") - 1
for name, t0, dur, x, y, *opt in items:
    if Path(name).suffix.lower() == ".webm" and has_audio(DST / name):
        ainputs.extend(["-t", f"{dur:.2f}"]); k = ain(name)
        achain.append(f"[{k}:a]volume={opt[1] if len(opt) > 1 else 1},aresample=48000,adelay={round(t0 * 1000)}:all=1[m{k}]"); mix.append(f"[m{k}]")
for p, f, t, vol, *mx in edl.get("sfx", []):
    k = ain(p); trim = f",atrim=0:{mx[0]},afade=t=out:st={max(0, mx[0] - 0.25)}:d=0.25" if mx else ""   # optional max length
    achain.append(f"[{k}:a]volume={vol}{trim},aresample=48000,adelay={round(to_out(f, t) * 1000)}:all=1[s{k}]"); mix.append(f"[s{k}]")
voice = edl.get("voice", [])          # AI voice-over: [[mp3, output second, volume], ...]; game audio ducked (sidechain) while the voice talks
if voice:
    ks = [ain(p) for p, t, vol in voice]
    for k, (p, t, vol) in zip(ks, voice):
        achain.append(f"[{k}:a]volume={vol},aresample=48000,aformat=channel_layouts=stereo,adelay={round(t * 1000)}:all=1[n{k}]")
    achain.append("".join(f"[n{k}]" for k in ks) + f"amix=inputs={len(ks)}:normalize=0,apad=whole_dur={t_out:.3f},asplit=2[vo][vkey]")
    mute = "".join(f",volume=0:enable='between(t,{a},{b})'" for a, b in edl.get("mute", []))   # silence game audio in [a,b] (output seconds)
    achain.append(f"[0:a]aformat=channel_layouts=stereo{mute}[g0];[g0][vkey]sidechaincompress=threshold=0.1:ratio=2:attack=30:release=300[game]")   # user: game chỉ hạ nhẹ khi Masha nói
    mix[0] = "[game]"; mix.append("[vo]")
achain.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,atrim=0:{t_out:.3f}[aout]")
(TMP / "agraph.txt").write_text(";\n".join(achain), encoding="utf-8")
ff([*ainputs, "-/filter_complex", str(TMP / "agraph.txt"), "-map", "[aout]", "-c:a", "pcm_s16le", "-ar", "48000", str(TMP / "mix.wav")], cwd=DST)

# 2b. video: 30 s chunks, GPU encode (AMD AMF ~2.6x faster than x264 medium, SSIM 0.998 at 30 Mb/s)
ENC = ["-c:v", "h264_amf", "-quality", "quality", "-rc", "vbr_peak", "-b:v", edl.get("vrate") or "30M", "-maxrate", "40M", "-bufsize", "60M", "-bf", "0"]
VC = TMP / "vchunks"; VC.mkdir(exist_ok=True)
CHF, NF = 30 * FPS, round(t_out * FPS)
chunks = []
for f0 in range(0, NF, CHF):
    f1 = min(f0 + CHF, NF); c0, c1 = f0 / FPS, f1 / FPS
    its = [it for it in items if it[1] < c1 and it[1] + it[2] > c0]
    segs = [sg for sg in seglist if c0 - 60 < sg[1] < c1]
    key = hashlib.md5(json.dumps([c0, c1, its, segs, ENC, FILL]).encode()).hexdigest()[:10]
    out = VC / f"c{f0:06d}_{key}.mp4"; chunks.append(out)
    if out.exists(): continue
    inputs, chain, last = ["-ss", f"{c0:.3f}", "-t", f"{c1 - c0 + 0.5:.3f}", "-i", str(body)], [f"[0:v]setpts=PTS-STARTPTS+{c0:.3f}/TB[b0]"], "[b0]"
    for k, (name, t0, dur, x, y, *opt) in enumerate(its):
        ext = Path(name).suffix.lower()
        p = name if ext else f"{HERE.name}/ov/{name}.png"        # relative to the project root (ffmpeg runs there) to keep the command line short
        if ext == ".gif":
            inputs += ["-stream_loop", "-1", "-t", f"{dur:.2f}", "-i", p]
        elif ext == ".webm":
            inputs += ["-c:v", "libvpx-vp9", "-t", f"{dur:.2f}", "-i", p]   # ffmpeg's native vp9 decoder drops the alpha
        else:
            inputs += ["-loop", "1", "-t", f"{dur:.2f}", "-framerate", str(FPS), "-i", p]
        fi = min(0.15, dur / 4)
        width = f",scale={opt[0]}:-1" if opt and opt[0] else ""
        pop = "" if re.match(r"hud|sp\d|tl_|sb_", Path(name).name) else ",scale=iw*min(1\\,0.7+t*2.5):-1:eval=frame"   # small pop-in like the sample stickers
        chain.append(f"[{k + 1}:v]format=rgba{width}{pop},fade=t=in:d={fi:.2f}:alpha=1,fade=t=out:st={dur - fi:.2f}:d={fi:.2f}:alpha=1,"
                     f"setpts=PTS-STARTPTS+{t0:.3f}/TB[o{k}]")
        chain.append(f"{last}[o{k}]overlay=x={x}:y={y}:eof_action=pass:enable='between(t,{t0:.3f},{t0 + dur:.3f})'[v{k}]")
        last = f"[v{k}]"
    chain.append(f"{last}setpts=PTS-STARTPTS[vout]")
    g = VC / "graph.txt"; g.write_text(";\n".join(chain), encoding="utf-8")
    tmp = out.with_suffix(".part.mp4")
    ff([*inputs, "-/filter_complex", str(g), "-map", "[vout]", "-frames:v", str(f1 - f0), "-an", *ENC, "-pix_fmt", "yuv420p", str(tmp)], cwd=DST)
    tmp.replace(out)
    print(f"  chunk {c0:.0f}-{c1:.0f}s rendered", flush=True)
(VC / "list.txt").write_text("".join(f"file '{c.as_posix()}'\n" for c in chunks))
body_ov = TMP / "body_ov.mp4"
ff(["-f", "concat", "-safe", "0", "-i", str(VC / "list.txt"), "-i", str(TMP / "mix.wav"), "-map", "0:v", "-map", "1:a",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(body_ov)])
dv = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=duration", "-of", "csv=p=0", str(body_ov)]))
assert abs(dv - t_out) < 0.05, (dv, t_out)    # hình ghép đủ khung

# 3. intro + body, one loudness pass over the whole thing
(TMP / "final.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in ([DST / INTRO] if INTRO else []) + [body_ov]))
ff(["-f", "concat", "-safe", "0", "-i", str(TMP / "final.txt"), "-c:v", "copy",
    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT)])
print("->", OUT)
