# Dung HOOK Ruby Says v3 (25s) - chay: python3 -I scripts/build_hook.py  (tu thu muc Ruby_work)
import subprocess, os, json, time, shutil, sys
import numpy as np

W = os.path.expanduser("~/Downloads/Ruby_work")
DL = os.path.expanduser("~/Downloads")
SRC = {"A": f"{DL}/2026-12-07 21-00-40.mp4", "C": f"{DL}/2026-12-07 21-20-37.mp4", "D": f"{DL}/2026-12-07 21-58-00.mp4"}
MEME = f"{W}/meme/meme"
MASHA = f"{W}/assets/masha_crop"
TMP = f"{W}/out/hook_tmp"
VOICE = f"{W}/voice_hook"          # L01.wav..L10.wav (take da chon); thieu thi dung giong tam macOS 'say'
OUT = f"{W}/out/Ruby_Hook_v3_preview.mp4"
FPS = 30
os.makedirs(TMP, exist_ok=True); os.makedirs(VOICE, exist_ok=True)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd)); print(r.stderr[-3000:]); sys.exit(1)
    return r

def dur(f):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).stdout.strip())

# ---------------- THOAI HOOK (10 cau Quan da duyet) ----------------
LINES = [  # (bat dau, cau, volume) - take Studio doan 103-112 (doan 106, 110 tao lai lan 2)
    (0.15, "Wait... why is she looking right at me?!", 1.0),
    (3.12, "Nope! Nope, nope, nope!", 1.0),
    (4.76, "This cute little TV girl wants to play a game!", 1.0),
    (7.76, "Ruby says touch the rubber frog? Easy!", 1.0),
    (10.96, "Wait, that's a strike?! I didn't even move!", 1.0),
    (14.21, "Uh... why did the lights just turn off?", 1.0),
    (16.72, "Something just walked behind me... I heard it!", 1.0),
    (19.31, "Wait... who's standing by the fridge?!", 1.0),
    (21.81, "Three strikes... and something really bad happens.", 1.0),
    (25.33, "Can I beat her game? Stick around and see!", 1.0),
]

# (ten, nguon, src_start, src_len, toc_do, zoom_tu, zoom_den, rung, sticker, hieu_ung, giu_tieng_game, crop_vung)
SEG = [
    ("ruby_scream", "D", 433.32, 1.78, 1.00, 1.05, 1.30, 10, "So hai", "rgb", False, None),    # D 7:13.3 Ruby meo mat nhin thang -> "she"
    ("static1", "C", 348.40, 0.40, 1.00, 1.05, 1.10, 0, None, "bars", False, None),         # TV re re
    ("jumpscare", "C", 348.35, 1.45, 0.63, 1.00, 1.35, 14, "Hot hoang", "flash", False, None),  # C 5:48.35 quai lao ra
    ("ruby_wave", "D", 80.75, 0.80, 0.50, 1.05, 1.30, 0, "Men mo", "", False, None),           # D 1:20.75 Ruby chao
    ("ruby_arms", "D", 87.50, 1.30, 1.00, 1.10, 1.25, 0, "Men mo", "", False, None),           # D 1:27.5 Ruby gio tay
    ("static2", "D", 281.20, 0.30, 1.00, 1.05, 1.05, 0, None, "static", False, None),
    ("frog_cmd", "D", 281.20, 1.30, 1.00, 1.05, 1.25, 0, "Khich le", "", False, None),         # D 4:41.2 "Ruby says, touch the rubber frog"
    ("frog", "D", 293.90, 1.00, 0.55, 1.05, 1.45, 0, "Khich le", "", False, None),             # D 4:53.9 con ech trong bon tam
    ("strike1", "C", 560.45, 2.25, 1.00, 1.05, 1.30, 8, "Kho tin", "", False, None),           # C 9:20.45 XXX + ngon cai xuong
    ("m1", "M1", 0, 1.00, 1.00, 1.00, 1.15, 6, None, "", False, None),                         # meme toan man Masha
    ("lights_off", "D", 570.00, 2.60, 1.00, 1.00, 1.25, 4, "Cang thang", "", False, None),     # D 9:29.3 tat den, me goi
    ("static3", "D", 572.00, 0.30, 1.00, 1.05, 1.05, 0, None, "static", False, None),
    ("monster_walk", "D", 684.15, 1.45, 1.00, 1.05, 1.25, 8, "Lo lang", "", False, None),      # D 11:24 quai di ngang gam ban
    ("door", "D", 428.00, 0.65, 0.80, 1.00, 1.15, 0, "Lo lang", "", False, None),              # D 7:07.7 cua mo
    ("shadow_girl", "A", 225.20, 0.60, 0.30, 1.00, 1.25, 5, "So hai", "slowblur", False, (40, 440, 640, 360)),  # A 3:45.2 bong den canh tu lanh
    ("static4", "D", 805.00, 0.30, 1.00, 1.05, 1.05, 0, None, "static", False, None),
    ("xxx", "D", 805.00, 1.42, 1.00, 1.10, 1.35, 8, "So hai", "", False, None),               # D 13:25 du 3 strike
    ("look_behind", "D", 608.60, 1.00, 0.85, 1.05, 1.40, 12, "Chong mat", "flash", False, None),  # D 10:08.6 "Look behind you"
    ("dark_ruby", "D", 305.60, 0.90, 1.00, 1.20, 1.45, 6, "Cang thang", "rgb", False, None),   # D 5:05.6 Ruby xam
    ("static5", "D", 603.40, 0.40, 1.00, 1.05, 1.10, 0, None, "bars", False, None),
    ("end_grin", "D", 603.40, 0.10, 0.037, 1.00, 1.12, 0, "Cuoi guong", "freeze", False, (480, 140, 1280, 720)),  # D 10:03.4 Ruby cuoi gian 2.7s
]

