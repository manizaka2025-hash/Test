# Solar system helix

Interactive 3D view of the solar system travelling through the Milky Way. Three.js (vendored in `lib/`), no build step.

    cd solar-helix && python3 -m http.server 8000    # then open http://localhost:8000

- `app.js`: orbits (JPL J2000 elements, starting at today's date), camera, interface
- `shaders.js`: all GLSL: trails, planets, rings, Sun, sky, lens
- `tex/`: planet maps

Script shots from the console with `helix`, e.g. `helix.S.drift = 20; helix.goBody('Saturn')`.

## Google Maps
Fly to Earth and keep zooming: the globe hands over to a live Google Map (satellite, roads, terrain, Street View, traffic, place search) at the spot below you, and zooming back out returns to space.

This needs your own Google Maps key and a self-hosted copy; the claude.ai page blocks outside sites, so there it offers a link that opens Google Maps at the same spot.

1. In Google Cloud console, create a project with billing on and enable **Maps JavaScript API** and, for search, **Places API (New)**.
2. Create an API key. Restrict it to those two APIs and to your site's address (for local use, `http://localhost:8000/*`).
3. Run the page, zoom in on Earth and paste the key. It is kept in that browser only, never in these files.

`maps.js` holds all of this.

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
