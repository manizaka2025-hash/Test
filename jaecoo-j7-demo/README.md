# Jaecoo J7 exploded view

Open `index.html` in a browser. It runs offline (only the web font needs a connection).

- Drag to orbit, scroll to zoom, click a part to isolate it.
- **Open** works each door, the bonnet, the boot and the sunroof. **Sit inside** walks you to any of the five seats; drag to look, scroll to zoom, click a door to open it from inside.
- Keys: `1` driver, `2` passenger, `3` `4` `5` rear seats, `R` sunroof, `O` open or close everything, arrows look around, `E` explode, `G` green mask, `L` labels, `T` turntable, `H` hide or show controls, `Esc` back.
- Look > Backdrop has chroma green (#00B140) and chroma blue (#0047BB) for screen capture and keying. Use blue when the green mask is on.
- `data.js` holds every figure, rival, part name, description and explode offset. Edit it for your market.

The cabin is right-hand drive. The geometry is an approximation built in code (`car.js`), not manufacturer CAD. Comparison figures are for UK plug-in versions, collected December 2026 from search results. Confirm them before client use.

## Drone film

`film/` holds the vertical drone tour (1080 x 1920, 60 fps, 85 seconds), rendered from the same car model.

- `film/film.js`: camera path, opening times, landscape and light. Edit the `K` list to change the flight.
- `film/render.js`: writes numbered frames: `node film/render.js <folder> 60 <worker> <workers>`. Needs Playwright.
- `film/tools/`: the scripts used for captions and the sound mix. They point at a temporary working folder, so change the paths before reuse.

Music, credit required when you post the film:
"Living Voyage" Kevin MacLeod (incompetech.com), licensed under Creative Commons: By Attribution 4.0,
https://creativecommons.org/licenses/by/4.0/ (edited to fit the picture)

### Five location films

`film/five.js` holds five more one-take films, 44 to 45 seconds each. Open `film/film.html?v=1` to `?v=5`, or render with `V=1 node film/render.js <folder> 60 <worker> <workers>`.

| V | Place | Flight | Music (Kevin MacLeod, CC BY 4.0, credit required) |
|---|---|---|---|
| 1 | Coast road | Chase, car driving | Inspired |
| 2 | City at night | FPV, through the open doors | Super Power Cool Dude |
| 3 | Snow | Helix from overhead | Impact Lento |
| 4 | Forest | Low weave, boot to sunroof | Living Voyage |
| 5 | Salt flat | Slow crane and orbit | Beauty Flow |

### Two arctic reels

`film/arctic/` holds two 10-second path-traced reels (Blender Cycles through the `bpy` package, 1080×1920, 24 fps). `get.py` downloads the scanned rocks (Poly Haven, CC0), `exp.js` exports the car from the web demo, `scene.py` renders frames, `post.py` adds the snow plumes, haze and grade, and `snd.py` mixes the sound. The scripts use absolute scratch paths: change `D` before running them elsewhere. Music: "Impact Lento", Kevin MacLeod, CC BY 4.0, credit required.

### Desert FPV, one 20-second take (`film/desert/`)
A 300 km/h desert run chased by an FPV drone, ramped to 1000 fps (24 fps playback) for five seconds while the drone circles the car, then back to full speed. `shots.py` holds the drone path (`K`) and the speed ramp (`RAMP`, `SLOW`); `scene.py` renders with Blender Cycles, `post.py` adds dust, sand, haze and grade, `snd.py` builds the sound from the timing curves. Sky, rocks and shrubs: Poly Haven (CC0). Music: "Impact Lento", Kevin MacLeod, CC BY 4.0.
