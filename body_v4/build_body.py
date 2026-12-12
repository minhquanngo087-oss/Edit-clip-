# Dung BODY Ruby Says v4 tren may acer. Chay (KHONG -I vi can PIL):  python body_v4/build_body.py  (chuong nao khong doi thi lay cache)
# Cau truc giong build_hook_FINAL_v3i.py: canh (SEG) cache rieng, moi chuong dung hinh va tron tieng RIENG roi ghep.
# Sua 1 chuong -> chi chuong do dung lai. Noi dung (canh, thoai, SFX) nam o edl_body.py.
import subprocess, os, json, time, sys, hashlib
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import edl_body as E

RAW = f"{ROOT}/raw video"
SRC = {"A": f"{RAW}/2026-12-07 21-00-40.mp4", "B": f"{RAW}/2026-12-07 21-16-44.mp4",
       "C": f"{RAW}/2026-12-07 21-20-37.mp4", "D": f"{RAW}/2026-12-07 21-58-00.mp4"}
MEME = f"{ROOT}/meme"
MASHA = f"{HERE}/assets/masha_crop"
VOICE = f"{HERE}/voice"            # B01.mp3 ... (take da chon, tai tu dashboard)
TMP = f"{HERE}/tmp"
OUT = f"{HERE}/out"
FPS = 30
X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS)]
AAC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
SEG_CODE_VER = "b1"   # tang khi sua code hieu ung canh
SCARY = set(getattr(E, "SCARY", []))
os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)


def run(cmd, log=None):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(map(str, cmd))[:3000]); print(r.stderr[-3000:]); sys.exit(1)
    return r


def dur(f):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout.strip())


def h(*x):
    return hashlib.md5(repr(x).encode()).hexdigest()[:12]


def text_png(text, path, size=120, color=(255, 40, 40)):
    if os.path.exists(path): return path
    f = ImageFont.truetype("C:/Windows/Fonts/impact.ttf", size)
    l, t, r, b = f.getbbox(text)
    im = Image.new("RGBA", (r - l + 40, b - t + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - l, 20 - t), text, font=f, fill=color + (255,), stroke_width=8, stroke_fill=(0, 0, 0, 255))
    im.save(path); return path


# ---------------- canh ----------------
def seg_render(s):
    name, src, ss, slen, spd, z0, z1, shake, _st, fx, _keep, crop = s
    D = slen / spd
    out = f"{TMP}/seg_{name}_{h(SEG_CODE_VER, s[:8], s[9:], FPS, os.path.getsize(SRC[src]))}.mp4"
    if os.path.exists(out) and os.path.getsize(out) > 1000: return out, D
    pre = [f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}"] if crop else []
    pre.append("scale=1920:1080")
    if fx == "freeze":
        chain = pre + ["loop=loop=-1:size=1:start=0", f"fps={FPS}"]
    else:
        chain = pre + [f"setpts=(PTS-STARTPTS)/{spd}", f"fps={FPS}"]
    if fx == "slowblur": chain.append("tmix=frames=3")
    if z0 != 1.0 or z1 != 1.0 or shake:
        zon = f"({z0}+({z1}-{z0})*min(on/{FPS}/{D:.3f},1))"
        sx = f"+{shake}*sin(on/{FPS}*53)*sin(on/{FPS}*7+1)" if shake else ""
        sy = f"+{shake}*cos(on/{FPS}*47)*sin(on/{FPS}*5+2)" if shake else ""
        chain.append(f"zoompan=z='{zon}':x='iw/2-iw/zoom/2{sx}':y='ih/2-ih/zoom/2{sy}':d=1:s=1920x1080:fps={FPS}")
    if fx == "static":
        chain += ["eq=saturation=0.25:brightness=0.04", "noise=alls=95:allf=t+u",
                  "geq=lum='lum(X,Y)*(0.68+0.32*mod(Y\\,4)/3)':cb='cb(X,Y)':cr='cr(X,Y)'",
                  "rgbashift=rh=-14:bh=14", "drawbox=x=0:y='mod(t*2600,1080)':w=1920:h=70:color=white@0.28:t=fill"]
    if fx == "rgb": chain.append("rgbashift=rh=-8:bh=8")
    if fx == "flash": chain.append("eq=brightness='0.6*max(0,1-t/0.12)':eval=frame")
    if name in SCARY or fx in ("grain", "slowblur"):
        chain += ["noise=alls=18:allf=t+u", "vignette=PI/3.4"]
    chain.append("format=yuv420p")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{slen + 0.2:.3f}", "-i", SRC[src],
         "-vf", ",".join(chain), "-an", "-t", f"{D:.3f}", *X264, out])
    return out, D


