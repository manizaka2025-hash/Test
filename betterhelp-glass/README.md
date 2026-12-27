# BetterHelp glass spot

20 s, 1080x1920, 60 fps. Real 3D (three.js, custom glass shaders): every card is one parametric glass slab, so any
card can morph into any other. Style reference: a SberBank app spot reposted as youtube.com/shorts/kaGP7tuTmeE; only
the look was used, all artwork and code here are separate. BetterHelp's name, logo and illustration need its
permission before publishing. The match card and session window are mockups.

- `src/film.js` timing, camera, layout; `src/shaders.js` glass, bead, backdrop; `cards.html` card artwork; `sound.py` score and SFX
- `npm i && ./build.sh`; stills: `./sheet.sh out.png 1,5.7,11`
- `--sub 8` = eight sub-frames per frame, which gives the motion blur and lens blur
