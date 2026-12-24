"""Voiceover: Kokoro-82M neural TTS, American male (am_michael + am_onyx blend).
usage: vo.py MODEL_DIR OUT_DIR   -> vo_raw.wav + vo.json (line start/end, seconds)"""
import sys, json, numpy as np, soundfile as sf
from concurrent.futures import ThreadPoolExecutor
from kokoro_onnx import Kokoro
M, O = sys.argv[1:3]
# (scene, text, pause after)
LINES = [
 ("A", "This is one.", .35), ("A", "And this is two.", .55),
 ("A", "The gap between them looks small. Almost empty.", .45), ("A", "It is not.", .75),
 ("B", "Cut the gap in half, and you find one point five.", .45),
 ("B", "Cut again. One point two five.", .4), ("B", "Again. One point one two five.", .55),
 ("C", "Every cut opens a new gap. And every gap can be cut again.", .3), ("C", "Forever.", .7),
 ("D", "So, zoom in. A hundred times. A thousand times. A million times.", .4),
 ("D", "You never hit the bottom. There is always another number inside.", .7),
 ("E", "Some of those numbers never end. The square root of two starts one point four one four...", .3),
 ("E", "and its digits run on forever, never settling into a repeating pattern.", .7),
 ("F", "Then, Georg Cantor proved something even stranger.", .35),
 ("F", "Try to pair every counting number, one, two, three, and so on, with a number in this gap.", .35),
 ("F", "You will always leave some out.", .45), ("F", "This infinity is bigger.", .8),
 ("G", "So infinity is not just out there, at the end of the number line.", .45),
 ("G", "It's right here.", .5), ("G", "Between one, and two.", 2.6)]
k = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin")
voice = .55*k.get_voice_style("am_michael") + .45*k.get_voice_style("am_onyx")
def say(l):
    a, sr = k.create(l[1], voice=voice, speed=.96, lang="en-us")
    on = np.where(np.abs(a) > .012)[0]
    a = a[max(0, on[0]-int(.02*sr)): on[-1]+int(.09*sr)].copy()
    n = int(.01*sr); a[:n] *= np.linspace(0, 1, n); a[-3*n:] *= np.linspace(1, 0, 3*n)
    return a
with ThreadPoolExecutor(2) as ex: clips = list(ex.map(say, LINES))
sr, t, out, meta = 24000, .7, [np.zeros(int(.7*24000))], []
for (s, txt, p), a in zip(LINES, clips):
    a = a * (.1/np.sqrt(np.mean(a**2)))
    meta.append(dict(scene=s, text=txt, t0=round(t, 3), t1=round(t+len(a)/sr, 3)))
    g = np.zeros(int(p*sr)); out += [a, g]; t += (len(a)+len(g))/sr
x = np.concatenate(out); sf.write(f"{O}/vo_raw.wav", x/np.abs(x).max()*.9, sr)
json.dump(dict(dur=len(x)/sr, lines=meta), open(f"{O}/vo.json", "w"), indent=1)
for m in meta: print(m)
print("total", len(x)/sr)
