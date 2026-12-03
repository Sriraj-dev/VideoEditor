# Reel editor

Your setup for editing Hindi/Hinglish Instagram reels with Claude.

## Folders
| Folder | What goes here |
|---|---|
| `Raw Footage/` | Your original clips. Never edited (the tools refuse to write here). |
| `Storyboards/<project>/` | The plan (`edit.json`), the storyboard page (`index.html`), your answers (`approvals.json`) |
| `Exports/<project>/` | Finished video (no music), a `_preview_music` copy, and `post/` with `caption.txt` + `cover.jpg` |
| `Brand Kit/` | `music/` (free preview music), `fonts/`, `sfx/`, `memes/`, `luts/`, `trending_songs.md` |
| `engines/` | Tools: Python venv, whisper.cpp + models, Remotion, the `vedit` and `yt-dlp` commands |
| `pipeline/vedit/` | The editing code |

Temporary files go to `~/.cache/vedit-scratch` (or `$VEDIT_SCRATCH`), never into this folder.

## How a video gets made
1. Put clips in `Raw Footage/<project>/` and tell Claude the idea.
2. Claude looks at frames every 1–2 s, transcribes, and writes a storyboard.
3. `vedit storyboard serve <project>`, then open http://127.0.0.1:8765. Approve, Reject or add Notes per scene, or press Approve All.
4. Claude renders only the approved scenes (quick preview first), checks every frame, then shows you.
5. Post `Exports/<project>/<project>.mp4` and add the suggested trending song in the Instagram app.

## Commands
```
vedit look <clip>              frames + contact sheet
vedit transcribe <clip>        Roman Hinglish words with timings
vedit cut <clip> <out> --words w.json
vedit montage <music> <clips...> --out x.mp4
vedit mograph icon|counter|title|lower|bars --props '{...}'
vedit storyboard build|serve <project>
vedit render <project>         preview (540x960)
vedit render <project> --final 1080x1920, -14 LUFS
vedit qc <video>
vedit selftest                 tests everything end to end
```

## Explainer videos (tech, how-things-work, fitness)
| Piece | How | Used as |
|---|---|---|
| Keyword pop-up | `vedit mograph keyword --props '{"word":"DNS","sub":"internet ki phonebook"}'` | `mograph` item (auto-placed off your face) |
| Step checklist | `vedit mograph checklist --props '{"title":"Recap","items":[...],"times":[0.3,1.1]}'` | `mograph` item |
| Split comparison | `vedit mograph compare --props '{"top":{...},"bottom":{...}}'` (`"+ text"` = ✔, `"- text"` = ✖) | full-screen `broll` with `"graphic": true` |
| Flowchart / cycle | `vedit mograph flow --props '{"steps":[...],"times":[...],"layout":"vertical|cycle"}'` | full-screen `broll` (`"graphic": true`) or `--overlay` |
| Any custom diagram | write `scene.py` with `from vedit_manim import *` → `vedit manim scene.py MyScene [--overlay] [--draft]` | `broll` or `mograph` |
| Screen recording zoom | scene keys `"fit":"blur"`, `"zoom":[[t,dur,cx,cy,scale]]` (also works on `broll` cutaways) | timeline scene / cutaway |
| Progress bar + chapters | overlay `{"type":"progress","chapters":[{"scene":3,"at":0,"label":"DNS"}]}` | top bar, chapter labels |
| Source text | overlay `{"type":"source","text":"Source: ...","start":..,"end":..}` | small bottom-left text |

Also:
- Manim can draw math: `MathTex(r"E = mc^2")` works (TinyTeX is in `engines/TinyTeX`).
- In `edit.json`, `"spell": {"di aantes": "DNS"}` fixes caption spelling of tech words. `transcribe(..., vocab="DNS, server")` helps whisper with topic words.
- During `"graphic": true` cutaways, captions hide and chapter labels wait until the graphic ends.
- `mograph` items accept `"min_scale"` (e.g. 0.85) so text graphics never get shrunk too small.
- `vedit selftest-edu` tests all of this end to end.

## 3D graphics (Three.js)

For when a flat Manim diagram isn't enough and a realistic 3D object helps (a phone, earbuds, a CPU, a heart, a muscle).