MI = "../../sfx_mi/"  # SFX tai tu Myinstants (Ruby_work/sfx_mi)
SFX = [  # (giay, file tu meme/meme hoac MI, volume, cat_toi_da_giay)
    (0.00, MI+"sudden-shocking-suspense.mp3", 0.7, 1.7), (0.05, MI+"glitch-sound-scary-mp3.mp3", 0.5, 1.2),
    (1.78, MI+"tv-static-01_JiDpu1n.mp3", 0.6, 0.4), (1.80, MI+"error-glitch.mp3", 0.5, 0.4),
    (2.18, MI+"bass-impact.mp3", 1.0, 2.0), (3.20, MI+"dramatic-boomer.mp3", 0.75, 1.3), (3.60, MI+"thud-sfx.mp3", 0.6, 0.4),
    (4.48, MI+"anime-pop-sfx.mp3", 0.5, 0.8), (4.50, MI+"transition-whoosh.mp3", 0.3, 0.8),
    (6.08, MI+"pop_7e9Is8L.mp3", 0.6, 0.3), (7.38, MI+"tv-static-01_JiDpu1n.mp3", 0.55, 0.3),
    (7.68, MI+"fast-whoosh.mp3", 0.45, 1.0), (8.98, MI+"camera-whoosh-02.mp3", 0.4, 1.0), (9.80, "sfx/sfx_squeak_toy.mp3", 0.6, 0.8),
    (10.30, "sfx/ding.mp3", 0.3, 1.0), (11.80, "sfx/sfx_what.mp3", 0.8, 1.0),
    (10.80, "sfx/sfx_wrong_buzzer.mp3", 0.7, 1.0), (10.82, MI+"cinematic-thud.mp3", 0.5, 1.5),
    (13.03, MI+"fast-whoosh.mp3", 0.45, 0.6), (13.05, MI+"vine-boom.mp3", 0.8, 1.2),
    (14.05, MI+"riser-suspense.mp3", 0.4, 1.4),
    (15.40, MI+"168860__orginaljun__light-switch-01.mp3", 0.9, 0.2), (15.45, MI+"generator-power-down.mp3", 0.7, 1.5),
    (16.65, MI+"tv-static-01_JiDpu1n.mp3", 0.6, 0.3),
    (16.95, MI+"horror-heartbeats.mp3", 0.8, 2.0), (17.40, MI+"footsteps.mp3", 0.6, 1.4),
    (18.55, MI+"z-horror-door-creak.mp3", 0.6, 0.8), (19.20, MI+"dramatic-impact-2.mp3", 0.8, 1.2),
    (20.30, MI+"ghostly-sound.mp3", 0.45, 1.0),
    (21.20, MI+"tv-static-01_JiDpu1n.mp3", 0.55, 0.3),
    (21.50, "sfx/sfx_wrong_buzzer.mp3", 0.5, 1.0), (21.52, MI+"bass-impact.mp3", 0.6, 1.5),
    (22.92, MI+"dramatic-boomer.mp3", 0.9, 1.3), (22.94, "sfx/sfx_horror_sting.mp3", 0.5, 1.5),
    (24.10, MI+"tv-static-01_JiDpu1n.mp3", 0.6, 0.9),
    (25.00, MI+"glitch-transition.mp3", 0.5, 0.6), (25.00, MI+"tv-static-01_JiDpu1n.mp3", 0.6, 0.4),
    (25.40, MI+"pop_7e9Is8L.mp3", 0.8, 0.3),
    (26.20, MI+"creepy-church-death-bell.mp3", 0.35, 1.6), (27.75, MI+"anime-pop-sfx.mp3", 0.45, 0.4),
]
import glob as _g
_m = sorted(_g.glob(f"{W}/music/hook_*.mp3") + _g.glob(f"{W}/music/hook_*.wav"))
MUSIC = _m[0] if _m else f"{MEME}/music_test/TEST_preview_The_Unknown.mp3"   # bo file Epidemic vao Ruby_work/music/ la tu dung; khong co thi dung NHAC TAM

