#!/usr/bin/env python3
"""Generate the voiceover with Kokoro TTS and write timing.json for the renderer.
Usage: make_vo.py MODEL_DIR WORK_DIR   (MODEL_DIR holds kokoro-v1.0.onnx and voices-v1.0.bin)"""
import json, sys, subprocess
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
from script_lines import LINES
M, OUT = sys.argv[1], sys.argv[2]
k = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin")
style = k.get_voice_style("am_michael") * .6 + k.get_voice_style("am_onyx") * .4   # clear + deep
SR, t, buf, rows = 24000, .25, [np.zeros(int(.25 * 24000))], []
for sc, say, cap, gap in LINES:
    a, sr = k.create(say, voice=style, speed=1.06, lang="en-us")
    on = np.where(np.abs(a) > .012)[0]
    a = a[max(0, on[0] - 400):on[-1] + 1400]
    a = a * (.09 / np.sqrt(np.mean(a[np.abs(a) > .02] ** 2)))
    f = 200; a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    d = len(a) / SR
    rows.append(dict(scene=sc, text=cap, start=round(t, 3), end=round(t + d, 3)))
    buf += [a, np.zeros(int(gap * SR))]; t += d + int(gap * SR) / SR
sf.write(f"{OUT}/vo_raw.wav", np.concatenate(buf).astype("f4"), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{OUT}/vo_raw.wav", "-af",
  "highpass=f=70,bass=g=3:f=120,equalizer=f=350:t=q:w=1:g=-2,treble=g=3:f=5000,"
  "acompressor=threshold=-22dB:ratio=3.5:attack=6:release=120:makeup=5dB,alimiter=limit=0.9",
  "-ar", "48000", f"{OUT}/vo.wav"], check=True)
json.dump(dict(duration=round(t, 3), lines=rows), open("timing.json", "w"), indent=1)
for r in rows: print(r["scene"], r["start"], r["end"], r["text"])
print("total", t); print(k.tokenizer.phonemize("His name was Aslan Oosoyan. thief-in-law. Hassan"))
