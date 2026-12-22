# Solar system helix

Interactive 3D view of the solar system travelling through the Milky Way. Three.js (vendored in `lib/`), no build step.

    cd solar-helix && python3 -m http.server 8000    # then open http://localhost:8000

- `app.js`: orbits (JPL J2000 elements, starting at today's date), camera, interface
- `shaders.js`: all GLSL: trails, planets, rings, Sun, sky, lens
- `tex/`: planet maps

Script shots from the console with `helix`, e.g. `helix.S.drift = 20; helix.goBody('Saturn')`.

## True and not true
Real: orbit shapes, inclinations and starting positions, the ~60° lean of the orbits to the direction of travel, the Milky Way behind.
Changed to fit a frame: distances and sizes are compressed, forward speed is far lower than life (the page shows by how much), and the outer planets' years are shortened unless "Real orbital periods" is on.

## Image credits
- Saturn, Neptune, Sun: Solar System Scope, CC BY 4.0 (Neptune regraded)
- Mercury: Shady Tex and Solar System Scope, CC BY 4.0
- Jupiter, Uranus, Saturn's poles: Nestaeric, CC BY 4.0 (Uranus regraded)
- Milky Way: ESO/S. Brunier, CC BY 4.0
- Earth, Moon, Mars, Pluto, Saturn's rings: NASA, JPL, USGS, public domain
- Venus: generated cloud deck

Maps were taken from the npm packages `@johnmorrisdotca/wakusei-planets`, `earth-visualization`, `three-globe` and `spacekit.js`.
