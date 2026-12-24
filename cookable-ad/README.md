# Cookable ads (9:16, seamless loops)

| Version | Video | Source | Stems |
|---|---|---|---|
| V1, 24 s | `out/cookable_ad_9x16.mp4` | `ad.html`, `audio.py` | `out/stem_*.wav` |
| V2, 38 s, zoomed focus shots with captions | `out/cookable_ad_v2_9x16.mp4` | `ad_v2.html`, `audio_v2.py` | `out/v2_stem_*.wav` |

1080x1920, 60 fps. Stems are 48 kHz, 120 BPM, and loop. Open either HTML file in a browser to preview it live (silent).

Rebuild: `python3 audio.py && node render.js 4`, or `python3 audio_v2.py && node render.js 4 v2` (needs numpy, Playwright, ffmpeg).
Fonts: Young Serif and Hanken Grotesk, both SIL Open Font License.
