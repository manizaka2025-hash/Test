# Records the narration with Kokoro (am_michael). Needs kokoro-onnx, soundfile and the v1.0 model files:
# github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0 ; python3 src/voice.py <model dir>
import json, os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
k = Kokoro(sys.argv[1] + '/k.onnx', sys.argv[1] + '/v.bin')
# start time, speed, line
LINES = [(4.0, .90, 'Right now, you are watching the most important rock in the history of life on Earth.'),
 (11.3, .85, 'It has no name.'), (13.6, .88, 'It has been drifting through space for millions of years.'),
 (18.7, .86, 'It has never harmed anything.'), (22.6, .80, 'In a few seconds... that will change.'),
 (27.3, .88, 'This is the story of the worst day the dinosaurs ever had.'), (33.0, .86, 'And, strangely, the reason you are here to hear it.'),
 (45.0, .92, 'Sixty-six million years ago, the Earth is warm and green.'), (49.65, .95, 'There is little or no ice at the poles.'),
 (52.7, .95, 'A shallow sea has spent ages splitting North America apart.'), (56.8, .95, 'And everywhere, there are dinosaurs.')]
out = []
for i, (t, s, x) in enumerate(LINES):
    a, sr = k.create(x, voice='am_michael', speed=s, lang='en-us'); on = np.where(np.abs(a) > .008)[0]
    a = a[max(0, on[0] - int(.02 * sr)):on[-1] + int(.12 * sr)].copy(); n = int(.03 * sr); a[-n:] *= np.linspace(1, 0, n)
    sf.write(f'{R}/assets/voice/{i + 1:02d}.wav', a, sr); e = t + len(a) / sr; nx = LINES[i + 1][0] if i + 1 < len(LINES) else 60
    out.append([t, round(e, 2), x.replace('...', ',')]); print(f'{t:6.2f} - {e:5.2f}  gap {nx - e:.2f}  {x}')
json.dump(out, open(f'{R}/assets/voice/lines.json', 'w'), indent=1)
