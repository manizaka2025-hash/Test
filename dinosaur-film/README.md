# The day the dinosaurs died

1920x1080, 30 fps, 8:20. three.js scenes; every frame is a function of time.

- `src/film.js` (0:00 to 1:00) and `src/film2.js` (1:01 to the end): models, scenes, camera moves, labels
- `src/render.js`: `node src/render.js stills 9,28,158 <dir>` or `node src/render.js frames <dir> 4 [first] [last]` (needs Playwright with Chromium)
- `src/voice.py`: records the narration (Kokoro, voice am_michael) into `assets/voice`, with `lines.json` and `marks.json`, the times every shot and sound follows
- `src/fetch_audio.py`: downloads the licensed music and effects in `assets/sounds.json` to `assets/lib` (not committed)
- `src/cues.py`: the cue sheet, every effect, ambience and music entry; `src/mix.py` renders it to `output/{sfx,music,voice,mix}.wav` and the .srt
- `src/check_sound.py`: measures the mix against the picture
- YouTube package: `node src/render.js thumbs output/youtube` (`src/thumbs.js`, five thumbnails) and `python3 src/srt.py` (subtitles)

Run `npm install` first. Music needs a credit when the film is published: see `CREDITS.md`.
The globe uses today's coastlines (Natural Earth, public domain) with the seaway cut in by hand; it is not a map of the Earth 66 million years ago.
