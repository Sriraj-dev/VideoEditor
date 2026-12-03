# Retention kit: hook → stay → ending

Every video = agents + theme (`Brand Kit/themes`) + layouts (`Brand Kit/layouts`) + these three moments.
IDs: **HK** = hook (first 2–3 s), **ST** = keep them watching (middle), **EN** = ending. Pick 1 hook, 2–4 ST devices,
1 ending per video; log them with the stats so we learn what works. Status: idea → sample → in vedit.

Rules: devices follow the story (switch on a new step, never randomly); one new thing every ~6–10 s, not more;
nothing covers the face or the key graphic; the voice and value come first, devices only support them.

## HK: hooks (first 2–3 s)
| ID | Name | What | Status |
|---|---|---|---|
| HK1 | Word behind | L7: huge topic word behind you + quick punch-in, question by 3 s | layout in vedit |
| HK2 | Action first | Start mid-action (phone swipe, file flying), freeze + light-up, then you | idea (swipe typing plan) |
| HK3 | Result first | Flash the final payoff frame for 0.5 s ("by the end you'll see this"), rewind | idea |
| HK4 | Wrong answer | You say the common wrong belief, a red "✗ WRONG" stamp lands | idea |

## ST: keep them watching (middle)
| ID | Name | What | Status |
|---|---|---|---|
| ST1 | Layout per step | Each step gets its own layout (e.g. step 1 L5, step 2 L6, step 3 L9); switch only when the step/scene changes | layouts in vedit |
| ST2 | Progress ring | L2 bubble: a ring around your face fills as the video plays; full ring = video done (creator's idea) | in vedit: `pip_progress: true` |
| ST3 | Living divider | L1/L5: the line between graphic and you is a mini stage: dots bounce zig-zag inside it and split into a new dot when they collide (creator's idea); variants: a dot that walks to the next step marker, a voice waveform | in vedit: `divider: runner \| snake \| plane` (light: white figure on the yellow line; runner's position = progress). `dots` = first try, creator found it bulky |
| ST4 | Step tracker | Small "1 · 2 · 3" chips stay on screen; the current step lights up, the next is greyed | idea |
| ST5 | Locked step | Tease the best part: chip "3 🔒 the crazy one" sits in a corner and unlocks when you reach it (open loop) | idea |
| ST6 | Guess it | "Pause, guess: put, pot or pit?" with a 3-2-1 countdown, then the answer | idea |
| ST7 | Reach into it | Cut-out depth: graphic pieces pass BEHIND and IN FRONT of you, you point/push and it reacts | idea (needs cut-out) |
| ST8 | Punch + sound | Small zoom on the key word + soft sound, every ~8 s at a key word | in vedit (punch, sfx) |
| ST9 | Real proof | 1–2 s cutaway to the real thing (screen recording, research paper) | in vedit (broll) |

## EN: endings
| ID | Name | What | Status |
|---|---|---|---|
| EN1 | Vanish | On your last word you dissolve into particles (from your cut-out) with a soft whoosh; plays AFTER the last frame (scene gets 1.2 s longer) (creator's idea) | in vedit: `end_fx: vanish`, or `vanish_card` = the dots gather into a follow card (DP, Sriraj Speaks, @srirajspeaks, Follow → Following ✓), ~3 s; `vanish_sound`: vanish_sand (default) / vanish_chime; `card_sound`: card_ding (default) → card_soft later (A/B by reach), card_swell 3rd |
| EN2 | Sucked in | You shrink into the phone/graphic like a portal, screen snaps off | idea |
| EN3 | Loop back | The last line flows straight into the first line, so the reel replays seamlessly (more rewatches) | idea |
| EN4 | Recap snap | The 3 step chips fly together and stamp into one card with @srirajspeaks | idea |
| EN5 | Shutter | You shrink into the L2 bubble, the progress ring completes and closes like a camera shutter | idea (pairs with ST2) |
| EN6 | Signature sting | The same 1 s branded ending every video (sound + @srirajspeaks) so people recognise the page | idea |

Endings stay short (≤ 1.5 s after the CTA): viewers leave once they feel the end, and the loop (EN3) helps reach most.
New idea → next number + a row here; build a sample before using it in a real video.
