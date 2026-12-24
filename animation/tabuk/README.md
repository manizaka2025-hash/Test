# TABUK: The Army of Hardship (2.5D animated short, 1920x1080, 24 fps)

Everything is generated from code: art, camera, voices, sound. No stock footage, samples or music.

| File | Role |
|---|---|
| `script.py` | Screenplay, cast (voice blends, speed, accent), name pronunciation |
| `make_vo.py` | Voices (Kokoro TTS, phoneme-level accents) plus a speech-recognition check |
| `timeline.py` | Turns line durations into the edit timeline |
| `lib.py` / `fastblit.py` | 2.5D engine (true-perspective layers, depth of field, fog, rays, type) and props |
| `shots.py` | The 19 shots, camera moves and the edit list (`EDL`) |
| `render.py` | Stills or video segments |
| `sound.py` / `mix.py` | Synthesised effects, vocal-style drone and frame drum; per-line ducking and stems |
| `captions.py` | English SRT |

## Rebuild
`TABUK_WORK` must hold `models/` (kokoro-v1.0.onnx, voices-v1.0.bin), `fonts/f1..f6.ttf`
(Cormorant Garamond 500 italic / 500 / 600, Aref Ruqaa 700, Marcellus, Amiri) and `asr/` (sherpa-onnx whisper base.en).

    pip install skia-python numba numpy scipy soundfile uharfbuzz kokoro-onnx sherpa-onnx
    python make_vo.py $TABUK_WORK
    python render.py still out_%s.png 36.5          # one frame
    python render.py seg out.mp4 0 500              # frame range
    python sound.py $TABUK_WORK/audio && python mix.py $TABUK_WORK/audio

## Camera and depth
Each layer is `L(depth, static, dynamic, blur=, a=, off=)`. Depth 1 is the lens, 40 is the sky.
A camera is `(x, y, z, roll)`; `dolly(D, start, end)` gives the slow drift.

## Content choices
- The Prophet (peace be upon him) is never shown or voiced; the narrator reports his words.
- All figures are faceless. Abu Khaythamah appears only as a distant rider.
- The trader's and excuse-makers' lines are dramatised paraphrases of the reports.
- Qur'an lines are English renderings of meaning, not a published translation.

## Sources used for the script
Qur'an 9:81, 9:92, 9:117-119. Bukhari 4415-4419, 4423, 4427, 4668. Muslim 706, 2769. Tirmidhi 3675, 3701.
Ibn Hibban (the thirst and the rain). Ibn Ishaq / Ibn Hisham (Abu Khaythamah, the treaties). Ibn Sa'd (Rome's
mobilisation, the figure of 30,000). Reports on the army's size and Rome's intentions vary.
