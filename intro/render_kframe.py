"""Extended EDL renderer with true keyframe zoom/pan, camera shake, and full-screen cutaway support.

  python -I mc-intro/render_kframe.py edl_luffy_10m.json
"""
import ctypes
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DST = HERE.parent
edl = json.load(open(HERE / sys.argv[1], encoding="utf-8"))
SRC = DST / edl.get("src", "raw video")
CUTS_DIR = HERE / "cutaways"
TMP = HERE / edl.get("tmp", "tmp_kframe")
TMP.mkdir(parents=True, exist_ok=True)
OUT = DST / edl["out"]
FPS = 30
FILL = ("crop=1728:1080:96:0,split[f][b];[b]scale=1920:1200,boxblur=24:2,crop=1920:1080[bg];"
        "[bg][f]overlay=96:0") if edl.get("fill", True) else "scale=1920:1080,setsar=1"
if sys.platform == "win32":
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)


def ff(args, **kw):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, **kw)


def atempo(s):
    st = []
    while s > 2:
        st.append("atempo=2"); s /= 2
    while s < 0.5:
        st.append("atempo=0.5"); s *= 2
    return ",".join(st + [f"atempo={s:g}"])


def has_audio(p):
    return bool(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                         "-of", "csv=p=0", str(p)]).strip())


def build_fx(fx: str, nfr: int) -> str:
    """Build post-fps video filter chain for static zoom, keyframe zoom/pan, and shake."""
    chain = []
    kz = re.search(r"kzoom:([\d.]+)->([\d.]+)", fx)
    if kz:
        z0, z1 = float(kz[1]), float(kz[2])
        dz = z1 - z0
        chain.append(
            f"scale=3840:2160,zoompan=z='{z0:g}+({dz:g})*min(1\\,on/{max(1, nfr)})':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps={FPS}"
        )
    kp = re.search(r"kpan:(lr|rl)", fx)
    if kp:
        # Smooth pan across 1.2x zoom
        expr = f"(iw-ow)*min(1\\,n/{max(1, nfr)})" if kp[1] == "lr" else f"(iw-ow)*(1-min(1\\,n/{max(1, nfr)}))"
        chain.append(f"scale=2304:1296,crop=1920:1080:'{expr}':'(ih-oh)/2'")
    z = re.search(r"(?<![a-z])zoom:?([\d.]*)", fx)
    if z and not kz:
        zv = z[1] or "1.3"
        chain.append(f"crop=iw/{zv}:ih/{zv},scale=1920:1080")
    if "shake" in fx:
        chain.append("crop=1760:990:'(iw-ow)/2+sin(n*2.2)*24':'(ih-oh)/2+cos(n*2.8)*18',scale=1920:1080")
    return ("," + ",".join(chain)) if chain else ""