- **Stack** (React 19.3, Remotion 4.0.547, three r187, fiber 9.8, drei 10.7, all pinned): `three` + `@react-three/fiber` (Three.js written as React) + `@react-three/drei` (ready-made helpers like RoundedBox, Html labels) + `@remotion/three` (`<ThreeCanvas>` so Remotion can render it frame by frame). Code: `engines/remotion/src/Three.tsx`.
- **Rule:** animate only from `useCurrentFrame()` (never `useFrame` or clocks), so every render is identical.
- **Rendering:** any composition whose name ends in `3D` is rendered with `--gl=angle` (GPU WebGL in headless Chrome) automatically.
- **Ready now:** `vedit mograph wireless3d --props '{"title":"Bluetooth","from":"Phone","to":"Earbuds","color":"#4DA3FF","bg":"dark"}'`. `bg:"none"` gives a transparent overlay, `bg:"dark"` a full-screen cutaway.
- **New 3D scene:** add a component in `Three.tsx`, register it in `Root.tsx` with an id ending in `3D`, then render with `mograph.remotion("MyThing3D", props)`.

## Layouts: you + a graphic on screen together

Per scene in `edit.json` (scenes pass straight to the timeline):

| `layout` | What you see | Graphic must be rendered with |
|---|---|---|
| `full` (default) | just you | n/a |
| `split` | graphic on top half, you on bottom half (`graphic_pos: bottom` flips it), yellow divider | `--canvas half` (1080x960) |
| `pip` | graphic full screen, your face in a round bubble (`pip_pos` br/bl/tr/tl, `pip_size` 360) | `--canvas pip` (keeps the bubble corner empty) |

Other keys: `graphic` (clip path), `graphic_in` (start offset), `face_y` (auto), `face_zoom` (split: 1.2 = tighter).
The graphic holds its last frame if it's shorter than the scene; your voice is always the audio.

## Scripts, agents and skills

- **Scripts:** copy `Scripts/_TEMPLATE.md` to `Scripts/<project>.md`. Each part has a SAY line and a
  `[VIS: tool layout | what to show]` cue. You record reading it in your own words; visuals sync to what you actually say.
- **Transcribe:** `vedit transcribe <video> --vocab "Bluetooth, WiFi"`. Default `--lang en` = English-first Hinglish
  (English stays exact, Hindi comes out in Roman). Use `--lang hi` for Hindi-first speech.
- **Agents** (`.claude/agents/`): after the storyboard is approved, each graphic is built in parallel by
  - `manim-animator`: diagrams/flows/graphs, writes `Storyboards/<project>/gfx/s<N>_scene.py`
  - `3d-animator`: Three.js objects, writes `engines/remotion/src/topics/<Topic>3D.tsx` (auto-registered)

  Each gets a brief (canvas, mode, duration, word timings, beats, your feedback), renders, checks its own frames with
  `vedit sheet`, and keeps its own learning notes in `.claude/agent-memory/<agent>/MEMORY.md`.
  The main session writes the briefs, combines everything and runs QC.
- **Skills** (`.claude/skills/`, sources in `SOURCES.md`): official Remotion best practices, ManimCE best practices +
  Manim composer, Three.js skills (fundamentals, R3F, materials, lighting, geometry, animation, loaders, ...).
- **Helpers:** `vedit remotion <CompId> --canvas half`, `vedit manim <file> <Scene> --canvas half|pip`,
  `vedit sheet <clip> --at 0.5,2,4` (frame contact sheet; transparent parts shown over green).

## Characters: stick figures, Lottie, Rive

`engines/remotion/src/Stickman.tsx` (agent: `character-animator`).
- `StickScene`: stick-figure actors with poses on a timeline (stand, wave, point, pointLeft, pointUp, think, shrug,
  cheer, explain, facepalm, surprised, sad, run, sit), walking, moods (happy/neutral/wow/sad/think/angry), blinking,
  speech bubbles with a talking mouth, idea lightbulbs, name tags, and Lottie animations placed in the scene.
  Example: `vedit remotion StickScene --canvas half --props '{"title":"WiFi vs Bluetooth","actors":[{"x":0.3,"track":[{"t":0,"pose":"stand"},{"t":0.5,"pose":"wave"}],"say":[{"t":0.6,"dur":1.1,"text":"Hi!"}]}]}'`
- `LottieClip` / `RiveClip`: play a local `public/lottie/*.json` or `public/rive/*.riv`. Assets are local only and
  each download is approved by you first (LottieFiles free animations, Rive community files).
