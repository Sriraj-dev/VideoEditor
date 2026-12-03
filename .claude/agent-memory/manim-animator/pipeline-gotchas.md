---
name: pipeline-gotchas
description: vedit/Manim render + check gotchas hit on real jobs (sheet shows green, timing overruns, end() fade, .mov cutaways)
metadata:
  type: project
---

- FIXED 2026-11-27 (main session), use `vedit sheet` again. Old note: 2026-11-27 `vedit sheet` showed ALL-GREEN tiles for an opaque cutaway clip (lavfi-bg overlay bug in util.frame_sheet).
  **Fix:** build the sheet by hand: `ffmpeg -ss T -i clip -frames:v 1 -vf scale=360:-2,drawtext=...` per time, then `xstack`
  (`-sseof -0.1 -update 1` for the last frame; seeking past the end gives no file). In zsh, don't build ffmpeg args in a string var (no word-split).
- 2026-11-27 Clip came out 0.18 s long: `self.at(t)` only waits, it can't pull time back. If a chain of plays (fade in + move + flash)
  runs past the next `at()`, every later beat slips. **How to apply:** add up run_times between beats; put small extras (tag fade-out)
  into the same `play()` as another animation instead of their own step.
- 2026-11-27 `self.end()` fades EVERYTHING out. When the next scene continues from this layout ("scene N+1 starts from this"),
  skip `end()` and finish with `self.at(DURATION)` so the last frame holds.
- 2026-11-27 Cutaway renders are H.264 MP4 even if the brief's `out` ends in `.mov` (vedit only makes real .mov for --overlay). Plays fine; mention it.
- Multi-agent videos (scenes built in parallel): brief fixes shared look; LAN video used monitor icons (BLU outline, PANEL fill),
  cables MUTE stroke 8, packets = YEL rounded square 0.34 + 0.62 glow at 0.28 opacity. See [[explainer-style]].
- 2026-11-28 Bash tool shell is zsh: `for s in "a b c"; do set -- $s` does NOT word-split (vedit got no scene arg). Write each render command out.
- 2026-11-28 Durations land on 30 fps frames: 13.19 s comes out 13.167 s (395 frames). Within ±0.05; mention it.
- 2026-11-28 `self.at(DURATION)` skips the wait when < 1/30 s is left, so a 4.70 s clip came out 4.666 s. End with
  `self.at(D); pad = round(D*30)/30 - self.renderer.time; if pad > 0.001: self.wait(pad)` (same as airdrop s6-s9).
- 2026-11-28 Back-to-back clips with something still MOVING at the cut (packet streams): make dot positions a pure
  function of a clock (see Storyboards/airdrop/gfx/airdrop_s789.py `Stream`), and start the next clip's clock at the
  previous clip's end time; the seam then looks like one more frame of motion.
