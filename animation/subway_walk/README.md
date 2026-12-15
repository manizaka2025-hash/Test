# Subway Walk — 20s 3D shot (visuals only)

A man with a triangular face and a long neck walks confidently through a subway
station. The camera stays low the whole time. Every 3 seconds it cuts to a new
angle, each shot is speed-ramped, and the camera never stops moving.

**Output:** `output/subway_walk_20s.mp4` (1920×1080, 30 fps, H.264, no audio)

## Shot list

| # | Time | Angle | Move |
|---|------|-------|------|
| 1 | 0–3s | Ground-level front | Dolly back while pushing in on his stride, slight dutch |
| 2 | 3–6s | Platform edge, side profile, shoe height | Tracks with him as he overtakes the lens |
| 3 | 6–9s | Behind, at heel level | Chases, then cranes up to reveal the corridor and the oncoming train |
| 4 | 9–12s | Low orbit | 180° arc from front-right to back-left |
| 5 | 12–15s | Wide, at floor level from the wall side | Slides in while the train streaks past behind him |
| 6 | 15–18s | Worm's-eye, lens on the floor | He steps right over the camera, which tilts up and flips as he passes |
| 7 | 18–20s | Low hero 3/4 front | Arcs and pushes in; he turns to the lens and a glint hits the shades |

## Speed ramp

Each shot runs fast (2.4×), drops into slow-mo (0.26×), then ramps back to 2.4× right into the cut.
The last shot ends in slow-mo. The world clock is integrated from this speed curve, so the walk,
the train and the dust all ramp together. Motion blur comes from 4 sub-frames per frame
(180° shutter), so the fast sections smear and the slow-mo stays crisp. Each cut also gets a small
zoom "punch-in", and a subtle handheld drift keeps the camera alive in the slow-mo.

## Rebuild

```bash
npm install                                   # three.js
node render.mjs --out frames --sub 4          # 600 PNG frames (headless Chromium via Playwright)
./encode.sh frames output/subway_walk_20s.mp4 # grade + grain + H.264
```

Live preview in a browser: serve this folder and open `index.html?live&w=1280&h=720`.

Tweak the timing in `scene.js`: `CUTS` (shot boundaries), `speedAt()` (the ramp curve), and
`shotCamera()` (the camera move for each shot).
