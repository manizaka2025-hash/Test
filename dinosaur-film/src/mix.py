# Full-film sound. python3 src/fetch_audio.py once, then python3 src/mix.py
# -> output/{sfx,music,voice,mix}.wav and output/the-day-the-dinosaurs-died.srt
import json, math, os, subprocess
from concurrent.futures import ThreadPoolExecutor
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); SR = 48000; DUR = 500; N = DUR * SR
L = json.load(open(f'{R}/assets/voice/lines.json')); M = json.load(open(f'{R}/assets/voice/marks.json'))
at = lambda n: L[n - 1][0]
end = lambda n: L[n - 1][1]
FLASH = M['entry'] + 4.75; BOOM = FLASH + 2.3; ENDS = end(85) + 5; TITLE = 37.7
sfx = np.zeros((N, 2), np.float32); mus = np.zeros((N, 2), np.float32); vo = np.zeros((N, 2), np.float32)
cache = {}
def load(n, af='anull', ch=2):
    k = (n, af, ch)
    if k not in cache:
        p = next(f'{R}/assets/{d}/{n}.{e}' for d, e in (('lib', 'wav'), ('lib', 'mp3'), ('sfx', 'opus'), ('voice', 'flac')) if os.path.exists(f'{R}/assets/{d}/{n}.{e}'))
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], capture_output=True, check=True).stdout
        cache[k] = np.frombuffer(raw, np.float32).reshape(-1, ch)
    return cache[k]
def env50(a): m = (a ** 2).mean(1); return np.sqrt(np.convolve(m, np.ones(2400) / 2400, 'same') + 1e-12)
def S(n, t, lev, a='on', rate=1, pan=0, src=0, dur=None, fin=.004, fout=.08, af=None):
    # one effect. lev = loudest 50 ms in dBFS. a: which instant of the recording lands on t ('on' attack, 'pk' loudest, or seconds)
    x = load(n, ','.join(([f'aresample={SR},asetrate={round(SR * rate)},aresample={SR}'] if rate != 1 else []) + ([af] if af else [])) or 'anull')
    x = x[round(src * SR):round((src + dur) * SR) if dur else None].copy(); e = env50(x); pk = e.max()
    off = e.argmax() if a == 'pk' else np.argmax(np.abs(x).max(1) > .25 * np.abs(x).max()) if a == 'on' else round(a * SR)
    x = x / pk; x = np.where(np.abs(x) > 2, np.sign(x) * (2 + 2 * np.tanh((np.abs(x) - 2) / 2)), x) * 10 ** (lev / 20) * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
    fi, fo = max(1, int(fin * SR)), min(len(x), int(fout * SR)); x[:fi] *= np.linspace(0, 1, fi)[:len(x), None]; x[-fo:] *= np.linspace(1, 0, fo)[:, None]
    i = round(t * SR) - off; s = max(0, -i); i = max(0, i); j = min(N, i + len(x) - s); sfx[i:j] += x[s:s + j - i]