def voice_file(vid):
    for ext in ("wav", "mp3"):
        p = f"{VOICE}/{vid}.{ext}"
        if os.path.exists(p): return p
    return None


def build_chapter(cname, segs):
    starts, files, t = {}, [], 0.0
    for s in segs:
        f, D = seg_render(s)
        starts[s[0]] = (t, D); files.append(f); t += D
    total = t
    lst = f"{TMP}/list_{cname}.txt"
    with open(lst, "w") as fh:
        for f in files: fh.write(f"file '{f}'\n")
    base = f"{TMP}/base_{cname}_{h(files)}.mp4"
    if not os.path.exists(base):
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

    def at(seg, off):
        return starts[seg][0] + off

    # ---- voice (lui neu de len cau truoc) ----
    warn, vfiles, vtimes, prev = [], [], [], 0.0
    for (seg, off, vid, vol) in [l for l in E.LINES if l[0] in starts]:
        f = voice_file(vid)
        if not f: warn.append(f"thieu voice {vid}"); continue
        st = max(at(seg, off), prev + 0.08)
        if st > at(seg, off) + 0.05: warn.append(f"{vid} lui {st - at(seg, off):.2f}s")
        d = dur(f); vfiles.append((f, st, vol)); vtimes.append((st, st + d)); prev = st + d
    if prev > total + 0.05: warn.append(f"voice cuoi vuot chuong {prev - total:.2f}s")

    # ---- hinh: sticker Masha + chu + meme ----
    ins, fc, last, idx = ["-i", base], [], "[0:v]", 1
    for s in segs:
        if not s[8]: continue
        a, D = starts[s[0]]
        ins += ["-loop", "1", "-t", f"{total:.2f}", "-i", f"{MASHA}/Masha_{s[8]}.png"]
        fc.append(f"[{idx}:v]scale=-1:640,format=rgba[s{idx}]")
        pop = f"+160*max(0\\,1-(t-{a:.3f})/0.18)"
        sh = min(s[7], 12)
        x = f"-50+{sh}*sin(t*61)" if sh else "-50+8*sin(t*3)"
        y = f"H-h+70+{sh}*cos(t*57){pop}" if sh else f"H-h+70+14*sin(t*6){pop}"
        fc.append(f"{last}[s{idx}]overlay=x='{x}':y='{y}':enable='between(t,{a:.3f},{a + D:.3f})'[v{idx}]")
        last = f"[v{idx}]"; idx += 1
    for (seg, off, d, txt, color) in [x for x in getattr(E, "TEXTS", []) if x[0] in starts]:
        p = text_png(txt, f"{TMP}/txt_{h(txt, color)}.png", 130, color)
        a = at(seg, off)
        ins += ["-loop", "1", "-t", f"{total:.2f}", "-i", p]
        fc.append(f"{last}[{idx}:v]overlay=x='W-w-170':y='150-90*max(0\\,1-(t-{a:.3f})/0.15)':enable='between(t,{a:.3f},{a + d:.3f})'[v{idx}]")
        last = f"[v{idx}]"; idx += 1
    for (seg, off, d, mf, mh, side) in [x for x in getattr(E, "MEMES", []) if x[0] in starts]:
        a = at(seg, off)
        ins += ["-c:v", "libvpx-vp9", "-itsoffset", f"{a:.3f}", "-i", f"{MEME}/clip/{mf}.webm"]
        fc.append(f"[{idx}:v]scale=-1:{mh},format=rgba[m{idx}]")
        mx = "W-w+40" if side == "R" else "(W-w)/2"
        fc.append(f"{last}[m{idx}]overlay=x='{mx}+12*sin(t*8)':y='H-h+5+14*sin(t*10)':eof_action=pass:enable='between(t,{a:.3f},{a + d:.3f})'[v{idx}]")
        last = f"[v{idx}]"; idx += 1
    fc.append(f"{last}format=yuv420p[vout]")
    hv = h(fc, ins)
    vfile = f"{TMP}/v_{cname}_{hv}.mp4"
    if not os.path.exists(vfile):
        open(f"{TMP}/fc_v_{cname}.txt", "w").write(";\n".join(fc))
        run(["ffmpeg", "-v", "error", "-y", *ins, "-/filter_complex", f"{TMP}/fc_v_{cname}.txt", "-map", "[vout]",
             "-t", f"{total:.3f}", *X264, vfile])

    # ---- tieng: game (duck khi co voice) + voice + SFX ----
    ins, fc, idx, game, vo, sf = [], [], 0, [], [], []
    for s in segs:
        name, src, ss, slen, spd, *_r = s
        keep = s[10]
        a, D = starts[name]
        if not keep or s[9] == "freeze": continue
        ins += ["-ss", f"{ss:.3f}", "-t", f"{slen:.3f}", "-i", SRC[src]]
        tempo = "" if spd == 1.0 else f",asetrate=48000*{spd},aresample=48000"  # quay cham -> tieng tram xuong (rung ron)
        fc.append(f"[{idx}:a]aresample=48000{tempo},afade=t=in:d=0.03,afade=t=out:st={max(D - 0.06, 0):.3f}:d=0.06,"
                  f"adelay={int(a * 1000)}:all=1,volume={keep if isinstance(keep, float) else 0.9}[a{idx}]")
        game.append(f"[a{idx}]"); idx += 1
    for (f, st, vol) in vfiles:
        ins += ["-i", f]
        fc.append(f"[{idx}:a]aresample=48000,adelay={int(st * 1000)}:all=1,volume={vol * 1.5:.2f}[a{idx}]"); vo.append(f"[a{idx}]"); idx += 1
    for (seg, off, f, vol, mx) in [x for x in E.SFX if x[0] in starts]:
        ins += ["-i", f"{MEME}/sfx/{f}"]
        fc.append(f"[{idx}:a]aresample=48000,atrim=0:{mx},afade=t=out:st={max(mx - 0.15, 0):.2f}:d=0.15,"
                  f"adelay={int(at(seg, off) * 1000)}:all=1,volume={vol * 0.7:.2f}[a{idx}]"); sf.append(f"[a{idx}]"); idx += 1
    ins += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    sil = f"[{idx}:a]"; idx += 1
    duck = "+".join(f"between(t,{a - 0.15:.2f},{b + 0.15:.2f})" for a, b in vtimes) or "0"
    mixes = [sil]
    if game:
        fc.append(f"{''.join(game)}amix=inputs={len(game)}:normalize=0,volume='if({duck},0.22,1)':eval=frame[game]"); mixes.append("[game]")
    if vo: fc.append(f"{''.join(vo)}amix=inputs={len(vo)}:normalize=0[voice]"); mixes.append("[voice]")
    if sf: fc.append(f"{''.join(sf)}amix=inputs={len(sf)}:normalize=0[sfx]"); mixes.append("[sfx]")
    fc.append(f"{''.join(mixes)}amix=inputs={len(mixes)}:normalize=0,alimiter=limit=0.89:level=false,atrim=0:{total:.3f}[aout]")
    ha = h(fc, ins, [os.path.getsize(f) for f, _, _ in vfiles])
    afile = f"{TMP}/a_{cname}_{ha}.m4a"
    if not os.path.exists(afile):
        open(f"{TMP}/fc_a_{cname}.txt", "w").write(";\n".join(fc))
        run(["ffmpeg", "-v", "error", "-y", *ins, "-/filter_complex", f"{TMP}/fc_a_{cname}.txt", "-map", "[aout]",
             "-t", f"{total:.3f}", *AAC, afile])
    out = f"{TMP}/chap_{cname}_{h(vfile, afile)}.mp4"
    if not os.path.exists(out):
        run(["ffmpeg", "-v", "error", "-y", "-i", vfile, "-i", afile, "-map", "0:v", "-map", "1:a", "-c", "copy", out])
    return out, total, warn, {k: round(v[0], 2) for k, v in starts.items()}


