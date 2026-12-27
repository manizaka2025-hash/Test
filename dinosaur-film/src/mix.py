# Sound design for the first minute. python3 src/mix.py -> output/first-minute-sfx.wav (48 kHz, 24-bit)
import math, os, subprocess
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); SR = 48000; N = 60 * SR
mix = np.zeros((N, 2))
def load(n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}/assets/sfx/{n}.opus', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
def hit(n, t, db, pan=0, cut=None, fade=.01):  # t = where the file starts; cut = hard stop time
    a = load(n) * 10 ** (db / 20); a = a * [min(1, 1 - pan), min(1, 1 + pan)]; i = round(t * SR); src = max(0, -i); i = max(0, i)
    end = min(N, i + len(a) - src, round(cut * SR) if cut else N); a = a[src:src + end - i].copy(); f = int(fade * SR)
    if cut and len(a) > f: a[-f:] *= np.linspace(1, 0, f)[:, None]
    mix[i:end] += a
def bed(n, keys):  # keys = [(time, dB)], looped under the automation
    a = load(n); t0, t1 = keys[0][0], keys[-1][0]; i, j = round(t0 * SR), round(t1 * SR); a = np.tile(a, ((j - i) // len(a) + 1, 1))[:j - i]
    mix[i:j] += a * (10 ** (np.interp(np.arange(i, j) / SR, [k[0] for k in keys], [k[1] for k in keys]) / 20))[:, None]
CUT = 37.7  # title: everything stops dead
bed('drone', [(0, -40), (1.5, -8), (10, -3), (13.4, -6), (18.3, -8), (22.2, -5), (26.5, 0), (27.2, -7), (34, -7), (37.2, 1), (CUT, 1), (CUT + .01, -90)])
hit('shimmer', 1.4, -19)                       # the point of light
hit('whoosh_deep', 11 - 1.2, -13)              # cuts: whoosh apex lands on the cut
hit('label', 11.38, -14, .1)
hit('whoosh_gust', 14.9 - 1.5, -15, -.15)      # pull back across the orbits
hit('label', 15.63, -15, -.2)
hit('whoosh_gust', 23.3 - 1.5, -10, .15)       # Earth swings in
hit('reverse', 26.9 - .57, -9)
hit('impact', 26.9 - .084, -11, cut=33)
hit('shimmer', 27.6, -24, .3)
hit('whoosh_deep', 33.0 - 1.2, -14, .1)        # down to the mammal
hit('whoosh_deep', 35.0 - 1.2, -17, .1)        # up to the human
hit('riser', CUT - 2.6, -6, cut=CUT)
bed('waves', [(43.7, -50), (44.6, -2), (48.8, -1), (49.5, -13), (56.2, -13), (56.9, -8), (60, -8)])
bed('jungle', [(43.9, -50), (44.8, -1), (48.8, 0), (49.5, -11), (56.2, -11), (56.9, -4), (60, -4)])
hit('herd_call', 45.6, -11, -.35, cut=49.6, fade=.6)
for i, t in enumerate([45.4, 46.35, 47.3, 48.25]): hit(f'step_{i % 3 + 1}', t, -11, -.2 + .15 * i)
hit('whoosh_gust', 49.3 - 1.5, -16)
hit('label', 50.13, -15, .15)
hit('whoosh_gust', 52.8 - 1.5, -15, -.1)       # globe turns
hit('label', 54.93, -15, .15)
hit('whoosh_deep', 56.9 - 1.2, -11)
for i in range(74, 78): hit(f'step_{i % 3 + 1}', (math.pi / 2 + math.pi * i) / 4.1 - .02, -4, -.35 + .12 * (i - 74))  # T. rex foot plants
hit('roar', 58.45, -7, -.15)
f = int(.2 * SR); mix[-f:] *= np.linspace(1, 0, f)[:, None]
pk = np.abs(mix).max(); print('peak before trim %.2f dBFS' % (20 * math.log10(pk))); mix *= min(1, 10 ** (-3 / 20) / pk)
os.makedirs(f'{R}/output', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', f'{R}/output/first-minute-sfx.wav'], input=mix.tobytes(), check=True)
