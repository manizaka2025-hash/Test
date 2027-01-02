# Where did all these applicants come from?

Brief for a motion-graphics video. Read this file first, then look at the six images in `boards/`.

**The idea in one line:** every job post is flooded with applicants because people with no background in the field now use Claude Code to work in it. Most of them will leave once they see that a tool doesn't replace foundational knowledge, and the field will open up again.

**Main focus:** why each vacancy gets so many applicants. "There are fewer jobs" is background only.

## The argument

1. **Before AI.** A weak Upwork post (payment unverified, $0 spent) got no bids.
2. **AI arrives.** Ten people with no link to video editing, web development or architectural design subscribe to Claude Code. They generate work and upload it online.
3. **New titles.** Each now sees themself as a video editor, web developer or 3D designer, and wants a side income.
4. **Saturation.** The same weak post, one or two hours old, already has 15–20 proposals. The same thing happens in web development and architectural design (3D maps, houses, tours), on Upwork and Fiverr.
5. **Reality check.** They find they can't reach a professional level without the foundations.
6. **Space opens.** They leave by themselves. Vacancies stop being crowded.

## Flow 1: how a job post gets crowded (`boards/02`)

```mermaid
flowchart LR
  A[10 people, no technical background] -->|sign up| B[Claude Code subscription]
  B --> C1[Generates videos]
  B --> C2[Generates websites]
  B --> C3[Generates 3D maps, houses, tours]
  C1 -->|upload| D1["I'm a video editor now"]
  C2 -->|upload| D2["I'm a web developer now"]
  C3 -->|upload| D3["I'm a 3D designer now"]
  D1 -->|apply| E[One job post: 15-20 proposals]
  D2 -->|apply| E
  D3 -->|apply| E
  P[Trained professional] -->|same job, same queue| E
```

"One job post" stands for a post in each field.

## Flow 2: why they leave (`boards/05`)

```mermaid
flowchart LR
  A[Newcomer bids on everything] --> B[Client wants changes one prompt can't fix]
  B --> C{Learns the foundations?}
  C -->|yes| D[Stays in the field]
  C -->|no| E[Gets stuck] --> F[Stops bidding] --> G[Space opens]
```

## The curve (`boards/04`)

Y axis: applicants per job post. X axis: five phases. The values are for drawing the shape only; **they are not data, so never show them on screen.**

| Phase | Professionals | Newcomers | Line |
|---|---|---|---|
| Before AI | 15 | 0 | solid |
| AI arrives | 15 | 40 | solid |
| Saturated (we are here) | 15 | 85 | solid, playhead here |
| Reality check | 15 | 45 | dashed |
| Space opens | 15 | 8 | dashed |

Solid is what the creator sees today. Dashed is a prediction.

## Storyboard, 60 s (`boards/06`)

| Time | Shot | What moves |
|---|---|---|
| 0–8 s | The empty post | One weak job post, counter on 0, dashed empty figures |
| 8–18 s | Ten people | Grey figures; an orange prompt lights up beside them |
| 18–30 s | Three doors | Figures turn orange and split into video, web, architecture |
| 30–40 s | The pile-up | Proposal cards slam in, faster each time; counter runs 0 → 20 |
| 40–52 s | The curve | Camera pulls back and the pile becomes the graph; the line turns dashed after the playhead |
| 52–60 s | The space | Orange figures walk out, cream figures stay by the job post |

## Look

- **Colour carries the meaning.** Orange `#ff8a1f` = newcomers using AI. Cream `#f2ece1` = professionals. Dashed `#3a3a3a` outline = an empty place. No second accent colour.
- Background `#0b0b0b`, panels `#141414`, cards `#1a1a1a`, labels `#9a9a9a`.
- Headlines: Instrument Serif, one italic orange keyword. Captions: Inter. Counters and timecodes: JetBrains Mono.
- No gradients, no emoji, no stock photos. Nothing crosses text.

## Keep it honest

- "15–20 proposals" and "no bids before" are the creator's own observations. Say "I'm seeing", not "studies show".
- The ratio of orange to cream figures is illustrative.
- The newcomers are not villains. The point is that a tool without foundations doesn't make a professional.

## Assumptions to confirm

- Length is 60 s.
- The boards are 16:9. For Reels or Shorts, re-lay them out for 1080 × 1920.
- On-screen text is English. The voice-over language is open.
