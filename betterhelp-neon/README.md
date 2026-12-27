# BetterHelp neon film

28 s, 1920x1080, 60 fps, dark mode. Real 3D (three.js): lit-edge glass, orbit rings, light beams, dust, bloom.
Style reference: youtu.be/aSte18D2_YE (NeuraFlow by Zelios); only the look was used, all artwork and code here are separate.

Morphs: ring > orbit > window (3.0, 6.1 s), chosen answer > matching core (10.6), therapist orb > match card (15.1),
Video tile > live session (19.9), session > logo ring (23.6).

- `src/film.js` timing, camera, layout; `src/shaders.js` look; `cards.html` artwork; `sound.py` score and SFX
- `npm i` in `../betterhelp-glass`, then `./build.sh`; stills: `./sheet.sh out.png 1,5,14`

BetterHelp's name, logo and illustration need its permission before publishing. The window, match card and session are mockups.
