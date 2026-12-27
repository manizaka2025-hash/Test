# The day the dinosaurs died: first minute

1920x1080, 30 fps, 60 s. three.js scenes; every frame is a function of time.

- `src/film.js`: models, scenes, camera moves, labels
- `src/render.js`: `node src/render.js stills 9,28,58 <dir>` or `node src/render.js frames <dir> 4 [first] [last]` (needs Playwright with Chromium)
- `src/voice.py`: records the narration (Kokoro, voice am_michael) into `assets/voice`
- `src/mix.py`: sound mix, writes `output/first-minute-{sfx,voice,mix}.wav` and the .srt (needs numpy and ffmpeg)
- `output/first-minute-voiceover.srt`: narration timing, measured from the recording

Run `npm install` first. The globe uses today's coastlines (Natural Earth, public domain) with the seaway cut in by hand; it is not a map of the Earth 66 million years ago.
