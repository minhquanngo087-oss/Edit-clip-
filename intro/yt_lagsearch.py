"""Find YouTube videos about Minecraft stutter / FPS drops (no video download), mine their auto-captions.

  python -I yt_lagsearch.py       -> tmp_b/yt/candidates.txt, tmp_b/yt/<id>.txt (clean transcript), tmp_b/yt/digest.txt
digest.txt = how often each fix is mentioned across the videos + one example sentence for each; it is small enough to hand to a free LLM.
"""
import collections
import json
import re
import subprocess
from pathlib import Path

OUT = Path(__file__).resolve().parent / "tmp_b" / "yt"; OUT.mkdir(parents=True, exist_ok=True)
QUERIES = [
    "minecraft stuttering every few seconds fix fps drops forge",
    "minecraft modpack lag spikes fix 1.20.1 low end laptop integrated graphics",
    "minecraft freezing for a few seconds fix AMD Radeon integrated",
    "OBS game capture lag minecraft fix recording stutter",
    "how to boost fps minecraft modpack forge optimization 1.20.1",
    "minecraft fps drops while recording with OBS AMD integrated graphics",
]
BAD = re.compile(r"roblox|fortnite|valorant|gta|bedrock|pocket|mobile|android|ps4|xbox|switch|tlauncher cracked", re.I)


def run(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="ignore").stdout


cands = {}
for q in QUERIES:
    for line in run(["yt-dlp", "--no-warnings", "--flat-playlist", "--dump-json", f"ytsearch12:{q}"]).splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        dur, views, title = d.get("duration") or 0, d.get("view_count") or 0, d.get("title") or ""
        if 150 <= dur <= 1500 and views >= 15000 and not BAD.search(title):
            cands.setdefault(d["id"], (views, dur, title, d.get("channel") or "", q))
top = sorted(cands.items(), key=lambda kv: -kv[1][0])[:14]
(OUT / "candidates.txt").write_text("\n".join(f"{i} | {v:>9,} views | {d // 60}:{d % 60:02d} | {c} | {t}" for i, (v, d, t, c, _) in top), encoding="utf-8")
print("\n".join(f"{i} {v:>9,} {d // 60}:{d % 60:02d} {t[:80]}" for i, (v, d, t, c, _) in top))

# auto-captions only
for i, _ in top:
    if not (OUT / f"{i}.txt").exists():
        run(["yt-dlp", "--no-warnings", "--skip-download", "--write-auto-subs", "--sub-langs", "en", "--sub-format", "vtt", "-o", str(OUT / f"{i}.%(ext)s"), f"https://youtu.be/{i}"])
    vtt = OUT / f"{i}.en.vtt"
    if vtt.exists():
        lines = [re.sub(r"<[^>]+>", "", l).strip() for l in vtt.read_text(encoding="utf-8", errors="ignore").splitlines() if "<c" in l]
        (OUT / f"{i}.txt").write_text(" ".join(l for l in lines if l), encoding="utf-8")

TERMS = {  # fix -> regex
    "jvm arguments / flags (aikar, G1GC, ZGC)": r"jvm arg|java arg|aikar|g1gc|zgc|shenandoah|jvm flag",
    "allocate more/less RAM": r"allocat\w* (more |less |the right |enough )?(ram|memory)|xmx|ram allocation",
    "Java version (17/21/GraalVM)": r"java (17|21|22)|graalvm|update java",
    "Sodium/Embeddium/Rubidium/Xenon": r"sodium|embeddium|rubidium|xenon|oculus",
    "FerriteCore/ModernFix/Radium/Canary": r"ferrite|modernfix|modern fix|radium|canary|lithium",
    "Entity culling / more culling": r"entity ?culling|more ?culling|culling",
    "Render/Simulation distance": r"render distance|simulation distance",
    "Max framerate / VSync": r"vsync|v-sync|max framerate|frame ?rate limit|fps cap",
    "Windows Graphics settings -> High performance": r"graphics settings|high performance|graphics preference",
    "Hardware-accelerated GPU scheduling": r"hardware.accelerated gpu scheduling|hags",
    "Disable fullscreen optimizations / borderless": r"fullscreen optimi|borderless|windowed fullscreen",
    "Xbox Game Bar / Game DVR / Game Mode": r"game bar|game dvr|game mode|background recording",
    "GPU driver update / AMD Adrenalin settings": r"driver|adrenalin|radeon (anti.lag|chill|software)|anti.lag|enhanced sync",
    "OBS: game capture vs window/display capture": r"game capture|window capture|display capture",
    "OBS: encoder / preset / bitrate / resolution": r"x264|nvenc|amf|encoder|preset|bitrate|output resolution|base resolution",
    "OBS: run as administrator / priority": r"run as admin|administrator|process priority|high priority",
    "Disable mods (shaders, particles, sound physics, dynamic lights)": r"sound physics|dynamic lights|particle|shader",
    "Spark profiler / find the lag source": r"spark|profiler|timings",
    "Close background apps / Defender exclusion": r"background (apps|programs|processes)|task manager|antivirus|defender|exclusion",
    "Power plan / plugged in / high performance mode": r"power plan|power mode|plugged in|battery|best performance",
}
counts, examples = collections.Counter(), {}
texts = {p.stem: p.read_text(encoding="utf-8") for p in OUT.glob("*.txt") if p.stem not in ("candidates", "digest")}
for vid, txt in texts.items():
    sents = re.split(r"(?<=[.!?])\s+|\s{2,}", txt)
    for name, rx in TERMS.items():
        hit = [s for s in sents if re.search(rx, s, re.I) and 40 < len(s) < 260]
        if hit:
            counts[name] += 1
            examples.setdefault(name, hit[len(hit) // 2])
digest = [f"{len(texts)} videos with captions. Number of videos that mention each fix:"]
digest += [f"- {c}/{len(texts)} {n}: \"{examples[n]}\"" for n, c in counts.most_common()]
(OUT / "digest.txt").write_text("\n".join(digest), encoding="utf-8")
print(f"\n{len(texts)} transcripts; digest.txt {len(' '.join(digest).split())} words")