def main():
    t0 = time.time()
    hook = f"{TMP}/hook_norm.mp4"
    if not os.path.exists(hook):
        run(["ffmpeg", "-v", "error", "-y", "-i", f"{HERE}/assets/Ruby_Hook_v3i_preview_nhe.mp4", "-vf", "fps=30,format=yuv420p",
             *X264, *AAC, hook])
    parts, report, T = [hook], {}, dur(hook)
    for cname, segs in E.CHAPTERS:
        f, d, warn, st = build_chapter(cname, segs)
        parts.append(f)
        report[cname] = {"start_in_video": round(T, 1), "len": round(d, 1), "warn": warn}
        print(f"{cname:12s} {T // 60:.0f}:{T % 60:04.1f}  dai {d:5.1f}s  {'; '.join(warn)}", flush=True)
        T += d
    with open(f"{TMP}/final_list.txt", "w") as fh:
        for f in parts: fh.write(f"file '{f}'\n")
    full = f"{OUT}/Ruby_Says_v4_full.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/final_list.txt", "-c", "copy", "-movflags", "+faststart", full])
    report["_total"] = round(T, 1); report["_render_s"] = round(time.time() - t0, 1)
    json.dump(report, open(f"{OUT}/report.json", "w"), indent=1)
    print(f"TONG {T // 60:.0f}:{T % 60:04.1f}  render {time.time() - t0:.0f}s -> {full}")


if __name__ == "__main__":
    main()