def curve(i, j, keys): return (10 ** (np.interp(np.arange(i, j) / SR, [k[0] for k in keys], [k[1] for k in keys]) / 20)).astype(np.float32)[:, None]
def B(n, keys, src=0, af='anull', pan=0):
    # an ambience bed: [(time, dBFS rms)], looped with 1 s crossfades
    x = load(n, af)[round(src * SR):]; c = 5 * np.sqrt((x ** 2).mean()); x = c * np.tanh(x / c); loud = 20 * math.log10(np.sqrt((x ** 2).mean()) + 1e-9); i, j = round(keys[0][0] * SR), min(N, round(keys[-1][0] * SR)); f = min(SR, len(x) // 4); out = np.zeros((j - i, 2), np.float32); p = 0
    w = np.sqrt(np.linspace(0, 1, f, dtype=np.float32))[:, None]
    while p < j - i:
        y = x.copy(); y[-f:] *= w[::-1]
        if p: y[:f] *= w
        k = min(len(y), j - i - p); out[p:p + k] += y[:k]; p += len(y) - f
    sfx[i:j] += out * curve(i, j, [(t, d - loud) for t, d in keys]) * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
def MU(n, src, keys, even=.6):
    # a stretch of music from src seconds in: [(time, target dBFS rms)]; even = how far its own swells are flattened
    i, j = round(keys[0][0] * SR), round(keys[-1][0] * SR); x = load(n)[round(src * SR):][:j - i]; h = SR // 2; lv = np.array([20 * math.log10(np.sqrt((x[max(0, k - 5 * SR):k + 5 * SR] ** 2).mean()) + 1e-5) for k in range(0, len(x), h)])
    g = -(even * lv + (1 - even) * lv.mean()); g = np.interp(np.arange(len(x)), np.arange(len(lv)) * h, np.minimum(g, 38))
    mus[i:i + len(x)] += x * (10 ** (g / 20)).astype(np.float32)[:, None] * curve(i, i + len(x), keys)
exec(open(os.path.join(R, 'src', 'cues.py')).read())
# nothing before the title or the impact survives into their silences
for bus in (sfx, mus):
    for t0, t1 in ((TITLE, 43.6), (FLASH, BOOM - .03)):
        i, j = round(t0 * SR), round(t1 * SR); f = int(.012 * SR); bus[i - f:i] *= np.linspace(1, 0, f)[:, None]; bus[i:j] = 0
EQ = 'highpass=f=70,equalizer=f=140:t=q:w=1:g=1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=-24dB:ratio=2.5:attack=12:release=160'
with ThreadPoolExecutor(4) as ex: takes = list(ex.map(lambda k: load(f'{k + 1:02d}', EQ, 1)[:, 0], range(len(L))))
T = np.arange(N, dtype=np.float32) / SR; talk = np.zeros(N, np.float32)
def deess(a):  # hold the 3.8-11 kHz band down whenever an s or t jumps out of it
    F = np.fft.rfft(a); f = np.fft.rfftfreq(len(a), 1 / SR); hi = np.fft.irfft(F * np.clip((f - 3400) / 800, 0, 1), len(a)); w = np.hanning(385); env = np.sqrt(np.convolve(hi ** 2, w / w.sum(), 'same') + 1e-12)
    return a - hi * (1 - np.minimum(1, .055 / env) ** .85)
for (t, e, _), a in zip(L, takes):
    a = a * (.125 / np.sqrt(np.mean(a[np.abs(a) > .01] ** 2))); a = deess(a); m = np.abs(a); a = np.sign(a) * np.where(m > .45, .45 + .25 * np.tanh((m - .45) / .25), m)  # same level for every line, soft peaks
    i = round(t * SR); vo[i:i + len(a)] += a[:N - i, None]; p, q = max(0, round((t - .4) * SR)), min(N, round((e + .6) * SR)); s = T[p:q]; talk[p:q] = np.maximum(talk[p:q], np.clip(np.minimum((s - t + .35) / .35, (e + .55 - s) / .55), 0, 1))
sfx *= (10 ** (-6 * talk / 20))[:, None]; mus *= (10 ** (-6 * talk / 20))[:, None]  # both step back under the voice
def speech(x, i, j):  # level between 300 and 5000 Hz, where words live
    y = x[i:j].mean(1); F = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); return 10 * math.log10((np.abs(F[(f > 300) & (f < 5000)]) ** 2).sum() * 2 / len(y) ** 2 + 1e-12)
db = lambda x: 20 * math.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
extra = np.zeros(N, np.float32)
for t, e, _ in L:  # lines that are still crowded get more room: 13 dB in the speech band, 5 dB overall
    i, j = round(t * SR), round(e * SR); bed = sfx[i:j] + mus[i:j]; need = max(0, 13 - (speech(vo, i, j) - speech(bed, 0, j - i)), 5 - (db(vo[i:j]) - db(bed)))
    p, q = max(0, round((t - .4) * SR)), min(N, round((e + .6) * SR)); s = T[p:q]; extra[p:q] = np.maximum(extra[p:q], min(need, 9) * np.clip(np.minimum((s - t + .3) / .3, (e + .5 - s) / .5), 0, 1))
sfx *= (10 ** (-extra / 20))[:, None]; mus *= (10 ** (-extra / 20))[:, None]
os.makedirs(f'{R}/output', exist_ok=True)
def save(a, n, af): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af, '-ar', str(SR), '-c:a', 'pcm_s24le', f'{R}/output/{n}.wav'], input=a.astype(np.float32).tobytes(), check=True)
G = 'volume=2.5dB,alimiter=limit=0.75:level=false:attack=3:release=90'
for a, n in ((sfx, 'sfx'), (mus, 'music'), (vo, 'voice'), (sfx + mus + vo, 'mix')): save(a, n, G)
if __name__ == '__main__':
    low = []
    for k, (t, e, x) in enumerate(L):
        i, j = round(t * SR), round(e * SR); d = db(vo[i:j]) - db(sfx[i:j] + mus[i:j]); w = speech(vo, i, j) - speech(sfx[i:j] + mus[i:j], 0, j - i); low.append((round(w, 1), k + 1, x[:40]))
        print(f'{k + 1:2d} {t:5.1f} over all {d:+5.1f}  speech band {w:+5.1f}  sfx {db(sfx[i:j]):6.1f}  music {db(mus[i:j]):6.1f}  {x[:44]}')
    print('least clear:', sorted(low)[:6])
    ts = lambda x: '%02d:%02d:%02d,%03d' % (x // 3600, x // 60 % 60, x % 60, round(x % 1 * 1000) % 1000)
    open(f'{R}/output/the-day-the-dinosaurs-died.srt', 'w').write('\n'.join(f'{k + 1}\n{ts(t)} --> {ts(e)}\n{x}\n' for k, (t, e, x) in enumerate(L)))
