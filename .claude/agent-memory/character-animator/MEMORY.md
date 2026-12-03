# character-animator memory
Lessons from past jobs and creator feedback. Read first, update at the end of each job. Short, dated, no duplicates.

## Lessons (2026-11-27, from building the toolkit)
- Full canvas: default figure height 32% of H, feet at y 0.78; two figures at x 0.3 and 0.72 read well.
- Half canvas: figures auto-scale to 52% of H, feet at y 0.9.
- Bubbles sit centred above the speaker's head (clamped inside the frame); the earlier side-anchored version made a
  bubble look like it belonged to the other person.
- `wave` animates by itself (elbow wiggle) while the right arm is raised.
- Bulb: pops ~0.2 s before the "aha" line, stays ~1.6 s.
- Lottie: tested with a hand-made file (public/lottie/_test_pulse.json). Rive: package installed, NOT yet tested (no .riv file).

## Lessons (2026-11-27, lan_test s1: 3 seated gamers with phones)
- `vedit remotion --out` resolves RELATIVE paths inside engines/remotion: always pass an ABSOLUTE out path.
- StickScene default props include title "Hi!": pass `"title": ""` explicitly.
- Toolkit additions: actor `phone` (in both hands if close, else lower hand), `seat` (stool + hip drops so feet
  touch floor), `mark` ("?" pop above head); scene `dots` (packets between actors' phones) and `badges`
  (kind nowifi|noglobe + label); POSES `phone`, `sitPhone`. Bubble width now handles CAPS; bubble anchors on real head.
- Old `sit` pose has shins pointing UP (looks odd); use lh -80/lk 80, rh 80/rk -80 with `seat: true`.
- Half canvas, 3 seated figures: size 500, x 0.19/0.5/0.81; dots r 14, every 0.7 s, travel 0.5 s read well.
- Facepalm while holding a phone: raw pose rs 22 re 158 keeps the phone in the other hand; reads fine.
- `mark` springs overshoot, so staggered "?" marks look different sizes in one frame. That's fine.

## Lessons (2026-11-28, airdrop s1: overlay stickmen holding phones drawn by a Manim layer)
- Toolkit additions: actor `stroke` (line width x, 0.55 = thin look creator approved), `face` (-1..1 eyes/mouth look
  sideways; Key.face animates it), `shadow:false`, `hold {l,r,t0,t1,ease,mask}` (arm IK to fixed canvas px +
  rect mask hiding body lines behind an object drawn UNDER us; grip hands drawn on top). Bubble text: `\n` = line break.
- Creator look (approved in brief): WHITE thin stickmen #F2F2F2, stroke 0.55; object held at chest, body hidden behind it.
- Half canvas, phone centre y 636: size 600, feet y 0.9448 -> head centre ~y 400, shoulder ~487; arms reach fine.
- `enter: -5` = figure already there at frame 0 (default pops in from 0).
- Release+walk-out: hold t1 at T, walk T+0.15..T+1.8 to x -0.25 / 1.25; fully off ~1.2 s after start. Reads well.
- Use `vedit sheet` on a composite over the ref still (ffmpeg overlay) to check alignment with another layer.
- Emoji in bubbles: avoided (PoppinsXB has none); plain text instead.

## Creator preferences
- Clean explainer look; brand palette; jokes allowed in between but the video is about explaining the concept.
- Language on screen: English, Hinglish in Roman script when needed.
