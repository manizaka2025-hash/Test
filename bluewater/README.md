# Blue Water: an 18 s one-take, made entirely in code

No stock footage, imported 3D models, recorded sound or AI-generated video.

| File | Job |
|---|---|
| `model.py` | Builds the sardine, tuna and humpback meshes (lofts, implicit surface + marching cubes) |
| `scene.py` | Choreography: 5,000-fish boids simulation, whale and tuna paths, camera move |
| `render.cpp` | CPU ray tracer: skinning, waves, caustics, god rays, water scattering, skin and scale shaders, depth of field, motion blur |
| `grade.py` | Marine snow, bloom, tone map, sharpening, vignette, grain |
| `sound.py` | Synthesized soundtrack |
| `encode.py` | Grades frames in parallel and muxes the MP4 |

Libraries used: Embree (ray/triangle intersection), Intel Open Image Denoise, NumPy, SciPy, Numba, scikit-image, OpenCV, FFmpeg.

## Rebuild
```bash
apt-get install libembree-dev
pip install numpy scipy numba scikit-image opencv-python-headless soundfile
export OIDN=/path/to/oidn BW_WORK=work      # OIDN 2.3.3 binary release
mkdir -p work frames_out
python3 model.py fish; python3 model.py whale .025; python3 scene.py; ./build.sh
work/render work 1080 1920 10 0 431 1 frames_out     # about 18 s a frame on 4 CPU cores; finished frames are skipped
python3 sound.py bw.wav; python3 encode.py frames_out 1080 1920 bw.wav bluewater.mp4
```

## Easy things to change
- Camera path, lens, focus: `cam()` in `scene.py`
- Whale path and timing: `wk`; tuna strikes: `TU`; school size: `N`
- Water colour and clarity: `SIG`, `Lenv()`; sun angle: `SUNW` in `render.cpp`
- Look (exposure, contrast, grain, snow): `grade.py`, which needs no re-render
