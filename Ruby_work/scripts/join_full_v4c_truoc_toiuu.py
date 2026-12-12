# Ghep HOOK (out/Ruby_Hook_v3_preview.mp4, khong render lai) + BODY -> video hoan chinh
# chay: python3 -I scripts/join_full.py
import subprocess, os, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # acer: hook = ban nhe v3i tu project files
HOOK, BODY = f"{W}/out/Ruby_Hook_v3b_khi_khong_nen.mp4", f"{W}/out_body/Ruby_Body_v4_preview.mp4"
OUT, OUT_L = f"{W}/out_body/Ruby_Says_FULL_v4.mp4", f"{W}/out_body/Ruby_Says_FULL_v4_nhe.mp4"
fc = ("[0:v]setsar=1,fps=30,format=yuv420p[v0];[1:v]setsar=1,fps=30,format=yuv420p[v1];"
      "[0:a]aformat=sample_rates=48000:channel_layouts=stereo[a0];[1:a]aformat=sample_rates=48000:channel_layouts=stereo[a1];"
      "[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", HOOK, "-i", BODY, "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
assert r.returncode == 0
r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT, "-vf", "scale=-2:540", "-c:v", "libx264", "-preset", "veryfast", "-b:v", "1300k",
                    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT_L])
assert r.returncode == 0
print("ok")
