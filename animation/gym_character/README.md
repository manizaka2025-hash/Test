# Gym character: stylised 3D shot, 24 fps vertical

Original character, built and animated in code with Blender (Cycles).
Shot A: profile through the dumbbell rack (108 f). Shot B: close-up (96 f). Total 8.5 s at 24 fps.

## Setup
    uv venv -p 3.11 v && uv pip install -p v/bin/python bpy==4.5.18 numpy scipy pillow
    pip download anny==0.6.2 --no-deps && unzip anny-0.6.2-*.whl -d anny_data
    export MPFB2_DATA=$PWD/anny_data/anny/data/mpfb2

The base mesh and face targets come from MakeHuman/MPFB2 (CC0), bundled in that package.

## Render
    v/bin/python scene.py --shot A --frames all --scale 60 --spp 12 --out frames
    v/bin/python scene.py --shot B --frames all --scale 60 --spp 12 --out frames
    v/bin/python finish.py frames ../output/gym_character_24fps.mp4

`--scale 100 --spp 48` gives native 1080x1920. Finished frames are skipped, so a render can resume.
Use `--mod 0/2` and `--mod 1/2` to split work between two processes.

## Where to change things
- `style.py`: face shape sliders
- `scene.py`: skin, hair, brows, eyes, hoodie materials
- `env.py`: gym set and lights
- `act.py`: performance keyframes (`perf`), camera (`cam`), shot lengths (`LEN`)
- `garment.py`: re-runs the hoodie cloth simulation (writes `hoodie.npz`)
- `finish.py`: bloom, vignette, grain, encode
