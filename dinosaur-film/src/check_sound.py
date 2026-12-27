# Measures output/mix.wav against the picture: loudness, peaks, silences, impact, gaps. python3 src/check_sound.py
import os, subprocess, re, json, math, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); M = json.load(open(f'{R}/assets/voice/marks.json')); F = M['entry'] + 4.75; B = F + 2.3
def rd(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}/output/{n}.wav', '-f', 'f32le', '-ac', '2', '-ar', '48000', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2)
e = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f'{R}/output/mix.wav', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr[-700:]
print(re.findall(r'(?:I|LRA|Peak):\s+\S+ \S+', e)); x = rd('mix'); db = lambda a: 20 * math.log10(np.sqrt((a ** 2).mean()) + 1e-9); s = lambda a, b: x[round(a * 48000):round(b * 48000)]
print('length %.3f s' % (len(x) / 48000)); print('title silence %.0f dB, flash silence %.0f dB' % (db(s(37.71, 43.5)), db(s(F + .02, B - .05))))
w = [(db(s(t / 2, t / 2 + .5)), t / 2) for t in range(1000)]; print('loudest half seconds', [(t, round(d, 1)) for d, t in sorted(w)[::-1][:8]], 'impact at %.2f' % B)
for n in ('voice', 'sfx', 'music'):  # a click is a jump far bigger than its surroundings
    y = rd(n)[:, 0]; j = np.abs(np.diff(y)); b = j[:len(j) // 480 * 480].reshape(-1, 480).max(1); k = np.argsort(b)[::-1][:6]; print(n, 'biggest sample steps', [(round(float(i) / 100, 2), round(float(b[i]), 2)) for i in k])
for t in range(0, 500, 20): print(f'{t // 60}:{t % 60:02d}', ' '.join('%4d' % db(s(t + q, t + q + 2)) for q in range(0, 20, 2)))