def speedlines_png(path):
    w, h = 1920, 1080
    y, x = np.mgrid[0:h, 0:w]
    ang = np.arctan2(y - h / 2, x - w / 2)
    r = np.hypot(y - h / 2, x - w / 2)
    rays = (np.sin(ang * 36) > 0.55) & (r > 260)
    img = np.zeros((h, w, 3), np.uint8)
    img[:] = (255, 214, 60)
    img[rays] = (255, 255, 255)
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-i", "-", path], input=img.tobytes())
    assert p.returncode == 0

SEG_CODE_VER = "v3"
M1_CLIP = "animal_shocked_gorilla"  # meme dong toan man (canh m1)  # tang khi sua code hieu ung canh de bo cache

def seg_render(i, s):
    import hashlib
    name, src, ss, slen, spd, z0, z1, shake, _, fx, _, crop = s
    D = slen / spd
    key = hashlib.md5(repr((SEG_CODE_VER, s[:8], s[9:], FPS, M1_CLIP if src == "M1" else "")).encode()).hexdigest()[:12]
    out = f"{TMP}/seg_{name}_{key}.mp4"
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        return out, D  # cache: canh khong doi
    zexpr = f"({z0}+({z1}-{z0})*min(t/{D:.3f},1))"
    pre = []
    if crop:
        cx, cy, cw, ch = crop
        pre.append(f"crop={cw}:{ch}:{cx}:{cy}")
    pre.append("scale=1920:1080")
    if fx == "freeze":
        pre = [f"crop={crop[2]}:{crop[3]}:{crop[0]}:{crop[1]}", "scale=1920:1080", "loop=loop=-1:size=1:start=0"]
        chain = pre + [f"fps={FPS}"]
    else:
        chain = pre + [f"setpts=(PTS-STARTPTS)/{spd}", f"fps={FPS}"]
    if fx == "slowblur":
        chain.append("tmix=frames=3")
    # push-in (+ rung)
    # zoom tu TAM khung (zoompan theo so khung 'on'), + rung nhe
    zon = f"1.04*({z0}+({z1}-{z0})*min(on/{FPS}/{D:.3f},1))"
    sx = f"+{shake}*sin(on/{FPS}*53)*sin(on/{FPS}*7+1)" if shake else ""
    sy = f"+{shake}*cos(on/{FPS}*47)*sin(on/{FPS}*5+2)" if shake else ""
    chain += [f"zoompan=z='{zon}':x='iw/2-iw/zoom/2{sx}':y='ih/2-ih/zoom/2{sy}':d=1:s=1920x1080:fps={FPS}"]
    if fx == "glitch":
        chain += ["rgbashift=rh=-28:bh=28:gv=10", "noise=alls=70:allf=t", "hue=s=2.2", "eq=contrast=1.5"]
    if fx == "bars":  # vach mau TV (smpte) nhieu nhu hook mau
        pass
    if fx == "static":  # TV re re: nhieu tuyet + scanline + lech mau + vach quet
        chain += ["eq=saturation=0.25:brightness=0.04", "noise=alls=95:allf=t+u",
                  "geq=lum='lum(X,Y)*(0.68+0.32*mod(Y\\,4)/3)':cb='cb(X,Y)':cr='cr(X,Y)'",
                  "rgbashift=rh=-14:bh=14", "drawbox=x=0:y='mod(t*2600,1080)':w=1920:h=70:color=white@0.28:t=fill"]
    if fx == "rgb":
        chain += ["rgbashift=rh=-8:bh=8"]
    if fx == "flash":
        chain += [f"eq=brightness='0.6*max(0,1-t/0.12)':eval=frame"]
    if name in ("shadow_girl", "look_behind", "jumpscare"):
        chain += ["vignette=PI/4"]
    if name in ("jumpscare", "ruby_scream", "lights_off", "shadow_girl", "monster_walk", "door", "xxx", "look_behind", "dark_ruby"):
        # nhieu hat kinh di: film grain + vignette toi + nhap nhay sang nhe
        chain += ["noise=alls=22:allf=t+u", "vignette=PI/3.2", "eq=brightness='-0.02+0.025*sin(t*37)':eval=frame"]
    chain += ["format=yuv420p"]
    if fx == "bars":
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"smptehdbars=s=1920x1080:r={FPS}:d={D:.3f}",
             "-vf", "noise=alls=45:allf=t+u,rgbashift=rh=-18:bh=18:gv=6,drawbox=x=0:y='mod(t*3000,1080)':w=1920:h=90:color=white@0.35:t=fill,format=yuv420p",
             "-t", f"{D:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", str(FPS), out])
        return out, D
    if src == "M1":
        bg = f"{TMP}/speed.png"
        if not os.path.exists(bg): speedlines_png(bg)
        fc = (f"[0:v]loop=loop=-1:size=1,fps={FPS},zoompan=z='{z0}+({z1}-{z0})*min(on/{FPS}/{D:.3f},1)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps={FPS}[b];"
              f"[1:v]scale=-1:1000,format=rgba[m];[b][m]overlay=x='(W-w)/2+10*sin(t*40)':y='H-h+20+10*sin(t*30)':shortest=0:eof_action=repeat,format=yuv420p[v]")
        run(["ffmpeg", "-v", "error", "-y", "-i", bg, "-an", "-c:v", "libvpx-vp9", "-i", f"{MEME}/clip/{M1_CLIP}.webm", "-filter_complex", fc,
             "-map", "[v]", "-t", f"{D:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", str(FPS), out])
    else:
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{slen + 0.2:.3f}", "-i", SRC[src],
             "-vf", ",".join(chain), "-an", "-t", f"{D:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
             "-r", str(FPS), out])
    return out, D

