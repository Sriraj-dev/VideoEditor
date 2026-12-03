# Layout styles

A **layout** = where you (the speaker) and the explanation sit on the 9:16 screen. A **theme** (`Brand Kit/themes`,
A–H) = how it looks. Every video is **theme + layout**, and a video can switch layouts per scene
(e.g. hook in L7, steps in L6, ending in L3). Example that worked: **C + L6** (see `L6_inside_C_corner_test.mp4`).

`catalog.jpg` = all layouts on one sheet. Samples use the AirDrop frame at 35 s so they're easy to compare.

| ID | Name | What it is | Cut-out? | edit.json | Good for |
|---|---|---|---|---|---|
| **L1** | Split | Explanation top half, you bottom half (your real room), yellow divider | no | `layout: split` | Default for steps; AirDrop used this |
| **L2** | Corner bubble | Explanation full screen, you in a small round bubble bottom-right | no | `layout: pip` | Busy diagrams that need the whole screen |
| **L3** | Talk | You full screen, captions only | no | `layout: full` | Hook reaction, personal lines, CTA |
| **L4** | Cutaway | Explanation full screen, you hidden, voice continues | no | broll/mograph item | Short big visual moments (1–4 s) |
| **L5** | Same world | Split, but your room is replaced by the theme background + a thin glow outline, no divider | yes | `layout: same_world` | Makes split feel like one scene |
| **L6** | Inside | You cut out and standing INSIDE the full-screen scene (center or corner); white outline + soft shadow on light themes, glow on dark | yes | `layout: inside` | Premium look; C + L6 corner = creator liked it |
| **L7** | Word behind | A huge topic word behind your head, you in front | yes | `layout: word_behind` + `behind_text` | Hook (first 2 s), covers/thumbnails |
| **L8** | Framed card | Explanation inside a card on the theme page, step pill under it, you on the page below | yes | `layout: framed_card` | Light themes (C, H) |
| **L9** | Notes beside | Explanation top; bottom: handwritten notes on one side, you on the other | yes | `layout: notes_beside` + `notes` | G / G2 notebook topics (trie, interview prep) |
| **L10** | Living backdrop | Split, your half = you over a slowly animated background (glow/aurora, pencils & notebooks drifting on white, particles, topic photo blurred) | yes | `layout: living` | Keeps the bottom half alive; creator's idea |

**Cut-out ("yes")** = your room is removed frame by frame with the Mac's built-in person segmentation (Apple Vision,
no download): `pipeline/tools/person_cutout.swift`. Smooth the mask over 3 frames so the edges don't flicker. It
works best with even light on your face, a plain wall, and clothes that don't match the wall.

**All 10 layouts are in vedit** (added 2026-12-03, `pipeline/vedit/cutout.py`; full key list at the top of that
file). Per scene in edit.json, e.g.:

    {"layout": "inside", "graphic": "Storyboards/x/gfx/s3.mp4", "cut_bg": "paper", "person_pos": "br", "person_scale": 0.3}
    {"layout": "living", "cut_bg": "pencils", "face_zoom": 1.1}
    {"layout": "notes_beside", "notes": ["Bluetooth = find", "Wi-Fi = send"], "cut_bg": "slate"}

Backgrounds (`cut_bg`): `dots` (theme A), `dark`, `paper` (C), `ruled` (H), `slate` (G2), `blueprint` (B), animated
`aurora` / `pencils` / `particles` (12 s seamless loops), or a path to your own image/video. `cut_rim`: auto (white
outline + soft shadow on light backgrounds, glow on dark), glow, white, none; `cut_glow` sets the glow colour.
Masks are cached in the scratch dir, so re-renders are fast. The explanation part still comes from the agents.
`_src/` keeps the scripts that made the first mock-ups and the C + L6 test.

**This list grows.** New idea → give it the next L number, add a sample frame, add a row here. Variants are fine
(e.g. "L6 corner", "L10 pencils").
