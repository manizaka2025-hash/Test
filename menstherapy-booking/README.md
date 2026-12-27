# Men's Therapy Online: "How to book" film

37.5 s, 1920x1080, 60 fps. Every frame is a pure function of time, so any moment can be re-rendered exactly.

| Scene | Object the camera zooms into | Becomes |
|---|---|---|
| Logo | wheel emblem | browser window |
| Homepage | "Book Your Free Consultation Call" button | calendar |
| Step 1, day | the 14 | date tile |
| Step 2, time | 10:00am slot | summary bar of the form |
| Step 3, details | "Schedule Event" button | tick badge |
| Booked | tick badge | coach card |
| Coaches | "Check Availability" button | wheel emblem, end card |

- `film.js`: scenes, camera, morph times and copy. `M` holds the morph times, `CL`/`click` the clicks (keep `sound.py` in step).
- `engine.js`: camera and morph engine. `sound.py`: score and sound design, writes music and SFX stems.
- `./fetch_assets.sh`, then `./build.sh`. Needs Node + Playwright, ffmpeg, Python with numpy and scipy, and `earshot`.
- Stills: `node render.js --stills 4,12.9,24`
