# Rebuilding the short

    pip install bpy kokoro-onnx soundfile scipy scikit-image opencv-python-headless pillow   # Python 3.13, plus ffmpeg and Node with playwright
    npm i --prefix WORK/assets d3-geo d3-array topojson-client world-atlas @fontsource/{anton,oswald,special-elite,permanent-marker,playfair-display}
    # Kokoro model files: github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0 -> WORK/tts
    # Anton converted to WORK/anton.ttf (captions)

Run from `src/`, with `mkdir -p WORK/{raw,flat,seg,stills}`:

1. `make_vo.py WORK/tts WORK` writes the voiceover and `timing.json`
2. `blender_assets.py WORK/raw [names]` renders the 3D "photos"
3. `node make_2d.mjs WORK/flat WORK/assets/node_modules` makes type, stamps, map
4. `python3 -c "import textures,pickle; pickle.dump(textures.build('WORK','WORK/raw','WORK/flat'), open('WORK/tex.pkl','wb'))"`
5. `render.py WORK --stills 3,12,30` to preview; `render.py WORK --seg K N` to render part K of N (captioned and clean)
6. `make_audio.py WORK WORK/final.wav` writes mix and stems

Layout, timing and camera moves are all in `scenes.py`. If the VO changes, update the times there and in `make_audio.py`.
