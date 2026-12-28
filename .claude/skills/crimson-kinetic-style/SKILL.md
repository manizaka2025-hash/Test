---
name: crimson-kinetic-style
description: Style spec for the "crimson kinetic" talking-head reel look (white studio, red gradient bevelled italic type behind the speaker, red pixel clusters, halftone rings, neon ribbons, invert-flash cuts). Use when an edit, motion design or animation should match this style, "the Hera reel", or the nikhilmotion.vlc reference reel.
---

# Crimson kinetic talking-head style

Reference: instagram.com/reel/Dfg1iJ_s75u (nikhilmotion.vlc), itself a recreation of
another editor's style. 9.53 s, 9:16, 30 fps, 286 frames. Values below were measured on
the 1440x2560 file; **px values are converted to a 1080x1920 canvas**. `f` = frame at 30 fps.
Items marked (est.) are judged by eye, not measured.

## 1. The idea in one paragraph

A calm, locked-off speaker in an empty near-white studio, with everything else moving
around them. One hue only (red). Words start appearing just BEFORE they are spoken
(section 5a) and are solid as they are said; one hero word per phrase is huge, and sits BEHIND the speaker's head. Scale contrast between
thin and heavy type does the hierarchy. Nothing is ever fully still, but each thing moves
fast and then settles, so the frame stays readable.

## 2. Colour

| Role | Value |
|---|---|
| Studio wall / floor | `#E6E3E8` / `#E5DDE3` (cool off-white, never pure white) |
| Hero gradient, left to right | `#5E0000`-`#760000` -> `#AD0000` -> `#F50000` |
| Flat accent (pills, pixels, lines, card borders) | about `#FF0000` (est.) |
| Small text | dark maroon -> dusty red, roughly `#5E0000` -> `#B04040` (est.) |
| Text over dark clothing | white with a slight pink tint |

- The dark end is at the start of the word, the bright end at the finish.
- Neutral wardrobe (black) and a brown chair keep red as the only saturated colour.
- Contrast world: one cutaway goes to saturated cyan sky and white cloud, so red still pops.

## 3. Type

- Neo-grotesque with very tight tracking: Helvetica Now / Neue Haas / Inter Tight class (est.).
- Hero: Bold/Black Italic, tracking about -50 to -70 (est.), letters touching.
  Width 80-83% of frame. "CEO" cap height is about 300 px, "Hera" about 255 px.
- Support: Light/Regular Italic at roughly 1/4 to 1/5 of hero height, tucked against the hero's
  top-left or bottom-right corner, overlapping slightly. Never centred in its own row.
- Sentence case in the studio. In the phone-UI scene: upright (not italic), hero words ALL CAPS.
- Hero material: inner bevel with a thin pale-pink rim light on the upper/right edge, darker inner
  edge below. Subtle; reads as moulded plastic. No heavy drop shadow.
- Small connecting words can sit in red rounded pills with white italic text ("of", "personal").

## 4. Depth stack (back to front)

1. Wall
2. Halftone ring
3. Hero word
4. Image card (overlaps the bottom of the hero word)
5. **Speaker cutout** (head covers the middle of the hero word and the bottom of the card)
6. Foreground word across the lap ("Brand / launch"), side cards
7. Pixel clusters, neon ribbons

Needs a clean roto/matte of speaker + chair. Keep the word legible: the head should cover part
of one or two letters, never a whole one.

## 5. Motion

