# Study models

Three interactive 3D models for school and college, sharing one stage (`shared/`): camera, chapters, two reading levels, simplification notes, predict-and-test tasks, quiz, clean view and frame shapes.

- `earth/` Inside the Earth: layers, plates, mantle flow, magnetic field, depth probe, seismic waves traced through PREM
- `dna/` DNA at work: helix, pairing, replication, transcription, translation, mutations in HBB, nucleosomes
- `generator/` Generator and motor: flux, induction, AC, DC, motor with back emf, three phase

Run `./build.sh`, then `python3 -m http.server -d dist` and open `/earth/`, `/dna/` or `/generator/`.

Three.js is MIT (`shared/lib/LICENSE.txt`). Plate boundaries: Peter Bird 2003, converted by Hugo Ahlenius, ODC-BY. Earth image: NASA.

`./build-html.sh` packs each model into a single offline file in `html/` (needs Node, Python 3 and a connection for esbuild and the Jost font, SIL OFL).

## Promo video

`promo/make.sh <workDir>` films the Earth model as a touch-driven screen recording: 1080x1920 at 30 fps, with all content inside the central 1080x1350 (4:5). Run `build.sh` and `build-html.sh` first. The touch script and captions are at the end of `promo/film.js`; the result goes to `promo/out/` (not committed).
