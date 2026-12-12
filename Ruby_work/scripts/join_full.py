# Ghep HOOK + BODY roi chong MEME o BUOC CUOI (Quan 2026-12-09: ghep hook truoc, chong meme sau cung)
# chay: python scripts/join_full.py   (sau build_body.py)
# Luu y: KHONG noi bang `-c copy` roi cat -ss (pts bi trung -> roi/lech khung). Noi bang concat demuxer + fps=30 tai ma hoa 1 lan.
import subprocess, os, json, re, sys
# Quan 2026-12-10 (toi uu toc do): ma hoa GPU AMD (h264_amf) thay libx264 -> nhanh ~2x, SSIM 0.992 so voi x264; ban 360p chi lam khi chay them --preview
GPU17 = ["-c:v", "h264_amf", "-quality", "speed", "-rc", "cqp", "-qp_i", "16", "-qp_p", "18", "-qp_b", "20"]
GPU20 = ["-c:v", "h264_amf", "-quality", "speed", "-rc", "cqp", "-qp_i", "18", "-qp_p", "20", "-qp_b", "22"]
from concurrent.futures import ThreadPoolExecutor
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEME = os.path.join(os.path.dirname(W), "meme")
HOOK = f"{W}/out/Ruby_Hook_v3b_khi_khong_nen.mp4"
TMP = f"{W}/out_body/tmp"
FULLN, FULLA = f"{TMP}/full_chuan.mp4", f"{TMP}/full_audio.wav"
OUT, OUT_L = f"{W}/out_body/Ruby_Says_FULL_v8.mp4", f"{W}/out_body/Ruby_Says_FULL_v8_xem_thu_20MB.mp4"   # v5 (2026-12-10): giu nguyen v4 va 1210.mp4
def run(c):
    r = subprocess.run(c, capture_output=True, text=True); assert r.returncode == 0, r.stderr[-2000:]
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
hd = dur(HOOK)
# buoc 1a: hinh = hook + cac canh body (lv.txt), chuan hoa 30fps
segs = [re.match(r"file '(.*)'", l).group(1) for l in open(f"{TMP}/lv.txt") if l.strip()]
open(f"{TMP}/join_list.txt", "w").write(f"file '{HOOK}'" + chr(10) + "".join(f"file '{x}'" + chr(10) for x in segs))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/join_list.txt", "-an", "-vf", "fps=30,format=yuv420p",
     *GPU17, FULLN])
# buoc 1b: tieng = hook + audio body
run(["ffmpeg", "-v", "error", "-y", "-i", HOOK, "-i", f"{TMP}/audio.m4a", "-filter_complex",
     "[0:a]aformat=sample_rates=48000:channel_layouts=stereo[a0];[1:a]aformat=sample_rates=48000:channel_layouts=stereo[a1];[a0][a1]concat=n=2:v=0:a=1[a]",
     "-map", "[a]", "-c:a", "pcm_s16le", FULLA])
total = dur(FULLN)
# buoc 2: chong meme (cuoi cung), chia ~100s/doan, chay song song
memes = [(mf, mt + hd, md, pos, disco) for mf, mt, md, pos, disco in json.load(open(f"{TMP}/info.json"))["memes"]]
cuts, t = [0.0], 0.0
while t < total - 60:
    t += 100.0
    for mf, mt, md, pos, disco in memes:   # khong cat ngang meme
        if mt - 0.5 < t < mt + md + 0.5: t = mt + md + 0.5
    cuts.append(round(t * 30) / 30)
cuts = [c for c in cuts if c < total - 10] + [total]
def part(ci):
    c0, c1 = cuts[ci], cuts[ci + 1]
    ms = [m for m in memes if c0 <= m[1] < c1]
    ins, f2, cur, k = ["-ss", f"{c0:.3f}", "-t", f"{c1 - c0:.3f}", "-i", FULLN], ["[0:v]null[b0]"], "[b0]", 1
    for mf, mt, md, pos, disco in ms:
        mt -= c0
        ins += ["-c:v", "libvpx-vp9", "-itsoffset", f"{mt:.3f}", "-i", f"{MEME}/clip/{mf}.webm"]
        mh, mx = (860, "(W-w)/2") if pos == "C" else (720, "W-w+50")
        dl = ",hue=H='2*PI*t*0.8':s=1.4,eq=brightness='0.12*sin(t*14)':eval=frame" if disco else ""
        f2.append(f"[{k}:v]scale=-1:{mh},format=rgba{dl}[m{k}]")
        f2.append(f"{cur}[m{k}]overlay=x='{mx}+12*sin(t*8)':y='H-h+5+14*sin(t*10)':eof_action=pass:enable='between(t,{mt:.3f},{mt + md:.3f})'[w{k}]"); cur = f"[w{k}]"; k += 1
    f2.append(f"{cur}format=yuv420p[vout]")
    fcf = f"{TMP}/fc_join{ci}.txt"
    open(fcf, "w").write(chr(10).join(x + ";" if i < len(f2) - 1 else x for i, x in enumerate(f2)))
    pf = f"{TMP}/jpart{ci}.mp4"
    run(["ffmpeg", "-v", "error", "-y", *ins, "-/filter_complex", fcf, "-map", "[vout]", "-an", "-r", "30",
         *GPU20, "-pix_fmt", "yuv420p", pf])
    return pf
with ThreadPoolExecutor(4) as ex: parts = list(ex.map(part, range(len(cuts) - 1)))
open(f"{TMP}/join_parts.txt", "w").write("".join(f"file '{x}'" + chr(10) for x in parts))
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{TMP}/join_parts.txt", "-i", FULLA, "-map", "0:v", "-map", "1:a",
     "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
if "--preview" in sys.argv: run(["ffmpeg", "-v", "error", "-y", "-i", OUT, "-vf", "scale=-2:360", "-c:v", "libx264", "-preset", "medium", "-b:v", "185k", "-maxrate", "260k", "-bufsize", "520k",
     "-c:a", "aac", "-b:a", "56k", "-ac", "1", "-movflags", "+faststart", OUT_L])
print("ok", dur(OUT), cuts)
