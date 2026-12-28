# YouTube subtitles: at most two lines of 42 characters, breaks at punctuation, timed to the pauses in the recording
import json, os, re, subprocess
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); L = json.load(open(f'{R}/assets/voice/lines.json')); W = 42; out = []
def two(s):  # balanced two-line wrap, or None if it does not fit
    if len(s) <= W: return s
    w = s.split(); o = [(abs(len(' '.join(w[:i])) - len(' '.join(w[i:]))) - (14 if w[i - 1][-1] in ',.' else 0) + (10 if w[i - 1].lower() in ('a', 'an', 'the', 'of', 'to', 'in', 'and', 'about', 'than', 'their', 'its') else 0), i) for i in range(1, len(w)) if max(len(' '.join(w[:i])), len(' '.join(w[i:]))) <= W]
    return ' '.join(w[:min(o)[1]]) + '\n' + ' '.join(w[min(o)[1]:]) if o else None
def split(s):
    if two(s) and not re.search(r'[.?!] \w', s): return [s]
    w = s.split(); weak = {'a', 'an', 'the', 'of', 'to', 'in', 'and', 'or', 'about', 'than', 'their', 'its', 'for', 'from', 'by', 'that', 'with', 'one', 'around', 'on', 'was', 'could', 'luis', 'are', 'most', 'wound', 'north', 'including', 'you', 'your', 'will', 'fell', 'barely', 'one', 'every', 'there'}
    sc = lambda i: abs(len(' '.join(w[:i])) - len(s) / 2) - (60 if w[i - 1][-1] in '.?!' else 22 if w[i - 1][-1] == ',' else 0) + (40 if w[i - 1].lower() in weak else 0)
    i = min(range(1, len(w)), key=sc); return split(' '.join(w[:i])) + split(' '.join(w[i:]))
for n, (t, e, s) in enumerate(L):
    p = split(s); a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{R}/assets/voice/{n + 1:02d}.flac', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-'], capture_output=True).stdout, 'f4')
    env = np.convolve(a ** 2, np.ones(640) / 640, 'same'); d = e - t; cuts = [t]
    for k in range(1, len(p)):  # expected by length, then moved to the quietest moment nearby
        x = len(' '.join(p[:k])) / len(s) * d; i, j = int(max(0, x - .6) * 8000), int(min(d, x + .6) * 8000); z = np.arange(i, j) / 8000; cuts.append(t + z[np.argmin(np.log10(env[i:j] + 1e-7) + .8 * np.abs(z - x))])
    cuts.append(e)
    for k, x in enumerate(p): out.append([cuts[k], cuts[k + 1], two(x)])
for i, q in enumerate(out):  # stay up a little after the words, never into the next cue
    nx = out[i + 1][0] if i + 1 < len(out) else 1e9; q[1] = min(nx - .04 if nx - q[1] < .5 else q[1] + .35, nx - .04)
ts = lambda x: '%02d:%02d:%02d,%03d' % (x // 3600, x // 60 % 60, x % 60, round(x % 1 * 1000) % 1000)
os.makedirs(f'{R}/output/youtube', exist_ok=True); open(f'{R}/output/youtube/the-day-the-dinosaurs-died.en.srt', 'w').write('\n'.join(f'{i + 1}\n{ts(a)} --> {ts(b)}\n{x}\n' for i, (a, b, x) in enumerate(out)))
assert ' '.join(' '.join(x for *_, x in out).split()) == ' '.join(' '.join(x for *_, x in L).split())
print(len(out), 'cues, longest line', max(len(l) for *_, x in out for l in x.split('\n')), 'shortest %.2f s, longest %.2f s, fastest %.0f characters a second' % (min(b - a for a, b, _ in out), max(b - a for a, b, _ in out), max(len(x) / (b - a) for a, b, x in out)))
