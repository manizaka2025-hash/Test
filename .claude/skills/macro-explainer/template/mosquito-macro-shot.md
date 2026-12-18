# MOSQUITO BITE: MACRO SHOT
**Format:** 9:16 vertical (1080 × 1920) · **Runtime:** 15 s · **Style:** CG macro explainer (low-angle "insect's eye" camera, cutaway inside the skin, whip-zoom transitions) · **VO:** none baked in; optional lines below

Render: `animation/mosquito_macro.py` → `animation/output/mosquito_macro_vertical.mp4` (picture and synthesised sound design). Everything is procedural, so there's no stock footage and nothing to clear.

## Look
- **Lens feel:** about 100 mm macro, camera about 5 mm off the skin, about 8° above the surface. The focus plane is razor-thin: the mosquito is sharp, the skin falls off into bokeh in front and behind.
- **Light:** warm key from upper left grazing the skin so the furrows read; warm rim from behind on the legs, wings and swollen abdomen.
- **Palette:** skin peach/rose, cuticle near-black with silver-white Aedes banding, blood deep red glowing orange at the edges, saliva stylised cyan-green.
- **Finish:** soft bloom, teal shadows and warm highlights, vignette, light grain, handheld micro-drift.

---

| TIME | SHOT / VISUAL | CAMERA | SFX |
|---|---|---|---|
| **0:00–0:02.3** | **A. Fly-in.** Dark bokeh sky over a horizon of skin, with vellus hairs in soft focus. A female *Aedes* drops in from top right, legs trailing, wings a blurred iridescent fan. She's out of focus and racks sharp as she arrives. | Locked low angle, slow drift | Whine at about 560 Hz, swelling and panning right to centre |
| **0:02.3–0:03.0** | **Touchdown.** Feet plant, the body bounces once, the wings fold flat over the abdomen. | Small camera bump on landing | Whine pitches down and cuts; 4 tiny foot ticks |
| **0:03.0–0:03.9** | **Probing.** Hind legs lift and curl up (an Aedes habit). The proboscis tip taps the skin 3 times. | Slow push-in begins | 3 soft taps, low drone underneath |
| **0:03.9–0:05.4** | **The bite.** The head dips. The labium (the sheath) **bows backward** while the thin amber stylet bundle slides straight into the skin, and a dimple forms. | Push-in toward the head | Crunch and a soft thump, then a slow creaking push |
| **0:05.4–0:07.0** | Hold on the bowed proboscis, then a **whip zoom into the puncture**. | Push to 1.75×, then an exponential zoom with zoom blur | Riser, then a whoosh into a sub-boom on the cut |
| **0:07.0–0:08.6** | **B. Cross-section.** Stratum corneum flakes, epidermal cells with purple nuclei, a wavy junction, pink collagen dermis, a hair follicle, papillary capillary loops. The stylet pushes down through the layers. | Zoom-blur settle into frame | Heartbeat, a muffled body bed, crackly drilling |
| **0:08.6–0:09.8** | **Searching.** The flexible stylet **bends left, pulls back, swings right**, puffing saliva clouds as it hunts for a vessel. | Slow push toward the capillary | Bubbly saliva blips on each puff |
| **0:09.8–0:11.0** | **Hit.** The tip pierces the capillary wall (flash). Red cells peel off the flow and **race up the food channel**, which fills red bottom to top. | Tilt up following the blood | Wet pop, then a rising slurp with gurgle |
| **0:11.0–0:11.5** | Whip **up the stylet** and out through the surface. | Zoom in on the entry point | Whoosh and a soft hit |
| **0:11.5–0:13.6** | **C. Engorgement.** Back outside. The abdomen **swells and stretches**: dark plates pull apart, and the membrane between them glows translucent red with a wet specular highlight. | Zoom-blur settle, slow push | Softer slurp outside the body, rubbery stretch creaks |
| **0:13.6–0:14.0** | She **withdraws**: the head lifts and the labium straightens. | — | Small pluck |
| **0:14.0–0:14.6** | **Takeoff.** Wings spin up, the legs let go, she lifts out of frame top left. | Pans to the bite point | Whine snaps back on and pans out left |
| **0:14.6–0:15.0** | A small **red welt** rises around the puncture. Fade to black. | Settles at 1.9× on the bite | Tail fade |

---

### Optional VO (about 35 words, fits 15 s)
> "Only females bite. She's not stabbing you, she's *drilling*: six needles slide out of that sheath, bend underground hunting for a vessel, spit anticoagulant, and then she drinks up to three times her own weight."

### Facts behind the shot
- Only female mosquitoes bite; they need the protein for their eggs.
- The visible "proboscis" is the **labium**, a sheath. It doesn't go in; it **bows back** as the **6 stylets** inside (labrum, 2 mandibles, 2 maxillae, hypopharynx) enter the skin.
- The maxillae have **serrated tips**, and the bundle **bends inside the tissue** to search for a vessel.
- Saliva goes in through the hypopharynx and carries anticoagulants and vasodilators. Your immune reaction to it causes the itchy welt.
- An *Aedes aegypti* female can take in roughly **2–3× her body weight** in blood.

### Edit notes
- The first frame is black, fading up over 0.3 s, and the last 0.4 s fade out, so there's room for a hook card or a cold open.
- Leave the top ~350 px clear for a title. The fly-in starts top right, so put text top left until 0:02.
- `--no-grain` renders a clean plate for your own grade or denoise. `--stills 4.5,9.3,12.8` exports thumbnails.
- To rebuild this in Blender/AE: a 100 mm lens at f/2.8 with true scale gives you this DOF. Do the whips with a Transform effect and shutter angle 360 or CC Radial Fast Blur, 8–10 frames each side of the cut.