def main():
    t0 = time.time()
    # 1) canh
    starts, segfiles, t = [], [], 0.0
    for i, s in enumerate(SEG):
        f, D = seg_render(i, s)
        starts.append(t); segfiles.append(f); t += D
    total = t
    with open(f"{TMP}/list.txt", "w") as fh:
        for f in segfiles: fh.write(f"file '{f}'\n")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/list.txt", "-c", "copy", f"{TMP}/base.mp4"])

    # 2) voice
    vfiles, vtimes, prev_end, warn = [], [], 0, []
    for k, (st, text, vol) in enumerate(LINES, 1):
        real = None
        for ext in ("wav", "mp3"):
            p = f"{VOICE}/L{k:02d}.{ext}"
            if os.path.exists(p): real = p
        if not real:
            real = f"{TMP}/say_L{k:02d}.aiff"
            run(["say", "-v", "Samantha", "-r", "190", "-o", real, text])
        d = dur(real)
        st2 = max(st, prev_end + 0.05)
        if st2 > st + 0.01: warn.append(f"L{k:02d} lui {st2 - st:.2f}s vi cau truoc dai")
        vfiles.append((real, st2, vol)); vtimes.append((st2, st2 + d)); prev_end = st2 + d
    if prev_end > total: warn.append(f"voice cuoi vuot {prev_end - total:.2f}s")

    # 3) tieng game (chi canh toc do thuong, tat khi co voice)
    ga = []
    for i, s in enumerate(SEG):
        name, src, ss, slen, spd, *_ , keep, _c = s
        D = slen / spd
        if keep and src in SRC and spd == 1.0:
            ga.append((SRC[src], ss, D, starts[i]))
    mute = "+".join(f"between(t,{a - 0.1:.2f},{b + 0.1:.2f})" for a, b in vtimes)

    # 4) overlay + audio
    inputs = ["-i", f"{TMP}/base.mp4"]
    fc, last, idx = [], "[0:v]", 1
    stick_h = 700  # to nhu hook mau (~60% khung), tran mep trai/duoi
    for i, s in enumerate(SEG):
        st_name = s[8]
        if not st_name: continue
        a, b = starts[i], starts[i] + s[3] / s[4]
        h = 740 if s[0] == "end_grin" else stick_h
        shake = s[7]
        inputs += ["-loop", "1", "-t", f"{total:.2f}", "-i", f"{MASHA}/Masha_{st_name}.png"]
        # lac lu (xoay nhe) lien tuc
        fc.append(f"[{idx}:v]scale=-1:{h},format=rgba[s{idx}]")
        pop = f"+160*max(0,1-(t-{a:.3f})/0.18)"  # troi len khi doi bieu cam
        x = f"-60+{min(shake, 12)}*sin(t*61)" if shake else "-60+8*sin(t*3)"
        y = f"H-h+80+{min(shake, 12)}*cos(t*57){pop}" if shake else f"H-h+80+14*sin(t*6){pop}"
        # pop-in nho khi doi bieu cam
        fc.append(f"{last}[s{idx}]overlay=x='{x}':y='{y}':enable='between(t,{a:.3f},{b:.3f})'[v{idx}]")
        last = f"[v{idx}]"; idx += 1
    # STRIKE 1 + meme phu tach nen goc phai (shocked_cat) luc strike
    si = [i for i, s in enumerate(SEG) if s[0] == "strike1"][0]
    a, b = starts[si], starts[si] + SEG[si][3]
    inputs += ["-loop", "1", "-t", f"{total:.2f}", "-i", f"{W}/assets/text/strike1.png"]
    fc.append(f"{last}[{idx}:v]overlay=x=(W-w)/2:y=40:enable='between(t,{a + 0.15:.3f},{b:.3f})'[v{idx}]"); last = f"[v{idx}]"; idx += 1
    # meme dong (webm) chong o BUOC 2 de tranh ffmpeg bi ket
    MEMES = [(a + 1.0, "shocked_cat", 860, "(W-w)/2", 0.95)] + [(mt, mf, 760, "W-w+50", 1.1) for mt, mf in [(15.45, "dog_scared"), (21.55, "crying_cat")]]
    fc.append(f"{last}format=yuv420p[vout]")

    # audio
    gl = []
    for (f, ss, D, at) in ga:
        inputs += ["-ss", f"{ss:.3f}", "-t", f"{D:.3f}", "-i", f]
        fc.append(f"[{idx}:a]aresample=48000,afade=t=in:d=0.03,afade=t=out:st={D - 0.05:.3f}:d=0.05,adelay={int(at * 1000)}:all=1,volume=0.75[a{idx}]"); gl.append(f"[a{idx}]"); idx += 1
    if gl:
        fc.append(f"{''.join(gl)}amix=inputs={len(gl)}:normalize=0,volume='if({mute},0,1)':eval=frame[game]")
    vo = []
    for (f, st, vol) in vfiles:
        inputs += ["-i", f]
        fc.append(f"[{idx}:a]aresample=48000,adelay={int(st * 1000)}:all=1,volume={vol * 1.6:.2f}[a{idx}]"); vo.append(f"[a{idx}]"); idx += 1
    sf = []
    for (st, f, vol, mx) in SFX:
        inputs += ["-i", os.path.normpath(f"{MEME}/{f}")]
        fc.append(f"[{idx}:a]aresample=48000,atrim=0:{mx},afade=t=out:st={max(mx - 0.15, 0):.2f}:d=0.15,adelay={int(st * 1000)}:all=1,volume={vol * 0.7:.2f}[a{idx}]"); sf.append(f"[a{idx}]"); idx += 1
    inputs += ["-ss", "88" if "/music/hook_" in MUSIC else "20", "-t", f"{total:.2f}", "-i", MUSIC]  # They Walk among Us: lay doan 1:28-1:58
    vstr = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in vtimes)
    fc.append(f"[{idx}:a]aresample=48000,loudnorm=I=-16:TP=-2,afade=t=in:d=0.4,afade=t=out:st={total - 0.8:.2f}:d=0.8,volume='if({vstr},0.55,0.85)':eval=frame[mus]"); idx += 1
    fc.append(f"{''.join(vo)}amix=inputs={len(vo)}:normalize=0[voice]")
    fc.append(f"{''.join(sf)}amix=inputs={len(sf)}:normalize=0[sfx]")
    fc.append(f"[voice][sfx]{'[game]' if gl else ''}[mus]amix=inputs={4 if gl else 3}:normalize=0,alimiter=limit=0.89:level=false,atrim=0:{total:.3f}[aout]")

    with open(f"{TMP}/fc.txt", "w") as fh: fh.write(";\n".join(fc))
    final_cmd = (["ffmpeg", "-v", "warning", "-stats", "-y", *inputs, "-filter_complex_script", f"{TMP}/fc.txt", "-map", "[vout]", "-map", "[aout]",
         "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", f"{TMP}/pre.mp4"])
    json.dump(final_cmd, open(f"{TMP}/cmd.json", "w"))
    if os.environ.get("DUMP_ONLY"): sys.exit(0)
    # ffmpeg bi deadlock khi chay hinh + tieng trong 1 lenh voi ~70 input -> tach 2 lenh roi ghep
    vid = [l for l in fc if ":a]" not in l and "[aout]" not in l and not l.startswith("[voice]") and "amix" not in l and "[a" not in l.split("]")[0]]
    aud = [l for l in fc if l not in vid]
    open(f"{TMP}/fc_v.txt", "w").write(";\n".join(vid)); open(f"{TMP}/fc_a.txt", "w").write(";\n".join(aud))
    base_in = ["ffmpeg", "-v", "warning", "-stats", "-y", *inputs]
    import hashlib
    hv = hashlib.md5((";".join(vid) + repr(inputs) + repr(segfiles)).encode()).hexdigest()[:12]
    ha = hashlib.md5((";".join(aud) + repr(inputs)).encode()).hexdigest()[:12]
    vfile, afile = f"{TMP}/v_{hv}.mp4", f"{TMP}/a_{ha}.m4a"
    if not os.path.exists(vfile):
      _r = subprocess.run(base_in + ["-filter_complex_script", f"{TMP}/fc_v.txt", "-map", "[vout]", "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium",
                         "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), vfile], stderr=open(f"{TMP}/final.log", "w"))
      assert _r.returncode == 0, "hinh loi, xem final.log"
    if not os.path.exists(afile):
      _r = subprocess.run(base_in + ["-filter_complex_script", f"{TMP}/fc_a.txt", "-map", "[aout]", "-t", f"{total:.3f}", "-c:a", "aac", "-b:a", "192k", afile],
                        stderr=open(f"{TMP}/final_a.log", "w"))
      assert _r.returncode == 0, "tieng loi, xem final_a.log"
    run(["ffmpeg", "-v", "error", "-y", "-i", vfile, "-i", afile, "-map", "0:v", "-map", "1:a", "-c", "copy", f"{TMP}/pre.mp4"])
    # BUOC 2: chong meme dong (to, nhuc nhich): giua = focus, ben phai = doi xung Masha
    ins, f2, lst = ["-i", f"{TMP}/pre.mp4"], [], "[0:v]"
    for k, (mt, mf, mh, mx, md) in enumerate(MEMES, 1):
        ins += ["-c:v", "libvpx-vp9", "-itsoffset", f"{mt:.3f}", "-i", f"{MEME}/clip/{mf}.webm"]
        f2.append(f"[{k}:v]scale=-1:{mh},format=rgba[m{k}]")
        f2.append(f"{lst}[m{k}]overlay=x='{mx}+12*sin(t*8)':y='H-h+5+14*sin(t*10)':eof_action=pass:enable='between(t,{mt:.3f},{mt + md:.3f})'[w{k}]"); lst = f"[w{k}]"
    f2.append(f"{lst}format=yuv420p[vout]")
    _r = subprocess.run(["ffmpeg", "-v", "warning", "-stats", "-y", *ins, "-filter_complex", ";".join(f2), "-map", "[vout]", "-map", "0:a",
                         "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", str(FPS), "-c:a", "copy", "-movflags", "+faststart", OUT],
                        stderr=open(f"{TMP}/final2.log", "w"))
    assert _r.returncode == 0, "buoc 2 loi, xem final2.log"
    el = time.time() - t0
    info = {"total": round(total, 2), "render_s": round(el, 1), "seg_starts": [round(x, 2) for x in starts],
            "voice": [(os.path.basename(f), round(st, 2)) for f, st, _ in vfiles], "warn": warn}
    print(json.dumps(info, indent=1))
    json.dump(info, open(f"{TMP}/info.json", "w"), indent=1)

if __name__ == "__main__":
    main()
