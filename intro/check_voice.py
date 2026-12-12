"""Listen back to a rendered video: transcribe its audio and compare every scheduled voice line with what is really heard.

  python -I check_voice.py edl_b.json final_audio.wav      (audio = 16 kHz mono wav of the finished video)
A line counts as heard when >= 70% of its words show up in the transcript within -8..+6 s of its scheduled start (the offset printed is not measured any more).
"""
import difflib
import json
import re
import sys

from faster_whisper import WhisperModel

edl = json.load(open(sys.argv[1], encoding="utf-8"))
norm = lambda t: re.sub(r"[^a-z0-9 ]", "", t.lower()).split()
model = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = model.transcribe(sys.argv[2], language="en", beam_size=5, condition_on_previous_text=False)
heard = [(s.start, s.end, norm(s.text)) for s in segs]
print(len(heard), "transcript segments")
miss, offs = [], []
for (mp3, t, vol), text in zip(edl["voice"], [x[1] for x in edl["voice_script"]]):
    want = norm(text)
    near = [(a, w) for a, b, w in heard if t - 8 <= a <= t + 6]      # the recogniser often merges several lines into one segment
    bag = {x for _, w in near for x in w}
    score = sum(x in bag for x in want) / len(want)                   # share of this line's words heard near its start
    if score >= 0.7: offs.append(0.0)
    else: miss.append((round(t, 1), text, round(score, 2)))
print(f"heard {len(edl['voice']) - len(miss)}/{len(edl['voice'])} lines" if offs else "no matches")
print("NOT clearly heard (buried by game/meme audio or mis-transcribed):")
for m in miss: print("  ", m)
