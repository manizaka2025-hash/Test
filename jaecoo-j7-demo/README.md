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
