"""Dựng intro ~35s: ghép 3 cảnh chết + 2 cảnh nền, chèn chữ (ov/*.png) và voice AI tiếng Anh.

  python -I build.py            -> ../Minecraft/Intro_21_Days.mp4
"""
import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "raw video"   # OBS takes
DST = HERE.parent                 # finished videos (Minecraft/)
TMP = HERE / "tmp"; TMP.mkdir(exist_ok=True)
OUT = DST / "Intro_21_Days.mp4"
VOICE = "en-US-AndrewNeural"

# (file, start, end) in source seconds -> played back to back
CUTS = [
    ("2026-11-24 11-42-22.mp4", 138.5, 144.5),   # Frost block -> Ice Warrior -> Game Over (block at 140, dead at 142)
    ("2026-11-24 11-46-55.mp4", 152.0, 160.5),   # chasing a pig -> shot by a Stray -> Game Over at 158
    ("2026-11-24 11-46-55.mp4", 713.0, 720.5),   # cave fight -> pink block -> Enderman -> Game Over at 718
    ("2026-11-24 12-06-36.mp4", 545.5, 548.5),   # Frost block again -> Ice Soldier spawns
    ("2026-11-24 12-06-36.mp4", 562.5, 567.0),   # burning fight -> Game Over at 565
    ("2026-11-24 12-06-36.mp4", 36.0, 44.0),     # b-roll: lucky block on the water (rules card)
    ("2026-11-24 12-06-36.mp4", 516.0, 522.0),   # b-roll: gameplay (dragon question + DAY 1)
]
# (png, start, end, x, y) on the output timeline; x/y are ffmpeg overlay expressions
CENTER_TOP = ("(W-w)/2", "40")
OVERLAYS = [
    ("one_block", 0.8, 3.4, *CENTER_TOP),
    ("dead2s", 3.6, 6.0, *CENTER_TOP), ("skull1", 3.6, 6.0, "W-w-30", "230"),
    ("pig", 12.1, 14.5, *CENTER_TOP), ("skull2", 12.1, 14.5, "W-w-30", "230"),   # +8.5s pig cut shifts the rest
    ("again", 19.6, 22.0, *CENTER_TOP), ("skull3", 19.6, 22.0, "W-w-30", "230"),
    ("frost", 22.2, 25.0, *CENTER_TOP), ("skull4", 27.5, 29.5, "W-w-30", "230"),
    ("rules", 29.8, 37.5, "(W-w)/2", "(H-h)/2-60"),
    ("dragon", 37.7, 41.9, *CENTER_TOP),
    ("att1", 42.0, 43.5, "(W-w)/2", "(H-h)/2"),   # footage is 4 attempts on day 1, so the body starts at attempt #1
]
# (start, text): voice lines; each starts no earlier than the previous one ends.
# User asked for no voice in the intro -> LINES stays empty; VOICE_DRAFT kept as the script for the AI voice later.
LINES = []
VOICE_DRAFT = [
    (0.5, "I opened one Lucky Block…"),
    (3.7, "and died in two seconds."),
    (6.5, "Second try."),
    (11.1, "Dead. Again."),
    (13.8, "Third try. The same Frost Lucky Block…"),
    (18.9, "same ending."),
    (21.4, "So this time, new rules. Hardcore. Twenty-one days. And I can only use what Lucky Blocks give me."),
    (29.3, "Can I kill the Ender Dragon, before the invasion kills me?"),
]


def ff(args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]))


async def tts(i, text):
    mp3 = TMP / f"vo{i}.mp3"
    if not mp3.exists():
        for attempt in range(4):                  # edge-tts sometimes returns NoAudioReceived; retry
            try:
                await edge_tts.Communicate(text, VOICE, rate="+4%").save(str(mp3)); break
            except Exception:
                if attempt == 3: raise
                await asyncio.sleep(2)
    return mp3

# 1. cut every piece to the same format
parts, total = [], 0.0
for k, (f, a, b) in enumerate(CUTS):
    p = TMP / f"c{k}.mp4"
    # these takes were recorded with 96px black side bars (16:10 screen in a 16:9 canvas): fill them with a blurred copy
    fill = ("crop=1728:1080:96:0,split[f][b];[b]scale=1920:1200,boxblur=24:2,crop=1920:1080[bg];"
            "[bg][f]overlay=96:0,fps=30,format=yuv420p")
    ff(["-ss", f"{a}", "-t", f"{b - a}", "-i", str(SRC / f), "-filter_complex", fill,
        "-af", "aresample=48000", "-ac", "2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(p)])
    parts.append(p); total += b - a
(TMP / "list.txt").write_text("".join(f"file '{p.as_posix()}'\n" for p in parts))
body = TMP / "body.mp4"
ff(["-f", "concat", "-safe", "0", "-i", str(TMP / "list.txt"), "-c", "copy", str(body)])

# 2. voice: place lines, push a line later if the previous one is still talking
vos = [asyncio.run(tts(i, t)) for i, (_, t) in enumerate(LINES)]
starts, free = [], 0.0
for (s, t), mp3 in zip(LINES, vos):
    s = max(s, free + 0.15); starts.append(s); free = s + dur(mp3)
    print(f"{s:5.1f}-{free:5.1f}  {t}")
assert free <= total + 0.5, f"voice runs past the video ({free:.1f}s > {total:.1f}s)"

# 3. overlays + audio mix (game audio ducked under the voice)
inputs, chain, last = [], [], "[0:v]"
for k, (name, t0, t1, x, y) in enumerate(OVERLAYS):
    inputs += ["-loop", "1", "-t", f"{t1 - t0:.2f}", "-framerate", "30", "-i", str(HERE / "ov" / f"{name}.png")]
    d = t1 - t0
    chain.append(f"[{k + 1}:v]format=rgba,fade=t=in:d=0.12:alpha=1,fade=t=out:st={d - 0.15:.2f}:d=0.15:alpha=1,setpts=PTS-STARTPTS+{t0}/TB[o{k}]")
    chain.append(f"{last}[o{k}]overlay=x={x}:y={y}:eof_action=pass:enable='between(t,{t0},{t1})'[v{k}]")
    last = f"[v{k}]"
n = len(OVERLAYS) + 1
for i, mp3 in enumerate(vos):
    inputs += ["-i", str(mp3)]
    ms = int(starts[i] * 1000)
    chain.append(f"[{n + i}:a]aresample=48000,adelay={ms}|{ms},apad[a{i}]")
norm = "loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000[aout]"
if vos:
    chain.append("[0:a]volume=0.45[g]")
    chain.append("[g]" + "".join(f"[a{i}]" for i in range(len(vos))) + f"amix=inputs={len(vos) + 1}:normalize=0:duration=first," + norm)
else:
    chain.append("[0:a]" + norm)
ff(["-i", str(body), *inputs, "-filter_complex", ";".join(chain), "-map", last, "-map", "[aout]", "-t", f"{total:.2f}",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT)])
json.dump({"total": total, "voice": list(zip(starts, [t for _, t in LINES]))}, open(TMP / "timeline.json", "w"), indent=1)
print("->", OUT, f"{total:.1f}s")
