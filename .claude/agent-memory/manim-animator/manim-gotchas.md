---
name: manim-gotchas
description: Manim + vedit pitfalls hit on real jobs (sheet tool green tiles, Indicate colour sticking, play run_time override, text widths, shared scratch)
metadata:
  type: feedback
---

- FIXED 2026-11-27 (main session), use `vedit sheet` again. Old note: (2026-11-27) `vedit sheet` gave solid green tiles for every time after the first on a 1080x960 h264 clip (.mov and .mp4).
  The clip itself was fine. **How to apply:** if tiles are green, make your own sheet: `ffmpeg -ss T -i clip -frames:v 1`
  per time + `tile=4xN` filter. Always sanity-check one frame with ffmpeg before trusting the sheet.
- (2026-11-27) `self.play(Indicate(x, color=GRN), ..., rate_func=...)`: the play-level rate_func replaces Indicate's
  there_and_back, so the colour STAYS (phones turned solid green). Put rate_func on the individual animation instead.
- (2026-11-27) `self.play(..., run_time=0.85)` overrides every inner animation's run_time (a label fade meant to be quick
  lingered). For mixed lengths: give each AnimationGroup/LaggedStart its own run_time and none on play().
- (2026-11-27) Width budget: Poppins at scale 0.42 is ~0.15 units per character ("to: 192.168.1.6 | jump!" = ~3.4 units).
  On half canvas (7.8 units wide) a label like that only fits on one side of a centred object.
- (2026-11-27) Scratch dir is shared with parallel scene agents: always work in your own subfolder (e.g. scratchpad/s5job/).
- (2026-11-28) Exact length: at 30 fps a clip is whole frames; `self.at(D)` alone can come out 1 frame short (18.43 for 18.46).
  End with `pad = round(D*30)/30 - self.renderer.time; if pad > 0.001: self.wait(pad)`.
- (2026-11-28) Don't `.set_opacity()` a kit device to dim it: it flattens the glow layers (halo turns solid). Use a dimmer colour (e.g. `cloud(MUTE)`).
- (2026-11-28) Back-to-back scenes: put an `sN_end_state(l, r)` helper in scene N and `from sN import ...` in scene N+1;
  verify the cut with `ffmpeg -i last.png -i first.png -lavfi psnr` (~40+ dB = identical apart from encoding).
