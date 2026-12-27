# Downloads the licensed music and effects listed in assets/sounds.json into assets/lib (never committed)
import json, os, subprocess
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = json.load(open(f'{R}/assets/sounds.json')); os.makedirs(f'{R}/assets/lib', exist_ok=True)
jobs = [(f"{m['file']}.mp3", m['url']) for m in D['music']] + [(f"{s['id']}.wav", f"https://assets.mixkit.co/active_storage/sfx/{s['id']}/{s['id']}.wav") for s in D['sfx']]
for f, u in jobs:
    p = f'{R}/assets/lib/{f}'
    if not os.path.exists(p): subprocess.run(['curl', '-sfL', '-m', '120', '-A', 'Mozilla/5.0', '-o', p, u], check=True); print(f)