**House rule (overrides the reference's easing below):** build in After Effects with everything
editable (live text, shapes, stock effects, no plug-ins). EVERY keyframe gets the same bell-shaped
ease: speed 0 at both keys, influence **46% outgoing, 52% incoming**. ExtendScript:
`setTemporalEaseAtKey(i, [new KeyframeEase(0,52)], [new KeyframeEase(0,46)])` (3 entries for Scale).
In CSS terms `cubic-bezier(0.46,0,0.48,1)`. For overshoot use a third key, not a different ease.
Because this ease starts slowly, start moves 2-3 f earlier than the reference timings.

**Camera (scale on a parent null).** Measured from chair width:
- Opening: 100% -> 156% over about 24 f, decelerating hard: 41% of the move done after 3 f,
  64% after 6, 78% after 9, 91% after 15. That is exponential decay, half the remaining distance
  every ~4 f. In AE: ease-out with ~90-100% incoming influence; CSS `cubic-bezier(0.16,1,0.3,1)`.
- Then pull back to make room: 892 -> 562 units over f30-f60, fastest at f40-f43. New elements
  above the speaker ALWAYS come with a pull-back; the zoom out creates the space for them.
- Phrase change (f90->f91): jump-scale up ~35% in one frame with heavy blur, settle in 4 f,
  then a slow push-in (~+1%/f).
- Reframe for side cards: speaker shifts right to about 2/3 of the frame and shrinks.

**Hero word: per letter.** Stagger 1-4 f, faster for longer words. Each letter
rises from below its baseline (~25-60 px, further on the first letter), opacity 0 -> 100, blur to
sharp, starting pale pink and saturating to final red over ~6 f. Letters overlap in time, so the
word looks like a rising staircase.

**Small text: per word.** Drops from above or slides in, 1 word per 2-4 f, with short directional
blur, dusty colour -> maroon.

**Pills.** Slide in horizontally from off-axis as a pure motion-blur streak, ~4-6 f, small overshoot.

**Cards.** Grow from a thumbnail-sized seed (~10%) along a curved path with rotation, ~6 f to full
size, ~5% overshoot, settle by 10 f. Final tilt 5-10 degrees, alternating direction. 2-3 f of
negative/greyscale flicker while growing. Radius ~35-45 px, 6-8 px border: red for people and
clients, white for work samples. Content inside keeps playing or swaps with an invert flash.

**Exit.** Text shrinks toward the speaker's head with motion blur over ~7-8 f and is swallowed by
it. No fade-outs in place.

## 5a. Text-to-voice timing (the most copyable trick)

Text LEADS the voice. First visible frame vs spoken onset (Whisper word times, about +/-3 f):

| Word | Text | Voice | Lead |
|---|---|---|---|
| Hera | f10 | f22 | 12 |
| CEO | f46 | f52 | 6 |
| Brand | f66 | f76 | 10 |
| launch | f72 | f83 | 11 |
| Marketing | f101 | f116 | 15 |
| Agency | f112 | f124 | 12 |
| Commited | f192 | f202 | 10 |
| Editors | f199 | f211 | 12 |
| can / edit / our | f224 / f227 / f232 | f230 / f235 / f241 | 6-9 |

Rule: start hero words ~10-12 f before the word, small words ~6-8 f before. The word is faint at
first and reaches full colour around when it is spoken, so it reads as in sync, not early.
Long words need the most lead because the letters build one by one.
The last line ("short form content", f262-f285) has NO text: the client cards carry it, and they
pop at f253, ~9 f ahead.

Script: "My name is Hera Rose. I'm the CEO of Personal Brand Launch, the social media marketing
agency. Currently, we are looking [for] hardworking and committed editors who can edit our
clients' short form content." 33 words in 9.5 s, about 3.5 words/s, with ~0.7 s without speech at
the world change (4.6-5.3 s). That gap is where the biggest transition lives.

## 6. Signature devices

- **Pixel clusters.** Grid of square cells (~54 px in the wide shots, ~70 px in tight ones), 2-6
  cells lit at varying opacity, pure red. They crawl one cell per 1-2 f, snake-like, then decay to
  one cell and fade: ~15-25 f life. Placed in empty corners, just before an element arrives there.
- **Halftone ring.** Red dot grid (or thin scanlines), masked by a soft expanding ring from the
  speaker or card, ~6-14 f from centre to off-frame. Over the sky it gets a second, white inner ring.
- **Neon ribbons.** One thick tapered red stroke plus one thin white stroke, intertwined sine
  paths, trim-path with offset, soft red glow that spills on the speaker. ~14 f travel. Enters
  from the edge and leads the eye to where the next element appears.
- **Thin red connector** drawn from card to card, just ahead of each card's pop.
- **Invert flash.** 2-3 f at a hard scene change: tinted/oversaturated -> negative cyan -> negative
  warm -> normal, blurred throughout. Used at the opening and at 7.3 s only.
- **Block glitch.** Red/cyan/green rounded bars flash over a small word for 1-2 f as it lands.

## 7. Transitions

| Time | f | Transition |
|---|---|---|
| 0.00 | 0-3 | Invert flash + blur into zoom-in |
| 1.0-1.5 | 30-45 | Ribbons climb the body, text collapses into head, halftone burst opens the card |
| 3.0 | 90-96 | One-frame blurred jump-scale + scanline ring |
| 4.7-4.9 | 141-150 | Bloom to white + defocus, ribbons carry across the cut into the sky world |
| 6.2 | 186-191 | Same world, one-frame scale-up with defocus (punch-in) |
| 7.3 | 216-224 | Scale blur, then invert flash back to studio |
| 8.4 | 252-261 | Pull-back + cards burst out from behind the speaker |

Blur is always at the cut and clears in 5-8 f. Every transition is motivated by a new phrase.

## 8. Structure and pacing

Phrase length 1.0-2.5 s. A new visual event about every 0.3 s; a new layout every 1.2-2 s.

1. 0.0-1.3 name (hero behind head)
2. 1.4-3.0 role (hero + card + pills + lap text)
3. 3.0-4.8 what we do (text on top, side-card stack, speaker moved right)
4. 4.9-7.2 world change (astronaut, clouds, phone outline as text container)
5. 7.3-8.4 back to studio (hero behind head)
6. 8.4-9.5 proof (client cards), hold with only slow drift

Hold the finished layout for at least 10-15 f before leaving it.

## 9. Sound

Levels and times are measured. SFX names are guesses by an audio classifier over a dense mix
(nobody has listened); treat them as hints and check by ear.

- Mix: -14.0 LUFS integrated, LRA 2.4 LU, true peak -0.9 dBFS. Dense and flat, VO on top.
  For delivery use -14 LUFS with -1 dBTP.
- Bed: continuous low end (<~110 Hz), glitch-hop-like. No reliable beat grid: cuts follow the
  VOICE, not the music.
- The low end DROPS OUT for 0.2-0.3 s around 4.9, 6.6, 7.5 and 9.05 s. 4.9 and 7.5 line up with
  the two world changes. Copy this: mute the bass at the cut, bring it back on the next word.
- Whoosh-type swells: 0.26, 3.14, 5.15 (0.75 s long, across the cut to the sky), 6.27, 7.89 s.
  They peak on or slightly after the cut (~0-250 ms).
- Pop/tap-type hits at 1.97, 2.33, 3.42, 5.33, 7.36, 7.74 s, on pills, cards and small words.
- Low hits: 0.29, 1.48 (card opens), 6.17 s (punch-in).

## 10. Layout safety (1080x1920)

Speaker centred, feet at ~82-88% of height. Hero words between 6% and 25% from the top in wide
shots, at head height in tight ones. Bottom ~15% stays empty for the Instagram UI.

## 11. Do not copy

- Spelling errors in the reference ("looiking", "COMMITED", "The socials media"). Proofread.
- "HARDWORKING" running under the reel icon, which hides its G.
- The faint sparkle watermark bottom right and visible 1 px frame edges during blurs: overscan
  blurred layers to ~105%.
- Visible seam where the wall was extended upward (from 8.0 s). Match the extension's grade and grain.
- Its footage, faces, client photos or brand names. Take the system, supply our own assets.
- Red text on busy sky is weakly legible; add a light fill inside the phone outline.

## 12. Build order

1. Lock VO, mark every word start.
2. Matte the speaker; build a clean wall/floor plate with headroom to pull back.
3. Pick one hero word per phrase; static layout for each phrase first.
4. Camera null, then hero letters, small text, cards.
5. Transitions, then pixels/halftone/ribbons as leads into each arrival.
6. Sound: bed with dropouts, SFX on arrivals, master.

Check: pause anywhere outside a transition. One hue, one hero word, speaker's face clear and sharp.
