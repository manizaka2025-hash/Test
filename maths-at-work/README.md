# Maths at work

Five interactive 3D films that show maths as molecular machinery: sine and cosine, Pythagoras, the golden angle, integration, Fourier series.

Open `index.html` in a browser (three.js and the font load from a CDN).

| File | What it holds |
| --- | --- |
| `films.js` | The five films: captions, animation, camera moves, sound cues. Edit timing here. |
| `engine.js` | Palette, materials, beads, labels, camera rig |
| `audio.js` | Synthesised soundtrack |
| `app.js` | Player: scrubbing, orbit, slider, keyboard |
| `render.js` | Video export |

Each film is a pure function of time, so any frame can be drawn on its own.

## O level edition

`exam.html` with `exam-films.js` holds ten films on the topics that come up most in Cambridge O Level Mathematics 4024. The count behind the ranking is in `exam-research.md`. Export with `node render.js trigonometry --page exam.html`.

## Export video

    npm i playwright && npx playwright install chromium
    node render.js helix --size 3840x2160 --fps 60 --gpu
    node render.js fourier --size 1080x1920 --gpu

Film ids: `helix`, `pythagoras`, `golden-angle`, `integration`, `fourier`. Each run writes a clean `.mp4`, the `.wav` soundtrack, an `.srt`, and an `.ass` with title, live readout and captions. To burn those in (Familjen Grotesk must be installed or passed in):

    ffmpeg -i helix.mp4 -vf "ass=helix.ass:fontsdir=fonts" helix-captioned.mp4
