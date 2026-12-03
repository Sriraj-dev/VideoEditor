# manim-animator memory
Lessons from past jobs and creator feedback. Read first, update at the end of each job. Short, dated, no duplicates.

## Layout lessons (2026-11-27, from building the brand kit)
- Multi-line text: use `label()` (centred line VGroup + balanced `wrap()`); plain Text with "\n" left-aligns and leaves orphan words.
- Vertical flows: give every box the same width (`box(..., min_w=w)`), auto-scale the group into the safe area.
- Arrows: stroke 11 + tip 0.28 (`flow_arrow`); thinner looks weak on a phone.
- Leave ~0.6 units between title and the first object.
- A full-canvas graphic squeezed into the split half gets cropped (title lost): always render with the brief's `--canvas`.
- `half` canvas: frame is 9 x 8 units; 3 vertical boxes at size 0.42 fit with title.
- `half` hub-and-spoke (2026-11-27, lan s5): router phone at y 0.95 (0.92x1.35), 3 players at y -1.75, x -2.8/0/2.8,
  name + IP tag stacked below each fits above SAFE_BOTTOM. Put the hub's name to its RIGHT so the left stays free for callouts.
- Callout tied to a moving object: `always_redraw` tail line from label bottom to the object reads clearly.

## Gotchas
- [Manim/vedit gotchas](manim-gotchas.md) — sheet green tiles, --out abs path, z-order after animate, updater opacity, DashedLine midpoint
- 2026-11-27 `half` canvas: 5 monitors (1.05 wide) in a star around a switch, centre y=-0.75, label at SAFE_TOP-0.38 fits well with a dashed box round all.
- 2026-11-28 `half` router LAN (airdrop s5): phones at y -1.3 (x ±2.6), router s0.95 at (0,1.45); LAN = dashed rounded HEXAGON (top corners ±1.0 at y 2.2) so the top corners stay free for a crossed cloud(MUTE,0.7) + tag; tag labels need size >=0.3 (0.27 unreadable).
- 2026-11-27 `half` "local vs internet": room box 4.25x4.05 on the left at x=-1.65 holding 4 phone icons; cloud top-right at (2.55,1.35); badges stacked on the right; caption across the bottom at SAFE_BOTTOM. Fits with no crowding.

## Render gotchas
- 2026-11-27 FIXED by main session: `vedit manim` now uses its own scratch folder per call (parallel agents are safe), `vedit sheet` green tiles fixed (timestamps), `vedit remotion --out` relative paths now resolve from the project root. Use the vedit commands normally again.
- `vedit sheet --at` takes comma-separated times (`--at 0.5,1.5,...`), not space-separated.
- `Indicate(m, color=INK)` fills whole shapes (router went solid white); for a "pop" use `m.animate(rate_func=there_and_back).scale(1.12)`.
- Continuous effects (radio rings) across morphs: one VGroup with a dt updater + `become()`; keeps pulsing while other anims play.

## Layout: half canvas network diagram (2026-11-27, lan_test s4)
- Icons at 0.95 wide look tiny on half; scale ~1.45x (monitor ~1.4 wide). 5 devices on ellipse RX 2.95 / RY 1.65 centred y=-1.4 leaves room for a 2-line label at top (size 0.64-0.72).

## Creator preferences
- Clean explainer look (see explainer-style): few fonts, brand palette, motion that explains, not decoration.
- Language on screen: English, Hinglish in Roman script when needed.

## Pipeline gotchas
- [Pipeline gotchas](pipeline-gotchas.md) — timing overruns, end() fades all, at() short by 1 frame, moving things across clip cuts

- 2026-11-27 CREATOR FEEDBACK on the LAN test: the video looked "decent" but not polished; "when people generate using Manim, they look more polished" - wants colour/glow on data. Use the POLISH KIT (bg="polish", kit devices, send(), tag(), glow()). Never flat outline icons with PANEL fill again. Reference frame: Storyboards/lan_test/style_before_after.png
- 2026-11-28 airdrop (half, shared `airdrop_base.py`): multi-agent continuity = fixed phones from base_phones(), no intro, hold end (no end()). Shared custom shapes go in the base module as a helper (`data_cable(l, r)` with `.path` for MoveAlongPath) so the next scene rebuilds them identically.

## Multi-clip continuity (2026-11-28, airdrop s3/s4)
- Kit now has keyboard(), mouse(), speaker(), battery(level), clock() (added to vedit_manim.py). Reuse them.
- Check cuts: last frame of clip N vs first of N+1 with ffmpeg `psnr` filter; >45 dB = invisible cut.
- Exact length: `self.at(DURATION)` can land a frame short (11.53 -> 11.50); use `self.at(DURATION + 0.015)`.
- `always_redraw` objects ignore Wiggle/animate: `clear_updaters()` first, then animate.
- half canvas: tags at size 0.4 looked small; 0.5 reads well. Stack tags above the link (y -0.3, 0.75) instead of beside phones.
- 2026-11-28 `half` 2-phone layout (airdrop, phones at y -1.3, x +-2.6): a 7.7x1.6 panel centred y~0.8 fits between the
  top-left step chip and the phones; tags under phones at buff 0.28 fit above SAFE_BOTTOM. Yellow dots on the bright green wifi_link are low-contrast: use r>=0.12 and alternate with white.