listing, mapping, t_out = [], [], 0.0
for f, a, b, sp, *fx in edl["pieces"]:
    fx = fx[0] if fx else ""
    nfr = round((b - a) / sp * FPS)
    d = nfr / FPS
    tag = (f"_{re.sub(r'[^a-zA-Z0-9._+-]', '_', fx)}" if fx else "") + ("" if edl.get("fill", True) else "_nofill")
    stem = Path(f.replace("@cut/", "cut_")).stem.replace(" ", "_")
    seg = TMP / f"p_{stem}_{a:.2f}_{b:.2f}_x{sp:g}{tag}.mp4"
    if not seg.exists():
        if f.startswith("@cut/"):
            src_path = CUTS_DIR / f.split("/", 1)[1]
            post_fx = build_fx(fx, nfr)
            vf = f"scale=1920:1080,setsar=1,setpts=(PTS-STARTPTS)/{sp},fps={FPS}{post_fx},format=yuv420p"
            af = (f"{atempo(sp)}," if sp != 1 else "") + \
                 f"afade=t=in:d=0.02,afade=t=out:st={max(0, d - 0.03):.3f}:d=0.03,apad,atrim=0:{d:.3f}"
            ff(["-ss", f"{a:.3f}", "-t", f"{b - a + 0.05:.3f}", "-i", str(src_path),
                "-filter_complex", f"[0:v]{vf}[v];[0:a]{af}[a]",
                "-map", "[v]", "-map", "[a]", "-frames:v", str(nfr), "-ar", "48000", "-ac", "2",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(seg)])
        elif f == "@freeze" or "freeze" in fx:
            src_path = SRC / (edl["freeze_src"] if f == "@freeze" else f)
            post_fx = build_fx(fx, nfr)
            vf = f"{FILL},loop=loop=-1:size=1,fps={FPS}{post_fx},format=yuv420p"
            ff(["-ss", f"{a:g}", "-i", str(src_path), "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "1:a", "-frames:v", str(nfr), "-t", f"{d:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(seg)])
        else:
            src_path = SRC / f
            post_fx = build_fx(fx, nfr)
            af = (f"{atempo(sp)},volume=0.4," if sp > 1 else f"{atempo(sp)}," if sp < 1 else "") + \
                 f"afade=t=in:d=0.02,afade=t=out:st={max(0, d - 0.03):.3f}:d=0.03,apad,atrim=0:{d:.3f}"
            vf = f"{FILL},setpts=(PTS-STARTPTS)/{sp},fps={FPS}{post_fx},format=yuv420p"
            ff(["-ss", f"{a:.3f}", "-t", f"{b - a + 0.1:.3f}", "-i", str(src_path),
                "-filter_complex", f"[0:v]{vf}[v];[0:a]{af}[a]",
                "-map", "[v]", "-map", "[a]", "-frames:v", str(nfr), "-ar", "48000", "-ac", "2",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-c:a", "aac", "-b:a", "192k", str(seg)])
    listing.append(f"file '{seg.as_posix()}'")
    mapping.append((f, a, b, sp, t_out, t_out + d))
    t_out += d

(TMP / "list.txt").write_text("\n".join(listing), encoding="utf-8")
body = TMP / "body.mp4"
ff(["-f", "concat", "-safe", "0", "-i", str(TMP / "list.txt"), "-c", "copy", str(body)])
json.dump(mapping, open(TMP / "mapping.json", "w", encoding="utf-8"), indent=0)
print(f"body {t_out:.1f}s ({t_out/60:.2f} min), {len(mapping)} pieces")


def to_out(f, s):
    if f == "@out":
        return s
    for g, a, b, sp, o0, o1 in mapping:
        if g == f and s <= b:
            return o0 + max(0.0, s - a) / sp
    raise ValueError(f"{f} @ {s}s is not in the edit")


items = [(name, to_out(f, t), dur, x, y, *opt) for name, f, t, dur, x, y, *opt in edl["overlays"]]
inputs, chain, last, mix = [], [], "[0:v]", ["[0:a]"]
for k, (name, t0, dur, x, y, *opt) in enumerate(sorted(items, key=lambda it: it[1])):
    ext = Path(name).suffix.lower()
    p = name if ext else f"mc-intro/ov/{name}.png"
    if ext == ".gif":
        inputs += ["-stream_loop", "-1", "-t", f"{dur:.2f}", "-i", p]
    elif ext == ".webm":
        inputs += ["-c:v", "libvpx-vp9", "-t", f"{dur:.2f}", "-i", p]
    else:
        inputs += ["-loop", "1", "-t", f"{dur:.2f}", "-framerate", str(FPS), "-i", p]
    fi = min(0.15, dur / 4)
    width = f",scale={opt[0]}:-1" if opt and opt[0] else ""
    pop = "" if re.match(r"hud|sp\d|tl_|sb_", Path(name).name) else ",scale=iw*min(1\\,0.7+t*2.5):-1:eval=frame"
    chain.append(f"[{k + 1}:v]format=rgba{width}{pop},fade=t=in:d={fi:.2f}:alpha=1,fade=t=out:st={dur - fi:.2f}:d={fi:.2f}:alpha=1,"
                 f"setpts=PTS-STARTPTS+{t0:.3f}/TB[o{k}]")
    chain.append(f"{last}[o{k}]overlay=x={x}:y={y}:eof_action=pass:enable='between(t,{t0:.3f},{t0 + dur:.3f})'[v{k}]")
    last = f"[v{k}]"
    if ext == ".webm" and has_audio(DST / p):
        chain.append(f"[{k + 1}:a]volume={opt[1] if len(opt) > 1 else 1},aresample=48000,adelay={round(t0 * 1000)}:all=1[m{k}]")
        mix.append(f"[m{k}]")

for k, (p, f, t, vol, *mx) in enumerate(edl.get("sfx", [])):
    inputs += ["-i", p]
    trim = f",atrim=0:{mx[0]},afade=t=out:st={max(0, mx[0] - 0.25)}:d=0.25" if mx else ""
    chain.append(f"[{len(items) + 1 + k}:a]volume={vol}{trim},aresample=48000,adelay={round(to_out(f, t) * 1000)}:all=1[s{k}]")
    mix.append(f"[s{k}]")

if len(mix) > 1:
    chain.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first[aout]")
    amap = ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
else:
    amap = ["-map", "0:a", "-c:a", "copy"]
if last == "[0:v]":
    chain.append("[0:v]null[vn]"); last = "[vn]"
graph = TMP / "graph.txt"
graph.write_text(";\n".join(chain), encoding="utf-8")
body_ov = TMP / "body_ov.mp4"
ff(["-i", str(body), *inputs, "-/filter_complex", str(graph), "-map", last, *amap,
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(body_ov)], cwd=DST)

ff(["-i", str(body_ov), "-c:v", "copy",
    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(OUT)])
print("->", OUT)
